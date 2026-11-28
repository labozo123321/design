import React, { useLayoutEffect } from "react";
import * as THREE from "three";
import { useThree } from "@react-three/fiber";
import { Sky, Lights, Ash, skyColors, lightning } from "./Sky";
import { Town } from "./Town";
import { LavaSea, StoneState } from "./LavaSea";

/** How much the plastic reflects the sky, per shot (the storm wants less of the bright sky in it). */
const EnvLevel: React.FC<{ v: number }> = ({ v }) => {
  const scene = useThree((s) => s.scene);
  useLayoutEffect(() => {
    scene.environmentIntensity = v;
  });
  return null;
};

export type WorldProps = {
  t: number;
  /** 0 bright day .. 1 dark storm */
  m: number;
  level: number;
  cam: THREE.Vector3;
  focus?: [number, number];
  shadowAt?: [number, number, number];
  shadowSize?: number;
  crack?: number;
  beacon?: number;
  portal?: number;
  surge?: number;
  stone?: StoneState | null;
  erupt?: number;
  glow?: number;
  bubbles?: number;
  embers?: number;
  showTown?: boolean;
  children?: React.ReactNode;
};

/** Everything that's always there: sky, lights, the island town, the lava, the ash. */
export const World: React.FC<WorldProps> = ({ t, m, level, cam, focus = [0, 0], shadowAt = [0, 0, 0], shadowSize = 30, crack = 0, beacon = 0, portal = 1, surge = 0, stone = null, erupt = 0, glow, bubbles, embers, showTown = true, children }) => {
  const c = skyColors(m);
  const flash = m > 0.55 ? lightning(t) * 0.6 : 0;
  return (
    <>
      <EnvLevel v={0.6 - 0.35 * m} />
      <Sky m={m} t={t} erupt={erupt} />
      <Lights m={m} glow={glow ?? 0.35 + 1.1 * m} shadowAt={shadowAt} shadowSize={shadowSize} flash={flash} />
      {showTown ? <Town t={t} crack={crack} beacon={beacon} portal={portal} lamps={m > 0.5 ? (m - 0.5) * 2 : 0} /> : null}
      <LavaSea t={t} level={level} cam={cam} haze={c.low} hazeNear={70} hazeFar={1300} surge={surge} bright={0.9 + 0.25 * m} stone={stone} focus={focus} bubbles={bubbles} embers={embers} />
      <Ash t={t} center={cam} amount={Math.max(0, (m - 0.4) / 0.6)} />
      {children}
    </>
  );
};
