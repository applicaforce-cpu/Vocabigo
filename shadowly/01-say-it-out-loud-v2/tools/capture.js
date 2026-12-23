const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const c=await b.newContext({viewport:{width:390,height:780},deviceScaleFactor:2.5,locale:'en-US'});
await c.addInitScript(()=>{window.__u=[];const s={speak:u=>window.__u.push(u),cancel(){},pause(){},resume(){},getVoices:()=>[],addEventListener(){},removeEventListener(){},speaking:false};
Object.defineProperty(window,'speechSynthesis',{value:s,configurable:true});window.SpeechSynthesisUtterance=function(t){this.text=t};});
const p=await c.newPage();await p.goto('file://'+require('path').resolve(__dirname,'../../app/index.html'));await p.waitForTimeout(800);
for(const a of ['=Start','Travel, shopping, small talk','Simple everyday sentences','Food and shopping','Ordering food','Start listening','Practice line by line','Timer only']){
 const l=a[0]=='='?p.getByRole('button',{name:a.slice(1),exact:true}):p.getByText(a);await l.first().click();await p.waitForTimeout(600);}
const shot=n=>p.screenshot({path:__dirname+`/../assets/shots/${n}.png`});
for(let i=1;i<=6;i++){
 await p.waitForTimeout(400);await shot(`l${i}`);console.log(i,await p.evaluate(()=>__u.at(-1).text));
 await p.evaluate(()=>__u.at(-1).onend());await p.waitForTimeout(60);
 if(i%2==0)for(let k=0;k<5;k++){await shot(`l${i}t${k}`);await p.waitForTimeout(500)}
 if(i<6)await p.getByText('Next ›').click();
}
await b.close()})();
