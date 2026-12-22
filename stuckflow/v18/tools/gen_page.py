import sys; sys.path.insert(0,'/tmp/claude-0/s/642683015047/scratchpad/gen'); from common import page
vars_='--bg: #0e1412; --fg: #efeadf; --a1: #d9b26a; --a2: #9fd0e0; --card: #17201d; --line: #27332f; --mute: #9aa8a2; --frame: rgba(239,234,223,.22);'
fix=[('#25374a','#1d2a25'),('#0a0e13','#0b100e'),('var(--steel)','var(--a1)'),('var(--ice); color: #0e1318','var(--fg); color: #0e1412'),('#8ea2b4','#9aa8a2'),('rgba(6,9,13,.92)','rgba(12,17,15,.92)'),('#2a3947','#27332f')]
days=''.join(f'<span class="dy" id="dy{i}">saved {i} day{"s" if i>1 else ""} ago</span>' for i in range(1,7))
TASKS=["Find the details","Pick the tone","Guess their reaction","Write the words","Press send"]
cards=''.join(f'<div class="hc" id="hc{i}" style="top:{790+i*142}px"><b>{i+1}</b>{t}</div>' for i,t in enumerate(TASKS))
TYPE="Hi, quick quesiton about the heating".split(' ')
typed=''.join(f'<span class="tw" id="tw{i}">{w}</span> ' for i,w in enumerate(TYPE))
DEC=[("Tea or coffee?",110,560,-3),("Reply now?",600,620,3),("Which shirt?",160,760,2),("This or that?",590,820,-2),("Now or later?",240,960,-1)]
dchips=''.join(f'<div class="tc" id="tc{i}" style="left:{x}px;top:{y}px;transform:rotate({r}deg)">{t}</div>' for i,(t,x,y,r) in enumerate(DEC))
css='''      #dr { position: absolute; left: 90px; right: 90px; top: 600px; height: 330px; border-radius: 34px; background: var(--card); border: 2px solid var(--line); box-shadow: 0 30px 80px rgba(0,0,0,.45); padding: 40px 48px; overflow: hidden; transform-origin: 50% 0; }
      #dr .tg { display: inline-block; padding: 8px 22px; border-radius: 14px; background: rgba(217,178,106,.16); color: var(--a1); font-size: 34px; font-weight: 800; letter-spacing: .02em; }
      #dr .dys { position: absolute; right: 48px; top: 48px; width: 360px; height: 44px; }
      .dy { position: absolute; right: 0; top: 0; font-size: 34px; font-weight: 700; color: var(--mute); white-space: nowrap; opacity: 0; }
      #dy1 { opacity: 1; }
      #dr .to { margin-top: 30px; font-size: 38px; font-weight: 600; color: var(--mute); }
      #dr .sj { margin-top: 10px; font-size: 54px; font-weight: 800; letter-spacing: -0.03em; line-height: 1.1; }
      #dr .bd { margin-top: 26px; opacity: 0; }
      #dr .bd i { display: block; height: 22px; border-radius: 11px; background: #2b3833; margin-bottom: 18px; }
      #scan { position: absolute; left: 0; right: 0; height: 60px; top: 330px; background: linear-gradient(180deg, rgba(159,208,224,0), rgba(159,208,224,.16), rgba(159,208,224,0)); opacity: 0; }
      #h1 { top: 250px; font-size: 124px; }
      #tm { position: absolute; left: 90px; top: 360px; padding: 18px 34px; border-radius: 22px; background: var(--card); border: 2px solid var(--a1); font-size: 52px; font-weight: 800; color: var(--a1); opacity: 0; }
      #oc { left: 0; right: 0; top: 1150px; text-align: center; font-size: 56px; font-weight: 700; color: var(--mute); opacity: 0; }
      #oc b { color: var(--fg); }
      #h3 { top: 1080px; font-size: 112px; text-align: center; line-height: 1.04; }
      #h4 { top: 220px; font-size: 104px; }
      #sea { position: absolute; left: 0; right: 0; top: 720px; height: 840px; background: linear-gradient(180deg, rgba(40,74,86,.55), rgba(14,20,18,0)); border-top: 3px solid rgba(159,208,224,.55); opacity: 0; }
      #ice { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0; }
      #tip { position: absolute; left: 430px; top: 540px; width: 220px; height: 160px; opacity: 0; }
      #tipl { left: 0; right: 0; top: 470px; text-align: center; font-size: 40px; font-weight: 800; color: var(--a1); opacity: 0; }
      .hc { position: absolute; left: 150px; right: 150px; height: 118px; border-radius: 24px; border: 3px dashed #3b5058; background: rgba(23,32,29,.7); display: flex; align-items: center; gap: 28px; padding: 0 36px; font-size: 50px; font-weight: 800; color: #6f8580; opacity: 0; }
      .hc b { width: 62px; height: 62px; border-radius: 50%; background: #24312d; color: var(--mute); font-size: 34px; display: flex; align-items: center; justify-content: center; flex: none; }
      #fz { top: 230px; font-size: 140px; text-align: center; }
      #fz u { color: var(--a2); }
      #h5 { top: 220px; font-size: 112px; }
      #cp { position: absolute; left: 90px; right: 90px; top: 470px; height: 560px; border-radius: 34px; background: var(--card); border: 2px solid var(--line); padding: 40px 48px; opacity: 0; }
      #cp .r { font-size: 38px; font-weight: 600; color: var(--mute); padding-bottom: 20px; border-bottom: 2px solid var(--line); margin-bottom: 20px; }
      #cp .r b { color: var(--fg); font-weight: 700; }
      #cp .tx { font-size: 56px; font-weight: 700; line-height: 1.35; }
      .tw { opacity: 0; }
      #tw2 { text-decoration: underline wavy #e2766a; text-decoration-thickness: 3px; text-underline-offset: 10px; text-decoration-color: rgba(226,118,106,0); }
      #cur { display: inline-block; width: 5px; height: 62px; background: var(--a1); vertical-align: -10px; opacity: 0; }
      #ug { top: 1150px; font-size: 120px; text-align: center; }
      #ugs { left: 0; right: 0; top: 1290px; text-align: center; font-size: 50px; font-weight: 700; color: var(--mute); opacity: 0; }
      #appt { top: 140px; }
      #app { left: 209px; width: 662px; top: 250px; height: 1300px; }
      #app img { width: 662px; }
      .tc { position: absolute; padding: 18px 32px; border-radius: 22px; background: #1d2824; border: 2px solid #33433e; font-size: 46px; font-weight: 700; white-space: nowrap; opacity: 0; }
      #bat { position: absolute; left: 400px; top: 1130px; width: 280px; height: 130px; border-radius: 26px; border: 6px solid var(--fg); opacity: 0; padding: 12px; }
      #bat::after { content: ""; position: absolute; right: -26px; top: 36px; width: 16px; height: 46px; border-radius: 0 8px 8px 0; background: var(--fg); }
      #batf { height: 100%; width: 92%; border-radius: 14px; background: var(--a1); }
      #rs { top: 250px; font-size: 112px; text-align: center; }
      #nx { position: absolute; left: 110px; right: 110px; top: 560px; border-radius: 40px; background: var(--card); border: 3px solid var(--a1); padding: 54px 56px; opacity: 0; }
      #nx .k { font-size: 40px; font-weight: 800; letter-spacing: .12em; color: var(--a1); }
      #nx .t { margin-top: 18px; font-size: 76px; font-weight: 800; line-height: 1.06; letter-spacing: -0.035em; }
      #nx .p { margin-top: 30px; font-size: 44px; font-weight: 700; color: var(--mute); }
      #fl { position: absolute; left: 330px; top: 1140px; width: 420px; height: 140px; border-radius: 70px; background: var(--a1); color: #0e1412; font-size: 64px; font-weight: 800; display: flex; align-items: center; justify-content: center; gap: 18px; opacity: 0; }
      #flr { position: absolute; left: 330px; top: 1140px; width: 420px; height: 140px; border-radius: 70px; border: 4px solid var(--a1); opacity: 0; }
'''
ICE='M300,720 L780,720 L900,980 L860,1300 L720,1530 L360,1530 L190,1290 L170,980 Z'
scene=f'''        <div class="big abs" id="h1"><em>6 days</em> in drafts.</div>
        <div id="tm">⏱ 2-minute job</div>
        <div id="sea"></div>
        <svg id="ice" viewBox="0 0 1080 1920"><path d="{ICE}" fill="rgba(159,208,224,.08)" stroke="rgba(159,208,224,.35)" stroke-width="3"/></svg>
        <svg id="tip" viewBox="0 0 220 160" fill="none" stroke="#d9b26a" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"><rect x="14" y="14" width="192" height="132" rx="16" fill="#17201d"/><path d="M18 22 L110 92 L202 22"/></svg>
        <div class="abs" id="tipl">1 email</div>
        {cards}
        <div id="dr"><span class="tg">Drafts</span><div class="dys">{days}</div><div class="to">To: Landlord</div><div class="sj">Quick question about the heating</div><div class="bd"><i style="width:92%"></i><i style="width:78%"></i><i style="width:85%"></i></div><div id="scan"></div></div>
        <div class="abs" id="oc">Opened again. <b>Closed again.</b></div>
        <div class="big abs" id="h3">Why does one email feel <em>impossible</em>?</div>
        <div class="big abs" id="h4">It's not <em>one</em> task.</div>
        <div class="big abs" id="fz"><u>Frozen.</u></div>
        <div class="big abs" id="h5">Shrink it.</div>
        <div id="cp"><div class="r">To: <b>Landlord</b></div><div class="r">Subject: <b>Quick question about the heating</b></div><div class="tx">{typed}<span id="cur"></span></div></div>
        <div class="big abs" id="ug"><em>Ugly is fine.</em></div>
        <div class="abs" id="ugs">Just the first line.</div>
        <div id="appt" class="abs">Tell it what's <em>going on</em>.</div>
        <div id="app" class="abs"><img class="f" src="assets/app/a0.jpg" alt="" /></div>
        {dchips}
        <div id="bat"><div id="batf"></div></div>
        <div class="big abs" id="rs">There's a <em>reason</em>.</div>
        <div id="nx"><div class="k">NEXT VIDEO</div><div class="t">Why tiny decisions <em style="font-style:normal;color:var(--a1)">wear you out</em></div><div class="p">Part 2 →</div></div>
        <div id="flr"></div>
        <div id="fl">+ Follow</div>
'''
js='''      tl.set([".big", "#tm", "#sea", "#ice", "#tip", "#tipl", ".hc", "#oc", "#cp", "#ugs", "#appt", "#app", ".tc", "#bat", "#nx", "#fl", "#flr", "#ov2", ".ovx"], { opacity: 0 }, 0);
      // s01: altı gündür taslakta bekleyen e-posta (kart ilk karede hazır)
      tl.fromTo("#dr", { scale: 0.96 }, { scale: 1, duration: 0.6, ease: "power2.out", immediateRender: false }, 0);
      [2, 3, 4, 5, 6].forEach((d, i) => { const t = 0.5 + i * ((C.six - 0.6) / 5); tl.set("#dy" + (d - 1), { opacity: 0 }, t); tl.set("#dy" + d, { opacity: 1 }, t); });
      tl.to("#dy6", { color: "#d9b26a", duration: 0.2 }, C.six);
      pop("#h1", C.six - 0.25);
      // s02: iki dakikalık iş; aç, oku, kapat
      tl.to("#h1", { opacity: 0, duration: 0.2 }, C.s02 - 0.1);
      pop("#tm", C.two - 0.15, { x: -40, y: 0 });
      tl.to("#dr", { height: 560, duration: 0.35, ease: "power2.out" }, C.open2 - 0.1);
      tl.to("#dr .bd", { opacity: 1, duration: 0.3 }, C.open2);
      tl.set("#scan", { opacity: 1 }, C.read2 - 0.1);
      tl.fromTo("#scan", { y: 0 }, { y: 140, duration: 0.6, ease: "none", immediateRender: false }, C.read2 - 0.1);
      tl.set("#scan", { opacity: 0 }, C.read2 + 0.5);
      tl.to("#dr .bd", { opacity: 0, duration: 0.2 }, C.close2 - 0.05);
      tl.to("#dr", { height: 330, duration: 0.3, ease: "power2.in" }, C.close2 - 0.05);
      tl.fromTo("#oc", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.close2 + 0.2);
      // s03: neden imkânsız geliyor?
      hide(["#tm", "#oc"], C.s03 - 0.15);
      tl.to("#dr", { y: -330, scale: 0.86, duration: 0.5, ease: "power2.inOut" }, C.s03 - 0.1);
      pop("#h3", C.why3 - 0.1);
      // s04: buzdağı; tek iş değil, beş gizli iş
      hide(["#h3", "#dr"], C.s04 - 0.1);
      pop("#h4", C.s04 + 0.05);
      tl.fromTo("#tip", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.35, ease: "back.out(2)", immediateRender: false }, C.s04 + 0.1);
      tl.fromTo("#tipl", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.isnt);
      tl.fromTo(["#sea", "#ice"], { opacity: 0 }, { opacity: 1, duration: 0.5, immediateRender: false }, C.five4 - 0.25);
      tl.fromTo(".hc", { opacity: 0, y: 50 }, { opacity: 1, y: 0, duration: 0.35, stagger: 0.08, ease: "power2.out", immediateRender: false }, C.five4 - 0.1);
      [["#hc0", C.find], ["#hc1", C.pick], ["#hc2", C.guess]].forEach(([s, t]) => {
        tl.to(s, { borderStyle: "solid", borderColor: "#d9b26a", color: "#efeadf", background: "rgba(217,178,106,.10)", duration: 0.2 }, t - 0.08);
        tl.to(s + " b", { background: "#d9b26a", color: "#0e1412", duration: 0.2 }, t - 0.08);
      });
      // s05: beş işi birden görüp donar; küçült; sadece ilk satır
      tl.to(".hc", { borderStyle: "solid", borderColor: "#d9b26a", color: "#efeadf", duration: 0.15 }, C.all5);
      tl.to(".hc", { y: (i) => -i * 10, duration: 0.25, ease: "power2.in" }, C.all5 + 0.1);
      hide(["#h4", "#tip", "#tipl"], C.freezes - 0.4);
      tl.to(".hc", { borderColor: "#9fd0e0", color: "#cfe9f1", background: "rgba(159,208,224,.14)", duration: 0.2 }, C.freezes - 0.05);
      tl.to(".hc", { x: 6, duration: 0.04, yoyo: true, repeat: 3 }, C.freezes);
      pop("#fz", C.freezes - 0.15);
      hide([".hc", "#sea", "#ice", "#fz"], C.shrink - 0.35);
      pop("#h5", C.shrink - 0.15);
      tl.fromTo("#cp", { opacity: 0, scale: 0.92 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.6)", immediateRender: false }, C.shrink + 0.1);
      tl.set("#cur", { opacity: 1 }, C.shrink + 0.3);
      for (let i = 0; i < 6; i++) tl.set("#tw" + i, { opacity: 1 }, C.first + i * 0.12);
      tl.to("#cur", { opacity: 0, duration: 0.05, yoyo: true, repeat: 7, repeatDelay: 0.25 }, C.first + 0.8);
      tl.to("#tw2", { textDecorationColor: "rgba(226,118,106,1)", duration: 0.2 }, C.ugly - 0.2);
      pop("#ug", C.ugly - 0.15);
      tl.fromTo("#ugs", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.ugly + 0.25);
      hide(["#h5", "#cp", "#ug", "#ugs", "#cur"], C.s06 - 0.85);
      // s06-s07: gerçek ekran kaydı (dokunuş anları video özniteliklerinden hesaplanır)
      const vt = (id, src) => { const v = document.getElementById(id); return +v.dataset.start + (src + 3 - +v.dataset.mediaStart); };
      tl.fromTo("#appt", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.s06 - 0.5);
      tl.fromTo("#app", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false }, C.s06 - 0.75);
      tl.set("#ov2", { opacity: 1 }, C.s06 - 0.5);
      dot("#tq", vt("vA", 1.295) - 0.1); dot("#tpc", vt("vA", 3.138) - 0.1); dot("#tw", vt("vA", 3.993) - 0.1);
      dot("#ty1", vt("vA", 4.71) - 0.1); dot("#ty2", vt("vA", 5.36) - 0.1); dot("#tst", vt("vA", 6.624) - 0.1);
      tl.to("#appt", { opacity: 0, duration: 0.2 }, C.s07 - 0.2);
      tl.fromTo("#appt2", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.s07 - 0.05);
      tl.set(["#app", "#ov2"], { opacity: 0 }, C.s08 - 0.25); tl.to("#appt2", { opacity: 0, duration: 0.2 }, C.s08 - 0.25);
      // s08: yeniden kanca; küçük kararlar da yorar, sonraki videoda
      tl.fromTo(".tc", { opacity: 0, scale: 0.5 }, { opacity: 1, scale: 1, duration: 0.3, stagger: 0.1, ease: "back.out(2)", immediateRender: false }, C.tiny - 0.2);
      tl.fromTo("#bat", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.tiny);
      tl.to("#batf", { width: "12%", background: "#e2766a", duration: 1.2, ease: "power2.in" }, C.wear - 0.1);
      pop("#rs", C.reason - 0.3);
      hide([".tc", "#bat", "#rs"], C.next8 - 0.45);
      tl.fromTo("#nx", { opacity: 0, y: 80 }, { opacity: 1, y: 0, duration: 0.45, ease: "back.out(1.4)", immediateRender: false }, C.next8 - 0.35);
      tl.fromTo("#fl", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)", immediateRender: false }, C.follow - 0.15);
      tl.fromTo("#flr", { opacity: 0.8, scale: 1 }, { opacity: 0, scale: 1.35, duration: 0.7, ease: "power2.out", immediateRender: false }, C.follow + 0.25);
'''
out='/home/user/Vocabigo/stuckflow/v18/index.html'
page(vars_,fix,css,scene,js,'A focus tool. Not medical advice.',out)
h=open(out).read()
import re as _r
h=_r.sub(r'      #endcard \{.*?#endcard \.d \{[^\n]*\n', '''      #endcard { background: linear-gradient(165deg, #0e1412 0%, #132019 60%, #1c2a22 100%); opacity: 0; color: var(--fg); }
      #endcard .lg { position: absolute; left: 90px; top: 250px; width: 120px; height: 120px; border-radius: 30px; background: url(assets/endcard/logo.png) center/cover; box-shadow: 0 14px 36px rgba(0,0,0,.45); }
      #endcard .w { position: absolute; left: 236px; top: 268px; font-size: 80px; font-weight: 800; letter-spacing: -0.05em; }
      #endcard .w b { color: var(--a1); font-weight: 800; }
      #endcard .tg { position: absolute; left: 90px; right: 60px; top: 470px; font-size: 132px; font-weight: 800; line-height: 1; letter-spacing: -0.05em; }
      #endcard .tg b { color: var(--a1); font-weight: 800; }
      #endcard .pl { position: absolute; left: 0; top: 760px; width: 1080px; height: 420px; }
      #endcard .badges { position: absolute; left: 0; right: 0; top: 1230px; display: flex; gap: 22px; justify-content: center; }
      #endcard .as { width: 440px; height: 146px; display: block; }
      #endcard .gp { width: 420px; height: 146px; border-radius: 18px; border: 3px solid #a6a6a6; background: #000 url(assets/endcard/googleplay.png) center/contain no-repeat; }
      #endcard .d { position: absolute; left: 80px; right: 80px; top: 1420px; text-align: center; font-size: 34px; font-weight: 600; color: var(--mute); }
''', h, count=1, flags=_r.S)
h=_r.sub(r'(<div id="endcard"[^>]*>).*?(<div class="badges">)', lambda m: m.group(1)+'''
        <div class="lg"></div>
        <div class="w">Stuck<b>Flow</b></div>
        <div class="tg">One line,<br/><b>then send.</b></div>
        <svg class="pl" viewBox="0 0 1080 420" fill="none"><path id="plp" d="M90,360 C300,380 420,250 560,240 C700,230 760,330 880,150" stroke="#d9b26a" stroke-width="5" stroke-dasharray="14 16" stroke-linecap="round"/><g transform="translate(880,150) rotate(-40)"><g id="plg"><path d="M-40,-30 L50,0 L-40,30 L-22,0 Z" fill="#d9b26a"/><path d="M-22,0 L50,0" stroke="#0e1412" stroke-width="4"/></g></g></svg>
        '''+m.group(2), h, count=1, flags=_r.S)
h=_r.sub(r'      tl\\.from\\("#endcard \\.lg".*?\\n.*?\\n.*?\\n.*?#endcard \\.f span.*?\\n'.replace('\\\\','\\'), '''      tl.from("#endcard .lg", { x: -30, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 0.05);
      tl.from("#endcard .w", { x: -20, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 0.12);
      tl.from("#endcard .tg", { y: 30, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 0.3);
      tl.fromTo("#plp", { strokeDashoffset: 1200, opacity: 0 }, { strokeDashoffset: 0, opacity: 1, duration: 1.3, ease: "power2.out", immediateRender: false }, C.end + 0.35);
      tl.fromTo("#plg", { opacity: 0, x: -70 }, { opacity: 1, x: 0, duration: 0.6, ease: "power2.out", immediateRender: false }, C.end + 1.0);
''', h, count=1, flags=_r.S)
vids='''      <video id="vA" class="vid" src="assets/app/email.mp4" muted playsinline data-start="20" data-duration="5" data-media-start="1" data-track-index="3"></video>
      <div id="ov2" class="clip" data-start="0" data-duration="36" data-track-index="6">
        <div class="tp" id="tq" style="left:695px;top:523px"></div>
        <div class="tp" id="tpc" style="left:540px;top:861px"></div>
        <div class="tp" id="tw" style="left:540px;top:694px"></div>
        <div class="tp" id="ty1" style="left:540px;top:546px"></div>
        <div class="tp" id="ty2" style="left:540px;top:546px"></div>
        <div class="tp" id="tst" style="left:540px;top:799px"></div>
        <div id="vfd" style="position:absolute;left:210px;top:1468px;width:660px;height:80px;border-radius:0 0 34px 34px;background:linear-gradient(180deg,rgba(9,20,21,0),#091415 75%)"></div>
        <div id="appt2" class="ovx">It cuts the email <em>small</em>.</div>
      </div>
'''
h=h.replace('      <div id="endcard"',vids+'      <div id="endcard"',1)
h=h.replace('    </style>','''      .vid { position: absolute; left: 209px; top: 250px; width: 662px; height: 1300px; border-radius: 36px; border: 2px solid var(--frame); }
      #ov2 .tp { z-index: 2; }
      #appt2 { position: absolute; left: 70px; right: 70px; top: 140px; font-size: 76px; font-weight: 800; letter-spacing: -0.04em; color: var(--fg); }
      #appt2 em { font-style: normal; color: var(--a1); }
    </style>''',1)
open(out,'w').write(h)
assert 'plp' in h and 'C.end + 1.0' in h and 'One line' in h, 'endcard regex'
