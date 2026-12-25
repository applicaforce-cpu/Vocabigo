import React from "react";
import {AbsoluteFill, Composition, Easing, Img, OffthreadVideo, Sequence, interpolate, registerRoot, staticFile, useCurrentFrame} from "remotion";
import {geoMercator, geoPath} from "d3-geo";
import {feature} from "topojson-client";
import world from "world-atlas/land-50m.json";
import brand from "../../../config/brand_style.json";

const FPS = 30, C = brand, FONT = "'DejaVu Sans', Arial, sans-serif";
const land = feature(world, world.objects.land);
const clamp = {extrapolateLeft: "clamp", extrapolateRight: "clamp"};
const ramp = (f, at, len = 20) => interpolate(f, [at, at + len], [0, 1], {...clamp, easing: Easing.inOut(Easing.cubic)});

// Sahne icindeki kelimenin kare numarasi (kesmeler ve vurgular Whisper zamanina bagli)
const cue = (p, scene, word, fallback = 0) => {
  const s = p.scenes.find((x) => x.id === scene);
  const w = p.words.find((x) => x.scene === scene && x.w.toLowerCase().startsWith(word.toLowerCase()));
  return w ? Math.round((w.start - s.start) * FPS) : fallback;
};

const Tag = ({x, y, color, children, o = 1, size = 34, anchor = "start"}) => (
  <text x={x} y={y} fill={color} opacity={o} fontSize={size} fontFamily={FONT} fontWeight={700} letterSpacing={2} textAnchor={anchor}
    style={{paintOrder: "stroke"}} stroke={C.background} strokeWidth={8}>{children}</text>
);

// Dogu Akdeniz; taranan alan yaklasik Osmanli yayilimi
const OTT_1557 = [[18, 46.5], [22, 48.5], [27, 47], [34, 46], [41, 43], [44, 39], [48, 31], [39, 22], [33, 24], [25, 30], [20, 31], [22, 36], [20, 40], [16, 45]];
const OTT_1453 = [[21, 43.8], [28.5, 45], [29, 41.6], [34, 42], [36, 40], [33, 37], [28, 36.7], [26.5, 40.3], [23.5, 39.5], [20.5, 41]];
const EastMed = ({width, extent, accent, draw, label, cityName, cityO, enclave}) => {
  const proj = geoMercator().center([29, 39]).scale(1500).translate([width / 2, 560]);
  const path = geoPath(proj);
  const d = path(land);
  const [cx, cy] = proj([28.98, 41.01]);
  const poly = "M" + extent.map((c) => proj(c).join(",")).join("L") + "Z";
  const id = "clip" + label.length;
  return (
    <svg width={width} height={1080} style={{background: C.background_navy}}>
      <clipPath id={id}><path d={d} /></clipPath>
      <path d={d} fill="#17232b" stroke={C.line} strokeOpacity={0.55} strokeWidth={1.4} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - draw} />
      <g clipPath={`url(#${id})`}><path d={poly} fill={C.historical} opacity={0.3 * draw} /></g>
      {enclave ? <circle cx={cx} cy={cy} r={34} fill="none" stroke={C.alternate} strokeWidth={5} opacity={cityO} /> : null}
      <circle cx={cx} cy={cy} r={12} fill={accent} opacity={cityO} />
      <Tag x={cx} y={cy - 52} color={accent} o={cityO} anchor="middle" size={42}>{cityName}</Tag>
      <Tag x={50} y={90} color={accent} o={draw} size={38}>{label}</Tag>
      <Tag x={50} y={1040} color={C.text} o={0.5 * draw} size={20}>Schematic · approximate extent</Tag>
    </svg>
  );
};

const Opening = ({p, id}) => {
  const f = useCurrentFrame();
  const n = Number(id.slice(-1));
  const left = n === 1 ? ramp(f, 0, 60) : 1;
  const right = n === 1 ? 0 : n === 2 ? ramp(f, 0, 50) : 1;
  const zoom = 1 + 0.03 * ramp(f, 0, 300);
  const icons = [["TRADE", "trade"], ["BOOKS", "scholarship"], ["MOSCOW", "Moscow"], ["OTTOMANS", "Ottoman"]];
  return (
    <AbsoluteFill style={{background: C.background}}>
      <div style={{display: "flex", transform: `scale(${zoom})`}}>
        <EastMed width={957} label="HISTORICAL  1557+" extent={OTT_1557} accent={C.historical} draw={left} cityName="ISTANBUL"
          cityO={n === 1 ? ramp(f, cue(p, id, "Istanbul", 60)) : 1} />
        <div style={{width: 6, background: C.line, opacity: n === 3 ? 0.5 + 0.5 * Math.sin(f / 5) : 0.6}} />
        <div style={{opacity: right}}>
          <EastMed width={957} label="ALTERNATE  1453+" extent={OTT_1453} accent={C.alternate} draw={right} cityName="CONSTANTINOPLE"
            cityO={n === 2 ? ramp(f, cue(p, id, "Constantinople", 60)) : right} enclave />
        </div>
      </div>
      {n === 3 ? <svg width={1920} height={1080} style={{position: "absolute"}}><Tag x={960} y={180} color={C.text} size={110} anchor="middle" o={ramp(f, cue(p, id, "single", 0))}>1453</Tag></svg> : null}
      {n === 4 ? (
        <AbsoluteFill style={{flexDirection: "row", justifyContent: "center", alignItems: "flex-end", gap: 36, paddingBottom: 110}}>
          {icons.map(([t, w], i) => { const o = ramp(f, cue(p, id, w, 30 + i * 30), 10); return (
            <div key={t} style={{opacity: o, transform: `translateY(${(1 - o) * 40}px)`, width: 340, padding: "34px 0", textAlign: "center", background: C.background, border: `3px solid ${C.alternate}`, borderRadius: 14, color: C.text, font: `700 40px ${FONT}`, letterSpacing: 4}}>{t}</div>); })}
        </AbsoluteFill>
      ) : null}
    </AbsoluteFill>
  );
};

// Sehir yarimadasi (sematik)
const PEN = "M520,300 C700,250 980,270 1180,360 C1330,420 1500,470 1540,540 C1500,640 1340,720 1160,760 C930,820 700,850 560,800 C500,640 490,450 520,300 Z";
const Peninsula = ({p, id}) => {
  const f = useCurrentFrame();
  const spots = [[700, 420], [860, 380], [1080, 450], [760, 620], [960, 690], [1240, 540], [1110, 650], [890, 520]];
  const gardens = [[640, 700, 90], [1010, 560, 70], [700, 520, 60]];
  const at = (w, d) => ramp(f, cue(p, id, w, d));
  return (
    <AbsoluteFill style={{background: C.background}}>
      <svg width={1920} height={1080}>
        <g transform={`translate(960 540) scale(${1 + 0.05 * ramp(f, 0, 600)}) translate(-960 -540)`}>
          <path d={PEN} fill="#17232b" stroke={C.line} strokeWidth={4} pathLength={1} strokeDasharray={1} strokeDashoffset={1 - ramp(f, 0, 70)} />
          <path d="M520,300 C490,450 500,640 560,800" fill="none" stroke={C.historical} strokeWidth={14} opacity={ramp(f, 60)} />
          {gardens.map(([x, y, r], i) => <ellipse key={i} cx={x} cy={y} rx={r * 1.4} ry={r * 0.7} fill="#3f6b4a" opacity={0.55 * at("gardens", 200 + i * 8)} />)}
          {spots.map(([x, y], i) => <g key={i} opacity={at(i % 2 ? "monasteries" : "neighbourhoods", 120 + i * 10)}>{[0, 1, 2, 3, 4].map((k) => <rect key={k} x={x + (k % 3) * 24} y={y + Math.floor(k / 3) * 24} width={16} height={16} fill={C.text} opacity={0.75} />)}</g>)}
          <Tag x={1000} y={240} color={C.alternate} o={at("harbours", 160)} anchor="middle">GOLDEN HORN</Tag>
          <Tag x={430} y={560} color={C.historical} o={ramp(f, 70)} anchor="end">LAND WALLS</Tag>
        </g>
        <Tag x={120} y={130} color={C.historical} size={56} o={ramp(f, 10)}>CONSTANTINOPLE · APRIL 1453</Tag>
        <Tag x={1800} y={960} color={C.text} size={90} anchor="end" o={at("fifty", 150)}>~50,000 (est.)</Tag>
        <Tag x={120} y={1020} color={C.text} size={22} o={0.5}>Schematic map</Tag>
      </svg>
    </AbsoluteFill>
  );
};

// Bogaz (sematik) + Mehmed portresi
const Bosphorus = ({p, id}) => {
  const f = useCurrentFrame();
  const fort = ramp(f, cue(p, id, "Rumeli", 90)), choke = ramp(f, cue(p, id, "choked", 180), 30), face = ramp(f, cue(p, id, "Mehmed", 30));
  return (
    <AbsoluteFill style={{background: "#0d2a33"}}>
      <svg width={1920} height={1080}>
        <path d="M0,0 L1010,0 C960,170 1080,300 990,450 C930,570 1000,690 880,780 C780,850 560,830 0,860 Z" fill="#17232b" stroke={C.line} strokeWidth={3} />
        <path d="M1220,0 L1920,0 L1920,1080 L900,1080 C960,960 1100,900 1120,760 C1200,650 1100,560 1150,440 C1250,310 1150,180 1220,0 Z" fill="#17232b" stroke={C.line} strokeWidth={3} />
        <path d="M1115,0 C1060,180 1170,300 1070,450 C1010,570 1090,690 990,800 C930,880 780,960 700,1080" fill="none" stroke={C.alternate} strokeWidth={10} strokeDasharray="26 22" strokeDashoffset={-f * 2 * (1 - choke)} />
        <Tag x={1330} y={130} color={C.alternate}>BLACK SEA ↑</Tag>
        <Tag x={620} y={180} color={C.text} o={0.7}>EUROPE</Tag>
        <Tag x={1450} y={700} color={C.text} o={0.7}>ASIA</Tag>
        <circle cx={300} cy={780} r={16} fill={C.alternate} /><Tag x={330} y={770} color={C.alternate}>CONSTANTINOPLE</Tag>
        <g opacity={fort}>
          <path d="M990,430 v-60 h20 v18 h16 v-18 h20 v18 h16 v-18 h20 v60 z" fill={C.historical} />
          <Tag x={960} y={420} color={C.historical} anchor="end" size={46}>Rumeli Hisarı · 1452</Tag>
        </g>
        <line x1={1030} y1={440} x2={1030 + 110 * choke} y2={440} stroke={C.historical} strokeWidth={12} />
        <Tag x={120} y={1020} color={C.text} size={22} o={0.5}>Schematic map</Tag>
      </svg>
      <div style={{position: "absolute", left: 80, top: 80, width: 340, opacity: face}}>
        <Img src={staticFile(p.images.mehmed || p.images.cannon)} style={{width: 340, height: 430, objectFit: "cover", border: `4px solid ${C.historical}`, display: p.images.mehmed ? "block" : "none"}} />
        <div style={{color: C.text, font: `700 30px ${FONT}`, marginTop: 14}}>Mehmed II, aged 21 in 1453</div>
        {p.images.mehmed ? <div style={{color: C.text, opacity: 0.6, font: `22px ${FONT}`}}>Later portrait (1480)</div> : null}
      </div>
    </AbsoluteFill>
  );
};

const Cannon = ({p, id}) => {
  const f = useCurrentFrame();
  return (
    <AbsoluteFill style={{background: C.background, overflow: "hidden"}}>
      <Img src={staticFile(p.images.cannon)} style={{width: "100%", height: "100%", objectFit: "cover", transform: `scale(${1.02 + 0.14 * ramp(f, 0, 300)})`, filter: "sepia(.25) contrast(1.08) brightness(.82)"}} />
      <svg width={1920} height={1080} style={{position: "absolute"}}>
        <Tag x={120} y={900} color={C.historical} size={80} o={ramp(f, cue(p, id, "Orban", 60))}>ORBAN'S BOMBARD</Tag>
        <Tag x={120} y={970} color={C.text} size={30}>Shown: the Dardanelles Gun (1464), a later Ottoman bombard</Tag>
      </svg>
    </AbsoluteFill>
  );
};

const Doc = (p) => (
  <AbsoluteFill style={{background: C.background}}>
    {p.scenes.map((s) => {
      const from = Math.round(s.start * FPS), dur = Math.round(s.end * FPS) - from;
      const V = s.id.startsWith("s01") ? <Opening p={p} id={s.id} /> : s.id === "s02_1" ? <Peninsula p={p} id={s.id} />
        : s.id === "s02_2" ? <Bosphorus p={p} id={s.id} /> : s.id === "s02_3" ? <Cannon p={p} id={s.id} />
        : <OffthreadVideo src={staticFile("timebar.mp4")} muted />;
      return <Sequence key={s.id} from={from} durationInFrames={dur}>{V}</Sequence>;
    })}
  </AbsoluteFill>
);

registerRoot(() => (
  <Composition id="Doc" component={Doc} fps={FPS} width={1920} height={1080} durationInFrames={300}
    defaultProps={{scenes: [], words: [], images: {}, duration: 10}}
    calculateMetadata={({props}) => ({durationInFrames: Math.round(props.duration * FPS)})} />
));
