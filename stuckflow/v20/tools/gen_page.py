import sys; sys.path.insert(0,'/tmp/claude-0/s/642683015047/scratchpad/gen'); from common import page
vars_='--bg: #140c10; --fg: #f3ece8; --a1: #e8b4a0; --a2: #8fd3c7; --card: #21151b; --line: #36242c; --mute: #b09ea6; --frame: rgba(243,236,232,.22);'
fix=[('#25374a','#2a1b22'),('#0a0e13','#0e080b'),('var(--steel)','var(--a1)'),('var(--ice); color: #0e1318','var(--fg); color: #140c10'),('#8ea2b4','#b09ea6'),('rgba(6,9,13,.92)','rgba(20,12,16,.92)'),('#2a3947','#36242c')]
N=[("report","Report","▤",300,760),("desk","Desk","◳",780,640),("inbox","Inbox","✉",770,980),("search","Search","⌕",300,1170),("video","Video: ???","▶",720,1370)]
nodes=''.join(f'<div class="nd" id="n_{k}" style="left:{x-150}px;top:{y-60}px"><i>{ic}</i>{t}</div>' for k,t,ic,x,y in N)
segs=''.join(f'<line class="sg" id="sg{i}" x1="{N[i][3]}" y1="{N[i][4]}" x2="{N[i+1][3]}" y2="{N[i+1][4]}"/>' for i in range(4))
css='''      #web { position: absolute; left: 0; top: 0; width: 1080px; height: 1920px; }
      .sg { stroke: #e8b4a0; stroke-width: 4; stroke-dasharray: 700; stroke-dashoffset: 700; opacity: .7; }
      .nd { position: absolute; width: 300px; height: 120px; border-radius: 30px; background: var(--card); border: 2px solid var(--line); display: flex; align-items: center; gap: 20px; padding: 0 30px; font-size: 50px; font-weight: 800; letter-spacing: -0.02em; opacity: 0; }
      .nd i { font-style: normal; font-size: 44px; color: var(--a1); width: 50px; text-align: center; }
      #n_report { opacity: 1; border-color: var(--a1); }
      #orb { position: absolute; left: 0; top: 0; width: 56px; height: 56px; margin: -28px 0 0 -28px; border-radius: 50%; background: radial-gradient(circle at 40% 35%, #fff4ee, #e8b4a0 55%, #b9775f); box-shadow: 0 0 40px 12px rgba(232,180,160,.55); }
      #t10 { position: absolute; left: 90px; top: 380px; padding: 12px 26px; border-radius: 18px; background: rgba(232,180,160,.15); color: var(--a1); font-size: 44px; font-weight: 800; opacity: 0; }
      #h1 { top: 230px; font-size: 104px; }
      #h0 { left: 70px; right: 70px; top: 230px; font-size: 104px; font-weight: 800; line-height: 1; letter-spacing: -0.045em; }
      #h0 em { font-style: normal; color: var(--a1); }
      #h3 { top: 230px; font-size: 112px; line-height: 1.02; }
      #h4 { top: 230px; font-size: 100px; line-height: 1.02; }
      #doc { position: absolute; left: 150px; right: 150px; top: 560px; height: 560px; border-radius: 34px; background: var(--card); border: 2px solid var(--line); padding: 44px 50px; opacity: 0; }
      #doc .tt { font-size: 50px; font-weight: 800; margin-bottom: 34px; }
      #doc .ln { height: 22px; border-radius: 11px; background: #3a2830; margin-bottom: 26px; }
      #doc .pb { position: absolute; left: 50px; right: 50px; bottom: 50px; height: 22px; border-radius: 11px; background: #3a2830; overflow: hidden; }
      #pbf { height: 100%; width: 40%; background: var(--a2); border-radius: 11px; }
      #pbt { position: absolute; right: 50px; bottom: 84px; font-size: 40px; font-weight: 800; color: var(--a2); }
      #pin { position: absolute; left: 330px; top: 268px; display: flex; align-items: center; gap: 14px; font-size: 36px; font-weight: 800; color: var(--a1); white-space: nowrap; }
      #pin i { width: 28px; height: 28px; border-radius: 50% 50% 50% 0; transform: rotate(-45deg); background: var(--a1); display: block; }
      #wh { left: 0; right: 0; top: 1190px; text-align: center; font-size: 96px; }
      #nt { position: absolute; left: 230px; right: 230px; top: 1310px; padding: 30px 36px; border-radius: 28px; background: #2c1c24; border: 2px solid var(--a1); font-size: 44px; font-weight: 800; display: flex; align-items: center; gap: 20px; opacity: 0; }
      #h5 { top: 230px; font-size: 112px; }
      #bm { position: absolute; left: 130px; right: 130px; top: 560px; height: 470px; border-radius: 34px; background: var(--card); border: 2px solid var(--line); padding: 54px 56px; opacity: 0; }
      #bm .k { font-size: 34px; font-weight: 800; letter-spacing: .12em; color: var(--mute); }
      #bm .v { font-size: 62px; font-weight: 800; letter-spacing: -0.03em; margin: 10px 0 40px; }
      #bm .st { border-radius: 24px; border: 3px solid var(--line); padding: 22px 28px; margin-top: 14px; }
      #bm .st .v { margin: 6px 0 0; font-size: 56px; color: var(--a2); }
      #rib { position: absolute; right: 60px; top: -14px; width: 90px; height: 150px; }
      #lr { position: absolute; left: 905px; top: 700px; width: 160px; height: 160px; margin: -80px 0 0 -80px; border-radius: 50%; border: 5px solid var(--a2); opacity: 0; }
      #appt { top: 120px; }
      #app { left: 224px; width: 632px; top: 230px; height: 1330px; }
      #app img { width: 632px; }
      #h8 { left: 0; right: 0; top: 260px; font-size: 130px; text-align: center; }
      #svb { position: absolute; left: 370px; top: 520px; width: 340px; height: 340px; opacity: 0; }
      #svs { left: 90px; right: 90px; top: 960px; text-align: center; font-size: 60px; font-weight: 700; color: var(--mute); opacity: 0; line-height: 1.2; }
      #svs b { color: var(--a2); }
'''
scene=f'''        <svg id="web" viewBox="0 0 1080 1920">{segs}</svg>
        {nodes}
        <div id="t10">+10 min</div>
        <div class="abs" id="h0">You opened the <em>report</em>.</div>
        <div class="big abs" id="h1">Ten minutes <em>later…</em></div>
        <div class="big abs" id="h3">Why does your brain keep <em>jumping ship</em>?</div>
        <div class="big abs" id="h4">Every switch <em>drops</em> your place.</div>
        <div id="doc"><div class="tt">Report intro</div><div class="ln" style="width:94%"></div><div class="ln" style="width:80%"></div><div class="ln" style="width:52%"></div><div id="pin"><i></i>you were here</div><div id="pbt">40%</div><div class="pb"><div id="pbf"></div></div></div>
        <div class="big abs" id="wh">Where was I?</div>
        <div id="nt">🔔 New notification</div>
        <div class="big abs" id="h5">Leave a <em>bookmark</em>.</div>
        <div id="bm"><svg id="rib" viewBox="0 0 90 150"><path d="M0 0 H90 V150 L45 112 L0 150 Z" fill="#e8b4a0"/></svg><div class="k">TASK</div><div class="v">Write the report intro</div><div class="st" id="bst"><div class="k">CURRENT STEP</div><div class="v">Write 3 bullet points</div></div></div>
        <div id="lr"></div>
        <div id="appt" class="abs">Task and step, <em>pinned.</em></div>
        <div id="app" class="abs"><img class="f" src="assets/app/a0.jpg" alt="" /></div>
        <div class="big abs" id="h8">Watch it <em>again</em>.</div>
        <svg id="svb" viewBox="0 0 340 340"><circle id="svp" cx="170" cy="170" r="140" fill="none" stroke="#e8b4a0" stroke-width="14" stroke-linecap="round" stroke-dasharray="760 880" transform="rotate(-80 170 170)"/><path id="sva" d="M236 22 L296 52 L240 96" fill="none" stroke="#e8b4a0" stroke-width="14" stroke-linecap="round" stroke-linejoin="round"/><text id="svn" x="170" y="205" text-anchor="middle" font-size="110" font-weight="800" fill="#8fd3c7">0</text></svg>
        <div class="abs" id="svs">How many times did you<br/><b>almost scroll away?</b></div>
        <div id="orb"></div>
'''
P={k:(x,y) for k,_,_,x,y in N}
import json as _j
js='      const P = '+_j.dumps({k:list(v) for k,v in P.items()})+';\n'+'''      tl.set([".big", ".nd:not(#n_report)", "#t10", "#doc", "#wh", "#nt", "#bm", "#lr", "#appt", "#app", "#svb", "#svs", "#ov2", ".ovx"], { opacity: 0 }, 0);
      tl.set("#orb", { x: P.report[0] + 110, y: P.report[1] - 62 }, 0);
      const hop = (k, t, d = 0.35) => tl.to("#orb", { x: P[k][0] + 110, y: P[k][1] - 62, duration: d, ease: "power2.inOut" }, t);
      const node = (k, t) => { tl.fromTo("#n_" + k, { opacity: 0, scale: 0.7 }, { opacity: 1, scale: 1, duration: 0.3, ease: "back.out(2)", immediateRender: false }, t); };
      const seg = (i, t) => tl.to("#sg" + i, { strokeDashoffset: 0, duration: 0.35, ease: "power2.inOut" }, t);
      // s01: dikkat küresi rapordan masaya zıplar (rapor kartı ve küre ilk karede hazır)
      tl.fromTo("#orb", { scale: 0.8 }, { scale: 1, duration: 0.5, ease: "sine.inOut", yoyo: true, repeat: 1 }, 0);
      tl.to("#h0", { opacity: 0, duration: 0.2 }, C.ten - 0.3);
      pop("#h1", C.ten - 0.15);
      tl.fromTo("#t10", { opacity: 0 }, { opacity: 1, duration: 0.3, immediateRender: false }, C.ten);
      node("desk", C.cleaning - 0.45); seg(0, C.cleaning - 0.4); hop("desk", C.cleaning - 0.35);
      tl.to("#n_report", { borderColor: "#36242c", duration: 0.2 }, C.cleaning - 0.3);
      // s02: gelen kutusu, arama, video; iz takımyıldız gibi büyür
      hide(["#h1", "#t10"], C.s02 - 0.1);
      node("inbox", C.inbox - 0.3); seg(1, C.inbox - 0.25); hop("inbox", C.inbox - 0.2);
      node("search", C.search - 0.3); seg(2, C.search - 0.25); hop("search", C.search - 0.2);
      node("video", C.video - 0.3); seg(3, C.video - 0.25); hop("video", C.video - 0.2);
      tl.to("#n_video", { filter: "blur(6px)", opacity: 0.5, duration: 0.6 }, C.forgotten - 0.2);
      // s03: neden sürekli gemiden atlıyor?
      tl.to([".nd", "#web"], { opacity: 0.22, duration: 0.3 }, C.s03 - 0.1);
      pop("#h3", C.s03 + 0.05);
      tl.to("#orb", { x: 940, y: 820, duration: 0.25, ease: "power2.inOut", yoyo: true, repeat: 3 }, C.jumping);
      // s04: her geçiş yerini düşürür; dönünce "neredeydim?"; ilerleme sıfırlanır; sıradaki dikkat dağıtıcı kazanır
      hide(["#h3", ".nd", "#web"], C.s04 - 0.15);
      tl.to("#orb", { x: 900, y: 640, duration: 0.4, ease: "power2.inOut" }, C.s04 - 0.15);
      pop("#h4", C.s04 + 0.05);
      tl.fromTo("#doc", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.s04);
      tl.to("#orb", { x: 1180, y: 300, duration: 0.35, ease: "power2.in" }, C.drops - 0.1);
      tl.to("#pin", { y: 160, rotation: 25, opacity: 0, duration: 0.5, ease: "power2.in" }, C.drops);
      tl.to("#doc", { x: 8, duration: 0.04, yoyo: true, repeat: 3 }, C.drops);
      tl.to("#orb", { x: 900, y: 640, duration: 0.4, ease: "power2.out" }, C.back4 - 0.2);
      pop("#wh", C.were - 0.5);
      tl.to("#pbf", { width: "0%", duration: 0.5, ease: "power2.in" }, C.restarting);
      tl.set("#pbt", { innerHTML: "0%" }, C.restarting + 0.45);
      hide(["#wh"], C.next4 - 0.3);
      tl.fromTo("#nt", { opacity: 0, y: 80 }, { opacity: 1, y: 0, duration: 0.35, ease: "back.out(1.6)", immediateRender: false }, C.next4 - 0.25);
      tl.to("#orb", { x: 860, y: 1365, duration: 0.4, ease: "power2.inOut" }, C.wins - 0.15);
      // s05: yer imi bırak; tek iş, tek adım; sürüklenince nereye ineceğini gösterir
      hide(["#h4", "#doc", "#nt"], C.s05 - 0.15);
      tl.to("#orb", { x: 980, y: 1500, duration: 0.4 }, C.s05 - 0.15);
      pop("#h5", C.s05 + 0.05);
      tl.fromTo("#bm", { opacity: 0, y: 40 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.s05 + 0.15);
      tl.fromTo("#rib", { y: -220, opacity: 0 }, { y: 0, opacity: 1, duration: 0.45, ease: "bounce.out", immediateRender: false }, C.bookmark - 0.15);
      tl.to("#bst", { borderColor: "#8fd3c7", boxShadow: "0 0 40px rgba(143,211,199,.35)", duration: 0.3 }, C.step5 - 0.15);
      tl.to("#orb", { x: 860, y: 1300, duration: 0.6, ease: "sine.inOut" }, C.drift5 - 0.6);
      tl.to("#orb", { x: 260, y: 1420, duration: 0.9, ease: "sine.inOut" }, C.drift5);
      tl.to("#orb", { x: 905, y: 700, duration: 0.7, ease: "power2.out" }, C.land5 - 0.75);
      tl.fromTo("#lr", { opacity: 0.9, scale: 0.4 }, { opacity: 0, scale: 1.8, duration: 0.7, ease: "power2.out", immediateRender: false }, C.land5 - 0.05);
      hide(["#h5", "#bm", "#orb"], C.s06 - 0.85);
      // s06-s07: gerçek ekran kaydı (dokunuş anları video özniteliklerinden hesaplanır)
      const vt = (id, src) => { const v = document.getElementById(id); return +v.dataset.start + (src + 3 - +v.dataset.mediaStart); };
      tl.fromTo("#appt", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.s06 - 0.5);
      tl.fromTo("#app", { opacity: 0, y: 60 }, { opacity: 1, y: 0, duration: 0.3, ease: "power2.out", immediateRender: false }, C.s06 - 0.75);
      tl.set("#ov2", { opacity: 1 }, C.s06 - 0.5);
      dot("#tsn", vt("vA", 1.365) - 0.1); dot("#ttk", vt("vA", 6.841) - 0.1); dot("#tno", vt("vA", 8.106) - 0.1); dot("#tmi", vt("vA", 8.975) - 0.1); dot("#tfo", vt("vA", 9.396) - 0.1);
      tl.to("#appt", { opacity: 0, duration: 0.2 }, C.s07 - 0.2);
      tl.fromTo("#appt2", { opacity: 0, y: -30 }, { opacity: 1, y: 0, duration: 0.3, immediateRender: false }, C.s07 - 0.05);
      tl.set(["#app", "#ov2"], { opacity: 0 }, C.s08 - 0.25); tl.to("#appt2", { opacity: 0, duration: 0.2 }, C.s08 - 0.25);
      // s08: tekrar izle; döngü oku döner, sayaç artar
      pop("#h8", C.s08 - 0.15);
      tl.fromTo("#svb", { opacity: 0, scale: 0.6 }, { opacity: 1, scale: 1, duration: 0.4, ease: "back.out(1.8)", immediateRender: false }, C.s08 + 0.05);
      tl.to("#svb", { rotation: 360, duration: 1.2, ease: "power2.inOut", svgOrigin: "170 170" }, C.watch8 + 0.4);
      ["1", "2", "3"].forEach((n, i) => tl.set("#svn", { textContent: n }, C.count8 + 0.25 + i * 0.4));
      tl.fromTo("#svs", { opacity: 0, y: 20 }, { opacity: 1, y: 0, duration: 0.35, immediateRender: false }, C.count8 - 0.1);
'''
out='/home/user/Vocabigo/stuckflow/v20/index.html'
page(vars_,fix,css,scene,js,'A focus tool. Not medical advice.',out)
h=open(out).read()
import re as _r
h=_r.sub(r'      #endcard \{.*?#endcard \.d \{[^\n]*\n', '''      #endcard { background: radial-gradient(ellipse at 50% 26%, #2a1820 0%, #140c10 62%); opacity: 0; color: var(--fg); }
      #endcard .rg { position: absolute; left: 540px; top: 440px; border-radius: 50%; border: 3px solid rgba(232,180,160,.45); }
      #endcard .eo { position: absolute; left: 512px; top: 412px; width: 56px; height: 56px; border-radius: 50%; background: radial-gradient(circle at 40% 35%, #fff4ee, #e8b4a0 55%, #b9775f); box-shadow: 0 0 40px 12px rgba(232,180,160,.55); }
      #endcard .tg { position: absolute; left: 60px; right: 60px; top: 720px; text-align: center; font-size: 128px; font-weight: 800; line-height: 1; letter-spacing: -0.05em; }
      #endcard .tg b { color: var(--a2); font-weight: 800; }
      #endcard .hdr { position: absolute; left: 0; right: 0; top: 1030px; display: flex; align-items: center; justify-content: center; gap: 22px; }
      #endcard .lg { width: 96px; height: 96px; border-radius: 24px; background: url(assets/endcard/logo.png) center/cover; box-shadow: 0 10px 28px rgba(0,0,0,.45); }
      #endcard .w { font-size: 72px; font-weight: 800; letter-spacing: -0.05em; }
      #endcard .w b { color: var(--a1); font-weight: 800; }
      #endcard .badges { position: absolute; left: 0; right: 0; top: 1230px; display: flex; gap: 22px; justify-content: center; }
      #endcard .as { width: 440px; height: 146px; display: block; }
      #endcard .gp { width: 420px; height: 146px; border-radius: 18px; border: 3px solid #a6a6a6; background: #000 url(assets/endcard/googleplay.png) center/contain no-repeat; }
      #endcard .d { position: absolute; left: 80px; right: 80px; top: 1420px; text-align: center; font-size: 34px; font-weight: 600; color: var(--mute); }
''', h, count=1, flags=_r.S)
RG=''.join(f'<div class="rg" id="rg{i}" style="width:{r*2}px;height:{r*2}px;margin:-{r}px 0 0 -{r}px"></div>' for i,r in enumerate((70,140,210)))
h=_r.sub(r'(<div id="endcard"[^>]*>).*?(<div class="badges">)', lambda m: m.group(1)+f'''
        {RG}
        <div class="eo"></div>
        <div class="tg">Drift.<br/><b>Then land.</b></div>
        <div class="hdr"><div class="lg"></div><div class="w">Stuck<b>Flow</b></div></div>
        '''+m.group(2), h, count=1, flags=_r.S)
h=_r.sub(r'      tl\.from\("#endcard \.lg".*?\n.*?\n.*?\n.*?#endcard \.f span.*?\n', '''      tl.from("#endcard .rg", { scale: 0.5, opacity: 0, duration: 0.4, stagger: 0.08, ease: "power2.out" }, C.end + 0.05);
      tl.fromTo("#endcard .eo", { x: 300, y: -330 }, { x: 0, y: 0, duration: 1.0, ease: "power2.out", immediateRender: false }, C.end + 0.15);
      tl.to("#endcard .rg", { borderColor: "rgba(143,211,199,.8)", duration: 0.25, stagger: 0.06, yoyo: true, repeat: 1 }, C.end + 1.1);
      tl.from("#endcard .tg", { y: 30, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 0.35);
      tl.from("#endcard .hdr", { y: 20, opacity: 0, duration: 0.4, ease: "power3.out" }, C.end + 0.6);
''', h, count=1, flags=_r.S)
vids='''      <video id="vA" class="vid" src="assets/app/focus.mp4" muted playsinline data-start="20" data-duration="5" data-media-start="1" data-track-index="3"></video>
      <div id="ov2" class="clip" data-start="0" data-duration="36" data-track-index="6">
        <div class="tp" id="tsn" style="left:402px;top:899px"></div>
        <div class="tp" id="ttk" style="left:303px;top:539px"></div>
        <div class="tp" id="tno" style="left:662px;top:1505px"></div>
        <div class="tp" id="tmi" style="left:418px;top:1505px"></div>
        <div class="tp" id="tfo" style="left:392px;top:694px"></div>
        <div id="appt2" class="ovx">Drift. It's <em>still there</em>.</div>
      </div>
'''
h=h.replace('      <div id="endcard"',vids+'      <div id="endcard"',1)
h=h.replace('    </style>','''      .vid { position: absolute; left: 224px; top: 230px; width: 632px; height: 1330px; border-radius: 36px; border: 2px solid var(--frame); }
      #ov2 .tp { z-index: 2; }
      #appt2 { position: absolute; left: 70px; right: 70px; top: 120px; font-size: 76px; font-weight: 800; letter-spacing: -0.04em; color: var(--fg); }
      #appt2 em { font-style: normal; color: var(--a2); }
    </style>''',1)
open(out,'w').write(h)
assert 'Then land' in h and 'C.end + 0.6' in h, 'endcard regex'
