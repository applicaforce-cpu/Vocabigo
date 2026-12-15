// Ses efektleri: dosya gerektirmeden WebAudio ile üretilir.
let ctx = null, enabled = true, haptics = true;
const ac = () => {
  if (!ctx) { const C = window.AudioContext || window.webkitAudioContext; if (!C) return null; ctx = new C(); }
  if (ctx.state === 'suspended') ctx.resume();
  return ctx;
};
function tone({ f = 440, f2, t = 0, d = 0.12, type = 'sine', g = 0.2 }) {
  const a = ac(); if (!a || !enabled) return;
  const o = a.createOscillator(), v = a.createGain(), t0 = a.currentTime + t;
  o.type = type; o.frequency.setValueAtTime(f, t0);
  if (f2) o.frequency.exponentialRampToValueAtTime(f2, t0 + d);
  v.gain.setValueAtTime(0.0001, t0); v.gain.exponentialRampToValueAtTime(g, t0 + 0.012); v.gain.exponentialRampToValueAtTime(0.0001, t0 + d);
  o.connect(v).connect(a.destination); o.start(t0); o.stop(t0 + d + 0.03);
}
const buzz = (ms) => { if (haptics && navigator.vibrate) try { navigator.vibrate(ms); } catch {} };
const SCALE = [0, 2, 4, 7, 9, 12, 14, 16]; // majör pentatonik tırmanışı (seri)
export const sfx = {
  set(on, hap) { enabled = on; haptics = hap; },
  unlock() { ac(); },
  click() { tone({ f: 600, f2: 700, d: 0.05, type: 'triangle', g: 0.1 }); },
  pick() { tone({ f: 420, f2: 600, d: 0.07, type: 'triangle', g: 0.12 }); buzz(6); },
  drop() { tone({ f: 220, f2: 120, d: 0.1, g: 0.22 }); },
  snap(step = 0) {
    const m = Math.pow(2, SCALE[Math.min(step, SCALE.length - 1)] / 12);
    tone({ f: 190, f2: 90, d: 0.08, type: 'triangle', g: 0.32 });
    tone({ f: 740 * m, t: 0.025, d: 0.2, g: 0.15 });
    tone({ f: 1110 * m, t: 0.07, d: 0.24, g: 0.1 });
    buzz(14);
  },
  error() { tone({ f: 180, f2: 120, d: 0.14, type: 'sawtooth', g: 0.08 }); },
  coin() { tone({ f: 988, d: 0.08, type: 'square', g: 0.06 }); tone({ f: 1318, t: 0.08, d: 0.2, type: 'square', g: 0.06 }); },
  complete() {
    [523, 659, 784, 1047, 1319].forEach((f, i) => tone({ f, t: i * 0.11, d: 0.32, type: 'triangle', g: 0.2 }));
    [1568, 2093].forEach((f, i) => tone({ f, t: 0.55 + i * 0.12, d: 0.5, g: 0.08 }));
    buzz([30, 40, 30, 40, 80]);
  },
};
