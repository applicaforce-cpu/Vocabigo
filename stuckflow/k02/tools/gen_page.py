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
      #fun { position: absolute; left: 240px; top: 600px; width: 600px; height: 700px; overflow: visible; opacity: 0; }
      .dt { position: absolute; width: 34px; height: 34px; border-radius: 17px; background: var(--a1); opacity: 0; }
      .nd { position: absolute; left: 290px; width: 500px; height: 140px; display: flex; align-items: center; justify-content: center; font-size: 52px; font-weight: 700; letter-spacing: .12em; color: var(--mute); opacity: 0; }
      .ln { position: absolute; left: 537px; width: 6px; height: 80px; background: rgba(255,255,255,.12); opacity: 0; }
      #know { left: 190px; top: 640px; width: 700px; height: 140px; display: flex; align-items: center; gap: 30px; padding: 0 44px; font-size: 48px; font-weight: 600; color: var(--fg); opacity: 0; }
      #know svg { width: 56px; height: 56px; flex: none; }
      #fld { left: 190px; top: 820px; width: 700px; height: 120px; opacity: 0; }
      #fld i { position: absolute; left: 44px; top: 30px; width: 5px; height: 60px; background: var(--fg); }
      #bub { position: absolute; left: 190px; width: 700px; box-sizing: border-box; top: 990px; padding: 26px 40px; border-radius: 36px 36px 36px 8px; background: rgba(244,162,97,.12); border: 2px solid var(--a2); font-size: 44px; font-weight: 600; color: var(--a2); opacity: 0; }
      #fuel { position: absolute; left: 190px; top: 1190px; width: 700px; opacity: 0; }
      #fuel b { display: block; font-size: 30px; font-weight: 600; letter-spacing: .25em; color: var(--mute); margin-bottom: 14px; }
      #fuel .tr { height: 34px; border-radius: 17px; background: rgba(255,255,255,.06); border: 1px solid var(--line); overflow: hidden; }
      #fuel .fl { height: 100%; width: 70%; background: var(--a1); border-radius: 17px; }
      #note { left: 170px; top: 640px; width: 740px; padding: 40px 50px; opacity: 0; }
      #note .r { display: flex; align-items: center; gap: 28px; height: 120px; font-size: 46px; font-weight: 600; color: var(--fg); border-bottom: 1px solid var(--line); }
      #note .r:last-child { border: none; }
      #note .r span { width: 58px; height: 58px; border-radius: 29px; background: rgba(45,212,191,.15); color: var(--a1); font-size: 32px; font-weight: 700; display: flex; align-items: center; justify-content: center; flex: none; }
      #app { left: 280px; width: 520px; top: 230px; height: 1124px; }
      #app img { width: 520px; }
      #appt { top: 110px; font-size: 68px; font-weight: 700; letter-spacing: -0.03em; }
      #path { position: absolute; left: 140px; top: 700px; width: 800px; height: 520px; overflow: visible; opacity: 0; }
'''
scene='''        <div class="ey" id="ey">EXECUTIVE DYSFUNCTION</div>
        <div class="hd" id="h1">Stressed about <em>not starting?</em></div>
        <div class="hd" id="h1b">Not laziness.<br/>A <em>bottleneck.</em></div>
        <svg id="fun" viewBox="0 0 600 700"><path d="M40,0 L560,0 L340,470 L340,700 M260,700 L260,470 L40,0" fill="none" stroke="#DCE6E4" stroke-opacity=".35" stroke-width="6" stroke-linejoin="round"/><line x1="260" y1="470" x2="340" y2="470" stroke="#F4A261" stroke-width="8" id="neck" opacity="0"/></svg>
        <div class="dt" id="d0" style="left:443px;top:643px"></div><div class="dt" id="d1" style="left:523px;top:613px"></div><div class="dt" id="d2" style="left:603px;top:653px"></div><div class="dt" id="d3" style="left:483px;top:723px"></div><div class="dt" id="d4" style="left:563px;top:703px"></div><div class="dt" id="d5" style="left:423px;top:783px"></div><div class="dt" id="d6" style="left:643px;top:733px"></div><div class="dt" id="d7" style="left:523px;top:803px"></div><div class="dt" id="d8" style="left:603px;top:823px"></div><div class="dt" id="d9" style="left:463px;top:863px"></div><div class="dt" id="d10" style="left:553px;top:883px"></div><div class="dt" id="d11" style="left:633px;top:903px"></div>
        <div class="hd" id="h2">Knowing → doing<br/>runs through <i>three gates.</i></div>
        <div class="nd gc" id="n1" style="top:620px">PLAN</div><div class="ln" id="l1" style="top:770px"></div>
        <div class="nd gc" id="n2" style="top:860px">SEQUENCE</div><div class="ln" id="l2" style="top:1010px"></div>
        <div class="nd gc" id="n3" style="top:1100px">START</div>
        <div class="hd" id="h3">Knowing <em>≠</em> starting.</div>
        <div class="gc" id="know"><svg viewBox="0 0 56 56" fill="none" stroke="#2DD4BF" stroke-width="5" stroke-linecap="round" stroke-linejoin="round"><circle cx="28" cy="28" r="24"/><path d="M17 29 L25 37 L40 20"/></svg>I know what to do</div>
        <div class="gc" id="fld"><i></i></div>
        <div id="bub">"Just do it. What's wrong with you?"</div>
        <div id="fuel"><b>FUEL</b><div class="tr"><div class="fl"></div></div></div>
        <div class="hd" id="h4">Decide the order <i>while calm.</i></div>
        <div class="gc" id="note"><div class="r"><span>1</span>Open your inbox</div><div class="r"><span>2</span>Answer the 2 shortest</div><div class="r"><span>3</span>Answer the other 3</div></div>
        <div id="appt" class="abs">Only the <i style="font-style:normal;color:var(--a1)">next step.</i></div>
        <div id="app" class="abs"><img class="f" src="assets/app/a0.jpg" alt="" /></div>
        <div class="hd" id="h6">Knowing was never the problem.<br/>Starting needs a <i>shorter path.</i></div>
        <svg id="path" viewBox="0 0 800 520"><path id="zz" d="M20,480 L140,120 L250,420 L360,80 L470,400 L580,60 L680,330 L780,40" fill="none" stroke="#F4A261" stroke-width="7" stroke-linejoin="round" stroke-linecap="round"/><path id="st" d="M20,480 L780,40" fill="none" stroke="#2DD4BF" stroke-width="9" stroke-linecap="round"/><circle cx="20" cy="480" r="14" fill="#DCE6E4"/><circle cx="780" cy="40" r="14" fill="#2DD4BF"/></svg>
'''
js='''      tl.set([".big", ".hd", ".ey", "#appt", "#app", "#ov2", ".ovx", "#fun", ".dt", ".nd", ".ln", "#know", "#fld", "#bub", "#fuel", "#note", "#path"], { opacity: 0 }, 0);
      tl.set("#zz", { strokeDasharray: 3000, strokeDashoffset: 3000 }, 0); tl.set("#st", { strokeDasharray: 900, strokeDashoffset: 900 }, 0);
      // s01: kanca: tembellik değil, darboğaz
      tl.fromTo("#ey", { opacity: 0 }, { opacity: 0.9, duration: 0.4, immediateRender: false }, C.s01);
      tl.fromTo("#h1", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.4, ease: "power2.out", immediateRender: false }, C.s01 + 0.05);
      tl.fromTo("#fun", { opacity: 0 }, { opacity: 1, duration: 0.5, immediateRender: false }, C.s01 + 0.2);
      tl.fromTo(".dt", { opacity: 0, scale: 0.4 }, { opacity: 1, scale: 1, duration: 0.3, stagger: 0.06, immediateRender: false }, C.s01 + 0.4);
      tl.to("#h1", { opacity: 0, duration: 0.2 }, C.laz1 - 0.35);
      tl.fromTo("#h1b", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.4, ease: "power2.out", immediateRender: false }, C.laz1 - 0.15);
      const ST = __STACK__;
      document.querySelectorAll(".dt").forEach((d, i) => tl.to(d, { x: ST[i][0], y: ST[i][1], duration: 0.7, ease: "power2.in" }, C.care1 - 0.4 + i * 0.05));
      tl.to("#neck", { opacity: 1, duration: 0.2, yoyo: true, repeat: 3 }, C.bottle1);
      tl.to(".dt", { backgroundColor: "#F4A261", duration: 0.3 }, C.bottle1);
      // s02: plan, sıra, başlat; herhangi biri tıkanabilir
      tl.to(["#h1b", "#fun", ".dt"], { opacity: 0, duration: 0.3 }, C.s02 - 0.25);
      tl.fromTo("#h2", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.4, immediateRender: false }, C.s02);
      tl.fromTo([".nd", ".ln"], { opacity: 0 }, { opacity: 1, duration: 0.4, stagger: 0.08, immediateRender: false }, C.s02 + 0.3);
      [["#n1", C.plan2], ["#n2", C.seq2], ["#n3", C.start2]].forEach(([s, t]) => tl.to(s, { color: "#2DD4BF", borderColor: "rgba(45,212,191,.6)", duration: 0.2 }, t - 0.05));
      ["#n1", "#n2", "#n3"].forEach((s, i) => tl.to(s, { color: "#F4A261", borderColor: "rgba(244,162,97,.7)", duration: 0.12, yoyo: true, repeat: 1 }, C.jam2 - 0.9 + i * 0.3));
      tl.to(["#n2"], { color: "#F4A261", borderColor: "#F4A261", x: 6, duration: 0.06, yoyo: true, repeat: 5 }, C.jam2);
      tl.to(["#n1", "#n3", ".ln"], { opacity: 0.35, duration: 0.3 }, C.jam2);
      // s03: biliyorsun ama başlayamıyorsun; kendini suçlamak yakıtı tüketir
      tl.to(["#h2", ".nd", ".ln"], { opacity: 0, duration: 0.3 }, C.s03 - 0.25);
      tl.fromTo("#h3", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.4, immediateRender: false }, C.s03);
      tl.fromTo("#know", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.know3 - 0.1);
      tl.fromTo("#fld", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.sit3 - 0.4);
      tl.fromTo("#fld i", { opacity: 1 }, { opacity: 0, duration: 0.3, yoyo: true, repeat: 9, ease: "steps(1)", immediateRender: false }, C.sit3 - 0.3);
      tl.fromTo("#bub", { opacity: 0, scale: 0.8 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)", immediateRender: false }, C.blame3 - 0.1);
      tl.fromTo("#fuel", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.blame3 + 0.2);
      tl.to("#fuel .fl", { width: "6%", backgroundColor: "#F4A261", duration: 0.9, ease: "power2.in" }, C.drains3 - 0.1);
      // s04: sırayı sakinken belirle, sonra sadece en üsttekini oku
      tl.to(["#h3", "#know", "#fld", "#bub", "#fuel"], { opacity: 0, duration: 0.3 }, C.s04 - 0.25);
      tl.fromTo("#h4", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.4, immediateRender: false }, C.s04);
      tl.fromTo("#note", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.write4 - 0.2);
      tl.fromTo("#note .r", { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.3, stagger: 0.25, immediateRender: false }, C.write4);
      tl.to(["#note .r:nth-child(2)", "#note .r:nth-child(3)"], { opacity: 0.2, duration: 0.4 }, C.read4);
      tl.to("#note .r:nth-child(1)", { color: "#2DD4BF", duration: 0.3 }, C.top4 - 0.1);
      tl.to(["#h4", "#note", "#ey"], { opacity: 0, duration: 0.25 }, C.s05 - 0.5);
      // s05: gerçek ekran (seslendirmede uygulama adı yok)
      const MK = __MK__;
      const vt = (id, src) => { const v = document.getElementById(id); return +v.dataset.start + (src + 3 - +v.dataset.mediaStart); };
      tl.fromTo("#appt", { opacity: 0, y: -20 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.s05 - 0.35);
      tl.fromTo("#app", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false }, C.s05 - 0.35);
      tl.set("#ov2", { opacity: 1 }, C.s05 - 0.35);
      tl.fromTo(".dim", { opacity: 0 }, { opacity: 1, duration: 0.4, immediateRender: false }, C.order5 - 0.1);
      tl.fromTo("#hl1", { opacity: 0 }, { opacity: 1, duration: 0.2, immediateRender: false }, C.order5); tl.to("#hl1", { opacity: 0, duration: 0.15 }, C.job5 - 0.2);
      dot("#t1", vt("vA", MK.tick));
      tl.fromTo("#hl1", { opacity: 0 }, { opacity: 1, duration: 0.2, immediateRender: false }, C.next5 - 0.1);
      tl.set(["#app", "#ov2", "#appt"], { opacity: 0 }, C.s06 - 0.2);
      // s06: kısa bir yol
      tl.fromTo("#h6", { opacity: 0, y: 24 }, { opacity: 1, y: 0, duration: 0.4, immediateRender: false }, C.s06 - 0.1);
      tl.fromTo("#path", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.s06);
      tl.to("#zz", { strokeDashoffset: 0, duration: 1.0, ease: "power1.inOut" }, C.s06);
      tl.to("#zz", { opacity: 0.18, duration: 0.4 }, C.shorter6 - 0.3);
      tl.to("#st", { strokeDashoffset: 0, duration: 0.5, ease: "power2.out" }, C.shorter6 - 0.1);
'''
out='/home/user/Vocabigo/stuckflow/k02/index.html'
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
MK=_j.load(open('/home/user/Vocabigo/stuckflow/k02/rec/frames.json'))['mark']
h=h.replace('__MK__',_j.dumps(MK)).replace('__STACK__',_j.dumps([[30, 370], [-10, 400], [-50, 360], [10, 258], [-30, 278], [150, 198], [-190, 248], [70, 210], [-90, 126], [90, 86], [-80, 66], [-40, 46]]))
F=lambda x,y:(round(x*0.66667+280),round(y*0.66667+230))
T=[F(261,1002)]
tps=''.join(f'        <div class="tp" id="t{i+1}" style="left:{x}px;top:{y}px"></div>\n' for i,(x,y) in enumerate(T))
vids='''      <video id="vA" class="vid" src="assets/app/next.mp4" muted playsinline data-start="20" data-duration="5" data-media-start="1" data-track-index="3"></video>
      <div id="ov2" class="clip" data-start="0" data-duration="36" data-track-index="6">
        <div class="dim" style="position:absolute;left:281px;top:231px;width:518px;height:390px;border-radius:28px 28px 0 0;background:rgba(11,16,18,.72);opacity:0"></div>
        <div class="dim" style="position:absolute;left:281px;top:1193px;width:518px;height:160px;border-radius:0 0 28px 28px;background:rgba(11,16,18,.78);opacity:0"></div>
'''+tps+'''        <div class="hl" id="hl1" style="left:340px;top:693px;width:333px;height:47px"></div>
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
assert 'life assistant' in h and 'C.end + 0.45' in h and 'id="t1"' in h and '"tick"' in h and 'Get StuckFlow' not in h and 'Free to start' not in h and 'C.end + 0.9' not in h, 'endcard regex'
