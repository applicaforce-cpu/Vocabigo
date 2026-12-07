// avatar.js — ortak vektör avatar + doğal hareket motoru (HyperFrames şablonlarına __AVATAR_JS__ ile gömülür).
// Her kare yalnızca zamanın saf fonksiyonudur (render sırasında kareler sırasız çizilebilir).
//   setupRigs(tl, TOTAL, BEATS, defs, whoOf)   defs: [{ sel:"#avCan", preset:"can", who:"can", dir:1 }]
//   Hareketler: yavaş baş sallanması, konuşurken öne eğilme + hafif kafa eğimi, nefes, düzensiz göz kırpma,
//   göz bebeği kayması, vurguda kaş kalkması, ağzın sesle kademeli açılması, dinleyen avatarın hafif başını sallaması.
const AV_PRESETS = {
  can: { skin: "#f4c7a1", skinDk: "#dba57d", brow: "#2a1a14", shirt: "#1d2b52", glasses: true,
    shirtExtra: '<path d="M120 352 Q200 392 280 352 L296 380 Q200 430 104 380Z" fill="#14203f"/><path d="M168 388 V460 M232 388 V460" stroke="#ff6a1a" stroke-width="8" stroke-linecap="round"/>',
    hair: '<path d="M92 200 C80 98 140 54 204 56 C272 58 322 104 308 204 C292 152 252 130 204 132 C156 132 114 152 92 200Z" fill="#241a1a"/><path d="M130 104 C150 70 214 58 262 90 C230 82 170 84 130 104Z" fill="#3a2b2b"/>' },
  emma: { skin: "#e9b48c", skinDk: "#cf966d", brow: "#4a2a1a", shirt: "#2f9e8f", glasses: false,
    backHair: '<ellipse cx="200" cy="230" rx="128" ry="150" fill="#6b3a22"/><circle cx="330" cy="120" r="46" fill="#6b3a22"/>',
    shirtExtra: '<path d="M110 480 L130 372 Q200 392 270 372 L290 480Z" fill="#ff7a66"/><path d="M150 372 L140 340 M250 372 L260 340" stroke="#ff7a66" stroke-width="12" stroke-linecap="round"/><rect x="224" y="408" width="62" height="34" rx="9" fill="#fff6e5"/><rect x="232" y="418" width="46" height="6" rx="3" fill="#ff7a66"/><rect x="232" y="428" width="30" height="5" rx="3" fill="#2f9e8f"/>',
    hair: '<path d="M90 214 C78 102 142 56 204 58 C270 60 324 108 310 214 C300 168 270 124 226 108 C190 150 130 160 90 214Z" fill="#7d4528"/><path d="M226 108 C250 96 280 112 296 138" stroke="#9a5a36" stroke-width="10" fill="none" stroke-linecap="round"/>' },
};

function avatarSVG(o) {
  const eye = (cx) => `<g class="pup"><ellipse cx="${cx}" cy="218" rx="13" ry="17" fill="#2a1a14"/><circle cx="${cx + 4}" cy="211" r="5" fill="#fff"/></g>`;
  return `<svg viewBox="0 0 400 480">
    <g class="body" style="transform-origin:200px 480px">
      <path d="M40 480 C40 372 112 338 200 338 C288 338 360 372 360 480 Z" fill="${o.shirt}"/>${o.shirtExtra || ""}
    </g>
    <rect x="165" y="270" width="70" height="86" rx="26" fill="${o.skinDk}"/>
    <g class="head" style="transform-origin:200px 320px">
      ${o.backHair || ""}
      <ellipse cx="92" cy="222" rx="20" ry="26" fill="${o.skin}"/><ellipse cx="308" cy="222" rx="20" ry="26" fill="${o.skin}"/>
      <ellipse cx="200" cy="208" rx="108" ry="120" fill="${o.skin}"/>
      ${o.hair}
      <g class="eyes" style="transform-origin:200px 218px">${eye(152)}${eye(248)}</g>
      <g class="brows" style="transform-origin:200px 176px"><path d="M126 180 Q152 164 178 178 M222 178 Q248 164 274 180" stroke="${o.brow}" stroke-width="9" fill="none" stroke-linecap="round"/></g>
      ${o.glasses ? '<g fill="none" stroke="#1d1d27" stroke-width="7"><circle cx="152" cy="218" r="42"/><circle cx="248" cy="218" r="42"/><path d="M194 214 Q200 206 206 214"/></g>' : ""}
      <path d="M196 238 Q200 250 208 246" stroke="${o.skinDk}" stroke-width="6" fill="none" stroke-linecap="round"/>
      <circle cx="118" cy="262" r="18" fill="#ff8a7a" opacity=".38"/><circle cx="282" cy="262" r="18" fill="#ff8a7a" opacity=".38"/>
      <g class="mc"><path d="M168 284 Q200 312 232 284" stroke="#7a2a2a" stroke-width="8" fill="none" stroke-linecap="round"/></g>
      <g class="mo" style="transform-origin:200px 283px;opacity:0">
        <path d="M172 283 Q200 276 228 283 Q232 322 200 326 Q168 322 172 283Z" fill="#7a2a2a"/>
        <ellipse cx="200" cy="314" rx="17" ry="9" fill="#ff7b7b"/>
        <path d="M176 284 Q200 279 224 284 L222 294 Q200 289 178 294Z" fill="#fff"/>
      </g>
    </g>
  </svg>`;
}

function setupRigs(tl, TOTAL, BEATS, defs, whoOf) {
  const $ = (s) => document.querySelector(s);
  const clamp = (x, a = 0, b = 1) => Math.max(a, Math.min(b, x));
  const rigs = defs.map((d, k) => {
    const host = $(d.sel);
    host.innerHTML = '<div class="bnc" style="width:100%;height:100%;transform-origin:50% 100%">' + avatarSVG(AV_PRESETS[d.preset]) + "</div>";
    d.bnc = host.querySelector(".bnc");
    const q = (c) => host.querySelector(c);
    // düzensiz göz kırpma zamanları (deterministik)
    const blinks = []; let bt = 0.9 + k * 0.7;
    for (let i = 0; bt < TOTAL + 4; i++) { blinks.push(bt); bt += 2.1 + 2.4 * Math.abs(Math.sin((i + 1) * 12.9898 + k * 7.3)); if (i % 5 === 3) blinks.push(bt - 0.22); }
    return Object.assign(d, { ph: [k * 1.7 + 0.3, k * 2.9 + 1.1, k * 4.1 + 0.6], blinks, body: q(".body"), head: q(".head"), eyes: q(".eyes"), pups: [...host.querySelectorAll(".pup")], brows: q(".brows"), mc: q(".mc"), mo: q(".mo") });
  });
  // bir konuşmacının t anındaki ses zarfı (0..1)
  const E = (who, t) => {
    for (const b of BEATS) {
      if (whoOf(b) !== who || !b.env || !b.env.length || t < b.start || t >= b.start + b.dur) continue;
      const x = (t - b.start) * 20, i = Math.floor(x), f = x - i, a = b.env[Math.min(i, b.env.length - 1)] || 0, c = b.env[Math.min(i + 1, b.env.length - 1)] || 0;
      return a + (c - a) * f;
    }
    return 0;
  };
  const avg = (who, t, w, n) => { let s = 0; for (let i = 0; i < n; i++) s += E(who, t - (w * i) / (n - 1)); return s / n; };

  function frame(t) {
    rigs.forEach((r, idx) => {
      const other = rigs[(idx + 1) % rigs.length], ph = r.ph;
      const lip = clamp(avg(r.who, t + 0.03, 0.09, 4) * 1.12);          // ağız: kısa pencere, yumuşatılmış
      const slow = avg(r.who, t, 0.55, 12);                              // vurgu / enerji: yavaş (yumuşak başlar, yavaş söner)
      const listen = clamp(1 - slow * 3) * clamp(avg(other.who, t, 0.4, 6) * 3);
      // baş: yavaş sallanma + konuşurken öne eğilme ve hafif eğim; dinlerken küçük başlama
      const rot = 1.5 * Math.sin(t * 0.63 + ph[0]) + 0.9 * Math.sin(t * 1.71 + ph[1]) + r.dir * slow * 2.6 + listen * 1.6 * Math.max(0, Math.sin(t * 1.3 + ph[2]));
      const dx = 3.2 * Math.sin(t * 0.52 + ph[1]) + r.dir * slow * 3;
      const dy = 2.2 * Math.sin(t * 0.91 + ph[0]) + slow * 5 + listen * 3 * Math.max(0, Math.sin(t * 1.3 + ph[2]));
      r.head.style.transform = `translate(${dx.toFixed(2)}px,${dy.toFixed(2)}px) rotate(${rot.toFixed(2)}deg) scale(${(1 + 0.018 * slow).toFixed(4)})`;
      // gövde: nefes
      const br = Math.sin(t * 1.55 + ph[0]);
      r.body.style.transform = `translateY(${(1.2 * br).toFixed(2)}px) scaleY(${(1 + 0.009 * br).toFixed(4)})`;
      // göz kırpma
      let bl = 0; for (const b of r.blinks) { const u = Math.abs(t - b - 0.07) / 0.07; if (u < 1) bl = Math.max(bl, 1 - u); }
      r.eyes.style.transform = `scaleY(${(1 - 0.93 * bl).toFixed(3)})`;
      // göz bebeği: yavaş kayma, konuşmayan avatar konuşana bakar
      const gx = 2.4 * Math.sin(t * 0.37 + ph[2]) + (slow < 0.05 ? r.dir * 3.5 * clamp(avg(other.who, t, 0.8, 6) * 4) : 0);
      const gy = 1.5 * Math.sin(t * 0.29 + ph[0]);
      r.pups.forEach((p) => (p.style.transform = `translate(${gx.toFixed(2)}px,${gy.toFixed(2)}px)`));
      // kaşlar: vurguda hafifçe kalkar
      const up = clamp((slow - 0.4) * 2.8);
      r.brows.style.transform = `translateY(${(-6 * up + 1.2 * Math.sin(t * 0.8 + ph[1])).toFixed(2)}px) rotate(${(-1.5 * up).toFixed(2)}deg)`;
      // ağız: kademeli açılma (tek şekil, ölçekle), kapalıyken gülümseme
      const sy = 0.14 + 0.9 * lip, sx = 0.84 + 0.2 * lip + 0.05 * Math.sin(t * 9 + ph[0]) * lip;
      r.mo.style.opacity = lip > 0.07 ? 1 : 0; r.mc.style.opacity = lip > 0.07 ? 0 : 1;
      r.mo.style.transform = `scale(${sx.toFixed(3)},${sy.toFixed(3)})`;
    });
  }
  const st = { p: 0 };
  tl.to(st, { p: 1, duration: TOTAL, ease: "none", onUpdate() { frame(st.p * TOTAL); } }, 0);
  frame(0);
  return rigs;
}
