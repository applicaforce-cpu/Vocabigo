import sys, re as _r, json as _j; sys.path.insert(0,'/tmp/claude-0/s/642683015047/scratchpad/gen'); from common import page
vars_='--bg: #131316; --fg: #efe9df; --a1: #a9b4ff; --a2: #efe9df; --card: #1c1c22; --line: #2d2d36; --mute: #9895a3; --frame: rgba(239,233,223,.22);'
fix=[('#25374a','#2d2d36'),('#0a0e13','#0b0b0d'),('var(--steel)','var(--a1)'),('var(--ice); color: #0e1318','var(--fg); color: #131316'),('#8ea2b4','#9895a3'),('rgba(6,9,13,.92)','rgba(19,19,22,.92)'),('#2a3947','#2d2d36')]
css='''      #h1 { top: 230px; font-size: 100px; line-height: 1.02; }
      #todo { position: absolute; left: 150px; top: 640px; width: 780px; padding: 40px 50px; border-radius: 34px; background: var(--card); border: 3px solid var(--line); opacity: 0; }
      #todo .tt { font-size: 40px; font-weight: 800; color: var(--mute); letter-spacing: .18em; margin-bottom: 20px; }
      #todo .it { display: flex; align-items: center; gap: 30px; height: 110px; font-size: 58px; font-weight: 800; color: var(--fg); }
      #todo .it i { width: 58px; height: 58px; border-radius: 16px; border: 6px solid var(--a1); flex: none; }
      #todo .it.fun { border-top: 3px dashed var(--line); }
      #h2 { top: 230px; font-size: 104px; line-height: 1.02; }
      #bat { position: absolute; left: 300px; top: 720px; width: 420px; height: 640px; border-radius: 50px; border: 14px solid var(--fg); opacity: 0; }
      #bat::before { content: ""; position: absolute; left: 130px; top: -64px; width: 140px; height: 50px; border-radius: 16px 16px 0 0; background: var(--fg); }
      #bat .lv { position: absolute; left: 22px; right: 22px; bottom: 22px; height: 120px; border-radius: 24px; background: var(--a1); }
      #pct { position: absolute; left: 0; right: 0; top: 1400px; text-align: center; font-size: 70px; font-weight: 800; color: var(--mute); opacity: 0; }
      #push { position: absolute; left: 740px; top: 990px; font-size: 64px; font-weight: 800; color: var(--a1); opacity: 0; }
      #h3 { top: 230px; font-size: 96px; line-height: 1.04; }
      #blk { position: absolute; left: 240px; top: 680px; width: 600px; height: 600px; border-radius: 40px; background: var(--card); border: 4px solid var(--line); display: flex; align-items: center; justify-content: center; font-size: 80px; font-weight: 800; color: var(--mute); opacity: 0; }
      #stp { position: absolute; left: 470px; top: 1230px; width: 140px; height: 60px; border-radius: 16px; background: var(--a1); box-shadow: 0 0 50px rgba(169,180,255,.7); opacity: 0; }
      #stl { position: absolute; left: 0; right: 0; top: 1320px; text-align: center; font-size: 46px; font-weight: 800; color: var(--a1); opacity: 0; }
      #app { left: 232px; width: 616px; top: 230px; height: 1332px; }
      #app img { width: 616px; }
      #appt { top: 120px; }
      #h7 { top: 230px; font-size: 110px; line-height: 1.02; }
      #bar { position: absolute; left: 190px; top: 820px; width: 700px; height: 150px; border-radius: 34px; border: 8px solid var(--line); display: flex; gap: 14px; padding: 16px; opacity: 0; }
      #bar b { flex: 1; border-radius: 16px; background: transparent; border: 3px dashed var(--line); }
      #bar b.on { background: var(--a1); border: none; box-shadow: 0 0 30px rgba(169,180,255,.6); opacity: 0; }
      #ok { position: absolute; left: 0; right: 0; top: 1040px; text-align: center; font-size: 60px; font-weight: 800; color: var(--fg); opacity: 0; }
'''
scene='''        <div class="big abs" id="h1">You don't want to do <em>anything.</em></div>
        <div id="todo"><div class="tt">TODAY</div><div class="it"><i></i>Reply to emails</div><div class="it"><i></i>Pay the bill</div><div class="it"><i></i>Tidy your desk</div><div class="it fun"><i></i>Call a friend</div><div class="it fun"><i></i>Watch a show</div></div>
        <div class="big abs" id="h2">You're not <em>lazy.</em></div>
        <div id="bat"><div class="lv"></div></div>
        <div id="pct">tank: almost empty</div>
        <div id="push">&#8592; push</div>
        <div class="big abs" id="h3">Skip the task.<br/>Start with the <em>smallest move.</em></div>
        <div id="blk">THE TASK</div>
        <div id="stp"></div>
        <div id="stl">one small move</div>
        <div id="appt" class="abs">Tap: <em>no energy.</em></div>
        <div id="app" class="abs"><img class="f" src="assets/app/a0.jpg" alt="" /></div>
        <div class="big abs" id="h7">One small move <em>still counts.</em></div>
        <div id="bar"><b class="on"></b><b></b><b></b><b></b><b></b></div>
        <div id="ok">+1 small move</div>
'''
js='''      tl.set([".big", "#appt", "#app", "#ov2", ".ovx", "#todo", "#bat", "#pct", "#push", "#blk", "#stp", "#stl", "#bar", "#ok", "#bar b.on"], { opacity: 0 }, 0);
      // s01: liste orada, ama hiçbir şey çekmiyor; eğlenceli şeyler bile soluk
      tl.fromTo("#todo", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.4, ease: "power2.out", immediateRender: false }, C.s01 + 0.05);
      pop("#h1", C.s01 + 0.1);
      tl.to("#todo .it:not(.fun)", { opacity: 0.3, duration: 0.5, stagger: 0.08 }, C.anything1 - 0.1);
      tl.to("#todo .it.fun", { opacity: 0.3, duration: 0.5, stagger: 0.1 }, C.fun1 - 0.1);
      tl.to("#todo .it i", { borderColor: "#2d2d36", duration: 0.4 }, C.fun1);
      // s02: tembellik değil, depo boş; zorlamak daha çok tüketir
      hide(["#h1", "#todo"], C.s02 - 0.2);
      pop("#h2", C.s02);
      tl.fromTo("#bat", { opacity: 0, scale: 0.9 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.6)", immediateRender: false }, C.tank2 - 0.3);
      tl.fromTo("#bat .lv", { height: 160 }, { height: 70, duration: 0.6, immediateRender: false }, C.empty2 - 0.2);
      tl.fromTo("#pct", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.empty2);
      tl.fromTo("#push", { opacity: 0, x: 80 }, { opacity: 1, x: 0, duration: 0.25, immediateRender: false }, C.push2 - 0.1);
      tl.to("#bat", { x: -14, duration: 0.07, yoyo: true, repeat: 5 }, C.push2 + 0.15);
      tl.to("#bat .lv", { height: 16, duration: 0.5, ease: "power2.in" }, C.drains2 - 0.1);
      // s03: görev değil, en küçük adım
      hide(["#h2", "#bat", "#pct", "#push"], C.s03 - 0.2);
      pop("#h3", C.s03);
      tl.fromTo("#blk", { opacity: 0, scale: 0.9 }, { opacity: 1, scale: 1, duration: 0.35, immediateRender: false }, C.s03 + 0.05);
      tl.to("#blk", { opacity: 0.25, scale: 0.85, duration: 0.4 }, C.task3);
      tl.fromTo("#stp", { opacity: 0, scale: 0.3 }, { opacity: 1, scale: 1, duration: 0.4, ease: "back.out(2.2)", immediateRender: false }, C.small3);
      tl.fromTo("#stl", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.move3 - 0.1);
      hide(["#h3", "#blk", "#stp", "#stl"], C.s04 - 0.45);
      // s04-s06: gerçek ekran kaydı
      const MK = __MK__;
      const vt = (id, src) => { const v = document.getElementById(id); return +v.dataset.start + (src + 3 - +v.dataset.mediaStart); };
      tl.fromTo("#appt", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.s04 - 0.15);
      tl.fromTo("#app", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false }, C.s04 - 0.2);
      tl.set("#ov2", { opacity: 1 }, C.s04 - 0.15);
      [["#t1", MK.qr], ["#t2", MK.noen], ["#t3", MK.q1], ["#t4", MK.q2], ["#t5", MK.sn]].forEach(([s, src]) => dot(s, vt("vA", src)));
      const sw = (a, b, t) => { tl.to(a, { opacity: 0, duration: 0.2 }, t - 0.2); tl.fromTo(b, { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, t - 0.05); };
      sw("#appt", "#appt2", C.s05);
      tl.fromTo("#hls", { opacity: 0 }, { opacity: 1, duration: 0.2, immediateRender: false }, C.light5 - 0.1); tl.to("#hls", { opacity: 0, duration: 0.3 }, C.s06 - 0.3);
      sw("#appt2", "#appt3", C.s06);
      tl.fromTo("#hlf", { opacity: 0 }, { opacity: 1, duration: 0.2, immediateRender: false }, C.first6 - 0.15);
      tl.set(["#app", "#ov2"], { opacity: 0 }, C.s07 - 0.2);
      // s07: küçük bir adım da sayılır
      pop("#h7", C.s07 - 0.1);
      tl.fromTo("#bar", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.s07);
      tl.fromTo("#bar b.on", { opacity: 0, scaleY: 0.3 }, { opacity: 1, scaleY: 1, duration: 0.35, ease: "back.out(2)", immediateRender: false }, C.small7);
      tl.fromTo("#ok", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.counts7);
'''
out='/home/user/Vocabigo/stuckflow/v29/index.html'
page(vars_,fix,css,scene,js,'A focus tool. Not medical advice.',out)
h=open(out).read()
h=_r.sub(r'      #endcard \{.*?#endcard \.d \{[^\n]*\n', '''      #endcard { background: #131316; opacity: 0; color: var(--fg); }
      #endcard .s { position: absolute; border-radius: 18px; background: var(--card); border: 3px solid var(--line); }
      #endcard .s.hi { background: var(--a1); border: none; box-shadow: 0 0 40px rgba(169,180,255,.5); }
      #endcard .lg { position: absolute; left: 850px; top: 1150px; width: 170px; height: 170px; border-radius: 40px; background: url(assets/endcard/logo.png) center/cover; box-shadow: 0 14px 36px rgba(0,0,0,.5); }
      #endcard .w { position: absolute; left: 90px; top: 330px; font-size: 80px; font-weight: 800; letter-spacing: -0.05em; }
      #endcard .w b { color: var(--a1); font-weight: 800; }
      #endcard .tg { position: absolute; left: 90px; right: 80px; top: 450px; font-size: 110px; font-weight: 800; line-height: 1.0; letter-spacing: -0.05em; }
      #endcard .tg b { color: var(--a1); font-weight: 800; }
      #endcard .badges { position: absolute; left: 90px; top: 730px; display: flex; gap: 22px; }
      #endcard .as { width: 420px; height: 140px; display: block; }
      #endcard .gp { width: 400px; height: 140px; border-radius: 18px; border: 3px solid #a6a6a6; background: #000 url(assets/endcard/googleplay.png) center/contain no-repeat; }
      #endcard .fs { position: absolute; left: 90px; top: 910px; font-size: 42px; font-weight: 800; color: var(--fg); }
      #endcard .d { position: absolute; left: 90px; top: 980px; font-size: 30px; font-weight: 600; color: var(--mute); }
''', h, count=1, flags=_r.S)
# merdiven: sağ altta küçük basamaklar, ilki parlak
steps=''.join(f'<div class="s{" hi" if i==0 else ""}" style="left:{90+i*190}px;top:{1680-i*90}px;width:170px;height:{60+i*90}px"></div>' for i in range(5))
h=_r.sub(r'(<div id="endcard"[^>]*>).*?(<div class="badges">)', lambda m: m.group(1)+'''
        '''+steps+'''
        <div class="lg"></div>
        <div class="w">Stuck<b>Flow</b></div>
        <div class="tg">Your ADHD<br/><b>life assistant.</b></div>
        '''+m.group(2), h, count=1, flags=_r.S)
h=h.replace('<div class="d">','<div class="fs">Free to start</div>\n        <div class="d">',1)
h=_r.sub(r'      tl\.from\("#endcard \.lg".*?\n.*?\n.*?\n.*?#endcard \.f span.*?\n', '''      tl.from("#endcard .s", { scaleY: 0, transformOrigin: "50% 100%", duration: 0.35, stagger: 0.12, ease: "power2.out" }, C.end);
      tl.fromTo("#endcard .lg", { opacity: 0, y: -80 }, { opacity: 1, y: 0, duration: 0.45, ease: "bounce.out", immediateRender: false }, C.end + 0.7);
      tl.from(["#endcard .w", "#endcard .tg"], { y: 30, opacity: 0, duration: 0.4, stagger: 0.12, ease: "power3.out" }, C.end + 0.2);
      tl.from(["#endcard .badges", "#endcard .fs"], { y: 20, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 0.8);
''', h, count=1, flags=_r.S)
MK=_j.load(open('/home/user/Vocabigo/stuckflow/v29/rec/frames.json'))['mark']
h=h.replace('__MK__',_j.dumps(MK))
F=lambda x,y:(round(x*0.7897+232),round(y*0.7897+230))
T=[F(573,351),F(390,1186),F(390,378),F(390,601),F(220,873)]
tps=''.join(f'        <div class="tp" id="t{i+1}" style="left:{x}px;top:{y}px"></div>\n' for i,(x,y) in enumerate(T))
vids='''      <video id="vA" class="vid" src="assets/app/energy.mp4" muted playsinline data-start="20" data-duration="5" data-media-start="1" data-track-index="3"></video>
      <div id="ov2" class="clip" data-start="0" data-duration="36" data-track-index="6">
'''+tps+'''        <div class="hl" id="hls" style="left:254px;top:414px;width:572px;height:240px"></div>
        <div class="hl" id="hlf" style="left:254px;top:504px;width:540px;height:130px"></div>
        <div id="appt2" class="ovx">Something <em>light.</em></div>
        <div id="appt3" class="ovx">Just the <em>first step.</em></div>
      </div>
'''
h=h.replace('      <div id="endcard"',vids+'      <div id="endcard"',1)
h=h.replace('    </style>','''      .vid { position: absolute; left: 232px; top: 230px; width: 616px; height: 1332px; border-radius: 36px; border: 2px solid var(--frame); }
      #ov2 .tp { z-index: 2; }
      .hl { position: absolute; border-radius: 26px; border: 6px solid #fff; box-shadow: 0 0 30px rgba(169,180,255,.9); opacity: 0; z-index: 2; }
      #appt2, #appt3 { position: absolute; left: 70px; right: 70px; top: 120px; font-size: 76px; font-weight: 800; letter-spacing: -0.04em; color: var(--fg); opacity: 0; }
      #appt2 em, #appt3 em { font-style: normal; color: var(--a1); }
    </style>''',1)
open(out,'w').write(h)
assert 'life assistant' in h and 'C.end + 0.8' in h and 'class="fs"' in h and 'id="t5"' in h and '"qr"' in h and 'Get StuckFlow' not in h, 'endcard regex'
