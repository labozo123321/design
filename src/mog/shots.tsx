import React from "react";
import { at, start, DURATION } from "./timeline";
import { clamp, easeIn, easeInOut, easeOut, hash, lerp, noise1, seg, talkAt } from "../dare/lib";
import { Char, Face, POSES, Pose, blinkAt, walkPose, Look } from "../dare/Toon";
import { MOM, extra } from "../dare/cast";
import { Burst, Cafeteria, Hall, HomeBath, Kitchen, LockerOpen, Sink, Table } from "../dare/sets";
import { Bokeh, Confetti, Motes, Shafts, Sparkle, SpeedLines } from "../dare/fx";
import { UI_FONT } from "../dare/fonts";
import { GIRL, REX, kai } from "./cast";
import { Beam, Bolt, Dizzy, Icicles, MIRROR, Mirror, Shower, Switch, Yearbook } from "./sets";
import type { Cam, Grade, ShotOut, Trans, Shot } from "../dare/shots";

/**
 * Mog, part 1, shot by shot. Every cut is pinned to a word of the narration (timeline.at).
 *
 * The series twist is planted here and only paid off at the end of the series: the Kai who walks out of
 * the bathroom after "probably the lighting" is the reflection. Hints, in order: the reflection smirks a
 * beat after Kai looks away ("it starts"); in the uneasy close-up it does not blink when he does and its
 * cheek mole is on the wrong side for a mirror; with the light off it is still lit and grinning; from
 * "then Rex noticed" on, Kai's mole is on the other cheek; and in the last shot the reflection winks.
 */

const cam = (x: number, y: number, z: number, r = 0): Cam => ({ x, y, z, r });
const mixCam = (a: Cam, b: Cam, k: number): Cam => ({ x: lerp(a.x, b.x, k), y: lerp(a.y, b.y, k), z: lerp(a.z, b.z, k), r: lerp(a.r ?? 0, b.r ?? 0, k) });
const drift = (c: Cam, t: number, amp = 6): Cam => ({ ...c, x: c.x + noise1(t * 0.6, 1) * amp, y: c.y + noise1(t * 0.5, 2) * amp });
const shake = (c: Cam, t: number, t0: number, amp = 30, d = 0.35): Cam => {
  const k = clamp(1 - (t - t0) / d);
  if (t < t0 || k <= 0) return c;
  return { ...c, x: c.x + noise1(t * 40, 3) * amp * k, y: c.y + noise1(t * 40, 4) * amp * k, r: (c.r ?? 0) + noise1(t * 30, 5) * 1.5 * k };
};
const F = (t: number, seed: number, f: Face = {}): Face => ({ ...f, blink: Math.max(f.blink ?? 0, blinkAt(t, seed)) });
const kf = (t: number, f: Face = {}) => F(t, 7, f);
const rf = (t: number, f: Face = {}) => F(t, 11, f);

/** the mole flips cheeks once the reflection has taken over */
const SWAP_AT = start(14) - 0.05;
const K = (st: number, t: number) => kai(st, t >= SWAP_AT ? -1 : 1);

/** background students walking across */
const Walkers: React.FC<{ t: number; seeds: number[]; y: number; s: number; span: [number, number]; speed?: number }> = ({ t, seeds, y, s, span, speed = 150 }) => (
  <g>
    {seeds.map((sd) => {
      const w = span[1] - span[0];
      const v = speed * (0.8 + hash(sd) * 0.5) * (hash(sd * 3) > 0.5 ? 1 : -1);
      const x = span[0] + ((((hash(sd * 7) * w + v * t) % w) + w) % w);
      return <Char key={sd} look={extra(sd)} x={x} y={y} s={s} pose={{ ...walkPose(t * 1.6 + hash(sd)), headTurn: v > 0 ? 0.4 : -0.4 }} face={F(t, sd, { mouth: hash(sd * 9) > 0.5 ? "smile" : "flat" })} />;
    })}
  </g>
);

/** a fly circling a head */
const Fly: React.FC<{ x: number; y: number; t: number }> = ({ x, y, t }) => {
  const a = t * 4.2;
  const px = x + Math.cos(a) * 190 + Math.sin(t * 11) * 14;
  const py = y + Math.sin(a * 1.3) * 70 + Math.cos(t * 13) * 10;
  const flap = Math.sin(t * 90) > 0 ? 1 : 0.4;
  return (
    <g transform={`translate(${px},${py})`}>
      <ellipse cx={-8} cy={-12} rx={14} ry={9 * flap} fill="#e6f4ff" stroke="#2a1b3d" strokeWidth={3} opacity={0.85} />
      <ellipse cx={8} cy={-12} rx={14} ry={9 * flap} fill="#e6f4ff" stroke="#2a1b3d" strokeWidth={3} opacity={0.85} />
      <ellipse cx={0} cy={0} rx={13} ry={10} fill="#2a1b3d" />
    </g>
  );
};

/** the open door Kai walks into (swung out into the hall, seen edge-on) */
const DoorSlab: React.FC<{ x: number; wob: number }> = ({ x, wob }) => (
  <g transform={`translate(${x},0) skewX(${wob * 3})`}>
    <path d="M-40 -1200 L60 -1160 L60 70 L-40 40Z" fill="#c97b4a" stroke="#5a4a7a" strokeWidth={6} strokeLinejoin="round" />
    <path d="M-40 -1200 L-70 -1210 L-70 30 L-40 40Z" fill="#a85f34" stroke="#5a4a7a" strokeWidth={6} strokeLinejoin="round" />
    <path d="M-10 -1080 L40 -1060 L40 -820 L-10 -840Z" fill="#bfe9ff" stroke="#5a4a7a" strokeWidth={4} />
    <circle cx={44} cy={-560} r={16} fill="#ffd23f" stroke="#5a4a7a" strokeWidth={4} />
  </g>
);

/** a phone camera flash */
const Flash: React.FC<{ x: number; y: number; t: number; seed: number }> = ({ x, y, t, seed }) => {
  const ph = (t * (1.3 + hash(seed) * 0.8) + hash(seed * 3)) % 1;
  const k = ph < 0.12 ? 1 - ph / 0.12 : 0;
  return k > 0 ? <circle cx={x} cy={y} r={60 + 80 * k} fill="url(#fx-soft)" opacity={k} style={{ mixBlendMode: "screen" }} /> : null;
};

/** a jar: hair gel (blue, with a gold swoop) or mayonnaise (white, yellow lid) */
const Jar: React.FC<{ x: number; y: number; s?: number; kind: "gel" | "mayo"; rot?: number; open?: number }> = ({ x, y, s = 1, kind, rot = 0, open = 0 }) => {
  const body = kind === "gel" ? "#3a6bd6" : "#fffaf0";
  const lid = kind === "gel" ? "#ffd23f" : "#ffcc33";
  return (
    <g transform={`translate(${x},${y}) rotate(${rot}) scale(${s})`}>
      <rect x={-70} y={-120} width={140} height={150} rx={30} fill={body} stroke="#2a1b3d" strokeWidth={6} />
      <rect x={-56} y={-100} width={30} height={100} rx={14} fill="#ffffff" opacity={0.35} />
      {kind === "gel" ? (
        <path d="M-30 -30 Q0 -90 34 -60 Q10 -60 0 -30" fill="#ffd23f" stroke="#2a1b3d" strokeWidth={3} />
      ) : (
        <g>
          <rect x={-50} y={-70} width={100} height={50} rx={10} fill="#ffd23f" stroke="#2a1b3d" strokeWidth={3} />
          <circle cx={0} cy={-45} r={14} fill="#ff6b3d" />
        </g>
      )}
      <g transform={`translate(${open * 60},${-open * 90}) rotate(${open * 30})`}>
        <rect x={-76} y={-150} width={152} height={40} rx={12} fill={lid} stroke="#2a1b3d" strokeWidth={6} />
      </g>
      {kind === "mayo" && open > 0.5 ? <path d="M-50 -118 Q0 -140 50 -118" stroke="#fffde8" strokeWidth={22} strokeLinecap="round" fill="none" /> : null}
    </g>
  );
};

/** cucumber slices on the eyes */
const Cucumbers: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x},${y}) scale(${s})`}>
    {[-1, 1].map((sd) => (
      <g key={sd}>
        <circle cx={sd * 44} cy={8} r={34} fill="#bff08a" stroke="#3c8a2e" strokeWidth={7} />
        {[0, 1, 2, 3, 4, 5].map((k) => (
          <circle key={k} cx={sd * 44 + Math.cos(k) * 16} cy={8 + Math.sin(k) * 16} r={3} fill="#e9ffd0" />
        ))}
      </g>
    ))}
  </g>
);

/** the bathroom with the mirror: Kai on the left facing it, the reflection in the glass */
const REF_X = 280;
const bathroom = (
  t: number,
  night: boolean,
  real: React.ReactNode,
  refl: React.ReactNode,
  opts: { dark?: number; switchOn?: boolean; mirrorLit?: number } = {},
) => (
  <>
    <HomeBath t={t} night={night} />
    <Switch x={-700} y={-900} on={opts.switchOn ?? true} />
    <Mirror t={t} inside={refl} lit={opts.mirrorLit ?? 1} />
    <Sink t={t} />
    {real}
    {opts.dark ? (
      <path
        d={`M-3000 -3000 H3000 V3000 H-3000Z M${MIRROR.x} ${MIRROR.y} V${MIRROR.y + MIRROR.h} H${MIRROR.x + MIRROR.w} V${MIRROR.y}Z`}
        fill="#07040f"
        fillRule="evenodd"
        opacity={opts.dark}
      />
    ) : null}
  </>
);
/** Kai at the sink, three-quarter turned toward the mirror */
const atSink = (look: Look, pose: Pose, face: Face, x = -280) => <Char look={look} x={x} y={40} s={1} pose={{ headTurn: 0.55, ...pose }} face={face} shadow={false} />;
/** his reflection, flipped, behind the glass */
const reflection = (look: Look, pose: Pose, face: Face) => <Char look={look} x={REF_X} y={-100} s={0.94} flip pose={{ headTurn: 0.55, ...pose }} face={face} shadow={false} />;

// the day counter and glow-up meter shown by the HUD
export const DAYS: [number, number][] = [
  [start(5), 1],
  [at(6, "Skincare!") - 0.03, 2],
  [at(6, "Cold") - 0.03, 3],
  [start(8), 4],
  [start(9), 9],
  [start(10), 14],
  [start(11), 20],
  [start(12), 24],
  [start(14), 27],
  [at(15, "Picture"), 29],
  [start(16), 30],
];
export const GLOW: [number, number][] = [
  [start(5), 3],
  [at(6, "Skincare!") - 0.03, 6],
  [at(6, "Cold") - 0.03, 9],
  [start(8), 12],
  [start(9), 31],
  [start(10), 55],
  [start(11), 80],
  [start(12), 86],
  [start(14), 92],
];
export const HUD_ON = start(5) - 0.05;
export const HUD_OFF = start(16) + 0.4;

const S: Shot[] = [];
const add = (name: string, t0: number, t1: number, make: Shot["make"], trans?: Trans) => S.push({ name, t0, t1, make, trans });

// 0. "My name's Kai." The hallway; Kai at his locker, day one: mop, acne, the stained hoodie.
const C_MOG = at(0, "mog") - 0.05;
add("kai", 0, C_MOG, (t) => {
  const k = easeInOut(seg(t, 0, C_MOG));
  const deter = t > at(0, "thirty") - 0.1;
  return {
    cam: drift(mixCam(cam(-40, -560, 0.95), cam(0, -640, 1.75), k), t),
    content: (
      <>
        <Hall t={t} x0={-1400} x1={1400} />
        <Walkers t={t} seeds={[41, 42, 43, 44]} y={-60} s={0.8} span={[-1300, 1300]} />
        <Char look={K(0, t)} x={0} y={60} s={1.02} pose={{ ...POSES.hunch, headTurn: 0.45, armL: { a: 12, b: -100 } }} holdL="sketchbook" face={kf(t, { eyes: deter ? "half" : "open", brows: deter ? "angry" : "worry", mouth: "flat", look: [0.7, 0], talk: talkAt(t, 0.3, 0.8) * 0.4 })} />
      </>
    ),
  };
});

// 1. "...mog Rex Holloway." Rex comes down the hall in slow motion, light behind him.
add("rex", C_MOG, start(1) - 0.05, (t) => {
  const t0 = C_MOG;
  const x = -60 + (t - t0) * 40;
  return {
    cam: drift(mixCam(cam(x, -560, 1.0), cam(x, -620, 1.22), easeOut(seg(t, t0, t0 + 1.6))), t),
    content: (
      <>
        <Hall t={t} x0={-1400} x1={1400} />
        <Shafts x={300} y={-2000} n={4} spread={300} len={2600} w={160} angle={18} t={t} op={0.7} />
        <Char look={GIRL} x={-520} y={-40} s={0.85} pose={{ ...POSES.hold, headTurn: 0.5 }} holdL="sketchbook" face={F(t, 3, { eyes: "wide", mouth: "o", blush: 0.6, look: [0.8, 0] })} />
        <Char look={extra(51)} x={560} y={-40} s={0.85} pose={{ ...POSES.stand, headTurn: -0.5 }} face={F(t, 4, { eyes: "wide", mouth: "o", look: [-0.8, 0] })} />
        <Char look={{ ...REX, shades: 1 }} x={x} y={120} s={1.05} pose={{ ...walkPose((t - t0) * 0.7, 0.8, 1), headTilt: -4 }} face={rf(t, { mouth: "smirk", brows: "flat" })} />
        <Sparkle x={x + 90} y={-940} s={1.2} k={seg(t, t0 + 0.4, t0 + 1.0)} />
        <Sparkle x={x - 60} y={-500} s={0.8} k={seg(t, t0 + 0.9, t0 + 1.5)} />
        <Motes x={-600} y={-1600} w={1400} h={1500} n={40} t={t} seed={3} />
      </>
    ),
    grade: { warm: 0.3 },
  };
}, { kind: "whip", d: 0.22 });

// 2. "Small problem." Back on Kai, deadpan.
add("small", start(1) - 0.05, start(2) - 0.05, (t) => {
  const t0 = start(1) - 0.05;
  return {
    cam: drift(mixCam(cam(0, -630, 2.5), cam(0, -630, 2.75), seg(t, t0, t0 + 1.3)), t, 2),
    content: (
      <>
        <Hall t={t} x0={-1400} x1={1400} />
        <Char look={K(0, t)} x={0} y={60} s={1.02} pose={{ ...POSES.hunch, armL: { a: 12, b: -100 } }} holdL="sketchbook" face={kf(t, { eyes: "half", brows: "flat", mouth: "flat", look: [0, 0] })} />
      </>
    ),
  };
}, { kind: "pop", d: 0.15 });

// 3. "Rex looks like a movie poster." Gold burst, hero pose, a poster frame.
add("poster", start(2) - 0.05, at(2, "I") - 0.05, (t) => {
  const t0 = start(2) - 0.05;
  return {
    cam: drift(mixCam(cam(0, -560, 0.86), cam(0, -600, 0.96), easeOut(seg(t, t0, t0 + 1.6))), t, 3),
    content: (
      <>
        <Burst t={t} c1="#ffb800" c2="#ffe45c" cx={0} cy={-620} />
        <Confetti t={t} t0={t0} x={-700} y={-1600} w={1400} h={300} n={70} />
        <Char look={{ ...REX, shades: 1 }} x={0} y={60} s={1.12} pose={{ ...POSES.hipsHands, headTilt: -6 }} face={rf(t, { mouth: "smirk", brows: "flat" })} />
        <Sparkle x={120} y={-930} s={1.5} k={seg(t, t0 + 0.2, t0 + 0.8)} />
        <Sparkle x={-140} y={-420} s={1.1} k={seg(t, t0 + 0.6, t0 + 1.2)} />
        <rect x={-500} y={-1460} width={1000} height={1620} rx={20} fill="none" stroke="#ffffff" strokeWidth={34} />
        <rect x={-470} y={-1430} width={940} height={1560} rx={12} fill="none" stroke="#2a1b3d" strokeWidth={6} opacity={0.4} />
      </>
    ),
  };
}, { kind: "flash", d: 0.16 });

// 4. "I look like the before picture." Flat grey, a BEFORE label, a fly.
add("before", at(2, "I") - 0.05, start(3) - 0.05, (t) => {
  const t0 = at(2, "I") - 0.05;
  return {
    cam: drift(mixCam(cam(0, -540, 0.95), cam(0, -600, 1.12), easeOut(seg(t, t0, t0 + 1.6))), t, 2),
    content: (
      <>
        <rect x={-2000} y={-2600} width={4000} height={4000} fill="#a5a3b3" />
        <rect x={-2000} y={60} width={4000} height={1400} fill="#8e8c9e" />
        <Char look={K(0, t)} x={0} y={60} s={1.08} pose={{ ...POSES.hunch, headTilt: 5 }} face={kf(t, { eyes: "half", brows: "worry", mouth: "frown", look: [0, 0.2] })} />
        <Fly x={10} y={-720} t={t} />
        <rect x={-500} y={-1460} width={1000} height={1620} rx={20} fill="none" stroke="#ffffff" strokeWidth={34} />
        <g transform="translate(0,-1250) rotate(-4)">
          <rect x={-230} y={-70} width={460} height={130} rx={18} fill="#2a1b3d" />
          <text x={0} y={36} textAnchor="middle" fontFamily={UI_FONT} fontWeight={900} fontSize={96} fill="#ffffff" letterSpacing={6}>
            BEFORE
          </text>
        </g>
      </>
    ),
    grade: { desat: 0.5 },
  };
}, { kind: "pop", d: 0.14 });

// 5. "Last week, he walked past me, and I walked into a door."
const BONK = at(3, "door.") - 0.04;
add("door", start(3) - 0.05, start(4) - 0.05, (t) => {
  const t0 = start(3) - 0.05;
  const hit = t >= BONK;
  const kx = hit ? 560 - easeOut(seg(t, BONK, BONK + 0.35)) * 90 : lerp(-520, 560, easeIn(seg(t, t0, BONK)) * 0.35 + seg(t, t0, BONK) * 0.65);
  const rx = lerp(1250, -1100, seg(t, t0, BONK + 0.4));
  const turn = clamp((kx - rx) / 700, -0.7, 0.7);
  const fall = easeOut(seg(t, BONK + 0.12, BONK + 0.4));
  const kaiPose: Pose = hit
    ? fall > 0.5
      ? { sit: true, armR: { a: 40, b: -40 }, armL: { a: 40, b: -40 }, headTilt: Math.sin(t * 9) * 6 }
      : { armR: { a: 60, b: 20 }, armL: { a: 60, b: 20 }, lean: -10 }
    : { ...walkPose((t - t0) * 1.8), headTurn: -turn };
  const base = mixCam(cam(lerp(-200, 420, seg(t, t0, BONK)), -620, 0.82), cam(480, -560, 1.4), easeOut(seg(t, BONK - 0.1, BONK + 0.3)));
  return {
    cam: shake(drift(base, t), t, BONK, 46, 0.45),
    flash: hit ? clamp(0.5 - (t - BONK) * 3) : 0,
    content: (
      <>
        <Hall t={t} x0={-1400} x1={1800} />
        <DoorSlab x={680} wob={hit ? Math.sin((t - BONK) * 40) * clamp(1 - (t - BONK) * 2) : 0} />
        <Char look={K(0, t)} x={kx} y={fall > 0.5 ? 70 : 40} s={1.0} pose={kaiPose} holdL={hit ? "none" : "sketchbook"} face={kf(t, hit ? { eyes: "closed", brows: "worry", mouth: "wavy", tears: 0.3 } : { eyes: "wide", brows: "up", mouth: "o", blush: 0.7, look: [-turn, 0] })} />
        {hit ? <Dizzy x={kx} y={(fall > 0.5 ? 70 : 40) - 800} t={t} k={seg(t, BONK + 0.1, BONK + 0.3)} /> : null}
        <Char look={{ ...REX, shades: 1 }} x={rx} y={200} s={1.05} pose={{ ...walkPose((t - t0) * 1.4, 1, 1), headTurn: -0.5 }} face={rf(t, { mouth: "smirk" })} />
      </>
    ),
  };
}, { kind: "whip", d: 0.2 });

// 6. "Everyone saw." Phones up around him.
add("everyone", start(4) - 0.05, start(5) - 0.05, (t) => {
  const t0 = start(4) - 0.05;
  const ring = [
    { x: -620, y: -40, sd: 61, f: false },
    { x: -330, y: -80, sd: 62, f: false },
    { x: 330, y: -80, sd: 63, f: true },
    { x: 640, y: -40, sd: 64, f: true },
  ];
  return {
    cam: drift(mixCam(cam(0, -600, 0.78), cam(0, -560, 1.0), easeOut(seg(t, t0, t0 + 1.4))), t),
    content: (
      <>
        <Hall t={t} x0={-1400} x1={1400} />
        <Char look={{ ...REX, shades: 1 }} x={980} y={-160} s={0.82} pose={{ ...walkPose(t * 1.3), headTurn: -0.6 }} face={rf(t, { mouth: "smirk" })} />
        {ring.map((r, i) => (
          <g key={i}>
            <Char look={extra(r.sd)} x={r.x} y={r.y} s={0.95} flip={r.f} pose={{ ...POSES.phone, headTurn: r.f ? 0.3 : 0.3 }} holdR="phone" face={F(t, r.sd, { mouth: i % 2 ? "grin" : "teeth", eyes: i % 2 ? "happy" : "open", look: [r.f ? 0.5 : 0.5, 0.5] })} />
            <Flash x={r.x + (r.f ? -110 : 110)} y={r.y - 640} t={t} seed={r.sd} />
          </g>
        ))}
        <Char look={K(0, t)} x={0} y={120} s={1.0} pose={{ sit: true, armR: { a: 40, b: -40 }, armL: { a: 40, b: -40 }, headNod: 10 }} face={kf(t, { eyes: "half", brows: "worry", mouth: "wavy", blush: 1, sweat: 0.6 })} />
        <Dizzy x={0} y={-640} t={t} k={clamp(1 - seg(t, t0 + 0.8, t0 + 1.3))} />
      </>
    ),
  };
}, { kind: "fade", d: 0.2 });

// 7. "So tonight, it starts." The bathroom mirror at night. Hint: the reflection smirks a beat after he looks away.
const MIRROR_TWITCH = start(6) - 0.5;
add("tonight", start(5) - 0.05, at(6, "Mewing!") - 0.26, (t) => {
  const t0 = start(5) - 0.05;
  const fist = t > at(5, "starts.") - 0.1;
  const away = t > MIRROR_TWITCH;
  const look = K(0, t);
  const pose: Pose = fist ? { armR: { a: 150, b: -100 }, armL: { a: 8, b: -10 } } : { armR: { a: 8, b: -10 }, armL: { a: 8, b: -10 } };
  return {
    cam: drift(mixCam(cam(0, -740, 1.12), cam(10, -740, 1.28), easeInOut(seg(t, t0, t0 + 1.6))), t, 3),
    content: bathroom(
      t,
      true,
      atSink(look, { ...pose, headTurn: away ? 0.1 : 0.55, headNod: away ? 8 : 0 }, kf(t, { eyes: away ? "down" : "half", brows: fist ? "angry" : "flat", mouth: "flat" })),
      reflection(look, pose, F(t, 7, { eyes: "half", brows: fist ? "angry" : "flat", mouth: away ? "smirk" : "flat" })),
    ),
    grade: { tint: "#4a3ab0", tintOp: 0.16 },
  };
}, { kind: "fade", d: 0.3 });

// 8-10. "Mewing! Skincare! Cold showers!"
const C_SKIN = at(6, "Skincare!") - 0.03;
const C_COLD = at(6, "Cold") - 0.03;
add("mew", at(6, "Mewing!") - 0.26, C_SKIN, (t) => ({
  cam: drift(cam(0, -640, 2.6), t, 2),
  content: (
    <>
      <Burst t={t} c1="#7a4bd6" c2="#a98bff" cx={0} cy={-640} />
      <SpeedLines cx={0} cy={-640} t={t} r0={300} r1={1200} />
      <Char look={{ ...K(0.04, t), jaw: 0.5 }} x={0} y={0} s={1} pose={{ headTilt: -8 }} face={kf(t, { eyes: "wide", brows: "angry", mouth: "flat", sweat: 0.5 })} />
    </>
  ),
}), { kind: "pop", d: 0.12 });
add("skin", C_SKIN, C_COLD, (t) => ({
  cam: drift(cam(0, -640, 2.5), t, 2),
  content: (
    <>
      <Burst t={t} c1="#16b3a3" c2="#7cf2d4" cx={0} cy={-640} />
      <Char look={{ ...K(0.06, t), mask: 1, hair: "fresh", hairColor: "#ffffff", top: "tee", topColor: "#ffffff" }} x={0} y={0} s={1} pose={{ headTilt: 4 }} face={kf(t, { eyes: "closed", mouth: "smile" })} />
      <Cucumbers x={0} y={-608} s={1} />
    </>
  ),
}), { kind: "pop", d: 0.12 });

// "The cold showers were a mistake." Confident, then frozen.
add("shower", C_COLD, start(8) - 0.05, (t) => {
  const t0 = C_COLD;
  const cold = t > start(7) - 0.05;
  const shiver = cold ? Math.sin(t * 70) * 8 : 0;
  const ice = seg(t, start(7), start(8) - 0.2);
  return {
    cam: drift(mixCam(cam(0, -700, 1.1), cam(0, -640, 1.9), easeInOut(seg(t, start(7) - 0.05, start(7) + 1.0))), t, 3),
    content: (
      <>
        <Shower t={t} on={seg(t, t0 + 0.2, t0 + 0.3)} />
        <Char
          look={{ ...K(0.08, t), top: "tee", topColor: "#ffd23f", hair: cold ? "mop" : "mop" }}
          x={shiver}
          y={40}
          s={1}
          pose={cold ? { armR: { a: 60, b: -150 }, armL: { a: 60, b: -150 }, headNod: 6 } : POSES.hipsHands}
          face={kf(t, cold ? { eyes: "wide", brows: "worry", mouth: "chatter", blush: 0 } : { eyes: "happy", brows: "up", mouth: "grin" })}
        />
        <Icicles x={shiver} y={40 - 700} k={ice} />
        {cold ? <rect x={-3000} y={-3000} width={6000} height={6000} fill="#6fc8ff" opacity={0.2 * clamp((t - start(7)) * 3)} style={{ mixBlendMode: "multiply" }} /> : null}
      </>
    ),
  };
}, { kind: "pop", d: 0.12 });

// 11. "Day four. I mewed so hard, I bit my tongue."
const BIT = at(8, "bit") - 0.02;
add("tongue", start(8) - 0.05, start(9) - 0.05, (t) => {
  const t0 = start(8) - 0.05;
  const bit = t >= BIT;
  const strain = seg(t, at(8, "mewed"), BIT);
  return {
    cam: shake(drift(mixCam(cam(-300, -720, 1.4), cam(-300, -640, 2.3 + 0.2 * strain), easeInOut(seg(t, t0, BIT))), t, 2 + strain * 6), t, BIT, 40, 0.5),
    flash: bit ? clamp(0.6 - (t - BIT) * 3) : 0,
    content: (
      <>
        <Burst t={t} c1={bit ? "#ff4f6b" : "#ffb38a"} c2={bit ? "#ff9fb0" : "#ffd6b0"} cx={-300} cy={-640} />
        <Char
          look={{ ...K(0.12, t), jaw: 0.12 + strain * 0.4 }}
          x={-300 + (bit ? 0 : Math.sin(t * 50) * strain * 5)}
          y={0}
          s={1}
          pose={bit ? { armR: { a: 30, b: -150 }, armL: { a: 8, b: 6 }, headTilt: 10 } : { armR: { a: 8, b: -10 }, armL: { a: 8, b: -10 }, headNod: -strain * 6 }}
          face={kf(t, bit ? { eyes: "closed", brows: "worry", mouth: "tongue", tears: 0.8 } : { eyes: strain > 0.4 ? "closed" : "half", brows: "angry", mouth: "flat", sweat: strain })}
        />
        {bit ? <Dizzy x={-300} y={-800} t={t} k={seg(t, BIT, BIT + 0.2)} color="#ffffff" /> : null}
      </>
    ),
  };
}, { kind: "flash", d: 0.15 });

// 12. "Day nine. Mom asked if I was okay. I said, I'm ascending." Fresh haircut; a beam of light.
const ASC = at(9, "ascending.") - 0.05;
add("ascend", start(9) - 0.05, start(10) - 0.05, (t) => {
  const asked = t > at(9, "Mom") - 0.05;
  const up = easeInOut(seg(t, ASC, ASC + 0.6));
  const momTalk = talkAt(t, at(9, "Mom"), at(9, "okay.") + 0.3, 3);
  return {
    cam: drift(mixCam(cam(70, -720, 1.1), cam(-60, -760 - up * 60, 1.45), easeInOut(seg(t, at(9, "said,") - 0.2, ASC + 0.5))), t),
    content: (
      <>
        <Kitchen t={t} />
        <Beam x={-60} t={t} k={up} />
        <Char
          look={K(0.3, t)}
          x={-60}
          y={-up * 90}
          s={1.0}
          shadow={up < 0.3}
          pose={up > 0 ? { armR: { a: lerp(10, 110, up), b: 10 }, armL: { a: lerp(10, 110, up), b: 10 }, headTilt: -6 * up, liftR: up * 20, liftL: up * 20 } : { armR: { a: 8, b: 6 }, armL: { a: 16, b: -100 }, headTurn: asked ? 0.5 : 0.2 }}
          holdL={up > 0 ? "none" : "bottle"}
          face={kf(t, up > 0 ? { eyes: "closed", brows: "up", mouth: "smile" } : { eyes: "open", brows: "flat", mouth: "flat", look: [0.6, 0] })}
        />
        <Char look={MOM} x={300} y={-10} s={1.06} pose={{ armR: { a: 30, b: -100 }, armL: { a: 30, b: -100 }, headTurn: -0.45 }} face={F(t, 8, up > 0.2 ? { eyes: "wide", brows: "up", mouth: "o" } : { eyes: "open", brows: "worry", mouth: "flat", talk: momTalk, look: [-0.6, 0] })} />
        {up > 0.4 ? <Sparkle x={-60} y={-1000 - up * 90} s={1.4} k={seg(t, ASC + 0.3, ASC + 0.8)} /> : null}
      </>
    ),
  };
}, { kind: "whip", d: 0.22 });

// 13. "Day fourteen. A girl in the hallway looked at me."
const LOOKED = at(10, "looked") - 0.1;
add("girl", start(10) - 0.05, at(10, "On") - 0.05, (t) => {
  const t0 = start(10) - 0.05;
  const kx = lerp(-700, 60, seg(t, t0, at(10, "On")));
  const glance = easeOut(seg(t, LOOKED, LOOKED + 0.3));
  return {
    cam: drift(cam(lerp(-260, 200, seg(t, t0, at(10, "On"))), -640, 1.0), t),
    content: (
      <>
        <Hall t={t} x0={-1400} x1={1400} />
        <Walkers t={t} seeds={[71, 72, 73]} y={-80} s={0.78} span={[-1400, 1400]} />
        <Char look={GIRL} x={420} y={-20} s={0.95} pose={{ ...POSES.hold, headTurn: lerp(0.5, -0.5, glance) }} holdL="sketchbook" face={F(t, 3, { eyes: "open", mouth: glance > 0.5 ? "smile" : "flat", look: [lerp(0.6, -0.8, glance), 0] })} />
        <Char look={K(0.55, t)} x={kx} y={100} s={1.0} pose={{ ...walkPose((t - t0) * 1.6, 0.9, 0.4), headTurn: 0.4 }} face={kf(t, { eyes: glance > 0.5 ? "wide" : "open", brows: glance > 0.5 ? "up" : "flat", mouth: glance > 0.5 ? "o" : "smile", look: [0.8, 0] })} />
      </>
    ),
  };
}, { kind: "fade", d: 0.3 });

// 14. "On purpose." She smiles; he goes red.
add("purpose", at(10, "On") - 0.05, start(11) - 0.05, (t) => {
  const t0 = at(10, "On") - 0.05;
  const k = easeOut(seg(t, t0, t0 + 0.8));
  return {
    cam: drift(mixCam(cam(-20, -640, 1.6), cam(-20, -660, 1.8), k), t, 3),
    content: (
      <>
        <Burst t={t} c1="#ff8fb8" c2="#ffc2dc" cx={0} cy={-640} />
        <Bokeh x={-800} y={-1400} w={1600} h={1200} n={18} t={t} seed={9} colors={["#ffffff", "#ffe3f0", "#fff3b0"]} op={0.7} />
        <Char look={GIRL} x={-260} y={0} s={0.98} pose={{ ...POSES.hold, headTurn: 0.45, headTilt: 6 }} holdL="sketchbook" face={F(t, 3, { eyes: "happy", mouth: "smile", blush: 0.7, look: [0.7, 0] })} />
        <Char look={K(0.55, t)} x={250} y={0} s={1.0} pose={{ armR: { a: 150, b: -110 }, armL: { a: 8, b: 6 }, headTurn: -0.45 }} face={kf(t, { eyes: "wide", brows: "up", mouth: "tiny", blush: 0.4 + 0.6 * k, look: [-0.7, 0] })} />
        <Sparkle x={250} y={-860} s={1} k={seg(t, t0 + 0.3, t0 + 0.8)} color="#ff6b9a" />
      </>
    ),
  };
}, { kind: "pop", d: 0.14 });

// 15. "Day twenty. I barely recognize myself." Daylight mirror; jaw, cut, posture. All in sync.
add("recognize", start(11) - 0.05, start(12) - 0.05, (t) => {
  const t0 = start(11) - 0.05;
  const look = K(0.8, t);
  const touch = t > at(11, "barely") - 0.1;
  const pose: Pose = touch ? { armR: { a: 22, b: -138 }, armL: { a: 8, b: 6 }, headTilt: -6 } : { armR: { a: 8, b: 6 }, armL: { a: 8, b: 6 } };
  const f = kf(t, { eyes: "open", brows: touch ? "raise" : "flat", mouth: touch ? "smirk" : "smile" });
  const sweep = seg(t, t0 + 0.4, t0 + 1.4);
  return {
    cam: drift(mixCam(cam(0, -740, 1.12), cam(20, -740, 1.28), easeInOut(seg(t, t0, start(12)))), t, 3),
    content: (
      <>
        {bathroom(t, false, atSink(look, pose, f), <>{reflection(look, pose, f)}<path d={`M${MIRROR.x - 200 + sweep * 1000} ${MIRROR.y} l-200 ${MIRROR.h}`} stroke="#ffffff" strokeWidth={70} opacity={0.4 * Math.sin(sweep * Math.PI)} /></>)}
        <Sparkle x={-250} y={-500} s={1} k={seg(t, at(11, "recognize") - 0.1, at(11, "recognize") + 0.5)} />
        <Sparkle x={300} y={-540} s={0.8} k={seg(t, at(11, "recognize"), at(11, "recognize") + 0.6)} />
      </>
    ),
  };
}, { kind: "flash", d: 0.16 });

// 16. "Weird thing, though. Lately, my reflection looks more ready than me." Night, dim, push into the glass.
// Hints: Kai blinks, the reflection does not; its mole is on the wrong side; it settles into a smirk.
const READY = at(12, "ready") - 0.05;
add("uneasy", start(12) - 0.05, start(13) - 0.05, (t) => {
  const t0 = start(12) - 0.05;
  const look = K(0.86, t);
  const kBlink = clamp(1 - Math.abs(t - (at(12, "Lately,") + 0.05)) / 0.09);
  const pose: Pose = { armR: { a: 18, b: -30 }, armL: { a: 18, b: -30 }, lean: 6 };
  const push = easeInOut(seg(t, t0, start(13)));
  return {
    cam: drift(mixCam(cam(0, -740, 1.15), cam(REF_X, -640, 2.25), push), t, 2),
    content: bathroom(
      t,
      true,
      atSink(look, pose, { eyes: "half", brows: "worry", mouth: "flat", blink: Math.max(kBlink, blinkAt(t, 7)) }),
      reflection({ ...look, mole: -1 }, pose, { eyes: "half", brows: t > READY ? "flat" : "worry", mouth: t > READY + 0.3 ? "smirk" : "flat", look: t > READY ? [0.25, 0] : [0, 0] }),
    ),
    grade: { tint: "#2a2f8a", tintOp: 0.3, dark: 0.12 },
  };
}, { kind: "fade", d: 0.35 });

// 17. "Probably the lighting." He shrugs and flicks the switch; with the light off, the mirror is still lit.
const FLICK = at(13, "lighting.") - 0.05;
add("lighting", start(13) - 0.05, start(14) - 0.05, (t) => {
  const t0 = start(13) - 0.05;
  const look = K(0.86, t);
  const off = t > FLICK && !(t > FLICK + 0.12 && t < FLICK + 0.2) && !(t > FLICK + 0.3 && t < FLICK + 0.36);
  const realPose: Pose = t < FLICK - 0.25 ? { armR: { a: 50, b: 40 }, armL: { a: 50, b: 40 }, headTurn: -0.1 } : { armR: { a: 100, b: 0 }, armL: { a: 8, b: 6 }, headTurn: -0.5 };
  const mirrorPose: Pose = { armR: { a: 18, b: -30 }, armL: { a: 18, b: -30 }, headTurn: 0 };
  return {
    cam: drift(mixCam(cam(-160, -740, 1.12), cam(-40, -740, 1.0), easeInOut(seg(t, t0, start(14)))), t, 2),
    content: bathroom(
      t,
      true,
      atSink(look, realPose, kf(t, { eyes: "open", brows: "up", mouth: "smile", look: [-0.5, 0] }), -420),
      reflection({ ...look, mole: -1 }, off ? mirrorPose : { armR: { a: 50, b: 40 }, armL: { a: 50, b: 40 }, headTurn: -0.1 }, off ? { eyes: "open", brows: "flat", mouth: "grin", look: [-0.3, 0.1] } : rf(t, { eyes: "open", brows: "up", mouth: "smile" })),
      { dark: off ? 0.9 : 0, switchOn: !off },
    ),
    grade: { tint: "#2a2f8a", tintOp: 0.2 },
  };
}, { kind: "fade", d: 0.2 });

// 18. "Then Rex noticed." Shades come down; the bolt between them.
const NOTICED = at(14, "noticed.") - 0.08;
add("noticed", start(14) - 0.05, start(15) - 0.05, (t) => {
  const t0 = start(14) - 0.05;
  const shades = 1 - 0.5 * easeOut(seg(t, NOTICED, NOTICED + 0.3));
  const bolt = seg(t, NOTICED + 0.25, NOTICED + 0.4);
  const kx = lerp(-640, -330, seg(t, t0, start(15)));
  return {
    cam: drift(mixCam(cam(-60, -660, 0.8), cam(40, -660, 0.9), easeInOut(seg(t, t0, start(15)))), t),
    content: (
      <>
        <Hall t={t} x0={-1400} x1={1400} />
        <Char look={{ ...REX, shades }} x={420} y={40} s={1.05} pose={{ armR: { a: 30, b: -100 }, armL: { a: 8, b: 6 }, headTurn: -0.5, lean: -4 }} face={rf(t, { eyes: t > NOTICED ? "half" : "open", brows: t > NOTICED ? "angry" : "flat", mouth: "flat", look: [-0.8, 0] })} />
        <Char look={K(0.92, t)} x={kx} y={60} s={1.0} pose={{ ...walkPose((t - t0) * 1.4, 0.8, 0.6), headTurn: 0.5 }} face={kf(t, { eyes: "open", brows: t > NOTICED + 0.3 ? "angry" : "flat", mouth: "flat", look: [0.8, 0] })} />
        <Bolt x0={kx + 60} y0={-650} x1={380} y1={-700} t={t} k={bolt} />
      </>
    ),
    grade: { tint: "#3a2a9a", tintOp: 0.12 },
  };
}, { kind: "whip", d: 0.2 });

// 19. "Nice glow-up, bro. Picture day's Friday. Let's see who wins." Rex close; points; a wink.
add("rex-talk", start(15) - 0.05, start(16) - 0.05, (t) => {
  const t0 = start(15) - 0.05;
  const talk = talkAt(t, start(15), at(15, "Friday.") + 0.35, 5) + talkAt(t, at(15, "Let's"), at(15, "wins.") + 0.3, 6);
  const point = t > at(15, "Picture") - 0.1 && t < at(15, "Let's");
  const wink = t > at(15, "wins.") - 0.05 && t < at(15, "wins.") + 0.45;
  return {
    cam: drift(mixCam(cam(0, -620, 2.0), cam(0, -640, 2.3), easeInOut(seg(t, t0, start(16)))), t, 3),
    content: (
      <>
        <Hall t={t} x0={-1400} x1={1400} />
        <Bokeh x={-900} y={-1400} w={1800} h={1200} n={14} t={t} seed={13} op={0.5} />
        <Char
          look={{ ...REX, shades: 0 }}
          x={0}
          y={0}
          s={1.0}
          pose={point ? { armR: { a: 70, b: -10 }, armL: { a: 8, b: 6 }, headTilt: -4 } : { armR: { a: 30, b: -100 }, armL: { a: 8, b: 6 }, headTilt: -6 }}
          holdR="none"
          face={{ ...rf(t, { eyes: "half", brows: "flat", mouth: talk > 0.05 ? "open" : "smirk", talk }), wink: wink ? 1 : undefined }}
        />
        <Shafts x={-500} y={-1700} n={3} spread={260} len={1500} w={120} angle={-20} t={t} op={0.35} />
      </>
    ),
  };
}, { kind: "pop", d: 0.14 });

// 20. "Friday. The whole school votes on the yearbook photos. If I lose, I'm the before picture. Forever."
const STAMP = at(16, "before") - 0.05;
add("yearbook", start(16) - 0.05, start(17) - 0.05, (t) => {
  const tallyR = 26 * easeOut(seg(t, at(16, "votes") - 0.1, STAMP));
  const tallyK = 8 * easeOut(seg(t, at(16, "votes"), at(16, "lose,")));
  const stamped = t >= STAMP;
  const z = easeInOut(seg(t, at(16, "If"), STAMP));
  const forever = easeInOut(seg(t, at(16, "Forever.") - 0.1, start(17)));
  const kaiLook = stamped ? { ...K(0, t), mole: 1 } : K(0.92, t);
  return {
    cam: shake(drift(mixCam(mixCam(cam(0, -120, 0.58), cam(450, -200, 1.0), z), cam(450, -230, 1.35), forever), t, 3), t, STAMP, 26, 0.35),
    flash: stamped ? clamp(0.35 - (t - STAMP) * 2) : 0,
    content: (
      <Yearbook
        t={t}
        tallyL={tallyR}
        tallyR={tallyK}
        stamp={seg(t, STAMP, STAMP + 0.18)}
        left={<Char look={{ ...REX, shades: 0 }} x={-450} y={360} s={0.95} pose={POSES.stand} face={rf(t, { mouth: "smirk", brows: "flat" })} shadow={false} />}
        right={
          <g filter={stamped ? "url(#dare-desat)" : undefined}>
            <Char look={kaiLook} x={450} y={360} s={0.95} pose={stamped ? POSES.hunch : POSES.stand} face={kf(t, stamped ? { eyes: "half", brows: "worry", mouth: "frown" } : { eyes: "open", brows: "worry", mouth: "smile", sweat: seg(t, at(16, "If"), STAMP) })} shadow={false} />
          </g>
        }
      />
    ),
  };
}, { kind: "flash", d: 0.16 });

// 21. "So, chat. What do I do?" Straight down the lens.
add("chat", start(17) - 0.05, start(18) - 0.05, (t) => {
  const t0 = start(17) - 0.05;
  const talk = talkAt(t, start(17), at(17, "do?") + 0.3, 8);
  return {
    cam: drift(mixCam(cam(-40, -620, 1.7), cam(-60, -640, 2.05), easeOut(seg(t, t0, t0 + 1.2))), t, 3),
    content: (
      <>
        <Burst t={t} c1="#ff7a2f" c2="#ffb35c" cx={0} cy={-640} />
        <SpeedLines cx={0} cy={-640} t={t} r0={560} r1={1300} op={0.35} />
        <Char look={K(0.92, t)} x={0} y={0} s={1} pose={{ armR: { a: 50, b: -70 }, armL: { a: 8, b: 6 }, headTilt: 4 }} face={kf(t, { eyes: "open", brows: "up", mouth: talk > 0.05 ? "open" : "grin", talk })} />
      </>
    ),
  };
}, { kind: "pop", d: 0.14 });

// 22. Option A: "Ask Rex for help, and swallow my pride in front of everyone?" The cafeteria watches.
const OPT_B = at(18, "Or") - 0.05;
add("optA", start(18) - 0.05, OPT_B, (t) => {
  const t0 = start(18) - 0.05;
  const crowd = [81, 82, 83, 84, 85, 86];
  return {
    cam: drift(mixCam(cam(0, -720, 0.78), cam(120, -700, 1.1), easeInOut(seg(t, t0, OPT_B))), t),
    content: (
      <>
        <Cafeteria t={t} />
        {crowd.map((sd, i) => (
          <Char key={sd} look={extra(sd)} x={-900 + i * 360} y={-260} s={0.8} pose={{ ...POSES.stand, headTurn: i < 3 ? 0.4 : -0.4 }} face={F(t, sd, { eyes: "wide", mouth: i % 2 ? "o" : "smirk", look: [i < 3 ? 0.6 : -0.6, 0.2] })} />
        ))}
        <Char look={{ ...REX, shades: 0 }} x={330} y={-40} s={1.02} pose={{ sit: true, armR: { a: 30, b: -100 }, armL: { a: 30, b: -100 }, headTurn: -0.4 }} face={rf(t, { eyes: "half", brows: "raise", mouth: "smirk", look: [-0.7, 0] })} />
        <Table y={-320} />
        <Char look={K(0.92, t)} x={-160} y={140} s={1.04} pose={{ ...POSES.hold, headTurn: 0.45, headNod: 6 }} face={kf(t, { eyes: "open", brows: "worry", mouth: "wavy", sweat: 0.4 + 0.6 * seg(t, t0, OPT_B), blush: 0.7, look: [0.7, 0], talk: talkAt(t, start(18), at(18, "help,") + 0.3, 2) })} />
      </>
    ),
  };
}, { kind: "whip", d: 0.22 });

// 23. Option B: "Or swap his hair gel for mayonnaise?" At Rex's open locker, mayo in hand.
add("optB", OPT_B, start(19) - 0.05, (t) => {
  const t0 = OPT_B;
  const lid = easeOut(seg(t, at(18, "mayonnaise?") - 0.1, at(18, "mayonnaise?") + 0.3));
  return {
    cam: drift(mixCam(cam(0, -640, 1.0), cam(40, -620, 1.3), easeInOut(seg(t, t0, start(19)))), t),
    content: (
      <>
        <LockerOpen t={t} open={1} col="#3a6bd6" inner={<Jar x={-80} y={-620} kind="gel" s={1.3} />} />
        <Char look={K(0.92, t)} x={220} y={140} s={1.05} pose={{ armR: { a: 40, b: -110 }, armL: { a: 8, b: 6 }, headTurn: -0.35 }} face={kf(t, { eyes: "half", brows: "angry", mouth: "grin", look: [-0.6, 0] })} />
        <Jar x={-40} y={-470} kind="mayo" s={0.9} rot={-8} open={lid} />
        <rect x={-3000} y={-3000} width={6000} height={6000} fill="#2a1b6b" opacity={0.12} style={{ mixBlendMode: "multiply" }} />
        <circle cx={220} cy={-300} r={700} fill="#7cf29c" opacity={0.12} style={{ mixBlendMode: "screen" }} />
      </>
    ),
  };
}, { kind: "whip", d: 0.2 });

// 24. "Comment A or B." Back at the mirror; at the very end the reflection winks at you on its own.
const WINK = DURATION - 1.15;
add("final", start(19) - 0.05, DURATION + 1, (t) => {
  const t0 = start(19) - 0.05;
  const look = K(0.92, t);
  const talk = talkAt(t, start(19), at(19, "next.") + 0.3, 9);
  const pose: Pose = { armR: { a: 50, b: -70 }, armL: { a: 8, b: 6 } };
  return {
    cam: drift(mixCam(cam(0, -470, 1.06), cam(0, -463, 1.12), easeInOut(seg(t, t0, DURATION))), t, 2),
    content: bathroom(
      t,
      true,
      atSink(look, { ...pose, headTurn: -0.05 }, kf(t, { eyes: "open", brows: "up", mouth: talk > 0.05 ? "open" : "grin", talk })),
      reflection(look, { ...pose, headTurn: t > WINK - 0.3 ? -0.2 : -0.05 }, { eyes: "open", brows: "up", mouth: t > WINK ? "smirk" : "grin", wink: t > WINK && t < WINK + 0.5 ? 1 : undefined, look: t > WINK - 0.3 ? [-0.3, 0] : [0, 0] }),
    ),
    grade: { tint: "#4a3ab0", tintOp: 0.1 },
  };
}, { kind: "fade", d: 0.3 });

export const SHOTS = S;
export const shotAt = (t: number) => {
  let i = S.findIndex((s) => t >= s.t0 && t < s.t1);
  if (i < 0) i = t < S[0].t0 ? 0 : S.length - 1;
  return { shot: S[i], prev: i > 0 ? S[i - 1] : undefined, u: t - S[i].t0 };
};
export type { Look, ShotOut, Grade, Cam };
export const OPT_A_AT = start(18) - 0.05;
export const OPT_B_AT = OPT_B;
export const VOTE_AT = start(19) - 0.05;
