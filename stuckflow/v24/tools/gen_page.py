import sys, re as _r; sys.path.insert(0,'/tmp/claude-0/s/642683015047/scratchpad/gen'); from common import page
vars_='--bg: #0b1410; --fg: #e9efe6; --a1: #d4ae62; --a2: #b9d3b4; --card: #13201a; --line: #24362c; --mute: #93a598; --frame: rgba(233,239,230,.22);'
fix=[('#25374a','#24362c'),('#0a0e13','#08100c'),('var(--steel)','var(--a1)'),('var(--ice); color: #0e1318','var(--fg); color: #0b1410'),('#8ea2b4','#93a598'),('rgba(6,9,13,.92)','rgba(11,20,16,.92)'),('#2a3947','#24362c')]
css='''      #h0 { left: 70px; right: 70px; top: 230px; font-size: 108px; font-weight: 800; line-height: 1; letter-spacing: -0.045em; }
      #h0 em, .big em { font-style: normal; color: var(--a1); }
      .is { position: absolute; top: 900px; width: 320px; height: 250px; border-radius: 30px; background: var(--card); border: 2px solid var(--line); padding: 34px 30px; }
      .is .k { font-size: 30px; font-weight: 800; letter-spacing: .12em; color: var(--mute); margin-bottom: 18px; }
      .is .t { font-size: 50px; font-weight: 800; letter-spacing: -0.03em; }
      #isL { left: 70px; border-color: var(--a2); } #isL .t { color: var(--a2); }
      #isR { left: 690px; opacity: .45; }
      #me { position: absolute; left: 330px; top: 860px; width: 64px; height: 64px; border-radius: 50%; background: var(--a1); box-shadow: 0 0 40px rgba(212,174,98,.6); }
      #tmr { position: absolute; left: 0; right: 0; top: 520px; text-align: center; font-size: 64px; font-weight: 800; color: var(--mute); opacity: 0; }
      #ph { position: absolute; left: 470px; top: 1200px; width: 140px; height: 240px; border-radius: 26px; border: 4px solid #6f8579; background: linear-gradient(#1b2b23, #0f1a15); box-shadow: 0 0 70px rgba(185,211,180,.35); opacity: 0; overflow: hidden; }
      #ph i { position: absolute; left: 16px; right: 16px; height: 18px; border-radius: 9px; background: rgba(185,211,180,.35); }
      .qc { position: absolute; left: 0; right: 0; text-align: center; opacity: 0; }
      .qc span { display: inline-block; padding: 14px 34px; border-radius: 40px; border: 2px solid var(--line); background: var(--card); font-size: 46px; font-weight: 800; }
      #qa { top: 560px; } #qb { top: 680px; }
      #bat { position: absolute; left: 70px; right: 70px; top: 1250px; opacity: 0; }
      #bat .k { font-size: 34px; font-weight: 800; letter-spacing: .12em; color: var(--mute); margin-bottom: 14px; }
      #bat .t { height: 34px; border-radius: 17px; background: var(--line); overflow: hidden; }
      #bat .f { width: 70%; height: 100%; border-radius: 17px; background: var(--a2); }
      #feed { position: absolute; left: 410px; top: 900px; width: 260px; height: 250px; overflow: hidden; opacity: 0; }
      #feed .ln { position: absolute; left: 0; right: 0; height: 30px; border-radius: 15px; background: rgba(147,165,152,.4); }
      .pk { position: absolute; top: 1000px; width: 96px; height: 56px; border-radius: 12px; background: var(--a1); color: #0b1410; font-size: 36px; font-weight: 800; display: flex; align-items: center; justify-content: center; opacity: 0; }
      #pk0 { left: 392px; } #pk1 { left: 492px; } #pk2 { left: 592px; }
      #ad { position: absolute; left: 0; right: 0; top: 1260px; text-align: center; font-size: 60px; font-weight: 800; opacity: 0; }
      #ad b { color: var(--a1); }
      #h3 { top: 230px; font-size: 104px; line-height: 1.02; }
      #h4 { top: 230px; font-size: 92px; line-height: 1.02; }
      #h5 { top: 230px; font-size: 104px; line-height: 1.02; }
      #h8 { top: 230px; font-size: 96px; line-height: 1.02; }
      #fs { position: absolute; left: 0; right: 0; top: 1300px; text-align: center; opacity: 0; }
      #fs span { display: inline-block; padding: 16px 40px; border-radius: 44px; border: 3px solid var(--a1); color: var(--a1); font-size: 52px; font-weight: 800; letter-spacing: -0.02em; }
      #appt { top: 120px; }
      #app { left: 232px; width: 616px; top: 230px; height: 1332px; }
      #app img { width: 616px; }
'''
scene='''        <div class="abs" id="h0">You finish <em>one task</em>.</div>
        <div id="tmr">+20 min</div>
        <div class="is" id="isL"><div class="k">TASK 1</div><div class="t">✓ Done</div></div>
        <div class="is" id="isR"><div class="k">NEXT TASK</div><div class="t"><span id="ns">Not started</span><span id="st" style="display:none">▶ Started</span></div></div>
        <div id="feed">''' + ''.join(f'<div class="ln" style="top:{i*50}px;width:{[100,70,85,60,90,75,95,65][i%8]}%"></div>' for i in range(14)) + '''</div>
        <div class="pk" id="pk0">1</div><div class="pk" id="pk1">2</div><div class="pk" id="pk2">3</div>
        <div id="me"></div>
        <div id="ph">''' + ''.join(f'<i style="top:{24+i*36}px;width:{[80,60,70,50,75,55][i]}%"></i>' for i in range(6)) + '''</div>
        <div class="qc" id="qa"><span>What's next?</span></div>
        <div class="qc" id="qb"><span>Where do I begin?</span></div>
        <div id="bat"><div class="k">ENERGY</div><div class="t"><div class="f"></div></div></div>
        <div id="ad">After this, <b>I do that.</b></div>
        <div class="big abs" id="h3">Why is the gap <em>so hard</em> to cross?</div>
        <div class="big abs" id="h4">Every ending asks for a <em>new start</em>.</div>
        <div class="big abs" id="h5">Build the bridge <em>before</em> you need it.</div>
        <div id="appt" class="abs">Tap <em>New routine.</em></div>
        <div id="app" class="abs"><img class="f" src="assets/app/a0.jpg" alt="" /></div>
        <div class="big abs" id="h8">Next time, the bridge is <em>already there</em>.</div>
        <div id="fs"><span>Free to start</span></div>
'''
js='''      tl.set([".big", "#tmr", "#feed", ".pk", "#ph", ".qc", "#bat", "#ad", "#appt", "#app", "#fs", "#ov2", ".ovx"], { opacity: 0 }, 0);
      // s01: görev bitti, nokta adanın kenarında durur
      tl.fromTo("#me", { x: -220 }, { x: 0, duration: 0.9, ease: "power2.out" }, C.task1);
      tl.to("#me", { y: 6, duration: 0.15, yoyo: true, repeat: 1 }, C.sit1);
      // s02: 20 dakika, elde telefon, sonraki iş başlamadı
      tl.fromTo("#tmr", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.twenty);
      tl.fromTo("#ph", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.4, immediateRender: false }, C.phone2 - 0.1);
      tl.to("#ph i", { y: -120, duration: 2.4, ease: "none" }, C.phone2 + 0.2);
      tl.to("#isR", { opacity: 0.25, duration: 0.4, yoyo: true, repeat: 1 }, C.next2);
      // s03
      hide(["#h0", "#tmr", "#ph"], C.s03 - 0.15);
      pop("#h3", C.s03 + 0.05);
      tl.to("#me", { scale: 1.25, duration: 0.25, yoyo: true, repeat: 1 }, C.gap3);
      // s04: her son yeni bir başlangıç ister; sorular, tükenen enerji, boşluğu dolduran akış
      hide(["#h3"], C.s04 - 0.15);
      pop("#h4", C.s04 + 0.05);
      tl.fromTo("#qa", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.whats4 - 0.1);
      tl.fromTo("#qb", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.where4 - 0.1);
      tl.fromTo("#bat", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.decision4 - 0.3);
      tl.to("#bat .f", { width: "12%", backgroundColor: "#d98a6a", duration: 1.0, ease: "power2.in" }, C.decision4);
      tl.fromTo("#feed", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.gap4 - 0.1);
      tl.to("#feed .ln", { y: -400, duration: 2.0, ease: "none" }, C.gap4);
      // s05: köprüyü önceden kur; nokta karşıya geçer
      hide(["#h4", ".qc", "#bat", "#feed"], C.s05 - 0.15);
      pop("#h5", C.s05 + 0.05);
      ["#pk0", "#pk1", "#pk2"].forEach((p, i) => tl.fromTo(p, { opacity: 0, y: -40 }, { opacity: 1, y: 0, duration: 0.3, ease: "back.out(2)", immediateRender: false }, C.bridge5 + 0.15 + i * 0.3));
      tl.to("#isR", { opacity: 1, borderColor: "#d4ae62", duration: 0.4 }, C.chain5);
      tl.fromTo("#ad", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.after5 - 0.1);
      tl.to("#me", { x: 400, duration: 1.0, ease: "power1.inOut" }, C.after5 + 0.1);
      tl.to("#me", { y: -30, duration: 0.25, yoyo: true, repeat: 3, ease: "sine.inOut" }, C.after5 + 0.1);
      tl.set("#ns", { display: "none" }, C.that5 + 0.1); tl.set("#st", { display: "inline", color: "#d4ae62" }, C.that5 + 0.1);
      tl.fromTo("#st", { scale: 0.8 }, { scale: 1, duration: 0.25, ease: "back.out(3)", immediateRender: false }, C.that5 + 0.1);
      hide(["#h5", "#ad", "#isL", "#isR", ".pk", "#me"], C.s06 - 0.85);
      // s06-s07: gerçek ekran kaydı
      const vt = (id, src) => { const v = document.getElementById(id); return +v.dataset.start + (src + 3 - +v.dataset.mediaStart); };
      tl.fromTo("#appt", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.s06 - 0.5);
      tl.fromTo("#app", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false }, C.s06 - 0.75);
      tl.set("#ov2", { opacity: 1 }, C.s06 - 0.5);
      [["#t1", 1.535], ["#t2", 3.097], ["#t3", 5.336], ["#t4", 6.456], ["#t5", 6.951], ["#t6", 7.836], ["#t7", 10.846]].forEach(([s, src]) => dot(s, vt("vA", src)));
      tl.to("#appt", { opacity: 0, duration: 0.2 }, C.s07 - 0.2);
      tl.fromTo("#appt2", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.s07 - 0.05);
      tl.set(["#app", "#ov2"], { opacity: 0 }, C.s08 - 0.25); tl.to("#appt2", { opacity: 0, duration: 0.2 }, C.s08 - 0.25);
      // s08: yumuşak köprü; köprü hazır, nokta karşıda
      pop("#h8", C.s08 - 0.15);
      tl.set("#me", { x: 400, y: 0 }, C.s08 - 0.2);
      tl.set(["#isR"], { opacity: 1 }, C.s08 - 0.2);
      tl.fromTo(["#isL", "#isR", ".pk", "#me"], { opacity: 0 }, { opacity: 1, duration: 0.4, immediateRender: false }, C.s08 + 0.1);
      tl.to(".pk", { boxShadow: "0 0 40px rgba(212,174,98,.7)", duration: 0.4 }, C.bridge8);
      tl.fromTo("#fs", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.free8 - 0.1);
'''
out='/home/user/Vocabigo/stuckflow/v24/index.html'
page(vars_,fix,css,scene,js,'A focus tool. Not medical advice.',out)
h=open(out).read()
h=_r.sub(r'      #endcard \{.*?#endcard \.d \{[^\n]*\n', '''      #endcard { background: #0b1410; opacity: 0; color: var(--fg); }
      #endcard .wn { position: absolute; left: 263px; top: 110px; width: 554px; height: 1198px; border-radius: 34px; border: 2px solid var(--frame); background: url(assets/app/last.jpg) center top/554px auto no-repeat; }
      #endcard .sh { position: absolute; left: 0; right: 0; top: 1180px; bottom: 0; background: linear-gradient(rgba(11,20,16,0), #0b1410 30%); }
      #endcard .strip { position: absolute; left: 0; right: 0; top: 1330px; }
      #endcard .hdr { display: flex; align-items: center; justify-content: center; gap: 20px; }
      #endcard .lg { width: 80px; height: 80px; border-radius: 20px; background: url(assets/endcard/logo.png) center/cover; }
      #endcard .w { font-size: 58px; font-weight: 800; letter-spacing: -0.05em; }
      #endcard .w b { color: var(--a2); font-weight: 800; }
      #endcard .tg { margin-top: 20px; text-align: center; font-size: 78px; font-weight: 800; letter-spacing: -0.045em; color: var(--a1); }
      #endcard .badges { position: absolute; left: 0; right: 0; top: 1585px; display: flex; gap: 22px; justify-content: center; }
      #endcard .as { width: 400px; height: 133px; display: block; }
      #endcard .gp { width: 382px; height: 133px; border-radius: 18px; border: 3px solid #a6a6a6; background: #000 url(assets/endcard/googleplay.png) center/contain no-repeat; }
      #endcard .d { position: absolute; left: 80px; right: 80px; top: 1752px; text-align: center; font-size: 28px; font-weight: 600; color: var(--mute); }
''', h, count=1, flags=_r.S)
h=_r.sub(r'(<div id="endcard"[^>]*>).*?(<div class="badges">)', lambda m: m.group(1)+'''
        <div class="wn"></div><div class="sh"></div>
        <div class="strip"><div class="hdr"><div class="lg"></div><div class="w">Stuck<b>Flow</b></div></div><div class="tg">Build the bridge once.</div></div>
        '''+m.group(2), h, count=1, flags=_r.S)
h=_r.sub(r'      tl\.from\("#endcard \.lg".*?\n.*?\n.*?\n.*?#endcard \.f span.*?\n', '''      tl.from("#endcard .wn", { scale: 1.11, y: 120, transformOrigin: "50% 0%", duration: 0.6, ease: "power3.out" }, C.end);
      tl.from(["#endcard .sh", "#endcard .strip"], { y: 120, opacity: 0, duration: 0.5, ease: "power3.out" }, C.end + 0.25);
      tl.from("#endcard .badges", { y: 60, opacity: 0, duration: 0.45, ease: "power3.out" }, C.end + 0.5);
''', h, count=1, flags=_r.S)
T=[(540,961),(432,543),(649,1304),(661,1304),(442,1231),(540,1478),(320,1099)]
tps=''.join(f'        <div class="tp" id="t{i+1}" style="left:{x}px;top:{y}px"></div>\n' for i,(x,y) in enumerate(T))
vids='''      <video id="vA" class="vid" src="assets/app/rout.mp4" muted playsinline data-start="20" data-duration="5" data-media-start="1" data-track-index="3"></video>
      <div id="ov2" class="clip" data-start="0" data-duration="36" data-track-index="6">
'''+tps+'''        <div id="appt2" class="ovx">Just tick <em>the next box.</em></div>
      </div>
'''
h=h.replace('      <div id="endcard"',vids+'      <div id="endcard"',1)
h=h.replace('    </style>','''      .vid { position: absolute; left: 232px; top: 230px; width: 616px; height: 1332px; border-radius: 36px; border: 2px solid var(--frame); }
      #ov2 .tp { z-index: 2; }
      #appt2 { position: absolute; left: 70px; right: 70px; top: 120px; font-size: 76px; font-weight: 800; letter-spacing: -0.04em; color: var(--fg); }
      #appt2 em { font-style: normal; color: var(--a1); }
    </style>''',1)
open(out,'w').write(h)
assert 'Build the bridge once' in h and 'C.end + 0.5' in h and 'id="t7"' in h, 'endcard regex'
