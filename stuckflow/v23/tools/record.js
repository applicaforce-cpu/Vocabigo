// v23: Today (5 iş, 4'ü planlama) > "Write the proposal" tutamaktan en üste sürüklenir > Start now > Focus
const {chromium}=require('playwright');const fs=require('fs');
const R=process.argv[2],O='/home/user/Vocabigo/stuckflow/v23/rec/';
(async()=>{const b=await chromium.launch();const c=await b.newContext({viewport:{width:780,height:1688},deviceScaleFactor:1});const p=await c.newPage();
p.on('pageerror',e=>console.log('ERR',e.message));
await p.goto('file://'+R+'/app/index.html');await p.waitForTimeout(600);
await p.evaluate(()=>{const st=fresh('en');st.onb=true;st.pal='gece';const T=['Color-code the calendar','Sort tasks by category','Rewrite the to-do list','Write the proposal','Plan next week'];const base=st.tasks[0];st.tasks=T.map((t,i)=>Object.assign({},JSON.parse(JSON.stringify(base)),{id:'t'+i,title:t,steps:[]}));localStorage.setItem('dehb-asistani-v1',JSON.stringify(st))});
await p.reload();
await p.addStyleTag({content:'#splash{display:none!important} html{zoom:2} #view .rv{opacity:1!important;transform:none!important;transition:none!important} #view p.note{display:none!important}'});
await p.waitForTimeout(1200);
const cdp=await c.newCDPSession(p);const fr=[];let t0=null;const W0=Date.now();const mark={};
cdp.on('Page.screencastFrame',async e=>{const ts=e.metadata.timestamp;if(t0===null)t0=ts;const n=fr.length;fs.writeFileSync(O+'x'+String(n).padStart(4,'0')+'.jpg',Buffer.from(e.data,'base64'));fr.push(ts-t0);cdp.send('Page.screencastFrameAck',{sessionId:e.sessionId}).catch(()=>{})});
const M=k=>{mark[k]=(Date.now()-W0)/1000};const bb=async l=>JSON.stringify(await l.boundingBox());
await cdp.send('Page.startScreencast',{format:'jpeg',quality:92,maxWidth:780,maxHeight:1688,everyNthFrame:1});
await p.waitForTimeout(1300);
const g=await p.locator('#view .grip').nth(3).boundingBox();const gx=g.x+g.width/2,gy=g.y+g.height/2;console.log('grip',gx,gy);
M('grab');await p.mouse.move(gx,gy);await p.mouse.down();await p.waitForTimeout(650);
M('mv');for(let i=1;i<=30;i++){await p.mouse.move(gx,gy-i*29);await p.waitForTimeout(28)}
await p.waitForTimeout(120);M('drop');await p.mouse.up();
console.log(await p.evaluate(()=>[...document.querySelectorAll('#view .tl li')].map(l=>l.querySelector('.tk-top')?.innerText.replace(/\n/g,' ').slice(0,30)).join(' | ')));
const w=mark.grab+4.93-((Date.now()-W0)/1000);await p.waitForTimeout(w*1000);
const sn=p.locator('#view [data-a=startnow]').first();console.log('sn',await bb(sn));M('sn');await sn.click();
await p.waitForTimeout(3200);M('end');
await cdp.send('Page.stopScreencast');await p.waitForTimeout(300);
fs.writeFileSync(O+'frames.json',JSON.stringify({fr,mark}));console.log(fr.length,'frames',JSON.stringify(mark));
await b.close()})();
