// Gerçek oynanış kaydı: CDP screencast (1170x2079) + olay zaman çizelgesi
const { chromium } = require('playwright'); const open = require('./nav2.js'); const fs = require('fs');
const OUT = process.argv[2]; fs.rmSync(OUT, { recursive: true, force: true }); fs.mkdirSync(OUT + '/f', { recursive: true });
let rs = 12345; const rnd = () => { rs = (rs * 1103515245 + 12345) & 0x7fffffff; return rs / 0x7fffffff; };
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 390, height: 693 }, deviceScaleFactor: 3, hasTouch: false });
  const p = await ctx.newPage();
  await open(p, 4);
  // dokunma göstergesi (Android "dokunmaları göster" gibi)
  await p.addStyleTag({ content: '.tdot{position:fixed;width:34px;height:34px;margin:-17px 0 0 -17px;border-radius:50%;background:rgba(255,255,255,.55);border:2px solid rgba(0,0,0,.25);pointer-events:none;z-index:99999;transition:opacity .25s,transform .25s}' });
  await p.evaluate(() => { document.addEventListener('pointerdown', e => { const d = document.createElement('div'); d.className = 'tdot'; d.style.left = e.clientX + 'px'; d.style.top = e.clientY + 'px'; document.body.appendChild(d); setTimeout(() => { d.style.opacity = '0'; d.style.transform = 'scale(1.4)'; }, 180); setTimeout(() => d.remove(), 500); }, true); });
  await p.getByText('Kart Dağıtım Oyunu').first().click(); await p.waitForTimeout(800);
  await p.getByText('Kart dağıtım, sincap ve zar atma').click(); await p.waitForTimeout(700);
  await p.getByText('Kart Dağıtım Oyunu').last().click(); await p.waitForTimeout(900);
  await p.evaluate(() => window.scrollTo(0, 0));

  const cdp = await ctx.newCDPSession(p); const frames = []; let t0 = null; const ev = [];
  const now = () => Date.now() / 1000 - t0;
  cdp.on('Page.screencastFrame', async f => { const ts = f.metadata.timestamp; const i = frames.length; frames.push(ts); fs.writeFileSync(`${OUT}/f/${String(i).padStart(5, '0')}.jpg`, Buffer.from(f.data, 'base64')); cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}); });
  t0 = Date.now() / 1000;
  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 1170, maxHeight: 2079, everyNthFrame: 1 });
  const mark = (name) => { ev.push([+now().toFixed(3), name]); };
  // 0.3 sn hareketsiz bekle ki ilk kare ekran olsun
  await p.waitForTimeout(2500);
  mark('tap_level'); await p.getByText('Intermediate').click(); await p.waitForTimeout(300);
  await p.evaluate(() => window.scrollTo({ top: 205, behavior: 'smooth' }));
  const input = () => p.locator('input:visible');
  async function typeWord(w, pauses = {}) { await input().click(); await p.waitForTimeout(250); mark('type_start');
    for (let i = 0; i < w.length; i++) { if (pauses[i]) { mark('pause'); await p.waitForTimeout(pauses[i]); } await p.keyboard.type(w[i]); await p.waitForTimeout(90 + rnd() * 150); }
    mark('type_end'); await p.waitForTimeout(250 + rnd() * 200); await p.keyboard.press('Enter'); mark('submit'); }
  const plan = [
    { w: 'candy', think: 1800 },
    { w: 'mechanic', think: 1400, pauses: { 4: 900 } },
    { w: 'staff', think: 900 },
    { w: 'nutrition', think: 1900, pauses: { 4: 1100 } },
    { w: 'shine', think: 1500 },
  ];
  for (const [k, c] of plan.entries()) {
    await p.getByText(/dağıtılan türkçe kelime/i).waitFor({ state: 'visible', timeout: 10000 });
    const L = (await p.innerText('body')).split('\n').map(x => x.trim()).filter(Boolean); mark('card' + (k + 1) + ':' + L[L.indexOf('DAĞITILAN TÜRKÇE KELİME') + 1]);
    await p.waitForTimeout(c.think);
    await typeWord(c.w, c.pauses || {});
    await p.waitForTimeout(400); mark('result');
    if (k < plan.length - 1) await p.waitForTimeout(500);
  }
  await p.waitForTimeout(3200); mark('end');
  await cdp.send('Page.stopScreencast');
  fs.writeFileSync(`${OUT}/frames.json`, JSON.stringify(frames.map(x => x - t0)));
  fs.writeFileSync(`${OUT}/events.json`, JSON.stringify(ev, null, 1));
  console.log(frames.length, 'frames'); console.log(ev.map(e => e.join(' ')).join('\n'));
  await b.close();
})();
