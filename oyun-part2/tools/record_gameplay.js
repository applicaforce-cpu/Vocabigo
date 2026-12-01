// Part 2: Sincap oyunu — seslendirme satırlarına göre canlı zamanlanmış gerçek oynanış kaydı
const { chromium } = require('playwright'); const open = require('./nav2.js'); const fs = require('fs'); const path = require('path');
const OUT = process.argv[2]; const VO = process.argv[3]; const SQ = require('./sqmap.json');
fs.rmSync(OUT, { recursive: true, force: true }); fs.mkdirSync(OUT + '/f', { recursive: true });
const dur = {}; const W = {};
for (const f of fs.readdirSync(VO).filter(f => /^p\d\d\.align\.json$/.test(f))) { const k = f.slice(0, 3); const a = JSON.parse(fs.readFileSync(path.join(VO, f)));
  W[k] = a.words.filter(w => w.text.trim()).map(w => ({ t: w.text.trim(), s: w.start, e: w.end })); dur[k] = +require('child_process').execSync(`ffprobe -v error -show_entries format=duration -of csv=p=0 ${path.join(VO, k + '.wav')}`).toString(); }
// çapa kelime noktayla bitiyorsa cümledeki SON geçişi, yoksa ilk geçişi kullan
const wEnd = (k, word) => { const base = word.toLowerCase().replace(/[.!]$/, ''); const ws = W[k].filter(w => w.t.toLowerCase().startsWith(base)); return (word.endsWith('.') ? ws[ws.length - 1] : ws[0]).e; };
(async () => {
  const b = await chromium.launch(); const ctx = await b.newContext({ viewport: { width: 390, height: 693 }, deviceScaleFactor: 3 });
  const p = await ctx.newPage(); await open(p, 4);
  await p.addStyleTag({ content: '.tdot{position:fixed;width:34px;height:34px;margin:-17px 0 0 -17px;border-radius:50%;background:rgba(255,255,255,.55);border:2px solid rgba(0,0,0,.25);pointer-events:none;z-index:99999;transition:opacity .25s,transform .25s}' });
  await p.evaluate(() => { document.addEventListener('pointerdown', e => { const d = document.createElement('div'); d.className = 'tdot'; d.style.left = e.clientX + 'px'; d.style.top = e.clientY + 'px'; document.body.appendChild(d); setTimeout(() => { d.style.opacity = '0'; d.style.transform = 'scale(1.4)'; }, 180); setTimeout(() => d.remove(), 500); }, true); });
  await p.getByText('Kart Dağıtım Oyunu').first().click(); await p.mouse.move(-40, -40); await p.waitForTimeout(800);
  await p.getByText('Kart dağıtım, sincap ve zar atma').click(); await p.mouse.move(-40, -40); await p.waitForTimeout(900);
  const cdp = await ctx.newCDPSession(p); const frames = []; const ev = []; const lines = {}; let t0;
  const now = () => Date.now() / 1000 - t0; const at = async (t) => { const d = t - now(); if (d > 0) await p.waitForTimeout(d * 1000); };
  const mark = (n) => ev.push([+now().toFixed(3), n]);
  cdp.on('Page.screencastFrame', f => { frames.push(f.metadata.timestamp); fs.writeFileSync(`${OUT}/f/${String(frames.length - 1).padStart(5, '0')}.jpg`, Buffer.from(f.data, 'base64')); cdp.send('Page.screencastFrameAck', { sessionId: f.sessionId }).catch(() => {}); });
  await p.mouse.move(-40, -40); t0 = Date.now() / 1000; await cdp.send('Page.startScreencast', { format: 'jpeg', quality: 92, maxWidth: 1170, maxHeight: 2079 });
  const say = (k, t) => { lines[k] = +t.toFixed(3); return t; };
  const state = async () => { const L = (await p.innerText('body')).split('\n').map(x => x.trim()).filter(Boolean); const ai = L.findIndex(x => /^Aşama \d \/ 3$/.test(x)); const fall = L.some(x => /Sincap Göle Düştü/.test(x)); const jump = L.some(x => /Yaprağa Atlıyor/.test(x)); return { stage: ai < 0 ? 0 : +L[ai].match(/\d/)[0], word: ai < 0 ? null : L[ai + 1], fall, jump }; };
  const waitStage = async (stage, word) => { for (let i = 0; i < 100; i++) { const s = await state(); if (s.stage === stage && !s.jump && !s.fall && (!word || s.word === word)) return now(); await p.waitForTimeout(100); } throw new Error('stage timeout ' + stage + ' ' + word); };
  const tap = async (t, name, label) => { await at(t); mark('tap:' + label); await p.getByRole('button', { name, exact: true }).click({ timeout: 5000 }); await p.mouse.move(-40, -40); return now(); };
  let c;
  // giriş
  const s1 = say('p01', 0.3);
  await tap(s1 + 3.3, /Sincap ve Yapraklar/, 'sincap').catch(async () => { await p.getByText('Sincap ve Yapraklar').last().click(); await p.mouse.move(-40, -40); });
  await at(s1 + 5.9); mark('tap:intermediate'); await p.getByText('Intermediate').click(); await p.mouse.move(-40, -40);
  await p.waitForTimeout(700); mark('scroll');
  await p.evaluate(async () => { const el = document.scrollingElement; const max = el.scrollHeight - el.clientHeight; const st = el.scrollTop; for (let i = 1; i <= 24; i++) { el.scrollTop = st + (max - st) * (1 - Math.pow(1 - i / 24, 3)); await new Promise(r => setTimeout(r, 22)); } });
  c = s1 + dur.p01 + 0.25;
  // kelime akışı
  const beats = [
    // [satır, beklenen aşama, kelime, dokunulacak cevap(fonk), sözcük çapası, sonra]
    ['p02', 1, 'attract', d => d.meaningTr, 'cezbetmek'],
    ['p03', 2, 'attract', d => d.synonym, 'draw'],
    ['p04', 3, 'attract', d => d.antonym, 'repel', 'jump', 'p05'],
    ['p06', 1, 'protect', d => d.meaningTr, 'korumak'],
    ['p07', 2, 'protect', d => d.synonym, 'defend'],
    ['p08', 3, 'protect', d => d.antonym, 'attack', 'jump', 'p09'],
    ['p10', 1, 'mature', d => d.meaningTr, 'olgun'],
    ['p11', 2, 'mature', () => 'finest', 'finest.', 'fall'],
  ];
  for (const [k, stage, word, ans, anchor, after, follow] of beats) {
    const ready = await waitStage(stage, word); const st = say(k, Math.max(c, ready + 0.15));
    const tt = await tap(st + wEnd(k, anchor) + 0.12, ans(SQ[word]), word + stage);
    c = Math.max(tt + 0.35, st + dur[k] + 0.12);
    if (after === 'jump') { const f = say(follow, st + dur[k] + 0.1); c = f + dur[follow] + 0.15; }
    if (after === 'fall') {
      for (let i = 0; i < 40 && !(await state()).fall; i++) await p.waitForTimeout(100);
      mark('fall'); const s12 = say('p12', now() + 0.35); const s13 = say('p13', s12 + dur.p12 + 0.25);
      await tap(s13 + wEnd('p13', 'çıkarıyorum') + 0.1, /Sudan Çık/, 'sudan_cik');
      c = s13 + dur.p13 + 0.1;
    }
  }
  // sudan çıkınca yeni kelime (majority) üç aşama
  const tail = [['p14', 1, d => d.meaningTr, 'çoğunluk'], ['p15', 2, d => d.synonym, 'bulk'], ['p16', 3, d => d.antonym, 'minority']];
  let tt;
  for (const [k, stage, ans, anchor] of tail) { const ready = await waitStage(stage, 'majority'); const st = say(k, Math.max(c, ready + 0.2));
    tt = await tap(st + wEnd(k, anchor) + 0.12, ans(SQ.majority), 'majority' + stage); c = Math.max(tt + 0.35, st + dur[k] + 0.12); }
  const s16 = say('p17', c + 0.2);
  const END = s16 + dur.p17 + 1.2; await at(END); mark('end');
  await cdp.send('Page.stopScreencast');
  fs.writeFileSync(`${OUT}/frames.json`, JSON.stringify(frames.map(x => x - t0)));
  fs.writeFileSync(`${OUT}/events.json`, JSON.stringify(ev, null, 1)); fs.writeFileSync(`${OUT}/place.json`, JSON.stringify(lines, null, 1));
  console.log(frames.length, 'frames, end', END.toFixed(2)); console.log(ev.map(e => e.join(' ')).join('\n')); console.log(JSON.stringify(lines));
  await b.close();
})();
