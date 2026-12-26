import React from "react";
import {AbsoluteFill, Composition, Easing, Img, OffthreadVideo, Sequence, interpolate, random, registerRoot, staticFile, useCurrentFrame} from "remotion";
import brand from "../../../config/brand_style.json";

const FPS = 30, C = brand, FONT = "'DejaVu Serif', Georgia, serif", SANS = "'DejaVu Sans', Arial, sans-serif", XF = 14;
const clamp = {extrapolateLeft: "clamp", extrapolateRight: "clamp"};
const ramp = (f, at, len = 20) => interpolate(f, [at, at + len], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});

// Kelimenin mutlak kare numarasi (kesmeler ve yazilar Whisper zamanina bagli)
const cue = (p, scene, word, fallback = 0) => {
  const s = p.scenes.find((x) => x.id === scene);
  const w = word && p.words.find((x) => x.scene === scene && x.w.toLowerCase().replace(/^[^\p{L}\p{N}]+/u, "").startsWith(word.toLowerCase()));
  return Math.round((w ? w.start : s.start + fallback) * FPS);
};

// Kamera: k = [zaman orani, olcek, odakX%, odakY%]; duraklar arasi yumusak yakinlasma/uzaklasma
const Shot = ({img, dur, k}) => {
  const f = useCurrentFrame();
  const at = (i) => interpolate(f / dur, k.map((q) => q[0]), k.map((q) => q[i]), {...clamp, easing: Easing.inOut(Easing.sin)});
  return (
    <AbsoluteFill style={{overflow: "hidden"}}>
      <Img src={staticFile(img + ".jpg")} style={{width: "100%", height: "100%", objectFit: "cover", transformOrigin: `${at(2)}% ${at(3)}%`,
        transform: `scale(${at(1)})`, filter: "contrast(1.05) saturate(.93)"}} />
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
  const fin = t0 > 900;
  const right = fin ? 20 : cue(p, "s01_2", "On", 0) - t0, one = fin ? 60 : cue(p, "s01_3", "That", 0) - t0;
  const open = ramp(f, right - 8, 28);
  const lw = 1920 - 960 * open;
  const half = (img, k) => (
    <div style={{width: 1920, height: 1080, position: "absolute", left: k}}>
      <Shot img={img} dur={dur} k={img.startsWith("g33") ? [[0, 1.0, 40, 35], [0.35, 1.3, 34, 30], [0.65, 1.08, 40, 35], [1, 1.22, 45, 40]] : [[0, 1.0, 50, 45], [0.45, 1.02, 50, 45], [0.75, 1.3, 45, 30], [1, 1.1, 50, 40]]} />
    </div>
  );
  return (
    <AbsoluteFill style={{background: C.background}}>
      <div style={{position: "absolute", left: 0, top: 0, width: lw, height: 1080, overflow: "hidden"}}>{half("g33_suleymaniye", -(1920 - lw) * 0.25)}</div>
      <div style={{position: "absolute", left: lw, top: 0, width: 1920 - lw, height: 1080, overflow: "hidden"}}>{half("g06_byzantine_enclave", -480)}</div>
      <div style={{position: "absolute", left: lw - 3, top: 0, width: 6, height: 1080, background: C.text, opacity: open * (0.55 + 0.45 * (f > one ? Math.abs(Math.sin((f - one) / 9)) : 0))}} />
      <Caption at={fin ? 30 : cue(p, "s01_1", "Istanbul", 3) - t0} color={C.historical} size={60} sub="HISTORICAL">ISTANBUL</Caption>
      <Caption at={fin ? 45 : cue(p, "s01_2", "Constantinople", 6) - t0} color={C.alternate} size={60} sub="ALTERNATE" pos={{right: 70, bottom: 110}}>CONSTANTINOPLE</Caption>
      <div style={{position: "absolute", left: 960 - 190, width: 380, top: 60, textAlign: "center", opacity: fin ? 0 : ramp(f, cue(p, "s01_3", "single", 0) - t0),
        color: C.text, font: `700 110px ${FONT}`, textShadow: "0 0 30px #000, 0 0 10px #000"}}>1453</div>
    </AbsoluteFill>
  );
};

const Crossroads = ({p, dur, t0}) => {
  const f = useCurrentFrame();
  const words = [["TRADE", "trade"], ["BOOKS", "scholarship"], ["MOSCOW", "Moscow"], ["OTTOMANS", "Ottoman"]];
  return (
    <AbsoluteFill>
      <Shot img="g07_crossroads" dur={dur} k={[[0, 1.35, 37, 72], [0.55, 1.0, 50, 50], [1, 1.2, 75, 40]]} />
      <AbsoluteFill style={{background: "linear-gradient(rgba(0,0,0,0) 65%, rgba(5,9,11,.85))"}} />
      <div style={{position: "absolute", bottom: 70, width: "100%", display: "flex", justifyContent: "center", gap: 90}}>
        {words.map(([t, w], i) => { const o = ramp(f, cue(p, "s01_4", w, 2 + i) - t0, 12); return (
          <div key={t} style={{opacity: o, transform: `translateY(${(1 - o) * 24}px)`, color: C.text, font: `700 46px ${FONT}`, letterSpacing: 6, borderBottom: `3px solid ${C.alternate}`, paddingBottom: 12, textShadow: "0 0 14px #000"}}>{t}</div>); })}
      </div>
    </AbsoluteFill>
  );
};

// Kamera hareketleri: [zaman, olcek, odakX, odakY]
const MOVES = [
  [[0, 1.0, 50, 50], [0.6, 1.3, 40, 40], [1, 1.14, 50, 45]],
  [[0, 1.33, 25, 60], [0.55, 1.0, 50, 50], [1, 1.2, 72, 35]],
  [[0, 1.0, 50, 45], [1, 1.34, 55, 35]],
  [[0, 1.32, 75, 40], [1, 1.0, 50, 50]],
  [[0, 1.28, 20, 35], [0.6, 1.08, 50, 50], [1, 1.3, 80, 60]],
  [[0, 1.0, 50, 50], [0.45, 1.28, 65, 50], [1, 1.02, 50, 50]],
  [[0, 1.12, 40, 85], [0.5, 1.3, 25, 80], [1, 1.15, 70, 85]],
  [[0, 1.0, 50, 40], [1, 1.1, 50, 40]],
];

const Doc = (p) => {
  const end = Math.round(p.duration * FPS);
  const scene = (id) => p.scenes.find((s) => s.id === id);
  const list = p.shots.filter((s) => scene(s.scene)).map((s) => ({...s, from: s.word ? cue(p, s.scene, s.word, 0) : Math.round(scene(s.scene).start * FPS)}));
  const render = (s, d) => {
    if (s.img === "@split") return <Split p={p} dur={d} t0={s.from} />;
    if (s.img === "@cross") return <Crossroads p={p} dur={d} t0={s.from} />;
    if (s.img === "@timebar") return (
      <><Shot img="g13_land_walls" dur={d} k={MOVES[1]} /><Fog o={0.12} /><Embers n={25} />
        <AbsoluteFill style={{background: "linear-gradient(rgba(5,9,11,0) 40%, rgba(5,9,11,.8))"}} />
        <AbsoluteFill style={{transform: "translateY(300px) scale(.7)", mixBlendMode: "screen"}}><OffthreadVideo src={staticFile("timebar.mp4")} muted style={{filter: "contrast(1.25) brightness(.96)"}} /></AbsoluteFill></>);
    const [word, title, sub] = s.cap || [];
    return (
      <><Shot img={s.img} dur={d} k={MOVES[s.move || 0]} />
        {/g01|g14/.test(s.img) ? <Embers n={40} /> : null}
        {/g03|g09|g10|g12|g13|g19|g35/.test(s.img) ? <Fog o={0.12} /> : null}
        {title ? <Caption at={cue(p, s.scene, word, 1) - s.from} color={C.historical} size={title.startsWith("~") ? 76 : 54} sub={sub}>{title}</Caption> : null}</>);
  };
  return (
    <AbsoluteFill style={{background: C.background}}>
      {list.map((s, i) => {
        const last = i + 1 === list.length;
        const dur = (last ? end : list[i + 1].from) - s.from + (last ? 0 : XF);
        return <Sequence key={i} from={s.from} durationInFrames={dur}><Fade first={i === 0}>{render(s, dur)}</Fade></Sequence>;
      })}
      <Look />
    </AbsoluteFill>
  );
};

// Capraz gecis
const Fade = ({first, children}) => <AbsoluteFill style={{opacity: ramp(useCurrentFrame(), 0, first ? 30 : XF)}}>{children}</AbsoluteFill>;

registerRoot(() => (
  <Composition id="Doc" component={Doc} fps={FPS} width={1920} height={1080} durationInFrames={300}
    defaultProps={{scenes: [], words: [], shots: [], duration: 10}}
    calculateMetadata={({props}) => ({durationInFrames: Math.round(props.duration * FPS)})} />
));
