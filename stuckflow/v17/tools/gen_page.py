import sys; sys.path.insert(0,'/tmp/claude-0/s/642683015047/scratchpad/gen'); from common import page
vars_='--bg: #12161d; --fg: #f4efe8; --a1: #f2a48a; --a2: #a9c6d8; --card: #1a2029; --line: #2a323d; --mute: #9aa5b1; --frame: rgba(244,239,232,.24);'
fix=[('#25374a','#1f2733'),('#0a0e13','#0d1015'),('var(--steel)','var(--a1)'),('var(--ice); color: #0e1318','var(--fg); color: #12161d'),('#8ea2b4','#9aa5b1'),('rgba(6,9,13,.92)','rgba(14,17,23,.92)'),('#2a3947','#2a323d')]
dec=[("What to wear?",90,560,-4),("Shower first?",600,600,3),("Coffee?",150,720,2),("Reply now?",560,760,-3),("Which task?",100,880,3),("Breakfast?",620,900,-2),("Check messages?",80,1030,-1),("Charge phone?",600,1070,4),("Socks?",380,1160,-5)]
chips=''.join(f'<div class="dc" data-layout-allow-overlap id="dc{i}" style="left:{x}px;top:{y}px;transform:rotate({r}deg)">{t}</div>' for i,(t,x,y,r) in enumerate(dec))
ICON={'water':'<path d="M24 6c6 9 12 15 12 22a12 12 0 0 1-24 0c0-7 6-13 12-22z"/>',
'cur':'<rect x="8" y="8" width="32" height="32" rx="3"/><path d="M8 8c4 8 4 22 0 32M40 8c-4 8-4 22 0 32M24 8v32"/>',
'task':'<circle cx="24" cy="24" r="15"/><circle cx="24" cy="24" r="8"/><circle cx="24" cy="24" r="1.5" fill="currentColor"/>'}
slots=''
for i,(k,lab) in enumerate([('water','Water'),('cur','Curtains'),('task','One task')]):
    x=95+i*310
    slots+=f'<div class="sl" id="sl{i}" style="left:{x}px"><div class="sn">{i+1}</div><svg class="si" id="si{i}" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round">{ICON[k]}</svg><div class="sx" id="sx{i}">{lab}</div><div class="ck" id="ck{i}">✓</div></div>'
css='''      #al { left: 0; right: 0; top: 330px; text-align: center; font-size: 280px; font-weight: 800; letter-spacing: -0.06em; line-height: 1; color: var(--fg); font-variant-numeric: tabular-nums; }
      #als { left: 0; right: 0; top: 640px; text-align: center; font-size: 52px; font-weight: 700; color: var(--mute); opacity: 0; }
      #als b { color: var(--a1); }
      #h1a { top: 900px; text-align: center; font-size: 120px; }
      #h1b { top: 1030px; text-align: center; font-size: 120px; }
      .ch { position: absolute; padding: 20px 36px; border-radius: 26px; background: var(--card); border: 2px solid var(--line); font-size: 54px; font-weight: 700; opacity: 0; }
      #cliff { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; opacity: 0; }
      #clT { left: 0; right: 0; top: 230px; text-align: center; font-size: 96px; }
      #me { position: absolute; left: 196px; top: 1452px; width: 30px; height: 30px; border-radius: 50%; background: var(--a1); box-shadow: 0 0 30px rgba(242,164,138,.8); opacity: 0; }
      .hd { left: 70px; right: 70px; top: 230px; font-size: 104px; }
      .dc { position: absolute; padding: 18px 32px; border-radius: 22px; background: #202733; border: 2px solid #343e4b; font-size: 46px; font-weight: 700; white-space: nowrap; opacity: 0; }
      #ld { position: absolute; left: 140px; right: 140px; top: 1330px; opacity: 0; }
      #ld .t { font-size: 46px; font-weight: 700; color: var(--mute); margin-bottom: 18px; }
      #ld .t b { color: var(--a2); }
      #ld .b { height: 22px; border-radius: 11px; background: var(--line); overflow: hidden; }
      #ld .b i { display: block; height: 100%; width: 4%; background: var(--a2); border-radius: 11px; }
      .sl { position: absolute; top: 720px; width: 270px; height: 330px; border-radius: 34px; border: 3px dashed #3a4452; opacity: 0; }
      .sn { position: absolute; left: 22px; top: 18px; font-size: 40px; font-weight: 800; color: var(--mute); }
      .si { position: absolute; left: 75px; top: 70px; width: 120px; height: 120px; color: var(--a1); opacity: 0; }
      .sx { position: absolute; left: 0; right: 0; top: 220px; text-align: center; font-size: 46px; font-weight: 800; opacity: 0; }
      .ck { position: absolute; right: -16px; top: -16px; width: 64px; height: 64px; border-radius: 50%; background: var(--a1); color: #12161d; font-size: 40px; font-weight: 800; display: flex; align-items: center; justify-content: center; opacity: 0; }
      #rule { left: 0; right: 0; top: 1110px; text-align: center; font-size: 54px; font-weight: 700; color: var(--a2); opacity: 0; }
      #nt { top: 1250px; text-align: center; font-size: 96px; }
      #appt { top: 140px; }
      #app { left: 174px; width: 732px; top: 250px; height: 1300px; }
      #app img { width: 732px; }
      #q0 { top: 330px; text-align: center; font-size: 64px; font-weight: 700; color: var(--mute); }
      #q1 { top: 440px; text-align: center; font-size: 108px; line-height: 1.04; }
      #cb { position: absolute; left: 400px; top: 1020px; width: 280px; height: 170px; border-radius: 50px; background: var(--card); border: 3px solid var(--a1); opacity: 0; display: flex; align-items: center; justify-content: center; gap: 22px; }
      #cb i { width: 26px; height: 26px; border-radius: 50%; background: var(--a1); display: block; }
      #cb::after { content: ""; position: absolute; left: 60px; bottom: -28px; border: 16px solid transparent; border-top: 16px solid var(--a1); border-left: 16px solid var(--a1); }
'''
CLIFF='M0,1920 L0,1500 L150,1490 L260,1460 L330,1120 L380,980 L430,700 L470,560 L540,500 L640,470 L760,480 L860,450 L1080,430 L1080,1920 Z'
scene=f'''        <div class="abs" id="al">7:40</div>
        <div id="als" class="abs">Alarm: <b>7:00</b> · snoozed 4×</div>
        <div class="big abs" id="h1a">Awake.</div>
        <div class="big abs" id="h1b"><em>Not started.</em></div>
        <div class="ch" id="c0" style="left:110px;top:520px">Phone in hand</div>
        <div class="ch" id="c1" style="left:560px;top:700px">Ceiling</div>
        <div class="ch" id="c2" style="left:200px;top:880px">+5 minutes</div>
        <svg id="cliff" viewBox="0 0 1080 1920"><defs><linearGradient id="cg" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2c3542"/><stop offset="1" stop-color="#151a22"/></linearGradient></defs><path d="{CLIFF}" fill="url(#cg)"/><path d="M0,1500 L150,1490 L260,1460" fill="none" stroke="#f2a48a" stroke-width="3" opacity=".5"/><text x="700" y="900" fill="#3c4757" font-family="Plus Jakarta Sans" font-weight="800" font-size="96" text-anchor="middle" letter-spacing="8">MORNING</text></svg>
        <div id="me"></div>
        <div class="big abs" id="clT">…feels like a <em>cliff</em>.</div>
        <div class="big abs hd" id="h3">You're not <em>lazy</em>.</div>
        {chips}
        <div id="ld"><div class="t">Brain: <b>loading…</b></div><div class="b"><i id="ldb"></i></div></div>
        <div class="big abs hd" id="h4">Take the <em>decisions</em> away.</div>
        {slots}
        <div id="rule" class="abs">Same moves · Same order · Every day</div>
        <div class="big abs" id="nt">No thinking.</div>
        <div id="appt" class="abs">Set it <em>once</em>.</div>
        <div id="app" class="abs"><img class="f" src="assets/app/a0.jpg" alt="" /></div>
        <div class="big abs" id="q0">Be honest.</div>
        <div class="big abs" id="q1">What's the first thing you do after your <em>alarm</em>?</div>
        <div id="cb"><i></i><i></i><i></i></div>
'''
js='''      tl.set([".big", "#als", ".ch", "#cliff", "#me", ".dc", "#ld", ".sl", ".si", ".sx", ".ck", "#rule", "#appt", "#app", "#cb", "#ov2", ".ovx"], { opacity: 0 }, 0);
      // s01: ertelenmiş alarm (ilk karede saat hazır)
      tl.fromTo("#al", { scale: 1.05 }, { scale: 1, duration: 0.6, ease: "power2.out", immediateRender: false }, 0);
      tl.to("#al", { x: 8, duration: 0.04, yoyo: true, repeat: 5 }, 0.05);
      pop("#als", C.forty - 0.2);
      pop("#h1a", C.awake - 0.15);
      pop("#h1b", C.cant - 0.1);
      hide(["#al", "#als", "#h1a", "#h1b"], C.s02 - 0.1);
      // s02: telefon, tavan, 5 dakika daha; sabah bir uçurum
      pop("#c0", C.phone - 0.15, { rotation: -3 }); pop("#c1", C.ceiling - 0.15, { rotation: 3 }); pop("#c2", C.five2 - 0.15, { rotation: -2 });
      hide(["#c0", "#c1", "#c2"], C.whole - 0.3);
      tl.fromTo("#cliff", { opacity: 0, y: 500 }, { opacity: 1, y: 0, duration: 0.9, ease: "power3.out", immediateRender: false }, C.whole - 0.3);
      tl.fromTo("#me", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.whole + 0.4);
      pop("#clT", C.cliff - 0.25);
      hide(["#cliff", "#me", "#clT"], C.s03 - 0.1);
      // s03: tembel değilsin; küçük kararlar yığını, beyin yükleniyor
      pop("#h3", C.lazy - 0.3);
      tl.fromTo(".dc", { opacity: 0, y: -260 }, { opacity: 1, y: 0, duration: 0.35, stagger: 0.12, ease: "bounce.out", immediateRender: false }, C.pile - 0.1);
      tl.fromTo("#ld", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.brain - 0.2);
      tl.fromTo("#ldb", { width: "4%" }, { width: "14%", duration: 1.2, ease: "power1.out", immediateRender: false }, C.brain);
      // s04: kararları kaldır; aynı üç hareket
      hide(["#h3", "#ld"], C.s04 - 0.1);
      tl.to(".dc", { opacity: 0, x: 900, duration: 0.5, stagger: 0.03, ease: "power2.in" }, C.away - 0.3);
      pop("#h4", C.s04 + 0.05);
      tl.fromTo(".sl", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.35, stagger: 0.12, immediateRender: false }, C.pick - 0.1);
      tl.fromTo("#rule", { opacity: 0 }, { opacity: 1, duration: 0.4, immediateRender: false }, C.same - 0.1);
      tl.to(".sl", { borderColor: "#f2a48a", duration: 0.25, stagger: 0.15, yoyo: true, repeat: 1 }, C.order);
      // s05: su, perde, tek iş
      hide(["#h4"], C.s05 - 0.15);
      [["#si0", "#sx0", "#ck0", "#sl0", C.water], ["#si1", "#sx1", "#ck1", "#sl1", C.curtains], ["#si2", "#sx2", "#ck2", "#sl2", C.one5]].forEach(([i, x, k, s, t]) => {
        tl.fromTo([i, x], { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)", immediateRender: false }, t - 0.05);
        tl.to(s, { borderStyle: "solid", borderColor: "#f2a48a", background: "rgba(242,164,138,.08)", duration: 0.25 }, t - 0.05);
        tl.fromTo(k, { opacity: 0, scale: 0.3 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2.5)", immediateRender: false }, t + 0.25);
      });
      pop("#nt", C.nothink - 0.15);
      tl.to("#nt", { opacity: 0, duration: 0.2 }, C.next5 - 0.25);
      tl.to(".ck", { scale: 1.3, duration: 0.15, yoyo: true, repeat: 1, stagger: 0.08 }, C.next5);
      hide([".sl", "#rule"], C.s06 - 0.8);
      // s06-s07: gerçek ekran kaydı (dokunuş anları video özniteliklerinden hesaplanır)
      const vt = (id, src) => { const v = document.getElementById(id); return +v.dataset.start + (src + 3 - +v.dataset.mediaStart); };
      tl.fromTo("#appt", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.s06 - 0.5);
      tl.fromTo("#app", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false }, C.s06 - 0.75);
      tl.set("#ov2", { opacity: 1 }, C.s06 - 0.5);
      dot("#tpe", vt("vA", 1.218) - 0.1); dot("#tpt", vt("vA", 2.677) - 0.1); dot("#tps", vt("vA", 3.999) - 0.1);
      tl.fromTo("#shm", { opacity: 0 }, { opacity: 1, duration: 0.25, immediateRender: false }, vt("vA", 1.218) + 0.15); tl.to("#shm", { opacity: 0, duration: 0.2 }, vt("vA", 3.999) + 0.05);
      tl.to("#appt", { opacity: 0, duration: 0.2 }, C.s07 - 0.2);
      tl.fromTo("#appt2", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.s07 - 0.05);
      dot("#tp1", vt("vB", 8.093) - 0.1); dot("#tp2", vt("vB", 8.878) - 0.1); dot("#tp3", vt("vB", 9.66) - 0.1);
      tl.set(["#app", "#ov2"], { opacity: 0 }, C.s08 - 0.3); tl.to("#appt2", { opacity: 0, duration: 0.2 }, C.s08 - 0.3);
      // s08: yorum çağrısı
      pop("#q0", C.s08 - 0.2);
      pop("#q1", C.what8 - 0.15);
      tl.fromTo("#cb", { opacity: 0, scale: 0.5 }, { opacity: 1, scale: 1, duration: 0.35, ease: "back.out(2)", immediateRender: false }, C.comments - 0.4);
      tl.to("#cb i", { y: -14, duration: 0.2, stagger: 0.12, yoyo: true, repeat: 3, ease: "sine.inOut" }, C.comments - 0.1);
'''
out='/home/user/Vocabigo/stuckflow/v17/index.html'
page(vars_,fix,css,scene,js,'A focus tool. Not medical advice.',out)
h=open(out).read()
import re as _r
h=_r.sub(r'      #endcard \{.*?#endcard \.d \{[^\n]*\n', '''      #endcard { background: linear-gradient(180deg, #12161d 0%, #1b2029 55%, #2a2230 100%); opacity: 0; color: var(--fg); }
      #endcard .lg { position: absolute; left: 460px; top: 230px; width: 160px; height: 160px; border-radius: 38px; background: url(assets/endcard/logo.png) center/cover; box-shadow: 0 18px 44px rgba(0,0,0,.45); }
      #endcard .w { position: absolute; left: 0; right: 0; top: 420px; text-align: center; font-size: 112px; font-weight: 800; letter-spacing: -0.05em; }
      #endcard .w b { color: var(--a1); font-weight: 800; }
      #endcard .tg { position: absolute; left: 60px; right: 60px; top: 640px; text-align: center; font-size: 96px; font-weight: 800; line-height: 1.02; letter-spacing: -0.04em; }
      #endcard .tg b { color: var(--a1); font-weight: 800; }
      #endcard .hz { position: absolute; left: 0; right: 0; top: 880px; height: 260px; overflow: hidden; border-bottom: 3px solid rgba(242,164,138,.55); }
      #endcard .sun { position: absolute; left: 370px; top: 90px; width: 340px; height: 340px; border-radius: 50%; background: radial-gradient(circle at 50% 40%, #ffd2b8, #f2a48a 55%, #d9806a); box-shadow: 0 0 120px rgba(242,164,138,.55); }
      #endcard .badges { position: absolute; left: 0; right: 0; top: 1230px; display: flex; gap: 22px; justify-content: center; }
      #endcard .as { width: 440px; height: 146px; display: block; }
      #endcard .gp { width: 420px; height: 146px; border-radius: 18px; border: 3px solid #a6a6a6; background: #000 url(assets/endcard/googleplay.png) center/contain no-repeat; }
      #endcard .d { position: absolute; left: 80px; right: 80px; top: 1420px; text-align: center; font-size: 34px; font-weight: 600; color: var(--mute); }
''', h, count=1, flags=_r.S)
h=_r.sub(r'(<div id="endcard"[^>]*>).*?(<div class="badges">)', lambda m: m.group(1)+'''
        <div class="lg"></div>
        <div class="w">Stuck<b>Flow</b></div>
        <div class="tg">Start with<br/><b>one tick.</b></div>
        <div class="hz"><div class="sun"></div></div>
        '''+m.group(2), h, count=1, flags=_r.S)
h=_r.sub(r'      tl\.from\("#endcard \.lg".*?\n.*?\n.*?\n.*?#endcard \.f span.*?\n', '''      tl.from("#endcard .lg", { y: -30, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 0.05);
      tl.from("#endcard .w", { y: -20, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 0.12);
      tl.from("#endcard .tg", { y: 30, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 0.3);
      tl.fromTo("#endcard .sun", { y: 260 }, { y: 0, duration: 1.6, ease: "power2.out", immediateRender: false }, C.end + 0.2);
''', h, count=1, flags=_r.S)
vids='''      <video id="vA" class="vid" src="assets/app/morning.mp4" muted playsinline data-start="20" data-duration="5" data-media-start="1" data-track-index="3"></video>
      <video id="vB" class="vid" src="assets/app/morning.mp4" muted playsinline data-start="25" data-duration="5" data-media-start="5" data-track-index="4"></video>
      <div id="ov2" class="clip" data-start="0" data-duration="36" data-track-index="6">
        <div id="shm" class="ovx" style="position:absolute;left:176px;top:252px;width:728px;height:162px;border-radius:34px 34px 0 0;background:#0b0f12"></div>
        <div class="tp" id="tpe" style="left:795px;top:508px"></div>
        <div class="tp" id="tpt" style="left:720px;top:807px"></div>
        <div class="tp" id="tps" style="left:540px;top:1478px"></div>
        <div class="tp" id="tp1" style="left:279px;top:637px"></div>
        <div class="tp" id="tp2" style="left:279px;top:733px"></div>
        <div class="tp" id="tp3" style="left:279px;top:829px"></div>
        <div id="appt2" class="ovx">Gentle <em>nudge</em>. Then tick.</div>
      </div>
'''
h=h.replace('      <div id="endcard"',vids+'      <div id="endcard"',1)
h=h.replace('    </style>','''      .vid { position: absolute; left: 174px; top: 250px; width: 732px; height: 1300px; border-radius: 36px; border: 2px solid var(--frame); }
      #ov2 .tp { z-index: 2; }
      #appt2 { position: absolute; left: 70px; right: 70px; top: 140px; font-size: 76px; font-weight: 800; letter-spacing: -0.04em; color: var(--fg); }
      #appt2 em { font-style: normal; color: var(--a1); }
    </style>''',1)
open(out,'w').write(h)
