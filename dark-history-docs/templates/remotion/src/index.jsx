import React from "react";
import {AbsoluteFill, Composition, Easing, Img, OffthreadVideo, Sequence, interpolate, random, registerRoot, staticFile, useCurrentFrame} from "remotion";
import brand from "../../../config/brand_style.json";

const FPS = 30, C = brand, FONT = "'DejaVu Serif', Georgia, serif", SANS = "'DejaVu Sans', Arial, sans-serif", XF = 14;
const clamp = {extrapolateLeft: "clamp", extrapolateRight: "clamp"};
const ramp = (f, at, len = 20) => interpolate(f, [at, at + len], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});

// Kelimenin mutlak kare numarasi (kesmeler ve yazilar Whisper zamanina bagli)
const cue = (p, scene, word, fallback = 0) => {
  const s = p.scenes.find((x) => x.id === scene);
  const w = p.words.find((x) => x.scene === scene && x.w.toLowerCase().startsWith(word.toLowerCase()));
  return Math.round((w ? w.start : s.start + fallback) * FPS);
};

// Yavas kamera: z0->z1 yakinlasma, x/y yuzde kayma
const Shot = ({img, dur, z = [1.05, 1.14], x = [0, 0], y = [0, 0], origin = "50% 50%"}) => {
  const f = useCurrentFrame(), k = interpolate(f, [0, dur], [0, 1], clamp);
  const l = (a) => a[0] + (a[1] - a[0]) * k;
  return (
    <AbsoluteFill style={{overflow: "hidden"}}>
      <Img src={staticFile(img + ".jpg")} style={{width: "100%", height: "100%", objectFit: "cover", transformOrigin: origin,
        transform: `translate(${l(x)}%, ${l(y)}%) scale(${l(z)})`, filter: "contrast(1.05) saturate(.93)"}} />
    </AbsoluteFill>
  );
};

const Fog = ({o = 0.16}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{opacity: o, mixBlendMode: "screen"}}>
      {[0, 1, 2, 3].map((i) => (
        <div key={i} style={{position: "absolute", left: ((random("x" + i) * 2200 + f * (0.9 + i * 0.35)) % 3200) - 900, top: 560 + random("y" + i) * 340,
          width: 1100, height: 360, background: "radial-gradient(closest-side, rgba(190,205,215,.75), rgba(190,205,215,0))"}} />
      ))}
    </AbsoluteFill>
  );
};

const Embers = ({n = 60}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{mixBlendMode: "screen"}}>
      {Array.from({length: n}, (_, i) => {
        const life = 70 + random("l" + i) * 90, t = ((f + random("s" + i) * life) % life) / life, s = 2 + random("r" + i) * 5;
        return <div key={i} style={{position: "absolute", left: random("ex" + i) * 1920 + Math.sin(t * 7 + i) * 40 + t * 120, top: 1100 - t * (500 + random("h" + i) * 500),
          width: s, height: s, borderRadius: s, background: "#ffb060", boxShadow: "0 0 12px 4px rgba(255,140,40,.6)", opacity: Math.sin(Math.PI * t) * 0.85}} />;
      })}
    </AbsoluteFill>
  );
};

const Look = () => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill>
      <AbsoluteFill style={{background: "radial-gradient(ellipse at center, rgba(0,0,0,0) 52%, rgba(4,8,10,.72) 100%)"}} />
      <Img src={staticFile("grain.png")} style={{position: "absolute", left: -random("gx" + f) * 100, top: -random("gy" + f) * 60, width: 2040, height: 1200, opacity: 0.09, mixBlendMode: "overlay"}} />
    </AbsoluteFill>
  );
};

const Caption = ({at, color = C.text, size = 54, children, sub, pos = {left: 110, bottom: 110}}) => {
  const o = ramp(useCurrentFrame(), at, 18);
  return (
    <div style={{position: "absolute", ...pos, opacity: o, transform: `translateY(${(1 - o) * 22}px)`, textShadow: "0 2px 18px rgba(0,0,0,.95), 0 0 4px rgba(0,0,0,.9)"}}>
      <div style={{width: 90, height: 4, background: color, marginBottom: 18}} />
      <div style={{color, font: `700 ${size}px ${FONT}`, letterSpacing: 3}}>{children}</div>
      {sub ? <div style={{color: C.text, font: `30px ${SANS}`, marginTop: 10, opacity: 0.9}}>{sub}</div> : null}
    </div>
  );
};

// Acilis: iki gelecek yan yana
const Split = ({p, dur, t0}) => {
  const f = useCurrentFrame();
  const right = cue(p, "s01_2", "On", 0) - t0, one = cue(p, "s01_3", "That", 0) - t0;
  const open = ramp(f, right - 8, 28);
  const lw = 1920 - 960 * open;
  const half = (img, k) => (
    <div style={{width: 1920, height: 1080, position: "absolute", left: k}}>
      <Shot img={img} dur={dur} z={[1.06, 1.16]} />
    </div>
  );
  return (
    <AbsoluteFill style={{background: C.background}}>
      <div style={{position: "absolute", left: 0, top: 0, width: lw, height: 1080, overflow: "hidden"}}>{half("g33_suleymaniye", -(1920 - lw) * 0.25)}</div>
      <div style={{position: "absolute", left: lw, top: 0, width: 1920 - lw, height: 1080, overflow: "hidden"}}>{half("g06_byzantine_enclave", -480)}</div>
      <div style={{position: "absolute", left: lw - 3, top: 0, width: 6, height: 1080, background: C.text, opacity: open * (0.55 + 0.45 * (f > one ? Math.abs(Math.sin((f - one) / 9)) : 0))}} />
      <Caption at={cue(p, "s01_1", "Istanbul", 3) - t0} color={C.historical} size={60} sub="HISTORICAL">ISTANBUL</Caption>
      <Caption at={cue(p, "s01_2", "Constantinople", 6) - t0} color={C.alternate} size={60} sub="ALTERNATE" pos={{right: 70, bottom: 110}}>CONSTANTINOPLE</Caption>
      <div style={{position: "absolute", left: 960 - 190, width: 380, top: 60, textAlign: "center", opacity: ramp(f, cue(p, "s01_3", "single", 0) - t0),
        color: C.text, font: `700 110px ${FONT}`, textShadow: "0 0 30px #000, 0 0 10px #000"}}>1453</div>
    </AbsoluteFill>
  );
};

const Crossroads = ({p, dur, t0}) => {
  const f = useCurrentFrame();
  const words = [["TRADE", "trade"], ["BOOKS", "scholarship"], ["MOSCOW", "Moscow"], ["OTTOMANS", "Ottoman"]];
  return (
    <AbsoluteFill>
      <Shot img="g07_crossroads" dur={dur} z={[1.14, 1.02]} />
      <AbsoluteFill style={{background: "linear-gradient(rgba(0,0,0,0) 65%, rgba(5,9,11,.85))"}} />
      <div style={{position: "absolute", bottom: 70, width: "100%", display: "flex", justifyContent: "center", gap: 90}}>
        {words.map(([t, w], i) => { const o = ramp(f, cue(p, "s01_4", w, 2 + i) - t0, 12); return (
          <div key={t} style={{opacity: o, transform: `translateY(${(1 - o) * 24}px)`, color: C.text, font: `700 46px ${FONT}`, letterSpacing: 6, borderBottom: `3px solid ${C.alternate}`, paddingBottom: 12, textShadow: "0 0 14px #000"}}>{t}</div>); })}
      </div>
    </AbsoluteFill>
  );
};

const Doc = (p) => {
  const S = (id) => Math.round(p.scenes.find((s) => s.id === id).start * FPS);
  const end = Math.round(p.duration * FPS);
  // [baslangic karesi, icerik(dur, t0)]
  const shots = [
    [0, (d, t0) => <Split p={p} dur={d} t0={t0} />],
    [S("s01_4"), (d, t0) => <Crossroads p={p} dur={d} t0={t0} />],
    [S("s02_1"), (d, t0) => <><Shot img="g03_city_dusk" dur={d} z={[1.02, 1.12]} x={[1.5, -1.5]} /><Fog /><Caption at={cue(p, "s02_1", "April", 2) - t0} color={C.historical}>CONSTANTINOPLE · APRIL 1453</Caption></>],
    [cue(p, "s02_1", "With", 12), (d, t0) => <><Shot img="g08_decayed_city" dur={d} z={[1.18, 1.04]} x={[-2, 1]} /><Caption at={cue(p, "s02_1", "fifty", 16) - t0} size={76} sub="Modern estimate · no census survives">~50,000</Caption></>],
    [S("s02_2"), (d, t0) => <><Shot img="g02_tent" dur={d} z={[1.06, 1.2]} origin="50% 30%" /><Caption at={cue(p, "s02_2", "Sultan", 2) - t0} color={C.historical} sub="21 years old in 1453">SULTAN MEHMED II</Caption></>],
    [cue(p, "s02_2", "His", 5), (d, t0) => <><Shot img="g09_rumeli" dur={d} z={[1.04, 1.16]} x={[2, -2]} /><Fog o={0.12} /><Caption at={cue(p, "s02_2", "Rumeli", 7) - t0} color={C.historical} sub="European shore of the Bosphorus · 1452">RUMELİ HİSARI</Caption></>],
    [S("s02_3"), (d, t0) => <><Shot img="g01_cannon" dur={d} z={[1.04, 1.24]} origin="48% 45%" /><Embers /><Caption at={cue(p, "s02_3", "Orban", 5) - t0} color={C.historical} sub="Bronze bombard · illustrative reconstruction">ORBAN</Caption></>],
    [S("s02_4"), (d, t0) => <><Shot img="g13_land_walls" dur={d} z={[1.02, 1.16]} x={[1, -2]} /><Fog o={0.12} /><Embers n={25} />
      <AbsoluteFill style={{background: "linear-gradient(rgba(5,9,11,0) 40%, rgba(5,9,11,.8))"}} />
      <AbsoluteFill style={{transform: "translateY(300px) scale(.7)", mixBlendMode: "screen"}}><OffthreadVideo src={staticFile("timebar.mp4")} muted style={{filter: "contrast(1.25) brightness(.96)"}} /></AbsoluteFill></>],
  ];
  return (
    <AbsoluteFill style={{background: C.background}}>
      {shots.map(([from, render], i) => {
        const next = i + 1 < shots.length ? shots[i + 1][0] : end;
        const dur = next - from + (i + 1 < shots.length ? XF : 0);
        return (
          <Sequence key={i} from={from} durationInFrames={dur}>
            <Fade first={i === 0}>{render(dur, from)}</Fade>
          </Sequence>
        );
      })}
      <Look />
    </AbsoluteFill>
  );
};

// Capraz gecis
const Fade = ({first, children}) => <AbsoluteFill style={{opacity: ramp(useCurrentFrame(), 0, first ? 30 : XF)}}>{children}</AbsoluteFill>;

registerRoot(() => (
  <Composition id="Doc" component={Doc} fps={FPS} width={1920} height={1080} durationInFrames={300}
    defaultProps={{scenes: [], words: [], duration: 10}}
    calculateMetadata={({props}) => ({durationInFrames: Math.round(props.duration * FPS)})} />
));
