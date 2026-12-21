import React, { useEffect, useState } from "react";
import { AbsoluteFill, getInputProps, useCurrentFrame } from "remotion";
import { Captions } from "./Captions";
import { FPS } from "./timeline";
import { Cam, Grade, ShotOut, shotAt } from "./shots";
import { ToonDefs } from "./Toon";
import { FxDefs } from "./fx";
import { fontsReady, onFontsReady } from "./fonts";
import { clamp, easeOut, hash } from "./lib";

/**
 * Dare, part 1: a narrated POV story in bright flat 2D. Day one you eat lunch in a bathroom stall;
 * sticky-note dares turn the zombie into someone; the thirty notes, flipped, are a drawing of you on
 * day one, signed by the kid in the next stall. The comments choose part two.
 */

const W = 1080;
const H = 1920;
const camT = (c: Cam) => `translate(${W / 2},${H / 2}) rotate(${c.r ?? 0}) scale(${c.z}) translate(${-c.x},${-c.y})`;

const Defs: React.FC = () => (
  <defs>
    <filter id="dare-pencil" x="-2%" y="-2%" width="104%" height="104%" colorInterpolationFilters="sRGB">
      <feTurbulence type="fractalNoise" baseFrequency="0.03" numOctaves={2} seed={4} result="warp" />
      <feDisplacementMap in="SourceGraphic" in2="warp" scale={9} xChannelSelector="R" yChannelSelector="G" result="w" />
      <feColorMatrix in="w" type="matrix" values="0 0 0 0 0.25  0 0 0 0 0.22  0 0 0 0 0.34  -1.8 -3.54 -0.66 0 3.0" />
    </filter>
    <pattern id="dare-paper" width={24} height={24} patternUnits="userSpaceOnUse" patternTransform="rotate(35)">
      <path d="M0 4 H24 M0 16 H24" stroke="#d8b830" strokeWidth={2} opacity={0.5} />
    </pattern>
    <filter id="dare-desat" x="-50%" y="-50%" width="200%" height="200%" colorInterpolationFilters="sRGB">
      <feColorMatrix type="saturate" values="0.08" />
    </filter>
    <filter id="dare-desat-half" x="-50%" y="-50%" width="200%" height="200%" colorInterpolationFilters="sRGB">
      <feColorMatrix type="saturate" values="0.5" />
    </filter>
    <filter id="dare-whip" x="-10%" y="0" width="120%" height="100%">
      <feGaussianBlur stdDeviation="40 0" />
    </filter>
    <radialGradient id="dare-vig" cx="50%" cy="48%" r="75%">
      <stop offset="0.55" stopColor="#1a0f2e" stopOpacity={0} />
      <stop offset="1" stopColor="#1a0f2e" stopOpacity={0.55} />
    </radialGradient>
  </defs>
);

/** one shot's picture: the world under its camera, graded */
const World: React.FC<{ out: ShotOut; t: number; dx?: number; whip?: number; zoom?: number; replay?: boolean }> = ({ out, t, dx = 0, whip = 0, zoom = 1 }) => {
  const g: Grade = out.grade ?? {};
  const c = { ...out.cam, z: out.cam.z * zoom, x: out.cam.x - dx / (out.cam.z * zoom) };
  const filt = g.desat && g.desat > 0.8 ? "url(#dare-desat)" : g.desat && g.desat > 0.2 ? "url(#dare-desat-half)" : undefined;
  const lit = g.desat && g.desat > 0.8 && out.milo;
  return (
    <g filter={whip > 0.05 ? "url(#dare-whip)" : undefined}>
      <g transform={camT(c)}>
        <g filter={filt}>{out.content}</g>
      </g>
      {g.dark ? <rect width={W} height={H} fill="#120a22" opacity={g.dark} /> : null}
      {lit && out.milo ? (
        <g transform={camT(c)}>
          <defs>
            <clipPath id="dare-milo-lit">
              <circle cx={out.milo[0]} cy={out.milo[1]} r={out.milo[2] * clamp(0.4 + 3 * ((t * 7) % 1))} />
            </clipPath>
          </defs>
          <g clipPath="url(#dare-milo-lit)">{out.content}</g>
          <circle cx={out.milo[0]} cy={out.milo[1]} r={out.milo[2] * 1.06} fill="none" stroke="#ffd23f" strokeWidth={14 / c.z} strokeDasharray={`${out.milo[2] * 7} 9999`} strokeLinecap="round" />
        </g>
      ) : null}
      {g.tint ? <rect width={W} height={H} fill={g.tint} opacity={g.tintOp ?? 0.2} style={{ mixBlendMode: "multiply" }} /> : null}
    </g>
  );
};

export const Dare: React.FC = () => {
  const frame = useCurrentFrame();
  const [ok, setOk] = useState(fontsReady());
  useEffect(() => onFontsReady(() => setOk(true)), []);
  const props = getInputProps() as { noCaptions?: boolean; t?: number; times?: number[] };
  const t = props.t ?? (props.times ? props.times[Math.min(frame, props.times.length - 1)] : frame / FPS);
  const { shot, prev, u } = shotAt(t);
  const out = shot.make(t, u);
  const tr = shot.trans;
  const k = tr ? clamp(u / tr.d) : 1;
  let layer: React.ReactNode;
  let flash = out.flash ?? 0;
  if (tr && k < 1 && prev) {
    if (tr.kind === "fade") {
      const pOut = prev.make(t, t - prev.t0);
      layer = (
        <>
          <World out={pOut} t={t} />
          <g opacity={easeOut(k)}>
            <World out={out} t={t} />
          </g>
        </>
      );
    } else if (tr.kind === "whip") {
      const e = easeOut(k);
      layer = <World out={out} t={t} dx={(1 - e) * 700} whip={1 - e} />;
    } else if (tr.kind === "pop") {
      layer = <World out={out} t={t} zoom={1 + 0.1 * (1 - easeOut(k))} />;
      flash = Math.max(flash, 0.35 * (1 - k));
    } else {
      layer = <World out={out} t={t} />;
      flash = Math.max(flash, 1 - k);
    }
  } else layer = <World out={out} t={t} />;
  const grainSeed = Math.floor(frame / 2);
  return (
    <AbsoluteFill style={{ background: "#120a22" }}>
      {ok ? (
        <svg width={W} height={H} viewBox={`0 0 ${W} ${H}`} style={{ position: "absolute", inset: 0 }}>
          <Defs />
          <ToonDefs />
          <FxDefs />
          {layer}
          <rect width={W} height={H} fill="url(#dare-vig)" />
          {flash > 0.01 ? <rect width={W} height={H} fill="#ffffff" opacity={flash} /> : null}
          <g opacity={0.05}>
            {Array.from({ length: 60 }, (_, i) => (
              <circle key={i} cx={hash(i * 3.1 + grainSeed) * W} cy={hash(i * 7.7 + grainSeed) * H} r={1.5 + hash(i + grainSeed) * 2} fill={i % 2 ? "#ffffff" : "#000000"} />
            ))}
          </g>
        </svg>
      ) : null}
      {!props.noCaptions ? <Captions t={t} /> : null}
    </AbsoluteFill>
  );
};

export const DareCaptionsOnly: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Captions t={frame / FPS} />
    </AbsoluteFill>
  );
};
