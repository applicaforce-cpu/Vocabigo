import sys, math; sys.path.insert(0,'/tmp/claude-0/s/642683015047/scratchpad/gen'); from common import page
vars_='--bg: #0f0c14; --fg: #f1e6d8; --a1: #e8a861; --a2: #8fb0d6; --card: #1a1522; --line: #2c2638; --mute: #a59cae; --frame: rgba(241,230,216,.24);'
fix=[('#25374a','#211a2b'),('#0a0e13','#0c0a10'),('var(--steel)','var(--a1)'),('var(--ice); color: #0e1318','var(--fg); color: #0f0c14'),('#8ea2b4','#a59cae'),('rgba(6,9,13,.92)','rgba(15,12,20,.92)'),('#2a3947','#2c2638')]
def lem(cx,cy,a,n=240):
    pts=[]
    for i in range(n+1):
        t=i/n*2*math.pi; s,c=math.sin(t),math.cos(t); d=1+s*s
        pts.append(f"{cx+a*c/d:.1f},{cy+a*s*c/d:.1f}")
    return "M"+" L".join(pts)+" Z"
P1=lem(540,960,420); P2=lem(540,1160,250)
items=[("Did I lock the door?",120,440,-3),("That email",660,520,4),("Rent is due",90,620,2),("What if…",720,690,-5),("Why did I say that?",160,1290,3),
       ("Dentist??",720,1180,-2),("Birthday gift",620,1390,5),("That weird noise",110,1150,-4),("9 AM meeting",660,820,3),("The plants",130,820,-3)]
mini=''.join(f'<div class="mi" data-layout-allow-overlap id="mi{i}" style="left:{x}px;top:{y}px;transform:rotate({r}deg)">{t}</div>' for i,(t,x,y,r) in enumerate(items))
css='''      #sky { position: absolute; inset: 0; background: radial-gradient(ellipse at 50% 18%, #1d1828 0, transparent 60%); }
      #moon { position: absolute; left: 820px; top: 150px; width: 120px; height: 120px; border-radius: 50%; box-shadow: -22px 10px 0 0 #e9dcc4; opacity: .85; }
      #clk { left: 0; right: 0; color: var(--fg); top: 400px; text-align: center; font-size: 300px; font-weight: 800; letter-spacing: -0.06em; line-height: 1; font-variant-numeric: tabular-nums; }
      #clk small { font-size: 90px; letter-spacing: -0.02em; color: var(--a1); margin-left: 16px; }
      #bod { left: 0; right: 0; top: 760px; text-align: center; font-size: 60px; font-weight: 700; color: var(--mute); opacity: 0; }
      #bod b { color: var(--fg); }
      #bat { display: inline-block; width: 70px; height: 34px; border: 4px solid var(--mute); border-radius: 8px; margin-left: 18px; vertical-align: -2px; position: relative; }
      #bat::after { content: ""; position: absolute; left: 4px; top: 4px; width: 10px; bottom: 4px; background: #d9665b; border-radius: 3px; }
      #inv { left: 80px; right: 80px; top: 960px; height: 300px; border-radius: 34px; background: var(--card); border: 2px solid var(--line); box-shadow: 0 30px 70px rgba(0,0,0,.5); opacity: 0; padding: 40px 46px; }
      #inv .k { font-size: 36px; font-weight: 700; color: var(--a1); letter-spacing: .04em; text-transform: uppercase; }
      #inv .tt { font-size: 66px; font-weight: 800; letter-spacing: -0.03em; margin-top: 10px; }
      #inv .sb { font-size: 40px; font-weight: 600; color: var(--mute); margin-top: 10px; }
      #inv .sb b { color: var(--fg); }
      #agh { left: 80px; top: 230px; font-size: 64px; font-weight: 800; letter-spacing: -0.03em; color: var(--mute); opacity: 0; }
      #agh em { font-style: normal; color: var(--a1); }
      .ag { position: absolute; left: 80px; right: 80px; height: 190px; border-radius: 30px; background: var(--card); border: 2px solid var(--line); opacity: 0; display: flex; align-items: center; gap: 34px; padding: 0 44px; font-size: 56px; font-weight: 700; letter-spacing: -0.02em; line-height: 1.1; box-shadow: 0 20px 50px rgba(0,0,0,.45); }
      .ag i { font-style: normal; flex: none; width: 84px; height: 84px; border-radius: 50%; background: var(--line); color: var(--a1); font-size: 46px; font-weight: 800; display: flex; align-items: center; justify-content: center; }
      .mi { position: absolute; padding: 18px 30px; border-radius: 22px; background: #241d2e; border: 2px solid #3a3147; font-size: 42px; font-weight: 700; white-space: nowrap; opacity: 0; }
      #h3 { top: 230px; font-size: 108px; text-align: center; }
      .hd { left: 70px; right: 70px; top: 230px; font-size: 104px; }
      #h4b { top: 230px; }
      #lem { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0; }
      .orb { position: absolute; width: 200px; height: 200px; margin: -100px 0 0 -100px; border-radius: 50%; background: radial-gradient(circle, rgba(255,226,186,1) 0, rgba(232,168,97,.9) 18%, rgba(232,168,97,.25) 45%, rgba(232,168,97,0) 70%); opacity: 0; }
      #brth { left: 0; right: 0; top: 1360px; text-align: center; font-size: 54px; font-weight: 700; color: var(--mute); opacity: 0; letter-spacing: .02em; }
      #ph { position: absolute; left: 330px; top: 520px; width: 420px; height: 820px; border-radius: 60px; border: 10px solid #2e2738; background: #0b0a10; opacity: 0; overflow: hidden; }
      #phc, #phw { position: absolute; inset: 0; }
      #phc { background: linear-gradient(180deg, #d9ecff, #8fb0d6); box-shadow: 0 0 120px rgba(143,176,214,.8); }
      #phw { background: linear-gradient(180deg, #f3c58c, #b9773b); opacity: 0; }
      #phg { position: absolute; left: 230px; top: 420px; width: 620px; height: 1020px; border-radius: 50%; background: radial-gradient(circle, rgba(143,176,214,.35), transparent 65%); opacity: 0; }
      #h6a { left: 70px; top: 230px; font-size: 110px; }
      #h6b { left: 470px; top: 230px; font-size: 110px; }
      #h6c { top: 1400px; text-align: center; font-size: 58px; font-weight: 700; letter-spacing: -0.02em; line-height: 1.15; }
      #h6c u { text-decoration: none; color: var(--a2); }
      #appt { top: 140px; }
      #app { left: 128px; width: 824px; top: 250px; height: 1300px; }
      #app img { width: 824px; }
      #qc { left: 0; right: 0; top: 330px; text-align: center; font-size: 64px; font-weight: 700; color: var(--mute); font-variant-numeric: tabular-nums; opacity: 0; }
      #q1 { top: 450px; text-align: center; font-size: 112px; line-height: 1.04; }
      #shr { position: absolute; left: 470px; top: 900px; width: 140px; height: 140px; border-radius: 50%; background: var(--card); border: 3px solid var(--a1); opacity: 0; display: flex; align-items: center; justify-content: center; }
'''
scene=f'''        <div id="sky"></div>
        <div id="moon"></div>
        <svg id="lem" viewBox="0 0 1080 1920"><path d="{P1}" fill="none" stroke="rgba(232,168,97,.28)" stroke-width="4"/></svg>
        <div class="orb" id="orb"></div>
        <div class="abs" id="clk">2:00<small>AM</small></div>
        <div id="bod" class="abs">Body: <b>exhausted</b><span id="bat"></span></div>
        <div id="inv" class="abs"><div class="k">Brain · invitation</div><div class="tt">Emergency meeting</div><div class="sb">Starts <b>now</b> · 2:00 AM · Ends: unknown</div></div>
        <div id="agh" class="abs"><em>Agenda</em> · 2:00 AM</div>
        <div class="ag" data-layout-allow-overlap id="ag0" style="top:420px"><i>1</i>That thing you said in 2019</div>
        <div class="ag" data-layout-allow-overlap id="ag1" style="top:640px"><i>2</i>Tomorrow's to-do list</div>
        <div class="ag" data-layout-allow-overlap id="ag2" style="top:860px"><i>3</i>A song from years ago</div>
        {mini}
        <div class="big abs" id="h3">“Stop <em>thinking</em>.”</div>
        <div class="big abs hd" id="h4a">Don't <em>fight</em> them.</div>
        <div class="big abs hd" id="h4b">Give it something <em>slower</em>.</div>
        <div class="big abs hd" id="h5">Just <em>follow</em> it.</div>
        <div id="brth" class="abs">breathe in… and slowly out</div>
        <div id="phg"></div>
        <div id="ph"><div id="phc"></div><div id="phw"></div></div>
        <div class="big abs" id="h6a"><em>Warm.</em></div>
        <div class="big abs" id="h6b">Dim.</div>
        <div class="big abs" id="h6c">A bright screen says:<br/><u>it's still daytime.</u></div>
        <div id="appt" class="abs">Mind › <em>Slow Anchor</em></div>
        <div id="app" class="abs"><img class="f" src="assets/app/a0.jpg" alt="" /></div>
        <div id="qc" class="abs">2:07 AM</div>
        <div class="big abs" id="q1">Send this to someone <em>still awake</em>.</div>
        <div id="shr"><svg viewBox="0 0 24 24" width="70" height="70" fill="none" stroke="#e8a861" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round"><path d="M4 12v7a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-7"/><path d="M12 3v12"/><path d="M7 8l5-5 5 5"/></svg></div>
'''
js='''      tl.set([".big", "#bod", "#inv", "#agh", ".ag", ".mi", "#lem", ".orb", "#brth", "#ph", "#phg", "#appt", "#app", "#qc", "#shr", "#ov2", ".ovx"], { opacity: 0 }, 0);
      // lemniscate (sekiz) üzerinde yavaş ışık: 9 sn'de bir tur
      const lemP = (t, cx, cy, a) => { const s = Math.sin(t), c = Math.cos(t), d = 1 + s * s; return [cx + a * c / d, cy + a * s * c / d]; };
      const orbRun = (sel, cx, cy, a, t0, t1, per) => { const o = { t: 0 }; tl.fromTo(o, { t: 0 }, { t: (t1 - t0) / per * Math.PI * 2, duration: t1 - t0, ease: "none", immediateRender: false, onUpdate: () => { const [x, y] = lemP(o.t, cx, cy, a); const e = document.querySelector(sel); e.style.left = x + "px"; e.style.top = y + "px"; } }, t0); };
      // s01: saat 2, beden yorgun, beyin toplantı çağırdı (ilk karede saat hazır)
      tl.set("#clk", { opacity: 1 }, 0);
      tl.fromTo("#clk", { scale: 1.06 }, { scale: 1, duration: 0.6, ease: "power2.out", immediateRender: false }, 0);
      pop("#bod", C.exhausted - 0.2);
      tl.to("#bod", { opacity: 0.45, duration: 0.3 }, C.brain - 0.1);
      tl.fromTo("#inv", { opacity: 0, y: -120 }, { opacity: 1, y: 0, duration: 0.4, ease: "back.out(1.5)", immediateRender: false }, C.meeting - 0.15);
      hide(["#clk", "#bod", "#inv", "#moon"], C.s02 - 0.15);
      // s02: gündem maddeleri
      pop("#agh", C.s02 - 0.05);
      pop("#ag0", C.y2019 - 0.3, { rotation: -2 }); pop("#ag1", C.list2 - 0.3, { rotation: 2 }); pop("#ag2", C.song - 0.2, { rotation: -2 });
      // s03: "düşünmeyi bırak" daha da gürültü yapar
      hide(["#agh"], C.s03 - 0.1);
      tl.to(".ag", { opacity: 0.25, duration: 0.3 }, C.s03 - 0.1);
      pop("#h3", C.stop - 0.25);
      tl.fromTo(".mi", { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.25, stagger: 0.07, ease: "back.out(2)", immediateRender: false }, C.only - 0.1);
      tl.to([".mi", ".ag"], { x: "+=10", duration: 0.05, yoyo: true, repeat: 7, ease: "none" }, C.louder);
      tl.to("#h3", { scale: 1.12, duration: 0.2, yoyo: true, repeat: 1 }, C.louder);
      // s04: savaşma; hepsi uzaklaşır
      hide(["#h3"], C.s04 - 0.1);
      tl.to([".mi", ".ag"], { opacity: 0, y: "+=160", duration: 0.9, stagger: 0.03, ease: "power2.in" }, C.s04 - 0.1);
      pop("#h4a", C.fight - 0.25);
      hide(["#h4a"], C.give - 0.2); pop("#h4b", C.give - 0.1);
      // s05: yavaş ışık
      hide(["#h4b"], C.s05 - 0.2);
      tl.fromTo("#lem", { opacity: 0 }, { opacity: 1, duration: 0.8, immediateRender: false }, C.light5 - 0.2);
      tl.fromTo("#orb", { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.6, immediateRender: false }, C.light5 - 0.3);
      orbRun("#orb", 540, 960, 420, C.light5 - 0.3, C.s06 + 0.2, 9);
      pop("#h5", C.follow5 - 0.2);
      tl.fromTo("#brth", { opacity: 0 }, { opacity: 1, duration: 0.6, immediateRender: false }, C.breathing - 0.3);
      hide(["#h5", "#brth", "#lem", "#orb"], C.s06 - 0.1);
      // s06: ekran sıcak ve loş; parlak ekran = hâlâ gündüz
      tl.fromTo(["#ph", "#phg"], { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.4, immediateRender: false }, C.s06 - 0.05);
      tl.to("#phw", { opacity: 1, duration: 0.6 }, C.warm6 - 0.1);
      tl.to("#phg", { background: "radial-gradient(circle, rgba(232,168,97,.30), transparent 65%)", duration: 0.6 }, C.warm6 - 0.1);
      pop("#h6a", C.warm6 - 0.1);
      tl.to(["#phw", "#phg"], { opacity: 0.45, duration: 0.6 }, C.dim - 0.1);
      pop("#h6b", C.dim - 0.15);
      tl.to("#phw", { opacity: 0, duration: 0.15 }, C.bright - 0.05);
      tl.to("#phg", { opacity: 1, background: "radial-gradient(circle, rgba(143,176,214,.45), transparent 65%)", duration: 0.15 }, C.bright - 0.05);
      pop("#h6c", C.bright - 0.2);
      tl.to("#phw", { opacity: 0.45, duration: 0.2 }, C.going + 0.05);
      tl.to("#phg", { opacity: 0.45, background: "radial-gradient(circle, rgba(232,168,97,.30), transparent 65%)", duration: 0.2 }, C.going + 0.05);
      hide(["#ph", "#phg", "#h6a", "#h6b", "#h6c"], C.s07 - 0.85);
      // s07-s08: gerçek ekran kaydı
      tl.fromTo("#appt", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.s07 - 0.5);
      tl.fromTo("#app", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false }, C.s07 - 0.75);
      tl.set("#ov2", { opacity: 1 }, C.s07 - 0.5);
      dot("#tp0", C.slow7 - 0.1);
      tl.to("#appt", { opacity: 0, duration: 0.2 }, C.s08 - 0.25);
      tl.fromTo("#appt2", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.s08 - 0.15);
      dot("#tp1", C.on8 - 0.1);
      tl.set(["#app", "#ov2"], { opacity: 0 }, C.s09 - 0.3); tl.to("#appt2", { opacity: 0, duration: 0.2 }, C.s09 - 0.3);
      // s09: hâlâ uyanık olan birine gönder; ışık arkada sakin dolaşır
      tl.set("#orb", { scale: 0.7 }, C.s09 - 0.3);
      tl.fromTo("#orb", { opacity: 0 }, { opacity: 0.35, duration: 0.6, immediateRender: false }, C.s09 - 0.3);
      orbRun("#orb", 540, 1300, 300, C.s09 - 0.3, C.end + 0.3, 9);
      tl.to("#moon", { opacity: 0.85, duration: 0.4 }, C.s09 - 0.3);
      pop("#qc", C.s09 - 0.25);
      pop("#q1", C.send - 0.1);
      tl.fromTo("#shr", { opacity: 0, scale: 0.5 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)", immediateRender: false }, C.awake - 0.1);
'''
out='/home/user/Vocabigo/stuckflow/v16/index.html'
page(vars_,fix,css,scene,js,'A focus tool. Not medical advice.',out)
h=open(out).read()
import re as _r
h=_r.sub(r'      #endcard \{.*?#endcard \.d \{[^\n]*\n', '''      #endcard { background: radial-gradient(ellipse at 50% 10%, #241c30 0, #0f0c14 62%); opacity: 0; color: var(--fg); }
      #endcard .mn { position: absolute; left: 812px; top: 150px; width: 110px; height: 110px; border-radius: 50%; box-shadow: -20px 9px 0 0 #e9dcc4; opacity: .8; }
      #endcard .lg { position: absolute; left: 445px; top: 300px; width: 190px; height: 190px; border-radius: 46px; background: url(assets/endcard/logo.png) center/cover; box-shadow: 0 0 80px rgba(232,168,97,.25), 0 20px 50px rgba(0,0,0,.5); }
      #endcard .w { position: absolute; left: 0; right: 0; top: 530px; text-align: center; font-size: 120px; font-weight: 800; letter-spacing: -0.05em; }
      #endcard .w b { color: var(--a1); font-weight: 800; }
      #endcard .tg { position: absolute; left: 60px; right: 60px; top: 760px; text-align: center; font-size: 104px; font-weight: 800; line-height: 1.02; letter-spacing: -0.04em; }
      #endcard .tg b { color: var(--a1); font-weight: 800; }
      #endcard svg.el { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }
      #endcard .eo { position: absolute; width: 120px; height: 120px; margin: -60px 0 0 -60px; border-radius: 50%; background: radial-gradient(circle, rgba(255,226,186,1) 0, rgba(232,168,97,.85) 20%, rgba(232,168,97,0) 70%); left: 790px; top: 1160px; }
      #endcard .badges { position: absolute; left: 0; right: 0; top: 1340px; display: flex; gap: 22px; justify-content: center; }
      #endcard .as { width: 440px; height: 146px; display: block; }
      #endcard .gp { width: 420px; height: 146px; border-radius: 18px; border: 3px solid #a6a6a6; background: #000 url(assets/endcard/googleplay.png) center/contain no-repeat; }
      #endcard .d { position: absolute; left: 80px; right: 80px; top: 1530px; text-align: center; font-size: 34px; font-weight: 600; color: var(--mute); }
''', h, count=1, flags=_r.S)
h=_r.sub(r'(<div id="endcard"[^>]*>).*?(<div class="badges">)', lambda m: m.group(1)+f'''
        <div class="mn"></div>
        <svg class="el" viewBox="0 0 1080 1920"><path d="{P2}" fill="none" stroke="rgba(232,168,97,.25)" stroke-width="3"/></svg>
        <div class="eo" id="eo"></div>
        <div class="lg"></div>
        <div class="w">Stuck<b>Flow</b></div>
        <div class="tg">Let your mind<br/><b>land.</b></div>
        '''+m.group(2), h, count=1, flags=_r.S)
h=_r.sub(r'      tl\.from\("#endcard \.lg".*?\n.*?\n.*?\n.*?#endcard \.f span.*?\n', '''      tl.from("#endcard .lg", { scale: 0.6, opacity: 0, duration: 0.5, ease: "back.out(1.6)" }, C.end + 0.05);
      tl.from("#endcard .w", { y: 40, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 0.15);
      tl.from("#endcard .tg", { y: 40, opacity: 0, duration: 0.45, ease: "power3.out" }, C.end + 0.4);
      tl.from(["#endcard .el", "#endcard .eo"], { opacity: 0, duration: 0.6 }, C.end + 0.3);
      orbRun("#eo", 540, 1160, 250, C.end, C.end + 6, 9);
''', h, count=1, flags=_r.S)
vids='''      <video id="vA" class="vid" src="assets/app/night.mp4" muted playsinline data-start="20" data-duration="5" data-media-start="1" data-track-index="3"></video>
      <video id="vB" class="vid" src="assets/app/night.mp4" muted playsinline data-start="25" data-duration="5" data-media-start="5" data-track-index="4"></video>
      <div id="ov2" class="clip" data-start="0" data-duration="36" data-track-index="6">
        <div class="tp" id="tp0" style="left:347px;top:1158px"></div>
        <div class="tp" id="tp1" style="left:631px;top:1147px"></div>
        <div id="appt2" class="ovx"><em>Warm light</em>: On</div>
      </div>
'''
h=h.replace('      <div id="endcard"',vids+'      <div id="endcard"',1)
h=h.replace('    </style>','''      .vid { position: absolute; left: 128px; top: 250px; width: 824px; height: 1300px; border-radius: 36px; border: 2px solid var(--frame); }
      #ov2 .tp { z-index: 2; }
      #appt2 { position: absolute; left: 70px; right: 70px; top: 140px; font-size: 76px; font-weight: 800; letter-spacing: -0.04em; color: var(--fg); }
      #appt2 em { font-style: normal; color: var(--a1); }
    </style>''',1)
open(out,'w').write(h)
