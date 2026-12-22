import sys; sys.path.insert(0,'/tmp/claude-0/s/642683015047/scratchpad/gen'); from common import page
vars_='--bg: #0d1120; --fg: #e9e7f1; --a1: #bdb3ea; --a2: #8fcac2; --a3: #d9a86c; --card: #161b2e; --line: #2a3150; --mute: #9da2b8; --frame: rgba(233,231,241,.26);'
fix=[('#25374a','#232a45'),('#0a0e13','#0a0d18'),('var(--steel)','var(--a1)'),('var(--ice); color: #0e1318','var(--fg); color: #0d1120'),('#8ea2b4','#9da2b8'),('rgba(6,9,13,.92)','rgba(10,13,24,.92)'),('#2a3947','#2a3150')]
css='''      .ai { position: absolute; left: -4px; top: 0; width: 1088px; height: 1920px; opacity: 0; }
      #shade { position: absolute; inset: 0; background: linear-gradient(180deg, rgba(13,17,32,.92) 0%, rgba(13,17,32,.7) 16%, rgba(13,17,32,0) 30%, rgba(13,17,32,0) 62%, rgba(13,17,32,.85) 84%); opacity: 0; }
      .hd { left: 70px; right: 70px; top: 200px; font-size: 118px; text-shadow: 0 6px 40px rgba(13,17,32,.95), 0 2px 12px rgba(13,17,32,.9); }
      .chip { position: absolute; padding: 22px 34px; border-radius: 26px; background: rgba(22,27,46,.82); border: 2px solid var(--line); font-size: 44px; font-weight: 700; white-space: nowrap; opacity: 0; box-shadow: 0 18px 40px rgba(0,0,0,.4); }
      .chip i { display: inline-block; width: 16px; height: 16px; border-radius: 50%; background: var(--a3); margin-right: 16px; vertical-align: middle; }
      #ok { left: 600px; top: 1180px; font-size: 64px; padding: 20px 46px; border-radius: 34px 34px 8px 34px; background: var(--a1); color: #0d1120; border: none; }
      #br { position: absolute; left: 240px; top: 660px; width: 600px; height: 600px; opacity: 0; }
      #brr { position: absolute; inset: 0; border-radius: 50%; border: 4px solid var(--a1); background: radial-gradient(circle, rgba(13,17,32,.82) 0%, rgba(13,17,32,.6) 62%, rgba(189,179,234,.16) 100%); transform: scale(.55); }
      .bl { position: absolute; left: 0; right: 0; top: 250px; text-align: center; font-size: 76px; font-weight: 800; letter-spacing: -0.03em; opacity: 0; text-shadow: 0 2px 16px rgba(13,17,32,.9); }
      .bl small { display: block; font-size: 42px; font-weight: 800; color: var(--fg); letter-spacing: .14em; margin-top: 6px; }
      #r5 { left: 0; right: 0; top: 1330px; text-align: center; font-size: 64px; font-weight: 800; letter-spacing: -0.02em; color: var(--a2); opacity: 0; }
      #e1 { top: 380px; text-shadow: 0 6px 40px rgba(13,17,32,.9); text-align: center; font-size: 124px; }
      #e2 { top: 1270px; text-align: center; font-size: 64px; font-weight: 700; letter-spacing: -0.02em; color: var(--mute); }
'''
chips=[("c1","12 new messages",100,660),("c2","Which one first?",520,780),("c3","Reply to Sam",90,910),("c4","Pay the bill",620,1040),("c5","Don't forget",150,1360),("c6","Dinner?",640,1420),("c7","3 more tabs",80,1170),("c8","Call back",600,540)]
ch=''.join(f'<div class="chip" id="{i}" style="left:{x}px;top:{y}px"><i></i>{t}</div>' for i,t,x,y in chips)
scene=f'''        <img class="ai" id="ai1" src="assets/ai/battery.png" alt="" />
        <img class="ai" id="ai2" src="assets/ai/overflow.png" alt="" />
        <img class="ai" id="ai3" src="assets/ai/ripple.png" alt="" />
        <div id="shade"></div>
        <div class="big abs hd" id="h1">Not lazy.</div>
        <div class="big abs hd" id="h2">Out of <em>battery</em>.</div>
        {ch}
        <div class="chip" id="ok">ok</div>
        <div class="big abs hd" id="h3">Scrolling isn't <em>rest</em>.</div>
        <div class="big abs hd" id="h4">Try <em>this</em>.</div>
        <div class="big abs hd" id="h5">A long, slow <em>exhale</em>.</div>
        <div id="br"><div id="brr"></div><div class="bl" id="bl1">In<small>4 SEC</small></div><div class="bl" id="bl2">Hold<small>2 SEC</small></div><div class="bl" id="bl3">Out<small>6 SEC</small></div></div>
        <div id="r5" class="abs">5 rounds · about 1 minute</div>
        <div id="appt" class="abs">Calm my <em>mind</em></div>
        <div id="app" class="abs"><img class="f" src="assets/app/a0.jpg" alt="" /></div>
        <div class="big abs" id="e1">Made for <em>exactly</em> this moment.</div>
        <div class="big abs" id="e2">Full head. Day not over.</div>
'''
js='''      tl.set([".ai", "#shade", ".big", ".chip", "#br", ".bl", "#r5", "#appt", "#app", "#ov2", ".ovx"], { opacity: 0 }, 0);
      const kb = (id, a, b, s0, s1) => { tl.to(id, { opacity: 1, duration: 0.5 }, a); tl.fromTo(id, { scale: s0 }, { scale: s1, duration: b - a, ease: "none", immediateRender: false }, a); };
      // s01: pil
      kb("#ai1", 0, C.s02, 1.0, 1.1); tl.set(["#ai1", "#shade"], { opacity: 1 }, 0);
      pop("#h1", C.lazy - 0.15);
      hide(["#h1"], C.battery - 0.3); pop("#h2", C.battery - 0.25);
      hide(["#h2", "#ai1"], C.s02 - 0.15);
      // s02: taşan zihin
      kb("#ai2", C.s02 - 0.2, C.s04, 1.04, 1.14);
      [["#c1", "#c8"], ["#c2", "#c3"], ["#c4", "#c7"]].forEach((g, i) => tl.fromTo(g, { opacity: 0, scale: 0.6, y: 30 }, { opacity: 1, scale: 1, y: 0, duration: 0.3, stagger: 0.12, ease: "back.out(2)", immediateRender: false }, [C.messages, C.choices, C.noise][i] - 0.05));
      tl.fromTo(["#c5", "#c6"], { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.3, stagger: 0.15, immediateRender: false }, C.evening);
      tl.to(".chip:not(#ok)", { opacity: 0.35, duration: 0.3 }, C.okay - 0.3);
      tl.fromTo("#ok", { opacity: 0, scale: 0.5 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)", immediateRender: false }, C.okay - 0.1);
      tl.to("#ok", { y: 160, duration: 0.7, ease: "power2.in" }, C.heavy - 0.2);
      hide(["#ok"], C.s03 - 0.1);
      // s03: kaydırma doldurur
      tl.to(".chip:not(#ok)", { opacity: 0, duration: 0.2 }, C.s03 - 0.1);
      pop("#h3", C.scrolling - 0.05);
      tl.fromTo(".chip:not(#ok)", { opacity: 0, y: 260, scale: 0.7 }, { opacity: 0.9, y: 0, scale: 1, duration: 0.45, stagger: 0.05, ease: "power2.out", immediateRender: false }, C.pours - 0.1);
      hide([".chip", "#h3", "#ai2"], C.s04 - 0.15);
      // s04-s05: nefes halkası
      kb("#ai3", C.s04 - 0.2, C.s06, 1.0, 1.08);
      pop("#h4", C.s04);
      tl.to("#br", { opacity: 1, duration: 0.4 }, C.s04 + 0.3);
      const cyc = (tIn, tHold, tOut, tEnd, lab) => {
        tl.to("#brr", { scale: 1, duration: tHold - tIn, ease: "sine.inOut" }, tIn);
        tl.to("#brr", { scale: 0.55, duration: tEnd - tOut, ease: "sine.inOut" }, tOut);
        if (lab) {
          tl.fromTo("#bl1", { opacity: 0 }, { opacity: 1, duration: 0.2, immediateRender: false }, tIn); tl.to("#bl1", { opacity: 0, duration: 0.15 }, tHold - 0.15);
          tl.fromTo("#bl2", { opacity: 0 }, { opacity: 1, duration: 0.2, immediateRender: false }, tHold); tl.to("#bl2", { opacity: 0, duration: 0.15 }, tOut - 0.15);
          tl.fromTo("#bl3", { opacity: 0 }, { opacity: 1, duration: 0.2, immediateRender: false }, tOut); tl.to("#bl3", { opacity: 0, duration: 0.2 }, tEnd - 0.2);
        }
      };
      cyc(C.in4, C.hold, C.out4, C.five - 0.1, true);
      cyc(C.five, C.minute, C.minute + 0.6, C.exhale + 1.4, false);
      tl.to("#br", { opacity: 0.5, duration: 0.4 }, C.exhale - 0.3);
      pop("#r5", C.five);
      hide(["#h4"], C.exhale - 0.45); pop("#h5", C.exhale - 0.4);
      hide(["#h5", "#br", "#r5", "#ai3"], C.s06 - 0.8);
      // s06-s07: gerçek ekran kaydı (videolar ayrı katmanda)
      tl.to("#shade", { opacity: 0, duration: 0.3 }, C.s06 - 0.8);
      tl.fromTo("#appt", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.s06 - 0.35);
      tl.fromTo("#app", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false }, C.s06 - 0.65);
      tl.set("#ov2", { opacity: 1 }, C.s06 - 0.3);
      dot("#tp1", C.calm - 0.1);
      tl.to("#appt", { opacity: 0, duration: 0.2 }, C.shall - 0.3);
      tl.fromTo("#appt2", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.shall - 0.1);
      dot("#tp2", C.tap7 - 0.1);
      tl.set("#mask", { opacity: 1 }, C.tap7 + 0.05);
      tl.set(["#app", "#ov2"], { opacity: 0 }, C.s08 - 0.3); tl.to("#appt2", { opacity: 0, duration: 0.2 }, C.s08 - 0.3);
      // s08: tam bu an için
      tl.to("#shade", { opacity: 1, duration: 0.3 }, C.s08 - 0.3);
      kb("#ai3", C.s08 - 0.3, C.end, 1.08, 1.16);
      pop("#e1", C.exact - 0.2);
      pop("#e2", C.head - 0.2);
'''
out='/home/user/Vocabigo/stuckflow/v14/index.html'
page(vars_,fix,css,scene,js,'A relaxation exercise. Not medical advice.',out)
h=open(out).read()
vids='''      <video id="vA" class="vid" src="assets/app/calm.mp4" muted playsinline data-start="20" data-duration="5" data-media-start="1" data-track-index="3"></video>
      <video id="vB" class="vid" src="assets/app/calm.mp4" muted playsinline data-start="25" data-duration="5" data-media-start="17" data-track-index="4"></video>
      <div id="ov2" class="clip" data-start="0" data-duration="36" data-track-index="6">
        <div class="tp" id="tp1" style="left:357px;top:641px"></div>
        <div class="tp" id="tp2" style="left:540px;top:884px"></div>
        <div id="mask" class="ovx"></div>
        <div id="appt2" class="ovx">One small <em>step</em></div>
      </div>
'''
h=h.replace('      <div id="endcard"',vids+'      <div id="endcard"',1)
h=h.replace('    </style>','''      .vid { position: absolute; left: 150px; top: 290px; width: 780px; height: 1225px; object-fit: none; object-position: 0 0; border-radius: 36px; border: 2px solid var(--frame); }
      #ov2 .tp { z-index: 2; }
      #mask { position: absolute; left: 152px; top: 1415px; width: 776px; height: 98px; border-radius: 0 0 34px 34px; background: #071113; }
      #appt2 { position: absolute; left: 70px; right: 70px; top: 160px; font-size: 76px; font-weight: 800; letter-spacing: -0.04em; color: var(--fg); }
      #appt2 em { font-style: normal; color: var(--a1); }
      #app { left: 150px; width: 780px; top: 290px; height: 1225px; }
    </style>''',1)
open(out,'w').write(h)
