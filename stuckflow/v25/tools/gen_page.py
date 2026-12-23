import sys, re as _r; sys.path.insert(0,'/tmp/claude-0/s/642683015047/scratchpad/gen'); from common import page
vars_='--bg: #101216; --fg: #ece8e1; --a1: #7f9cf5; --a2: #ece8e1; --card: #181b21; --line: #2a2f38; --mute: #9aa0aa; --frame: rgba(236,232,225,.22);'
fix=[('#25374a','#2a2f38'),('#0a0e13','#0b0c10'),('var(--steel)','var(--a1)'),('var(--ice); color: #0e1318','var(--fg); color: #101216'),('#8ea2b4','#9aa0aa'),('rgba(6,9,13,.92)','rgba(16,18,22,.92)'),('#2a3947','#2a2f38')]
css='''      #h0 { left: 70px; right: 70px; top: 230px; font-size: 112px; font-weight: 800; line-height: 1; letter-spacing: -0.045em; }
      #h0 em, .big em { font-style: normal; color: var(--a1); }
      #clk { position: absolute; left: 70px; top: 360px; font-size: 52px; font-weight: 800; color: var(--mute); }
      #prod { position: absolute; left: 170px; width: 740px; top: 620px; height: 560px; border-radius: 34px; background: var(--card); border: 2px solid var(--line); }
      #prod .img { position: absolute; left: 50%; top: 70px; width: 240px; height: 200px; margin-left: -120px; }
      #prod .img i { position: absolute; left: 20px; right: 20px; top: 10px; height: 150px; border: 22px solid #c9ced8; border-bottom: none; border-radius: 120px 120px 0 0; }
      #prod .img b { position: absolute; top: 110px; width: 70px; height: 96px; border-radius: 26px; background: #c9ced8; }
      #prod .nm { position: absolute; left: 0; right: 0; top: 300px; text-align: center; font-size: 44px; font-weight: 800; }
      #prod .pr { position: absolute; left: 0; right: 0; top: 362px; text-align: center; font-size: 38px; font-weight: 700; color: var(--mute); }
      #buy { position: absolute; left: 170px; right: 170px; top: 440px; height: 92px; border-radius: 46px; background: var(--a1); color: #101216; font-size: 44px; font-weight: 800; display: flex; align-items: center; justify-content: center; }
      #cur { position: absolute; left: 700px; top: 1320px; width: 0; height: 0; border-left: 30px solid transparent; border-right: 30px solid transparent; border-bottom: 70px solid #ece8e1; transform: rotate(-30deg); filter: drop-shadow(0 6px 10px rgba(0,0,0,.6)); }
      #wv { position: absolute; left: 90px; top: 640px; width: 900px; height: 600px; opacity: 0; }
      #wv .ax { position: absolute; left: 0; right: 0; top: 520px; height: 4px; background: var(--line); }
      #wv .t0, #wv .t1 { position: absolute; top: 540px; font-size: 36px; font-weight: 800; color: var(--mute); }
      #wv .t0 { left: 0; } #wv .t1 { right: 0; }
      #wv svg { position: absolute; left: 0; top: 0; width: 900px; height: 520px; overflow: visible; }
      #wv .pk { position: absolute; left: 70px; top: 0; font-size: 40px; font-weight: 800; color: var(--a1); }
      #wv .lo { position: absolute; right: 0; top: 400px; font-size: 40px; font-weight: 800; color: var(--fg); opacity: 0; }
      #h2 { top: 230px; font-size: 104px; line-height: 1.02; }
      #h3 { top: 230px; font-size: 116px; line-height: 1.02; }
      #bay { position: absolute; left: 230px; width: 620px; top: 820px; height: 420px; border: 6px dashed #4a5262; border-top: none; border-radius: 0 0 30px 30px; opacity: 0; }
      #bay .p { position: absolute; left: 0; right: 0; bottom: -110px; text-align: center; font-size: 52px; font-weight: 800; color: var(--a1); letter-spacing: .06em; }
      #appt { top: 120px; }
      #app { left: 232px; width: 616px; top: 230px; height: 1332px; }
      #app img { width: 616px; }
      #h6 { top: 230px; font-size: 112px; line-height: 1.02; }
      .ch { position: absolute; top: 760px; height: 130px; border-radius: 65px; font-size: 52px; font-weight: 800; display: flex; align-items: center; justify-content: center; opacity: 0; }
      #cn { left: 120px; width: 400px; background: var(--a1); color: #101216; }
      #cy { left: 560px; width: 400px; border: 3px solid var(--line); color: var(--fg); }
      #cc { position: absolute; left: 0; right: 0; top: 1020px; text-align: center; font-size: 66px; font-weight: 800; letter-spacing: -0.03em; opacity: 0; }
      #cc b { color: var(--a1); } #cc s { color: var(--mute); text-decoration-thickness: 6px; text-decoration-color: var(--a1); }
'''
scene='''        <div class="abs" id="h0">It's <em>midnight</em>.</div>
        <div id="clk">11:58 PM</div>
        <div id="prod"><div class="img"><i></i><b style="left:6px"></b><b style="right:6px"></b></div><div class="nm">Noise-cancelling headphones</div><div class="pr">You didn't want these this morning.</div><div id="buy">Buy now</div></div>
        <div id="cur"></div>
        <div class="big abs" id="h2">Urges feel like <em>now or never</em>.</div>
        <div id="wv"><div class="ax"></div><div class="t0">now</div><div class="t1">10 min</div><div class="pk">NOW OR NEVER</div>
          <svg viewBox="0 0 900 520"><path id="wp" d="M0,500 C40,500 60,60 110,60 C180,60 260,300 420,400 C560,470 720,488 900,492" fill="none" stroke="#7f9cf5" stroke-width="10" stroke-linecap="round"/></svg>
          <div class="lo">it shrinks</div></div>
        <div class="big abs" id="h3">Don't fight it.<br/><em>Park it.</em></div>
        <div id="bay"><div class="p">P · 10 MIN</div></div>
        <div id="appt" class="abs">Write it. <em>Then wait.</em></div>
        <div id="app" class="abs"><img class="f" src="assets/app/a0.jpg" alt="" /></div>
        <div class="big abs" id="h6">Still want it? <em>Your call.</em></div>
        <div class="ch" id="cn">I'll pass</div><div class="ch" id="cy">Yes, I do</div>
        <div id="cc">A <b>choice</b>, not a <s>click</s>.</div>
'''
js='''      tl.set([".big", "#wv", "#bay", "#appt", "#app", ".ch", "#cc", "#ov2", ".ovx"], { opacity: 0 }, 0);
      // s01: gece yarısı; imleç "Buy now" düğmesine gider, düğme nabız atar
      tl.to("#cur", { x: -170, y: -230, duration: 0.8, ease: "power2.inOut" }, C.s01 + 0.3);
      tl.to("#buy", { scale: 1.06, boxShadow: "0 0 50px rgba(127,156,245,.7)", duration: 0.3, yoyo: true, repeat: 3 }, C.click1 - 0.1);
      tl.set("#clk", { textContent: "12:00 AM" }, C.s01 + 0.4);
      // s02: dürtü dalgası, hızla yükselir ve on dakikada söner
      hide(["#h0", "#clk", "#prod", "#cur"], C.s02 - 0.15);
      pop("#h2", C.s02 + 0.05);
      tl.fromTo("#wv", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.s02 + 0.1);
      tl.fromTo("#wp", { strokeDasharray: 1400, strokeDashoffset: 1400 }, { strokeDashoffset: 1060, duration: 0.5, ease: "power2.out", immediateRender: false }, C.now2 - 0.3);
      tl.to("#wp", { strokeDashoffset: 0, duration: 1.3, ease: "power1.inOut" }, C.ten2 - 0.1);
      tl.fromTo("#wv .lo", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.shrinks2);
      // s03: kavga etme, park et; ürün kartı park alanına kayar
      hide(["#h2", "#wv"], C.s03 - 0.15);
      pop("#h3", C.s03 + 0.05);
      tl.set("#prod", { opacity: 1, scale: 0.7, y: -260, transformOrigin: "50% 0%" }, C.s03);
      tl.set("#buy", { opacity: 0 }, C.s03);
      tl.fromTo("#bay", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.fight3 - 0.1);
      tl.to("#prod", { y: 180, scale: 0.72, duration: 0.5, ease: "power3.in" }, C.park3 - 0.15);
      tl.to("#prod", { opacity: 0.6, duration: 0.3 }, C.park3 + 0.4);
      hide(["#h3", "#bay", "#prod"], C.s04 - 0.5);
      // s04-s05: gerçek ekran kaydı; 10 dakika ileri sarma etiketi
      const vt = (id, src) => { const v = document.getElementById(id); return +v.dataset.start + (src + 3 - +v.dataset.mediaStart); };
      tl.fromTo("#appt", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.s04 - 0.15);
      tl.fromTo("#app", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false }, C.s04 - 0.2);
      tl.set("#ov2", { opacity: 1 }, C.s04 - 0.15);
      [["#t1", 1.336], ["#t2", 2.297], ["#t3", 3.437], ["#t4", 8.617]].forEach(([s, src]) => dot(s, vt("vA", src)));
      tl.fromTo("#lat", { opacity: 0, scale: 0.8 }, { opacity: 1, scale: 1, duration: 0.25, ease: "back.out(2)", immediateRender: false }, vt("vA", 4.737) - 0.35);
      tl.to("#lat", { opacity: 0, duration: 0.3 }, vt("vA", 4.737) + 1.3);
      tl.to("#appt", { opacity: 0, duration: 0.2 }, C.s05 - 0.2);
      tl.fromTo("#appt2", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.s05 - 0.05);
      tl.set(["#app", "#ov2"], { opacity: 0 }, C.s06 - 0.25); tl.to("#appt2", { opacity: 0, duration: 0.2 }, C.s06 - 0.25);
      // s06: senin kararın; iki seçenek, "a choice, not a click"
      pop("#h6", C.s06 - 0.15);
      tl.fromTo(".ch", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.3, stagger: 0.12, immediateRender: false }, C.s06 + 0.3);
      tl.to(".ch", { scale: 1.05, duration: 0.18, yoyo: true, repeat: 1, stagger: 0.1 }, C.call6);
      tl.fromTo("#cc", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.choice6 - 0.3);
'''
out='/home/user/Vocabigo/stuckflow/v25/index.html'
page(vars_,fix,css,scene,js,'A focus tool. Not medical advice.',out)
h=open(out).read()
h=_r.sub(r'      #endcard \{.*?#endcard \.d \{[^\n]*\n', '''      #endcard { background: radial-gradient(ellipse at 50% 28%, #1a1e27 0%, #101216 62%); opacity: 0; color: var(--fg); }
      #endcard .hg { position: absolute; left: 50%; top: 250px; width: 300px; height: 420px; margin-left: -150px; }
      #endcard .hg svg { width: 300px; height: 420px; overflow: visible; }
      #endcard .tg { position: absolute; left: 0; right: 0; top: 700px; text-align: center; font-size: 104px; font-weight: 800; line-height: 1.02; letter-spacing: -0.05em; }
      #endcard .tg b { color: var(--a1); font-weight: 800; }
      #endcard .hdr { position: absolute; left: 0; right: 0; top: 955px; display: flex; align-items: center; justify-content: center; gap: 22px; }
      #endcard .lg { width: 86px; height: 86px; border-radius: 22px; background: url(assets/endcard/logo.png) center/cover; box-shadow: 0 10px 28px rgba(0,0,0,.45); }
      #endcard .w { font-size: 62px; font-weight: 800; letter-spacing: -0.05em; }
      #endcard .w b { color: var(--a1); font-weight: 800; }
      #endcard .sb { position: absolute; left: 0; right: 0; top: 1062px; text-align: center; font-size: 32px; font-weight: 800; letter-spacing: .2em; color: var(--mute); }
      #endcard .badges { position: absolute; left: 0; right: 0; top: 1150px; display: flex; gap: 22px; justify-content: center; }
      #endcard .as { width: 440px; height: 146px; display: block; }
      #endcard .gp { width: 420px; height: 146px; border-radius: 18px; border: 3px solid #a6a6a6; background: #000 url(assets/endcard/googleplay.png) center/contain no-repeat; }
      #endcard .fs { position: absolute; left: 0; right: 0; top: 1325px; text-align: center; font-size: 40px; font-weight: 800; color: var(--fg); }
      #endcard .d { position: absolute; left: 80px; right: 80px; top: 1400px; text-align: center; font-size: 30px; font-weight: 600; color: var(--mute); }
''', h, count=1, flags=_r.S)
HG='''<svg viewBox="0 0 300 420"><path d="M20,10 H280 M20,410 H280 M40,10 C40,150 150,170 150,210 C150,250 40,270 40,410 M260,10 C260,150 150,170 150,210 C150,250 260,270 260,410" fill="none" stroke="#ece8e1" stroke-width="8" stroke-linecap="round"/>
<path id="sT" d="M58,40 L242,40 C238,130 160,165 150,200 C140,165 62,130 58,40 Z" fill="#7f9cf5"/>
<rect id="sS" x="146" y="200" width="8" height="190" rx="4" fill="#7f9cf5"/>
<path id="sB" d="M58,395 L242,395 C232,330 175,300 150,290 C125,300 68,330 58,395 Z" fill="#7f9cf5"/></svg>'''
h=_r.sub(r'(<div id="endcard"[^>]*>).*?(<div class="badges">)', lambda m: m.group(1)+f'''
        <div class="hg">{HG}</div>
        <div class="tg">Pause.<br/><b>Then flow.</b></div>
        <div class="hdr"><div class="lg"></div><div class="w">Stuck<b>Flow</b></div></div>
        <div class="sb">ADHD LIFE ASSISTANT</div>
        '''+m.group(2), h, count=1, flags=_r.S)
h=h.replace('<div class="d">','<div class="fs">Free to start</div>\n        <div class="d">',1) if 'class="fs"' not in h else h
h=_r.sub(r'      tl\.from\("#endcard \.lg".*?\n.*?\n.*?\n.*?#endcard \.f span.*?\n', '''      tl.from("#endcard .hg", { y: -30, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end);
      tl.fromTo("#sT", { scaleY: 1 }, { scaleY: 0.05, transformOrigin: "50% 100%", duration: 2.6, ease: "none", immediateRender: false }, C.end + 0.3);
      tl.fromTo("#sB", { scaleY: 0.05 }, { scaleY: 1, transformOrigin: "50% 100%", duration: 2.6, ease: "none" }, C.end + 0.3);
      tl.fromTo("#sS", { opacity: 0 }, { opacity: 1, duration: 0.2, immediateRender: false }, C.end + 0.3); tl.to("#sS", { opacity: 0, duration: 0.2 }, C.end + 2.8);
      tl.from("#endcard .tg", { y: 30, opacity: 0, duration: 0.45, ease: "power3.out" }, C.end + 0.25);
      tl.from(["#endcard .hdr", "#endcard .sb", "#endcard .fs"], { y: 20, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 0.6);
''', h, count=1, flags=_r.S)
T=[(658,1530),(416,623),(702,623),(343,815)]
tps=''.join(f'        <div class="tp" id="t{i+1}" style="left:{x}px;top:{y}px"></div>\n' for i,(x,y) in enumerate(T))
vids='''      <video id="vA" class="vid" src="assets/app/notes.mp4" muted playsinline data-start="20" data-duration="5" data-media-start="1" data-track-index="3"></video>
      <div id="ov2" class="clip" data-start="0" data-duration="36" data-track-index="6">
'''+tps+'''        <div id="lat"><span>⏱ 10 minutes later</span></div>
        <div id="appt2" class="ovx">Still want it? <em>Tap.</em></div>
      </div>
'''
h=h.replace('      <div id="endcard"',vids+'      <div id="endcard"',1)
h=h.replace('    </style>','''      .vid { position: absolute; left: 232px; top: 230px; width: 616px; height: 1332px; border-radius: 36px; border: 2px solid var(--frame); }
      #ov2 .tp { z-index: 2; }
      #lat { position: absolute; left: 0; right: 0; top: 700px; text-align: center; z-index: 3; opacity: 0; }
      #lat span { display: inline-block; padding: 22px 46px; border-radius: 50px; background: rgba(16,18,22,.94); border: 3px solid var(--a1); font-size: 58px; font-weight: 800; color: var(--fg); box-shadow: 0 20px 60px rgba(0,0,0,.6); }
      #appt2 { position: absolute; left: 70px; right: 70px; top: 120px; font-size: 76px; font-weight: 800; letter-spacing: -0.04em; color: var(--fg); }
      #appt2 em { font-style: normal; color: var(--a1); }
    </style>''',1)
open(out,'w').write(h)
assert "Then flow" in h and 'C.end + 0.6' in h and 'class="fs"' in h and 'id="t4"' in h, 'endcard regex'
