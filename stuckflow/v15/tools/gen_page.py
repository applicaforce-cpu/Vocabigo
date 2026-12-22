import sys; sys.path.insert(0,'/tmp/claude-0/s/642683015047/scratchpad/gen'); from common import page
vars_='--bg: #0c1a1f; --fg: #efe7dc; --a1: #d08a5c; --a2: #6fa59a; --card: #12252b; --line: #22393f; --mute: #9bb0b0; --frame: rgba(239,231,220,.26);'
fix=[('#25374a','#1c3138'),('#0a0e13','#09151a'),('var(--steel)','var(--a1)'),('var(--ice); color: #0e1318','var(--fg); color: #0c1a1f'),('#8ea2b4','#9bb0b0'),('rgba(6,9,13,.92)','rgba(9,21,26,.92)'),('#2a3947','#22393f')]
W=[440,380,500,330,460,410,520,360,300,470,350,420,280,390,320,450,260,360,300,230,280,200]
H=[44,36,40,34,46,38,42,36,34,44,38,40,34,42,36,40,32,38,34,30,34,30]
COL=['#efe7dc','#d08a5c','#6fa59a','#3a5a62','#c9bba6','#efe7dc','#8f5f42','#6fa59a','#efe7dc','#3a5a62','#d08a5c','#c9bba6']
slabs='';y=1430
for i,(w,h) in enumerate(zip(W,H)):
    y-=h+4; x=540-w//2+((i*37)%41-20); r=((i*53)%9-4)*0.6
    slabs+=f'<div class="sl" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px;background:{COL[i%len(COL)]};transform:rotate({r:.1f}deg)"></div>'
css='''      #glow { position: absolute; left: 140px; top: 520px; width: 800px; height: 900px; border-radius: 50%; background: radial-gradient(circle, rgba(208,138,92,.10), transparent 66%); }
      #tw { position: absolute; inset: 0; transform-origin: 540px 1430px; }
      .sl { position: absolute; border-radius: 8px; opacity: 0; box-shadow: 0 6px 14px rgba(0,0,0,.35); }
      .hd { left: 70px; right: 70px; top: 200px; font-size: 110px; }
      #n11 { left: 0; right: 0; top: 380px; text-align: center; font-size: 64px; font-weight: 700; color: var(--mute); opacity: 0; }
      #n11 b { color: var(--a1); font-weight: 800; }
      #hr { left: 0; right: 0; top: 360px; text-align: center; opacity: 0; }
      #hr span { display: inline-block; padding: 18px 44px; border-radius: 40px; background: var(--card); border: 3px solid var(--a1); font-size: 64px; font-weight: 800; color: var(--a1); }
      #lt { left: 0; right: 0; top: 760px; text-align: center; opacity: 0; }
      #lt span { display: inline-block; padding: 16px 56px; border: 7px solid var(--fg); border-radius: 20px; font-size: 130px; font-weight: 800; letter-spacing: .02em; text-transform: uppercase; color: var(--fg); background: rgba(12,26,31,.8); }
      #ring { position: absolute; left: 290px; top: 640px; width: 500px; height: 500px; opacity: 0; }
      #ring svg { width: 500px; height: 500px; transform: rotate(-90deg); }
      #rn { position: absolute; left: 0; right: 0; top: 178px; text-align: center; font-size: 130px; font-weight: 800; letter-spacing: -0.03em; font-variant-numeric: tabular-nums; }
      #t3b { top: 1240px; text-align: center; font-size: 60px; font-weight: 700; letter-spacing: -0.02em; color: var(--a2); }
      .st { position: absolute; border-radius: 50%; background: radial-gradient(ellipse at 50% 40%, #e3a077, #8f5f42 70%); box-shadow: 0 0 60px rgba(208,138,92,.55), 0 14px 30px rgba(0,0,0,.5); opacity: 0; }
      .st.dim { background: radial-gradient(ellipse at 50% 40%, #3f5f66, #1c3138 70%); box-shadow: 0 10px 24px rgba(0,0,0,.45); }
      .sx { position: absolute; font-size: 46px; font-weight: 800; letter-spacing: -0.02em; white-space: nowrap; opacity: 0; }
      .sx i { font-style: normal; color: var(--a1); margin-right: 14px; }
      #app { left: 90px; width: 900px; top: 290px; height: 1246px; }
      #app img { width: 900px; }
      #q0 { top: 380px; text-align: center; font-size: 64px; font-weight: 700; letter-spacing: -0.02em; color: var(--mute); }
      #q1 { top: 480px; text-align: center; font-size: 124px; line-height: 1.02; }
'''
stones=[(395,1270,290,96,"#x1","Throw away rubbish",(720,1290)),(430,1080,220,74,"#x2","Stack papers",(690,1092)),(460,920,160,54,"#x3","Pens back",(660,922))]
st=''
for i,(x,y,w,h,_,lab,(lx,ly)) in enumerate(stones):
    st+=f'<div class="st" id="st{i}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"></div>'
lbls=[('x1','Rubbish out','right:710px',1292),('x2','Papers piled','left:680px',1094),('x3','Pens back','right:640px',922)]
lb=''.join(f'<div class="sx" id="{i}" style="{x};top:{y}px"><i>✓</i>{t}</div>' for i,t,x,y in lbls)
dims=''.join(f'<div class="st dim" id="sd{i}" style="left:{x}px;top:{y}px;width:{w}px;height:{h}px"></div>' for i,(x,y,w,h) in enumerate([(485,790,110,38),(505,690,72,26),(518,620,46,17)]))
scene=f'''        <div id="glow"></div>
        <div id="tw">{slabs}</div>
        <div class="big abs hd" id="h1">That <em>mess</em>.</div>
        <div id="n11" class="abs">walked past it <b>11</b> times today</div>
        <div class="big abs hd" id="h2">“Clean the desk”</div>
        <div id="hr" class="abs"><span>sounds like 1 hour</span></div>
        <div id="lt" class="abs"><span>Later.</span></div>
        <div class="big abs hd" id="h3a">Not the <em>whole</em> thing.</div>
        <div class="big abs hd" id="h3b">Just <em>5 minutes</em>.</div>
        <div id="ring"><svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="45" fill="none" stroke="#22393f" stroke-width="5"/><circle id="rc" cx="50" cy="50" r="45" fill="none" stroke="#d08a5c" stroke-width="5" stroke-linecap="round" stroke-dasharray="282.7" stroke-dashoffset="0"/></svg><div id="rn">5:00</div></div>
        <div class="big abs" id="t3b">Then you're allowed to stop.</div>
        <div class="big abs hd" id="h4">Make it <em>tiny</em>.</div>
        <div class="big abs hd" id="h5">Starting is the <em>hard</em> part.</div>
        {dims}{st}{lb}
        <div id="appt" class="abs">5-minute <em>routines</em></div>
        <div id="app" class="abs"><img class="f" src="assets/app/a0.jpg" alt="" /></div>
        <div class="big abs" id="q0">So tell me.</div>
        <div class="big abs" id="q1">What do you <em>put off</em> the most?</div>
'''
js='''      tl.set(["#tw", ".sl", ".big", "#n11", "#hr", "#lt", "#ring", ".st", ".sx", "#appt", "#app", "#ov2", ".ovx"], { opacity: 0 }, 0);
      // s01: iş dağı (ilk karede hazır)
      tl.set(["#tw", ".sl"], { opacity: 1 }, 0);
      tl.fromTo(".sl", { y: -60 }, { y: 0, duration: 0.25, stagger: 0.03, ease: "power2.out", immediateRender: false }, 0);
      pop("#h1", C.mess - 0.2);
      pop("#n11", C.eleven - 0.1);
      hide(["#h1", "#n11"], C.s02 - 0.1);
      // s02: bir saat gibi geliyor, sonra
      pop("#h2", C.clean - 0.15);
      pop("#hr", C.hour - 0.3);
      tl.to("#tw", { rotation: 2.5, duration: 0.5, yoyo: true, repeat: 3, ease: "sine.inOut" }, C.hour);
      tl.fromTo("#lt", { opacity: 0, scale: 1.8, rotation: -8 }, { opacity: 1, scale: 1, rotation: -8, duration: 0.22, ease: "power3.in", immediateRender: false }, C.later - 0.05);
      hide(["#h2", "#hr", "#lt"], C.s03 - 0.1);
      tl.to("#tw", { opacity: 0.12, duration: 0.4 }, C.s03 - 0.1);
      // s03: 5 dakika söz ver
      pop("#h3a", C.whole - 0.4);
      hide(["#h3a"], C.promise - 0.2); pop("#h3b", C.promise - 0.1);
      tl.to("#tw", { opacity: 0, duration: 0.3 }, C.promise - 0.2);
      tl.fromTo("#ring", { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.6)", immediateRender: false }, C.five - 0.1);
      const rt = { v: 300 };
      tl.to(rt, { v: 0, duration: C.stop - C.five, ease: "power2.in", onUpdate: () => { const s = Math.round(rt.v); $("#rn").textContent = Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0"); } }, C.five);
      tl.fromTo("#rc", { strokeDashoffset: 0 }, { strokeDashoffset: 282.7, duration: C.stop - C.five, ease: "power2.in", immediateRender: false }, C.five);
      pop("#t3b", C.stop - 0.5);
      hide(["#h3b", "#ring", "#t3b"], C.s04 - 0.15);
      // s04: üç basamak taşı
      pop("#h4", C.tiny - 0.3);
      [["#st0", "#x1", C.throw], ["#st1", "#x2", C.stack], ["#st2", "#x3", C.put]].forEach(([s, x, t]) => {
        tl.fromTo(s, { opacity: 0, scale: 0.5 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)", immediateRender: false }, t - 0.1);
        tl.fromTo(x, { opacity: 0, x: -20 }, { opacity: 1, x: 0, duration: 0.3, immediateRender: false }, t);
      });
      // s05: başlamak zor kısım
      hide(["#h4"], C.s05 - 0.1); pop("#h5", C.s05);
      tl.fromTo(".st.dim", { opacity: 0, scale: 0.5 }, { opacity: 0.9, scale: 1, duration: 0.35, stagger: 0.25, immediateRender: false }, C.moving - 0.2);
      hide(["#h5", ".st", ".sx"], C.s06 - 0.8);
      // s06-s07: gerçek ekran kaydı
      tl.fromTo("#appt", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.s06 - 0.45);
      tl.fromTo("#app", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false }, C.s06 - 0.75);
      tl.set("#ov2", { opacity: 1 }, C.s06 - 0.4);
      dot("#tp0", C.start6 - 0.1);
      tl.to("#appt", { opacity: 0, duration: 0.2 }, C.s07 - 0.2);
      tl.fromTo("#appt2", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.s07 - 0.05);
      dot("#tp1", C.step7 - 0.1); dot("#tp2", C.step7 + 0.7); dot("#tp3", C.step7 + 1.49);
      tl.set(["#app", "#ov2"], { opacity: 0 }, C.s08 - 0.3); tl.to("#appt2", { opacity: 0, duration: 0.2 }, C.s08 - 0.3);
      // s08: soru, dağ geri gelir
      tl.set(".sl", { opacity: 1 }, C.s08 - 0.3);
      tl.set("#tw", { scale: 0.6 }, C.s08 - 0.3); tl.fromTo("#tw", { opacity: 0 }, { opacity: 0.22, duration: 0.5, immediateRender: false }, C.s08 - 0.3);
      pop("#q0", C.s08 - 0.2);
      pop("#q1", C.what8 - 0.15);
'''
out='/home/user/Vocabigo/stuckflow/v15/index.html'
page(vars_,fix,css,scene,js,'A focus tool. Not medical advice.',out)
h=open(out).read()
import re as _r
h=_r.sub(r'      #endcard \{.*?#endcard \.d \{[^\n]*\n', '''      #endcard { background: linear-gradient(170deg, #0f2329 0%, #0a171b 60%, #13211f 100%); opacity: 0; color: var(--fg); }
      #endcard .hdr { position: absolute; left: 0; right: 0; top: 250px; display: flex; align-items: center; justify-content: center; gap: 30px; }
      #endcard .lg { width: 150px; height: 150px; border-radius: 34px; background: url(assets/endcard/logo.png) center/cover; box-shadow: 0 18px 44px rgba(0,0,0,.45); flex: none; }
      #endcard .w { font-size: 112px; font-weight: 800; letter-spacing: -0.05em; }
      #endcard .w b { color: var(--a1); font-weight: 800; }
      #endcard .rg { position: absolute; left: 340px; top: 520px; width: 400px; height: 400px; }
      #endcard .rg svg { width: 400px; height: 400px; transform: rotate(-90deg); }
      #endcard .rg span { position: absolute; left: 0; right: 0; top: 140px; text-align: center; font-size: 104px; font-weight: 800; letter-spacing: -0.03em; font-variant-numeric: tabular-nums; }
      #endcard .tg { position: absolute; left: 80px; right: 80px; top: 990px; text-align: center; font-size: 82px; font-weight: 800; line-height: 1.05; letter-spacing: -0.035em; }
      #endcard .tg b { color: var(--a1); font-weight: 800; }
      #endcard .badges { position: absolute; left: 0; right: 0; top: 1240px; display: flex; gap: 22px; justify-content: center; }
      #endcard .as { width: 440px; height: 146px; display: block; }
      #endcard .gp { width: 420px; height: 146px; border-radius: 18px; border: 3px solid #a6a6a6; background: #000 url(assets/endcard/googleplay.png) center/contain no-repeat; }
      #endcard .d { position: absolute; left: 80px; right: 80px; top: 1430px; text-align: center; font-size: 34px; font-weight: 600; color: var(--mute); }
''', h, count=1, flags=_r.S)
h=_r.sub(r'(<div id="endcard"[^>]*>).*?(<div class="badges">)', lambda m: m.group(1)+'''
        <div class="hdr"><div class="lg"></div><div class="w">Stuck<b>Flow</b></div></div>
        <div class="rg"><svg viewBox="0 0 100 100"><circle cx="50" cy="50" r="45" fill="none" stroke="#22393f" stroke-width="4"/><circle id="erc" cx="50" cy="50" r="45" fill="none" stroke="#d08a5c" stroke-width="4" stroke-linecap="round" stroke-dasharray="282.7" stroke-dashoffset="282.7"/></svg><span>5:00</span></div>
        <div class="tg">Five minutes is<br/><b>enough to start.</b></div>
        '''+m.group(2), h, count=1, flags=_r.S)
h=_r.sub(r'      tl\.from\("#endcard \.lg".*?\n.*?\n.*?\n.*?#endcard \.f span.*?\n', '''      tl.from("#endcard .hdr", { y: -40, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 0.05);
      tl.fromTo("#erc", { strokeDashoffset: 282.7 }, { strokeDashoffset: 0, duration: 1.1, ease: "power2.out", immediateRender: false }, C.end + 0.2);
      tl.from("#endcard .rg span", { scale: 0.7, opacity: 0, duration: 0.35, ease: "back.out(2)" }, C.end + 0.3);
      tl.from("#endcard .tg", { y: 40, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 0.5);
''', h, count=1, flags=_r.S)
vids='''      <video id="vA" class="vid" src="assets/app/rout.mp4" muted playsinline data-start="20" data-duration="5" data-media-start="1" data-track-index="3"></video>
      <video id="vB" class="vid" src="assets/app/rout.mp4" muted playsinline data-start="25" data-duration="5" data-media-start="5" data-track-index="4"></video>
      <div id="ov2" class="clip" data-start="0" data-duration="36" data-track-index="6">
        <div class="tp" id="tp0" style="left:540px;top:978px"></div>
        <div class="tp" id="tp1" style="left:219px;top:595px"></div>
        <div class="tp" id="tp2" style="left:219px;top:712px"></div>
        <div class="tp" id="tp3" style="left:219px;top:830px"></div>
        <div id="appt2" class="ovx">Tick, tick, <em>done</em>.</div>
      </div>
'''
h=h.replace('      <div id="endcard"',vids+'      <div id="endcard"',1)
h=h.replace('    </style>','''      .vid { position: absolute; left: 90px; top: 290px; width: 900px; height: 1246px; border-radius: 36px; border: 2px solid var(--frame); }
      #ov2 .tp { z-index: 2; }
      .msk { position: absolute; left: 92px; width: 896px; border-radius: 0 0 34px 34px; background: #071113; }
      #appt2 { position: absolute; left: 70px; right: 70px; top: 160px; font-size: 76px; font-weight: 800; letter-spacing: -0.04em; color: var(--fg); }
      #appt2 em { font-style: normal; color: var(--a1); }
    </style>''',1)
open(out,'w').write(h)
