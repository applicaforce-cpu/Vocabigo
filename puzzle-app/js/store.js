// Kalıcı depolama: profil (localStorage), oyun kaydı (localStorage), kişisel fotoğraf (IndexedDB).
const PROFILE_KEY = 'pz.profile.v1', SAVE_KEY = 'pz.save.v1';
const DEFAULT_PROFILE = { xp: 0, points: 0, packs: ['manzara'], premium: false, sound: true, haptics: true, firstDone: false, completed: 0, dailyDone: {} };

let profile = null;
export function getProfile() {
  if (!profile) {
    try { profile = { ...DEFAULT_PROFILE, ...JSON.parse(localStorage.getItem(PROFILE_KEY) || '{}') }; }
    catch { profile = { ...DEFAULT_PROFILE }; }
  }
  return profile;
}
export function saveProfile() { try { localStorage.setItem(PROFILE_KEY, JSON.stringify(profile)); } catch {} }

export function loadSave() { try { return JSON.parse(localStorage.getItem(SAVE_KEY) || 'null'); } catch { return null; } }
export function writeSave(s) { try { localStorage.setItem(SAVE_KEY, JSON.stringify(s)); } catch (e) { console.warn('kayıt başarısız', e); } }
export function clearSave() { localStorage.removeItem(SAVE_KEY); }

// --- IndexedDB: kişisel fotoğraf (blob) ---
function idb() {
  return new Promise((res, rej) => {
    const r = indexedDB.open('pz-db', 1);
    r.onupgradeneeded = () => r.result.createObjectStore('photos');
    r.onsuccess = () => res(r.result); r.onerror = () => rej(r.error);
  });
}
export async function putPhoto(blob) {
  const db = await idb();
  return new Promise((res, rej) => { const t = db.transaction('photos', 'readwrite'); t.objectStore('photos').put(blob, 'current'); t.oncomplete = res; t.onerror = () => rej(t.error); });
}
export async function getPhoto() {
  const db = await idb();
  return new Promise((res, rej) => { const q = db.transaction('photos').objectStore('photos').get('current'); q.onsuccess = () => res(q.result || null); q.onerror = () => rej(q.error); });
}
