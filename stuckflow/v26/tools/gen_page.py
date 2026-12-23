import sys, re as _r; sys.path.insert(0,'/tmp/claude-0/s/642683015047/scratchpad/gen'); from common import page
vars_='--bg: #17110f; --fg: #f1e6d8; --a1: #f2a35e; --a2: #f1e6d8; --card: #221915; --line: #3a2c25; --mute: #a89585; --frame: rgba(241,230,216,.22);'
fix=[('#25374a','#3a2c25'),('#0a0e13','#0f0b09'),('var(--steel)','var(--a1)'),('var(--ice); color: #0e1318','var(--fg); color: #17110f'),('#8ea2b4','#a89585'),('rgba(6,9,13,.92)','rgba(23,17,15,.92)'),('#2a3947','#3a2c25')]
css='''      #h0 { left: 70px; right: 70px; top: 230px; font-size: 104px; font-weight: 800; line-height: 1.02; letter-spacing: -0.045em; }
      #h0 em, .big em { font-style: normal; color: var(--a1); }
      #pile { position: absolute; left: 150px; width: 780px; top: 620px; height: 760px; }
      .cd { position: absolute; left: 0; width: 780px; height: 128px; border-radius: 30px; background: var(--card); border: 2px solid var(--line); display: flex; align-items: center; gap: 26px; padding: 0 34px; font-size: 44px; font-weight: 800; color: var(--fg); box-shadow: 0 18px 40px rgba(0,0,0,.45); }
      .cd i { width: 26px; height: 26px; border-radius: 13px; background: var(--a1); flex: none; }
      #frz { position: absolute; left: 0; right: 0; top: 1440px; text-align: center; font-size: 56px; font-weight: 800; color: var(--mute); letter-spacing: .3em; opacity: 0; }
      #h2 { top: 230px; font-size: 104px; line-height: 1.02; }
      #stp { position: absolute; left: 340px; width: 400px; top: 1120px; height: 140px; background: var(--a1); border-radius: 18px; transform-origin: 50% 100%; opacity: 0; }
      #stl { position: absolute; left: 0; right: 0; top: 1300px; text-align: center; font-size: 46px; font-weight: 800; color: var(--fg); opacity: 0; }
      #h3 { top: 230px; font-size: 104px; line-height: 1.02; }
      #pr { position: absolute; left: 0; right: 0; top: 860px; height: 300px; opacity: 0; }
      #pr .d { position: absolute; top: 90px; width: 120px; height: 120px; border-radius: 60px; }
      #d1 { left: 300px; background: var(--fg); }
      #d2 { left: 660px; background: var(--a1); }
      #pr .ln { position: absolute; left: 420px; top: 147px; width: 240px; height: 6px; background: var(--a1); transform-origin: 0 50%; }
      #pr .lb { position: absolute; top: 250px; width: 300px; text-align: center; font-size: 40px; font-weight: 800; color: var(--mute); }
      #appt { top: 120px; }
      #app { left: 232px; width: 616px; top: 230px; height: 1332px; }
      #app img { width: 616px; }
'''
scene='''        <div class="abs" id="h0">Five things went <em>wrong</em>.</div>
        <div id="pile">
          <div class="cd" style="top:600px"><i></i>Rent is due today</div>
          <div class="cd" style="top:450px"><i></i>Meeting moved to 9</div>
          <div class="cd" style="top:300px"><i></i>Coffee on the laptop</div>
          <div class="cd" style="top:150px"><i></i>3 missed calls</div>
          <div class="cd" style="top:0px"><i></i>"Urgent" email</div>
        </div>
        <div id="frz">FROZEN</div>
        <div class="big abs" id="h2">That freeze isn't <em>laziness</em>.</div>
        <div id="stp"></div><div id="stl">the first step</div>
        <div class="big abs" id="h3">In a hard moment, don't decide <em>alone</em>.</div>
        <div id="pr"><div class="ln"></div><div class="d" id="d1"></div><div class="d" id="d2"></div><div class="lb" style="left:210px">you</div><div class="lb" style="left:570px">a guide</div></div>
        <div id="appt" class="abs">Tell it <em>how it feels.</em></div>
        <div id="app" class="abs"><img class="f" src="assets/app/a0.jpg" alt="" /></div>
'''
js='''      tl.set([".big", "#stp", "#stl", "#pr", "#appt", "#app", "#ov2", ".ovx", "#frz"], { opacity: 0 }, 0);
      // s01: beş kötü haber üst üste düşer, sonra her şey donar
      tl.from("#pile .cd", { y: -900, opacity: 0, rotation: (i) => [-6, 4, -3, 7, -5][i], duration: 0.42, ease: "power3.in", stagger: 0.26 }, C.s01 + 0.15);
      tl.to("#pile", { x: 8, duration: 0.05, yoyo: true, repeat: 5 }, C.now1 - 0.05);
      tl.to("#pile .cd", { filter: "grayscale(1) brightness(.6)", duration: 0.5 }, C.cant1);
      tl.fromTo("#frz", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.cant1);
      // s02: tembellik değil; ilk adım bir duvar kadar büyür
      hide(["#h0", "#frz"], C.s02 - 0.15);
      tl.to("#pile", { opacity: 0.18, y: -40, scale: 0.9, duration: 0.4 }, C.s02 - 0.1);
      pop("#h2", C.s02 + 0.05);
      tl.fromTo(["#stp", "#stl"], { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.step2 - 0.25);
      tl.to("#pile", { opacity: 0, duration: 0.3 }, C.step2 - 0.25);
      tl.to("#stp", { scaleY: 5.2, scaleX: 1.5, duration: 0.7, ease: "power3.inOut" }, C.big2 - 0.45);
      tl.to("#stl", { y: 40, duration: 0.5 }, C.big2 - 0.45);
      // s03: yalnız karar verme; yanına bir rehber gelir
      hide(["#h2", "#stp", "#stl"], C.s03 - 0.15);
      pop("#h3", C.s03 + 0.05);
      tl.fromTo("#pr", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.s03 + 0.1);
      tl.fromTo("#d2", { x: 400, opacity: 0 }, { x: 0, opacity: 1, duration: 0.5, ease: "power3.out", immediateRender: false }, C.alone3 - 0.35);
      tl.fromTo("#pr .ln", { scaleX: 0 }, { scaleX: 1, duration: 0.35, immediateRender: false }, C.alone3 + 0.1);
      hide(["#h3", "#pr"], C.s04 - 0.45);
      // s04-s06: gerçek ekran kaydı (Quick Reset > bunaldım > üst üste geldi > sakinleşmek > Neuro-Resonance)
      const vt = (id, src) => { const v = document.getElementById(id); return +v.dataset.start + (src + 3 - +v.dataset.mediaStart); };
      tl.fromTo("#appt", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.s04 - 0.15);
      tl.fromTo("#app", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false }, C.s04 - 0.2);
      tl.set("#ov2", { opacity: 1 }, C.s04 - 0.15);
      [["#t1", 1.35], ["#t2", 2.85], ["#t3", 3.71], ["#t4", 4.951], ["#t5", 7.653], ["#t6", 8.801], ["#t7", 9.601]].forEach(([s, src]) => dot(s, vt("vA", src)));
      tl.to("#appt", { opacity: 0, duration: 0.2 }, C.s05 - 0.2);
      tl.fromTo("#appt2", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.s05 - 0.05);
      tl.to("#appt2", { opacity: 0, duration: 0.2 }, C.s06 - 0.2);
      tl.fromTo("#appt3", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.s06 - 0.05);
      tl.set(["#app", "#ov2"], { opacity: 0 }, C.end - 0.05);
'''
out='/home/user/Vocabigo/stuckflow/v26/index.html'
page(vars_,fix,css,scene,js,'A focus tool. Not medical advice.',out)
h=open(out).read()
h=_r.sub(r'      #endcard \{.*?#endcard \.d \{[^\n]*\n', '''      #endcard { background: linear-gradient(160deg, #241812 0%, #17110f 55%); opacity: 0; color: var(--fg); }
      #endcard .top { position: absolute; left: 90px; top: 380px; display: flex; align-items: center; gap: 22px; }
      #endcard .lg { width: 96px; height: 96px; border-radius: 24px; background: url(assets/endcard/logo.png) center/cover; box-shadow: 0 10px 28px rgba(0,0,0,.45); }
      #endcard .w { font-size: 66px; font-weight: 800; letter-spacing: -0.05em; }
      #endcard .w b { color: var(--a1); font-weight: 800; }
      #endcard .tg { position: absolute; left: 90px; right: 90px; top: 550px; font-size: 118px; font-weight: 800; line-height: 1; letter-spacing: -0.05em; }
      #endcard .tg b { color: var(--a1); font-weight: 800; }
      #endcard .bar { position: absolute; left: 90px; top: 830px; width: 0; height: 10px; border-radius: 5px; background: var(--a1); }
      #endcard .nx { position: absolute; left: 90px; right: 90px; top: 900px; padding: 34px 40px; border-radius: 30px; background: var(--card); border: 2px solid var(--line); font-size: 50px; font-weight: 700; line-height: 1.2; }
      #endcard .nx b { color: var(--a1); }
      #endcard .badges { position: absolute; left: 90px; right: 90px; top: 1190px; display: flex; gap: 22px; justify-content: flex-start; }
      #endcard .as { width: 440px; height: 146px; display: block; }
      #endcard .gp { width: 420px; height: 146px; border-radius: 18px; border: 3px solid #a6a6a6; background: #000 url(assets/endcard/googleplay.png) center/contain no-repeat; }
      #endcard .fs { position: absolute; left: 90px; top: 1370px; font-size: 42px; font-weight: 800; color: var(--fg); }
      #endcard .d { position: absolute; left: 90px; right: 90px; top: 1440px; font-size: 30px; font-weight: 600; color: var(--mute); }
''', h, count=1, flags=_r.S)
h=_r.sub(r'(<div id="endcard"[^>]*>).*?(<div class="badges">)', lambda m: m.group(1)+'''
        <div class="top"><div class="lg"></div><div class="w">Stuck<b>Flow</b></div></div>
        <div class="tg">Your ADHD<br/><b>life assistant.</b></div>
        <div class="bar"></div>
        <div class="nx">Next time it all piles up,<br/>tap <b>Quick Reset</b>.</div>
        '''+m.group(2), h, count=1, flags=_r.S)
h=h.replace('<div class="d">','<div class="fs">Free to start</div>\n        <div class="d">',1) if 'class="fs"' not in h else h
h=_r.sub(r'      tl\.from\("#endcard \.lg".*?\n.*?\n.*?\n.*?#endcard \.f span.*?\n', '''      tl.from("#endcard .top", { x: -40, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end);
      tl.from("#endcard .tg", { x: -40, opacity: 0, duration: 0.45, ease: "power3.out" }, C.end + 0.15);
      tl.to("#endcard .bar", { width: 900, duration: 2.2, ease: "none" }, C.end + 0.4);
      tl.from("#endcard .nx", { y: 30, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 0.9);
      tl.from(["#endcard .badges", "#endcard .fs"], { y: 20, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 1.2);
''', h, count=1, flags=_r.S)
F=lambda x,y:(round(x*0.7897+232),round(y*0.7897+230))
T=[F(573,351),F(390,575),F(390,461),F(390,378),F(390,677),F(390,526),F(390,525)]
tps=''.join(f'        <div class="tp" id="t{i+1}" style="left:{x}px;top:{y}px"></div>\n' for i,(x,y) in enumerate(T))
vids='''      <video id="vA" class="vid" src="assets/app/qr.mp4" muted playsinline data-start="20" data-duration="5" data-media-start="1" data-track-index="3"></video>
      <div id="ov2" class="clip" data-start="0" data-duration="36" data-track-index="6">
'''+tps+'''        <div id="appt2" class="ovx">It picks <em>one way.</em></div>
        <div id="appt3" class="ovx">Just the <em>next minute.</em></div>
      </div>
'''
h=h.replace('      <div id="endcard"',vids+'      <div id="endcard"',1)
h=h.replace('    </style>','''      .vid { position: absolute; left: 232px; top: 230px; width: 616px; height: 1332px; border-radius: 36px; border: 2px solid var(--frame); }
      #ov2 .tp { z-index: 2; }
      #appt2, #appt3 { position: absolute; left: 70px; right: 70px; top: 120px; font-size: 76px; font-weight: 800; letter-spacing: -0.04em; color: var(--fg); opacity: 0; }
      #appt2 em, #appt3 em { font-style: normal; color: var(--a1); }
    </style>''',1)
open(out,'w').write(h)
assert 'life assistant' in h and 'C.end + 1.2' in h and 'class="fs"' in h and 'id="t7"' in h and 'Quick Reset</b>' in h, 'endcard regex'
