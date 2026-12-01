// Seslendirmeye göre zamanlanmış gerçek oynanış kaydı
const { chromium } = require('playwright'); const open = require('./nav2.js'); const fs = require('fs');
const OUT = process.argv[2]; fs.rmSync(OUT, { recursive: true, force: true }); fs.mkdirSync(OUT + '/f', { recursive: true });
let rs = 777; const rnd = () => { rs = (rs * 1103515245 + 12345) & 0x7fffffff; return rs / 0x7fffffff; };
// [tıklama zamanı, kelime, yazma başlangıcı, yazma bitişi, {harf_index: duraklama_sn}, gönderme zamanı]
const PLAN = [
  ['candy',     6.4, 7.15, {}, 7.5],
  ['mechanic', 11.3, 13.4, { 4: 1.2 }, 14.4],
  ['staff',    17.6, 18.35, {}, 18.6],
  ['nutrition',23.6, 26.4, { 4: 1.4 }, 27.0],
  ['shine',    30.6, 31.3, {}, 32.6],
];
const END = 40.2;
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 390, height: 693 }, deviceScaleFactor: 3 });
  const p = await ctx.newPage();
  await open(p, 4);
  await p.addStyleTag({ content: '.tdot{position:fixed;width:34px;height:34px;margin:-17px 0 0 -17px;border-radius:50%;background:rgba(255,255,255,.55);border:2px solid rgba(0,0,0,.25);pointer-events:none;z-index:99999;transition:opacity .25s,transform .25s}' });
  await p.evaluate(() => { document.addEventListener('pointerdown', e => { const d = document.createElement('div'); d.className = 'tdot'; d.style.left = e.clientX + 'px'; d.style.top = e.clientY + 'px'; document.body.appendChild(d); setTimeout(() => { d.style.opacity = '0'; d.style.transform = 'scale(1.4)'; }, 180); setTimeout(() => d.remove(), 500); }, true); });
  await p.getByText('Kart Dağıtım Oyunu').first().click(); await p.waitForTimeout(800);
  await p.getByText('Kart dağıtım, sincap ve zar atma').click(); await p.waitForTimeout(700);
  await p.getByText('Kart Dağıtım Oyunu').last().click(); await p.waitForTimeout(900);
  await p.evaluate(() => window.scrollTo(0, 0));
  const cdp = await ctx.newCDPSession(p); const frames = []; const ev = []; let t0;
  const now = () => Date.now() / 1000 - t0; const at = async (t) => { const d = t - now(); if (d > 0) await p.waitForTimeout(d * 1000); };
  const mark = (n) => ev.push([+now().toFixed(3), n]);
  cdp.on('Page.screencastFrame', f => { frames.push(f.metadata.timestamp); fs.writeFileSync(`${OUT}/f/${String(frames.length - 1).padStart(5, '0')}.jpg`, Buffer.from(f.data, 'base64')); cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}); });
  t0 = Date.now() / 1000;
  await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 1170, maxHeight: 2079 });
  await at(2.5); mark('tap_level'); await p.getByText('Intermediate').click();
  for (const [k, [w, ts, te, pauses, sub]] of PLAN.entries()) {
    await p.getByText(/dağıtılan türkçe kelime/i).waitFor({ state: 'visible', timeout: 15000 });
    const L = (await p.innerText('body')).split('\n').map(x => x.trim()).filter(Boolean); mark(`card${k + 1}:${L[L.indexOf('DAĞITILAN TÜRKÇE KELİME') + 1]}`);
    await at(ts - 0.35); await p.locator('input:visible').click(); await at(ts); mark('type_start');
    const pauseTot = Object.values(pauses).reduce((a, x) => a + x, 0); const per = (te - ts - pauseTot) / w.length;
    for (let i = 0; i < w.length; i++) { if (pauses[i]) { mark('pause'); await p.waitForTimeout(pauses[i] * 1000); } await p.keyboard.type(w[i]); await p.waitForTimeout(per * 1000 * (0.6 + rnd() * 0.8)); }
    mark('type_end'); await at(sub); await p.keyboard.press('Enter'); mark('submit');
    if (k < PLAN.length - 1) await p.waitForTimeout(600);
  }
  await at(END); mark('end'); await cdp.send('Page.stopScreencast');
  fs.writeFileSync(`${OUT}/frames.json`, JSON.stringify(frames.map(x => x - t0))); fs.writeFileSync(`${OUT}/events.json`, JSON.stringify(ev, null, 1));
  console.log(frames.length, 'frames'); console.log(ev.map(e => e.join(' ')).join('\n')); await b.close();
})();
