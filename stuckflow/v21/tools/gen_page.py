import sys, re as _r; sys.path.insert(0,'/tmp/claude-0/s/642683015047/scratchpad/gen'); from common import page
vars_='--bg: #110e0b; --fg: #f1ebe3; --a1: #d49a6a; --a2: #a9c6e8; --card: #1d1814; --line: #352b23; --mute: #a89c90; --frame: rgba(241,235,227,.22);'
fix=[('#25374a','#2a221c'),('#0a0e13','#0b0907'),('var(--steel)','var(--a1)'),('var(--ice); color: #0e1318','var(--fg); color: #110e0b'),('#8ea2b4','#a89c90'),('rgba(6,9,13,.92)','rgba(17,14,11,.92)'),('#2a3947','#352b23')]
css='''      #h0 { left: 70px; right: 70px; top: 230px; font-size: 104px; font-weight: 800; line-height: 1; letter-spacing: -0.045em; }
      #h0 em, .big em { font-style: normal; color: var(--a1); }
      .ch { position: absolute; left: 140px; right: 140px; height: 170px; border-radius: 30px; background: var(--card); border: 2px solid var(--line); display: flex; align-items: center; gap: 30px; padding: 0 44px; font-size: 62px; font-weight: 800; letter-spacing: -0.03em; }
      .ch i { font-style: normal; width: 74px; height: 74px; border-radius: 50%; border: 4px solid var(--line); display: flex; align-items: center; justify-content: center; font-size: 46px; flex: none; }
      #c1 { top: 640px; } #c2 { top: 850px; }
      #c1 s { text-decoration-thickness: 6px; text-decoration-color: rgba(212,154,106,.8); }
      #c2 { border-color: var(--a1); } #c2 i { border-color: var(--a1); background: var(--a1); color: #110e0b; }
      .sl { position: absolute; top: 640px; width: 400px; height: 560px; }
      .sl .k { font-size: 32px; font-weight: 800; letter-spacing: .12em; color: var(--mute); margin-bottom: 20px; }
      .sl .pg { position: relative; height: 440px; border-radius: 26px; border: 2px solid var(--line); background: var(--card); overflow: hidden; }
      #sh { left: 110px; } #sb { left: 570px; }
      #sh .pg { border-color: rgba(169,198,232,.55); box-shadow: 0 0 60px rgba(169,198,232,.18); }
      #sh .t { position: absolute; left: 36px; top: 40px; width: 250px; height: 30px; border-radius: 15px; background: var(--a2); }
      #sh .b { position: absolute; bottom: 50px; width: 46px; border-radius: 8px 8px 0 0; background: linear-gradient(#d49a6a, #8f6240); }
      #sh .ln { position: absolute; left: 36px; height: 16px; border-radius: 8px; background: #4a4038; }
      #shine { position: absolute; top: 0; left: -200px; width: 120px; height: 100%; background: linear-gradient(90deg, transparent, rgba(255,255,255,.16), transparent); transform: skewX(-18deg); }
      #cur { position: absolute; left: 40px; top: 44px; width: 6px; height: 56px; background: var(--fg); }
      #day { position: absolute; left: 0; right: 0; top: 1270px; text-align: center; font-size: 50px; font-weight: 800; color: var(--mute); }
      #day b { color: var(--a1); }
      #h3 { top: 230px; font-size: 108px; line-height: 1.02; }
      #h4 { top: 230px; font-size: 96px; line-height: 1.02; }
      #st1 { position: absolute; left: 150px; top: 1080px; width: 170px; height: 120px; border-radius: 14px; background: #3a2f27; border: 3px dashed #6a5a4c; }
      #fin { position: absolute; left: 700px; top: 600px; width: 230px; height: 600px; border-radius: 18px; background: linear-gradient(#cde0f3, #7f9ab8); box-shadow: 0 0 70px rgba(169,198,232,.35); }
      .lb { position: absolute; font-size: 40px; font-weight: 800; color: var(--mute); white-space: nowrap; }
      #lb1 { left: 120px; top: 1225px; } #lb2 { left: 690px; top: 1225px; }
      #gp { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }
      #gpl { stroke: #a89c90; stroke-width: 4; stroke-dasharray: 14 12; fill: none; }
      #gpt { position: absolute; left: 380px; top: 820px; font-size: 52px; font-weight: 800; color: var(--fg); white-space: nowrap; }
      #fl { position: absolute; left: 110px; top: 950px; padding: 10px 26px; border: 5px solid #c98478; color: #e0a094; border-radius: 14px; font-size: 54px; font-weight: 800; letter-spacing: .08em; transform: rotate(-12deg); }
      #h5 { top: 230px; font-size: 116px; }
      #bg5 { position: absolute; left: 140px; right: 140px; top: 640px; height: 300px; border-radius: 32px; background: var(--card); border: 2px solid var(--line); display: flex; align-items: center; justify-content: center; font-size: 74px; font-weight: 800; letter-spacing: -0.03em; }
      #bg5 s { text-decoration-thickness: 7px; text-decoration-color: #d49a6a; }
      #one { position: absolute; left: 290px; right: 290px; top: 1020px; height: 180px; border-radius: 30px; background: #1f2a36; border: 3px solid var(--a2); display: flex; align-items: center; justify-content: center; gap: 20px; font-size: 60px; font-weight: 800; color: var(--a2); white-space: nowrap; }
      #cubes { position: absolute; left: 0; top: 0; }
      .cb { position: absolute; width: 90px; height: 90px; border-radius: 16px; background: var(--card); border: 3px solid var(--a1); }
      #appt { top: 120px; }
      #app { left: 224px; width: 632px; top: 230px; height: 1330px; }
      #app img { width: 632px; }
      #ps { position: absolute; left: 120px; right: 120px; top: 560px; height: 560px; border-radius: 30px; background: #f1ebe3; color: #241c16; padding: 60px 64px; box-shadow: 0 40px 90px rgba(0,0,0,.5); }
      #ps:before, #ps:after { content: ""; position: absolute; left: 30px; right: 30px; top: 150px; border-top: 6px dotted #c9bdb0; }
      #ps:after { top: auto; bottom: 130px; }
      #ps .k { font-size: 36px; font-weight: 800; letter-spacing: .16em; color: #8f6240; }
      #ps .v { margin-top: 86px; font-size: 66px; font-weight: 800; line-height: 1.12; letter-spacing: -0.03em; }
      #ps .v b { color: #a8653a; font-weight: 800; }
      #ps .s { position: absolute; left: 64px; bottom: 46px; font-size: 44px; font-weight: 700; color: #6d6156; }
      #ok { position: absolute; right: 50px; bottom: 26px; padding: 10px 28px; border: 6px solid #3f6f9e; color: #3f6f9e; border-radius: 16px; font-size: 56px; font-weight: 800; letter-spacing: .1em; transform: rotate(-10deg); }
'''
CB=''.join(f'<div class="cb" id="cb{i}" style="left:{300+i*100}px;top:1060px"></div>' for i in range(5))
scene=f'''        <div class="abs" id="h0">You'd rather not start than <em>start badly</em>.</div>
        <div class="ch" id="c1"><i>✕</i><s>Start badly</s></div>
        <div class="ch" id="c2"><i>✓</i>Don't start</div>
        <div class="sl" id="sh"><div class="k">IN YOUR HEAD</div><div class="pg"><div class="t"></div><div class="ln" style="top:100px;width:300px"></div><div class="ln" style="top:132px;width:220px"></div><div class="b" style="left:50px;height:110px"></div><div class="b" style="left:120px;height:170px"></div><div class="b" style="left:190px;height:140px"></div><div class="b" style="left:260px;height:220px"></div><div id="shine"></div></div></div>
        <div class="sl" id="sb"><div class="k">ON THE SCREEN</div><div class="pg"><div id="cur"></div></div></div>
        <div id="day">Still waiting: <b>day 4</b></div>
        <div class="big abs" id="h3">Why does <em>perfect</em> stop you from starting?</div>
        <div class="big abs" id="h4">Step one vs. the <em>finished thing</em>.</div>
        <svg id="gp" viewBox="0 0 1080 1920"><path id="gpl" d="M235 1060 L235 900 L700 900"/></svg>
        <div id="st1"></div><div id="fin"></div>
        <div class="lb" id="lb1">Step one</div><div class="lb" id="lb2">Finished</div>
        <div id="gpt">the gap</div>
        <div id="fl">FAIL?</div>
        <div class="big abs" id="h5"><em>Shrink</em> it.</div>
        <div id="bg5"><s id="bgs">Make the presentation</s></div>
        <div id="cubes">{CB}</div>
        <div id="one">✓ One sentence</div>
        <div id="appt" class="abs">One tap. <em>Five small steps.</em></div>
        <div id="app" class="abs"><img class="f" src="assets/app/a0.jpg" alt="" /></div>
        <div id="ps"><div class="k">PERMISSION SLIP</div><div class="v">You may do it <b>badly</b> today.</div><div class="s">Badly still counts.</div><div id="ok">OK</div></div>
'''
js='''      tl.set([".big", "#sh", "#sb", "#day", "#gp", "#st1", "#fin", ".lb", "#gpt", "#fl", "#bg5", ".cb", "#one", "#appt", "#app", "#ps", "#ok", "#hl1", "#ov2", ".ovx"], { opacity: 0 }, 0);
      tl.set("#bgs", { textDecoration: "none" }, 0);
      // s01: başlık ve iki seçenek ilk karede hazır
      tl.fromTo("#c2", { scale: 1 }, { scale: 1.05, duration: 0.25, yoyo: true, repeat: 1 }, C.right1 - 0.1);
      // s02: kafadaki kusursuz slayt vs boş ekran
      hide(["#h0", "#c1", "#c2"], C.s02 - 0.15);
      tl.fromTo("#sh", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.head2 - 0.35);
      tl.fromTo("#shine", { x: 0 }, { x: 700, duration: 1.0, ease: "power2.inOut", immediateRender: false }, C.flawless - 0.2);
      tl.fromTo("#sb", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.screen2 - 0.35);
      tl.to("#cur", { opacity: 0, duration: 0.01, repeat: 5, yoyo: true, repeatDelay: 0.25 }, C.screen2);
      tl.fromTo("#day", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.waits - 0.1);
      tl.set("#day", { opacity: 0 }, C.waits + 0.6);
      tl.set("#day", { opacity: 1 }, C.blank);
      // s03
      hide(["#sh", "#sb", "#day"], C.s03 - 0.15);
      pop("#h3", C.s03 + 0.05);
      tl.to("#h3 em", { scale: 1.08, duration: 0.2, yoyo: true, repeat: 1, transformOrigin: "50% 60%", display: "inline-block" }, C.perfect3);
      // s04: adım bir ile bitmiş iş arasındaki boşluk; "FAIL?" damgası
      hide(["#h3"], C.s04 - 0.15);
      pop("#h4", C.s04 + 0.05);
      tl.fromTo("#st1", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)", immediateRender: false }, C.comparing);
      tl.fromTo("#lb1", { opacity: 0 }, { opacity: 1, duration: 0.25, immediateRender: false }, C.comparing + 0.2);
      tl.fromTo("#fin", { opacity: 0, scaleY: 0.2, transformOrigin: "50% 100%" }, { opacity: 1, scaleY: 1, duration: 0.5, ease: "power3.out", immediateRender: false }, C.finished4 - 0.2);
      tl.fromTo("#lb2", { opacity: 0 }, { opacity: 1, duration: 0.25, immediateRender: false }, C.finished4 + 0.1);
      tl.fromTo("#gp", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.gap - 0.3);
      tl.fromTo("#gpt", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.gap - 0.2);
      tl.fromTo("#fl", { opacity: 0, scale: 2 }, { opacity: 1, scale: 1, duration: 0.25, ease: "power3.in", immediateRender: false }, C.failure - 0.2);
      tl.to("#st1", { x: 6, duration: 0.04, yoyo: true, repeat: 3 }, C.failure + 0.05);
      // s05: büyük işi küçült; tek cümle
      hide(["#h4", "#gp", "#st1", "#fin", ".lb", "#gpt", "#fl"], C.s05 - 0.15);
      pop("#h5", C.s05 + 0.05);
      tl.fromTo("#bg5", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.s05 + 0.1);
      tl.to("#bg5", { scale: 0.55, duration: 0.7, ease: "power3.inOut" }, C.small5 - 0.5);
      tl.set("#bgs", { textDecoration: "line-through" }, C.make5);
      tl.to("#bg5", { opacity: 0.35, duration: 0.3 }, C.make5 + 0.3);
      tl.fromTo("#one", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)", immediateRender: false }, C.just5 + 0.1);
      hide(["#h5", "#bg5", "#one"], C.s06 - 0.85);
      // s06-s07: gerçek ekran kaydı
      const vt = (id, src) => { const v = document.getElementById(id); return +v.dataset.start + (src + 3 - +v.dataset.mediaStart); };
      tl.fromTo("#appt", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.s06 - 0.5);
      tl.fromTo("#app", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false }, C.s06 - 0.75);
      tl.set("#ov2", { opacity: 1 }, C.s06 - 0.5);
      dot("#tms", vt("vA", 1.355) - 0.1); dot("#tsn", vt("vA", 10.607) - 0.1);
      tl.fromTo("#hl1", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.write7 - 0.1);
      tl.to("#hl1", { opacity: 0, duration: 0.2 }, C.start7 - 0.4);
      tl.to("#appt", { opacity: 0, duration: 0.2 }, C.s07 - 0.2);
      tl.fromTo("#appt2", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.s07 - 0.05);
      tl.set(["#app", "#ov2"], { opacity: 0 }, C.s08 - 0.25); tl.to("#appt2", { opacity: 0, duration: 0.2 }, C.s08 - 0.25);
      // s08: izin belgesi
      tl.fromTo("#ps", { opacity: 0, y: 120, rotation: -4 }, { opacity: 1, y: 0, rotation: 0, duration: 0.5, ease: "power3.out", immediateRender: false }, C.s08 - 0.15);
      tl.fromTo("#ok", { opacity: 0, scale: 2.2 }, { opacity: 1, scale: 1, duration: 0.25, ease: "power3.in", immediateRender: false }, C.counts - 0.15);
      tl.to("#ps", { x: 5, duration: 0.04, yoyo: true, repeat: 3 }, C.counts + 0.1);
'''
out='/home/user/Vocabigo/stuckflow/v21/index.html'
page(vars_,fix,css,scene,js,'A focus tool. Not medical advice.',out)
h=open(out).read()
h=_r.sub(r'      #endcard \{.*?#endcard \.d \{[^\n]*\n', '''      #endcard { background: radial-gradient(ellipse at 50% 30%, #241c16 0%, #110e0b 64%); opacity: 0; color: var(--fg); }
      #endcard svg.ln { position: absolute; left: 90px; top: 470px; width: 900px; height: 260px; }
      #endcard .rough { fill: none; stroke: #d49a6a; stroke-width: 9; stroke-linecap: round; stroke-linejoin: round; stroke-dasharray: 1700; stroke-dashoffset: 1700; opacity: .7; }
      #endcard .smooth { fill: none; stroke: #a9c6e8; stroke-width: 11; stroke-linecap: round; stroke-dasharray: 1000; stroke-dashoffset: 1000; }
      #endcard .tg { position: absolute; left: 0; right: 0; top: 780px; display: flex; justify-content: center; gap: 36px; font-size: 92px; font-weight: 800; letter-spacing: -0.05em; }
      #endcard .tg .r { color: #d49a6a; } #endcard .tg .g { color: #a9c6e8; }
      #endcard .hdr { position: absolute; left: 0; right: 0; top: 1010px; display: flex; align-items: center; justify-content: center; gap: 22px; }
      #endcard .lg { width: 96px; height: 96px; border-radius: 24px; background: url(assets/endcard/logo.png) center/cover; box-shadow: 0 10px 28px rgba(0,0,0,.45); }
      #endcard .w { font-size: 72px; font-weight: 800; letter-spacing: -0.05em; }
      #endcard .w b { color: var(--a1); font-weight: 800; }
      #endcard .badges { position: absolute; left: 0; right: 0; top: 1220px; display: flex; gap: 22px; justify-content: center; }
      #endcard .as { width: 440px; height: 146px; display: block; }
      #endcard .gp { width: 420px; height: 146px; border-radius: 18px; border: 3px solid #a6a6a6; background: #000 url(assets/endcard/googleplay.png) center/contain no-repeat; }
      #endcard .d { position: absolute; left: 80px; right: 80px; top: 1410px; text-align: center; font-size: 34px; font-weight: 600; color: var(--mute); }
''', h, count=1, flags=_r.S)
h=_r.sub(r'(<div id="endcard"[^>]*>).*?(<div class="badges">)', lambda m: m.group(1)+'''
        <svg class="ln" viewBox="0 0 900 260"><path class="rough" d="M20 200 L70 120 L110 170 L160 60 L205 150 L250 90 L300 190 L345 70 L395 160 L440 100 L490 180 L540 80 L590 150 L640 110 L690 190 L740 70 L790 140 L840 100 L880 160"/><path class="smooth" d="M20 200 C 250 200, 600 40, 880 60"/></svg>
        <div class="tg"><span class="r">Rough first.</span><span class="g">Right later.</span></div>
        <div class="hdr"><div class="lg"></div><div class="w">Stuck<b>Flow</b></div></div>
        '''+m.group(2), h, count=1, flags=_r.S)
h=_r.sub(r'      tl\.from\("#endcard \.lg".*?\n.*?\n.*?\n.*?#endcard \.f span.*?\n', '''      tl.to("#endcard .rough", { strokeDashoffset: 0, duration: 0.9, ease: "none" }, C.end + 0.1);
      tl.from("#endcard .tg .r", { y: 24, opacity: 0, duration: 0.35, ease: "power3.out" }, C.end + 0.3);
      tl.to("#endcard .smooth", { strokeDashoffset: 0, duration: 0.8, ease: "power2.inOut" }, C.end + 1.0);
      tl.to("#endcard .rough", { opacity: 0.25, duration: 0.5 }, C.end + 1.2);
      tl.from("#endcard .tg .g", { y: 24, opacity: 0, duration: 0.35, ease: "power3.out" }, C.end + 1.1);
      tl.from("#endcard .hdr", { y: 20, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 0.6);
''', h, count=1, flags=_r.S)
vids='''      <video id="vA" class="vid" src="assets/app/split.mp4" muted playsinline data-start="20" data-duration="5" data-media-start="1" data-track-index="3"></video>
      <div id="ov2" class="clip" data-start="0" data-duration="36" data-track-index="6">
        <div class="tp" id="tms" style="left:606px;top:829px"></div>
        <div class="tp" id="tsn" style="left:403px;top:932px"></div>
        <div id="hl1"></div>
        <div id="appt2" class="ovx">Step one. <em>That's it.</em></div>
      </div>
'''
h=h.replace('      <div id="endcard"',vids+'      <div id="endcard"',1)
h=h.replace('    </style>','''      .vid { position: absolute; left: 224px; top: 230px; width: 632px; height: 1330px; border-radius: 36px; border: 2px solid var(--frame); }
      #ov2 .tp { z-index: 2; }
      #hl1 { position: absolute; left: 300px; top: 990px; width: 520px; height: 100px; border-radius: 20px; border: 4px solid #d49a6a; box-shadow: 0 0 30px rgba(212,154,106,.45); }
      #appt2 { position: absolute; left: 70px; right: 70px; top: 120px; font-size: 76px; font-weight: 800; letter-spacing: -0.04em; color: var(--fg); }
      #appt2 em { font-style: normal; color: var(--a2); }
    </style>''',1)
open(out,'w').write(h)
assert 'Rough first' in h and 'C.end + 0.6' in h, 'endcard regex'
