/* Shadowly kapanış kartları: 5 tema, videolar arasında sırayla döner. window.CTA(tl, başlangıç, tema) */
window.CTA = function (tl, at, theme, slogan) {
  const root = document.querySelector("#s5");
  const NAVY = "radial-gradient(circle at 50% 40%,#1a2850,#0d1730 72%)", ORANGE = "#ff9f1c";   // tek marka ailesi, motif temaya göre
  const T = {
    night:  { bg: NAVY, fg: "#fff", acc: ORANGE, slogan: "Speak fluently." },
    zipper: { bg: NAVY, fg: "#fff", acc: ORANGE, slogan: "Speak without thinking." },
    echo:   { bg: NAVY, fg: "#fff", acc: ORANGE, slogan: "Speak naturally." },
    chat:   { bg: NAVY, fg: "#fff", acc: ORANGE, slogan: "More practice.<br>More fluency." },
    daily:  { bg: NAVY, fg: "#fff", acc: ORANGE, slogan: "Practice daily.<br>Speak fluently." },
  }[theme];
  const el = (css, html, parent = root) => { const d = document.createElement("div"); d.style.cssText = css; d.innerHTML = html || ""; parent.appendChild(d); return d; };
  root.innerHTML = ""; root.style.background = T.bg;
  const art = el("position:absolute;left:0;right:0;top:300px;height:420px");
  const pop = (node, t, v = { scale: 0, opacity: 0 }) => tl.from(node, { ...v, duration: 0.3, ease: "back.out(2)" }, t);
  if (theme === "night") [90, 170, 260, 150, 320, 200, 130, 240, 100].forEach((h, i) => {
    const b = el(`position:absolute;left:${230 + i * 72}px;top:${210 - h / 2}px;width:30px;height:${h}px;border-radius:15px;background:${T.acc}`, "", art);
    tl.fromTo(b, { scaleY: 0.3 }, { scaleY: 1, duration: 0.3 + (i % 3) * 0.08, yoyo: true, repeat: 7, ease: "sine.inOut" }, at + i * 0.04);
  });
  if (theme === "zipper") for (let i = 0; i < 17; i++) {
    const gap = Math.sin((Math.PI * i) / 16) * 120;
    [-1, 1].forEach(dir => {
      const tooth = el(`position:absolute;left:${120 + i * 50}px;top:180px;width:34px;height:64px;border-radius:12px;background:${T.acc};border:6px solid #fff3df`, "", art);
      tl.fromTo(tooth, { y: dir * 26 }, { y: dir * (26 + gap), duration: 0.6, ease: "back.out(1.6)" }, at + 0.15 + i * 0.025);
    });
  }
  if (theme === "echo") [0.18, 0.35, 0.6, 1].forEach((o, i) => {
    const w = el(`position:absolute;left:0;right:0;top:${i * 95}px;text-align:center;font-size:110px;font-weight:800;color:${T.acc}`, `<span style="opacity:${o}">SAY IT</span>`, art);
    tl.from(w, { y: (3 - i) * 95, opacity: 0, duration: 0.5, ease: "power3.out" }, at + 0.1);
  });
  if (theme === "chat") [["Hello!", 130, 40, "#fff"], ["Nice to meet you.", 370, 180, T.acc], ["Me too!", 190, 320, "#fff"]].forEach(([t, x, y, c], i) => {
    pop(el(`position:absolute;left:${x}px;top:${y}px;padding:24px 46px;border-radius:50px;background:${c};color:#0d1730;font-size:52px;font-weight:700`, t, art), at + 0.1 + i * 0.3);
  });
  if (theme === "daily") ["M", "T", "W", "T", "F", "S", "S"].forEach((d, i) => {
    const c = el(`position:absolute;left:${100 + i * 130}px;top:170px;width:104px;height:104px;border-radius:52px;border:6px solid ${T.acc};color:${T.fg};font-size:46px;font-weight:800;text-align:center;line-height:92px`, d, art);
    tl.to(c, { backgroundColor: T.acc, color: "#0d1730", duration: 0.1 }, at + 0.25 + i * 0.2);
    pop(c, at + i * 0.04);
  });
  const name = el(`position:absolute;left:0;right:0;top:760px;text-align:center;font-size:160px;font-weight:800;letter-spacing:-.04em;color:${T.fg}`, `Shadow<span style="color:${T.acc}">ly</span>`);
  const sl = el(`position:absolute;left:60px;right:60px;top:${(slogan || T.slogan).split("<br>").length > 2 ? 965 : 990}px;text-align:center;font-size:72px;font-weight:700;line-height:1.3;color:${T.fg}`, slogan || T.slogan);
  const row = el(`position:absolute;left:0;right:0;top:${(slogan || T.slogan).split("<br>").length > 2 ? 1290 : 1200}px;display:flex;justify-content:center;align-items:center;gap:36px`,
    '<img src="assets/cta/appstore.svg" style="height:124px"><img src="assets/cta/googleplay.png" style="height:124px">');
  tl.from(name, { y: 60, opacity: 0, duration: 0.35, ease: "power3.out" }, at);
  tl.from(sl, { y: 40, opacity: 0, duration: 0.35, ease: "power3.out" }, at + 0.2);
  pop(row, at + 0.4);
};
