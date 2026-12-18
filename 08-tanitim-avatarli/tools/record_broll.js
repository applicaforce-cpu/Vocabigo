// Tanıtım için B-roll: Seviye listeleri, Kelime Kaydır (reels gibi), Öğrenilmedi → Defterim → Testi Çöz
const { chromium } = require('playwright'); const open = require('./nav.js'); const fs = require('fs');
const OUT = process.argv[2]; fs.rmSync(OUT, { recursive: true, force: true }); fs.mkdirSync(OUT + '/f', { recursive: true });
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 390, height: 693 }, deviceScaleFactor: 3, hasTouch: true });
  const p = await ctx.newPage(); await open(p, 4);
  await p.addStyleTag({ content: '.tdot{position:fixed;width:34px;height:34px;margin:-17px 0 0 -17px;border-radius:50%;background:rgba(255,255,255,.55);border:2px solid rgba(0,0,0,.25);pointer-events:none;z-index:99999;transition:opacity .25s,transform .25s}' });
  await p.evaluate(() => { let d = null; document.addEventListener('pointerdown', e => { d = document.createElement('div'); d.className = 'tdot'; d.style.left = e.clientX + 'px'; d.style.top = e.clientY + 'px'; document.body.appendChild(d); }, true);
    document.addEventListener('pointermove', e => { if (d && e.buttons) { d.style.left = e.clientX + 'px'; d.style.top = e.clientY + 'px'; } }, true);
    document.addEventListener('pointerup', () => { const x = d; d = null; if (!x) return; x.style.opacity = '0'; x.style.transform = 'scale(1.4)'; setTimeout(() => x.remove(), 400); }, true); });
  await p.mouse.move(-40, -40); await p.waitForTimeout(600);
  const cdp = await ctx.newCDPSession(p); const frames = []; const ev = []; let t0;
  const now = () => Date.now() / 1000 - t0; const mark = n => ev.push([+now().toFixed(3), n]);
  const tap = async (label, loc, wait) => { mark('tap:' + label); await loc.click({ timeout: 5000 }); await p.mouse.move(-40, -40); await p.waitForTimeout(wait); };
  const swipe = async (y1, y2, wait) => { mark('swipe'); await p.mouse.move(195, y1); await p.mouse.down(); for (let k = 1; k <= 12; k++) { await p.mouse.move(195, y1 + (y2 - y1) * k / 12); await p.waitForTimeout(16); } await p.mouse.up(); await p.mouse.move(-40, -40); await p.waitForTimeout(wait); };
  cdp.on('Page.screencastFrame', f => { frames.push(f.metadata.timestamp); fs.writeFileSync(`${OUT}/f/${String(frames.length - 1).padStart(5, '0')}.jpg`, Buffer.from(f.data, 'base64')); cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}); });
  t0 = Date.now() / 1000; await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 1170, maxHeight: 2079 });
  await p.waitForTimeout(500);
  await tap('kaydir', p.getByText('Kaydır', { exact: true }).last(), 900);
  await tap('seviye', p.getByText('Seviyelere Göre Listeler', { exact: true }).first(), 2200);
  await tap('b1', p.getByText('Orta', { exact: true }).first(), 1300);
  await swipe(520, 160, 650); await swipe(520, 160, 650); await swipe(520, 160, 1200);
  for (let i = 1; i <= 4; i++) await tap('bilmedim' + i, p.getByRole('button', { name: /Öğrenilmedi$/ }).first(), i < 4 ? 750 : 1000);
  await tap('defter', p.getByText('Defterim', { exact: true }).last(), 2000);
  await tap('testicoz', p.getByRole('button', { name: /Testi Çöz/ }).first(), 2500);
  mark('end'); await cdp.send('Page.stopScreencast');
  fs.writeFileSync(`${OUT}/frames.json`, JSON.stringify(frames.map(x => x - t0))); fs.writeFileSync(`${OUT}/events.json`, JSON.stringify(ev, null, 1));
  console.log(frames.length, 'frames'); console.log(ev.map(e => e.join(' ')).join('\n')); await b.close();
})();
