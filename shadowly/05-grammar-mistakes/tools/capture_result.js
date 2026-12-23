// Uygulamanın gerçek geri bildirim ekranı: mikrofon/tanıma taklit edilir, puan ve işaretlemeyi uygulama kendisi üretir.
const {chromium}=require('playwright'),path=require('path'),fs=require('fs');
(async()=>{const b=await chromium.launch({args:['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream']});
const c=await b.newContext({viewport:{width:390,height:780},deviceScaleFactor:2.5,locale:'en-US',permissions:['microphone']});
await c.addInitScript(()=>{window.__u=[];Object.defineProperty(window,'speechSynthesis',{value:{speak:u=>window.__u.push(u),cancel(){},pause(){},resume(){},getVoices:()=>[],addEventListener(){},removeEventListener(){}},configurable:true});window.SpeechSynthesisUtterance=function(t){this.text=t};
window.SpeechRecognition=window.webkitSpeechRecognition=class{start(){window.__rec=this}stop(){setTimeout(()=>this.onend&&this.onend(),30)}abort(){}};
localStorage.setItem('shadowly.v1',JSON.stringify({goal:20,focus:{track:'general',level:'B1'},fav:[],lastStep:1,saveVoice:true,lastSid:null,completed:[],theme:'night',slow:false,pro:false,micConsent:false,attempts:[]}))});
const p=await c.newPage();await p.goto('file://'+path.resolve(__dirname,'../../app/index.html'));await p.waitForTimeout(900);
const click=async(n)=>{await p.getByText(n,{exact:true}).first().click();await p.waitForTimeout(600)};
await p.getByRole('button',{name:'Library',exact:true}).click();await p.waitForTimeout(500);
await p.getByPlaceholder(/Search/).fill('Lost luggage');await p.waitForTimeout(600);
await p.getByText('Lost luggage',{exact:true}).first().click();await p.waitForTimeout(600);
for(const n of ['Start listening','Practice line by line','Allow and start'])await click(n);
for(let i=0;i<6&&(await p.evaluate(()=>__u.at(-1).text))!=="Excuse me, my suitcase didn't arrive.";i++){await p.getByText('Next ›').click();await p.waitForTimeout(700)}
console.log('LINE',await p.evaluate(()=>__u.at(-1).text));
const attempt=async(said,name)=>{await p.evaluate(()=>__u.at(-1).onend());await p.waitForTimeout(500);
 await p.evaluate(t=>{const r=[{transcript:t,confidence:0.92}];r.isFinal=true;__rec.onresult({resultIndex:0,results:[r]})},said);
 await p.waitForSelector('button.w',{timeout:20000});await p.getByText('Auto-advance').click().catch(()=>{});await p.waitForTimeout(400);await p.evaluate(()=>document.querySelectorAll("div").forEach(d=>{if(!d.children.length&&d.textContent.startsWith("This number shows"))d.style.display="none"}));await p.screenshot({path:path.resolve(__dirname,`../assets/${name}.png`)});
 const info=await p.evaluate(()=>({text:document.body.innerText.replace(/\n+/g,' | ').slice(0,700),words:[...document.querySelectorAll('button.w')].map(e=>[e.textContent,e.className,e.getBoundingClientRect().toJSON()])}));
 console.log(name,info.text,info.words.map(w=>w[0]+':'+w[1]).join(' '));return info};
const bad=await attempt('Excuse me my suitcase not arrived','bad');
const again=p.getByRole('button',{name:/Try again|Listen again/}).first();await again.click();await p.waitForTimeout(700);
const good=await attempt("Excuse me, my suitcase didn't arrive.",'good');
fs.writeFileSync(path.resolve(__dirname,'../data/result.json'),JSON.stringify({bad,good}));await b.close()})();
