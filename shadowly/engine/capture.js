// Ortak gerçek-uygulama yakalama:  node engine/capture.js '<json>'
// {dir, track, level, pro, title, line, bad}  -> assets/s/{listen,loop,bad,good}.png  (mikrofon taklit; puanı uygulama üretir)
const {chromium}=require('playwright'),path=require('path'),C=JSON.parse(process.argv[2]);
const out=n=>path.resolve(C.dir,`assets/s/${n}.png`), app='file://'+path.resolve(__dirname,'../app/index.html');
const init=`window.__u=[];Object.defineProperty(window,'speechSynthesis',{value:{speak:u=>window.__u.push(u),cancel(){},pause(){},resume(){},getVoices:()=>[],addEventListener(){},removeEventListener(){}},configurable:true});window.SpeechSynthesisUtterance=function(t){this.text=t};
window.SpeechRecognition=window.webkitSpeechRecognition=class{start(){window.__rec=this}stop(){setTimeout(()=>this.onend&&this.onend(),30)}abort(){}};
if(!localStorage.getItem('shadowly.v1'))localStorage.setItem('shadowly.v1',JSON.stringify({goal:20,focus:{track:'${C.track}',level:'${C.level}'},fav:[],lastStep:1,saveVoice:true,lastSid:null,completed:[],theme:'night',slow:false,pro:${!!C.pro},micConsent:false,attempts:[]}));`;
(async()=>{const b=await chromium.launch({args:['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream']});
const c=await b.newContext({viewport:{width:390,height:780},deviceScaleFactor:2.5,locale:'en-US',permissions:['microphone']});await c.addInitScript(init);const p=await c.newPage();await p.goto(app);await p.waitForTimeout(900);
const click=async n=>{await p.getByText(n,{exact:true}).first().click();await p.waitForTimeout(700)};
// okunmayan küçük uyarılar ve "Common pitfalls" bölümü videoda gizlenir
const tidy=()=>p.evaluate(()=>{document.querySelectorAll('div,p,span').forEach(d=>{const t=d.textContent.trim();if(t.startsWith('This number shows')&&!d.children.length)d.style.display='none';
 if(t.startsWith('Common pitfalls')&&d.children.length<2){d.style.display='none';let n=d.nextElementSibling;while(n&&n.textContent.includes('·')){n.style.display='none';n=n.nextElementSibling}}})});
await p.getByRole('button',{name:'Library',exact:true}).click();await p.waitForTimeout(500);await p.getByPlaceholder(/Search/).fill(C.title);await p.waitForTimeout(600);await p.getByText(C.title,{exact:true}).first().click();await p.waitForTimeout(700);
await click('Start listening');await p.screenshot({path:out('listen')});await click('Practice line by line');await click('Allow and start');
for(let i=0;i<8&&(await p.evaluate(()=>__u.at(-1).text))!==C.line;i++){await p.getByText('Next ›').click();await p.waitForTimeout(700)}
await p.getByRole('button',{name:'Loop',exact:true}).click();await p.waitForTimeout(600);if(C.slow){await click('0.8x')}await p.screenshot({path:out('loop')});await p.getByRole('button',{name:'Loop on'}).click();await p.waitForTimeout(600);
const attempt=async(said,name)=>{await p.evaluate(()=>__u.at(-1).onend());await p.waitForTimeout(500);
 await p.evaluate(t=>{const r=[{transcript:t,confidence:0.92}];r.isFinal=true;__rec.onresult({resultIndex:0,results:[r]})},said);
 await p.waitForSelector('button.w',{timeout:25000});await p.getByText('Auto-advance').click().catch(()=>{});await p.waitForTimeout(400);await tidy();await p.screenshot({path:out(name)});
 console.log(name,(await p.innerText('body')).replace(/\n+/g,' | ').slice(0,200))};
if(C.bad){await attempt(C.bad,'bad');await p.getByRole('button',{name:/Try again|Listen again/}).first().click();await p.waitForTimeout(700)}
await attempt(C.line,'good');await b.close()})();
