// vocabigo.js: "Yıldızlı kart" (the star card), a 12-second Vocabigo example. See STORYBOARD.md.
(() => {
  const NIGHT = '#23262B', SLATE = '#343A46', ORANGE = '#FF6A13', STAR = '#FFB81C', CARD = '#E9E7E2', CARD2 = '#C9C7C1';
  const WIPE = [NIGHT, '#3B4252'];
  const G = 860, U = 26;

  function world(t, ox = 0) {
    boilSeed('bg');
    paint(rectPts(-800, -500, W + 1600, H + 1000), { wash: NIGHT, ink: null });
    for (let i = 0; i < 36; i++) {   // dim twinkling stars
      boilSeed('s' + i);
      const x = hash(i) * (W + 1000) - 300, y = hash(i + 50) * 600 - 20, tw = .5 + .5 * Math.sin(t * (1.5 + 2 * hash(i + 9)) + i);
      paint(starPts(x, y, 3 + 5 * hash(i + 3) * tw, .35, 4), { wash: CARD, washOp: 90 + 110 * tw, ink: null });
    }
    boilSeed('moon');
    paint(ellPts(300 + ox * .2, 190, 62, 62, 24, 1.2), { wash: mixCol(CARD, STAR, .25), ink: PAL.ink, sw: .8 });
    boilSeed('ground');
    paint(rectPts(-800, G - 20, W + 1600, 420, 3), { wash: SLATE, ink: null });
    inkLine([[-800, G - 18], [W / 2, G - 24], [W + 800, G - 16]], 1, PAL.ink, 'ink', .5);
    for (let i = 0; i < 16; i++) {   // orange grass ticks along the ground
      boilSeed('g' + i);
      const x = -300 + i * 190 + hash(i) * 80, sw = wob(t, .5, hash(i) * 3) * 4;
      for (const k of [-1, 0, 1]) inkLine([[x + k * 7, G - 12], [x + k * 11 + sw, G - 34 - 10 * hash(i + k)]], .8, mixCol(ORANGE, SLATE, .35), 'inkfine', .4);
    }
  }

  // a card lying flat (slab) or standing (upright, facing us); star = the golden card
  function slab(x, y, rot, key, o = {}) {
    boilSeed('slab' + key);
    push(); translate(x, y); rotate(rot);
    paint(rrPts(-96, -13, 192, 26, 6, .8), { wash: o.col || CARD, ink: PAL.ink, sw: .9 });
    inkLine([[-84, 5], [84, 5]], .6, CARD2, 'inkfine', .3);
    if (o.star) paint(starPts(0, -1, 34, .5, 5), { wash: STAR, ink: PAL.ink, sw: .8, });
    pop();
  }
  function card(x, y, rot, s, key, g = 0) {   // upright star card
    if (g > 0) glow(x, y, 150 * s * (1 + g), '#FFC766', .35 + .65 * g);
    boilSeed('card' + key);
    push(); translate(x, y); rotate(rot); scale(s);
    paint(rrPts(-50, -68, 100, 136, 12, .8), { wash: CARD, ink: PAL.ink, sw: 1.1 });
    paint(rrPts(-40, -58, 80, 116, 8, .6), { wash: mixCol(CARD, STAR, .12), ink: CARD2, sw: .5 });
    paint(starPts(0, -4, 34, .5, 5), { wash: STAR, ink: PAL.ink, sw: 1 });
    pop();
  }
  const sparkle = (x, y, r, k) => { if (k > 0 && k < 1) paint(starPts(x, y, r * backOut(k) * (1 - k * .6), .25, 4, k * 2), { wash: mixCol(CARD, STAR, .4), washOp: 255 * (1 - k * k), ink: null }); };

  // slabs on the ground: x positions in world, shared by both shots
  const PILE = [[1010, .09], [1230, -.07], [1450, .12], [1650, -.1]];

  // ---------- shot A: she wakes, it flits, the chase ----------
  function shotA(t, lt, dur) {
    const tLand = 2.0, tWake = 2.15, tTurn = 2.55, tLift = 2.7;
    camBegin(kf(t, [[0, 960], [2.7, 990], [4.4, 1500]], ease), 540, 1.0);
    world(t);
    PILE.forEach((p, i) => slab(p[0], G - 12 - 4 * i % 3, p[1], 'a' + i));
    // the star card drifts down, swinging side to side, lands as a flat slab, then flits up and away
    let cx, cy, cr, up = true;
    if (t < 1.0) { cx = null; }
    else if (t < tLand) {
      const k = easeOut(seg(t, 1.0, tLand));
      cx = lerp(1450, 1150, k) + 150 * Math.sin(k * 9) * (1 - k); cy = lerp(-120, G - 70, k); cr = .5 * Math.sin(k * 9) * (1 - k);
    } else if (t < tLift) { cx = 1150; cy = G - 70 + 60 * ease(seg(t, tLand, tLand + .25)); cr = 0; }
    else {
      const k = seg(t, tLift, 4.2);
      cx = 1150 + 1100 * easeIn(k) ; cy = G - 70 - 330 * Math.sin(Math.min(1, k * 1.3) * Math.PI * .75) - 60 * k; cr = .35 * Math.sin(k * 14) - .3 * k;
    }
    if (cx !== null) card(cx, cy, cr, t < tLand ? 1 : 1, 'A', t > tLift ? .35 : .1);

    const u = U;
    const stroll_ = stroll(t, tTurn + .15, 4.4, 620, 1780, u);
    const x = t < tTurn + .15 ? 620 : stroll_.x;
    const mood = emotions(t, [[0, 'sleepy'], [tWake, 'surprised', { lookX: .8, lookY: -.3 }], [tTurn + .05, 'determined', { lookX: .9 }]]);
    let pose;
    if (t < tTurn) pose = { view: 'front' };
    else if (t < tTurn + .15) pose = turn(t, tTurn, tTurn + .15, 0, .25);
    else pose = { view: 'side', walk: stroll_.walk * 1.4, dy: stroll_.dy };
    clawd(x, G - 4, u, { ...mood, ...pose, sq: mood.sq || 0, dy: (pose.dy || 0) + (mood.dy || 0) * (t < tTurn ? 1 : .3) });
    const eye = toScreen(620, G - 4 * u);
    camEnd();
    if (lt < .6) iris(...eye, lerp(0, 1500, easeIn(lt / .6)), NIGHT);
    boilSeed('tr');
    if (lt > dur - .3) brushWipe((lt - (dur - .3)) / .6, WIPE);
  }

  // ---------- shot B: the catch, and the stack ----------
  const tJump0 = 1.35, tCatch = 1.85, tLand = 2.35, tIdea = 2.45, tStack0 = 3.3, tStar = 4.8, tHappy = 5.4;
  const STACK_X = 1520;
  function shotB(t, lt, dur) {
    camBegin(kf(lt, [[0, 800], [2.4, 960], [5.2, 1180], [dur, 1180]], ease), 540, kf(lt, [[0, 1], [2.4, 1.04], [4, 1.0], [dur, 1.05]], ease));
    world(t);

    // Clawd: trot in → crouch → jump → catch → land
    const u = U;
    const wk = stroll(lt, 0, 1.3, 260, 800, u);
    const jmp = jump(lt, tJump0, tLand, 6.5);
    const jx = 800 + 120 * ease(seg(lt, tJump0 + .25, tCatch + .05));
    const x = lt < tJump0 ? wk.x : lt < tLand ? jx : lt < 5.0 ? 920 : lerp(920, 1050, ease(seg(lt, 5.1, 5.9)));
    const mood = emotions(lt, [[0, 'determined', { lookX: .9, lookY: -.5 }], [tCatch - .05, 'excited'], [tIdea, 'idea'], [tIdea + .9, 'starstruck'],
      [4.7, 'happy'], [tHappy, 'proud'], [5.95, 'relieved'], [6.35, 'sleepy']]);
    let pose;
    if (lt < tJump0 - .05) pose = { view: 'side', walk: wk.walk * 1.4, dy: wk.dy * .5 };
    else if (lt < tLand + .25) {
      const up = ease(seg(lt, tJump0 + .3, tCatch));
      pose = { view: 'side', ...jmp, aL: lerp(-.2, 1.5, up), aR: lerp(-.2, 1.5, up), walk: 0 };
    } else if (lt < 5.0) pose = turn(lt, tLand + .2, tLand + .4, .25, 0);
    else pose = { view: 'front' };
    if (lt >= tLand + .25 && lt < 5.0) { const a = ease(seg(lt, tLand + .25, tLand + .6)); pose.aL = 1.45 - .3 * a; pose.aR = 1.45 - .3 * a; }   // holds it overhead
    if (lt >= tStack0 + .6 && lt < tStar) { const a = backOut(seg(lt, tStack0 + .6, tStar)); pose.aL = lerp(1.15, .5, a) + .3 * Math.sin(lt * 7); pose.aR = lerp(1.15, 1.0, a) + .3 * Math.sin(lt * 7 + 2); }
    const cl = { ...mood, ...pose, sq: (mood.sq || 0) + (pose.sq || 0), dy: (mood.dy || 0) * (lt < tJump0 ? .3 : 1) * (lt >= tJump0 && lt < tLand + .3 ? 0 : 1) + (pose.dy || 0) };
    if (lt >= tStar) { const k = seg(lt, tStar, tStar + .8); cl.aL = lerp(pose.aL ?? .4, mood.aL ?? .2, k); cl.aR = lerp(pose.aR ?? .4, mood.aR ?? .2, k); }
    const head = [x, G - 4 + (cl.dy || 0) * u - 8 * u * (1 - (cl.sq || 0)) - 70];
    const ENDHOLD = [x, G - 4 + (cl.dy || 0) * u - 8 * u - 70];

    // ground cards (slabs) lift off one by one in arcs and settle into a stack
    const slabTarget = i => [STACK_X, G - 26 * (i + 1) + 6];
    PILE.forEach((p, i) => {
      const t0 = tStack0 + i * .26, t1 = t0 + .85, ground = [p[0], G - 12 - 4 * i % 3], tgt = slabTarget(i);
      if (lt < t0) slab(...ground, p[1], 'b' + i);
      else if (lt < t1) { const k = easeInOutPos(seg(lt, t0, t1)); const q = arcPt(ground, tgt, 260, k); slab(q[0], q[1], lerp(p[1], 0, k) + .5 * Math.sin(k * Math.PI * 2), 'b' + i); }
      else { const s = Math.exp(-(lt - t1) * 7) * Math.cos((lt - t1) * 20); slab(tgt[0], tgt[1] + 4 * s, 0, 'b' + i); }
    });

    // the star card: hover → caught → overhead, glowing → flies to the top of the stack
    const hoverP = [1010 + 14 * Math.sin(lt * 3), 450 + 24 * Math.sin(lt * 2.2)];
    const topP = [STACK_X, G - 26 * 5 + 4];
    const glowK = clamp(seg(lt, tCatch, tIdea + .8));
    if (lt < tCatch) card(hoverP[0], hoverP[1], .25 * Math.sin(lt * 3.5), 1, 'B', .2);
    else if (lt < tStar) {
      const k = easeOut(seg(lt, tCatch, tCatch + .22)), p = [lerp(hoverP[0], head[0], k), lerp(hoverP[1], head[1], k)];
      card(p[0], p[1] + 6 * Math.sin(lt * 5), .2 * Math.sin(lt * 4) * (1 - k), 1 + .15 * glowK, 'B', glowK);
      if (lt > tIdea && lt < tIdea + 1.0) for (let i = 0; i < 6; i++) { const q = seg(lt - tIdea, i * .05, .6 + i * .05), a = i * 1.05; sparkle(p[0] + Math.cos(a) * 130 * q, p[1] + Math.sin(a) * 110 * q, 20, q); }
    } else if (lt < tStar + .75) {
      const k = easeInOutPos(seg(lt, tStar, tStar + .75)), p = arcPt(ENDHOLD, topP, 300, k);
      card(p[0], p[1], .5 * Math.sin(k * 6), lerp(1.15, .5, k), 'B', 1 - k);
    } else {
      const a = lt - (tStar + .75), s = Math.exp(-a * 7) * Math.cos(a * 20);
      glow(topP[0], topP[1] - 10, 90 + 160 * (1 - Math.exp(-a * 5)), '#FFC766', .9 * Math.exp(-a * 1.2) + .3);
      slab(topP[0], topP[1] + 4 * s, 0, 'top', { star: true });
      for (let i = 0; i < 7; i++) { const q = seg(a, i * .03, .6 + i * .03), ang = -Math.PI / 2 + (i - 3) * .45; sparkle(topP[0] + Math.cos(ang) * 200 * q, topP[1] - 10 + Math.sin(ang) * 170 * q, 18, q); }
    }

    clawd(x, G - 4, u, cl);
    const eye = toScreen(x, G - 4 * u);
    camEnd();
    boilSeed('tr');
    if (lt < .3) brushWipe(.5 + lt / .6, WIPE);
    const tI = 7.0;
    if (lt > tI) {
      const r = lt < tI + .5 ? lerp(1500, 240, ease(seg(lt, tI, tI + .5))) : lt < dur - .3 ? lerp(240, 220, seg(lt, tI + .5, dur - .3)) : lerp(220, 0, easeIn(seg(lt, dur - .3, dur - .05)));
      iris(...eye, r, NIGHT);
    }
  }
  const easeInOutPos = k => ease(k);

  shots([[0, shotA], [4.4, shotB]]);
})();
