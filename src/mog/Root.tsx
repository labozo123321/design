import React from "react";
import { Composition } from "remotion";
import { Mog, MogCaptionsOnly } from "./Mog";
import { MOG_FRAMES } from "./timeline";

export const MogRoot: React.FC = () => (
  <>
    <Composition id="Mog" component={Mog} durationInFrames={MOG_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="MogCaptions" component={MogCaptionsOnly} durationInFrames={MOG_FRAMES} fps={30} width={1080} height={1920} />
  </>
);
