// Uygulamayı sabit rastgelelik ile aç, 9:16 ekran, kart oyunu seviye seçimine kadar git
// Not: Defterim ekranı için tam derleme 8767 portunda sunulmalı (uygulama-build içinde WordListScreen parçası eksik)
module.exports = async function open(p, seed) {
  await p.addInitScript((seed) => {
    let s = seed >>> 0; Math.random = () => { s = (s + 0x6D2B79F5) >>> 0; let t = s; t = Math.imul(t ^ (t >>> 15), t | 1); t ^= t + Math.imul(t ^ (t >>> 7), t | 61); return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
    const st = document.createElement('style'); st.textContent = 'div[style*="ff6a1a"]{display:none!important}';
    document.addEventListener('DOMContentLoaded', () => document.head.appendChild(st));
  }, seed);
  await p.goto('http://localhost:8767/index.html', { waitUntil: 'networkidle' });
  await p.waitForTimeout(1000);
  for (let i = 0; i < 5; i++) { await p.getByRole('button', { name: /Devam|Hadi/ }).first().click().catch(() => {}); await p.waitForTimeout(450); }
  await p.waitForTimeout(700);
  const close = p.locator('button:has(svg.lucide-x)').first(); if (await close.count()) { await close.click().catch(() => {}); await p.waitForTimeout(400); }
  await p.evaluate(() => window.scrollTo(0, 0));
};
