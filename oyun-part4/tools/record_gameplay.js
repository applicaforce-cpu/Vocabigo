// Part 4: YDS / YÖKDİL kelime testi — seslendirmeye göre zamanlanmış gerçek kullanım kaydı
const { chromium } = require('playwright'); const open = require('./nav.js'); const fs = require('fs'); const path = require('path');
const OUT = process.argv[2]; const VO = process.argv[3]; const WM = require(process.argv[4]);
fs.rmSync(OUT, { recursive: true, force: true }); fs.mkdirSync(OUT + '/f', { recursive: true });
const dur = {}; const W = {};
for (const f of fs.readdirSync(VO).filter(f => /^r\d\d\.align\.json$/.test(f))) { const k = f.slice(0, 3); const a = JSON.parse(fs.readFileSync(path.join(VO, f)));
  W[k] = a.words.filter(w => w.text.trim()).map(w => ({ t: w.text.trim(), s: w.start, e: w.end })); dur[k] = +require('child_process').execSync(`ffprobe -v error -show_entries format=duration -of csv=p=0 ${path.join(VO, k + '.wav')}`).toString(); }
// çapa noktayla bitiyorsa son geçiş, değilse ilk geçiş
const wEnd = (k, word) => { const base = word.toLowerCase().replace(/[.!]$/, ''); const ws = W[k].filter(w => w.t.toLowerCase().startsWith(base)); return (word.endsWith('.') ? ws[ws.length - 1] : ws[0]).e; };
const esc = s => s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 390, height: 693 }, deviceScaleFactor: 3 });
  const p = await ctx.newPage(); await open(p, 4);
  await p.addStyleTag({ content: '.tdot{position:fixed;width:34px;height:34px;margin:-17px 0 0 -17px;border-radius:50%;background:rgba(255,255,255,.55);border:2px solid rgba(0,0,0,.25);pointer-events:none;z-index:99999;transition:opacity .25s,transform .25s}' });
  await p.evaluate(() => { document.addEventListener('pointerdown', e => { const d = document.createElement('div'); d.className = 'tdot'; d.style.left = e.clientX + 'px'; d.style.top = e.clientY + 'px'; document.body.appendChild(d); setTimeout(() => { d.style.opacity = '0'; d.style.transform = 'scale(1.4)'; }, 180); setTimeout(() => d.remove(), 500); }, true); });
  await p.getByText('Test', { exact: true }).last().click(); await p.mouse.move(-40, -40); await p.waitForTimeout(1200);
  const cdp = await ctx.newCDPSession(p); const frames = []; const ev = []; const lines = {}; let t0;
  const now = () => Date.now() / 1000 - t0; const at = async (t) => { const d = t - now(); if (d > 0) await p.waitForTimeout(d * 1000); };
  const mark = (n) => ev.push([+now().toFixed(3), n]); const say = (k, t) => { lines[k] = +t.toFixed(3); return t; };
  cdp.on('Page.screencastFrame', f => { frames.push(f.metadata.timestamp); fs.writeFileSync(`${OUT}/f/${String(frames.length - 1).padStart(5, '0')}.jpg`, Buffer.from(f.data, 'base64')); cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}); });
  await p.mouse.move(-40, -40); t0 = Date.now() / 1000; await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 1170, maxHeight: 2079 });
  const cur = async () => { const L = (await p.innerText('body')).split('\n').map(x => x.trim()).filter(Boolean); const pi = L.findIndex(x => /^\([a-z_ ]+\)$/i.test(x)); if (pi < 0) return null;
    const opts = ['A', 'B', 'C', 'D'].map(k => L[L.indexOf(k) + 1]); return { word: L[pi + 1], opts }; };
  const waitWord = async (w) => { for (let i = 0; i < 80; i++) { const c = await cur(); if (c && c.word === w) return [now(), c]; await p.waitForTimeout(100); } throw new Error('word timeout ' + w + ' got ' + JSON.stringify(await cur())); };
  const tapOpt = async (t, txt, label) => { await at(t); mark('tap:' + label); await p.locator('button').filter({ hasText: new RegExp('^[A-D]\\s*' + esc(txt) + '\\s*$') }).first().click({ timeout: 5000 }); await p.mouse.move(-40, -40); return now(); };
  // giriş
  const s1 = say('r01', 0.3);
  await at(s1 + wEnd('r01', 'se') + 0.15); mark('tap:yds_tab'); await p.getByText('YDS', { exact: true }).first().click(); await p.mouse.move(-40, -40);
  await at(s1 + wEnd('r01', 'var') + 0.1); mark('tap:yds_list'); await p.getByRole('button', { name: /YDS \/ YÖKDİL/ }).click(); await p.mouse.move(-40, -40);
  await at(s1 + wEnd('r01', 'karıştırıp')); mark('tap:shuffle'); await p.getByRole('button', { name: 'Kelimeleri Karıştır' }).click(); await p.mouse.move(-40, -40);
  let c = s1 + dur.r01 + 0.25;
  // Doğru cevapta uygulama ~1 sn sonra kendisi ilerler; yanlışta da ilerler, oyuncu "Önceki Kelime" ile geri dönüp bakar.
  const plan = [
    ['r02', 'contemplate', 'biliyorum'], ['r03', 'phase out', 'tamam'], ['r04', 'hierarchy', 'hiyerarşi'],
    ['r05', 'xenophobia', 'düşmanlığı'], ['r06', 'go through', 'bu.', 'wrong'], ['r08', 'regime', 'rejim'],
  ];
  for (const [i, [k, word, anchor, kind]] of plan.entries()) {
    const [ready, info] = await waitWord(word); const st = say(k, Math.max(c, ready + 0.2));
    const mean = (WM[word] || []).map(x => x.m); const right = info.opts.find(o => mean.includes(o));
    const pick = kind === 'wrong' ? info.opts.find(o => /^geride bırakmak/.test(o)) || info.opts.find(o => o !== right) : right;
    const tt = await tapOpt(st + wEnd(k, anchor) + 0.12, pick, (kind === 'wrong' ? 'wrong:' : 'ok:') + word);
    c = Math.max(st + dur[k] + 0.12, tt + 0.3);
    if (kind === 'wrong') {
      const s7 = say('r07', Math.max(st + dur[k] + 0.1, tt + 0.6));
      await at(s7 + 1.25); mark('tap:prev'); await p.getByRole('button', { name: 'Önceki Kelime' }).click(); await p.mouse.move(-40, -40);
      await at(s7 + dur.r07 + 0.3); mark('tap:next'); await p.getByRole('button', { name: 'Sonraki Kelime' }).click(); await p.mouse.move(-40, -40);
      c = now() + 0.25;
    }
  }
  await p.waitForTimeout(300);
  const s9 = say('r09', Math.max(c, now() + 0.2)); const END = s9 + dur.r09 + 0.8; await at(END); mark('end');
  await cdp.send('Page.stopScreencast');
  fs.writeFileSync(`${OUT}/frames.json`, JSON.stringify(frames.map(x => x - t0))); fs.writeFileSync(`${OUT}/events.json`, JSON.stringify(ev, null, 1)); fs.writeFileSync(`${OUT}/place.json`, JSON.stringify(lines, null, 1));
  console.log(frames.length, 'frames, end', END.toFixed(2)); console.log(ev.map(e => e.join(' ')).join('\n')); console.log(JSON.stringify(lines));
  await b.close();
})();
