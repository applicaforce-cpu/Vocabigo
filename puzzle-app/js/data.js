// Sabit veriler: koleksiyonlar, parça seçenekleri, rütbeler, ayarlar.
export const CONFIG = {
  // Günün Yapbozu bulut adresi. Boş bırakılırsa (veya ulaşılamazsa) tarihten türeyen yerel yapboz kullanılır.
  // Beklenen JSON: { "date":"2026-12-15", "title":"…", "image":"https://…/gorsel.jpg", "pieces":144 }
  DAILY_URL: '',
  FREE_EDGE_HINTS: 2,     // yapboz başına ücretsiz "kenar parçaları" hakkı
  FREE_GHOST_HINTS: 3,    // yapboz başına ücretsiz "arka plan ipucu" hakkı
  REWARD_HINT_GRANT: 3,   // ödüllü reklamla verilen ek hak
  GHOST_MS: 7000,
};

export const PIECE_OPTIONS = [
  { n: 16,   cols: 4,  rows: 4,  label: 'Başlangıç' },
  { n: 36,   cols: 6,  rows: 6,  label: 'Kolay' },
  { n: 64,   cols: 8,  rows: 8,  label: 'Orta' },
  { n: 144,  cols: 12, rows: 12, label: 'Zor' },
  { n: 256,  cols: 16, rows: 16, label: 'Uzman', locked: true },
  { n: 500,  cols: 20, rows: 25, label: 'Usta', locked: true },
  { n: 1000, cols: 25, rows: 40, label: 'Efsane', locked: true },
];
export const TUTORIAL_GRID = { n: 9, cols: 3, rows: 3 };
// Kişisel fotoğrafta bu parça sayısı ve üzeri ödüllü reklam / abonelik ister.
export const PHOTO_LOCK_FROM = 144;

export const CATEGORIES = [
  { id: 'manzara', name: 'Manzaralar', emoji: '🏔️', cost: 0,
    images: ['Gün Doğumu', 'Dolunay Gecesi', 'Yeşil Vadi', 'Mor Alacakaranlık'] },
  { id: 'uzay', name: 'Uzay', emoji: '🪐', cost: 120,
    images: ['Pembe Bulutsu', 'Halkalı Gezegen', 'Ateş Bulutsusu', 'Zümrüt Galaksi'] },
  { id: 'desen', name: 'Desenler', emoji: '🔮', cost: 300,
    images: ['Gökkuşağı Mandala', 'Neon Daireler', 'Kaleydoskop', 'Kristal Mozaik'] },
  { id: 'sehir', name: 'Şehir Işıkları', emoji: '🌃', cost: 500,
    images: ['Gün Batımı Şehri', 'Mavi Gece', 'Pembe Ufuk', 'Yeşil Gökyüzü'] },
];
export const imgUrl = (cat, i, thumb = false) => `assets/img/${cat}/${thumb ? 't' : ''}${i + 1}.webp`;

export const RANKS = [
  { name: 'Çırak', xp: 0 }, { name: 'Meraklı', xp: 150 }, { name: 'Ustalaşan', xp: 500 },
  { name: 'Usta', xp: 1200 }, { name: 'Üstat', xp: 3000 }, { name: 'Efsane', xp: 7000 },
];
export function rankOf(xp) {
  let i = 0; for (let k = 0; k < RANKS.length; k++) if (xp >= RANKS[k].xp) i = k;
  const cur = RANKS[i], next = RANKS[i + 1] || null;
  const pct = next ? (xp - cur.xp) / (next.xp - cur.xp) : 1;
  return { index: i, name: cur.name, next, pct, base: cur.xp };
}
export const rewardFor = (n) => ({ xp: n, points: Math.round(n * 0.8) + 10 });

export const DAILY_PIECES = [36, 64, 144, 64, 144, 256, 100].map((n) => (n === 100 ? 64 : n));
export function dateKey(d = new Date()) {
  const p = (x) => String(x).padStart(2, '0');
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())}`;
}
export function dayNumber(key) { const [y, m, d] = key.split('-').map(Number); return Math.floor(Date.UTC(y, m - 1, d) / 864e5); }
export const fmtTime = (ms) => {
  const s = Math.floor(ms / 1000), h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), r = s % 60;
  const p = (x) => String(x).padStart(2, '0');
  return h ? `${h}:${p(m)}:${p(r)}` : `${m}:${p(r)}`;
};
