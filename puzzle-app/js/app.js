import { CONFIG, PIECE_OPTIONS, TUTORIAL_GRID, PHOTO_LOCK_FROM, CATEGORIES, imgUrl, rankOf, rewardFor, DAILY_PIECES, dateKey, dayNumber, fmtTime } from './data.js';
import { getProfile, saveProfile, loadSave, writeSave, clearSave, putPhoto, getPhoto } from './store.js';
import { sfx } from './audio.js';
import { Ads } from './ads.js';
import { PuzzleGame } from './puzzle.js';

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
const profile = getProfile();
let game = null, gameMeta = null, hints = { edge: 0, ghost: 0 }, curCat = 'manzara', pendingPhoto = null;

/* ---------- Genel yardımcılar ---------- */
function show(id) { $$('.screen').forEach((s) => s.classList.toggle('on', s.id === id)); if (id === 'home') renderHome(); }
let toastT;
function toast(msg) { const t = $('#toast'); t.textContent = msg; t.hidden = false; clearTimeout(toastT); toastT = setTimeout(() => (t.hidden = true), 2200); }
function modal(html, bind) {
  const m = $('#modal'), box = $('#modalBox'); box.innerHTML = html; m.hidden = false;
  const close = () => { m.hidden = true; box.innerHTML = ''; };
  bind && bind(box, close); return close;
}
const confirmModal = ({ title, text, ok = 'Tamam', cancel = 'Vazgeç', okClass = 'primary' }) => new Promise((res) => {
  modal(`<h3>${title}</h3><p>${text}</p><div class="row"><button class="btn ghost" data-c>${cancel}</button><button class="btn ${okClass}" data-o>${ok}</button></div>`,
    (b, close) => { $('[data-c]', b).onclick = () => { close(); res(false); }; $('[data-o]', b).onclick = () => { close(); res(true); }; });
});
function loadImg(src, cors) {
  return new Promise((res, rej) => { const i = new Image(); if (cors) i.crossOrigin = 'anonymous'; i.onload = () => res(i); i.onerror = () => rej(new Error('Görsel yüklenemedi')); i.src = src; });
}
const addXP = (xp, pts) => {
  const before = rankOf(profile.xp).index; profile.xp += xp; profile.points += pts; saveProfile();
  return rankOf(profile.xp).index > before ? rankOf(profile.xp).name : null;
};

/* ---------- Ana ekran ---------- */
function renderHome() {
  const r = rankOf(profile.xp);
  $('#rankBadge').textContent = r.index + 1; $('#rankName').textContent = r.name;
  $('#xpFill').style.width = Math.round(r.pct * 100) + '%';
  $('#xpText').textContent = r.next ? `${profile.xp} / ${r.next.xp} XP · sıradaki: ${r.next.name}` : `${profile.xp} XP · en üst rütbe`;
  $$('.pointsVal, #pointsVal').forEach((e) => (e.textContent = profile.points));
  const sv = loadSave(), card = $('#resumeCard');
  if (sv && sv.meta) {
    card.hidden = false; $('#resumeImg').src = sv.meta.thumb || ''; $('#resumeTitle').textContent = `${sv.meta.title} · ${sv.state.n} parça`;
    $('#resumeBar').style.width = Math.round((sv.state.locked.length / sv.state.n) * 100) + '%';
  } else card.hidden = true;
  $('#dailySub').textContent = profile.dailyDone[dateKey()] ? '✔ Bugünkü bulmaca tamam · yarın yenisi gelir' : 'Bugünün bulmacası seni bekliyor';
}
$$('.mode-card').forEach((b) => (b.onclick = () => {
  sfx.click();
  const m = b.dataset.mode;
  if (m === 'collections') openCollections(); else if (m === 'photo') $('#fileInput').click(); else openDaily();
}));
$('#resumeCard').onclick = () => { sfx.click(); const sv = loadSave(); if (sv) startGame(sv.meta, { cols: sv.state.cols, rows: sv.state.rows }, sv); };
$$('[data-back]').forEach((b) => (b.onclick = () => { sfx.click(); show('home'); }));

/* ---------- Koleksiyonlar ---------- */
const packOpen = (id) => profile.premium || profile.packs.includes(id);
function openCollections() { show('collections'); renderCollections(); }
function renderCollections() {
  const tabs = $('#catTabs'); tabs.innerHTML = '';
  CATEGORIES.forEach((c) => {
    const b = document.createElement('button'); b.className = 'cat-tab' + (c.id === curCat ? ' on' : '');
    b.innerHTML = `${c.emoji} ${c.name}${packOpen(c.id) ? '' : '<span class="lock">🔒</span>'}`;
    b.onclick = () => { sfx.click(); curCat = c.id; renderCollections(); }; tabs.appendChild(b);
  });
  const cat = CATEGORIES.find((c) => c.id === curCat), open = packOpen(cat.id), grid = $('#imgGrid'); grid.innerHTML = '';
  if (!open) {
    const pb = document.createElement('div'); pb.className = 'pack-banner';
    pb.innerHTML = `<span style="font-size:28px">🔒</span><div><b>${cat.name} paketi kilitli</b><small>Yapboz bitirerek puan kazan · ${profile.points}/${cat.cost} ⭐</small></div><button class="btn mint" style="padding:10px 14px">${cat.cost} ⭐ ile aç</button>`;
    $('button', pb).onclick = () => unlockPack(cat); grid.appendChild(pb);
  }
  cat.images.forEach((title, i) => {
    const t = document.createElement('button'); t.className = 'tile' + (open ? '' : ' locked');
    t.innerHTML = `<img src="${imgUrl(cat.id, i, true)}" alt="${title}" loading="lazy"><span>${title}</span>${open ? '' : '<div class="lockbadge">🔒</div>'}`;
    t.onclick = () => {
      sfx.click(); if (!open) return unlockPack(cat);
      openSheet({ type: 'collection', title, cat: cat.id, idx: i, thumb: imgUrl(cat.id, i, true) });
    };
    grid.appendChild(t);
  });
}
async function unlockPack(cat) {
  if (profile.points < cat.cost) { sfx.error(); toast(`Yeterli puan yok: ${profile.points}/${cat.cost} ⭐ — yapboz bitirerek puan kazan`); return; }
  if (!(await confirmModal({ title: `${cat.name} paketini aç`, text: `${cat.cost} ⭐ harcanacak. Bu paketteki ${cat.images.length} görsel açılır.`, ok: 'Aç', okClass: 'mint' }))) return;
  profile.points -= cat.cost; profile.packs.push(cat.id); saveProfile(); sfx.coin(); toast(`${cat.name} paketi açıldı!`); renderCollections(); renderHome();
}

/* ---------- Parça sayısı seçimi ---------- */
let sheetMeta = null;
function openSheet(meta) {
  sheetMeta = meta; $('#sheetImg').src = meta.thumb; $('#sheetTitle').textContent = meta.title;
  const list = $('#pieceList'); list.innerHTML = '';
  PIECE_OPTIONS.forEach((o) => {
    const locked = !profile.premium && (o.locked || (meta.type === 'custom' && o.n >= PHOTO_LOCK_FROM));
    const b = document.createElement('button'); b.className = 'pc' + (locked ? '' : ' free');
    b.innerHTML = `<span class="tag">${locked ? '🔒 Reklam' : 'Ücretsiz'}</span><b>${o.n}</b><small>${o.label} · ${o.cols}×${o.rows}</small>`;
    b.onclick = () => { sfx.click(); pickCount(o, locked); }; list.appendChild(b);
  });
  $('#sheet').hidden = false;
}
$('#sheetClose').onclick = () => ($('#sheet').hidden = true);
$('#sheet').onclick = (e) => { if (e.target.id === 'sheet') $('#sheet').hidden = true; };
function pickCount(o, locked) {
  if (!locked) return beginNew(sheetMeta, o);
  modal(`<div style="font-size:44px">🔓</div><h3>${o.n} parça kilitli</h3><p>Kısa bir ödüllü reklam izleyerek bu yapbozu aç ya da Premium ile tüm parça sayılarını ve reklamsız oyunu kalıcı aç.</p>
    <div class="col"><button class="btn mint" data-ad>▶ Reklam izle ve başla</button><button class="btn primary" data-prem>⭐ Premium'a geç</button><button class="btn ghost" data-c>Vazgeç</button></div>`,
    (b, close) => {
      $('[data-c]', b).onclick = close;
      $('[data-ad]', b).onclick = async () => { close(); if (await Ads.rewarded('Bu yapbozu açmak için reklamı izle')) beginNew(sheetMeta, o); else toast('Reklam tamamlanmadı'); };
      $('[data-prem]', b).onclick = () => { close(); openSettings(); };
    });
}
async function beginNew(meta, o) {
  const sv = loadSave();
  if (sv && !(await confirmModal({ title: 'Yeni yapboz başlasın mı?', text: 'Devam eden yapbozun silinecek.', ok: 'Yeni başlat' }))) return;
  $('#sheet').hidden = true; clearSave(); startGame(meta, o, null);
}

/* ---------- Kişisel fotoğraf + kırpma ---------- */
const cp = { img: null, ox: 0, oy: 0, z: 1, fw: 1, fh: 1, pts: new Map(), pd: 0, pz: 1 };
$('#fileInput').onchange = async (e) => {
  const f = e.target.files[0]; e.target.value = ''; if (!f) return;
  const url = URL.createObjectURL(f);
  try { cp.img = await loadImg(url); } catch { toast('Bu dosya açılamadı'); return; }
  show('crop'); requestAnimationFrame(() => { cropInit(); });
};
function cropInit() {
  const fr = $('#cropFrame'), cv = $('#cropCv'), d = Math.min(window.devicePixelRatio || 1, 2), wrap = fr.parentElement;
  // Çerçeve her zaman tam 3:4: kalan alana sığdır.
  const cs = getComputedStyle(wrap), gap = parseFloat(cs.rowGap) || 0, padX = parseFloat(cs.paddingLeft) + parseFloat(cs.paddingRight), padY = parseFloat(cs.paddingTop) + parseFloat(cs.paddingBottom);
  const others = [...wrap.children].filter((c) => c !== fr).reduce((s, c) => s + c.offsetHeight, 0) + gap * (wrap.children.length - 1);
  const h = Math.max(120, Math.min(wrap.clientHeight - padY - others, (wrap.clientWidth - padX) / 0.75));
  fr.style.height = Math.floor(h) + 'px'; fr.style.width = Math.floor(h * 0.75) + 'px';
  cp.fw = fr.clientWidth; cp.fh = fr.clientHeight; cv.width = cp.fw * d; cv.height = cp.fh * d; cp.d = d;
  const iw = cp.img.naturalWidth, ih = cp.img.naturalHeight; cp.base = Math.max(cp.fw / iw, cp.fh / ih); cp.z = 1; $('#cropZoom').value = 1;
  cp.ox = (cp.fw - iw * cp.base) / 2; cp.oy = (cp.fh - ih * cp.base) / 2; cropDraw();
}
function cropClamp() {
  const sc = cp.base * cp.z, iw = cp.img.naturalWidth * sc, ih = cp.img.naturalHeight * sc;
  cp.ox = Math.min(0, Math.max(cp.fw - iw, cp.ox)); cp.oy = Math.min(0, Math.max(cp.fh - ih, cp.oy));
}
function cropDraw() {
  cropClamp(); const c = $('#cropCv').getContext('2d'), sc = cp.base * cp.z;
  c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, cp.fw * cp.d, cp.fh * cp.d); c.imageSmoothingQuality = 'high';
  c.drawImage(cp.img, cp.ox * cp.d, cp.oy * cp.d, cp.img.naturalWidth * sc * cp.d, cp.img.naturalHeight * sc * cp.d);
}
function cropZoom(nz, cx, cy) {
  nz = Math.max(1, Math.min(4, nz)); const k = nz / cp.z;
  cp.ox = cx - (cx - cp.ox) * k; cp.oy = cy - (cy - cp.oy) * k; cp.z = nz; $('#cropZoom').value = nz; cropDraw();
}
(() => {
  const fr = $('#cropFrame');
  fr.addEventListener('pointerdown', (e) => { fr.setPointerCapture(e.pointerId); cp.pts.set(e.pointerId, [e.clientX, e.clientY]); if (cp.pts.size === 2) { const [a, b] = [...cp.pts.values()]; cp.pd = Math.hypot(a[0] - b[0], a[1] - b[1]); cp.pz = cp.z; } });
  fr.addEventListener('pointermove', (e) => {
    const p = cp.pts.get(e.pointerId); if (!p) return;
    if (cp.pts.size === 2) {
      cp.pts.set(e.pointerId, [e.clientX, e.clientY]); const [a, b] = [...cp.pts.values()], r = fr.getBoundingClientRect();
      cropZoom(cp.pz * (Math.hypot(a[0] - b[0], a[1] - b[1]) / cp.pd), (a[0] + b[0]) / 2 - r.left, (a[1] + b[1]) / 2 - r.top);
    } else { cp.ox += e.clientX - p[0]; cp.oy += e.clientY - p[1]; cp.pts.set(e.pointerId, [e.clientX, e.clientY]); cropDraw(); }
  });
  const up = (e) => cp.pts.delete(e.pointerId); fr.addEventListener('pointerup', up); fr.addEventListener('pointercancel', up);
  fr.addEventListener('wheel', (e) => { e.preventDefault(); const r = fr.getBoundingClientRect(); cropZoom(cp.z * Math.exp(-e.deltaY * 0.002), e.clientX - r.left, e.clientY - r.top); }, { passive: false });
  $('#cropZoom').oninput = (e) => cropZoom(parseFloat(e.target.value), cp.fw / 2, cp.fh / 2);
  $('#cropOk').onclick = async () => {
    sfx.click(); const sc = cp.base * cp.z, out = document.createElement('canvas'); out.width = 1200; out.height = 1600;
    const c = out.getContext('2d'); c.imageSmoothingQuality = 'high';
    c.drawImage(cp.img, -cp.ox / sc, -cp.oy / sc, cp.fw / sc, cp.fh / sc, 0, 0, 1200, 1600);
    const blob = await new Promise((r) => out.toBlob(r, 'image/jpeg', 0.9)); await putPhoto(blob);
    const th = document.createElement('canvas'); th.width = 150; th.height = 200; th.getContext('2d').drawImage(out, 0, 0, 150, 200);
    const thumb = th.toDataURL('image/jpeg', 0.7);
    show('home'); openSheet({ type: 'custom', title: 'Fotoğrafım', thumb });
  };
})();

/* ---------- Günün Yapbozu ---------- */
const gridFor = (n) => PIECE_OPTIONS.find((o) => o.n === n) || PIECE_OPTIONS[2];
async function getDaily() {
  const key = dateKey();
  if (CONFIG.DAILY_URL) {
    try {
      const ctl = new AbortController(); const to = setTimeout(() => ctl.abort(), 4500);
      const r = await fetch(`${CONFIG.DAILY_URL}${CONFIG.DAILY_URL.includes('?') ? '&' : '?'}d=${key}`, { signal: ctl.signal, cache: 'no-store' }); clearTimeout(to);
      const j = await r.json();
      if (j && j.image && j.pieces) return { key, title: j.title || 'Günün Yapbozu', url: j.image, cors: true, n: +j.pieces, thumb: j.image, cloud: true };
    } catch (e) { console.warn('Günlük yapboz buluttan alınamadı, yerel sürüm kullanılıyor', e); }
  }
  const flat = CATEGORIES.flatMap((c) => c.images.map((t, i) => ({ c, t, i }))), dn = dayNumber(key), pick = flat[(dn * 7) % flat.length];
  return { key, title: pick.t, url: imgUrl(pick.c.id, pick.i), n: DAILY_PIECES[dn % DAILY_PIECES.length], thumb: imgUrl(pick.c.id, pick.i, true), cloud: false };
}
async function openDaily() {
  toast('Günün yapbozu hazırlanıyor…'); const d = await getDaily(), done = !!profile.dailyDone[d.key], o = gridFor(d.n);
  $('#toast').hidden = true;
  const meta = { type: 'daily', title: `Günün Yapbozu · ${d.title}`, url: d.url, cors: d.cors, date: d.key, thumb: d.thumb };
  modal(`<img class="done-img" style="animation:none" src="${d.thumb}" alt=""><h3>Günün Yapbozu</h3>
    <p>${new Date().toLocaleDateString('tr-TR', { day: 'numeric', month: 'long', weekday: 'long' })}<br><b style="color:#fff">${o.n} parça</b> · görsel ve zorluk bugüne özel${d.cloud ? '' : ' <small>(çevrimdışı sürüm)</small>'}</p>
    ${done ? '<p style="color:#3ddc97;font-weight:800">✔ Bugünkü ödülünü aldın. İstersen tekrar oynayabilirsin (ödül yok).</p>' : '<p style="color:#ffc857;font-weight:800">İlk tamamlayışta 2× XP ve puan!</p>'}
    <div class="row"><button class="btn ghost" data-c>Kapat</button><button class="btn primary" data-go>${done ? 'Tekrar oyna' : 'Başla'}</button></div>`,
    (b, close) => { $('[data-c]', b).onclick = close; $('[data-go]', b).onclick = () => { close(); beginNew(meta, o); }; });
}

/* ---------- Oyun ---------- */
async function metaImage(meta) {
  if (meta.type === 'custom') { const blob = await getPhoto(); if (!blob) throw new Error('Fotoğraf bulunamadı'); return loadImg(URL.createObjectURL(blob)); }
  if (meta.type === 'daily') return loadImg(meta.url, meta.cors);
  return loadImg(imgUrl(meta.cat, meta.idx));
}
function updateHints() {
  const inf = Ads.isPremium(); $('#edgeLeft').textContent = inf ? '∞' : hints.edge; $('#ghostLeft').textContent = inf ? '∞' : hints.ghost;
  $('#btnEdge').classList.toggle('on', !!(game && game.edgeOnly));
}
function updateBanner() { $('#banner').classList.toggle('off', !Ads.bannerVisible()); }

async function startGame(meta, o, saved) {
  if (game) { game.dispose(); game = null; }
  gameMeta = meta; show('game'); updateBanner();
  const ld = $('#loading'); ld.hidden = false; $('#loadingText').textContent = 'Parçalar hazırlanıyor…';
  let img;
  try { img = await metaImage(meta); } catch (e) { ld.hidden = true; toast('Görsel yüklenemedi'); show('home'); return; }
  const isTut = meta.type === 'tutorial';
  hints = saved ? { ...saved.hints } : { edge: CONFIG.FREE_EDGE_HINTS, ghost: CONFIG.FREE_GHOST_HINTS };
  $('.toolbar').style.display = isTut ? 'none' : '';
  const seed = saved ? saved.state.seed : meta.type === 'daily' ? dayNumber(meta.date) * 2654435761 >>> 0 : (Math.random() * 2 ** 31) | 0;
  const g = new PuzzleGame({
    ws: $('#ws'), tray: $('#tray'), layer: $('#layer'), image: img, cols: o.cols, rows: o.rows, seed, saved: saved ? saved.state : null, ghostAlways: isTut,
    onProgress: (l, n) => { $('#hudProg').textContent = `${l} / ${n}`; $('#hudBar').style.width = (l / n) * 100 + '%'; },
    onTick: (ms) => ($('#hudTime').textContent = fmtTime(ms)),
    onSave: (st) => { if (game === g) writeSave({ meta, state: st, hints }); },
    onFirstSnap: () => ($('#coach').hidden = true),
    onHintsChange: updateHints,
    onComplete: (r) => onComplete(r, meta, o),
  });
  game = g;
  try { await g.init((p) => { $('#loadingText').textContent = `Parçalar hazırlanıyor… %${Math.round(p * 100)}`; }); }
  catch (e) { console.error(e); ld.hidden = true; toast('Yapboz hazırlanamadı'); show('home'); return; }
  ld.hidden = true;
  $('#hudTime').textContent = fmtTime(g.elapsed); g.onProgress(g.lockedCount, g.n); updateHints();
  $('#coach').hidden = !(isTut && g.lockedCount === 0);
  if (!saved) g.save();
}
$('#btnExit').onclick = () => { sfx.click(); exitGame(); };
function exitGame() { if (game) { game.dispose(); game = null; } show('home'); }
$('#btnFit').onclick = () => { sfx.click(); game && game.fit(); };

async function useHint(kind) {
  if (!game || game.done) return;
  const inf = Ads.isPremium(), name = kind === 'edge' ? 'Kenar parçaları' : 'Arka plan ipucu';
  if (kind === 'edge' && game.edgeOnly) { game.setEdgeOnly(false); updateHints(); sfx.click(); return; }
  if (kind === 'edge' && !game.trayOrder.some((id) => game.pieces[id].edge)) { toast('Tepside kenar parçası kalmadı'); return; }
  if (!inf && hints[kind] <= 0) {
    const ok = await confirmModal({ title: `${name} hakkın bitti`, text: `Kısa bir reklam izleyerek +${CONFIG.REWARD_HINT_GRANT} hak kazan.`, ok: '▶ Reklam izle', okClass: 'mint' });
    if (!ok) return;
    if (await Ads.rewarded('Ek hak kazanmak için reklamı izle')) { hints[kind] += CONFIG.REWARD_HINT_GRANT; sfx.coin(); toast(`+${CONFIG.REWARD_HINT_GRANT} hak eklendi`); updateHints(); game.save(); }
    return;
  }
  if (!inf) hints[kind]--;
  sfx.click();
  if (kind === 'edge') game.setEdgeOnly(true); else game.showGhost(CONFIG.GHOST_MS);
  updateHints(); game.save();
}
$('#btnEdge').onclick = () => useHint('edge');
$('#btnGhost').onclick = () => useHint('ghost');

/* ---------- Tamamlama ---------- */
function onComplete(r, meta, o) {
  if (r.silent) { clearSave(); exitGame(); return; }
  clearSave(); const isTut = meta.type === 'tutorial';
  let { xp, points } = rewardFor(o.n), bonus = false;
  if (meta.type === 'daily' && !profile.dailyDone[meta.date]) { xp *= 2; points *= 2; bonus = true; profile.dailyDone[meta.date] = true; }
  else if (meta.type === 'daily') { xp = 0; points = 0; }
  if (isTut) profile.firstDone = true;
  profile.completed++; const up = addXP(xp, points);
  const thumb = meta.thumb || '';
  setTimeout(() => {
    modal(`<img class="done-img" src="${thumb}" alt=""><h3>Tebrikler! 🎉</h3>
      <p>${o.n} parçayı ${fmtTime(r.elapsed)} sürede tamamladın.</p>
      <div class="rewards"><div class="reward xp"><b>+${xp}</b><small>XP${bonus ? ' (2×)' : ''}</small></div><div class="reward pt"><b>+${points}</b><small>⭐ Puan${bonus ? ' (2×)' : ''}</small></div></div>
      ${up ? `<div class="rankup">🏅 Yeni rütbe: ${up}!</div>` : ''}
      <div class="col"><button class="btn primary big" data-next>Devam</button></div>`,
      (b, close) => {
        $('[data-next]', b).onclick = async () => {
          close();
          if (!isTut) await Ads.interstitial(); // geçiş reklamı yalnızca bu aşamada gösterilir
          if (game) { game.dispose(); game = null; }
          show('home');
        };
      });
  }, 1700);
}

/* ---------- Ayarlar ---------- */
function openSettings() {
  const row = (id, label, on) => `<button class="set-row" data-t="${id}" style="width:100%"><span>${label}</span><i class="sw ${on ? 'on' : ''}"></i></button>`;
  modal(`<h3>Ayarlar</h3>
    ${row('sound', '🔊 Ses efektleri', profile.sound)}${row('haptics', '📳 Titreşim', profile.haptics)}
    <div class="set-row" style="border:0"><span style="text-align:left">⭐ Premium<br><small style="color:var(--mute);font-weight:600">Reklamsız, tüm parça sayıları ve paketler açık</small></span>
      <button class="btn ${profile.premium ? 'ghost' : 'primary'}" style="padding:10px 14px" data-prem>${profile.premium ? 'Aktif ✔' : 'Satın al (test)'}</button></div>
    <p style="font-size:12px">Satın alma ve reklamlar şu an simülasyondur; mağaza sürümünde gerçek SDK'lar bağlanır.</p>
    <div class="row"><button class="btn ghost" data-reset>İlerlemeyi sıfırla</button><button class="btn primary" data-c>Kapat</button></div>`,
    (b, close) => {
      $$('[data-t]', b).forEach((r) => (r.onclick = () => { const k = r.dataset.t; profile[k] = !profile[k]; saveProfile(); sfx.set(profile.sound, profile.haptics); $('.sw', r).classList.toggle('on', profile[k]); sfx.click(); }));
      $('[data-prem]', b).onclick = () => { profile.premium = !profile.premium; saveProfile(); close(); updateBanner(); toast(profile.premium ? 'Premium etkinleştirildi (test)' : 'Premium kapatıldı'); renderHome(); };
      $('[data-c]', b).onclick = close;
      $('[data-reset]', b).onclick = async () => { close(); if (await confirmModal({ title: 'Her şey sıfırlansın mı?', text: 'XP, puan, açılan paketler ve kayıtlı yapboz silinir.', ok: 'Sıfırla', okClass: 'primary' })) { localStorage.clear(); location.reload(); } };
    });
}
$('#btnSettings').onclick = () => { sfx.click(); openSettings(); };
$('#profile').onclick = openSettings;

/* ---------- Açılış ---------- */
sfx.set(profile.sound, profile.haptics);
window.addEventListener('pointerdown', () => sfx.unlock(), { once: true });
document.addEventListener('contextmenu', (e) => e.preventDefault());
if ('serviceWorker' in navigator && location.protocol.startsWith('http')) navigator.serviceWorker.register('sw.js').catch(() => {});

(function boot() {
  const sv = loadSave();
  if (!profile.firstDone) {
    // İlk açılış: menü yok, doğrudan 9 parçalık hazır yapboz (görsel ipucu açık, 10 sn içinde ilk kilitlenme).
    if (sv && sv.meta && sv.meta.type === 'tutorial') return startGame(sv.meta, { cols: sv.state.cols, rows: sv.state.rows }, sv);
    return startGame({ type: 'tutorial', title: 'Isınma turu', cat: 'manzara', idx: 0, thumb: imgUrl('manzara', 0, true) }, TUTORIAL_GRID, null);
  }
  show('home');
})();
window.__pz = { get game() { return game; } }; // test/ayıklama için
