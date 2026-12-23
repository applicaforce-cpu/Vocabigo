const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const c=await b.newContext({viewport:{width:390,height:780},deviceScaleFactor:2.5,locale:'en-US'});
await c.addInitScript(()=>{window.__u=[];const s={speak:u=>window.__u.push(u),cancel(){},pause(){},resume(){},getVoices:()=>[],addEventListener(){},removeEventListener(){},speaking:false};
Object.defineProperty(window,'speechSynthesis',{value:s,configurable:true});window.SpeechSynthesisUtterance=function(t){this.text=t};});
const p=await c.newPage();await p.goto('file://'+require('path').resolve(__dirname,'../../app/index.html'));await p.waitForTimeout(800);
for(const a of ['=Start','Travel, shopping, small talk','Simple everyday sentences','Food and shopping','Ordering food','Start listening','Practice line by line','Timer only','Next ›']){
 const l=a[0]=='='?p.getByRole('button',{name:a.slice(1),exact:true}):p.getByText(a);await l.first().click();await p.waitForTimeout(600);}
const n=await p.evaluate(()=>__u.length);
const words=await p.evaluate(()=>{const t=__u.at(-1).text;return [...t.matchAll(/\S+/g)].map(m=>m.index)});
for(const [i,ci] of words.entries()){await p.evaluate(ci=>__u.at(-1).onboundary?.({name:'word',charIndex:ci}),ci);await p.waitForTimeout(150);await p.screenshot({path:__dirname+`/../assets/shots/w${i}.png`})}
await p.evaluate(()=>__u.at(-1).onend());await p.waitForTimeout(100);
for(let i=0;i<6;i++){await p.screenshot({path:__dirname+`/../assets/shots/t${i}.png`});await p.waitForTimeout(500)}
console.log(words.length,n);await b.close()})();
