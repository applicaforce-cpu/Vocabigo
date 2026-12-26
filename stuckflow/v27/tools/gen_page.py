import sys, re as _r, json as _j; sys.path.insert(0,'/tmp/claude-0/s/642683015047/scratchpad/gen'); from common import page
vars_='--bg: #170d12; --fg: #efe6ea; --a1: #f29bb4; --a2: #efe6ea; --card: #22141b; --line: #3b2530; --mute: #a8939c; --frame: rgba(239,230,234,.22);'
fix=[('#25374a','#3b2530'),('#0a0e13','#0e080b'),('var(--steel)','var(--a1)'),('var(--ice); color: #0e1318','var(--fg); color: #170d12'),('#8ea2b4','#a8939c'),('rgba(6,9,13,.92)','rgba(23,13,18,.92)'),('#2a3947','#3b2530')]
css='''      #h0 { left: 70px; right: 70px; top: 230px; font-size: 100px; font-weight: 800; line-height: 1.02; letter-spacing: -0.045em; }
      #h0 em, .big em { font-style: normal; color: var(--a1); }
      #day { position: absolute; left: 90px; width: 900px; top: 620px; height: 640px; }
      #day svg { position: absolute; left: 0; top: 0; width: 900px; height: 560px; overflow: visible; }
      #day .ax { position: absolute; left: 0; right: 0; top: 560px; height: 4px; background: var(--line); }
      #day .tl { position: absolute; top: 585px; font-size: 38px; font-weight: 800; color: var(--mute); }
      #bub { position: absolute; left: 440px; top: 500px; padding: 22px 34px; border-radius: 34px 34px 34px 6px; background: var(--card); border: 2px solid var(--line); font-size: 40px; font-weight: 700; color: var(--fg); opacity: 0; }
      #h2 { top: 230px; font-size: 104px; line-height: 1.02; }
      #knob { position: absolute; left: 340px; top: 700px; width: 400px; height: 400px; border-radius: 200px; background: radial-gradient(circle at 40% 35%, #3a2430, #1c0f15); border: 4px solid var(--line); box-shadow: 0 30px 70px rgba(0,0,0,.5); opacity: 0; }
      #knob i { position: absolute; left: 190px; top: 30px; width: 20px; height: 110px; border-radius: 10px; background: var(--a1); transform-origin: 10px 170px; transform: rotate(-130deg); }
      #ticks { position: absolute; left: 290px; top: 650px; width: 500px; height: 500px; opacity: 0; }
      #ticks b { position: absolute; left: 244px; top: 0; width: 12px; height: 34px; border-radius: 6px; background: var(--line); transform-origin: 6px 250px; }
      #vol { position: absolute; left: 0; right: 0; top: 1180px; text-align: center; font-size: 46px; font-weight: 800; letter-spacing: .25em; color: var(--mute); opacity: 0; }
      #h3 { top: 230px; font-size: 100px; line-height: 1.02; }
      #tag { position: absolute; left: 380px; top: 1200px; padding: 20px 46px; border-radius: 50px; background: var(--a1); color: #170d12; font-size: 60px; font-weight: 800; opacity: 0; }
      #appt { top: 120px; }
      #app { left: 232px; width: 616px; top: 230px; height: 1332px; }
      #app img { width: 616px; }
      #h7 { top: 230px; font-size: 104px; line-height: 1.02; }
      #week { position: absolute; left: 60px; width: 960px; top: 760px; height: 560px; opacity: 0; }
      #week svg { width: 960px; height: 460px; overflow: visible; }
      #week .dl { position: absolute; top: 480px; width: 120px; text-align: center; font-size: 34px; font-weight: 800; color: var(--mute); }
      #week .hh { position: absolute; left: 400px; top: 380px; font-size: 36px; font-weight: 800; color: var(--a1); white-space: nowrap; }
'''
scene='''        <div class="abs" id="h0">At 9, you felt <em>unstoppable</em>.</div>
        <div id="day"><svg viewBox="0 0 900 560"><path id="dp" d="M0,420 C120,400 160,80 260,70 C360,60 420,90 500,100 C560,108 580,120 600,140 C640,200 660,470 720,480 C780,490 840,470 900,470" fill="none" stroke="#f29bb4" stroke-width="12" stroke-linecap="round"/></svg>
          <div class="ax"></div><div class="tl" style="left:200px">9 AM</div><div class="tl" style="left:610px">12 PM</div></div>
        <div id="bub">"Interesting choice."</div>
        <div class="big abs" id="h2">Big feelings. <em>Fast swings.</em></div>
        <div id="ticks"></div>
        <div id="knob"><i></i></div>
        <div id="vol">VOLUME: MAX</div>
        <div class="big abs" id="h3">Can't turn it down?<br/><em>Name it.</em></div>
        <div id="tag">Hard</div>
        <div id="appt" class="abs">Name it. <em>Save it.</em></div>
        <div id="app" class="abs"><img class="f" src="assets/app/a0.jpg" alt="" /></div>
        <div class="big abs" id="h7">One hard hour isn't your <em>whole day</em>.</div>
        <div id="week"><svg viewBox="0 0 960 460"><path id="wk" d="M0,140 C60,90 100,80 140,110 C190,150 220,60 280,70 C340,80 380,130 410,140 C430,150 440,330 455,330 C470,330 480,150 500,140 C560,110 600,60 660,80 C720,100 760,160 820,120 C870,90 920,100 960,110" fill="none" stroke="#f29bb4" stroke-width="10" stroke-linecap="round"/></svg>
          <div class="hh">one hard hour</div>
          <div class="dl" style="left:-20px">Mon</div><div class="dl" style="left:200px">Tue</div><div class="dl" style="left:420px">Wed</div><div class="dl" style="left:640px">Thu</div><div class="dl" style="left:860px">Fri</div></div>
'''
js='''      tl.set([".big", "#appt", "#app", "#ov2", ".ovx", "#bub", "#knob", "#ticks", "#vol", "#tag", "#week"], { opacity: 0 }, 0);
      tl.set("#dp", { strokeDasharray: 1500, strokeDashoffset: 1500 }, 0);
      tl.set("#wvp", { strokeDasharray: 700, strokeDashoffset: 700 }, 0);
      tl.set("#wk", { strokeDasharray: 1300, strokeDashoffset: 1300 }, 0);
      tl.set("#week .hh", { opacity: 0 }, 0);
      // s01: gün içi ruh hali çizgisi: 9'da zirve, öğlen tek yorumla düşüş
      tl.fromTo("#dp", { strokeDasharray: 1500, strokeDashoffset: 1500 }, { strokeDashoffset: 860, duration: 1.0, ease: "power2.out", immediateRender: false }, C.s01 + 0.1);
      tl.fromTo("#bub", { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)", immediateRender: false }, C.comment1 - 0.1);
      tl.to("#dp", { strokeDashoffset: 0, duration: 0.6, ease: "power3.in" }, C.ruined1 - 0.15);
      // s02: duygular büyük, ses düğmesi sonuna kadar açık
      hide(["#h0", "#day", "#bub"], C.s02 - 0.15);
      pop("#h2", C.s02 + 0.05);
      tl.fromTo(["#knob", "#ticks"], { opacity: 0, scale: 0.8 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.6)", immediateRender: false }, C.big2);
      tl.to("#knob i", { rotation: 130, duration: 0.9, ease: "power3.inOut" }, C.swings2 - 0.2);
      tl.to("#ticks b", { background: "#f29bb4", duration: 0.05, stagger: 0.05 }, C.swings2 - 0.2);
      tl.fromTo("#vol", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.volume2 - 0.1);
      tl.to("#knob", { x: 6, duration: 0.05, yoyo: true, repeat: 5 }, C.high2 - 0.1);
      // s03: kısamıyorsun ama adını koyabilirsin
      tl.to("#h2", { opacity: 0, duration: 0.15 }, C.s03 - 0.2);
      pop("#h3", C.s03 - 0.05);
      tl.to("#knob i", { rotation: 100, duration: 0.25, yoyo: true, repeat: 1, ease: "power2.inOut" }, C.down3 - 0.3);
      tl.to("#vol", { opacity: 0, duration: 0.2 }, C.name3 - 0.3);
      tl.fromTo("#tag", { opacity: 0, y: 40, rotation: -8 }, { opacity: 1, y: 0, rotation: -4, duration: 0.35, ease: "back.out(2)", immediateRender: false }, C.name3 - 0.1);
      hide(["#h3", "#knob", "#ticks", "#tag"], C.s04 - 0.45);
      // s04-s06: gerçek ekran kaydı
      const MK = __MK__;
      const vt = (id, src) => { const v = document.getElementById(id); return +v.dataset.start + (src + 3 - +v.dataset.mediaStart); };
      tl.fromTo("#appt", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.s04 - 0.15);
      tl.fromTo("#app", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false }, C.s04 - 0.2);
      tl.set("#ov2", { opacity: 1 }, C.s04 - 0.15);
      [["#t1", MK.notes], ["#t2", MK.mood], ["#t3", MK.save], ["#t4", MK.today], ["#t5", MK.qr]].forEach(([s, src]) => dot(s, vt("vA", src)));
      tl.to("#appt", { opacity: 0, duration: 0.2 }, C.s05 - 0.2);
      tl.fromTo("#appt2", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.s05 - 0.05);
      tl.fromTo("#wvc", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.s05 + 0.1);
      tl.fromTo("#wvp", { strokeDasharray: 700, strokeDashoffset: 700 }, { strokeDashoffset: 0, duration: 0.9, ease: "power1.inOut", immediateRender: false }, C.s05 + 0.25);
      tl.to("#wvc", { opacity: 0, duration: 0.25 }, C.s06 - 0.3);
      tl.to("#appt2", { opacity: 0, duration: 0.2 }, C.s06 - 0.2);
      tl.fromTo("#appt3", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.s06 - 0.05);
      tl.fromTo("#hlq", { opacity: 0 }, { opacity: 1, duration: 0.2, immediateRender: false }, C.quick6 - 0.1); tl.to("#hlq", { opacity: 0, duration: 0.2 }, C.tap6 - 0.15);
      tl.fromTo("#hlc", { opacity: 0 }, { opacity: 1, duration: 0.2, immediateRender: false }, C.calm6 - 0.15); tl.to("#hlc", { opacity: 0, duration: 0.3 }, C.tap6);
      tl.set(["#app", "#ov2"], { opacity: 0 }, C.s07 - 0.2);
      // s07: haftanın dalgasında tek zor saat küçücük
      pop("#h7", C.s07 - 0.1);
      tl.fromTo("#week", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.s07);
      tl.fromTo("#wk", { strokeDasharray: 1300, strokeDashoffset: 1300 }, { strokeDashoffset: 0, duration: 1.3, ease: "power1.inOut", immediateRender: false }, C.s07);
      tl.to("#week .hh", { opacity: 1, duration: 0.3 }, C.s07 + 0.9);
'''
out='/home/user/Vocabigo/stuckflow/v27/index.html'
page(vars_,fix,css,scene,js,'A focus tool. Not medical advice.',out)
h=open(out).read()
h=_r.sub(r'      #endcard \{.*?#endcard \.d \{[^\n]*\n', '''      #endcard { background: radial-gradient(ellipse at 50% 70%, #2a1620 0%, #170d12 60%); opacity: 0; color: var(--fg); }
      #endcard .wv { position: absolute; left: 0; top: 290px; width: 1080px; height: 260px; }
      #endcard .wv svg { width: 1080px; height: 260px; overflow: visible; }
      #endcard .lg { position: absolute; left: 470px; top: 600px; width: 140px; height: 140px; border-radius: 34px; background: url(assets/endcard/logo.png) center/cover; box-shadow: 0 14px 36px rgba(0,0,0,.5); }
      #endcard .w { position: absolute; left: 0; right: 0; top: 765px; text-align: center; font-size: 64px; font-weight: 800; letter-spacing: -0.05em; }
      #endcard .w b { color: var(--a1); font-weight: 800; }
      #endcard .tg { position: absolute; left: 0; right: 0; top: 880px; text-align: center; font-size: 96px; font-weight: 800; line-height: 1.02; letter-spacing: -0.05em; }
      #endcard .tg b { color: var(--a1); font-weight: 800; }
      #endcard .badges { position: absolute; left: 0; right: 0; top: 1160px; display: flex; gap: 22px; justify-content: center; }
      #endcard .as { width: 440px; height: 146px; display: block; }
      #endcard .gp { width: 420px; height: 146px; border-radius: 18px; border: 3px solid #a6a6a6; background: #000 url(assets/endcard/googleplay.png) center/contain no-repeat; }
      #endcard .fs { position: absolute; left: 0; right: 0; top: 1340px; text-align: center; font-size: 42px; font-weight: 800; color: var(--fg); }
      #endcard .d { position: absolute; left: 80px; right: 80px; top: 1410px; text-align: center; font-size: 30px; font-weight: 600; color: var(--mute); }
''', h, count=1, flags=_r.S)
h=_r.sub(r'(<div id="endcard"[^>]*>).*?(<div class="badges">)', lambda m: m.group(1)+'''
        <div class="wv"><svg viewBox="0 0 1080 260"><path id="ew" d="M-20,150 C80,60 160,60 240,130 C320,200 380,210 460,130 C540,50 620,40 700,120 C780,200 860,190 940,120 C990,80 1040,70 1100,100" fill="none" stroke="#f29bb4" stroke-width="10" stroke-linecap="round" opacity=".85"/></svg></div>
        <div class="lg"></div>
        <div class="w">Stuck<b>Flow</b></div>
        <div class="tg">Your ADHD<br/><b>life assistant.</b></div>
        '''+m.group(2), h, count=1, flags=_r.S)
h=h.replace('<div class="d">','<div class="fs">Free to start</div>\n        <div class="d">',1) if 'class="fs"' not in h else h
h=_r.sub(r'      tl\.from\("#endcard \.lg".*?\n.*?\n.*?\n.*?#endcard \.f span.*?\n', '''      tl.fromTo("#ew", { strokeDasharray: 2600, strokeDashoffset: 2600 }, { strokeDashoffset: 0, duration: 2.2, ease: "power1.inOut", immediateRender: false }, C.end);
      tl.from("#endcard .lg", { scale: 0.6, opacity: 0, duration: 0.4, ease: "back.out(2)" }, C.end + 0.1);
      tl.from(["#endcard .w", "#endcard .tg"], { y: 30, opacity: 0, duration: 0.4, stagger: 0.12, ease: "power3.out" }, C.end + 0.3);
      tl.from(["#endcard .badges", "#endcard .fs"], { y: 20, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 0.8);
''', h, count=1, flags=_r.S)
MK=_j.load(open('/home/user/Vocabigo/stuckflow/v27/rec/frames.json'))['mark']
h=h.replace('__MK__',_j.dumps(MK))
F=lambda x,y:(round(x*0.7897+232),round(y*0.7897+230))
T=[F(540,1646),F(246,627),F(390,781),F(91,1646),F(573,378)]
tps=''.join(f'        <div class="tp" id="t{i+1}" style="left:{x}px;top:{y}px"></div>\n' for i,(x,y) in enumerate(T))
# haftalık dalga kartı: 22 Good, 23 Very hard, 24 Great, 25 Hard, 26 Hard (uygulamadaki gerçek kayıtlar)
lv=[3,0,4,1,1]; pts=' '.join(f'{40+i*120},{200-v*40}' for i,v in enumerate(lv))
wvc=f'''        <div id="wvc"><div class="wt">Your last 5 days</div><svg viewBox="0 0 560 220"><polyline id="wvp" points="{pts}" fill="none" stroke="#f29bb4" stroke-width="8" stroke-linejoin="round" stroke-linecap="round"/>{''.join(f'<circle cx="{40+i*120}" cy="{200-v*40}" r="11" fill="#efe6ea"/>' for i,v in enumerate(lv))}</svg></div>
'''
vids='''      <video id="vA" class="vid" src="assets/app/mood.mp4" muted playsinline data-start="20" data-duration="5" data-media-start="1" data-track-index="3"></video>
      <div id="ov2" class="clip" data-start="0" data-duration="36" data-track-index="6">
'''+tps+wvc+'''        <div class="hl" id="hlc" style="left:258px;top:446px;width:274px;height:122px"></div>
        <div class="hl" id="hlq" style="left:549px;top:446px;width:270px;height:122px"></div>
        <div id="appt2" class="ovx">See the <em>waves.</em></div>
        <div id="appt3" class="ovx">Too much? <em>One tap.</em></div>
      </div>
'''
h=h.replace('      <div id="endcard"',vids+'      <div id="endcard"',1)
h=h.replace('    </style>','''      .vid { position: absolute; left: 232px; top: 230px; width: 616px; height: 1332px; border-radius: 36px; border: 2px solid var(--frame); }
      #ov2 .tp { z-index: 2; }
      #wvc { position: absolute; left: 252px; top: 296px; width: 576px; height: 300px; border-radius: 28px; background: #170d12; border: 3px solid var(--a1); opacity: 0; z-index: 3; }
      #wvc .wt { position: absolute; left: 30px; top: 18px; font-size: 34px; font-weight: 800; color: var(--fg); }
      #wvc svg { position: absolute; left: 8px; top: 70px; width: 560px; height: 220px; overflow: visible; }
      .hl { position: absolute; border-radius: 26px; border: 6px solid #fff; box-shadow: 0 0 30px rgba(242,155,180,.9); opacity: 0; z-index: 2; }
      #ticks b:nth-child(n) { }
      #appt2, #appt3 { position: absolute; left: 70px; right: 70px; top: 120px; font-size: 76px; font-weight: 800; letter-spacing: -0.04em; color: var(--fg); opacity: 0; }
      #appt2 em, #appt3 em { font-style: normal; color: var(--a1); }
    </style>''',1)
ticks=''.join(f'<b style="transform:rotate({-130+i*20}deg)"></b>' for i in range(14))
h=h.replace('<div id="ticks"></div>',f'<div id="ticks">{ticks}</div>',1)
open(out,'w').write(h)
assert 'life assistant' in h and 'C.end + 0.8' in h and 'class="fs"' in h and 'id="t5"' in h and '"notes"' in h, 'endcard regex'
