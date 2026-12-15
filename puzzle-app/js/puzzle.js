// Yapboz motoru: gerçek jigsaw parça şekilleri, alt tepsi, zoom/pan, mıknatıs kilitleme, otomatik kayıt.
import { sfx } from './audio.js';

export function mulberry(seed) {
  let a = seed >>> 0;
  return () => { a = (a + 0x6D2B79F5) | 0; let t = Math.imul(a ^ (a >>> 15), 1 | a); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
}
const cellSizeFor = (n) => (n <= 64 ? 100 : n <= 144 ? 80 : n <= 256 ? 72 : n <= 500 ? 64 : 56);
const PAD = 0.32; // parça bitmap'inde hücrenin etrafındaki taşma payı (tırnaklar için)
const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
const nextFrame = () => new Promise((r) => requestAnimationFrame(() => r()));

function edgePath(p, ax, ay, dx, dy, sign, s) {
  if (!sign) { p.lineTo(ax + dx * s, ay + dy * s); return; }
  const nx = dy * sign, ny = -dx * sign;
  const P = (u, v) => [ax + dx * u * s + nx * v * s, ay + dy * u * s + ny * v * s];
  const seg = (a, b, c, d, e, f) => { const A = P(a, b), B = P(c, d), C = P(e, f); p.bezierCurveTo(A[0], A[1], B[0], B[1], C[0], C[1]); };
  p.lineTo(...P(0.35, 0));
  seg(0.40, 0, 0.45, 0.04, 0.44, 0.09);
  seg(0.43, 0.13, 0.34, 0.14, 0.35, 0.20);
  seg(0.36, 0.27, 0.43, 0.29, 0.50, 0.29);
  seg(0.57, 0.29, 0.64, 0.27, 0.65, 0.20);
  seg(0.66, 0.14, 0.57, 0.13, 0.56, 0.09);
  seg(0.55, 0.04, 0.60, 0, 0.65, 0);
  p.lineTo(...P(1, 0));
}
function buildPath(e, s, pad) {
  const p = new Path2D(); p.moveTo(pad, pad);
  edgePath(p, pad, pad, 1, 0, e[0], s);
  edgePath(p, pad + s, pad, 0, 1, e[1], s);
  edgePath(p, pad + s, pad + s, -1, 0, e[2], s);
  edgePath(p, pad, pad + s, 0, -1, e[3], s);
  p.closePath(); return p;
}

export class PuzzleGame {
  /**
   * opts: { ws, tray, layer (canvas'lar), image, cols, rows, seed, saved, hints, ghostAlways,
   *         onProgress(locked,n), onTick(ms), onSave(state), onComplete({elapsed}), onFirstSnap(), onHintsChange() }
   */
  constructor(o) {
    Object.assign(this, o);
    this.n = this.cols * this.rows;
    this.s = cellSizeFor(this.n); this.pad = Math.ceil(this.s * PAD);
    this.W = this.cols * this.s; this.H = this.rows * this.s;
    this.dpr = Math.min(window.devicePixelRatio || 1, 2.5);
    this.view = { k: 1, tx: 0, ty: 0 };
    this.pieces = []; this.trayOrder = []; this.loose = []; this.anims = []; this.fx = [];
    this.lockedCount = 0; this.elapsed = 0; this.running = false; this.done = false;
    this.edgeOnly = false; this.hintId = null; this.hintUntil = 0; this.streak = 0; this.lastSnap = 0;
    this.trayScroll = 0; this.trayVel = 0;
    this.drag = null; this.pending = null; this.trayPending = null; this.panId = null;
    this.pts = new Map(); this.pinch = null; this.confetti = [];
    this.dirty = true; this.disposed = false; this.firstSnapFired = false;
    this._bound = [];
  }

  /* ---------- Hazırlık ---------- */
  async init(progress = () => {}) {
    const { s, pad, cols, rows, W, H } = this;
    // Kaynak görseli tahta oranına "cover" olarak kırp.
    const full = document.createElement('canvas'); full.width = W; full.height = H;
    const fx = full.getContext('2d'); fx.imageSmoothingQuality = 'high';
    const iw = this.image.naturalWidth || this.image.width, ih = this.image.naturalHeight || this.image.height;
    const sc = Math.max(W / iw, H / ih), sw = W / sc, sh = H / sc;
    fx.drawImage(this.image, (iw - sw) / 2, (ih - sh) / 2, sw, sh, 0, 0, W, H);
    this.full = full;

    // Tırnak yönleri (seed'e bağlı, her açılışta aynı).
    const rnd = mulberry(this.seed);
    const hs = Array.from({ length: rows }, () => Array.from({ length: cols - 1 }, () => (rnd() < 0.5 ? 1 : -1)));
    const vs = Array.from({ length: rows - 1 }, () => Array.from({ length: cols }, () => (rnd() < 0.5 ? 1 : -1)));
    for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
      const e = [r > 0 ? -vs[r - 1][c] : 0, c < cols - 1 ? hs[r][c] : 0, r < rows - 1 ? vs[r][c] : 0, c > 0 ? -hs[r][c - 1] : 0];
      this.pieces.push({ id: r * cols + c, c, r, e, edge: r === 0 || c === 0 || r === rows - 1 || c === cols - 1, state: 'tray', x: 0, y: 0, path: buildPath(e, s, pad), bmp: null });
    }
    // Parça bitmap'leri (parçalar hâlinde, arayüzü dondurmadan).
    const size = s + 2 * pad, BATCH = this.n > 300 ? 60 : 200;
    for (let i = 0; i < this.n; i++) {
      const p = this.pieces[i], cv = document.createElement('canvas'); cv.width = cv.height = size;
      const x = cv.getContext('2d'); x.imageSmoothingQuality = 'high';
      x.save(); x.clip(p.path); x.drawImage(full, -p.c * s + pad, -p.r * s + pad); 
      x.lineJoin = 'round'; x.strokeStyle = 'rgba(255,255,255,.28)'; x.lineWidth = Math.max(2, s * 0.045); x.stroke(p.path); x.restore();
      x.strokeStyle = 'rgba(10,8,30,.55)'; x.lineWidth = Math.max(1, s * 0.016); x.lineJoin = 'round'; x.stroke(p.path);
      p.bmp = cv;
      if (i % BATCH === BATCH - 1) { progress(i / this.n); await nextFrame(); }
    }
    // Kilitli parçaların toplu katmanı.
    this.lockedCv = document.createElement('canvas'); this.lockedCv.width = W + 2 * pad; this.lockedCv.height = H + 2 * pad;
    this.lockedCtx = this.lockedCv.getContext('2d');
    this.hitCtx = document.createElement('canvas').getContext('2d');

    // Kayıtlı durumu geri yükle ya da karıştır.
    const sv = this.saved;
    if (sv && sv.n === this.n) {
      this.elapsed = sv.elapsed || 0; this.streak = 0;
      sv.locked.forEach((id) => this._bake(this.pieces[id]));
      sv.loose.forEach((l) => { const p = this.pieces[l.id]; p.state = 'loose'; p.x = l.x; p.y = l.y; this.loose.push(p); });
      this.trayOrder = sv.tray.slice();
      if (sv.view) this._savedView = sv.view;
    } else {
      const ids = this.pieces.map((p) => p.id), r2 = mulberry(this.seed ^ 0x9e3779b9);
      for (let i = ids.length - 1; i > 0; i--) { const j = Math.floor(r2() * (i + 1)); [ids[i], ids[j]] = [ids[j], ids[i]]; }
      this.trayOrder = ids;
    }
    this._attach(); this.resize(true);
    this.running = true; this._lastT = performance.now();
    this._timer = setInterval(() => this._tick(), 1000);
    progress(1); this.invalidate();
    if (this.lockedCount === this.n) this._finish(true);
  }

  _bake(p) {
    p.state = 'locked'; p.x = p.c * this.s; p.y = p.r * this.s;
    this.lockedCtx.drawImage(p.bmp, p.x, p.y); // bitmap zaten PAD'li; kilit katmanı da PAD ofsetli
    this.lockedCount++;
  }

  /* ---------- Boyutlandırma / görünüm ---------- */
  resize(first = false) {
    const prev = this.wsRect;
    const set = (cv) => { const r = cv.getBoundingClientRect(); cv.width = Math.max(1, Math.round(r.width * this.dpr)); cv.height = Math.max(1, Math.round(r.height * this.dpr)); return r; };
    this.wsRect = set(this.ws); this.trayRect = set(this.tray); this.layerRect = set(this.layer);
    this.wctx = this.ws.getContext('2d'); this.tctx = this.tray.getContext('2d'); this.lctx = this.layer.getContext('2d');
    if (first || !prev) { if (this._savedView) { const v = this._savedView; this.view = { ...v }; this._savedView = null; } else this.fit(); }
    this._clampView(); this.invalidate();
  }
  get fitK() { return Math.min((this.wsRect.width * 0.94) / this.W, (this.wsRect.height * 0.94) / this.H); }
  fit() {
    const k = this.fitK; this.view = { k, tx: (this.wsRect.width - this.W * k) / 2, ty: (this.wsRect.height - this.H * k) / 2 };
    this.invalidate();
  }
  _limits() { return { min: this.fitK * 0.6, max: Math.max(150 / this.s, this.fitK * 3) }; }
  _clampView() {
    const v = this.view, { min, max } = this._limits(), w = this.wsRect.width, h = this.wsRect.height;
    v.k = clamp(v.k, min, max);
    // görüntü merkezinin dünya koordinatı tahtanın çevresinde kalsın
    const cx = (w / 2 - v.tx) / v.k, cy = (h / 2 - v.ty) / v.k, mx = (w / v.k) * 0.5, my = (h / v.k) * 0.5;
    const ncx = clamp(cx, -mx, this.W + mx), ncy = clamp(cy, -my, this.H + my);
    v.tx = w / 2 - ncx * v.k; v.ty = h / 2 - ncy * v.k;
  }
  w2s(wx, wy) { return [this.wsRect.left + this.view.tx + wx * this.view.k, this.wsRect.top + this.view.ty + wy * this.view.k]; }
  s2w(cx, cy) { return [(cx - this.wsRect.left - this.view.tx) / this.view.k, (cy - this.wsRect.top - this.view.ty) / this.view.k]; }
  zoomAt(cx, cy, factor) {
    const [wx, wy] = this.s2w(cx, cy), { min, max } = this._limits(), v = this.view;
    v.k = clamp(v.k * factor, min, max);
    v.tx = cx - this.wsRect.left - wx * v.k; v.ty = cy - this.wsRect.top - wy * v.k; this._clampView(); this.invalidate();
  }

  /* ---------- Girdi ---------- */
  _on(t, ev, fn, opt) { t.addEventListener(ev, fn, opt); this._bound.push([t, ev, fn, opt]); }
  _attach() {
    this._on(this.ws, 'pointerdown', (e) => this._wsDown(e));
    this._on(this.tray, 'pointerdown', (e) => this._trayDown(e));
    this._on(window, 'pointermove', (e) => this._move(e));
    this._on(window, 'pointerup', (e) => this._up(e));
    this._on(window, 'pointercancel', (e) => this._up(e, true));
    this._on(this.ws, 'wheel', (e) => { e.preventDefault(); this.zoomAt(e.clientX, e.clientY, Math.exp(-e.deltaY * 0.0015)); }, { passive: false });
    this._on(this.tray, 'wheel', (e) => { e.preventDefault(); this.trayScroll += e.deltaX || e.deltaY; this._clampTray(); this.invalidate(); }, { passive: false });
    this._on(document, 'visibilitychange', () => { if (document.hidden) this.save(); this._lastT = performance.now(); });
    this._on(window, 'pagehide', () => this.save());
    this._ro = new ResizeObserver(() => { if (!this.disposed) this.resize(); }); this._ro.observe(this.ws); this._ro.observe(this.tray);
  }
  dispose() {
    this.disposed = true; this.save(); clearInterval(this._timer); cancelAnimationFrame(this._raf);
    this._bound.forEach(([t, ev, fn, opt]) => t.removeEventListener(ev, fn, opt)); this._ro && this._ro.disconnect();
    this.lctx && this.lctx.clearRect(0, 0, this.layer.width, this.layer.height);
  }

  _wsDown(e) {
    if (this.done) return;
    sfx.unlock();
    this.pts.set(e.pointerId, { x: e.clientX, y: e.clientY, zone: 'ws' });
    const wsPts = [...this.pts.values()].filter((p) => p.zone === 'ws');
    if (this.drag) this._cancelDrag(); // sürükleme sırasında ikinci parmak: parça yerine döner, yakınlaştırma başlar
    if (wsPts.length >= 2) { this.pending = null; this.panId = null; this._startPinch(); return; }
    const [wx, wy] = this.s2w(e.clientX, e.clientY), hit = this._hitLoose(wx, wy);
    if (hit) this.pending = { id: hit.id, pid: e.pointerId, x0: e.clientX, y0: e.clientY, t0: performance.now(), type: e.pointerType };
    else { this.panId = e.pointerId; this.panVel = [0, 0]; }
    this.ws.setPointerCapture?.(e.pointerId);
  }
  _trayDown(e) {
    if (this.done) return;
    sfx.unlock();
    this.pts.set(e.pointerId, { x: e.clientX, y: e.clientY, zone: 'tray' });
    const list = this._trayList(), m = this._trayMetrics();
    const idx = Math.floor((e.clientX - this.trayRect.left + this.trayScroll - m.padL) / m.itemW);
    this.trayPending = { pid: e.pointerId, x0: e.clientX, y0: e.clientY, sc0: this.trayScroll, idx: idx >= 0 && idx < list.length ? idx : -1, id: list[idx], mode: null, t0: performance.now(), type: e.pointerType, lastX: e.clientX, lastT: performance.now() };
    this.trayVel = 0;
    clearTimeout(this._lp);
    this._lp = setTimeout(() => { const tp = this.trayPending; if (tp && !tp.mode && tp.id != null) this._beginTrayDrag(tp, tp.lastX, tp.y0); }, 260);
    this.tray.setPointerCapture?.(e.pointerId);
  }
  _move(e) {
    const pt = this.pts.get(e.pointerId); if (!pt) return;
    const px = pt.x, py = pt.y; pt.x = e.clientX; pt.y = e.clientY;
    if (this.pinch && this.pts.get(this.pinch.a) && this.pts.get(this.pinch.b)) { if (e.pointerId === this.pinch.a || e.pointerId === this.pinch.b) this._pinchMove(); return; }
    if (this.drag && e.pointerId === this.drag.pid) { this._dragMove(e); return; }
    const pd = this.pending;
    if (pd && e.pointerId === pd.pid) {
      if (Math.hypot(e.clientX - pd.x0, e.clientY - pd.y0) > 7) this._beginLooseDrag(pd, e);
      return;
    }
    const tp = this.trayPending;
    if (tp && e.pointerId === tp.pid) {
      const dx = e.clientX - tp.x0, dy = e.clientY - tp.y0;
      const now = performance.now(); if (now - tp.lastT > 0) this.trayVel = -(e.clientX - tp.lastX) / (now - tp.lastT); tp.lastX = e.clientX; tp.lastT = now;
      if (!tp.mode) {
        if (tp.id != null && dy < -9 && Math.abs(dy) > Math.abs(dx) * 0.7) this._beginTrayDrag(tp, e.clientX, e.clientY);
        else if (Math.abs(dx) > 7 || (dy > 12)) { tp.mode = 'scroll'; clearTimeout(this._lp); }
      }
      if (tp.mode === 'scroll') { this.trayScroll = tp.sc0 - dx; this._clampTray(); this.invalidate(); }
      return;
    }
    if (this.panId === e.pointerId) {
      const dx = e.clientX - px, dy = e.clientY - py; this.view.tx += dx; this.view.ty += dy; this.panVel = [dx, dy];
      this._clampView(); this.invalidate();
    }
  }
  _up(e, cancel = false) {
    const pt = this.pts.get(e.pointerId); if (!pt) return;
    this.pts.delete(e.pointerId);
    if (this.pinch && (e.pointerId === this.pinch.a || e.pointerId === this.pinch.b)) {
      this.pinch = null; // kalan parmak varsa pan'e devam
      const rest = [...this.pts.entries()].find(([, p]) => p.zone === 'ws'); this.panId = rest ? rest[0] : null; return;
    }
    if (this.drag && e.pointerId === this.drag.pid) { if (cancel) this._cancelDrag(); else this._drop(e); return; }
    if (this.pending && e.pointerId === this.pending.pid) this.pending = null;
    const tp = this.trayPending;
    if (tp && e.pointerId === tp.pid) {
      clearTimeout(this._lp); this.trayPending = null;
      if (tp.mode === 'scroll' && !cancel) { this._inertia = true; this.invalidate(); }
    }
    if (this.panId === e.pointerId) { this.panId = null; if (!cancel) { this._panInertia = true; this.invalidate(); } }
  }

  _startPinch() {
    const ids = [...this.pts.entries()].filter(([, p]) => p.zone === 'ws').map(([id]) => id).slice(0, 2);
    const a = this.pts.get(ids[0]), b = this.pts.get(ids[1]);
    const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2;
    this.pinch = { a: ids[0], b: ids[1], d0: Math.hypot(a.x - b.x, a.y - b.y) || 1, k0: this.view.k, w0: this.s2w(mx, my) };
  }
  _pinchMove() {
    const p = this.pinch, a = this.pts.get(p.a), b = this.pts.get(p.b); if (!a || !b) return;
    const mx = (a.x + b.x) / 2, my = (a.y + b.y) / 2, d = Math.hypot(a.x - b.x, a.y - b.y), { min, max } = this._limits(), v = this.view;
    v.k = clamp(p.k0 * (d / p.d0), min, max);
    v.tx = mx - this.wsRect.left - p.w0[0] * v.k; v.ty = my - this.wsRect.top - p.w0[1] * v.k;
    this._clampView(); this.invalidate();
  }

  /* ---------- Sürükleme ---------- */
  _liftFor(type) { return type === 'touch' || type === 'pen' ? 46 : 0; }
  _beginTrayDrag(tp, x, y) {
    if (this.drag || tp.id == null) return; clearTimeout(this._lp);
    const id = tp.id, i = this.trayOrder.indexOf(id); if (i < 0) return;
    this.trayOrder.splice(i, 1); tp.mode = 'drag';
    const m = this._trayMetrics(), sc0 = m.scale;
    this.drag = { id, pid: tp.pid, src: 'tray', idx: tp.idx, x, y, lift: this._liftFor(tp.type), t0: performance.now(), s0: sc0, origin: null };
    sfx.pick(); this.invalidate();
  }
  _beginLooseDrag(pd, e) {
    const p = this.pieces[pd.id], i = this.loose.indexOf(p); if (i < 0) { this.pending = null; return; }
    this.loose.splice(i, 1); this.pending = null;
    this.drag = { id: p.id, pid: pd.pid, src: 'loose', x: e.clientX, y: e.clientY, lift: this._liftFor(pd.type), t0: performance.now(), s0: this.view.k, origin: { x: p.x, y: p.y }, grabDX: 0, grabDY: 0 };
    // Parçayı tuttuğun noktadan al: parmak altındaki nokta ile parça merkezi arasındaki fark
    const [wx, wy] = this.s2w(pd.x0, pd.y0); this.drag.grabDX = p.x + this.s / 2 - wx; this.drag.grabDY = p.y + this.s / 2 - wy;
    sfx.pick(); this.invalidate();
  }
  _dragMove(e) { this.drag.x = e.clientX; this.drag.y = e.clientY; this.invalidate(); }
  _dragCenterWorld(d = this.drag) {
    const [wx, wy] = this.s2w(d.x, d.y - d.lift);
    return d.src === 'loose' ? [wx + d.grabDX, wy + d.grabDY] : [wx, wy];
  }
  _snapRadius() { return Math.min(this.s * 0.8, Math.max(this.s * 0.38, 34 / this.view.k)); }
  _overTray(y) { return y > this.trayRect.top - 4; }
  _drop(e) {
    const d = this.drag; if (!d) return; this.drag = null;
    const p = this.pieces[d.id];
    if (this._overTray(d.y - d.lift * 0.4)) { this._returnToTray(p, d); sfx.drop(); this.invalidate(); this._changed(); return; }
    const [cx, cy] = this._dragCenterWorld(d), px = cx - this.s / 2, py = cy - this.s / 2;
    p.x = px; p.y = py;
    if (Math.hypot(px - p.c * this.s, py - p.r * this.s) < this._snapRadius()) this._lock(p, true);
    else { p.state = 'loose'; this.loose.push(p); this.streak = 0; sfx.drop(); }
    this.invalidate(); this._changed();
  }
  _cancelDrag() {
    const d = this.drag; if (!d) return; this.drag = null; const p = this.pieces[d.id];
    if (d.src === 'tray') this._returnToTray(p, d);
    else { p.x = d.origin.x; p.y = d.origin.y; p.state = 'loose'; this.loose.push(p); }
    this.invalidate();
  }
  _returnToTray(p, d) {
    p.state = 'tray';
    const list = this._trayList(), m = this._trayMetrics();
    let i = Math.floor((d.x - this.trayRect.left + this.trayScroll - m.padL) / m.itemW + 0.5);
    i = clamp(i, 0, list.length);
    const ref = list[i]; const at = ref != null ? this.trayOrder.indexOf(ref) : this.trayOrder.length;
    this.trayOrder.splice(at < 0 ? this.trayOrder.length : at, 0, p.id);
    this._maybeAutoDisableEdge();
  }
  _lock(p, animate) {
    const from = { x: p.x, y: p.y }; p.state = 'locking';
    const now = performance.now(); this.streak = now - this.lastSnap < 3000 ? this.streak + 1 : 0; this.lastSnap = now;
    sfx.snap(this.streak);
    if (!this.firstSnapFired) { this.firstSnapFired = true; this.onFirstSnap && this.onFirstSnap(); }
    this.anims.push({ p, from, t0: now, dur: animate ? 130 : 0 });
    this._maybeAutoDisableEdge();
  }
  _hitLoose(wx, wy) {
    for (let i = this.loose.length - 1; i >= 0; i--) {
      const p = this.loose[i], lx = wx - p.x + this.pad, ly = wy - p.y + this.pad;
      if (lx < 0 || ly < 0 || lx > this.s + 2 * this.pad || ly > this.s + 2 * this.pad) continue;
      // tırnaklar dahil gerçek şekle bak; küçük parçalarda kolay tutulsun diye hücre kutusu da kabul
      if (this.hitCtx.isPointInPath(p.path, lx, ly) || (lx > this.pad && ly > this.pad && lx < this.pad + this.s && ly < this.pad + this.s)) return p;
    }
    return null;
  }

  /* ---------- Tepsi ---------- */
  _trayList() { return this.edgeOnly ? this.trayOrder.filter((id) => this.pieces[id].edge) : this.trayOrder; }
  _trayMetrics() {
    const H = this.trayRect.height, ts = H * 0.5, scale = ts / this.s, itemW = ts * 1.5;
    return { H, ts, scale, itemW, padL: 10, bw: (this.s + 2 * this.pad) * scale };
  }
  _clampTray() {
    const m = this._trayMetrics(), total = this._trayList().length * m.itemW + m.padL * 2;
    this.trayScroll = clamp(this.trayScroll, 0, Math.max(0, total - this.trayRect.width));
  }
  setEdgeOnly(v) { this.edgeOnly = v; this.trayScroll = 0; this.invalidate(); }
  _maybeAutoDisableEdge() { if (this.edgeOnly && !this.trayOrder.some((id) => this.pieces[id].edge)) { this.edgeOnly = false; this.onHintsChange && this.onHintsChange(); } }
  /** Tepsideki sıradaki parçanın tahtadaki karesini yanıp sönen ışıkla gösterir. */
  showHint(ms) {
    const list = this._trayList(); if (!list.length) return false;
    const id = list[0], pc = this.pieces[id], s = this.s;
    this.hintId = id; this.hintUntil = performance.now() + ms; this.trayScroll = 0;
    // kare görünür alanın dışındaysa görünüme getir
    const [sx, sy] = this.w2s(pc.c * s + s / 2, pc.r * s + s / 2), r = this.wsRect, m = 24;
    if (sx < r.left + m || sx > r.right - m || sy < r.top + m || sy > r.bottom - m) {
      this.view.tx = r.width / 2 - (pc.c * s + s / 2) * this.view.k; this.view.ty = r.height / 2 - (pc.r * s + s / 2) * this.view.k; this._clampView();
    }
    this.invalidate(); return true;
  }
  _hintActive(now) {
    if (this.hintId == null || this.hintUntil <= now) return false;
    const st = this.pieces[this.hintId].state; return st !== 'locked' && st !== 'locking';
  }
  trayCount() { return this.trayOrder.length; }

  /* ---------- Durum ---------- */
  _changed() { this.onProgress && this.onProgress(this.lockedCount, this.n); this._saveSoon(); }
  _saveSoon() { clearTimeout(this._st); this._st = setTimeout(() => this.save(), 500); }
  serialize() {
    return { v: 1, n: this.n, cols: this.cols, rows: this.rows, seed: this.seed, elapsed: Math.round(this.elapsed),
      locked: this.pieces.filter((p) => p.state === 'locked' || p.state === 'locking').map((p) => p.id),
      loose: this.loose.map((p) => ({ id: p.id, x: Math.round(p.x * 10) / 10, y: Math.round(p.y * 10) / 10 })),
      tray: this.trayOrder.slice(), view: { ...this.view } };
  }
  save() { if (this.done || this.disposed) return; this.onSave && this.onSave(this.serialize()); }
  _tick() {
    const now = performance.now();
    if (this.running && !document.hidden && !this.done) { this.elapsed += now - this._lastT; this.onTick && this.onTick(this.elapsed); }
    this._lastT = now;
    if (Math.floor(this.elapsed / 1000) % 10 === 0) this.save();
  }

  /* ---------- Tamamlama ---------- */
  _finish(silent) {
    this.done = true; this.running = false; this.fit(); this.doneT0 = performance.now();
    if (!silent) {
      sfx.complete();
      const cols = ['#ff6b6b', '#ffd166', '#3ddc97', '#5ec8ff', '#c792ff', '#ffffff'];
      const w = this.layerRect.width, h = this.layerRect.height;
      for (let i = 0; i < 160; i++) this.confetti.push({ x: w * (0.15 + Math.random() * 0.7), y: h * 0.3 + Math.random() * 40, vx: (Math.random() - 0.5) * 9, vy: -Math.random() * 13 - 4, r: 3 + Math.random() * 4, rot: Math.random() * 6, vr: (Math.random() - .5) * .4, c: cols[i % cols.length], life: 0 });
    }
    this.onComplete && this.onComplete({ elapsed: this.elapsed, silent });
    this.invalidate();
  }

  /* ---------- Çizim ---------- */
  invalidate() { this.dirty = true; if (!this._raf && !this.disposed) this._raf = requestAnimationFrame(() => { this._raf = 0; this._frame(); }); }
  _frame() {
    if (this.disposed) return;
    const now = performance.now(); let busy = false;
    // atalet
    if (this._inertia) { this.trayScroll += this.trayVel * 16; this.trayVel *= 0.95; this._clampTray(); if (Math.abs(this.trayVel) < 0.02) this._inertia = false; else busy = true; }
    if (this._panInertia && this.panVel) { this.view.tx += this.panVel[0]; this.view.ty += this.panVel[1]; this.panVel = [this.panVel[0] * 0.92, this.panVel[1] * 0.92]; this._clampView(); if (Math.hypot(...this.panVel) < 0.3) this._panInertia = false; else busy = true; }
    // kilitlenme animasyonları
    for (let i = this.anims.length - 1; i >= 0; i--) {
      const a = this.anims[i], t = a.dur ? Math.min(1, (now - a.t0) / a.dur) : 1, e = 1 - Math.pow(1 - t, 3), p = a.p;
      p.x = a.from.x + (p.c * this.s - a.from.x) * e; p.y = a.from.y + (p.r * this.s - a.from.y) * e;
      if (t >= 1) {
        this.anims.splice(i, 1); this._bake(p);
        this.fx.push({ x: p.c * this.s + this.s / 2, y: p.r * this.s + this.s / 2, t0: now });
        this.onProgress && this.onProgress(this.lockedCount, this.n); this._saveSoon();
        if (this.lockedCount === this.n && !this.done) setTimeout(() => this._finish(false), 220);
      } else busy = true;
    }
    this.fx = this.fx.filter((f) => now - f.t0 < 450); if (this.fx.length) busy = true;
    if (this._hintActive(now)) busy = true;
    if (this.drag) busy = true;
    if (this.done && (now - this.doneT0 < 1500 || this.confetti.length)) busy = true;
    this._drawWs(now); this._drawTray(); this._drawLayer(now);
    if (busy) { this._raf = requestAnimationFrame(() => { this._raf = 0; this._frame(); }); }
  }

  _drawWs(now) {
    const c = this.wctx, d = this.dpr, v = this.view, s = this.s, pad = this.pad;
    c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, this.ws.width, this.ws.height);
    c.setTransform(d * v.k, 0, 0, d * v.k, d * v.tx, d * v.ty); c.imageSmoothingQuality = 'high';
    // tahta zemini
    c.fillStyle = 'rgba(255,255,255,.07)'; c.fillRect(0, 0, this.W, this.H);
    c.strokeStyle = 'rgba(255,255,255,.12)'; c.lineWidth = 1 / v.k;
    if (v.k * s > 14) {
      c.beginPath();
      for (let i = 1; i < this.cols; i++) { c.moveTo(i * s, 0); c.lineTo(i * s, this.H); }
      for (let j = 1; j < this.rows; j++) { c.moveTo(0, j * s); c.lineTo(this.W, j * s); }
      c.stroke();
    }
    c.strokeStyle = 'rgba(255,255,255,.35)'; c.lineWidth = 2 / v.k; c.strokeRect(0, 0, this.W, this.H);
    // ipucu: arka plan görseli
    let ga = 0;
    if (this.ghostAlways && !this.done) ga = 0.3;
    if (ga > 0) { c.globalAlpha = ga; c.drawImage(this.full, 0, 0); c.globalAlpha = 1; }
    c.drawImage(this.lockedCv, -pad, -pad);
    if (this.done) { // tamamlandı: çizgiler solar, temiz görsel belirir
      const t = Math.min(1, (now - this.doneT0) / 900); c.globalAlpha = t; c.drawImage(this.full, 0, 0); c.globalAlpha = 1;
      if (t > 0.3) { c.shadowColor = 'rgba(255,214,102,.9)'; c.shadowBlur = 30 * t; c.strokeStyle = 'rgba(255,214,102,.95)'; c.lineWidth = 3 / v.k; c.strokeRect(0, 0, this.W, this.H); c.shadowBlur = 0; }
    }
    for (const a of this.anims) c.drawImage(a.p.bmp, a.p.x - pad, a.p.y - pad);
    for (const p of this.loose) {
      c.save(); c.shadowColor = 'rgba(0,0,0,.45)'; c.shadowBlur = 8 / v.k; c.shadowOffsetY = 3 / v.k; c.drawImage(p.bmp, p.x - pad, p.y - pad); c.restore();
    }
    // ipucu: sıradaki parçanın karesi yanıp söner
    if (this._hintActive(now)) {
      const hp = this.pieces[this.hintId], a = 0.5 - 0.5 * Math.cos(((now % 900) / 900) * 6.2832), x0 = hp.c * s, y0 = hp.r * s;
      c.save(); c.translate(x0 - pad, y0 - pad);
      c.fillStyle = `rgba(255,214,102,${0.15 + 0.4 * a})`; c.fill(hp.path);
      c.shadowColor = `rgba(255,214,102,${0.4 + 0.6 * a})`; c.shadowBlur = (10 + 22 * a) / v.k;
      c.strokeStyle = `rgba(255,236,160,${0.5 + 0.5 * a})`; c.lineWidth = 4 / v.k; c.stroke(hp.path); c.restore();
      // uzaklaştırılmışken de seçilsin diye halka
      c.beginPath(); c.arc(x0 + s / 2, y0 + s / 2, Math.max(s * 0.85, 20 / v.k) * (1 + 0.25 * a), 0, 6.283);
      c.strokeStyle = `rgba(255,214,102,${0.9 - 0.6 * a})`; c.lineWidth = 3 / v.k; c.stroke();
    }
    // mıknatıs vurgusu
    if (this.drag) {
      const p = this.pieces[this.drag.id], [cx, cy] = this._dragCenterWorld(), px = cx - s / 2, py = cy - s / 2;
      if (!this._overTray(this.drag.y - this.drag.lift * 0.4) && Math.hypot(px - p.c * s, py - p.r * s) < this._snapRadius()) {
        c.save(); c.translate(p.c * s - pad, p.r * s - pad); c.strokeStyle = 'rgba(61,220,151,.95)'; c.lineWidth = 3 / v.k; c.shadowColor = 'rgba(61,220,151,.9)'; c.shadowBlur = 14 / v.k; c.stroke(p.path); c.fillStyle = 'rgba(61,220,151,.18)'; c.fill(p.path); c.restore();
      }
    }
    // kilitlenme halkası
    for (const f of this.fx) {
      const t = (now - f.t0) / 450; c.beginPath(); c.arc(f.x, f.y, s * (0.5 + t * 0.9), 0, 6.283);
      c.strokeStyle = `rgba(255,255,255,${0.7 * (1 - t)})`; c.lineWidth = (3 * (1 - t) + 0.5) / v.k; c.stroke();
    }
  }

  _drawTray() {
    const c = this.tctx, d = this.dpr, m = this._trayMetrics(), list = this._trayList();
    c.setTransform(d, 0, 0, d, 0, 0); c.clearRect(0, 0, this.trayRect.width, this.trayRect.height); c.imageSmoothingQuality = 'high';
    const W = this.trayRect.width, first = Math.max(0, Math.floor((this.trayScroll - m.padL) / m.itemW) - 1), last = Math.min(list.length - 1, Math.ceil((this.trayScroll + W - m.padL) / m.itemW));
    for (let i = first; i <= last; i++) {
      const p = this.pieces[list[i]], x = m.padL + i * m.itemW - this.trayScroll + (m.itemW - m.bw) / 2, y = (m.H - m.bw) / 2;
      if (i === 0 && this._hintActive(performance.now())) {
        const a = 0.5 - 0.5 * Math.cos(((performance.now() % 900) / 900) * 6.2832);
        c.save(); c.shadowColor = `rgba(255,214,102,${0.5 + 0.5 * a})`; c.shadowBlur = 8 + 14 * a; c.drawImage(p.bmp, x, y, m.bw, m.bw); c.drawImage(p.bmp, x, y, m.bw, m.bw); c.restore();
      } else c.drawImage(p.bmp, x, y, m.bw, m.bw);
    }
    if (!list.length) { c.fillStyle = 'rgba(255,255,255,.5)'; c.font = '600 14px system-ui'; c.textAlign = 'center'; c.fillText('Tüm parçalar tahtada ✨', W / 2, m.H / 2 + 5); }
    // kenar solması + kaydırma göstergesi
    const total = list.length * m.itemW + m.padL * 2;
    if (total > W) { const bw = Math.max(24, (W / total) * W), bx = (this.trayScroll / (total - W)) * (W - bw); c.fillStyle = 'rgba(255,255,255,.22)'; c.fillRect(bx, m.H - 4, bw, 3); }
  }

  _drawLayer(now) {
    const c = this.lctx, d = this.dpr;
    c.setTransform(1, 0, 0, 1, 0, 0); c.clearRect(0, 0, this.layer.width, this.layer.height); c.setTransform(d, 0, 0, d, 0, 0);
    if (this.drag) {
      const dr = this.drag, p = this.pieces[dr.id], k = Math.max(this.view.k, 30 / this.s), t = Math.min(1, (now - dr.t0) / 140), sc = (dr.s0 + (k - dr.s0) * (1 - Math.pow(1 - t, 3)));
      const bw = (this.s + 2 * this.pad) * sc, L = this.layerRect;
      let cx = dr.x - L.left, cy = dr.y - dr.lift - L.top;
      if (dr.src === 'loose') { cx += dr.grabDX * this.view.k; cy += dr.grabDY * this.view.k; }
      c.save(); c.shadowColor = 'rgba(0,0,0,.5)'; c.shadowBlur = 16; c.shadowOffsetY = 8; c.drawImage(p.bmp, cx - bw / 2, cy - bw / 2, bw, bw); c.restore();
    }
    if (this.confetti.length) {
      const L = this.layerRect;
      for (const q of this.confetti) {
        q.x += q.vx; q.y += q.vy; q.vy += 0.33; q.vx *= 0.99; q.rot += q.vr; q.life++;
        c.save(); c.translate(q.x, q.y); c.rotate(q.rot); c.fillStyle = q.c; c.fillRect(-q.r, -q.r / 2, q.r * 2, q.r); c.restore();
      }
      this.confetti = this.confetti.filter((q) => q.y < L.height + 20 && q.life < 220);
    }
  }
}
