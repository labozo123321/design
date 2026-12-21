import React from "react";
import { AbsoluteFill } from "remotion";
import { Char, ToonDefs, POSES, walkPose } from "./Toon";
import { BARBER, BULLY1, BULLY2, DEV, JULES, LUNCH, MILO, MOM, extra, miloHood, you } from "./cast";

/** a still for checking the cast */
export const CastSheet: React.FC = () => (
  <AbsoluteFill style={{ background: "linear-gradient(#bfe9ff,#fff3d6)" }}>
    <svg width={1080} height={1920} viewBox="0 0 1080 1920">
      <ToonDefs />
      <Char look={you(0)} x={180} y={880} s={0.55} pose={POSES.hunch} face={{ eyes: "down", brows: "worry", mouth: "frown" }} />
      <Char look={you(0.45)} x={430} y={880} s={0.55} face={{ mouth: "smile" }} />
      <Char look={you(1)} x={680} y={880} s={0.55} pose={POSES.wave} face={{ mouth: "grin", eyes: "happy" }} />
      <Char look={MILO} x={920} y={880} s={0.55} holdL="sketchbook" pose={POSES.hold} face={{ mouth: "tiny", brows: "worry" }} />
      <Char look={JULES} x={150} y={1400} s={0.5} pose={POSES.hipsHands} face={{ mouth: "open", talk: 0.7 }} />
      <Char look={DEV} x={370} y={1400} s={0.5} face={{ mouth: "smirk" }} holdR="phone" pose={POSES.phone} />
      <Char look={LUNCH} x={590} y={1400} s={0.5} holdR="tray" holdL="tray" pose={POSES.tray} />
      <Char look={BULLY1} x={800} y={1400} s={0.5} face={{ mouth: "smirk", brows: "angry" }} />
      <Char look={BULLY2} x={980} y={1400} s={0.5} face={{ mouth: "flat", brows: "down" }} />
      <Char look={MOM} x={130} y={1880} s={0.45} holdR="clippers" />
      <Char look={BARBER} x={330} y={1880} s={0.45} />
      <Char look={miloHood} x={520} y={1880} s={0.45} />
      {[1, 2, 3, 4].map((k) => (
        <Char key={k} look={extra(k)} x={620 + k * 110} y={1880} s={0.42} pose={walkPose(k * 0.2)} />
      ))}
    </svg>
  </AbsoluteFill>
);
