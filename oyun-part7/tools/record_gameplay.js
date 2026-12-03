// Part 7: Zar Atma Oyunu (Tam Zar, A1–C2) — iki zar, 5 aşama; seslendirmeye göre zamanlanmış gerçek kullanım kaydı
// Kullanım: node tools/record_gameplay.js <çıktı klasörü> <vo klasörü>
// Uygulama: uygulama-build-tam, http://localhost:8767 (tools/nav.js)
const { chromium } = require('playwright'); const open = require('./nav.js'); const fs = require('fs'); const path = require('path');
const OUT = process.argv[2]; const VO = process.argv[3];
fs.rmSync(OUT, { recursive: true, force: true }); fs.mkdirSync(OUT + '/f', { recursive: true });
const dur = {}; const W = {};
for (const f of fs.readdirSync(VO).filter(f => /^z\d\d[a-z]?\.align\.json$/.test(f))) { const k = f.split('.')[0]; const a = JSON.parse(fs.readFileSync(path.join(VO, f)));
  W[k] = a.words.map(w => ({ t: w.text.trim(), s: w.start, e: w.end })); dur[k] = +require('child_process').execSync(`ffprobe -v error -show_entries format=duration -of csv=p=0 ${path.join(VO, k + '.wav')}`).toString(); }
const wAt = (k, word, which = 'e') => { const base = word.toLowerCase(); const ws = W[k].filter(w => w.t.toLowerCase().startsWith(base)); if (!ws.length) throw new Error(k + ' ' + word); return ws[0][which]; };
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
  const glide = async (t, label, loc, block = 'center') => { await at(t); mark('scroll:' + label); await loc.evaluate((el, bl) => el.scrollIntoView({ behavior: 'smooth', block: bl }), block); await p.waitForTimeout(450); };
  const opt = (txt) => p.getByText(new RegExp('^' + txt + '$')).first();
  cdp.on('Page.screencastFrame', f => { frames.push(f.metadata.timestamp); fs.writeFileSync(`${OUT}/f/${String(frames.length - 1).padStart(5, '0')}.jpg`, Buffer.from(f.data, 'base64')); cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}); });
  t0 = Date.now() / 1000; await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 1170, maxHeight: 2079 });

  const s1 = say('z01', 0.4);
  // kanca cümlesi sırasında oyuna gidilir (ekranda kanca yazısı var), "Part yedi"de zar ekranı görünür
  await tap(s1 + wAt('z01', 'seçerse'), 'nav', p.getByText('Yarışma', { exact: true }).last());
  await tap(s1 + wAt('z01', 'ezberlemek'), 'games', p.getByText(/^Kelime Oyunları$/).first());
  await tap(s1 + wAt('z01', 'zorundayım') + 0.1, 'zar', p.getByText('Zar Atma Oyunu', { exact: true }).first());
  await glide(s1 + wAt('z01', 'yedi'), 'tamzar', p.getByText(/^Tam Zar/).first());
  await tap(s1 + wAt('z01', 'atıyorum') + 0.1, 'roll', p.getByText(/^Tam Zar/).first());
  await p.getByText(/Aşama 1 \/ 5/).waitFor({ timeout: 8000 }); mark('rolled');
  let c = Math.max(s1 + dur.z01 + 0.35, now() + 0.6);

  // 1–3. aşamalar: çoktan seçmeli
  const stages = [['z02', null], ['z03', 'oysaki, halbuki', 'halbuki'], ['z04', 'while', 'vayl'], ['z05', 'similarly', 'simılırli']];
  for (const [k, pick, anchor] of stages) {
    const st = say(k, c);
    if (!pick) { c = st + dur[k] + 0.25; continue; }
    await glide(st + 0.1, 'q:' + k, p.getByText(/Şimdi bu kelimenin|Türkçe anlamı hangisidir/).first(), 'start');
    const tt = await tap(st + wAt(k, anchor) - 0.12, 'ok:' + pick, opt(pick));
    c = Math.max(st + dur[k] + 0.3, tt + 0.6);
  }
  // 4. aşama: önce uygulamanın telaffuz butonu (🔊 İngilizce okunuş), sonra sesli söyleme
  const s6 = say('z06', c);
  await glide(s6 + 0.1, 'mic', p.getByText(/Mikrofona Dokun/).first());
  const tl = await tap(s6 + wAt('z06', 'dinliyorum', 's'), 'listen', p.getByText(/Önce Telaffuzu Dinle/).first());
  say('z06p', Math.max(s6 + dur.z06 + 0.15, tl + 0.25));
  const s6s = say('z06s', lines.z06p + dur.z06p + 0.35);
  await tap(s6s + dur.z06s + 0.15, 'spoke', p.getByRole('button', { name: /Sesli Söyledim/ }).first());
  c = now() + 0.5;
  // 5. aşama: yazma (harfler seslendirmeyle birlikte)
  const s7 = say('z07', c);
  await glide(s7 + 0.1, 'write', p.getByText(/İngilizce Yazılışı/).first());
  const letters = [['Dabılyu', 'w'], ['eyç', 'h'], ['i', 'e'], ['ar', 'r'], ['i', 'e'], ['ey', 'a'], ['es', 's']];
  const lw = W.z07.slice(W.z07.findIndex(w => w.t.startsWith('Dabılyu')));
  for (let i = 0; i < letters.length; i++) { await at(s7 + lw[i].s + 0.05); mark('key:' + letters[i][1]); await p.keyboard.type(letters[i][1]); }
  await tap(s7 + dur.z07 + 0.25, 'check', p.getByRole('button', { name: /Kontrol Et/ }).first());
  await p.getByText(/Ustası Oldun/).waitFor({ timeout: 6000 }); mark('done');
  await glide(now() + 0.3, 'result', p.getByText(/Ustası Oldun/).first());
  const s8 = say('z08', now() + 0.5);
  const END = s8 + dur.z08 + 0.3; await at(END); mark('end');
  await cdp.send('Page.stopScreencast');
  fs.writeFileSync(`${OUT}/frames.json`, JSON.stringify(frames.map(x => x - t0))); fs.writeFileSync(`${OUT}/events.json`, JSON.stringify(ev, null, 1)); fs.writeFileSync(`${OUT}/place.json`, JSON.stringify(lines, null, 1));
  console.log(frames.length, 'frames, end', END.toFixed(2)); console.log(ev.map(e => e.join(' ')).join('\n')); console.log(JSON.stringify(lines));
  await b.close();
})();
