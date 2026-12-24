import React from "react";
import {AbsoluteFill, Composition, Img, interpolate, registerRoot, spring, staticFile, useCurrentFrame, useVideoConfig} from "remotion";

const font = "'DejaVu Sans', sans-serif";
// Sahne karti: style = title | question | chapter | stat
const Card = ({text, kicker, style}) => {
  const f = useCurrentFrame();
  const {fps} = useVideoConfig();
  const s = spring({frame: f, fps, config: {damping: 200}});
  const color = {title: "#ffd166", question: "#7bdff2", chapter: "#f7a072", stat: "#b8f2a0"}[style] || "#ffd166";
  return (
    <AbsoluteFill style={{background: "radial-gradient(circle at 30% 20%, #1b2a4a, #070b16)", justifyContent: "center", padding: 160, fontFamily: font, color: "white"}}>
      <div style={{color, fontSize: 40, letterSpacing: 8, textTransform: "uppercase", opacity: s}}>{kicker}</div>
      <div style={{width: interpolate(s, [0, 1], [0, 260]), height: 10, background: color, margin: "30px 0"}} />
      <div style={{fontSize: text.length > 60 ? 80 : 108, fontWeight: 700, lineHeight: 1.15, transform: `translateY(${(1 - s) * 60}px)`, opacity: s}}>{text}</div>
    </AbsoluteFill>
  );
};
const Thumb = ({text, image}) => (
  <AbsoluteFill style={{fontFamily: font, background: "#000"}}>
    {image ? <Img src={staticFile(image)} style={{width: "100%", height: "100%", objectFit: "cover"}} /> : null}
    <AbsoluteFill style={{background: "linear-gradient(90deg, rgba(0,0,0,.85), rgba(0,0,0,.05) 70%)", justifyContent: "center", padding: 80}}>
      <div style={{color: "white", fontSize: 150, fontWeight: 700, lineHeight: 1.05, maxWidth: 1100, textShadow: "0 6px 30px #000"}}>{text}</div>
    </AbsoluteFill>
  </AbsoluteFill>
);
registerRoot(() => (
  <>
    <Composition id="Card" component={Card} width={1920} height={1080} fps={30} durationInFrames={150}
      defaultProps={{text: "Title", kicker: "", style: "title"}}
      calculateMetadata={({props}) => ({durationInFrames: props.frames || 150})} />
    <Composition id="Thumb" component={Thumb} width={1920} height={1080} fps={30} durationInFrames={1} defaultProps={{text: "Title", image: ""}} />
  </>
));
