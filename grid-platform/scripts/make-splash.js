const {chromium}=require('playwright'); const fs=require('fs'); const path=require('path'); const root=path.resolve(__dirname,'..');
(async()=>{ const b=await chromium.launch(); const p=await b.newPage({viewport:{width:2732,height:2732}});
 const icon='data:image/png;base64,'+fs.readFileSync(path.join(root,'resources/icon-only.png')).toString('base64');
 await p.setContent(`<body style="margin:0;width:2732px;height:2732px;background:radial-gradient(ellipse at 50% 30%,#14306b,#050a14 70%);display:flex;flex-direction:column;align-items:center;justify-content:center;gap:90px;font-family:system-ui,sans-serif"><img src="${icon}" style="width:760px;height:760px;border-radius:170px;box-shadow:0 0 160px #2f7bff88"><div style="color:#fff;font-size:150px;font-weight:800;text-shadow:0 0 50px #4aa3ff">Pipe &amp; Ball</div></body>`);
 await p.waitForTimeout(300);
 for(const n of ['splash.png','splash-dark.png']) await p.screenshot({path:path.join(root,'resources',n)});
 await b.close(); console.log('splash hazır'); })();
