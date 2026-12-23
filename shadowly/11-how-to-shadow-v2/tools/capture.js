// Uygulama turu ekranları (İngilizce arayüz). Mikrofon/tanıma taklit edilir; puan ve işaretleri uygulama üretir.
const {chromium}=require('playwright'),path=require('path');
const out=n=>path.resolve(__dirname,`../assets/s/${n}.png`), app='file://'+path.resolve(__dirname,'../../app/index.html');
const init=preset=>`window.__u=[];Object.defineProperty(window,'speechSynthesis',{value:{speak:u=>window.__u.push(u),cancel(){},pause(){},resume(){},getVoices:()=>[],addEventListener(){},removeEventListener(){}},configurable:true});window.SpeechSynthesisUtterance=function(t){this.text=t};
window.SpeechRecognition=window.webkitSpeechRecognition=class{start(){window.__rec=this}stop(){setTimeout(()=>this.onend&&this.onend(),30)}abort(){}};
${preset?`if(!localStorage.getItem('shadowly.v1'))localStorage.setItem('shadowly.v1',JSON.stringify({goal:20,focus:{track:'general',level:'A2'},fav:[],lastStep:1,saveVoice:true,lastSid:null,completed:[],theme:'night',slow:false,pro:false,micConsent:false,attempts:[]}));`:''}`;
(async()=>{const b=await chromium.launch({args:['--use-fake-ui-for-media-stream','--use-fake-device-for-media-stream']});
const open=async preset=>{const c=await b.newContext({viewport:{width:390,height:780},deviceScaleFactor:2.5,locale:'en-US',permissions:['microphone']});await c.addInitScript(init(preset));const p=await c.newPage();await p.goto(app);await p.waitForTimeout(900);return p};
const p=await open(true);const LINE="I'm visiting my grandmother on Saturday.";
const click=async n=>{await p.getByText(n,{exact:true}).first().click();await p.waitForTimeout(700)};
await p.getByRole('button',{name:'Library',exact:true}).click();await p.waitForTimeout(500);await p.getByPlaceholder(/Search/).fill('Weekend plans');await p.waitForTimeout(600);await p.getByText('Weekend plans',{exact:true}).first().click();await p.waitForTimeout(700);
await click('Start listening');await p.screenshot({path:out('listen')});await click('Practice line by line');await click('Allow and start');
for(let i=0;i<7&&(await p.evaluate(()=>__u.at(-1).text))!==LINE;i++){await p.getByText('Next ›').click();await p.waitForTimeout(700)}
await p.getByRole('button',{name:'Loop',exact:true}).click();await p.waitForTimeout(600);await p.screenshot({path:out('loop')});await p.getByRole('button',{name:'Loop on'}).click();await p.waitForTimeout(600);
const attempt=async(said,name)=>{await p.evaluate(()=>__u.at(-1).onend());await p.waitForTimeout(500);
 await p.evaluate(t=>{const r=[{transcript:t,confidence:0.92}];r.isFinal=true;__rec.onresult({resultIndex:0,results:[r]})},said);
 await p.waitForSelector('button.w',{timeout:25000});await p.getByText('Auto-advance').click().catch(()=>{});await p.waitForTimeout(400);await p.evaluate(()=>document.querySelectorAll('div').forEach(d=>{if(!d.children.length&&d.textContent.startsWith('This number shows'))d.style.display='none'}));await p.screenshot({path:out(name)});
 console.log(name,(await p.innerText('body')).replace(/\n+/g,' | ').slice(0,260))};
await attempt('I visit my grandmother in Saturday','bad');
await p.getByRole('button',{name:/Try again|Listen again/}).first().click();await p.waitForTimeout(700);await attempt(LINE,'good');await b.close()})();
