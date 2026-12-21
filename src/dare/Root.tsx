import React from "react";
import { Composition } from "remotion";
import { CastSheet } from "./CastSheet";
import { Dare, DareCaptionsOnly } from "./Dare";
import { DARE_FRAMES } from "./timeline";

export const DareRoot: React.FC = () => (
  <>
    <Composition id="Dare" component={Dare} durationInFrames={DARE_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="DareCaptions" component={DareCaptionsOnly} durationInFrames={DARE_FRAMES} fps={30} width={1080} height={1920} />
    <Composition id="DareCast" component={CastSheet} durationInFrames={1} fps={30} width={1080} height={1920} />
  </>
);
