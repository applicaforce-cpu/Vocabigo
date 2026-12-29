import sys, re as _r, json as _j; sys.path.insert(0,'/tmp/claude-0/s/642683015047/scratchpad/gen'); from common import page
# Seri 3 sabit palet: obsidyen, cam kart, teal, şeftali-amber, kırık beyaz; yazı tipi Inter
vars_='--bg: #0B1012; --fg: #DCE6E4; --a1: #2DD4BF; --a2: #F4A261; --card: #131C1E; --line: rgba(255,255,255,0.08); --mute: #8A9A98; --frame: rgba(255,255,255,0.10);'
fix=[('#25374a','rgba(255,255,255,0.08)'),('#0a0e13','#070b0c'),('var(--steel)','var(--a1)'),('var(--ice); color: #0e1318','var(--fg); color: #0B1012'),('#8ea2b4','#8A9A98'),('rgba(6,9,13,.92)','rgba(11,16,18,.92)'),('#2a3947','rgba(255,255,255,0.08)')]
css='''      #root { background: radial-gradient(ellipse at 50% 40%, rgba(45,212,191,.06) 0%, rgba(45,212,191,0) 60%), #0B1012; }
      .ey { position: absolute; left: 80px; top: 170px; font-size: 30px; font-weight: 600; letter-spacing: .32em; color: var(--a1); opacity: 0; }
      .hd { position: absolute; left: 80px; right: 80px; top: 230px; font-size: 84px; font-weight: 700; line-height: 1.06; letter-spacing: -0.035em; color: var(--fg); opacity: 0; }
      .hd em { font-style: normal; color: var(--a2); }
      .hd i { font-style: normal; color: var(--a1); }
      .gc { position: absolute; background: var(--card); border: 1px solid var(--line); border-radius: 28px; box-shadow: 0 30px 80px rgba(0,0,0,.45); }
      #task { left: 290px; top: 760px; width: 500px; height: 300px; display: flex; align-items: center; justify-content: center; font-size: 92px; font-weight: 700; letter-spacing: -0.03em; color: var(--fg); opacity: 0; }
      #ring { position: absolute; left: 260px; top: 730px; width: 560px; height: 360px; border-radius: 44px; border: 3px solid var(--a2); opacity: 0; }
      .tag { position: absolute; padding: 18px 30px; font-size: 38px; font-weight: 600; color: var(--fg); border-radius: 20px; white-space: nowrap; opacity: 0; }
      .ms { position: absolute; top: 760px; width: 280px; height: 420px; display: flex; flex-direction: column; align-items: center; justify-content: flex-end; padding-bottom: 36px; opacity: 0; }
      .ms svg { width: 150px; height: 150px; margin-bottom: 40px; overflow: visible; }
      .ms b { font-size: 31px; font-weight: 600; color: var(--mute); text-align: center; line-height: 1.25; }
      #mini { left: 300px; top: 860px; width: 480px; height: 150px; display: flex; align-items: center; gap: 24px; padding: 0 34px; font-size: 38px; font-weight: 600; color: var(--fg); border: 2px solid var(--a1); opacity: 0; }
      #mini i { width: 40px; height: 40px; border-radius: 12px; border: 4px solid var(--a1); flex: none; }
      #app { left: 280px; width: 520px; top: 230px; height: 1124px; }
      #app img { width: 520px; }
      #appt { top: 110px; font-size: 68px; font-weight: 700; letter-spacing: -0.03em; }
      #door { position: absolute; left: 380px; top: 700px; width: 320px; height: 560px; border-radius: 160px 160px 0 0; border: 6px solid var(--a2); opacity: 0; }
      #door2 { position: absolute; left: 490px; top: 1080px; width: 100px; height: 180px; border-radius: 50px 50px 0 0; border: 6px solid var(--a1); background: rgba(45,212,191,.12); box-shadow: 0 0 40px rgba(45,212,191,.4); opacity: 0; }
      #floor { position: absolute; left: 200px; right: 200px; top: 1260px; height: 3px; background: var(--line); opacity: 0; }
'''
tags=[("Where to start?",90,560),("What first?",660,600),("Which notes?",80,1180),("How long?",720,1160),("Which chapter?",360,760),("Phone off?",120,900),("Desk or bed?",700,880),("Flashcards?",420,1040),("Now or later?",90,1040),("Highlighter?",680,1030)]
tagh=''.join(f'<div class="tag gc" id="g{i}" style="left:{x}px;top:{y}px">{t}</div>' for i,(t,x,y) in enumerate(tags))
ic_scroll='<svg viewBox="0 0 150 150" fill="none" stroke="#DCE6E4" stroke-width="5" stroke-linecap="round"><rect x="40" y="8" width="70" height="134" rx="14"/><line class="sl" x1="56" y1="40" x2="94" y2="40"/><line class="sl" x1="56" y1="62" x2="94" y2="62"/><line class="sl" x1="56" y1="84" x2="94" y2="84"/><line class="sl" x1="56" y1="106" x2="94" y2="106"/></svg>'
ic_kitchen='<svg viewBox="0 0 150 150" fill="none" stroke="#DCE6E4" stroke-width="5" stroke-linecap="round"><line x1="10" y1="100" x2="140" y2="100"/><rect x="22" y="100" width="106" height="40" rx="6"/><path class="sp" d="M75 30 L82 52 L104 60 L82 68 L75 90 L68 68 L46 60 L68 52 Z" stroke="#F4A261"/></svg>'
ic_bat='<svg viewBox="0 0 150 150" fill="none" stroke="#DCE6E4" stroke-width="5" stroke-linecap="round"><rect x="18" y="45" width="104" height="60" rx="12"/><line x1="132" y1="64" x2="132" y2="86" stroke-width="8"/><rect class="bl" x="28" y="55" width="10" height="40" rx="4" fill="#F4A261" stroke="none"/></svg>'
scene=f'''        <div class="ey" id="ey">TASK PARALYSIS</div>
        <div class="hd" id="h1">You think it's <em>procrastinating.</em></div>
        <div class="hd" id="h1b">A five-minute task,<br/>read as a <em>threat.</em></div>
        <div id="ring"></div>
        <div class="gc" id="task">Study</div>
        <div class="hd" id="h2">One word.<br/><em>Dozens</em> of hidden decisions.</div>
        {tagh}
        <div class="hd" id="h3">A freeze,<br/><i>not laziness.</i></div>
        <div class="ms" id="m1" style="left:60px">{ic_scroll}<b>guilt-<br/>scrolling</b></div>
        <div class="ms" id="m2" style="left:400px">{ic_kitchen}<b>productive<br/>avoidance</b></div>
        <div class="ms" id="m3" style="left:740px">{ic_bat}<b>tired from<br/>nothing</b></div>
        <div class="hd" id="h4">Shrink the <i>entry.</i></div>
        <div class="gc" id="mini"><i></i>Put the book on the desk</div>
        <div id="appt" class="abs">One tiny <i style="font-style:normal;color:var(--a1)">move.</i></div>
        <div id="app" class="abs"><img class="f" src="assets/app/a0.jpg" alt="" /></div>
        <div class="hd" id="h6">Not more motivation.<br/>A <i>smaller door.</i></div>
        <div id="door"></div><div id="floor"></div><div id="door2"></div>
'''
js='''      tl.set([".big", ".hd", ".ey", "#appt", "#app", "#ov2", ".ovx", "#task", "#ring", ".tag", ".ms", "#mini", "#door", "#door2", "#floor"], { opacity: 0 }, 0);
      // s01: kanca: erteleme sandığın şey, tehdit gibi okunan küçük bir iş
      tl.fromTo("#ey", { opacity: 0 }, { opacity: 0.9, duration: 0.4, immediateRender: false }, C.s01);
      tl.fromTo("#h1", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.4, ease: "power2.out", immediateRender: false }, C.s01 + 0.05);
      tl.fromTo("#task", { opacity: 0, scale: 0.94 }, { opacity: 1, scale: 1, duration: 0.5, ease: "power2.out", immediateRender: false }, C.s01 + 0.2);
      tl.to("#h1", { opacity: 0, duration: 0.2 }, C.but1 - 0.2);
      tl.fromTo("#h1b", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.4, ease: "power2.out", immediateRender: false }, C.but1);
      tl.fromTo("#ring", { opacity: 0, scale: 0.98 }, { opacity: 0.9, scale: 1.04, duration: 0.6, yoyo: true, repeat: 3, ease: "sine.inOut", immediateRender: false }, C.threat1 - 0.5);
      tl.to("#task", { borderColor: "rgba(244,162,97,.6)", duration: 0.3 }, C.threat1 - 0.3);
      // s02: tek kelime, onlarca gizli karar; çarpışan etiketler sonunda donar
      tl.to(["#h1b", "#ring"], { opacity: 0, duration: 0.25 }, C.s02 - 0.2);
      tl.fromTo("#h2", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.4, immediateRender: false }, C.s02);
      tl.to("#task", { scale: 1.06, duration: 0.15, yoyo: true, repeat: 1 }, C.study2);
      tl.to("#task", { opacity: 0, scale: 0.9, duration: 0.4 }, C.dozens2 - 0.1);
      const G = [...document.querySelectorAll(".tag")];
      G.forEach((g, i) => { tl.fromTo(g, { opacity: 0, x: 540 - g.offsetLeft - 120, y: 910 - g.offsetTop, scale: 0.6 }, { opacity: 1, x: 0, y: 0, scale: 1, duration: 0.55, ease: "power3.out", immediateRender: false }, C.dozens2 + i * 0.07); });
      const dr = [7, -6, 5, -8, 6, -5, 8, -7, 5, -6];
      G.forEach((g, i) => tl.to(g, { x: dr[i], y: -dr[(i + 3) % 10], duration: 0.5, yoyo: true, repeat: 7, ease: "sine.inOut" }, C.dozens2 + 0.7 + i * 0.03));
      tl.to("#g0", { borderColor: "#F4A261", color: "#F4A261", duration: 0.2 }, C.where2 - 0.05);
      tl.to("#g1", { borderColor: "#F4A261", color: "#F4A261", duration: 0.2 }, C.what2 - 0.05);
      tl.to(G, { x: 0, y: 0, duration: 0.25 }, C.freezes2 - 0.1);
      tl.to(G, { color: "#6f7f86", borderColor: "rgba(160,190,210,.35)", backgroundColor: "#141c22", duration: 0.35 }, C.freezes2);
      tl.to("#h2", { opacity: 0.5, duration: 0.3 }, C.freezes2 + 0.1);
      // s03: tanıdık belirtiler
      tl.to(["#h2", "#task", ".tag"], { opacity: 0, duration: 0.3 }, C.s03 - 0.25);
      tl.fromTo("#h3", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.4, immediateRender: false }, C.s03);
      [["#m1", C.scroll3], ["#m2", C.kitchen3], ["#m3", C.tired3]].forEach(([s, t]) => tl.fromTo(s, { opacity: 0, y: 30 }, { opacity: 1, y: 0, duration: 0.4, ease: "power2.out", immediateRender: false }, t - 0.2));
      tl.fromTo("#m1 .sl", { y: 0 }, { y: -16, duration: 0.35, repeat: 7, ease: "none", immediateRender: false }, C.scroll3);
      tl.fromTo("#m2 .sp", { scale: 0.6, transformOrigin: "75px 60px" }, { scale: 1.1, duration: 0.5, yoyo: true, repeat: 5, ease: "sine.inOut", immediateRender: false }, C.kitchen3);
      tl.fromTo("#m3 .bl", { opacity: 1 }, { opacity: 0.25, duration: 0.4, yoyo: true, repeat: 3, immediateRender: false }, C.tired3);
      // s04: girişi küçült
      tl.to(["#h3", ".ms"], { opacity: 0, duration: 0.3 }, C.s04 - 0.25);
      tl.fromTo("#h4", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.4, immediateRender: false }, C.s04);
      tl.set("#task", { opacity: 1, scale: 1.2, borderColor: "rgba(255,255,255,.08)" }, C.s04);
      tl.to("#task", { scale: 0.4, opacity: 0, duration: 0.6, ease: "power3.in" }, C.shrink4);
      tl.fromTo("#mini", { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.45, ease: "back.out(1.8)", immediateRender: false }, C.shrink4 + 0.5);
      tl.to(["#h4", "#mini", "#ey"], { opacity: 0, duration: 0.25 }, C.move4 - 0.75);
      // s04 sonu - s05: gerçek ekran (seslendirmede uygulama adı yok)
      const MK = __MK__;
      const vt = (id, src) => { const v = document.getElementById(id); return +v.dataset.start + (src + 3 - +v.dataset.mediaStart); };
      tl.fromTo("#appt", { opacity: 0, y: -20 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.move4 - 0.6);
      tl.fromTo("#app", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false }, C.move4 - 0.6);
      tl.set("#ov2", { opacity: 1 }, C.move4 - 0.6);
      [["#t1", MK.magic], ["#t2", MK.sn]].forEach(([s, src]) => dot(s, vt("vA", src)));
      tl.fromTo("#hl1", { opacity: 0 }, { opacity: 1, duration: 0.2, immediateRender: false }, C.book4 - 0.3); tl.to("#hl1", { opacity: 0, duration: 0.2 }, C.s05 - 0.2);
      tl.to("#appt", { opacity: 0, duration: 0.2 }, C.s05 - 0.2);
      tl.fromTo("#appt2", { opacity: 0, y: -20 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.s05);
      tl.fromTo("#hl2", { opacity: 0 }, { opacity: 1, duration: 0.2, immediateRender: false }, C.visible5 + 0.1);
      tl.fromTo("#dim", { opacity: 0 }, { opacity: 1, duration: 0.5, immediateRender: false }, C.else5);
      tl.set(["#app", "#ov2"], { opacity: 0 }, C.s06 - 0.2);
      // s06: daha küçük bir kapı
      tl.fromTo("#h6", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.4, immediateRender: false }, C.s06 - 0.1);
      tl.fromTo(["#door", "#floor"], { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.s06);
      tl.to("#door", { opacity: 0.25, scale: 0.96, duration: 0.4 }, C.smaller6 - 0.2);
      tl.fromTo("#door2", { opacity: 0, scaleY: 0.2, transformOrigin: "50% 100%" }, { opacity: 1, scaleY: 1, duration: 0.45, ease: "back.out(1.8)", immediateRender: false }, C.smaller6);
'''
out='/home/user/Vocabigo/stuckflow/k01/index.html'
page(vars_,fix,css,scene,js,'Educational content, not medical advice. Talk to a healthcare professional about your situation.',out)
h=open(out).read()
# Inter yazı tipi
a=h.index('      @font-face');b=h.index('      :root')
ff=''.join(f'      @font-face {{ font-family: "Inter"; font-weight: {w}; src: url(assets/fonts/Inter-{n}.otf) format("opentype"); }}\n' for w,n in [(400,'Regular'),(500,'Medium'),(600,'SemiBold'),(700,'Bold'),(800,'ExtraBold')])
h=h[:a]+ff+h[b:]
h=h.replace('--font: "Plus Jakarta Sans", sans-serif;','--font: "Inter", sans-serif;')
h=h.replace('#caps { position: absolute; left: 60px; right: 60px; top: 1580px; height: 220px; }','#caps { position: absolute; left: 60px; right: 60px; top: 1360px; height: 220px; }')
assert 'top: 1360px' in h
# kapanış: sessiz, küçük ve ortalı logo kartı (Tier 1)
h=_r.sub(r'      #endcard \{.*?#endcard \.d \{[^\n]*\n', '''      #endcard { background: radial-gradient(ellipse at 50% 45%, rgba(45,212,191,.07) 0%, rgba(45,212,191,0) 55%), #0B1012; opacity: 0; color: var(--fg); }
      #endcard .lg { position: absolute; left: 480px; top: 700px; width: 120px; height: 120px; border-radius: 30px; background: url(assets/endcard/logo.png) center/cover; }
      #endcard .w { position: absolute; left: 0; right: 0; top: 845px; text-align: center; font-size: 50px; font-weight: 700; letter-spacing: -0.03em; }
      #endcard .w b { color: var(--a1); font-weight: 700; }
      #endcard .tg { position: absolute; left: 0; right: 0; top: 915px; text-align: center; font-size: 30px; font-weight: 500; color: var(--mute); }
      #endcard .badges { position: absolute; left: 0; right: 0; top: 1010px; display: flex; gap: 16px; justify-content: center; }
      #endcard .as { width: 270px; height: 90px; display: block; }
      #endcard .gp { width: 258px; height: 90px; border-radius: 12px; border: 2px solid #a6a6a6; background: #000 url(assets/endcard/googleplay.png) center/contain no-repeat; }
      #endcard .d { position: absolute; left: 120px; right: 120px; top: 1170px; text-align: center; font-size: 28px; font-weight: 500; line-height: 1.4; color: var(--mute); }
''', h, count=1, flags=_r.S)
h=_r.sub(r'(<div id="endcard"[^>]*>).*?(<div class="badges">)', lambda m: m.group(1)+'''
        <div class="lg"></div>
        <div class="w">Stuck<b>Flow</b></div>
        <div class="tg">Your ADHD life assistant</div>
        '''+m.group(2), h, count=1, flags=_r.S)
h=_r.sub(r'      tl\.from\("#endcard \.lg".*?\n.*?\n.*?\n.*?#endcard \.f span.*?\n', '''      tl.from("#endcard .lg", { opacity: 0, scale: 0.85, duration: 0.5, ease: "power2.out" }, C.end + 0.05);
      tl.from(["#endcard .w", "#endcard .tg"], { opacity: 0, y: 12, duration: 0.45, stagger: 0.1, ease: "power2.out" }, C.end + 0.2);
      tl.from(["#endcard .badges", "#endcard .d"], { opacity: 0, duration: 0.45, ease: "power2.out" }, C.end + 0.45);
''', h, count=1, flags=_r.S)
h=h.replace('      tl.from("#endcard .d", { opacity: 0, duration: 0.3 }, C.end + 0.9);\n','')
MK=_j.load(open('/home/user/Vocabigo/stuckflow/k01/rec/frames.json'))['mark']
h=h.replace('__MK__',_j.dumps(MK))
F=lambda x,y:(round(x*0.66667+280),round(y*0.66667+230))
T=[F(471,788),F(220,915)]
tps=''.join(f'        <div class="tp" id="t{i+1}" style="left:{x}px;top:{y}px"></div>\n' for i,(x,y) in enumerate(T))
vids='''      <video id="vA" class="vid" src="assets/app/split.mp4" muted playsinline data-start="20" data-duration="5" data-media-start="1" data-track-index="3"></video>
      <div id="ov2" class="clip" data-start="0" data-duration="36" data-track-index="6">
        <div id="dim" style="position:absolute;left:281px;top:601px;width:518px;height:751px;border-radius:0 0 28px 28px;background:linear-gradient(rgba(11,16,18,0),rgba(11,16,18,.82) 22%);opacity:0"></div>
'''+tps+'''        <div class="hl" id="hl1" style="left:354px;top:892px;width:413px;height:67px"></div>
        <div class="hl" id="hl2" style="left:302px;top:467px;width:476px;height:101px"></div>
        <div id="appt2" class="ovx">One <i>visible</i> step.</div>
      </div>
'''
h=h.replace('      <div id="endcard"',vids+'      <div id="endcard"',1)
h=h.replace('    </style>','''      .vid { position: absolute; left: 280px; top: 230px; width: 520px; height: 1124px; border-radius: 30px; border: 1px solid var(--frame); }
      #ov2 .tp { z-index: 2; }
      .hl { position: absolute; border-radius: 20px; border: 5px solid #fff; box-shadow: 0 0 28px rgba(45,212,191,.9); opacity: 0; z-index: 2; }
      #appt2 { position: absolute; left: 70px; right: 70px; top: 110px; font-size: 68px; font-weight: 700; letter-spacing: -0.03em; color: var(--fg); opacity: 0; }
      #appt2 i { font-style: normal; color: var(--a1); }
    </style>''',1)
open(out,'w').write(h)
assert 'life assistant' in h and 'C.end + 0.45' in h and 'id="t2"' in h and '"magic"' in h and 'Get StuckFlow' not in h and 'Free to start' not in h and 'C.end + 0.9' not in h, 'endcard regex'
