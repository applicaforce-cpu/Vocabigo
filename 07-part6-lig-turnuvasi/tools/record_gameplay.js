// Part 6: Lig turnuvası (Bilgi Yarışması, 10 kelime) — sonuncu sıradan ilk 5'e; seslendirmeye göre zamanlanmış gerçek kullanım kaydı
const { chromium } = require('playwright'); const open = require('./nav.js'); const fs = require('fs'); const path = require('path');
const OUT = process.argv[2]; const VO = process.argv[3]; const ANS = require(path.resolve(process.argv[4]));
fs.rmSync(OUT, { recursive: true, force: true }); fs.mkdirSync(OUT + '/f', { recursive: true });
const dur = {}; const W = {};
for (const f of fs.readdirSync(VO).filter(f => /^t\d\d\.align\.json$/.test(f))) { const k = f.slice(0, 3); const a = JSON.parse(fs.readFileSync(path.join(VO, f)));
  W[k] = a.words.filter(w => w.text.trim()).map(w => ({ t: w.text.trim(), s: w.start, e: w.end })); dur[k] = +require('child_process').execSync(`ffprobe -v error -show_entries format=duration -of csv=p=0 ${path.join(VO, k + '.wav')}`).toString(); }
const wEnd = (k, word) => { const base = word.toLowerCase().replace(/[.!]$/, ''); const ws = W[k].filter(w => w.t.toLowerCase().startsWith(base)); if (!ws.length) throw new Error(k + ' ' + word); return (word.endsWith('.') ? ws[ws.length - 1] : ws[0]).e; };
const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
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
  const scrollTo = async (t, label, sel) => { await at(t); mark('scroll:' + label); await p.evaluate((s) => { const el = s === 'top' ? null : [...document.querySelectorAll('*')].filter(e => e.children.length === 0 && e.textContent.trim() === s).pop();
      if (!el) { window.scrollTo({ top: 0, behavior: 'smooth' }); document.querySelectorAll('*').forEach(e => { if (e.scrollTop > 0) e.scrollTo({ top: 0, behavior: 'smooth' }); }); } else el.scrollIntoView({ behavior: 'smooth', block: 'center' }); }, sel); };
  cdp.on('Page.screencastFrame', f => { frames.push(f.metadata.timestamp); fs.writeFileSync(`${OUT}/f/${String(frames.length - 1).padStart(5, '0')}.jpg`, Buffer.from(f.data, 'base64')); cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}); });
  t0 = Date.now() / 1000; await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 1170, maxHeight: 2079 });
  const s1 = say('t01', 0.3);
  await tap(s1 + wEnd('t01', 'altı!') + 0.1, 'nav', p.getByText('Yarışma', { exact: true }).last());
  await tap(s1 + wEnd('t01', 'oyunu.') - 0.1, 'ligler', p.getByText('Ligler', { exact: true }).first());
  await scrollTo(s1 + wEnd('t01', 'ligde'), 'me', 'Öğrenci');
  await scrollTo(s1 + wEnd('t01', 'sonuncu.') + 0.5, 'top', 'top');
  await tap(s1 + wEnd('t01', 'beş!') + 0.1, 'start', p.getByRole('button', { name: /Başla/ }).first());
  let c = s1 + dur.t01 + 0.3;
  const cur = async () => { const L = (await p.innerText('body')).split('\n').map(x => x.trim()).filter(Boolean); const pi = L.findIndex(x => /^\([a-z_ ]+\)$/i.test(x)); if (pi < 0) return null;
    return { word: L[pi + 1], opts: ['A', 'B', 'C', 'D'].map(k => L[L.indexOf(k) + 1]) }; };
  const waitWord = async (w) => { for (let i = 0; i < 80; i++) { const q = await cur(); if (q && q.word === w) return [now(), q]; await p.waitForTimeout(100); } throw new Error('word timeout ' + w + ' got ' + JSON.stringify(await cur())); };
  const plan = [['t02', 'rob', 'soymak!'], ['t03', 'dynamic', 'dinamik.'], ['t04', 'dismay', 'kırıklığı.'], ['t05', 'pull through', 'mı?', 'wrong'],
    ['t07', 'landing', 'iniş!'], ['t08', 'highlight', 'vurgulamak.'], ['t09', 'talent', 'yetenek!'], ['t10', 'vicious circle', 'döngü!'], ['t11', 'savanna', 'savan.'], ['t12', 'imitate', 'etmek!']];
  for (const [k, word, anchor, kind] of plan) {
    const [ready, q] = await waitWord(word); const st = say(k, Math.max(c, ready + 0.15));
    const right = ANS[word]; const pick = kind === 'wrong' ? q.opts.find(o => /havalanmak/.test(o)) : right;
    const tt = await tap(st + wEnd(k, anchor) - 0.05, (kind === 'wrong' ? 'wrong:' : 'ok:') + word, p.locator('button').filter({ hasText: new RegExp('^[A-D]\\s*' + esc(pick) + '\\s*$') }).first());
    c = Math.max(st + dur[k] + 0.12, tt + 0.3);
    if (kind === 'wrong') { const s6 = say('t06', Math.max(st + dur[k] + 0.1, tt + 0.5)); c = s6 + dur.t06 + 0.2; }
  }
  await p.getByRole('button', { name: 'Lig Sıralamasını Gör' }).waitFor({ timeout: 8000 }); mark('result');
  const s13 = say('t13', Math.max(c, now() + 0.4));
  await tap(s13 + wEnd('t13', 'sıralama') - 0.3, 'rank', p.getByRole('button', { name: 'Lig Sıralamasını Gör' }));
  await p.waitForTimeout(900); await scrollTo(now() + 0.05, 'me2', 'Öğrenci');
  const s14 = say('t14', Math.max(s13 + dur.t13 + 0.3, now() + 1.0));
  const END = s14 + dur.t14 + 0.8; await at(END); mark('end');
  await cdp.send('Page.stopScreencast');
  fs.writeFileSync(`${OUT}/frames.json`, JSON.stringify(frames.map(x => x - t0))); fs.writeFileSync(`${OUT}/events.json`, JSON.stringify(ev, null, 1)); fs.writeFileSync(`${OUT}/place.json`, JSON.stringify(lines, null, 1));
  console.log(frames.length, 'frames, end', END.toFixed(2)); console.log(ev.map(e => e.join(' ')).join('\n')); console.log(JSON.stringify(lines));
  await b.close();
})();
