import sys, re as _r; sys.path.insert(0,'/tmp/claude-0/s/642683015047/scratchpad/gen'); from common import page
vars_='--bg: #0b1222; --fg: #eef1f7; --a1: #cfd8e6; --a2: #e0a3b3; --card: #141d31; --line: #253049; --mute: #98a3b8; --frame: rgba(238,241,247,.22);'
fix=[('#25374a','#1c2740'),('#0a0e13','#070c18'),('var(--steel)','var(--a2)'),('var(--ice); color: #0e1318','var(--fg); color: #0b1222'),('#8ea2b4','#98a3b8'),('rgba(6,9,13,.92)','rgba(11,18,34,.92)'),('#2a3947','#253049')]
TK=["Reply to emails","Pay the bill","Call the dentist","Laundry","Finish the report"]
tasks=''.join(f'<div class="tk" id="tk{i}"><i></i>{t}<s>●</s></div>' for i,t in enumerate(TK))
css='''      #h0 { left: 70px; right: 70px; top: 230px; font-size: 104px; font-weight: 800; line-height: 1; letter-spacing: -0.045em; }
      #h0 em, .big em { font-style: normal; color: var(--a2); }
      #tok { position: absolute; left: 340px; top: 620px; width: 400px; height: 400px; border-radius: 50%; background: radial-gradient(circle at 42% 38%, #eef1f7, #cfd8e6 45%, #6f7fa0 100%); box-shadow: 0 0 120px rgba(207,216,230,.35); display: flex; align-items: center; justify-content: center; color: #0b1222; font-size: 76px; font-weight: 800; letter-spacing: -0.03em; }
      #lock { position: absolute; left: 470px; top: 860px; width: 140px; height: 170px; opacity: 0; }
      #bub { position: absolute; left: 150px; right: 150px; top: 1120px; padding: 34px 40px; border-radius: 34px 34px 34px 8px; background: #1d2742; border: 2px solid var(--a2); font-size: 60px; font-weight: 800; letter-spacing: -0.03em; text-align: center; opacity: 0; }
      .lp { position: absolute; left: 0; right: 0; text-align: center; font-size: 70px; font-weight: 800; color: var(--mute); opacity: 0; }
      #lp1 { top: 1110px; } #lp2 { top: 1210px; } #lp3 { top: 1310px; }
      #h3 { top: 230px; font-size: 104px; line-height: 1.02; }
      #rc { position: absolute; left: 270px; right: 270px; top: 700px; height: 400px; background: #eef1f7; color: #1b2337; padding: 44px 44px; border-radius: 10px; opacity: 0; font-family: inherit; }
      #rc .k { font-size: 34px; font-weight: 800; letter-spacing: .16em; text-align: center; }
      #rc .r { display: flex; justify-content: space-between; font-size: 38px; font-weight: 700; margin-top: 30px; border-bottom: 3px dashed #c3cad8; padding-bottom: 14px; }
      #rc .t { display: flex; justify-content: space-between; font-size: 44px; font-weight: 800; margin-top: 34px; color: #9a4a5c; }
      #h4 { top: 230px; font-size: 104px; line-height: 1.02; }
      #tks { position: absolute; left: 160px; right: 160px; top: 600px; }
      .tk { height: 112px; border-radius: 24px; background: var(--card); border: 2px solid var(--line); margin-bottom: 18px; display: flex; align-items: center; gap: 24px; padding: 0 34px; font-size: 48px; font-weight: 700; opacity: 0; }
      .tk i { width: 40px; height: 40px; border-radius: 50%; border: 4px solid var(--mute); flex: none; }
      .tk s { margin-left: auto; text-decoration: none; color: var(--a2); font-size: 34px; }
      #trk { position: absolute; left: 160px; right: 160px; top: 1290px; height: 14px; border-radius: 7px; background: var(--line); opacity: 0; }
      #me { position: absolute; left: 400px; top: 1265px; width: 64px; height: 64px; border-radius: 50%; background: var(--a1); box-shadow: 0 0 30px rgba(207,216,230,.5); opacity: 0; }
      #sb { position: absolute; left: 720px; top: 1336px; font-size: 36px; font-weight: 800; color: var(--mute); opacity: 0; white-space: nowrap; }
      #sbm { position: absolute; left: 756px; top: 1262px; width: 8px; height: 70px; border-radius: 4px; background: var(--a2); opacity: 0; }
      #h5 { top: 230px; font-size: 104px; line-height: 1.02; }
      #cap { position: absolute; left: 150px; right: 150px; top: 680px; height: 200px; opacity: 0; }
      #cap .bar { position: absolute; left: 40px; right: 40px; top: 70px; height: 60px; border-radius: 30px; background: rgba(207,216,230,.14); overflow: hidden; }
      #capf { height: 100%; width: 0%; background: linear-gradient(90deg, #cfd8e6, #e0a3b3); border-radius: 30px; }
      #cap .e { position: absolute; top: 40px; width: 16px; height: 120px; border-radius: 8px; background: var(--fg); }
      #cap .l { position: absolute; top: 175px; font-size: 38px; font-weight: 800; color: var(--mute); }
      #cap .m { position: absolute; left: 0; right: 0; top: -10px; text-align: center; font-size: 44px; font-weight: 800; color: var(--a1); }
      .tb { position: absolute; left: 150px; right: 150px; height: 140px; border-radius: 28px; display: flex; align-items: center; justify-content: center; font-size: 60px; font-weight: 800; opacity: 0; }
      #tb1 { top: 1000px; border: 3px dashed #5a647c; color: var(--mute); }
      #tb1 b { text-decoration: line-through; text-decoration-thickness: 6px; text-decoration-color: var(--a2); font-weight: 800; }
      #tb2 { top: 1170px; background: #1d2742; border: 3px solid var(--a1); color: var(--fg); }
      #appt { top: 150px; }
      #app { left: 190px; width: 700px; top: 300px; height: 952px; }
      #app img { width: 700px; }
      #h8 { left: 60px; right: 60px; top: 240px; text-align: center; font-size: 90px; line-height: 1.02; }
      #br { position: absolute; left: 540px; top: 900px; width: 300px; height: 300px; margin: -150px 0 0 -150px; border-radius: 50%; background: radial-gradient(circle at 45% 40%, rgba(238,241,247,.9), rgba(207,216,230,.55) 50%, rgba(224,163,179,.25)); box-shadow: 0 0 90px rgba(207,216,230,.35); opacity: 0; }
      #brt { position: absolute; left: 0; right: 0; top: 860px; text-align: center; font-size: 72px; font-weight: 800; color: #0b1222; opacity: 0; }
      #h9 { left: 60px; right: 60px; top: 520px; text-align: center; font-size: 92px; line-height: 1.04; }
      #pill { position: absolute; left: 150px; width: 780px; top: 1020px; height: 150px; border-radius: 40px; border: 4px solid var(--a2); background: rgba(207,216,230,.08); display: flex; align-items: center; justify-content: center; gap: 24px; font-size: 50px; white-space: nowrap; font-weight: 800; color: var(--fg); }
      #pill i { font-style: normal; font-size: 64px; color: var(--a2); }
      #ptp { left: 540px; top: 1095px; }
      #fr { position: absolute; left: 0; right: 0; top: 1260px; text-align: center; font-size: 66px; font-weight: 800; color: var(--a2); opacity: 0; }
'''
scene=f'''        <div class="abs" id="h0">You finally <em>sit down</em>.</div>
        <div id="tok">REST</div>
        <svg id="lock" viewBox="0 0 140 170"><path d="M30 70 V48 a40 40 0 0 1 80 0 V70" fill="none" stroke="#e0a3b3" stroke-width="14"/><rect x="10" y="70" width="120" height="96" rx="18" fill="#e0a3b3"/><circle cx="70" cy="112" r="12" fill="#0b1222"/></svg>
        <div id="bub">"You haven't earned this."</div>
        <div class="lp" id="lp1">↻ scroll</div><div class="lp" id="lp2">↻ one more thing</div><div class="lp" id="lp3">↻ another</div>
        <div class="big abs" id="h3">Why does rest need a <em>receipt</em>?</div>
        <div id="rc"><div class="k">REST RECEIPT</div><div class="r"><span>Tasks done</span><span>0 / 5</span></div><div class="r"><span>Rest earned</span><span>0 min</span></div><div class="t"><span>Balance</span><span>DENIED</span></div></div>
        <div class="big abs" id="h4">The list <em>never closes</em>.</div>
        <div id="tks">{tasks}</div>
        <div id="trk"></div><div id="sbm"></div><div id="sb">should be</div><div id="me"></div>
        <div class="big abs" id="h5">Give rest a <em>start</em> and an <em>end</em>.</div>
        <div id="cap"><div class="m">1 minute</div><div class="bar"><div id="capf"></div></div><div class="e" style="left:20px"></div><div class="e" style="right:20px"></div><div class="l" style="left:0">START</div><div class="l" style="right:0">END</div></div>
        <div class="tb" id="tb1"><b>stolen time</b></div>
        <div class="tb" id="tb2">planned time ✓</div>
        <div id="appt" class="abs">One minute. <em>On purpose.</em></div>
        <div id="app" class="abs"><img class="f" src="assets/app/a0.jpg" alt="" /></div>
        <div class="big abs" id="h8">Breathe with me <em>once</em>.</div>
        <div id="br"></div>
        <div id="brt">In…</div>
        <div id="fr">That one was free.</div>
        <div class="big abs" id="h9">Next time the guilt shows up, it's <em>one tap away</em>.</div>
        <div id="pill"><i>≈</i>Calm my mind (60 s)</div>
        <div class="tp" id="ptp"></div>
'''
js='''      tl.set([".big", "#lock", "#bub", ".lp", "#rc", ".tk", "#trk", "#me", "#sb", "#sbm", "#cap", ".tb", "#appt", "#app", "#br", "#brt", "#fr", "#ov2", ".ovx", "#vcalm", "#h9", "#pill"], { opacity: 0 }, 0);
      // s01: başlık ve REST küresi ilk karede hazır; ses "kazanmadın" der, kilit iner
      tl.fromTo("#tok", { scale: 0.96 }, { scale: 1.03, duration: 1.2, ease: "sine.inOut", yoyo: true, repeat: 1 }, 0);
      tl.fromTo("#bub", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.voice - 0.1);
      tl.fromTo("#lock", { opacity: 0, y: -160 }, { opacity: 1, y: 0, duration: 0.35, ease: "bounce.out", immediateRender: false }, C.earned - 0.2);
      tl.to("#tok", { filter: "grayscale(1) brightness(.55)", duration: 0.4 }, C.earned);
      // s02: dinlenme yerine döngüler
      hide(["#bub"], C.s02 - 0.1);
      tl.fromTo("#lp1", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.25, immediateRender: false }, C.scroll2 - 0.1);
      tl.fromTo("#lp2", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.25, immediateRender: false }, C.get2 - 0.1);
      tl.fromTo("#lp3", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.25, immediateRender: false }, C.another - 0.1);
      tl.to("#tok", { scale: 0.6, opacity: 0.4, duration: 1.2, ease: "power2.in" }, C.get2);
      // s03: dinlenme fişi
      hide(["#h0", "#tok", "#lock", ".lp"], C.s03 - 0.15);
      pop("#h3", C.s03 + 0.05);
      tl.fromTo("#rc", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.4, ease: "power2.out", immediateRender: false }, C.s03 + 0.3);
      // s04: liste hiç kapanmıyor; arkada tıklayan işler; "geride kalma" pisti
      hide(["#h3", "#rc"], C.s04 - 0.15);
      pop("#h4", C.s04 + 0.05);
      tl.fromTo(".tk", { opacity: 0, x: -40 }, { opacity: 1, x: 0, duration: 0.25, stagger: 0.12, immediateRender: false }, C.list4 - 0.1);
      tl.to(".tk s", { opacity: 0.2, duration: 0.3, yoyo: true, repeat: 7, stagger: 0.1 }, C.ticking - 0.2);
      tl.fromTo(["#trk", "#sb", "#sbm"], { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.break4 - 0.3);
      tl.fromTo("#me", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.break4 - 0.3);
      tl.to("#me", { x: -230, duration: 1.0, ease: "power2.in" }, C.falling - 0.2);
      // s05: başlangıcı ve sonu olan bir dakika
      hide(["#h4", "#tks", "#trk", "#me", "#sb", "#sbm"], C.s05 - 0.15);
      pop("#h5", C.s05 + 0.05);
      tl.fromTo("#cap", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.start5 - 0.2);
      tl.to("#capf", { width: "100%", duration: 1.6, ease: "none" }, C.end5 - 0.1);
      tl.fromTo("#tb1", { opacity: 0 }, { opacity: 1, duration: 0.25, immediateRender: false }, C.stolen - 0.2);
      tl.fromTo("#tb2", { opacity: 0, scale: 0.85 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)", immediateRender: false }, C.planned - 0.1);
      hide(["#h5", "#cap", ".tb"], C.s06 - 0.85);
      // s06-s07: gerçek ekran kaydı
      const vt = (id, src) => { const v = document.getElementById(id); return +v.dataset.start + (src + 3 - +v.dataset.mediaStart); };
      tl.fromTo("#appt", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.s06 - 0.5);
      tl.fromTo("#app", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false }, C.s06 - 0.75);
      tl.set("#ov2", { opacity: 1 }, C.s06 - 0.5);
      dot("#tcm", vt("vA", 1.383) - 0.1); dot("#tbn", vt("vA", 4.708) - 0.1); dot("#tok2", vt("vA", 7.346) - 0.1); dot("#tnn", vt("vA", 11.719) - 0.1);
      tl.set("#vfd", { opacity: 0 }, vt("vA", 1.383) + 0.25); tl.set("#vfd", { opacity: 1 }, vt("vA", 11.719) + 0.3);
      tl.to("#vcalm", { opacity: 1, duration: 0.5, ease: "power1.out" }, vt("vA", 11.719) + 0.45);
      tl.to("#appt", { opacity: 0, duration: 0.2 }, C.s07 - 0.2);
      tl.fromTo("#appt2", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.s07 - 0.05);
      tl.set(["#app", "#ov2"], { opacity: 0 }, C.s08 - 0.25); tl.to("#appt2", { opacity: 0, duration: 0.2 }, C.s08 - 0.25);
      // s08: birlikte bir nefes (In: genişler, out: küçülür)
      pop("#h8", C.s08 - 0.15);
      tl.fromTo("#br", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 0.6, duration: 0.4, immediateRender: false }, C.breathe8);
      tl.to("#br", { scale: 1.6, duration: C.out8 - C.in8 - 0.1, ease: "sine.inOut" }, C.in8 - 0.1);
      tl.fromTo("#brt", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.in8 - 0.1);
      tl.set("#brt", { textContent: "…out" }, C.out8 - 0.1);
      tl.to("#br", { scale: 0.6, duration: C.free8 - C.out8 - 0.4, ease: "sine.inOut" }, C.out8 - 0.1);
      tl.to("#brt", { opacity: 0, duration: 0.3 }, C.free8 - 0.6);
      tl.fromTo("#fr", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.free8 - 0.5);
      // s09: köprü, suçluluk bir dahaki gelişinde o dakika bir dokunuş uzakta
      tl.to(["#h8", "#br", "#fr"], { opacity: 0, duration: 0.45 }, C.s09 - 0.5);
      pop("#h9", C.s09 - 0.05);
      tl.fromTo("#pill", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.4, ease: "power3.out", immediateRender: false }, C.minute9 - 0.3);
      tl.to("#pill", { scale: 0.94, duration: 0.12, yoyo: true, repeat: 1 }, C.tap9);
      dot("#ptp", C.tap9 + 0.02);
      tl.to("#pill", { boxShadow: "0 0 0 6px rgba(207,216,230,.35), 0 0 70px rgba(207,216,230,.45)", duration: 0.4 }, C.tap9 + 0.1);
'''
out='/home/user/Vocabigo/stuckflow/v22/index.html'
page(vars_,fix,css,scene,js,'A focus tool. Not medical advice.',out)
h=open(out).read()
h=_r.sub(r'      #endcard \{.*?#endcard \.d \{[^\n]*\n', '''      #endcard { background: linear-gradient(#0b1222 0%, #121c36 55%, #0b1222 100%); opacity: 0; color: var(--fg); overflow: hidden; }
      #endcard .mo { position: absolute; left: 390px; top: 470px; width: 300px; height: 300px; border-radius: 50%; background: radial-gradient(circle at 40% 38%, #f4f6fb, #cfd8e6 60%, #9aa8c2); box-shadow: 0 0 120px rgba(207,216,230,.45); }
      #endcard .hz { position: absolute; left: 0; right: 0; top: 700px; height: 1220px; background: linear-gradient(#0b1222, #0b1222); border-top: 3px solid rgba(207,216,230,.35); }
      #endcard .tg { position: absolute; left: 0; right: 0; top: 740px; text-align: center; font-size: 150px; font-weight: 800; letter-spacing: -0.05em; line-height: 1; }
      #endcard .tg2 { position: absolute; left: 0; right: 0; top: 900px; text-align: center; font-size: 64px; font-weight: 800; letter-spacing: -0.03em; color: var(--a2); }
      #endcard .hdr { position: absolute; left: 0; right: 0; top: 1040px; display: flex; align-items: center; justify-content: center; gap: 22px; }
      #endcard .lg { width: 90px; height: 90px; border-radius: 22px; background: url(assets/endcard/logo.png) center/cover; box-shadow: 0 10px 28px rgba(0,0,0,.45); }
      #endcard .w { font-size: 66px; font-weight: 800; letter-spacing: -0.05em; }
      #endcard .w b { color: var(--a1); font-weight: 800; }
      #endcard .badges { position: absolute; left: 0; right: 0; top: 1220px; display: flex; gap: 22px; justify-content: center; }
      #endcard .as { width: 440px; height: 146px; display: block; }
      #endcard .gp { width: 420px; height: 146px; border-radius: 18px; border: 3px solid #a6a6a6; background: #000 url(assets/endcard/googleplay.png) center/contain no-repeat; }
      #endcard .d { position: absolute; left: 80px; right: 80px; top: 1410px; text-align: center; font-size: 34px; font-weight: 600; color: var(--mute); }
''', h, count=1, flags=_r.S)
h=_r.sub(r'(<div id="endcard"[^>]*>).*?(<div class="badges">)', lambda m: m.group(1)+'''
        <div class="mo"></div>
        <div class="hz"></div>
        <div class="tg">Rest.</div>
        <div class="tg2">No receipt needed.</div>
        <div class="hdr"><div class="lg"></div><div class="w">Stuck<b>Flow</b></div></div>
        '''+m.group(2), h, count=1, flags=_r.S)
h=_r.sub(r'      tl\.from\("#endcard \.lg".*?\n.*?\n.*?\n.*?#endcard \.f span.*?\n', '''      tl.fromTo("#endcard .mo", { y: 260 }, { y: 0, duration: 1.4, ease: "power2.out", immediateRender: false }, C.end + 0.05);
      tl.from("#endcard .tg", { y: 30, opacity: 0, duration: 0.45, ease: "power3.out" }, C.end + 0.2);
      tl.from("#endcard .tg2", { y: 20, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 0.9);
      tl.from("#endcard .hdr", { y: 20, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 0.5);
''', h, count=1, flags=_r.S)
vids='''      <video id="vA" class="vid" src="assets/app/calm.mp4" muted playsinline data-start="20" data-duration="5" data-media-start="1" data-track-index="3"></video>
      <div id="ov2" class="clip" data-start="0" data-duration="36" data-track-index="6">
        <div class="tp" id="tcm" style="left:376px;top:615px"></div>
        <div class="tp" id="tbn" style="left:617px;top:1000px"></div>
        <div class="tp" id="tok2" style="left:540px;top:1134px"></div>
        <div class="tp" id="tnn" style="left:540px;top:948px"></div>
        <div id="vfd"></div>
        <div id="vfd2"></div>
        <div id="vcalm"><span>One small step.<br/>When you're ready.</span></div>
        <div id="appt2" class="ovx">"Not now" is <em>an answer</em>.</div>
      </div>
'''
h=h.replace('      <div id="endcard"',vids+'      <div id="endcard"',1)
h=h.replace('    </style>','''      .vid { position: absolute; left: 190px; top: 300px; width: 700px; height: 952px; border-radius: 36px; border: 2px solid var(--frame); }
      #ov2 .tp { z-index: 2; }
      #vfd { position: absolute; left: 192px; top: 1110px; width: 696px; height: 140px; border-radius: 0 0 34px 34px; background: linear-gradient(rgba(7,18,20,0), #071214 75%); }
      #vcalm { position: absolute; left: 192px; top: 302px; width: 696px; height: 948px; border-radius: 34px; background: rgba(8,14,28,.9); display: flex; align-items: center; justify-content: center; text-align: center; font-size: 60px; font-weight: 800; line-height: 1.1; letter-spacing: -0.03em; color: var(--fg); }
      #vfd2 { position: absolute; left: 192px; top: 1200px; width: 696px; height: 50px; border-radius: 0 0 34px 34px; background: linear-gradient(rgba(7,18,20,0), #060f12 55%); }
      #appt2 { position: absolute; left: 70px; right: 70px; top: 150px; font-size: 76px; font-weight: 800; letter-spacing: -0.04em; color: var(--fg); }
      #appt2 em { font-style: normal; color: var(--a2); }
    </style>''',1)
open(out,'w').write(h)
assert 'No receipt needed' in h and 'C.end + 0.5' in h, 'endcard regex'
