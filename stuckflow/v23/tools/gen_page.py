import sys, re as _r; sys.path.insert(0,'/tmp/claude-0/s/642683015047/scratchpad/gen'); from common import page
vars_='--bg: #12130c; --fg: #efe8d6; --a1: #d8d36a; --a2: #efe8d6; --card: #1c1d14; --line: #33342a; --mute: #a3a08e; --frame: rgba(239,232,214,.22);'
fix=[('#25374a','#2a2b20'),('#0a0e13','#0b0c07'),('var(--steel)','var(--a1)'),('var(--ice); color: #0e1318','var(--fg); color: #12130c'),('#8ea2b4','#a3a08e'),('rgba(6,9,13,.92)','rgba(18,19,12,.92)'),('#2a3947','#33342a')]
ROWS=[("Plan the week","#c9a3e6","PLAN"),("Sort the inbox","#8fc7e8","ADMIN"),("Color-code calendar","#e8a38f","PLAN"),("Rewrite the to-do list","#a3e0b0","PLAN"),("Write the proposal","#d8d36a","WORK"),("Tidy the notes app","#e8cf8f","ADMIN")]
rows=''.join(f'<div class="rw" id="rw{i}"><i></i><span>{t}</span><b class="tg" style="background:{c}">{k}</b></div>' for i,(t,c,k) in enumerate(ROWS))
more=''.join(f'<div class="rw mr" id="mr{i}"><i></i><span>{t}</span></div>' for i,t in enumerate(["Make a better template","Plan the plan","Sort by priority","Add sub-categories"]))
css='''      #h0 { left: 70px; right: 70px; top: 230px; font-size: 104px; font-weight: 800; line-height: 1; letter-spacing: -0.045em; }
      #h0 em, .big em { font-style: normal; color: var(--a1); }
      #clk { position: absolute; left: 70px; top: 470px; font-size: 54px; font-weight: 800; color: var(--mute); letter-spacing: -0.02em; }
      #pl { position: absolute; left: 130px; right: 130px; top: 580px; border-radius: 30px; background: var(--card); border: 2px solid var(--line); padding: 30px 30px 14px; }
      .rw { position: relative; height: 92px; display: flex; align-items: center; gap: 22px; padding: 0 20px; font-size: 42px; font-weight: 700; border-radius: 18px; margin-bottom: 12px; background: rgba(239,232,214,.04); white-space: nowrap; }
      .rw i { width: 36px; height: 36px; border-radius: 10px; border: 4px solid var(--mute); flex: none; }
      .rw .tg { margin-left: auto; padding: 6px 16px; border-radius: 12px; color: #12130c; font-size: 26px; font-weight: 800; letter-spacing: .08em; opacity: 0; }
      .rw:after { content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 10px; border-radius: 18px 0 0 18px; background: var(--c, transparent); }
      #dn { position: absolute; right: 150px; top: 470px; font-size: 54px; font-weight: 800; color: var(--fg); }
      #dn b { color: #e0907e; }
      .br { position: absolute; left: 150px; right: 150px; height: 120px; opacity: 0; }
      .br .k { font-size: 40px; font-weight: 800; color: var(--mute); margin-bottom: 14px; letter-spacing: .06em; }
      .br .t { height: 36px; border-radius: 18px; background: var(--line); overflow: hidden; }
      .br .f { height: 100%; width: 0%; border-radius: 18px; background: var(--a1); }
      #bp { top: 1260px; } #bd { top: 1400px; } #bd .f { background: #e0907e; }
      #day { position: absolute; left: 0; right: 0; top: 1180px; text-align: center; font-size: 46px; font-weight: 800; color: var(--mute); opacity: 0; }
      #h3 { top: 230px; font-size: 108px; line-height: 1.02; }
      #h4 { top: 230px; font-size: 96px; line-height: 1.02; }
      .pt { position: absolute; top: 620px; width: 400px; height: 360px; border-radius: 30px; background: var(--card); border: 2px solid var(--line); padding: 40px 36px; opacity: 0; }
      .pt .k { font-size: 52px; font-weight: 800; letter-spacing: -0.03em; margin-bottom: 30px; }
      .pt .l { font-size: 38px; font-weight: 700; color: var(--mute); margin-bottom: 14px; }
      .pt .l b { color: var(--a1); }
      #ptp { left: 120px; border-color: var(--a1); } #pts { left: 560px; }
      #pts .l b { color: #e0907e; }
      #gl { position: absolute; left: 130px; right: 130px; top: 1030px; }
      #gl .rw { opacity: 0; }
      #gl .rw:before { content: "+1"; position: absolute; right: 24px; font-size: 34px; font-weight: 800; color: var(--a1); }
      #h5 { top: 230px; font-size: 116px; }
      #wh { position: absolute; left: 70px; right: 70px; top: 400px; font-size: 52px; font-weight: 700; color: var(--mute); opacity: 0; }
      #wh b { color: var(--fg); }
      #appt { top: 120px; }
      #app { left: 224px; width: 632px; top: 230px; height: 1330px; }
      #app img { width: 632px; }
      #h8 { top: 230px; font-size: 104px; line-height: 1.02; }
      #tm { position: absolute; left: 130px; right: 130px; top: 560px; border-radius: 30px; background: var(--card); border: 2px solid var(--line); padding: 30px 30px 14px; opacity: 0; }
      #tm .hd { font-size: 34px; font-weight: 800; letter-spacing: .14em; color: var(--a1); margin: 4px 0 24px 10px; }
      #tm .rw .tg { opacity: 1; }
      #x4 span { position: relative; }
      #sk { position: absolute; left: 0; top: 50%; height: 6px; width: 0%; background: var(--a1); border-radius: 3px; }
      #fg { position: absolute; left: 283px; top: 1376px; width: 70px; height: 70px; margin: -35px 0 0 -35px; border-radius: 50%; background: rgba(255,255,255,.35); border: 4px solid #fff; box-shadow: 0 0 24px rgba(255,255,255,.6); opacity: 0; z-index: 3; }
'''
TM=''.join(f'<div class="rw" {"id=x4" if i==4 else ""} style="--c:{c}"><i></i><span>{t}{"<em id=sk></em>" if i==4 else ""}</span><b class="tg" style="background:{c}">{k}</b></div>' for i,(t,c,k) in enumerate(ROWS))
scene=f'''        <div class="abs" id="h0">Your list looks <em>perfect</em>.</div>
        <div id="clk">4:00 PM</div><div id="dn">Done: <b>0</b></div>
        <div id="pl">{rows}</div>
        <div class="br" id="bp"><div class="k">PLANNING</div><div class="t"><div class="f"></div></div></div>
        <div class="br" id="bd"><div class="k">DOING</div><div class="t"><div class="f"></div></div></div>
        <div id="day">The day is gone.</div>
        <div class="big abs" id="h3">Why is the list easier than <em>the work</em>?</div>
        <div class="big abs" id="h4">Planning feels like <em>finishing</em>.</div>
        <div class="pt" id="ptp"><div class="k">Planning</div><div class="l">Feels done: <b>yes</b></div><div class="l">Risk: <b>none</b></div></div>
        <div class="pt" id="pts"><div class="k">Starting</div><div class="l">Feels done: <b>no</b></div><div class="l">Risk: <b>real</b></div></div>
        <div id="gl">{more}</div>
        <div class="big abs" id="h5">Stop at <em>one</em>.</div>
        <div class="abs" id="wh">"If I only did one thing today, <b>which one?</b>"</div>
        <div id="appt" class="abs">Drag it <em>to the top.</em></div>
        <div id="app" class="abs"><img class="f" src="assets/app/a0.jpg" alt="" /></div>
        <div class="big abs" id="h8">Tomorrow, <em>4 PM</em>.</div>
        <div id="tm"><div class="hd">TOMORROW · 4:00 PM</div>{TM}</div>
'''
js='''      tl.set([".big", ".br", "#day", ".pt", "#gl .rw", "#wh", "#appt", "#app", "#tm", "#fg", "#ov2", ".ovx"], { opacity: 0 }, 0);
      // s01: başlık, saat, kusursuz liste ilk karede hazır
      tl.fromTo("#dn b", { scale: 1 }, { scale: 1.3, duration: 0.2, yoyo: true, repeat: 1, display: "inline-block" }, C.done1);
      // s02: renkler, kategoriler, düzen; planlama çubuğu dolar, yapma çubuğu boş
      const CL = ["#c9a3e6", "#8fc7e8", "#e8a38f", "#a3e0b0", "#d8d36a", "#e8cf8f"];
      CL.forEach((c, i) => tl.set("#rw" + i, { "--c": c }, C.colors + i * 0.08));
      tl.to("#pl .tg", { opacity: 1, duration: 0.2, stagger: 0.08 }, C.categories);
      tl.to("#rw4", { y: -104 * 2, duration: 0.4, ease: "power2.inOut" }, C.neat);
      tl.to(["#rw2", "#rw3"], { y: 104, duration: 0.4, ease: "power2.inOut" }, C.neat);
      tl.to("#pl", { scale: 0.8, transformOrigin: "50% 0%", duration: 0.4 }, C.planning2 - 0.4);
      tl.fromTo(["#bp", "#bd"], { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.planning2 - 0.2);
      tl.to("#bp .f", { width: "100%", duration: 1.0, ease: "power2.out" }, C.planning2);
      tl.to("#bd .f", { width: "3%", duration: 0.4 }, C.progress);
      tl.set("#clk", { textContent: "6:00 PM" }, C.gone - 0.1);
      tl.fromTo("#day", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.gone);
      // s03
      hide(["#h0", "#clk", "#dn", "#pl", ".br", "#day"], C.s03 - 0.15);
      pop("#h3", C.s03 + 0.05);
      // s04: planlama bitmiş gibi hissettirir, başlamak risklidir; liste büyür
      hide(["#h3"], C.s04 - 0.15);
      pop("#h4", C.s04 + 0.05);
      tl.fromTo("#ptp", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.finishing - 0.2);
      tl.fromTo("#pts", { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.risk - 0.2);
      tl.fromTo("#gl .rw", { opacity: 0, x: -30 }, { opacity: 1, x: 0, duration: 0.25, stagger: 0.35, immediateRender: false }, C.every4);
      tl.to("#gl", { y: 60, duration: 1.0, ease: "power1.in" }, C.grows - 0.3);
      // s05: birde dur; tek iş en üste çıkar, gerisi söner
      hide(["#h4", ".pt", "#gl"], C.s05 - 0.15);
      pop("#h5", C.s05 + 0.05);
      tl.set("#pl", { y: 120, scale: 1 }, C.s05 - 0.15);
      tl.set(["#rw2", "#rw3", "#rw4"], { y: 0 }, C.s05 - 0.15);
      tl.fromTo("#pl", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.s05 + 0.1);
      tl.fromTo("#wh", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.s05 + 1.2);
      tl.to(["#rw0", "#rw1", "#rw2", "#rw3", "#rw5"], { opacity: 0.25, duration: 0.4 }, C.which5 - 0.1);
      tl.to("#rw4", { y: -104 * 4, boxShadow: "0 0 0 4px #d8d36a, 0 0 40px rgba(216,211,106,.4)", duration: 0.55, ease: "power3.inOut" }, C.top5 - 0.35);
      tl.to(["#rw0", "#rw1", "#rw2", "#rw3"], { y: 104, duration: 0.55, ease: "power3.inOut" }, C.top5 - 0.35);
      tl.to(["#rw0", "#rw1", "#rw2", "#rw3", "#rw5"], { opacity: 0.08, duration: 0.4 }, C.leave5);
      hide(["#h5", "#pl", "#wh"], C.s06 - 0.85);
      // s06-s07: gerçek ekran kaydı; sürükleme parmağı
      const vt = (id, src) => { const v = document.getElementById(id); return +v.dataset.start + (src + 3 - +v.dataset.mediaStart); };
      tl.fromTo("#appt", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.s06 - 0.5);
      tl.fromTo("#app", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false }, C.s06 - 0.75);
      tl.set("#ov2", { opacity: 1 }, C.s06 - 0.5);
      tl.set("#fg", { opacity: 1, scale: 0.6 }, vt("vA", 1.415) - 0.05);
      tl.to("#fg", { scale: 1, duration: 0.25 }, vt("vA", 1.415));
      tl.to("#fg", { y: -705, duration: vt("vA", 3.948) - vt("vA", 2.103), ease: "none" }, vt("vA", 2.103));
      tl.to("#fg", { opacity: 0, duration: 0.2 }, vt("vA", 3.948));
      dot("#tsn", vt("vA", 6.375) - 0.1);
      tl.to("#appt", { opacity: 0, duration: 0.2 }, C.s07 - 0.2);
      tl.fromTo("#appt2", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.s07 - 0.05);
      tl.set(["#app", "#ov2"], { opacity: 0 }, C.s08 - 0.25); tl.to("#appt2", { opacity: 0, duration: 0.2 }, C.s08 - 0.25);
      // s08: yarın 16:00, aynı liste, bir satırın üstü çizili
      pop("#h8", C.s08 - 0.15);
      tl.fromTo("#tm", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.4, immediateRender: false }, C.s08 + 0.4);
      tl.to("#sk", { width: "100%", duration: 0.45, ease: "power2.inOut" }, C.crossed8 - 0.05);
      tl.to("#x4 i", { backgroundColor: "#d8d36a", borderColor: "#d8d36a", duration: 0.2 }, C.crossed8 + 0.3);
      tl.to("#tm .rw:not(#x4)", { opacity: 0.4, duration: 0.4 }, C.diff8 - 0.3);
'''
out='/home/user/Vocabigo/stuckflow/v23/index.html'
page(vars_,fix,css,scene,js,'A focus tool. Not medical advice.',out)
h=open(out).read()
h=_r.sub(r'      #endcard \{.*?#endcard \.d \{[^\n]*\n', '''      #endcard { background: radial-gradient(ellipse at 50% 30%, #1f2114 0%, #12130c 64%); opacity: 0; color: var(--fg); }
      #endcard .st { position: absolute; left: 290px; right: 290px; top: 380px; height: 300px; }
      #endcard .ln { position: absolute; left: 0; right: 0; height: 26px; border-radius: 13px; background: #33342a; }
      #endcard .ln.on { background: #d8d36a; }
      #endcard .tg { position: absolute; left: 0; right: 0; top: 740px; text-align: center; font-size: 116px; font-weight: 800; line-height: 1.02; letter-spacing: -0.05em; }
      #endcard .tg b { color: #d8d36a; font-weight: 800; }
      #endcard .hdr { position: absolute; left: 0; right: 0; top: 1030px; display: flex; align-items: center; justify-content: center; gap: 22px; }
      #endcard .lg { width: 90px; height: 90px; border-radius: 22px; background: url(assets/endcard/logo.png) center/cover; box-shadow: 0 10px 28px rgba(0,0,0,.45); }
      #endcard .w { font-size: 66px; font-weight: 800; letter-spacing: -0.05em; }
      #endcard .w b { color: var(--a1); font-weight: 800; }
      #endcard .badges { position: absolute; left: 0; right: 0; top: 1220px; display: flex; gap: 22px; justify-content: center; }
      #endcard .as { width: 440px; height: 146px; display: block; }
      #endcard .gp { width: 420px; height: 146px; border-radius: 18px; border: 3px solid #a6a6a6; background: #000 url(assets/endcard/googleplay.png) center/contain no-repeat; }
      #endcard .d { position: absolute; left: 80px; right: 80px; top: 1410px; text-align: center; font-size: 34px; font-weight: 600; color: var(--mute); }
''', h, count=1, flags=_r.S)
LN=''.join(f'<div class="ln{" on" if i==2 else ""}" id="el{i}" style="top:{i*46}px"></div>' for i in range(6))
h=_r.sub(r'(<div id="endcard"[^>]*>).*?(<div class="badges">)', lambda m: m.group(1)+f'''
        <div class="st">{LN}</div>
        <div class="tg">Less list.<br/><b>More done.</b></div>
        <div class="hdr"><div class="lg"></div><div class="w">Stuck<b>Flow</b></div></div>
        '''+m.group(2), h, count=1, flags=_r.S)
h=_r.sub(r'      tl\.from\("#endcard \.lg".*?\n.*?\n.*?\n.*?#endcard \.f span.*?\n', '''      tl.from("#endcard .ln", { scaleX: 0, transformOrigin: "0% 50%", duration: 0.3, stagger: 0.05 }, C.end + 0.05);
      [0, 1, 3, 4, 5].forEach(i => tl.to("#el" + i, { y: 92 - i * 46, opacity: 0, duration: 0.5, ease: "power3.in" }, C.end + 0.55));
      tl.to("#el2", { scaleX: 0.5, duration: 0.4, ease: "power2.inOut" }, C.end + 1.0);
      tl.from("#endcard .tg", { y: 30, opacity: 0, duration: 0.45, ease: "power3.out" }, C.end + 0.25);
      tl.from("#endcard .hdr", { y: 20, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 0.6);
''', h, count=1, flags=_r.S)
vids='''      <video id="vA" class="vid" src="assets/app/today.mp4" muted playsinline data-start="20" data-duration="5" data-media-start="1" data-track-index="3"></video>
      <div id="ov2" class="clip" data-start="0" data-duration="36" data-track-index="6">
        <div id="fg"></div>
        <div class="tp" id="tsn" style="left:403px;top:829px"></div>
        <div id="appt2" class="ovx">The rest <em>can wait.</em></div>
      </div>
'''
h=h.replace('      <div id="endcard"',vids+'      <div id="endcard"',1)
h=h.replace('    </style>','''      .vid { position: absolute; left: 224px; top: 230px; width: 632px; height: 1330px; border-radius: 36px; border: 2px solid var(--frame); }
      #ov2 .tp { z-index: 2; }
      #appt2 { position: absolute; left: 70px; right: 70px; top: 120px; font-size: 76px; font-weight: 800; letter-spacing: -0.04em; color: var(--fg); }
      #appt2 em { font-style: normal; color: var(--a1); }
    </style>''',1)
open(out,'w').write(h)
assert 'More done' in h and 'C.end + 0.6' in h, 'endcard regex'
