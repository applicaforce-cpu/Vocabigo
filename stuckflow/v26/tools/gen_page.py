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
      #h3, #h4 { top: 230px; font-size: 100px; line-height: 1.02; }
      #chips { position: absolute; left: 130px; width: 820px; top: 640px; height: 700px; }
      .ch { position: absolute; left: 0; width: 820px; height: 140px; border-radius: 70px; border: 3px solid var(--line); background: var(--card); display: flex; align-items: center; padding: 0 50px; font-size: 50px; font-weight: 800; color: var(--fg); opacity: 0; }
      .ch b { position: absolute; right: 40px; top: 42px; width: 56px; height: 56px; border-radius: 28px; background: var(--a1); transform: scale(0); }
      #appt { top: 120px; }
      #app { left: 232px; width: 616px; top: 230px; height: 1332px; }
      #app img { width: 616px; }
      .rc { position: absolute; width: 470px; border-radius: 26px; overflow: hidden; border: 2px solid var(--frame); box-shadow: 0 20px 50px rgba(0,0,0,.5); opacity: 0; }
      .rc img { display: block; width: 470px; }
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
        <div class="big abs" id="h2">You're frozen.<br/><em>What now?</em></div>
        <div class="big abs" id="h3">What's going on?</div>
        <div class="big abs" id="h4">Wait. There's a way that <em>fits you</em>.</div>
        <div id="chips">
          <div class="ch" style="top:0px">Can't gather my thoughts<b></b></div>
          <div class="ch" style="top:180px">Can't focus<b></b></div>
          <div class="ch" style="top:360px">Can't stop an urge<b></b></div>
          <div class="ch" style="top:540px">Something else…<b></b></div>
        </div>
        <div id="appt" class="abs">Pick your <em>problem.</em></div>
        <div id="app" class="abs"><img class="f" src="assets/app/a0.jpg" alt="" /></div>
        <div class="rc" id="r1" style="left:60px;top:420px"><img src="assets/app/card_head.jpg" alt="" /></div>
        <div class="rc" id="r2" style="left:550px;top:420px"><img src="assets/app/card_focus.jpg" alt="" /></div>
        <div class="rc" id="r3" style="left:60px;top:830px"><img src="assets/app/card_urge.jpg" alt="" /></div>
        <div class="rc" id="r4" style="left:550px;top:830px"><img src="assets/app/card_over.jpg" alt="" /></div>
'''
js='''      tl.set([".big", "#appt", "#app", "#ov2", ".ovx", "#frz", ".rc"], { opacity: 0 }, 0);
      // s01: beş kötü haber üst üste düşer
      tl.from("#pile .cd", { y: -900, opacity: 0, rotation: (i) => [-6, 4, -3, 7, -5][i], duration: 0.36, ease: "power3.in", stagger: 0.2 }, C.s01 + 0.05);
      tl.to("#pile", { x: 8, duration: 0.05, yoyo: true, repeat: 5 }, C.wrong1 + 0.3);
      // s02: donup kaldın, ne yapacağını bilmiyorsun
      hide(["#h0"], C.s02 - 0.15);
      pop("#h2", C.s02 + 0.05);
      tl.to("#pile .cd", { filter: "grayscale(1) brightness(.6)", duration: 0.5 }, C.frozen2);
      tl.fromTo("#frz", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.frozen2);
      // s03: hangisi? dört seçenek tek tek belirir
      hide(["#h2", "#frz", "#pile"], C.s03 - 0.2);
      pop("#h3", C.s03 - 0.05);
      [["gather3", 0], ["focus3", 1], ["stop3", 2], ["else3", 3]].forEach(([k, i]) => tl.fromTo(`.ch:nth-child(${i + 1})`, { opacity: 0, x: 80 }, { opacity: 1, x: 0, duration: 0.3, ease: "power3.out", immediateRender: false }, C[k] - 0.1));
      // s04: dur; her sorunun kendine uyan bir yolu var
      tl.to("#h3", { opacity: 0, duration: 0.15 }, C.s04 - 0.2);
      pop("#h4", C.s04 - 0.05);
      tl.to(".ch b", { scale: 1, duration: 0.3, ease: "back.out(2.5)", stagger: 0.12 }, C.fits4 - 0.2);
      tl.to(".ch", { borderColor: "#f2a35e", duration: 0.3, stagger: 0.12 }, C.fits4 - 0.2);
      hide(["#h4", "#chips"], C.s05 - 0.45);
      // s05: gerçek ekran kaydı: Quick Reset, sorunu seç, birkaç soru
      const vt = (id, src) => { const v = document.getElementById(id); return +v.dataset.start + (src + 3 - +v.dataset.mediaStart); };
      tl.fromTo("#appt", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.s05 - 0.15);
      tl.fromTo("#app", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false }, C.s05 - 0.2);
      tl.set("#ov2", { opacity: 1 }, C.s05 - 0.15);
      [["#t1", MK.qr], ["#t2", MK.head], ["#t3", MK.q1], ["#t4", MK.q2], ["#t5", MK.q3]].forEach(([s, src]) => dot(s, vt("vA", src)));
      tl.to("#appt", { opacity: 0, duration: 0.2 }, C.s06 - 0.2);
      tl.fromTo("#appt2", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.s06 - 0.05);
      // s06: farklı sorunlara gerçek öneri kartları (2x2)
      tl.set("#app", { opacity: 0 }, C.sort6 - 0.15);
      tl.set("#appt2", { opacity: 1 }, C.sort6 - 0.15);
      [["#r1", "sort6"], ["#r2", "focus6"], ["#r3", "urge6"], ["#r4", "slow6"]].forEach(([s, k]) => tl.fromTo(s, { opacity: 0, scale: 0.85, y: 30 }, { opacity: 1, scale: 1, y: 0, duration: 0.35, ease: "back.out(1.6)", immediateRender: false }, C[k] - 0.15));
      // s07: farklı sorun, farklı çıkış
      tl.to("#appt2", { opacity: 0, duration: 0.2 }, C.s07 - 0.2);
      tl.fromTo("#appt3", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.s07 - 0.05);
      tl.to(".rc", { borderColor: "#f2a35e", duration: 0.25, stagger: 0.15 }, C.s07 + 0.3);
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
      #endcard .badges { position: absolute; left: 90px; right: 90px; top: 1250px; display: flex; gap: 22px; justify-content: flex-start; }
      #endcard .as { width: 440px; height: 146px; display: block; }
      #endcard .gp { width: 420px; height: 146px; border-radius: 18px; border: 3px solid #a6a6a6; background: #000 url(assets/endcard/googleplay.png) center/contain no-repeat; }
      #endcard .fs { position: absolute; left: 90px; top: 1430px; font-size: 42px; font-weight: 800; color: var(--fg); }
      #endcard .d { position: absolute; left: 90px; right: 90px; top: 1500px; font-size: 30px; font-weight: 600; color: var(--mute); }
''', h, count=1, flags=_r.S)
h=_r.sub(r'(<div id="endcard"[^>]*>).*?(<div class="badges">)', lambda m: m.group(1)+'''
        <div class="top"><div class="lg"></div><div class="w">Stuck<b>Flow</b></div></div>
        <div class="tg">Your ADHD<br/><b>life assistant.</b></div>
        <div class="bar"></div>
        <div class="nx">Overwhelmed? Distracted? Impulsive?<br/>Tap <b>Quick Reset</b>.</div>
        '''+m.group(2), h, count=1, flags=_r.S)
h=h.replace('<div class="d">','<div class="fs">Free to start</div>\n        <div class="d">',1) if 'class="fs"' not in h else h
h=_r.sub(r'      tl\.from\("#endcard \.lg".*?\n.*?\n.*?\n.*?#endcard \.f span.*?\n', '''      tl.from("#endcard .top", { x: -40, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end);
      tl.from("#endcard .tg", { x: -40, opacity: 0, duration: 0.45, ease: "power3.out" }, C.end + 0.15);
      tl.to("#endcard .bar", { width: 900, duration: 2.2, ease: "none" }, C.end + 0.4);
      tl.from("#endcard .nx", { y: 30, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 0.9);
      tl.from(["#endcard .badges", "#endcard .fs"], { y: 20, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 1.2);
''', h, count=1, flags=_r.S)
F=lambda x,y:(round(x*0.7897+232),round(y*0.7897+230))
import json as _j; MK=_j.load(open('/home/user/Vocabigo/stuckflow/v26/rec/frames.json'))['mark']
T=[F(573,351),F(390,401),F(390,378),F(390,378),F(390,378)]
tps=''.join(f'        <div class="tp" id="t{i+1}" style="left:{x}px;top:{y}px"></div>\n' for i,(x,y) in enumerate(T))
vids='''      <video id="vA" class="vid" src="assets/app/qr.mp4" muted playsinline data-start="20" data-duration="5" data-media-start="1" data-track-index="3"></video>
      <div id="ov2" class="clip" data-start="0" data-duration="36" data-track-index="6">
'''+tps+'''        <div id="appt2" class="ovx">It picks <em>what fits.</em></div>
        <div id="appt3" class="ovx">Different problem. <em>Different way out.</em></div>
      </div>
'''
h=h.replace('      <div id="endcard"',vids+'      <div id="endcard"',1)
h=h.replace('    </style>','''      .vid { position: absolute; left: 232px; top: 230px; width: 616px; height: 1332px; border-radius: 36px; border: 2px solid var(--frame); }
      #ov2 .tp { z-index: 2; }
      #appt2, #appt3 { position: absolute; left: 60px; right: 40px; top: 120px; font-size: 70px; font-weight: 800; letter-spacing: -0.04em; color: var(--fg); opacity: 0; }
      #appt2 em, #appt3 em { font-style: normal; color: var(--a1); }
    </style>''',1)
h=h.replace('const vt = (id, src)','const MK = '+_j.dumps(MK)+';\n      const vt = (id, src)',1)
open(out,'w').write(h)
assert 'life assistant' in h and 'C.end + 1.2' in h and 'class="fs"' in h and 'id="t5"' in h and 'Impulsive?' in h and 'MK = ' in h, 'endcard regex'
