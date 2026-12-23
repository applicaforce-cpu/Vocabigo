// b-b1-1 gölgeleme ekranı (İngilizce arayüz), "Speak along" düğmesinin yeri data/button.json'a yazılır
const {chromium}=require('playwright'),path=require('path'),fs=require('fs');
(async()=>{const b=await chromium.launch();const c=await b.newContext({viewport:{width:390,height:780},deviceScaleFactor:2.5,locale:'en-US'});
await c.addInitScript(()=>{Object.defineProperty(window,'speechSynthesis',{value:{speak(){},cancel(){},pause(){},resume(){},getVoices:()=>[],addEventListener(){},removeEventListener(){}},configurable:true});window.SpeechSynthesisUtterance=function(t){this.text=t};
if(!localStorage.getItem('shadowly.v1'))localStorage.setItem('shadowly.v1',JSON.stringify({goal:20,focus:{track:'business',level:'B1'},fav:[],lastStep:1,saveVoice:true,lastSid:null,completed:[],theme:'night',slow:false,pro:false,micConsent:false,attempts:[]}))});
const p=await c.newPage();await p.goto('file://'+path.resolve(__dirname,'../../app/index.html'));await p.waitForTimeout(900);
await p.getByRole('button',{name:'Library',exact:true}).click();await p.waitForTimeout(500);
await p.getByPlaceholder(/Search/).fill('Weekly team meeting');await p.waitForTimeout(500);
await p.getByText('Weekly team meeting').first().click();await p.waitForTimeout(600);
for(const n of ['Start listening','Practice line by line','Timer only']){await p.getByText(n).first().click();await p.waitForTimeout(600)}
await p.getByText('Next ›').click();await p.waitForTimeout(500);
const box=await p.getByRole('button',{name:'Loop',exact:true}).boundingBox();
await p.getByRole('button',{name:'Loop',exact:true}).click();await p.waitForTimeout(500);
await p.screenshot({path:path.resolve(__dirname,'../assets/app.png')});
fs.writeFileSync(path.resolve(__dirname,'../data/button.json'),JSON.stringify(box));console.log(box);await b.close()})();
