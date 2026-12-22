// Part 5: Gerund / Infinitive (anlamı değişen fiiller) — "Sen de dene" sayaçlı, seslendirmeye göre zamanlanmış gerçek kullanım kaydı
const { chromium } = require('playwright'); const open = require('./nav.js'); const fs = require('fs'); const path = require('path');
const OUT = process.argv[2]; const VO = process.argv[3];
fs.rmSync(OUT, { recursive: true, force: true }); fs.mkdirSync(OUT + '/f', { recursive: true });
const dur = {}; const W = {};
for (const f of fs.readdirSync(VO).filter(f => /^s\d\d\.align\.json$/.test(f))) { const k = f.slice(0, 3); const a = JSON.parse(fs.readFileSync(path.join(VO, f)));
  W[k] = a.words.filter(w => w.text.trim()).map(w => ({ t: w.text.trim(), s: w.start, e: w.end })); dur[k] = +require('child_process').execSync(`ffprobe -v error -show_entries format=duration -of csv=p=0 ${path.join(VO, k + '.wav')}`).toString(); }
const wEnd = (k, word) => { const base = word.toLowerCase().replace(/[.!]$/, ''); const ws = W[k].filter(w => w.t.toLowerCase().startsWith(base)); if (!ws.length) throw new Error(k + ' ' + word); return (word.endsWith('.') ? ws[ws.length - 1] : ws[0]).e; };
const CD = 3.0; // "Sen de dene" sayacı
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 390, height: 693 }, deviceScaleFactor: 3 });
  const p = await ctx.newPage(); await open(p, 4);
  await p.addStyleTag({ content: '.tdot{position:fixed;width:34px;height:34px;margin:-17px 0 0 -17px;border-radius:50%;background:rgba(255,255,255,.55);border:2px solid rgba(0,0,0,.25);pointer-events:none;z-index:99999;transition:opacity .25s,transform .25s}' });
  await p.evaluate(() => { document.addEventListener('pointerdown', e => { const d = document.createElement('div'); d.className = 'tdot'; d.style.left = e.clientX + 'px'; d.style.top = e.clientY + 'px'; document.body.appendChild(d); setTimeout(() => { d.style.opacity = '0'; d.style.transform = 'scale(1.4)'; }, 180); setTimeout(() => d.remove(), 500); }, true); });
  await p.mouse.move(-40, -40); await p.waitForTimeout(800);
  const cdp = await ctx.newCDPSession(p); const frames = []; const ev = []; const lines = {}; let t0;
  const now = () => Date.now() / 1000 - t0; const at = async (t) => { const d = t - now(); if (d > 0) await p.waitForTimeout(d * 1000); };
  const mark = (n) => ev.push([+now().toFixed(3), n]); const say = (k, t) => { lines[k] = +t.toFixed(3); return t; };
  const tap = async (t, label, loc) => { await at(t); mark('tap:' + label); await loc.click({ timeout: 5000 }); await p.mouse.move(-40, -40); return now(); };
  cdp.on('Page.screencastFrame', f => { frames.push(f.metadata.timestamp); fs.writeFileSync(`${OUT}/f/${String(frames.length - 1).padStart(5, '0')}.jpg`, Buffer.from(f.data, 'base64')); cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}); });
  t0 = Date.now() / 1000; await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 1170, maxHeight: 2079 });
  // giriş + mini ders
  const s1 = say('s01', 0.3);
  await tap(s1 + wEnd('s01', 'beş!') + 0.15, 'nav', p.getByText('Test', { exact: true }).last());
  await tap(s1 + wEnd('s01', 'infinitive') + 0.1, 'card', p.getByText('Gerund / Infinitive').first());
  await tap(s1 + wEnd('s01', 'fiiller.') - 0.25, 'chip', p.getByText('Anlam değişir', { exact: true }));
  const s2 = say('s02', s1 + dur.s01 + 0.35);
  await tap(s2 + wEnd('s02', 'remember') - 0.1, 'expand', p.getByText('remember', { exact: true }).first());
  const s3 = say('s03', s2 + dur.s02 + 0.3);
  await tap(s3 + wEnd('s03', 'test!') + 0.05, 'start', p.getByText('Boşluk doldurma testi'));
  let c = s3 + dur.s03 + 0.3;
  const opt = (txt) => p.getByRole('button', { name: txt, exact: true });
  const next = async (t, label = 'next') => tap(t, label, p.getByRole('button', { name: /Sonraki soru|Sonucu gör/ }));
  // [soru satırı, (sayaç sonrası satır), çapa kelime, seçilecek şık, tür]
  const plan = [
    ['s04', 's05', 'meeting!', 'meeting', 'ok'], ['s06', null, 'find!', 'to find', 'ok'], ['s07', null, 'talking', 'talking', 'ok'],
    ['s08', null, 'lock!', 'to lock', 'ok'], ['s09', null, 'fixing!', 'fixing', 'ok'], ['s10', null, 'taking!', 'taking', 'ok'],
    ['s11', 's12', 'locking!', 'locking', 'ok'], ['s13', 's14', 'smoking!', 'smoking', 'wrong'], ['s15', null, 'become!', 'to become', 'ok'],
    ['s16', null, 'missing!', 'missing', 'ok'],
  ];
  for (const [k, k2, anchor, pick, kind] of plan) {
    await p.getByRole('button', { name: pick, exact: true }).waitFor({ timeout: 5000 });
    const st = say(k, Math.max(c, now() + (dur[k] < 3.5 ? 0.9 : 0.15))); let ak = k, ast = st;
    if (k2 && kind === 'ok') { const cs = st + dur[k] + 0.1; await at(cs); mark('countdown'); ast = say(k2, cs + CD + 0.15); ak = k2; }
    const tt = await tap(ast + wEnd(ak, anchor) - 0.15, kind + ':' + pick, opt(pick));
    let endLine = ast + dur[ak];
    if (kind === 'wrong') { const s = say(k2, Math.max(endLine + 0.1, tt + 0.55)); endLine = s + dur[k2]; }
    c = await next(Math.max(endLine + 0.25, tt + 0.6), k === 's16' ? 'result' : 'next'); c += 0.25;
  }
  const s17 = say('s17', c + 0.35); const END = s17 + dur.s17 + 0.8; await at(END); mark('end');
  await cdp.send('Page.stopScreencast');
  fs.writeFileSync(`${OUT}/frames.json`, JSON.stringify(frames.map(x => x - t0))); fs.writeFileSync(`${OUT}/events.json`, JSON.stringify(ev, null, 1)); fs.writeFileSync(`${OUT}/place.json`, JSON.stringify(lines, null, 1));
  console.log(frames.length, 'frames, end', END.toFixed(2)); console.log(ev.map(e => e.join(' ')).join('\n')); console.log(JSON.stringify(lines));
  await b.close();
})();
