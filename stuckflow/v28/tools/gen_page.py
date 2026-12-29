import sys, re as _r, json as _j; sys.path.insert(0,'/tmp/claude-0/s/642683015047/scratchpad/gen'); from common import page
vars_='--bg: #08141f; --fg: #f3ead9; --a1: #ffc857; --a2: #f3ead9; --card: #10212f; --line: #1f3446; --mute: #8ea3b3; --frame: rgba(243,234,217,.22);'
fix=[('#25374a','#1f3446'),('#0a0e13','#050d14'),('var(--steel)','var(--a1)'),('var(--ice); color: #0e1318','var(--fg); color: #08141f'),('#8ea2b4','#8ea3b3'),('rgba(6,9,13,.92)','rgba(8,20,31,.92)'),('#2a3947','#1f3446')]
css='''      #h1 { top: 230px; font-size: 100px; line-height: 1.02; }
      #win { position: absolute; left: 190px; top: 640px; width: 700px; height: 560px; border-radius: 30px; overflow: hidden; border: 6px solid var(--line); background: linear-gradient(#ffd98a, #ff9f5a); opacity: 0; }
      #win .ngt { position: absolute; inset: 0; background: linear-gradient(#050b14, #12233a); opacity: 0; }
      #win .sun { position: absolute; left: 290px; top: 150px; width: 120px; height: 120px; border-radius: 60px; background: #fff3c4; box-shadow: 0 0 60px #fff3c4; }
      #win .moon { position: absolute; left: 470px; top: 110px; width: 80px; height: 80px; border-radius: 40px; box-shadow: -18px 10px 0 0 #f3ead9; opacity: 0; }
      #win .st { position: absolute; width: 6px; height: 6px; border-radius: 3px; background: #f3ead9; opacity: 0; }
      #win .mx { position: absolute; left: 345px; top: 0; width: 10px; height: 560px; background: var(--line); }
      #win .my { position: absolute; left: 0; top: 275px; width: 700px; height: 10px; background: var(--line); }
      #clk { position: absolute; left: 0; right: 0; top: 1250px; text-align: center; font-size: 120px; font-weight: 800; letter-spacing: -0.03em; color: var(--fg); opacity: 0; }
      #h2 { top: 230px; font-size: 96px; line-height: 1.04; }
      #lst { position: absolute; left: 140px; top: 640px; width: 800px; }
      #lst .it { position: relative; height: 130px; font-size: 76px; font-weight: 800; color: var(--fg); opacity: 0; display: flex; align-items: center; gap: 36px; }
      #lst .it i { width: 70px; height: 70px; border-radius: 18px; border: 6px solid var(--mute); flex: none; }
      #lst .it s { position: absolute; left: 106px; top: 62px; height: 10px; width: 0; background: var(--a1); border-radius: 5px; }
      #bill { position: absolute; left: 230px; top: 1040px; width: 620px; padding: 34px 44px; background: #f3ead9; color: #08141f; border-radius: 10px 10px 0 0; opacity: 0; font-weight: 800; }
      #bill .bt { font-size: 40px; letter-spacing: .28em; text-align: center; margin-bottom: 18px; }
      #bill .bl { display: flex; justify-content: space-between; font-size: 38px; padding: 8px 0; border-bottom: 3px dashed #c9bfae; }
      #bill .bl.tt { border: none; color: #c2410c; font-size: 42px; padding-top: 18px; }
      #h3 { top: 230px; font-size: 86px; line-height: 1.04; }
      #sea { position: absolute; left: 0; width: 1080px; top: 700px; height: 760px; background: linear-gradient(#123049, #050d14); opacity: 0; }
      #sea .sf { position: absolute; left: 0; top: 0; width: 1080px; height: 8px; background: var(--a1); opacity: .8; }
      #dv { position: absolute; left: 510px; top: 640px; width: 60px; height: 60px; border-radius: 30px; background: var(--a1); box-shadow: 0 0 40px var(--a1); opacity: 0; }
      .bb { position: absolute; width: 22px; height: 22px; border-radius: 11px; border: 4px solid rgba(243,234,217,.7); opacity: 0; }
      #dep { position: absolute; left: 120px; top: 760px; font-size: 40px; font-weight: 800; color: var(--mute); opacity: 0; }
      #app { left: 232px; width: 616px; top: 230px; height: 1332px; }
      #app img { width: 616px; }
      #appt { top: 120px; }
      #h8 { top: 230px; font-size: 104px; line-height: 1.02; }
'''
bub=lambda pre,n,x0,y0: ''.join(f'<div class="bb {pre}" style="left:{x0+[0,40,-30,60,-50,20][i%6]}px;top:{y0+i*30}px"></div>' for i in range(n))
stars=''.join(f'<div class="st" style="left:{x}px;top:{y}px"></div>' for x,y in [(80,90),(200,60),(560,70),(630,200),(120,220),(420,40),(250,180)])
scene=f'''        <div class="big abs" id="h1">You sat down at <em>2.</em></div>
        <div id="win"><div class="sun"></div><div class="ngt">{stars}</div><div class="moon"></div><div class="mx"></div><div class="my"></div></div>
        <div id="clk">2:00 PM</div>
        <div class="big abs" id="h2">Hyperfocus feels <em>amazing.</em></div>
        <div id="lst"><div class="it"><i></i>Water<s></s></div><div class="it"><i></i>Food<s></s></div><div class="it"><i></i>Breaks<s></s></div></div>
        <div id="bill"><div class="bt">YOUR BODY'S BILL</div><div class="bl"><span>Water</span><span>0</span></div><div class="bl"><span>Food</span><span>skipped</span></div><div class="bl"><span>Breaks</span><span>0</span></div><div class="bl tt"><span>Total</span><span>running on empty</span></div></div>
        <div class="big abs" id="h3">Not less focus.<br/>A gentle <em>way back up.</em></div>
        <div id="sea"><div class="sf"></div></div>
        <div id="dep">deep focus</div>
        <div id="dv"></div>
        <div id="bubs">{bub("b3",6,520,1100)}</div>
        <div id="appt" class="abs">Start a <em>focus round.</em></div>
        <div id="app" class="abs"><img class="f" src="assets/app/a0.jpg" alt="" /></div>
        <div class="big abs" id="h8">Go deep.<br/>Just come up <em>for air.</em></div>
        <div id="bubs8">{bub("b8",6,520,1180)}</div>
'''
js='''      tl.set([".big", "#appt", "#app", "#ov2", ".ovx", "#win", "#clk", "#lst .it", "#bill", "#sea", "#dv", ".bb", "#dep"], { opacity: 0 }, 0);
      // s01: pencerede gün batar, saat 2'den akşama akar
      pop("#h1", C.s01);
      tl.fromTo("#win", { opacity: 0, scale: 0.92 }, { opacity: 1, scale: 1, duration: 0.4, ease: "power2.out", immediateRender: false }, C.s01 + 0.1);
      tl.fromTo("#clk", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.two1);
      const ck = { m: 0 }; tl.to(ck, { m: 460, duration: 1.4, ease: "power2.in", onUpdate: () => { const t = 14 * 60 + Math.round(ck.m); const h = Math.floor(t / 60), mm = t % 60; $("#clk").textContent = (h > 12 ? h - 12 : h) + ":" + String(mm).padStart(2, "0") + " PM"; } }, C.looked1 - 0.6);
      tl.to("#win .sun", { y: 420, duration: 1.4, ease: "power2.in" }, C.looked1 - 0.6);
      tl.to("#win .ngt", { opacity: 1, duration: 1.0 }, C.looked1 - 0.1);
      tl.to(["#win .moon", "#win .st"], { opacity: 1, duration: 0.4, stagger: 0.05 }, C.dark1 - 0.1);
      // s02: su, yemek, mola üstü çizilir; vücut faturayı yollar
      hide(["#h1", "#win", "#clk"], C.s02 - 0.2);
      [C.water2, C.food2, C.breaks2].forEach((t, i) => { tl.fromTo(`#lst .it:nth-child(${i + 1})`, { opacity: 0, x: -40 }, { opacity: 1, x: 0, duration: 0.25, immediateRender: false }, t - 0.1); tl.to(`#lst .it:nth-child(${i + 1}) s`, { width: 300, duration: 0.25, ease: "power2.out" }, t + 0.2); });
      pop("#h2", C.hyper2 - 0.1);
      tl.to("#lst", { y: -60, opacity: 0.45, duration: 0.3 }, C.until2 - 0.2);
      tl.fromTo("#bill", { opacity: 0, y: 400 }, { opacity: 1, y: 0, duration: 0.55, ease: "power3.out", immediateRender: false }, C.until2);
      // s03: dalış: derin odak, sonra nazikçe yüzeye
      hide(["#h2", "#lst", "#bill"], C.s03 - 0.2);
      pop("#h3", C.s03);
      tl.fromTo("#sea", { opacity: 0 }, { opacity: 1, duration: 0.4, immediateRender: false }, C.s03);
      tl.fromTo("#dv", { opacity: 0, y: 0 }, { opacity: 1, y: 560, duration: 1.0, ease: "power2.inOut", immediateRender: false }, C.s03 + 0.1);
      tl.fromTo("#dep", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.less3);
      tl.to("#dv", { y: 70, duration: 1.1, ease: "sine.inOut" }, C.gentle3 - 0.2);
      tl.fromTo(".b3", { opacity: 0, y: 0 }, { opacity: 1, y: -420, duration: 1.2, stagger: 0.1, ease: "power1.out", immediateRender: false }, C.gentle3 - 0.2);
      hide(["#h3", "#sea", "#dv", ".b3", "#dep"], C.s04 - 0.45);
      // s04-s07: gerçek ekran kaydı
      const MK = __MK__;
      const vt = (id, src) => { const v = document.getElementById(id); return +v.dataset.start + (src + 3 - +v.dataset.mediaStart); };
      tl.fromTo("#appt", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.s04 - 0.15);
      tl.fromTo("#app", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false }, C.s04 - 0.2);
      tl.set("#ov2", { opacity: 1 }, C.s04 - 0.15);
      [["#t1", MK.mind], ["#t2", MK.focus], ["#t3", MK.start], ["#t4", MK.park], ["#t5", MK.parksave], ["#t6", MK.rout], ["#t7", MK.q]].forEach(([s, src]) => dot(s, vt("vA", src)));
      const sw = (a, b, t) => { tl.to(a, { opacity: 0, duration: 0.2 }, t - 0.2); tl.fromTo(b, { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, t - 0.05); };
      sw("#appt", "#appt2", C.s05);
      sw("#appt2", "#appt3", C.s06);
      tl.fromTo("#hlr", { opacity: 0 }, { opacity: 1, duration: 0.2, immediateRender: false }, C.time6 - 0.1); tl.to("#hlr", { opacity: 0, duration: 0.3 }, C.s07 - 0.2);
      sw("#appt3", "#appt4", C.s07);
      tl.set(["#app", "#ov2"], { opacity: 0 }, C.s08 - 0.2);
      // s08: yüzeye çıkış
      pop("#h8", C.s08 - 0.1);
      tl.fromTo("#sea", { opacity: 0 }, { opacity: 1, duration: 0.4, immediateRender: false }, C.s08);
      tl.fromTo("#dv", { opacity: 1, y: 640 }, { opacity: 1, y: -10, duration: 1.4, ease: "power2.out", immediateRender: false }, C.s08 + 0.2);
      tl.fromTo("#dv", { scale: 1 }, { scale: 1.6, duration: 0.3, yoyo: true, repeat: 1, immediateRender: false }, C.air8);
      tl.fromTo(".b8", { opacity: 0, y: 0 }, { opacity: 1, y: -380, duration: 1.4, stagger: 0.12, ease: "power1.out", immediateRender: false }, C.s08 + 0.1);
      tl.to(".b8", { opacity: 0, duration: 0.3 }, C.air8 + 0.3);
'''
out='/home/user/Vocabigo/stuckflow/v28/index.html'
page(vars_,fix,css,scene,js,'A focus tool. Not medical advice.',out)
h=open(out).read()
h=_r.sub(r'      #endcard \{.*?#endcard \.d \{[^\n]*\n', '''      #endcard { background: linear-gradient(#0f2a40 0%, #0f2a40 44%, #08141f 44%, #050d14 100%); opacity: 0; color: var(--fg); }
      #endcard .sl { position: absolute; left: 0; top: 836px; width: 1080px; height: 8px; background: var(--a1); box-shadow: 0 0 30px rgba(255,200,87,.6); }
      #endcard .sn { position: absolute; left: 820px; top: 200px; width: 130px; height: 130px; border-radius: 65px; background: #ffc857; box-shadow: 0 0 80px rgba(255,200,87,.7); }
      #endcard .lg { position: absolute; left: 110px; top: 560px; width: 160px; height: 160px; border-radius: 38px; background: url(assets/endcard/logo.png) center/cover; box-shadow: 0 14px 36px rgba(0,0,0,.5); }
      #endcard .w { position: absolute; left: 300px; top: 590px; font-size: 92px; font-weight: 800; letter-spacing: -0.05em; }
      #endcard .w b { color: var(--a1); font-weight: 800; }
      #endcard .tg { position: absolute; left: 110px; right: 80px; top: 1010px; font-size: 100px; font-weight: 800; line-height: 1.02; letter-spacing: -0.05em; }
      #endcard .tg b { color: var(--a1); font-weight: 800; }
      #endcard .badges { position: absolute; left: 110px; top: 1290px; display: flex; gap: 22px; }
      #endcard .as { width: 420px; height: 140px; display: block; }
      #endcard .gp { width: 400px; height: 140px; border-radius: 18px; border: 3px solid #a6a6a6; background: #000 url(assets/endcard/googleplay.png) center/contain no-repeat; }
      #endcard .fs { position: absolute; left: 110px; top: 1470px; font-size: 42px; font-weight: 800; color: var(--fg); }
      #endcard .d { position: absolute; left: 110px; top: 1540px; font-size: 30px; font-weight: 600; color: var(--mute); }
      #endcard .eb { position: absolute; width: 26px; height: 26px; border-radius: 13px; border: 4px solid rgba(243,234,217,.6); }
''', h, count=1, flags=_r.S)
ebs=''.join(f'<div class="eb" style="left:{x}px;top:{y}px"></div>' for x,y in [(880,1700),(940,1780),(820,1820),(990,1660),(900,1600)])
h=_r.sub(r'(<div id="endcard"[^>]*>).*?(<div class="badges">)', lambda m: m.group(1)+'''
        <div class="sn"></div>
        <div class="sl"></div>
        <div class="lg"></div>
        <div class="w">Stuck<b>Flow</b></div>
        <div class="tg">Your ADHD<br/><b>life assistant.</b></div>
        '''+ebs+'''
        '''+m.group(2), h, count=1, flags=_r.S)
h=h.replace('<div class="d">','<div class="fs">Free to start</div>\n        <div class="d">',1)
h=_r.sub(r'      tl\.from\("#endcard \.lg".*?\n.*?\n.*?\n.*?#endcard \.f span.*?\n', '''      tl.from("#endcard .sl", { scaleX: 0, transformOrigin: "0% 50%", duration: 0.6, ease: "power2.out" }, C.end);
      tl.from("#endcard .sn", { y: 120, opacity: 0, duration: 0.8, ease: "power2.out" }, C.end + 0.05);
      tl.from(["#endcard .lg", "#endcard .w"], { y: 140, opacity: 0, duration: 0.6, stagger: 0.08, ease: "back.out(1.4)" }, C.end + 0.15);
      tl.from("#endcard .tg", { y: 30, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 0.45);
      tl.from(["#endcard .badges", "#endcard .fs"], { y: 20, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 0.8);
      tl.fromTo("#endcard .eb", { y: 0, opacity: 0 }, { y: -700, opacity: 0.9, duration: 3.2, stagger: 0.25, ease: "none", immediateRender: false }, C.end + 0.2);
''', h, count=1, flags=_r.S)
MK=_j.load(open('/home/user/Vocabigo/stuckflow/v28/rec/frames.json'))['mark']
h=h.replace('__MK__',_j.dumps(MK))
F=lambda x,y:(round(x*0.7897+232),round(y*0.7897+230))
T=[F(240,1620),F(207,620),F(390,1037),F(390,1142),F(659,1145),F(390,1620),F(390,1279)]
tps=''.join(f'        <div class="tp" id="t{i+1}" style="left:{x}px;top:{y}px"></div>\n' for i,(x,y) in enumerate(T))
vids='''      <video id="vA" class="vid" src="assets/app/focus.mp4" muted playsinline data-start="20" data-duration="5" data-media-start="1" data-track-index="3"></video>
      <div id="ov2" class="clip" data-start="0" data-duration="36" data-track-index="6">
'''+tps+'''        <div class="hl" id="hlr" style="left:336px;top:548px;width:410px;height:410px;border-radius:50%"></div>
        <div id="appt2" class="ovx">Park the <em>thought.</em></div>
        <div id="appt3" class="ovx">Time's up? <em>Break.</em></div>
        <div id="appt4" class="ovx">Move for <em>5 minutes.</em></div>
      </div>
'''
h=h.replace('      <div id="endcard"',vids+'      <div id="endcard"',1)
h=h.replace('    </style>','''      .vid { position: absolute; left: 232px; top: 230px; width: 616px; height: 1332px; border-radius: 36px; border: 2px solid var(--frame); }
      #ov2 .tp { z-index: 2; }
      .hl { position: absolute; border: 6px solid #fff; box-shadow: 0 0 30px rgba(255,200,87,.9); opacity: 0; z-index: 2; }
      #appt2, #appt3, #appt4 { position: absolute; left: 70px; right: 70px; top: 120px; font-size: 76px; font-weight: 800; letter-spacing: -0.04em; color: var(--fg); opacity: 0; }
      #appt2 em, #appt3 em, #appt4 em { font-style: normal; color: var(--a1); }
    </style>''',1)
open(out,'w').write(h)
assert 'life assistant' in h and 'C.end + 0.8' in h and 'class="fs"' in h and 'id="t7"' in h and '"mind"' in h and 'Get StuckFlow' not in h, 'endcard regex'
