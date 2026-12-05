// Tuzak videosu: Defterim'de "inher" araması -> inherit / inherent önerileri, 🔊 telaffuz, sonunda ikisi de "Listeme Ekle"
// Kullanım: node tools/record_gameplay.js <çıktı klasörü> <vo klasörü>   (uygulama: http://localhost:8767)
const { chromium } = require('playwright'); const open = require('./nav.js'); const fs = require('fs'); const path = require('path');
const OUT = process.argv[2]; const VO = process.argv[3];
fs.rmSync(OUT, { recursive: true, force: true }); fs.mkdirSync(OUT + '/f', { recursive: true });
const dur = {}; const W = {};
for (const f of fs.readdirSync(VO).filter(f => f.endsWith('.align.json'))) { const k = f.split('.')[0];
  W[k] = JSON.parse(fs.readFileSync(path.join(VO, f))).words.map(w => ({ t: w.text.trim(), s: w.start, e: w.end }));
  dur[k] = +require('child_process').execSync(`ffprobe -v error -show_entries format=duration -of csv=p=0 ${path.join(VO, k + '.wav')}`).toString(); }
const wAt = (k, word, which = 's') => { const ws = W[k].filter(w => w.t.toLowerCase().startsWith(word.toLowerCase())); if (!ws.length) throw new Error(k + ' ' + word); return ws[0][which]; };
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 390, height: 693 }, deviceScaleFactor: 3 });
  const p = await ctx.newPage(); await open(p, 4);
  await p.getByText('Defterim', { exact: true }).last().click(); await p.waitForTimeout(900);
  await p.addStyleTag({ content: '.tdot{position:fixed;width:34px;height:34px;margin:-17px 0 0 -17px;border-radius:50%;background:rgba(255,255,255,.55);border:2px solid rgba(0,0,0,.25);pointer-events:none;z-index:99999;transition:opacity .25s,transform .25s}' });
  await p.evaluate(() => { document.addEventListener('pointerdown', e => { const d = document.createElement('div'); d.className = 'tdot'; d.style.left = e.clientX + 'px'; d.style.top = e.clientY + 'px'; document.body.appendChild(d); setTimeout(() => { d.style.opacity = '0'; d.style.transform = 'scale(1.4)'; }, 180); setTimeout(() => d.remove(), 500); }, true); });
  await p.mouse.move(-40, -40); await p.waitForTimeout(600);
  const cdp = await ctx.newCDPSession(p); const frames = []; const ev = []; const lines = {}; let t0;
  const now = () => Date.now() / 1000 - t0; const at = async (t) => { const d = t - now(); if (d > 0) await p.waitForTimeout(d * 1000); };
  const mark = (n) => ev.push([+now().toFixed(3), n]); const say = (k, t) => { lines[k] = +t.toFixed(3); return t; };
  const tap = async (t, label, loc) => { await at(t); mark('tap:' + label); await loc.click({ timeout: 5000 }); await p.mouse.move(-40, -40); return now(); };
  const row = (w) => p.locator('div.py-3').filter({ has: p.getByText(w, { exact: true }) }).first();
  cdp.on('Page.screencastFrame', f => { frames.push(f.metadata.timestamp); fs.writeFileSync(`${OUT}/f/${String(frames.length - 1).padStart(5, '0')}.jpg`, Buffer.from(f.data, 'base64')); cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}); });
  t0 = Date.now() / 1000; await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 1170, maxHeight: 2079 });

  const s1 = say('s01', 0.4);
  const s2 = say('s02', s1 + dur.s01 + 0.35);
  // "geliyormuş"ta arama kutusu, ardından "inher" yazılır
  await tap(s2 + wAt('s02', 'aynı'), 'search', p.getByPlaceholder(/İngilizce veya Türkçe/));
  await at(s2 + wAt('s02', 'geliyormuş')); mark('type');
  for (const ch of 'inher') { await p.keyboard.type(ch); mark('key:' + ch); await p.waitForTimeout(110); }
  await row('inherent').waitFor({ timeout: 5000 }); mark('results');
  // inherit: uygulamanın telaffuzu, anlatım, örnek cümle
  const t1 = await tap(s2 + dur.s02 + 0.3, 'listen:inherit', row('inherit').locator('button[title="Telaffuz dinle"]'));
  const sp1 = say('p1', t1 + 0.2); const s3 = say('s03', sp1 + dur.p1 + 0.2); const se1 = say('e1', s3 + dur.s03 + 0.25);
  // inherent
  const t2 = await tap(se1 + dur.e1 + 0.45, 'listen:inherent', row('inherent').locator('button[title="Telaffuz dinle"]'));
  const sp2 = say('p2', t2 + 0.2); const s4 = say('s04', sp2 + dur.p2 + 0.2); const se2 = say('e2', s4 + dur.s04 + 0.25);
  const s5 = say('s05', se2 + dur.e2 + 0.2);
  const s6 = say('s06', s5 + dur.s05 + 0.4);
  const s7 = say('s07', s6 + dur.s06 + 0.35);
  // "kaydet": ikisini de listeye ekle
  await tap(s7 + wAt('s07', 'kaydet') - 0.1, 'add:inherit', row('inherit').getByRole('button', { name: /Listeme Ekle/ }));
  await tap(s7 + wAt('s07', 'kaydet') + 0.55, 'add:inherent', row('inherent').getByRole('button', { name: /Listeme Ekle/ }));
  const END = s7 + dur.s07 + 0.3; await at(END); mark('end');
  await cdp.send('Page.stopScreencast');
  fs.writeFileSync(`${OUT}/frames.json`, JSON.stringify(frames.map(x => x - t0))); fs.writeFileSync(`${OUT}/events.json`, JSON.stringify(ev, null, 1)); fs.writeFileSync(`${OUT}/place.json`, JSON.stringify(lines, null, 1));
  console.log(frames.length, 'frames, end', END.toFixed(2)); console.log(ev.map(e => e.join(' ')).join('\n')); console.log(JSON.stringify(lines));
  await b.close();
})();
