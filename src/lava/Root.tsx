import React from "react";
import { Composition } from "remotion";
import { Lava, LavaCaptionsOnly } from "./Lava";
import { LAVA_FRAMES } from "./timeline";

export const LavaRoot: React.FC = () => (
  <>
    <Composition id="Lava" component={Lava} durationInFrames={LAVA_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="LavaCaptions" component={LavaCaptionsOnly} durationInFrames={LAVA_FRAMES} fps={30} width={1080} height={1920} />
  </>
);
