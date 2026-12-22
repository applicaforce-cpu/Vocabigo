// v15: 5 dakikalık rutin (masa toparlama) akışının gerçek ekran kaydı
const {chromium}=require('playwright');const fs=require('fs');
const R=process.argv[2],O='/home/user/Vocabigo/stuckflow/v15/rec/';
(async()=>{const b=await chromium.launch();const c=await b.newContext({viewport:{width:780,height:1688},deviceScaleFactor:1});const p=await c.newPage();
p.on('pageerror',e=>console.log('ERR',e.message));
await p.addInitScript(()=>{const rn=Date.now.bind(Date);window.__off=0;Date.now=()=>rn()+window.__off});
await p.goto('file://'+R+'/app/index.html');await p.waitForTimeout(600);
await p.evaluate(()=>{const st=fresh('en');st.onb=true;st.pal='gece';st.routines=st.routines.filter(r=>r.kind!=='quick'||/desk/.test(r.name));localStorage.setItem('dehb-asistani-v1',JSON.stringify(st))});
await p.reload();await p.addStyleTag({content:'#splash{display:none!important} html{zoom:2} [data-a=rnew],#view .note{display:none!important} #view{padding-bottom:900px!important}'});await p.waitForTimeout(1500);
console.log(await p.evaluate(()=>JSON.stringify(JSON.parse(localStorage.getItem('dehb-asistani-v1')).routines.map(r=>[r.name,r.kind]))));
await p.click('nav [data-a=tab]:nth-child(3)');await p.waitForTimeout(800);
const card=p.locator('section.rcard',{hasText:'desk reset'}).first();
await p.evaluate(()=>{const s=[...document.querySelectorAll('section.rcard')].find(x=>/desk reset/.test(x.textContent));window.scrollTo(0,s.getBoundingClientRect().top+window.scrollY-90)});await p.waitForTimeout(800);
const cdp=await c.newCDPSession(p);const fr=[];let t0=null;const W0=Date.now();const mark={};
cdp.on('Page.screencastFrame',async e=>{const ts=e.metadata.timestamp;if(t0===null)t0=ts;const n=fr.length;fs.writeFileSync(O+'x'+String(n).padStart(4,'0')+'.jpg',Buffer.from(e.data,'base64'));fr.push(ts-t0);cdp.send('Page.screencastFrameAck',{sessionId:e.sessionId}).catch(()=>{})});
const M=k=>{mark[k]=(Date.now()-W0)/1000};
await cdp.send('Page.startScreencast',{format:'jpeg',quality:92,maxWidth:780,maxHeight:1688,everyNthFrame:1});
await p.waitForTimeout(1500);
const bx=async s=>JSON.stringify(await card.locator(s).first().boundingBox());
console.log('start',await bx('[data-a=qstart]'));M('start');await card.locator('[data-a=qstart]').click();await p.waitForTimeout(2500);
for(let i=0;i<3;i++){await p.evaluate(()=>{window.__off+=50000});await p.waitForTimeout(300);console.log('step'+i,await bx(`[data-a=rstep][data-i="${i}"]`));M('step'+i);await card.locator(`[data-a=rstep][data-i="${i}"]`).click();await p.waitForTimeout(400)}
await p.waitForTimeout(3500);M('end');
await cdp.send('Page.stopScreencast');await p.waitForTimeout(300);
fs.writeFileSync(O+'frames.json',JSON.stringify({fr,mark}));console.log(fr.length,'frames',JSON.stringify(mark));
await b.close()})();
