// Reklam katmanı. Şu an SİMÜLASYON: gerçek AdMob/AppLovin SDK'sı bağlanana kadar aynı arayüzü sağlar.
// Mağaza sürümünde (Capacitor) yalnızca bu dosyadaki üç fonksiyonun içi gerçek SDK çağrılarıyla değiştirilir.
import { getProfile } from './store.js';

const isPremium = () => getProfile().premium;

function overlay(html) {
  const el = document.createElement('div'); el.className = 'ad-overlay'; el.innerHTML = html;
  document.getElementById('app').appendChild(el); return el;
}

export const Ads = {
  isPremium,
  /** Oyun ekranının altındaki sabit banner. */
  bannerVisible() { return !isPremium(); },
  /** Ödüllü reklam. Kullanıcı sonuna kadar izlerse true, kapatırsa false döner. Abonede doğrudan true. */
  rewarded(reasonText = 'Ödülü almak için reklamı izle') {
    if (isPremium()) return Promise.resolve(true);
    return new Promise((resolve) => {
      const el = overlay(`
        <div class="ad-card">
          <div class="ad-tag">Ödüllü reklam · test</div>
          <div class="ad-art">▶</div>
          <p>${reasonText}</p>
          <div class="ad-bar"><i></i></div>
          <button class="btn ghost" data-x>Vazgeç</button>
        </div>`);
      const bar = el.querySelector('.ad-bar i'); let t = 0, done = false;
      const total = 3000, t0 = performance.now();
      const tick = () => {
        if (done) return;
        t = performance.now() - t0; bar.style.width = Math.min(100, (t / total) * 100) + '%';
        if (t >= total) { done = true; el.querySelector('p').textContent = 'Ödül hazır!'; const b = el.querySelector('[data-x]'); b.textContent = 'Ödülü al'; b.className = 'btn primary'; b.onclick = () => { el.remove(); resolve(true); }; }
        else requestAnimationFrame(tick);
      };
      el.querySelector('[data-x]').onclick = () => { done = true; el.remove(); resolve(false); };
      requestAnimationFrame(tick);
    });
  },
  /** Geçiş reklamı: yalnızca tamamlama ekranından sonra çağrılır. Abonede gösterilmez. */
  interstitial() {
    if (isPremium()) return Promise.resolve();
    return new Promise((resolve) => {
      const el = overlay(`
        <div class="ad-card wide">
          <div class="ad-tag">Reklam · test</div>
          <div class="ad-art big">AD</div>
          <button class="btn ghost" data-x disabled>Kapat (<span>3</span>)</button>
        </div>`);
      const b = el.querySelector('[data-x]'), sp = b.querySelector('span'); let n = 3;
      const iv = setInterval(() => { n--; if (n <= 0) { clearInterval(iv); b.disabled = false; b.textContent = 'Kapat ✕'; } else sp.textContent = n; }, 1000);
      b.onclick = () => { clearInterval(iv); el.remove(); resolve(); };
    });
  },
};
