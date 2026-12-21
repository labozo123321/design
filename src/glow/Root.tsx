import React from "react";
import { Composition } from "remotion";
import { Glow, GlowCaptionsOnly } from "./Glow";
import { GLOW_FRAMES } from "./timeline";

export const GlowRoot: React.FC = () => (
  <>
    <Composition id="Glow" component={Glow} durationInFrames={GLOW_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="GlowCaptions" component={GlowCaptionsOnly} durationInFrames={GLOW_FRAMES} fps={30} width={1080} height={1920} />
  </>
);
