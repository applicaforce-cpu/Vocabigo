// Part 8: Kelime Kaydır → Sınava Göre Listeler → YDS / YÖKDİL; her kartta 🔊 telaffuz, sonra sağa (Öğrenildi) / sola (Öğrenilmedi) kaydırma
// Kullanım: node tools/record_gameplay.js <çıktı klasörü> <vo klasörü>
// Uygulama: uygulama-build-tam, http://localhost:8767 (tools/nav.js)
const { chromium } = require('playwright'); const open = require('./nav.js'); const fs = require('fs'); const path = require('path');
const OUT = process.argv[2]; const VO = process.argv[3];
fs.rmSync(OUT, { recursive: true, force: true }); fs.mkdirSync(OUT + '/f', { recursive: true });
const dur = {}; const W = {};
for (const f of fs.readdirSync(VO).filter(f => f.endsWith('.align.json'))) { const k = f.split('.')[0]; const a = JSON.parse(fs.readFileSync(path.join(VO, f)));
  W[k] = a.words.map(w => ({ t: w.text.trim(), s: w.start, e: w.end })); dur[k] = +require('child_process').execSync(`ffprobe -v error -show_entries format=duration -of csv=p=0 ${path.join(VO, k + '.wav')}`).toString(); }
const wAt = (k, word, which = 'e') => { const ws = W[k].filter(w => w.t.toLowerCase().startsWith(word.toLowerCase())); if (!ws.length) throw new Error(k + ' ' + word); return ws[0][which]; };
// kartlar uygulamadaki sırayla; dir: +1 sağa (Öğrenildi), -1 sola (Öğrenilmedi)
const CARDS = [['subject to', 1], ['adversely affect', 1], ['arise', -1], ['comprehensive', 1], ['absorb', -1], ['accordingly', 1]];
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 390, height: 693 }, deviceScaleFactor: 3 });
  const p = await ctx.newPage(); await open(p, 4);
  await p.addStyleTag({ content: '.tdot{position:fixed;width:34px;height:34px;margin:-17px 0 0 -17px;border-radius:50%;background:rgba(255,255,255,.55);border:2px solid rgba(0,0,0,.25);pointer-events:none;z-index:99999;transition:opacity .25s,transform .25s}' });
  // dokunma noktası; sürüklemede parmağı takip eder
  await p.evaluate(() => { let cur = null;
    document.addEventListener('pointerdown', e => { const d = document.createElement('div'); d.className = 'tdot'; d.style.left = e.clientX + 'px'; d.style.top = e.clientY + 'px'; document.body.appendChild(d); cur = d; }, true);
    document.addEventListener('pointermove', e => { if (cur) { cur.style.left = e.clientX + 'px'; cur.style.top = e.clientY + 'px'; } }, true);
    document.addEventListener('pointerup', () => { const d = cur; cur = null; if (!d) return; setTimeout(() => { d.style.opacity = '0'; d.style.transform = 'scale(1.4)'; }, 120); setTimeout(() => d.remove(), 450); }, true); });
  await p.mouse.move(-40, -40); await p.waitForTimeout(800);
  const cdp = await ctx.newCDPSession(p); const frames = []; const ev = []; const lines = {}; let t0;
  const now = () => Date.now() / 1000 - t0; const at = async (t) => { const d = t - now(); if (d > 0) await p.waitForTimeout(d * 1000); };
  const mark = (n) => ev.push([+now().toFixed(3), n]); const say = (k, t) => { lines[k] = +t.toFixed(3); return t; };
  const tap = async (t, label, loc) => { await at(t); mark('tap:' + label); await loc.click({ timeout: 5000 }); await p.mouse.move(-40, -40); return now(); };
  const swipe = async (t, label, dir) => { await at(t); mark('swipe:' + label); await p.mouse.move(195, 420); await p.mouse.down();
    for (let k = 1; k <= 12; k++) { await p.mouse.move(195 + dir * 22 * k, 420 - 3 * k); await p.waitForTimeout(16); } await p.mouse.up(); await p.mouse.move(-40, -40); return now(); };
  cdp.on('Page.screencastFrame', f => { frames.push(f.metadata.timestamp); fs.writeFileSync(`${OUT}/f/${String(frames.length - 1).padStart(5, '0')}.jpg`, Buffer.from(f.data, 'base64')); cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}); });
  t0 = Date.now() / 1000; await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 1170, maxHeight: 2079 });

  // kanca sırasında YDS listesine gidilir
  const h = say('h01', 0.4);
  await tap(h + wAt('h01', 'kelimelerini', 's'), 'nav', p.getByText('Kaydır', { exact: true }).last());
  await tap(h + wAt('h01', 'TikTok', 's'), 'list', p.getByText('Sınava Göre Listeler').first());
  await tap(h + wAt('h01', 'ezberliyorum', 's'), 'open', p.getByText(/Kart Aç/).first());
  await p.getByText('subject to', { exact: true }).first().waitFor({ timeout: 6000 }); mark('deck');
  let c = Math.max(h + dur.h01 + 0.25, now() + 0.3);

  for (let i = 0; i < CARDS.length; i++) {
    const [word, dir] = CARDS[i]; const n = i + 1;
    await p.getByText(word, { exact: true }).first().waitFor({ timeout: 6000 });
    const tt = await tap(c, 'listen:' + word, p.locator('button[title="Telaffuzu Dinle"]:visible').first());
    const sp = say('p' + n, tt + 0.2);
    const sc = say('c' + n, sp + dur['p' + n] + 0.2);
    // kaydırma: son kelimede ("sağa!", "attım.", "alıyorum.") parmak hareket eder
    const last = W['c' + n][W['c' + n].length - 1];
    const ts = await swipe(sc + last.s, (dir > 0 ? 'right:' : 'left:') + word, dir);
    c = Math.max(sc + dur['c' + n] + 0.15, ts + 0.55);
  }
  const se = say('e01', c);
  const END = se + dur.e01 + 0.3; await at(END); mark('end');
  await cdp.send('Page.stopScreencast');
  fs.writeFileSync(`${OUT}/frames.json`, JSON.stringify(frames.map(x => x - t0))); fs.writeFileSync(`${OUT}/events.json`, JSON.stringify(ev, null, 1)); fs.writeFileSync(`${OUT}/place.json`, JSON.stringify(lines, null, 1));
  console.log(frames.length, 'frames, end', END.toFixed(2)); console.log(ev.map(e => e.join(' ')).join('\n')); console.log(JSON.stringify(lines));
  await b.close();
})();
