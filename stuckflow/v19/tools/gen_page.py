import sys; sys.path.insert(0,'/tmp/claude-0/s/642683015047/scratchpad/gen'); from common import page
vars_='--bg: #0f1020; --fg: #eeeaf6; --a1: #c2b0f5; --a2: #e3c79a; --card: #181a2e; --line: #2a2c45; --mute: #9a9cb8; --frame: rgba(238,234,246,.22);'
fix=[('#25374a','#24263d'),('#0a0e13','#0b0c18'),('var(--steel)','var(--a1)'),('var(--ice); color: #0e1318','var(--fg); color: #0f1020'),('#8ea2b4','#9a9cb8'),('rgba(6,9,13,.92)','rgba(12,13,26,.92)'),('#2a3947','#2a2c45')]
mins=''.join(f'<span class="mn" id="mn{i}">{m} min</span>' for i,m in enumerate([1,4,9,14,20]))
TABS=["shirt?","reply?","lunch?","call?","gym?","task?","gift?","text?","wash?","buy it?","sign up?","return?","email?","plans?","haircut?","book it?","pay it?","cancel?","this?","later?"]
tabs=''.join(f'<div class="tb" id="tb{i}" style="left:{110+(i%4)*218}px;top:{560+(i//4)*96}px"><i></i>{t}<s>×</s></div>' for i,t in enumerate(TABS))
pell=''.join(f'<i class="pe" style="left:{8+(i%5)*36}px;top:{-36-(i//5)*34}px"></i>' for i in range(20))
css='''      #q0 { left: 0; right: 0; top: 300px; text-align: center; font-size: 150px; font-weight: 800; letter-spacing: -0.05em; }
      .op { position: absolute; top: 560px; width: 400px; height: 300px; border-radius: 36px; background: var(--card); border: 3px solid var(--line); display: flex; align-items: center; justify-content: center; font-size: 72px; font-weight: 800; letter-spacing: -0.03em; }
      #opA { left: 90px; } #opB { left: 590px; }
      #ring { position: absolute; left: 80px; top: 550px; width: 420px; height: 320px; border-radius: 42px; border: 6px solid var(--a1); box-shadow: 0 0 40px rgba(194,176,245,.45); }
      #clk { position: absolute; left: 0; right: 0; top: 960px; text-align: center; font-size: 64px; font-weight: 800; color: var(--mute); }
      #clk .mn { position: absolute; left: 0; right: 0; opacity: 0; }
      #clk b { color: var(--a2); }
      #h1 { top: 1130px; font-size: 120px; text-align: center; }
      .ch { position: absolute; padding: 22px 38px; border-radius: 26px; background: var(--card); border: 2px solid var(--line); font-size: 56px; font-weight: 700; opacity: 0; white-space: nowrap; }
      #noon { left: 0; right: 0; top: 860px; text-align: center; font-size: 200px; font-weight: 800; letter-spacing: -0.05em; opacity: 0; }
      #gz { position: absolute; left: 190px; right: 190px; top: 1110px; height: 40px; border-radius: 20px; background: var(--line); overflow: hidden; opacity: 0; }
      #gzf { height: 100%; width: 100%; border-radius: 20px; background: linear-gradient(90deg, var(--a1), var(--a2)); }
      #gzt { left: 0; right: 0; top: 1180px; text-align: center; font-size: 50px; font-weight: 700; color: var(--mute); opacity: 0; }
      #gzt b { color: var(--fg); }
      #h3 { top: 760px; font-size: 118px; text-align: center; line-height: 1.04; }
      #h4 { top: 220px; font-size: 108px; }
      #hd { position: absolute; left: 70px; right: 70px; top: 470px; height: 600px; border-radius: 36px; background: #13152a; border: 3px solid var(--line); opacity: 0; }
      #hd::before { content: "your head"; position: absolute; left: 30px; top: 22px; font-size: 34px; font-weight: 800; letter-spacing: .1em; text-transform: uppercase; color: var(--mute); }
      .tb { position: absolute; width: 206px; height: 80px; border-radius: 18px 18px 6px 6px; background: var(--card); border: 2px solid #34375a; font-size: 30px; font-weight: 700; color: #c9c6dc; display: flex; align-items: center; gap: 10px; padding: 0 16px; white-space: nowrap; overflow: hidden; opacity: 0; }
      .tb i { width: 18px; height: 18px; border-radius: 50%; border: 3px solid var(--a1); border-top-color: transparent; flex: none; }
      .tb s { margin-left: auto; text-decoration: none; color: var(--mute); font-size: 30px; }
      #tbc { left: 0; right: 0; top: 1060px; text-align: center; font-size: 56px; font-weight: 800; color: var(--a1); opacity: 0; }
      #sc { position: absolute; left: 140px; top: 1040px; width: 800px; height: 480px; opacity: 0; }
      #beam { position: absolute; left: 0; top: 120px; width: 800px; height: 14px; border-radius: 7px; background: var(--a2); transform-origin: 50% 50%; }
      #post { position: absolute; left: 392px; top: 127px; width: 16px; height: 300px; background: #3a3d5c; border-radius: 8px; }
      #base { position: absolute; left: 300px; top: 420px; width: 200px; height: 20px; border-radius: 10px; background: #3a3d5c; }
      .pan { position: absolute; top: 0; width: 220px; height: 120px; }
      #panL { left: 0; } #panR { left: 580px; }
      .pan .pl { position: absolute; left: 0; right: 0; bottom: 0; height: 10px; border-radius: 5px; background: #6f6a8a; }
      .pe { position: absolute; width: 30px; height: 30px; border-radius: 50%; background: var(--a1); bottom: 0; }
      #yes { position: absolute; left: 30px; bottom: 10px; width: 160px; height: 100px; border-radius: 16px; background: var(--a2); color: #0f1020; font-size: 52px; font-weight: 800; display: flex; align-items: center; justify-content: center; }
      .sl { position: absolute; font-size: 40px; font-weight: 800; color: var(--mute); top: 200px; }
      #h5 { top: 220px; font-size: 112px; }
      #th { position: absolute; left: 330px; top: 640px; width: 420px; height: 230px; border-radius: 30px; background: var(--card); border: 3px solid var(--a1); display: flex; align-items: center; justify-content: center; font-size: 56px; font-weight: 800; opacity: 0; }
      .bx { position: absolute; top: 1000px; width: 400px; height: 260px; border-radius: 34px; border: 4px dashed; display: flex; flex-direction: column; align-items: center; justify-content: center; font-size: 66px; font-weight: 800; opacity: 0; }
      .bx small { font-size: 40px; font-weight: 700; margin-bottom: 6px; }
      #bxL { left: 90px; border-color: var(--a1); color: var(--a1); background: rgba(194,176,245,.08); }
      #bxR { left: 590px; border-color: var(--a2); color: var(--a2); background: rgba(227,199,154,.08); }
      #appt { top: 120px; }
      #app { left: 224px; width: 632px; top: 230px; height: 1330px; }
      #app img { width: 632px; }
      #cg { position: absolute; left: 110px; right: 110px; top: 470px; border-radius: 40px; background: var(--card); border: 3px solid var(--a1); padding: 50px 56px; opacity: 0; }
      #cg .k { font-size: 40px; font-weight: 800; letter-spacing: .12em; color: var(--a1); margin-bottom: 26px; }
      .cl { display: flex; align-items: center; gap: 28px; font-size: 58px; font-weight: 700; color: var(--mute); padding: 18px 0; border-top: 2px solid var(--line); }
      .cl .bxo { width: 64px; height: 64px; border-radius: 16px; border: 4px solid var(--a1); flex: none; position: relative; }
      .cl .bxo b { position: absolute; inset: 0; background: var(--a1); border-radius: 10px; color: #0f1020; font-size: 46px; display: flex; align-items: center; justify-content: center; opacity: 0; }
      #bl { left: 0; right: 0; top: 1210px; text-align: center; font-size: 56px; font-weight: 800; color: var(--a2); opacity: 0; }
      #h8 { top: 250px; font-size: 120px; text-align: center; }
'''
scene=f'''        <div class="abs" id="q0">Lunch?</div>
        <div class="op" id="opA">Soup</div><div class="op" id="opB">Sandwich</div>
        <div id="ring"></div>
        <div id="clk">⏱ <b style="display:inline-block;position:relative;width:240px;height:70px;vertical-align:top">{mins}</b> deciding</div>
        <div class="big abs" id="h1">Still deciding.</div>
        <div class="ch" id="c0" style="left:110px;top:330px">Which shirt?</div>
        <div class="ch" id="c1" style="left:330px;top:500px">Reply now or later?</div>
        <div class="ch" id="c2" style="left:170px;top:670px">Which task first?</div>
        <div id="noon">12:00</div>
        <div id="gz"><div id="gzf"></div></div>
        <div class="abs" id="gzt">Tasks started: <b>0</b></div>
        <div class="big abs" id="h3">Why do the <em>smallest</em> choices drain you most?</div>
        <div class="big abs" id="h4">They don't <em>close</em>.</div>
        <div id="hd"></div>
        {tabs}
        <div class="abs" id="tbc">20 maybes, running.</div>
        <div id="sc"><div id="post"></div><div id="base"></div><div id="beam"><div class="pan" id="panL" style="top:-120px"><div class="pl"></div>{pell}</div><div class="pan" id="panR" style="top:-120px"><div class="pl"></div><div id="yes">YES</div></div></div></div>
        <div class="big abs" id="h5">Close the <em>tabs</em>.</div>
        <div id="th">Pay the bill?</div>
        <div class="bx" id="bxL"><small>←</small>Do now</div>
        <div class="bx" id="bxR"><small>→</small>Let it go</div>
        <div id="appt" class="abs">Two boxes. <em>Nothing else.</em></div>
        <div id="app" class="abs"><img class="f" src="assets/app/a0.jpg" alt="" /></div>
        <div class="big abs" id="h8">Try it <em>today</em>.</div>
        <div id="cg"><div class="k">TODAY'S CHALLENGE</div><div class="cl"><span class="bxo"><b>✓</b></span>Maybe #1</div><div class="cl"><span class="bxo"><b>✓</b></span>Maybe #2</div><div class="cl"><span class="bxo"><b>✓</b></span>Maybe #3</div></div>
        <div class="abs" id="bl">Closed before lunch.</div>
'''
js='''      tl.set([".big", ".ch", "#noon", "#gz", "#gzt", "#hd", ".tb", "#tbc", "#sc", "#th", ".bx", "#appt", "#app", "#cg", "#bl", "#ov2", ".ovx"], { opacity: 0 }, 0);
      // s01: öğle yemeği seçimi (soru ve seçenekler ilk karede hazır)
      tl.set("#mn0", { opacity: 1 }, 0);
      [0.9, 1.25, C.twenty - 0.1, C.twenty + 0.25].forEach((t, i) => { tl.set("#mn" + i, { opacity: 0 }, t); tl.set("#mn" + (i + 1), { opacity: 1 }, t); });
      for (let k = 0; k < 7; k++) tl.to("#ring", { x: k % 2 === 0 ? 500 : 0, duration: 0.32, ease: "power2.inOut" }, 0.25 + k * 0.45);
      tl.to(["#opA", "#opB", "#ring"], { opacity: 0.35, duration: 0.3 }, C.here - 0.2);
      pop("#h1", C.here - 0.15);
      hide(["#q0", "#opA", "#opB", "#ring", "#clk", "#h1"], C.s02 - 0.15);
      // s02: gün boyu küçük seçimler; öğlen enerji bitti, hiçbir şey başlamadı
      pop("#c0", C.shirt - 0.15, { rotation: -3 }); pop("#c1", C.reply - 0.1, { rotation: 2 }); pop("#c2", C.task2 - 0.15, { rotation: -2 });
      tl.fromTo("#noon", { opacity: 0, scale: 0.8 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(1.6)", immediateRender: false }, C.noon - 0.2);
      tl.fromTo("#gz", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.noon);
      tl.to("#gzf", { width: "9%", duration: 0.9, ease: "power2.in" }, C.drained - 0.1);
      tl.fromTo("#gzt", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.started - 0.5);
      hide([".ch", "#noon", "#gz", "#gzt"], C.s03 - 0.15);
      // s03: büyük soru
      pop("#h3", C.s03 + 0.05);
      tl.fromTo("#h3 em", { opacity: 0.4 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.smallest);
      hide(["#h3"], C.s04 - 0.15);
      // s04: kapanmayan "belki"ler arka planda açık sekmeler; 20 küçük belki > 1 büyük evet
      pop("#h4", C.s04 + 0.05);
      tl.fromTo("#hd", { opacity: 0 }, { opacity: 1, duration: 0.35, immediateRender: false }, C.maybe4 - 0.3);
      tl.fromTo(".tb", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.2, stagger: 0.11, immediateRender: false }, C.maybe4 - 0.1);
      tl.to(".tb i", { rotation: 360, duration: 0.8, repeat: 4, ease: "none" }, C.tabs4 - 0.3);
      tl.fromTo("#tbc", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.background - 0.2);
      tl.to(["#hd", ".tb", "#tbc"], { y: -240, duration: 0.45, ease: "power2.inOut" }, C.twenty4 - 0.35);
      tl.to(["#tbc", "#h4"], { opacity: 0, duration: 0.2 }, C.twenty4 - 0.35);
      tl.fromTo("#sc", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.twenty4 - 0.2);
      tl.to("#beam", { rotation: -9, duration: 0.55, ease: "back.out(2)" }, C.weigh);
      tl.to("#panL", { y: 62, duration: 0.55, ease: "back.out(2)" }, C.weigh);
      tl.to("#panR", { y: -62, duration: 0.55, ease: "back.out(2)" }, C.weigh);
      tl.to(["#panL", "#panR"], { rotation: 9, duration: 0.55, ease: "back.out(2)" }, C.weigh);
      // s05: sekmeleri kapat; tek düşünce, iki seçenek
      hide(["#sc"], C.s05 - 0.15);
      tl.to(["#hd", ".tb"], { y: 0, duration: 0.3 }, C.s05 - 0.15);
      tl.to(".tb", { opacity: 0, scale: 0.6, duration: 0.18, stagger: { each: 0.045, from: "end" } }, C.close5 + 0.05);
      tl.to("#hd", { opacity: 0, duration: 0.3 }, C.close5 + 0.95);
      pop("#h5", C.s05 + 0.05);
      tl.fromTo("#th", { opacity: 0, y: 200, scale: 0.7 }, { opacity: 1, y: 0, scale: 1, duration: 0.45, ease: "back.out(1.6)", immediateRender: false }, C.pull - 0.1);
      tl.fromTo("#bxL", { opacity: 0, x: -60 }, { opacity: 1, x: 0, duration: 0.35, immediateRender: false }, C.two5 - 0.1);
      tl.fromTo("#bxR", { opacity: 0, x: 60 }, { opacity: 1, x: 0, duration: 0.35, immediateRender: false }, C.two5 + 0.05);
      tl.to("#bxL", { borderStyle: "solid", scale: 1.06, duration: 0.2, yoyo: true, repeat: 1 }, C.do5);
      tl.to("#bxR", { borderStyle: "solid", scale: 1.06, duration: 0.2, yoyo: true, repeat: 1 }, C.let5);
      hide(["#h5", "#th", ".bx"], C.s06 - 0.85);
      // s06-s07: gerçek ekran kaydı (dokunuş anları video özniteliklerinden hesaplanır)
      const vt = (id, src) => { const v = document.getElementById(id); return +v.dataset.start + (src + 3 - +v.dataset.mediaStart); };
      tl.fromTo("#appt", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.s06 - 0.5);
      tl.fromTo("#app", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false }, C.s06 - 0.75);
      tl.set("#ov2", { opacity: 1 }, C.s06 - 0.5);
      dot("#tm", vt("vA", 1.264) - 0.1); dot("#tcf", vt("vA", 2.264) - 0.1); dot("#tst", vt("vA", 3.453) - 0.1);
      [["#sw1", 6.126, -1], ["#sw2", 7.674, 1], ["#sw3", 8.521, -1], ["#sw4", 9.32, 1]].forEach(([s, t, d]) => {
        const a = vt("vA", t) - 0.05;
        tl.fromTo(s, { opacity: 0.85, x: 0, scale: 0.6 }, { opacity: 0.85, x: d * 190, scale: 0.6, duration: 0.25, ease: "power1.inOut", immediateRender: false }, a);
        tl.to(s, { opacity: 0, duration: 0.15 }, a + 0.25);
      });
      tl.to("#appt", { opacity: 0, duration: 0.2 }, C.s07 - 0.2);
      tl.fromTo("#appt2", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.s07 - 0.05);
      tl.set(["#app", "#ov2"], { opacity: 0 }, C.s08 - 0.25); tl.to("#appt2", { opacity: 0, duration: 0.2 }, C.s08 - 0.25);
      // s08: bugünün meydan okuması
      pop("#h8", C.s08 - 0.15);
      tl.fromTo("#cg", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.4, ease: "back.out(1.4)", immediateRender: false }, C.three - 0.3);
      tl.fromTo(".cl .bxo b", { opacity: 0, scale: 0.3 }, { opacity: 1, scale: 1, duration: 0.25, stagger: 0.2, ease: "back.out(2.5)", immediateRender: false }, C.close8 - 0.05);
      tl.to(".cl", { color: "#eeeaf6", duration: 0.2, stagger: 0.2 }, C.close8 - 0.05);
      tl.fromTo("#bl", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.lunch8 - 0.1);
'''
out='/home/user/Vocabigo/stuckflow/v19/index.html'
page(vars_,fix,css,scene,js,'A focus tool. Not medical advice.',out)
h=open(out).read()
import re as _r
TP=''.join(f'<div class="etb" id="et{i}">maybe</div>' for i in range(5))
h=_r.sub(r'      #endcard \{.*?#endcard \.d \{[^\n]*\n', '''      #endcard { background: radial-gradient(ellipse at 50% 30%, #1d1d3a 0%, #0f1020 65%); opacity: 0; color: var(--fg); }
      #endcard .tg { position: absolute; left: 60px; right: 60px; top: 250px; text-align: center; font-size: 128px; font-weight: 800; line-height: 1; letter-spacing: -0.05em; }
      #endcard .tg b { color: var(--a1); font-weight: 800; }
      #endcard .tabs { position: absolute; left: 0; right: 0; top: 590px; display: flex; gap: 16px; justify-content: center; }
      #endcard .etb { width: 160px; height: 64px; border-radius: 16px 16px 6px 6px; background: var(--card); border: 2px solid #34375a; font-size: 28px; font-weight: 700; color: var(--mute); display: flex; align-items: center; justify-content: center; }
      #endcard .lg { position: absolute; left: 470px; top: 800px; width: 140px; height: 140px; border-radius: 34px; background: url(assets/endcard/logo.png) center/cover; box-shadow: 0 0 60px rgba(194,176,245,.35); }
      #endcard .w { position: absolute; left: 0; right: 0; top: 975px; text-align: center; font-size: 96px; font-weight: 800; letter-spacing: -0.05em; }
      #endcard .w b { color: var(--a2); font-weight: 800; }
      #endcard .badges { position: absolute; left: 0; right: 0; top: 1230px; display: flex; gap: 22px; justify-content: center; }
      #endcard .as { width: 440px; height: 146px; display: block; }
      #endcard .gp { width: 420px; height: 146px; border-radius: 18px; border: 3px solid #a6a6a6; background: #000 url(assets/endcard/googleplay.png) center/contain no-repeat; }
      #endcard .d { position: absolute; left: 80px; right: 80px; top: 1420px; text-align: center; font-size: 34px; font-weight: 600; color: var(--mute); }
''', h, count=1, flags=_r.S)
h=_r.sub(r'(<div id="endcard"[^>]*>).*?(<div class="badges">)', lambda m: m.group(1)+f'''
        <div class="tg">Fewer maybes.<br/><b>More room.</b></div>
        <div class="tabs">{TP}</div>
        <div class="lg"></div>
        <div class="w">Stuck<b>Flow</b></div>
        '''+m.group(2), h, count=1, flags=_r.S)
h=_r.sub(r'      tl\.from\("#endcard \.lg".*?\n.*?\n.*?\n.*?#endcard \.f span.*?\n', '''      tl.from("#endcard .tg", { y: 30, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 0.05);
      tl.from("#endcard .etb", { y: 20, opacity: 0, duration: 0.25, stagger: 0.05 }, C.end + 0.2);
      tl.to("#endcard .etb", { opacity: 0, scale: 0.4, y: -10, duration: 0.25, stagger: 0.18, ease: "power2.in" }, C.end + 0.8);
      tl.from("#endcard .lg", { scale: 0.6, opacity: 0, duration: 0.45, ease: "back.out(1.8)" }, C.end + 1.7);
      tl.from("#endcard .w", { y: 20, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 1.85);
''', h, count=1, flags=_r.S)
vids='''      <video id="vA" class="vid" src="assets/app/filter.mp4" muted playsinline data-start="20" data-duration="5" data-media-start="1" data-track-index="3"></video>
      <div id="ov2" class="clip" data-start="0" data-duration="36" data-track-index="6">
        <div class="tp" id="tm" style="left:418px;top:1505px"></div>
        <div class="tp" id="tcf" style="left:392px;top:932px"></div>
        <div class="tp" id="tst" style="left:540px;top:618px"></div>
        <div class="tp" id="sw1" style="left:540px;top:625px"></div>
        <div class="tp" id="sw2" style="left:540px;top:625px"></div>
        <div class="tp" id="sw3" style="left:540px;top:625px"></div>
        <div class="tp" id="sw4" style="left:540px;top:625px"></div>
        <div id="appt2" class="ovx">One swipe. Tab <em>closed</em>.</div>
      </div>
'''
h=h.replace('      <div id="endcard"',vids+'      <div id="endcard"',1)
h=h.replace('    </style>','''      .vid { position: absolute; left: 224px; top: 230px; width: 632px; height: 1330px; border-radius: 36px; border: 2px solid var(--frame); }
      #ov2 .tp { z-index: 2; }
      #appt2 { position: absolute; left: 70px; right: 70px; top: 120px; font-size: 76px; font-weight: 800; letter-spacing: -0.04em; color: var(--fg); }
      #appt2 em { font-style: normal; color: var(--a1); }
    </style>''',1)
open(out,'w').write(h)
assert 'Fewer maybes' in h and 'C.end + 1.85' in h, 'endcard regex'
