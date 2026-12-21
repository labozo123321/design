import React from "react";
import { at, start, DURATION } from "./timeline";
import { clamp, easeInOut, easeOut, hash, lerp, noise1, seg, talkAt } from "./lib";
import { Char, Face, POSES, Pose, blinkAt, walkPose, Look } from "./Toon";
import { BARBER, BULLY1, BULLY2, DEV, JULES, LUNCH, MILO, MILO_LAST, MOM, extra, you } from "./cast";
import {
  Barber,
  BarberChair,
  BarberWindowFrame,
  Bedroom,
  Burst,
  CanRobot,
  Cafeteria,
  Counter,
  Crowd,
  FloorTop,
  Hall,
  HomeBath,
  Kitchen,
  LockerOpen,
  PeekBoots,
  STALL_NEXT,
  SchoolFront,
  Sink,
  Stage,
  Stall,
  StickyNote,
  Table,
  Vending,
} from "./sets";
import { Bokeh, Confetti, Motes, Sparkle, SpeedLines, Star } from "./fx";
import { HAND_FONT, UI_FONT } from "./fonts";

/**
 * Dare, part 1, shot by shot. Every cut is pinned to a word of the narration (timeline.at). Each shot
 * draws its world and says where the camera is; `milo` marks where he stands, for the "go back and
 * look" montage that replays earlier shots with him lit up.
 */

export type Cam = { x: number; y: number; z: number; r?: number };
export type Grade = { desat?: number; tint?: string; tintOp?: number; dark?: number; blurX?: number; warm?: number };
export type ShotOut = { cam: Cam; content: React.ReactNode; grade?: Grade; milo?: [number, number, number]; flash?: number };
export type Trans = { kind: "flash" | "whip" | "fade" | "pop"; d: number };
export type Shot = { name: string; t0: number; t1: number; make: (t: number, u: number) => ShotOut; trans?: Trans };

const cam = (x: number, y: number, z: number, r = 0): Cam => ({ x, y, z, r });
const mixCam = (a: Cam, b: Cam, k: number): Cam => ({ x: lerp(a.x, b.x, k), y: lerp(a.y, b.y, k), z: lerp(a.z, b.z, k), r: lerp(a.r ?? 0, b.r ?? 0, k) });
const drift = (c: Cam, t: number, amp = 6): Cam => ({ ...c, x: c.x + noise1(t * 0.6, 1) * amp, y: c.y + noise1(t * 0.5, 2) * amp });
const shake = (c: Cam, t: number, t0: number, amp = 30, d = 0.35): Cam => {
  const k = clamp(1 - (t - t0) / d);
  if (t < t0 || k <= 0) return c;
  return { ...c, x: c.x + noise1(t * 40, 3) * amp * k, y: c.y + noise1(t * 40, 4) * amp * k, r: (c.r ?? 0) + noise1(t * 30, 5) * 1.5 * k };
};
const F = (t: number, seed: number, f: Face = {}): Face => ({ ...f, blink: Math.max(f.blink ?? 0, blinkAt(t, seed)) });

/** a hair tuft falling from the scissors */
const Tufts: React.FC<{ t: number; t0: number; x: number; y: number; n?: number; c?: string }> = ({ t, t0, x, y, n = 10, c = "#2e1c16" }) => (
  <g>
    {Array.from({ length: n }, (_, i) => {
      const k = t - t0 - hash(i * 3.3) * 1.4;
      if (k < 0) return null;
      const px = x + (hash(i) - 0.5) * 200 + Math.sin(k * 4 + i) * 30;
      const py = y + Math.min(k * 520, 700);
      const r = k * 300 + i * 40;
      return <path key={i} d="M-14 0 q14 -12 28 0 q-14 8 -28 0Z" fill={c} transform={`translate(${px},${py}) rotate(${r}) scale(1.4)`} />;
    })}
  </g>
);

/** water drops and foam for the face wash */
const Splash: React.FC<{ t: number; t0: number; x: number; y: number }> = ({ t, t0, x, y }) => {
  const k = t - t0;
  if (k < 0 || k > 1.2) return null;
  return (
    <g>
      {Array.from({ length: 22 }, (_, i) => {
        const a = -Math.PI / 2 + (hash(i) - 0.5) * 2.6;
        const v = 500 + hash(i * 7) * 700;
        const px = x + Math.cos(a) * v * k;
        const py = y + Math.sin(a) * v * k + 1400 * k * k;
        const r = 8 + hash(i * 5) * 14;
        return <ellipse key={i} cx={px} cy={py} rx={r * 0.8} ry={r} fill="#9fe7ff" stroke="#2a1b3d" strokeWidth={3} opacity={clamp(1.2 - k)} />;
      })}
    </g>
  );
};
const Foam: React.FC<{ x: number; y: number; k: number }> = ({ x, y, k }) =>
  k <= 0 ? null : (
    <g opacity={clamp(k)}>
      {Array.from({ length: 16 }, (_, i) => (
        <circle key={i} cx={x + (hash(i) - 0.5) * 200} cy={y + (hash(i * 3) - 0.5) * 160} r={14 + hash(i * 7) * 20} fill="#ffffff" stroke="#c9d6f0" strokeWidth={3} />
      ))}
    </g>
  );

/** a big phone in a hand, for the 11:00 dare */
const BigPhone: React.FC<{ t: number; off: number }> = ({ t, off }) => (
  <g>
    <circle cx={0} cy={-200} r={900} fill="#5fb8ff" opacity={0.25 * (1 - off)} style={{ mixBlendMode: "screen" }} />
    <rect x={-300} y={-760} width={600} height={1180} rx={80} fill="#1e1e2e" stroke="#2a1b3d" strokeWidth={10} />
    <rect x={-268} y={-728} width={536} height={1116} rx={56} fill={off > 0.5 ? "#06060c" : "#3a2f9a"} />
    {off < 0.5 ? (
      <g>
        <defs>
          <linearGradient id="ph-scr" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0" stopColor="#5a4bd6" />
            <stop offset="1" stopColor="#ff6b9a" />
          </linearGradient>
        </defs>
        <rect x={-268} y={-728} width={536} height={1116} rx={56} fill="url(#ph-scr)" />
        <text x={0} y={-380} textAnchor="middle" fontFamily={UI_FONT} fontWeight={900} fontSize={190} fill="#ffffff">
          11:00
        </text>
        <circle cx={0} cy={140} r={90} fill="#ffffff" opacity={0.2 + 0.15 * Math.sin(t * 6)} />
        <path d="M0 80 V140 M-44 104 A62 62 0 1 0 44 104" stroke="#ffffff" strokeWidth={14} fill="none" strokeLinecap="round" />
      </g>
    ) : (
      <path d="M-200 -600 L120 300" stroke="#ffffff" strokeWidth={40} opacity={0.08} strokeLinecap="round" />
    )}
    {off > 0.35 && off < 0.65 ? <rect x={-268} y={-728} width={536} height={1116} rx={56} fill="#ffffff" opacity={1 - Math.abs(off - 0.5) * 6.6} /> : null}
    <circle cx={-240} cy={300} r={80} fill="#c98b62" stroke="#2a1b3d" strokeWidth={8} />
    <circle cx={250} cy={360} r={70} fill="#c98b62" stroke="#2a1b3d" strokeWidth={8} />
    <path d="M-330 380 Q-300 700 -100 900 L300 900 Q340 600 330 380" fill="#9c6b43" stroke="#2a1b3d" strokeWidth={8} />
  </g>
);

/** background students for the hallway, walking across at their own pace */
const Walkers: React.FC<{ t: number; seeds: number[]; y: number; s: number; span: [number, number]; dir?: number; speed?: number; op?: number }> = ({ t, seeds, y, s, span, dir = 1, speed = 160, op = 1 }) => (
  <g opacity={op}>
    {seeds.map((sd) => {
      const w = span[1] - span[0];
      const v = speed * (0.8 + hash(sd) * 0.5) * (hash(sd * 3) > 0.5 ? 1 : -1) * dir;
      const x = span[0] + ((((hash(sd * 7) * w + v * t) % w) + w) % w);
      return <Char key={sd} look={extra(sd)} x={x} y={y} s={s} pose={{ ...walkPose(t * 1.6 + hash(sd)), headTurn: v > 0 ? 0.4 : -0.4 }} face={F(t, sd, { mouth: hash(sd * 9) > 0.5 ? "smile" : "flat" })} />;
    })}
  </g>
);

// the dare count shown by the HUD, by time
export const DARE_COUNT: [number, number][] = [
  [at(5, 0), 1],
  [at(8, 0), 2],
  [at(8, "three,"), 3],
  [at(8, "four,"), 4],
  [at(10, 0), 7],
  [at(12, 0), 12],
  [at(12, "fifteen,"), 15],
  [at(12, "twenty,"), 20],
  [at(13, 0) + 0.3, 22],
  [at(13, 0) + 0.7, 24],
  [at(13, "zombie"), 25],
  [at(13, "disappears.") + 0.2, 27],
  [at(14, 0), 28],
  [at(15, 0), 29],
  [at(17, 0), 30],
];

const youFace = (t: number, f: Face = {}) => F(t, 2, f);

const S: Shot[] = [];
const add = (name: string, t0: number, t1: number, make: Shot["make"], trans?: Trans) => S.push({ name, t0, t1, make, trans });

// 0. first day: the school, kids streaming in. You at the bottom of the steps, hunched. Milo crosses behind.
add("school", 0, at(0, "bathroom"), (t) => {
  const k = easeInOut(seg(t, 0, 2.7));
  const miloX = -560 + t * 120;
  return {
    cam: drift(mixCam(cam(0, -760, 0.64), cam(40, -600, 0.78), k), t),
    milo: [miloX, -330, 260],
    content: (
      <>
        <SchoolFront t={t} />
        <Walkers t={t} seeds={[11, 12, 13, 14, 15]} y={40} s={0.62} span={[-900, 900]} />
        <Char look={MILO} x={miloX} y={80} s={0.66} pose={{ ...walkPose(t * 1.5), headTurn: 0.4, armL: { a: 16, b: -112 } }} holdL="sketchbook" face={F(t, 5, { mouth: "tiny" })} />
        <Walkers t={t + 3} seeds={[21, 22, 23]} y={160} s={0.74} span={[-900, 900]} />
        <Char look={you(0)} x={60} y={520} s={1.02} pose={{ ...POSES.hunch, headTilt: -4 }} face={youFace(t, { eyes: "half", brows: "worry", mouth: "frown", look: [0, -0.6] })} />
      </>
    ),
  };
});

// 1. lunch in the stall. Yellow boots under the partition.
const stallYou = (t: number, chew = true) => (
  <Char
    look={you(0)}
    x={0}
    y={0}
    s={1.02}
    pose={{ sit: true, legR: { a: 8, b: -8 }, legL: { a: 8, b: -8 }, armR: { a: 18, b: -120 }, armL: { a: 4, b: -24 }, headNod: 14, headTilt: -3 }}
    holdR="sandwich"
    face={youFace(t, { eyes: "down", brows: "worry", mouth: chew && Math.sin(t * 9) > 0.3 ? "tiny" : "frown" })}
  />
);
add("stall", at(0, "bathroom"), start(2), (t) => {
  const k = easeInOut(seg(t, 2.7, 5.7));
  return {
    cam: drift(mixCam(cam(60, -560, 1.05), cam(80, -600, 1.25), k), t),
    milo: [510, -40, 140],
    content: (
      <Stall t={t}>
        {stallYou(t)}
        <PeekBoots x={500} tap={Math.sin(t * 5)} />
      </Stall>
    ),
  };
}, { kind: "pop", d: 0.25 });

// 2. the kitchen haircut
add("kitchen", start(2), at(2, "skin") - 0.1, (t) => {
  const t0 = start(2);
  const k = easeInOut(seg(t, t0, t0 + 2.4));
  const snip = Math.max(0, Math.sin(t * 14));
  return {
    cam: drift(mixCam(cam(-20, -700, 1.18), cam(-20, -720, 1.42), k), t),
    content: (
      <>
        <Kitchen t={t} />
        <Char
          look={{ ...you(0), top: "cape", topColor: "#ffffff" }}
          x={-60}
          y={0}
          s={1.0}
          noArms
          pose={{ sit: true, headNod: 6, headTilt: snip * 2 }}
          face={youFace(t, { eyes: t > at(2, "scissors") ? "closed" : "half", brows: "worry", mouth: t > at(2, "scissors") ? "wavy" : "flat", sweat: 0.8 })}
        />
        <Char look={MOM} x={230} y={-10} s={1.06} pose={{ armR: { a: 150, b: -50 }, armL: { a: 30, b: -100 }, headTilt: -8, headTurn: -0.4 }} holdR="scissors" face={F(t, 7, { mouth: "smile", eyes: "half", brows: "flat", look: [-0.6, 0.4] })} />
        <Tufts t={t} t0={t0} x={-60} y={-760} n={14} />
        <path d={`M150 -880 l${30 + snip * 18} -40`} stroke="#ffffff" strokeWidth={6} opacity={snip > 0.8 ? 0.9 : 0} />
      </>
    ),
  };
}, { kind: "whip", d: 0.25 });

// 3. the mirror: skin, then the eye bags
const mirrorYou = (_t: number, st: number, face: Face, pose: Pose = {}) => <Char look={you(st)} x={0} y={0} s={1} pose={{ armR: { a: 6, b: -8 }, armL: { a: 6, b: -8 }, ...pose }} face={face} />;
add("mirror-skin", at(2, "skin") - 0.1, at(2, "And") - 0.05, (t) => {
  const t0 = at(2, "skin") - 0.1;
  const k = easeOut(seg(t, t0, t0 + 1.4));
  return {
    cam: drift(mixCam(cam(0, -600, 2.0), cam(-55, -575, 3.1), k), t, 3),
    content: (
      <>
        <HomeBath t={t} />
        {mirrorYou(t, 0, youFace(t, { eyes: "sad", brows: "worry", mouth: "frown", look: [0.3, 0.2] }), { headTilt: 6 })}
        <Sink t={t} />
      </>
    ),
  };
}, { kind: "flash", d: 0.18 });
add("mirror-bags", at(2, "And") - 0.05, at(2, "You") - 0.05, (t) => {
  const t0 = at(2, "And") - 0.05;
  const k = easeOut(seg(t, t0, t0 + 1.3));
  return {
    cam: drift(mixCam(cam(0, -600, 3.0), cam(0, -598, 4.2), k), t, 2),
    content: (
      <>
        <HomeBath t={t} />
        {mirrorYou(t, 0, { eyes: "half", brows: "flat", mouth: "flat", blink: Math.max(blinkAt(t, 1), seg(t, t0 + 0.7, t0 + 0.9) * (1 - seg(t, t0 + 1.0, t0 + 1.2)) * 0.7) })}
        <Sink t={t} />
      </>
    ),
  };
});

// 4. 3 AM, still awake
add("awake", at(2, "You") - 0.05, start(3), (t) => {
  const t0 = at(2, "You") - 0.05;
  const k = easeInOut(seg(t, t0, t0 + 1.8));
  return {
    cam: drift(mixCam(cam(-300, -720, 1.0), cam(-400, -780, 1.25), k), t),
    content: (
      <>
        <Bedroom t={t} mode="night" />
        <Char look={you(0)} x={-480} y={-180} s={0.95} pose={{ sit: true, ...POSES.phone, headNod: 8 }} holdR="phone" face={F(t, 3, { eyes: "half", brows: "flat", mouth: "flat", look: [-0.4, 0.5] })} />
        <path d="M-1380 -420 Q-800 -520 -200 -430 L-190 -170 L-1380 -170Z" fill="#3a6bd6" stroke="#5a4a7a" strokeWidth={4} />
        <path d="M-700 -440 q120 -40 260 -10" stroke="#ffffff" strokeWidth={10} opacity={0.3} fill="none" strokeLinecap="round" />
        <circle cx={-540} cy={-760} r={280} fill="#6fc3ff" opacity={0.22 + 0.04 * Math.sin(t * 9)} style={{ mixBlendMode: "screen" }} />
        <g transform="translate(-60,-600)">
          <rect x={-170} y={60} width={340} height={22} rx={8} fill="#ffd23f" stroke="#2a1b3d" strokeWidth={5} />
          <rect x={-130} y={-60} width={260} height={110} rx={20} fill="#1e1e2e" stroke="#2a1b3d" strokeWidth={6} />
          <text x={0} y={28} textAnchor="middle" fontFamily={UI_FONT} fontWeight={900} fontSize={84} fill="#ff4f7a">
            3:12
          </text>
        </g>
      </>
    ),
    grade: { tint: "#2a2f8a", tintOp: 0.18 },
  };
}, { kind: "fade", d: 0.3 });

// 5. the hallway: "zombie". Milo at his locker in the back.
const HALL_SEEDS_BACK = [31, 32, 33, 34, 35, 36];
add("zombie", start(3), start(4), (t) => {
  const t0 = start(3);
  const yx = -500 + (t - t0) * 150;
  const point = t > at(3, "zombie") - 0.1;
  const punch = easeOut(seg(t, at(3, "It"), at(3, "It") + 0.5));
  const base = mixCam(cam(yx + 260, -560, 0.95), cam(yx + 40, -640, 1.0), seg(t, t0, at(3, "zombie")));
  const close = cam(yx, -620, 2.0);
  return {
    cam: drift(mixCam(base, close, punch), t),
    milo: [-1250, -420, 220],
    content: (
      <>
        <Hall t={t} x0={-2200} x1={1600} />
        <Char look={MILO} x={-1250} y={-40} s={0.78} pose={{ armL: { a: 16, b: -112 }, headTurn: 0.5 }} holdL="sketchbook" face={F(t, 5, { eyes: "sad", brows: "worry", mouth: "tiny", look: [0.8, 0] })} />
        <Walkers t={t} seeds={HALL_SEEDS_BACK} y={-40} s={0.76} span={[-2200, 1600]} />
        <Char look={BULLY1} x={520} y={60} s={1.0} pose={point ? { armR: { a: 80, b: -10 }, armL: { a: 30, b: -110 }, headTurn: -0.4, bob: Math.sin(t * 14) * 4 } : { ...POSES.hipsHands, headTurn: -0.3 }} face={F(t, 9, { mouth: point ? "open" : "smirk", brows: "down", eyes: point ? "happy" : "open" })} />
        <Char look={BULLY2} x={760} y={80} s={1.0} pose={{ armR: { a: 10, b: -40 }, armL: { a: 10, b: -40 }, headTurn: -0.5 }} face={F(t, 4, { mouth: point ? "grin" : "smirk", brows: "down" })} />
        <Char look={you(0)} x={yx} y={120} s={1.0} pose={{ ...walkPose((t - t0) * 1.2, 0.6), ...POSES.hunch, liftR: walkPose((t - t0) * 1.2, 0.6).liftR, liftL: walkPose((t - t0) * 1.2, 0.6).liftL, headTurn: point ? 0.5 : 0.2 }} face={youFace(t, { eyes: point ? "sad" : "down", brows: "worry", mouth: "frown", look: point ? [0.8, 0] : [0.2, 0.5] })} />
        <Walkers t={t + 7} seeds={[41, 42]} y={300} s={1.2} span={[-2200, 1600]} speed={260} />
      </>
    ),
  };
}, { kind: "whip", d: 0.25 });

// 6. open the locker: the note
const NOTE1 = ["Dare #1:", "wash your face.", "morning + night"];
const noteWrite = (t: number, marks: [number, number][]) => {
  // marks: [time, fraction written by then]
  let f = 0;
  for (let i = 0; i < marks.length; i++) {
    const [tm, fr] = marks[i];
    const [pt, pf] = i ? marks[i - 1] : [tm - 0.3, 0];
    if (t >= tm) f = fr;
    else if (t > pt) f = lerp(pf, fr, (t - pt) / (tm - pt));
  }
  return f;
};
add("locker", start(4), start(5), (t) => {
  const t0 = start(4);
  const tOpen = at(4, "locker");
  const open = easeOut(seg(t, tOpen, tOpen + 0.5));
  const push = easeInOut(seg(t, at(4, "sticky") - 0.3, start(5)));
  return {
    cam: drift(mixCam(cam(0, -400, 0.72 + 0.04 * seg(t, t0, tOpen)), cam(0, -520, 2.1), push), t),
    content: <LockerOpen t={t} open={open} col="#3ab0ff" inner={<StickyNote x={0} y={-520} lines={NOTE1} write={0} rot={-4} />} />,
  };
}, { kind: "fade", d: 0.2 });

add("note1", start(5), start(6), (t) => {
  const write = noteWrite(t, [
    [at(5, "one.") + 0.25, 8 / 38],
    [at(5, "face.") + 0.3, 23 / 38],
    [at(5, "night.") + 0.3, 1],
  ]);
  return {
    cam: drift(cam(0, -520, 2.3 + 0.12 * seg(t, start(5), start(6))), t, 3),
    content: <LockerOpen t={t} open={1} col="#3ab0ff" inner={<StickyNote x={0} y={-520} lines={NOTE1} write={write} rot={-4} />} />,
  };
});

// 7. no name, just a star: you look around; Milo walks away behind you
add("who", start(6), at(6, "Just") - 0.05, (t) => {
  const t0 = start(6);
  const look = Math.sin((t - t0) * 4.5);
  const mx = 330 + (t - t0) * 120;
  return {
    cam: drift(cam(150, -640, 1.45), t),
    milo: [mx, -330, 180],
    content: (
      <>
        <Hall t={t} x0={-1200} x1={1400} />
        <Char look={MILO} x={mx} y={-60} s={0.66} pose={{ ...walkPose((t - t0) * 1.6), headTurn: 0.6, armL: { a: 16, b: -112 } }} holdL="sketchbook" face={F(t, 5, { mouth: "smile" })} />
        <Char look={you(0.05)} x={-20} y={100} s={1.0} pose={{ ...POSES.hunch, armR: { a: 18, b: -110 }, headTurn: look * 0.8 }} holdR="note" face={youFace(t, { eyes: "open", brows: "raise", mouth: "o", look: [look, 0] })} />
      </>
    ),
  };
}, { kind: "whip", d: 0.22 });
add("star", at(6, "Just") - 0.05, start(7), (t) => {
  const t0 = at(6, "Just") - 0.05;
  const k = easeOut(seg(t, t0, t0 + 1.2));
  return {
    cam: drift(mixCam(cam(80, -420, 3.2), cam(100, -400, 4.6), k), t, 2),
    content: (
      <>
        <LockerOpen t={t} open={1} col="#3ab0ff" inner={<StickyNote x={0} y={-520} lines={NOTE1} write={1} rot={-4} />} />
        <Sparkle x={100} y={-400} s={1.2} k={seg(t, at(6, "yellow"), at(6, "yellow") + 0.6)} color="#fff6a0" />
      </>
    ),
  };
});

// 8. weirdly specific; you do it anyway (morning, then night)
add("wash", start(7), start(8), (t) => {

  const tw = at(7, "You");
  const washing = t > tw;
  const night = t > tw + 0.75;
  const scrub = washing ? Math.sin(t * 16) : 0;
  return {
    cam: drift(cam(0, -640, washing ? 1.75 : 1.5), t),
    content: (
      <>
        <HomeBath t={t} night={night} />
        {mirrorYou(
          t,
          0.1 + 0.08 * seg(t, tw, start(8)),
          washing
            ? { eyes: "closed", brows: "up", mouth: night ? "smile" : "wavy" }
            : youFace(t, { eyes: "open", brows: "raise", mouth: "smirk", look: [0.4, 0.4] }),
          washing ? { armR: { a: 150 + scrub * 6, b: -128 }, armL: { a: 150 - scrub * 6, b: -128 } } : { armR: { a: 18, b: -118 } },
        )}
        {!washing ? <StickyNote x={-150} y={-560} size={130} lines={["Dare #1:", "wash"]} rot={8} /> : null}
        {washing ? <Foam x={0} y={-600} k={night ? 0 : seg(t, tw, tw + 0.2)} /> : null}
        <Splash t={t} t0={tw + 0.55} x={0} y={-560} />
        <Splash t={t} t0={tw + 1.1} x={0} y={-560} />
        <Sink t={t} water={washing ? 1 : 0} />
      </>
    ),
    grade: night ? { tint: "#3a3f9a", tintOp: 0.12 } : undefined,
  };
}, { kind: "fade", d: 0.25 });

// 9. Dare #2: phone off by eleven
add("phone", start(8), at(8, "Dare", ) + 2.1, (t) => {
  const off = seg(t, at(8, "eleven.") + 0.3, at(8, "eleven.") + 0.7);
  return {
    cam: drift(cam(0, -200, 1.0 + 0.06 * seg(t, start(8), start(8) + 2)), t, 4),
    content: (
      <>
        <g transform="scale(1.4) translate(300,300)" opacity={0.75}>
          <Bedroom t={t} mode="night" />
        </g>
        <rect x={-2000} y={-2400} width={4000} height={4000} fill="#0d1240" opacity={0.45 + 0.3 * off} />
        <BigPhone t={t} off={off} />
      </>
    ),
  };
}, { kind: "pop", d: 0.2 });

// 10. Dare #3: water, not soda (Milo sketching on the bench)
add("water", at(8, "three,") - 0.08, at(8, "four,") - 0.08, (t) => {

  const pick = seg(t, at(8, "water,"), at(8, "water,") + 0.35);
  const noSoda = seg(t, at(8, "soda.") - 0.05, at(8, "soda.") + 0.3);
  const close = t > at(8, "water,") - 0.1;
  if (!close)
    return {
      cam: drift(cam(-40, -620, 1.05), t),
      milo: [720, -330, 200],
      content: (
        <>
          <Hall t={t} x0={-1200} x1={1400} />
          <Vending x={-80} t={t} />
          <Char look={MILO} x={720} y={-40} s={0.74} pose={{ sit: true, armL: { a: 16, b: -112 }, armR: { a: 30, b: -130 }, headTurn: -0.4 }} holdL="sketchbook" holdR="pen" face={F(t, 5, { eyes: "down", mouth: "tiny", look: [-0.5, 0.6] })} />
          <Char look={you(0.12)} x={-380} y={100} s={1.0} pose={{ armR: { a: 60, b: -60 }, headTurn: 0.3 }} face={youFace(t, { eyes: "open", brows: "flat", mouth: "flat", look: [0.6, -0.2] })} />
        </>
      ),
    };
  return {
    cam: drift(cam(0, -300, 1.6), t, 3),
    content: (
      <>
        <Burst t={t} c1="#5ec8ff" c2="#9fe7ff" cx={0} cy={-300} />
        <g transform={`translate(-180,${-300 - pick * 60}) scale(${3 + pick * 0.4}) rotate(${-pick * 6})`}>
          <rect x={-22} y={-52} width={44} height={104} rx={14} fill="#bff0ff" fillOpacity={0.9} stroke="#2a1b3d" strokeWidth={4} />
          <rect x={-12} y={-70} width={24} height={20} rx={4} fill="#3fb6ff" stroke="#2a1b3d" strokeWidth={3} />
          <path d="M-10 -30 v60" stroke="#ffffff" strokeWidth={6} opacity={0.8} strokeLinecap="round" />
          <path d="M-22 0 h44" stroke="#3fb6ff" strokeWidth={10} opacity={0.6} />
        </g>
        <g transform={`translate(${200 + noSoda * 500},${-260 + noSoda * 120}) scale(3) rotate(${noSoda * 50})`} opacity={1 - noSoda * 0.7}>
          <rect x={-22} y={-46} width={44} height={92} rx={10} fill="#ff4f5e" stroke="#2a1b3d" strokeWidth={4} />
          <path d="M-14 -10 q14 -14 28 0" stroke="#ffffff" strokeWidth={5} fill="none" />
        </g>
        {noSoda > 0 ? <path d={`M80 -420 L${80 + 260 * noSoda} ${-420 + 260 * noSoda} M${80 + 260 * noSoda} -420 L80 ${-420 + 260 * noSoda}`} stroke="#ff2e4d" strokeWidth={28} strokeLinecap="round" opacity={1 - seg(t, at(8, "soda.") + 0.5, at(8, "soda.") + 0.8)} /> : null}
        <Sparkle x={-180} y={-480} s={1.4} k={seg(t, at(8, "water,") + 0.1, at(8, "water,") + 0.7)} />
      </>
    ),
  };
}, { kind: "whip", d: 0.2 });

// 11. Dare #4: say hi to one person. Kids rush past; you can't.
add("sayhi", at(8, "four,") - 0.08, start(9), (t) => {
  const t0 = at(8, "four,") - 0.08;
  const k = easeInOut(seg(t, t0, start(9)));
  return {
    cam: drift(mixCam(cam(0, -640, 1.4), cam(0, -660, 1.7), k), t),
    content: (
      <>
        <Hall t={t} x0={-1200} x1={1200} />
        <Walkers t={t} seeds={[51, 52, 53, 54]} y={-40} s={0.78} span={[-1400, 1400]} />
        <Char look={you(0.15)} x={0} y={100} s={1.0} pose={{ ...POSES.hunch, armR: { a: 70 + Math.sin(t * 3) * 10, b: -70 }, headTurn: Math.sin(t * 2.4) * 0.5 }} face={youFace(t, { eyes: "wide", brows: "worry", mouth: "wavy", sweat: 1, look: [Math.sin(t * 2.4) * 0.8, 0] })} />
        <Walkers t={t * 1.4 + 3} seeds={[55, 56]} y={420} s={1.5} span={[-1600, 1600]} speed={900} op={0.95} />
      </>
    ),
  };
}, { kind: "pop", d: 0.2 });

// 12. hi to the lunch lady. Extra fries. Milo in line behind you.
add("lunch", start(9), at(9, "Extra") - 0.06, (t) => {
  const hi = t > at(9, "hi,") - 0.1;
  const beam = t > at(9, "lady.") - 0.25;
  return {
    cam: drift(cam(-130, -760, 0.9), t),
    milo: [-600, -300, 210],
    content: (
      <>
        <Cafeteria t={t} />
        <Char look={LUNCH} x={320} y={-120} s={1.0} pose={beam ? { armR: { a: 140, b: -20 }, armL: { a: 30, b: -100 }, headTilt: 6 } : { armR: { a: 30, b: -100 }, armL: { a: 30, b: -100 } }} face={F(t, 6, { eyes: beam ? "happy" : "open", brows: beam ? "up" : "flat", mouth: beam ? "grin" : "flat", blush: beam ? 0.8 : 0 })} />
        <Counter t={t} />
        <Char look={MILO} x={-600} y={40} s={0.8} pose={{ ...POSES.tray, headTurn: 0.5 }} holdR="tray" face={F(t, 5, { mouth: "smile", eyes: "open", look: [0.8, 0] })} />
        <Char look={you(0.2)} x={-200} y={120} s={1.0} pose={hi ? { armR: { a: 120 + Math.sin(t * 12) * 10, b: 20 }, armL: { a: 12, b: -96 }, headTurn: 0.4 } : { ...POSES.tray, headTurn: 0.4 }} holdL="tray" face={youFace(t, { eyes: "open", brows: hi ? "up" : "worry", mouth: hi ? (t < at(9, "lady.") ? "open" : "smile") : "flat", talk: t > at(9, "hi,") - 0.1 && t < at(9, "hi,") + 0.25 ? 0.8 : 0, blush: hi ? 0.5 : 0, look: [0.7, -0.2] })} />
      </>
    ),
  };
}, { kind: "whip", d: 0.22 });
add("fries", at(9, "Extra") - 0.06, start(10), (t) => {
  const t0 = at(9, "Extra") - 0.06;
  const pile = easeOut(seg(t, t0, t0 + 0.6));
  return {
    cam: drift(cam(0, -300, 1.5), t, 3),
    content: (
      <>
        <Burst t={t} c1="#ffb35c" c2="#ffd27a" cx={0} cy={-300} />
        <g transform="translate(0,-160)">
          <rect x={-420} y={-40} width={840} height={120} rx={30} fill="#7fc8e8" stroke="#2a1b3d" strokeWidth={8} />
          <path d="M-260 -40 L-200 -260 L120 -260 L200 -40Z" fill="#ff4f5e" stroke="#2a1b3d" strokeWidth={8} strokeLinejoin="round" />
          {Array.from({ length: 26 }, (_, i) => {
            const show = pile * 26 > i;
            if (!show) return null;
            const fx = -200 + hash(i) * 380;
            const drop = clamp(pile * 26 - i);
            const fy = -260 - hash(i * 3) * 160 - (1 - drop) * 400;
            return <rect key={i} x={fx} y={fy} width={34} height={190} rx={10} fill="#ffd35c" stroke="#2a1b3d" strokeWidth={5} transform={`rotate(${(hash(i * 5) - 0.5) * 50},${fx + 17},${fy + 95})`} />;
          })}
        </g>
        <Sparkle x={-120} y={-640} s={1.3} k={seg(t, t0 + 0.4, t0 + 0.9)} />
        <Sparkle x={160} y={-560} s={1} k={seg(t, t0 + 0.6, t0 + 1.1)} />
      </>
    ),
  };
}, { kind: "pop", d: 0.18 });

// 13-16. Dare #7: sit somewhere new. Jules talks, Dev's robot waves, "you're actually funny?"
const TABLE_KIDS = (t: number, opts: { jules: Face; dev: Face; you: Face; julesPose?: Pose; youPose?: Pose; devPose?: Pose }) => (
  <>
    <Char look={DEV} x={-560} y={0} s={0.95} pose={{ sit: true, armR: { a: 40, b: -100 }, armL: { a: 30, b: -100 }, ...(opts.devPose ?? {}) }} face={opts.dev} />
    <Char look={JULES} x={0} y={0} s={0.95} pose={{ sit: true, armR: { a: 60 + Math.sin(t * 5) * 20, b: -80 }, armL: { a: 50 + Math.sin(t * 4 + 1) * 20, b: -90 }, ...(opts.julesPose ?? {}) }} face={opts.jules} />
    <Char look={you(0.25)} x={560} y={0} s={0.95} pose={{ sit: true, armR: { a: 30, b: -100 }, armL: { a: 30, b: -100 }, ...(opts.youPose ?? {}) }} face={opts.you} />
  </>
);
const TableRoom: React.FC<{ t: number; miloSmile?: boolean }> = ({ t, miloSmile }) => (
  <>
    <Cafeteria t={t} />
    <rect x={-1800} y={-560} width={3600} height={600} fill="#f3d9b8" />
    <rect x={-1800} y={-560} width={3600} height={600} fill="#c98a5a" opacity={0.18} />
    <g transform="translate(0,-520) scale(0.55)">
      <Char look={MILO} x={-760} y={0} s={0.9} pose={{ sit: true, armL: { a: 16, b: -112 }, armR: { a: 30, b: -130 }, headTurn: 0.5 }} holdL="sketchbook" holdR="pen" face={F(t, 5, { mouth: miloSmile ? "smile" : "tiny", look: [0.7, 0] })} />
      {[61, 62, 63].map((sd, i) => (
        <Char key={sd} look={extra(sd)} x={350 + i * 420} y={0} s={0.9} pose={{ sit: true }} face={F(t, sd, { mouth: "smile", eyes: i === 1 ? "happy" : "open" })} />
      ))}
      <Table y={-280} c="#ffd23f" />
    </g>
  </>
);
add("scan", start(10), at(10, "You") - 0.06, (t) => {
  const t0 = start(10);
  const step = seg(t, at(10, "new.") - 0.1, at(10, "new.") + 0.6);
  return {
    cam: drift(cam(-60, -700, 1.1), t),
    milo: [-418, -740, 140],
    content: (
      <>
        <TableRoom t={t} />
        <Char look={you(0.25)} x={-100 + step * 260} y={160} s={1.05} pose={{ ...POSES.tray, ...(step > 0 && step < 1 ? { liftR: Math.sin(step * Math.PI * 2) * 30, liftL: Math.max(0, -Math.sin(step * Math.PI * 2)) * 30 } : {}), headTurn: Math.sin((t - t0) * 2.2) * 0.7 }} holdL="tray" holdR="tray" face={youFace(t, { eyes: "open", brows: "worry", mouth: "flat", look: [Math.sin((t - t0) * 2.2) * 0.9, 0] })} />
      </>
    ),
  };
}, { kind: "whip", d: 0.22 });
add("jules", at(10, "You") - 0.06, at(10, "and") - 0.06, (t) => ({
  cam: drift(cam(60, -720, 1.45), t),
  content: (
    <>
      <TableRoom t={t} />
      {TABLE_KIDS(t, {
        jules: F(t, 8, { mouth: "open", talk: 0.3 + 0.7 * Math.abs(Math.sin(t * 13)), brows: "up", eyes: Math.sin(t * 2) > 0.6 ? "happy" : "open", look: [0.6, 0] }),
        dev: F(t, 9, { mouth: "smirk", look: [0.5, 0] }),
        you: youFace(t, { eyes: "open", brows: "raise", mouth: "flat", look: [-0.7, 0] }),
      })}
      <Table y={-330} />
      <CanRobot x={-560} y={-330} s={0.9} t={-9} />
    </>
  ),
}), { kind: "pop", d: 0.18 });
add("dev", at(10, "and") - 0.06, start(11), (t) => ({
  cam: drift(mixCam(cam(-200, -760, 1.45), cam(-360, -760, 1.6), easeInOut(seg(t, at(10, "and"), start(11)))), t),
  content: (
    <>
      <TableRoom t={t} />
      {TABLE_KIDS(t, {
        jules: F(t, 8, { mouth: "smile", eyes: "open", look: [-0.6, 0.4] }),
        dev: F(t, 9, { mouth: "grin", eyes: "happy", brows: "up" }),
        you: youFace(t, { eyes: "open", brows: "up", mouth: "smile", look: [-0.9, 0.3] }),
        devPose: { armR: { a: 70, b: -60 } },
      })}
      <Table y={-330} />
      <CanRobot x={-300} y={-330} s={1.0} t={t} />
    </>
  ),
}));
add("funny", start(11), start(12), (t) => {
  const laugh = t > at(11, "funny?") + 0.2;
  const shake = laugh ? Math.sin(t * 30) * 3 : 0;
  return {
    cam: drift(cam(0, -800, 1.02), t),
    milo: [-418, -740, 140],
    content: (
      <>
        <TableRoom t={t} miloSmile />
        {TABLE_KIDS(t, {
          jules: F(t, 8, { mouth: "open", talk: talkAt(t, start(11), start(11) + 1.45, 2), brows: "up", eyes: laugh ? "happy" : "wide", look: [0.8, 0] }),
          dev: F(t, 9, { mouth: laugh ? "grin" : "o", eyes: laugh ? "happy" : "wide", brows: "up" }),
          you: { eyes: "happy", brows: "up", mouth: "grin", blush: 0.7 },
          julesPose: { armR: { a: 120, b: -60 }, armL: { a: 40, b: -100 }, bob: shake },
          youPose: { bob: shake, headTilt: laugh ? 6 : 0 },
          devPose: { bob: -shake },
        })}
        <Table y={-330} />
        <CanRobot x={-300} y={-330} s={0.9} t={t} />
      </>
    ),
  };
}, { kind: "whip", d: 0.2 });

// 17. Dare #12: a real haircut. Milo passes the barbershop window.
add("barber", start(12), at(12, "fifteen,") - 0.08, (t) => {
  const t0 = start(12);
  const reveal = at(12, "haircut.") + 0.05;
  const after = t > reveal;
  const mx = -1150 + (t - t0) * 380;
  return {
    cam: drift(mixCam(cam(-180, -880, 0.84), cam(120, -760, 1.4), easeInOut(seg(t, reveal, reveal + 0.6))), t),
    milo: [mx, -1280, 170],
    flash: after ? clamp(1 - (t - reveal) / 0.3) : 0,
    content: (
      <>
        <Barber t={t} />
        <g clipPath="url(#bb-winclip)">
          <Char look={MILO} x={mx} y={-830} s={0.5} pose={{ ...walkPose((t - t0) * 1.6), headTurn: 0.7, armL: { a: 16, b: -112 } }} holdL="sketchbook" face={F(t, 5, { mouth: "smile", look: [1, 0] })} />
        </g>
        <BarberWindowFrame />
        <g transform="translate(120,0)">
        <BarberChair />
        <Char look={BARBER} x={300} y={0} s={1.02} pose={{ armR: { a: after ? 30 : 140, b: after ? -100 : -70 }, armL: { a: 30, b: -100 }, headTurn: -0.3 }} holdR={after ? "none" : "clippers"} face={F(t, 10, { mouth: after ? "grin" : "flat", eyes: after ? "happy" : "open", brows: after ? "up" : "down" })} />
        <Char
          look={{ ...you(after ? 0.42 : 0.3), top: "cape", topColor: "#f4f7ff" }}
          x={0}
          y={0}
          s={1.0}
          noArms
          pose={{ sit: true, bob: after ? 0 : Math.sin(t * 40) * 1.5 }}
          face={after ? { eyes: "wide", brows: "up", mouth: "grin", blush: 0.6 } : youFace(t, { eyes: "closed", brows: "worry", mouth: "wavy" })}
        />
        {!after ? <Tufts t={t} t0={t0} x={0} y={-760} n={18} /> : null}
        {after ? (
          <>
            <Sparkle x={-170} y={-860} s={1.5} k={seg(t, reveal, reveal + 0.6)} />
            <Sparkle x={160} y={-760} s={1.1} k={seg(t, reveal + 0.2, reveal + 0.8)} />
          </>
        ) : null}
        </g>
      </>
    ),
  };
}, { kind: "whip", d: 0.22 });

// 18. Dare #15: stand up straight (and the new jacket)
add("straight", at(12, "fifteen,") - 0.08, at(12, "twenty,") - 0.08, (t) => {
  const t0 = at(12, "fifteen,") - 0.08;
  const tS = at(12, "stand") + 0.05;
  const up = t > tS;
  const x = -300 + (t - t0) * 200;
  const w = walkPose((t - t0) * 1.5, 1, up ? 1 : 0);
  return {
    cam: drift(cam(x + 40, -640, up ? 1.2 : 1.35), t),
    flash: up ? clamp(1 - (t - tS) / 0.25) : 0,
    content: (
      <>
        <Hall t={t} x0={-1400} x1={1400} />
        <Char look={extra(71)} x={x + 470} y={-30} s={0.82} pose={{ ...POSES.stand, headTurn: -0.5 }} face={F(t, 71, { mouth: up ? "smile" : "flat", eyes: up ? "wide" : "open", look: [-0.8, 0], blush: up ? 0.6 : 0 })} />
        <Char look={extra(72)} x={x - 520} y={-30} s={0.82} pose={{ ...POSES.stand, headTurn: 0.5 }} face={F(t, 72, { mouth: up ? "o" : "flat", look: [0.8, 0] })} />
        <Char look={you(up ? 0.55 : 0.42)} x={x} y={100} s={1.0} pose={up ? { ...w, headTurn: 0.25 } : { ...w, ...POSES.hunch, liftR: w.liftR, liftL: w.liftL }} face={up ? youFace(t, { mouth: "smirk", brows: "flat", look: [0.3, 0] }) : youFace(t, { eyes: "down", brows: "worry", mouth: "flat" })} />
        {up ? <Sparkle x={x + 120} y={-820} s={1.3} k={seg(t, tS, tS + 0.6)} /> : null}
      </>
    ),
  };
}, { kind: "pop", d: 0.2 });

// 19. Dare #20: sing in front of everyone. Milo in the front row, in yellow.
add("stage", at(12, "twenty,") - 0.08, start(13), (t) => {
  const t0 = at(12, "twenty,") - 0.08;
  const singing = t > at(12, "sing,") - 0.05;
  const cheer = seg(t, at(12, "everyone.") - 0.1, at(12, "everyone.") + 0.3);
  const pull = easeInOut(seg(t, at(12, "everyone.") - 0.3, start(13)));
  return {
    cam: drift(mixCam(cam(0, -680, 1.25), cam(0, -420, 0.72), pull), t),
    milo: [-260, 560, 200],
    content: (
      <>
        <Stage t={t} spot={0.5 + 0.5 * seg(t, t0, t0 + 0.4)} />
        <Char
          look={you(0.62)}
          x={0}
          y={0}
          s={1.0}
          pose={{ ...POSES.mic, bob: singing ? Math.sin(t * 8) * 6 : 0, headTilt: singing ? -6 : 0 }}
          holdR="mic"
          face={singing ? { eyes: "closed", brows: "up", mouth: Math.sin(t * 9) > -0.3 ? "sing" : "open", blush: 0.4 } : youFace(t, { eyes: "wide", brows: "worry", mouth: "wavy", sweat: 0.9 })}
        />
        <Confetti t={t} t0={at(12, "everyone.") - 0.05} x={-1300} y={-1700} w={2600} h={2500} n={110} />
        <Crowd t={t} y={840} cheer={cheer} miloX={-260} />
      </>
    ),
  };
}, { kind: "whip", d: 0.22 });

// 20. week by week, the zombie disappears
add("timelapse", start(13), start(14), (t) => {
  const t0 = start(13);
  const steps = [0, 0.1, 0.2, 0.3, 0.42, 0.55, 0.7, 0.85, 1];
  const z0 = at(13, "zombie") - 0.05;
  // first a few steps, back to day one on "zombie", then all the way up on "disappears"
  let st: number;
  if (t < z0) st = steps[Math.min(4, Math.floor(seg(t, t0, z0) * 5))];
  else if (t < at(13, "disappears.")) st = 0;
  else st = steps[Math.min(8, Math.floor(seg(t, at(13, "disappears."), at(13, "disappears.") + 0.7) * 9))];
  const stepIdx = Math.round(st * 100);
  const changed = (tt: number) => tt - Math.floor(tt * 7) / 7;
  const happy = st >= 0.85;
  return {
    cam: drift(cam(0, -600, 2.2 + 0.2 * seg(t, t0, start(14))), t, 2),
    flash: clamp(0.25 - changed(t) * 2) * (stepIdx > 0 ? 1 : 0),
    content: (
      <>
        <Burst t={t} c1={st > 0.5 ? "#2ec4b6" : "#7a6ab0"} c2={st > 0.5 ? "#7cf29c" : "#9a8ad0"} cx={0} cy={-600} />
        <Char look={you(st)} x={0} y={0} s={1.0} pose={{ armR: { a: 6, b: -8 }, armL: { a: 6, b: -8 } }} face={happy ? { eyes: "happy", brows: "up", mouth: "grin", blush: 0.5 } : st > 0.3 ? youFace(t, { mouth: "smile", brows: "flat" }) : youFace(t, { eyes: "down", brows: "worry", mouth: "frown" })} />
        {st >= 1 ? <Sparkle x={150} y={-760} s={1.4} k={seg(t, at(13, "disappears.") + 0.75, at(13, "disappears.") + 1.3)} /> : null}
      </>
    ),
  };
}, { kind: "flash", d: 0.15 });

// 21-23. every note ends the same way
const NOTES_WALL = (_t: number, glowK: number) => (
  <>
    {Array.from({ length: 20 }, (_, i) => {
      const c = i % 4;
      const r = Math.floor(i / 4);
      const x = -210 + c * 140 + (hash(i) - 0.5) * 30;
      const y = -1300 + r * 150 + (hash(i * 3) - 0.5) * 30;
      return <StickyNote key={i} x={x} y={y} size={150} rot={(hash(i * 7) - 0.5) * 20} lines={[`Dare #${i + 1}`, "~~~ ~~", "~~ ~~~"]} fontSize={26} />;
    })}
    {glowK > 0 ? (
      <g opacity={glowK}>
        {Array.from({ length: 20 }, (_, i) => {
          const c = i % 4;
          const r = Math.floor(i / 4);
          const x = -210 + c * 140 + (hash(i) - 0.5) * 30 + 47;
          const y = -1300 + r * 150 + (hash(i * 3) - 0.5) * 30 + 45;
          return <circle key={i} cx={x} cy={y} r={30} fill="url(#fx-soft)" style={{ mixBlendMode: "screen" }} />;
        })}
      </g>
    ) : null}
  </>
);
add("notes", start(14), at(14, "Finish") - 0.06, (t) => {
  const t0 = start(14);
  const k = easeInOut(seg(t, t0, at(14, "Finish")));
  return {
    cam: drift(mixCam(cam(0, -900, 1.05), cam(0, -1000, 1.6), k), t),
    content: <LockerOpen t={t} open={1} col="#3ab0ff" inner={NOTES_WALL(t, seg(t, at(14, "same"), at(14, "way.") + 0.3))} />,
  };
}, { kind: "fade", d: 0.3 });
const FINISH = ["finish all 30", "& you'll find out", "who I am"];
add("finish", at(14, "Finish") - 0.06, start(15), (t) => {
  const write = noteWrite(t, [
    [at(14, "thirty,") + 0.3, 13 / 38],
    [at(14, "out") + 0.25, 30 / 38],
    [at(14, "am.") + 0.2, 1],
  ]);
  return {
    cam: drift(cam(0, -40, 2.2), t, 3),
    content: (
      <>
        <Burst t={t} c1="#ffcf4a" c2="#ffe27a" cx={0} cy={0} />
        <StickyNote x={0} y={0} size={420} rot={3} lines={FINISH} write={write} fontSize={52} />
      </>
    ),
  };
}, { kind: "pop", d: 0.2 });
add("note29", start(15), start(16), (t) => {
  const write = noteWrite(t, [
    [at(15, "twenty-nine.") + 0.35, 9 / 30],
    [at(15, "up") + 0.15, 18 / 30],
    [at(15, "someone.") + 0.3, 1],
  ]);
  return {
    cam: drift(cam(0, -40, 2.3 + 0.15 * seg(t, start(15), start(16))), t, 3),
    content: (
      <>
        <Burst t={t} c1="#ff6b6b" c2="#ff9a8a" cx={0} cy={0} />
        <StickyNote x={0} y={0} size={420} rot={-3} lines={["Dare #29:", "stand up", "for someone"]} write={write} fontSize={58} />
      </>
    ),
  };
}, { kind: "flash", d: 0.15 });

// 24-25. the shove; you step in
add("shove", start(16), at(16, "you") - 0.06, (t) => {

  const tS = at(16, "shove") + 0.05;
  const shoved = seg(t, tS, tS + 0.18);
  const closeOn = t > at(16, "quiet") - 0.06;
  const bookFall = clamp((t - tS) / 0.6);
  const base = closeOn ? cam(-260, -620, 1.7) : cam(0, -660, 1.05);
  return {
    cam: shake(drift(base, t), t, tS, 40, 0.4),
    milo: [-300, -330, 230],
    content: (
      <>
        <Hall t={t} x0={-1400} x1={1400} />
        <Char
          look={MILO}
          x={-300 - shoved * 60}
          y={20}
          s={0.86}
          pose={{ armR: { a: 40 + shoved * 50, b: -40 }, armL: { a: 40 + shoved * 50, b: -40 }, headTilt: shoved * -10, headNod: shoved * 6 }}
          holdL={t < tS ? "sketchbook" : "none"}
          face={F(t, 5, { eyes: t > tS ? "wide" : "open", brows: "worry", mouth: t > tS ? "o" : "tiny", tears: closeOn ? seg(t, at(16, "quiet"), at(16, "quiet") + 0.8) : 0, look: [0.6, 0] })}
        />
        {t > tS ? (
          <g transform={`translate(${-240 + bookFall * 120},${-300 + bookFall * bookFall * 420}) rotate(${bookFall * 200})`}>
            <rect x={-62} y={-80} width={124} height={150} rx={8} fill="#3c7bd9" stroke="#2a1b3d" strokeWidth={5} />
          </g>
        ) : null}
        {t > tS
          ? Array.from({ length: 6 }, (_, i) => {
              const k = clamp((t - tS - i * 0.05) / 1.2);
              return <rect key={i} x={-200 + i * 50 + Math.sin(k * 6 + i) * 80} y={-500 + k * 520} width={90} height={110} rx={4} fill="#fffaf0" stroke="#2a1b3d" strokeWidth={4} transform={`rotate(${k * 300 + i * 30},${-155 + i * 50},${-445 + k * 520})`} />;
            })
          : null}
        <Char look={BULLY1} x={220 - shoved * 60} y={100} s={1.0} pose={{ armR: { a: 80 - shoved * 10, b: -10 }, armL: { a: 80 - shoved * 10, b: -10 }, headTurn: -0.4 }} face={F(t, 9, { mouth: "smirk", brows: "angry", look: [-0.8, 0] })} />
        <Char look={BULLY2} x={480} y={110} s={1.0} pose={{ ...POSES.hipsHands, headTurn: -0.5 }} face={F(t, 4, { mouth: "grin", brows: "down", look: [-0.8, 0] })} />
      </>
    ),
  };
}, { kind: "whip", d: 0.22 });
add("stepin", at(16, "you") - 0.06, start(17), (t) => {
  const t0 = at(16, "you") - 0.06;
  const k = easeOut(seg(t, t0, t0 + 0.35));
  const back2 = seg(t, t0 + 0.5, t0 + 1.0);
  return {
    cam: drift(mixCam(cam(-40, -640, 1.25, -2), cam(-40, -660, 1.35, -1), seg(t, t0, start(17))), t),
    milo: [-430, -330, 200],
    content: (
      <>
        <Hall t={t} x0={-1400} x1={1400} />
        <Char look={MILO} x={-430} y={20} s={0.86} pose={{ ...POSES.hold, headTilt: 4 }} face={F(t, 5, { eyes: "wide", brows: "up", mouth: "o", look: [0.8, 0] })} />
        <Char look={BULLY1} x={360 + back2 * 140} y={100} s={1.0} pose={{ armR: { a: 20, b: -40 }, armL: { a: 20, b: -40 }, headTurn: -0.3 }} face={F(t, 9, { mouth: back2 > 0.2 ? "frown" : "o", brows: "worry", eyes: "wide" })} />
        <Char look={BULLY2} x={620 + back2 * 160} y={110} s={1.0} pose={{ armR: { a: 10, b: -20 }, headTurn: -0.3 }} face={F(t, 4, { mouth: "flat", brows: "worry" })} />
        <Char look={you(0.88)} x={lerp(-900, -60, k)} y={130} s={1.05} pose={{ ...POSES.shield, headTurn: 0.3 }} face={youFace(t, { brows: "down", mouth: "flat", look: [0.8, 0] })} />
        {k < 1 ? <SpeedLines cx={0} cy={-500} t={t} op={0.35 * (1 - k)} /> : null}
      </>
    ),
  };
}, { kind: "pop", d: 0.18 });

// 26. Dare #30
add("note30", start(17), start(18), (t) => {
  const write = noteWrite(t, [
    [at(17, "thirty.") + 0.35, 9 / 30],
    [at(17, "notes") + 0.1, 20 / 30],
    [at(17, "over.") + 0.3, 1],
  ]);
  return {
    cam: drift(cam(0, -40, 2.2 + 0.2 * seg(t, start(17), start(18))), t, 3),
    content: (
      <>
        <Burst t={t} c1="#a78bfa" c2="#c9b8ff" cx={0} cy={0} />
        <StickyNote x={0} y={0} size={420} rot={2} lines={["Dare #30:", "flip all the", "notes over."]} write={write} fontSize={56} />
        <Sparkle x={140} y={-140} s={1.3} k={seg(t, at(17, "over.") + 0.3, at(17, "over.") + 0.9)} />
      </>
    ),
  };
}, { kind: "flash", d: 0.15 });

// 27-30. the floor: the notes, flipped, make one drawing
const GRID_C = 5;
const GRID_R = 6;
const TILE = 300;
const GAP = 14;
const gridX = (c: number) => (c - (GRID_C - 1) / 2) * (TILE + GAP);
const gridY = (r: number) => (r - (GRID_R - 1) / 2) * (TILE + GAP);
const DRAW_W = GRID_C * (TILE + GAP);
const DRAW_H = GRID_R * (TILE + GAP);
/** flip order: a sweep from the top-left, accelerating */
const flipTime = (i: number) => {
  const c = i % GRID_C;
  const r = Math.floor(i / GRID_C);
  const order = r * GRID_C + c;
  const t0 = at(18, "turn");
  // first three slow, the rest tumble
  return order < 3 ? t0 + order * 0.32 : t0 + 0.96 + Math.pow((order - 3) / 26, 0.85) * 1.55;
};

/** the drawing on the backs: day one in the stall, in pencil on yellow paper */
const DrawingArt: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <rect x={-DRAW_W / 2} y={-DRAW_H / 2} width={DRAW_W} height={DRAW_H} fill="#ffe45c" />
    <g filter="url(#dare-pencil)">
      <g transform={`translate(0,${DRAW_H / 2 - 120}) scale(0.95)`}>
        <Stall t={3} light={0}>
          {stallYou(3, false)}
        </Stall>
      </g>
    </g>
    <rect x={-DRAW_W / 2} y={-DRAW_H / 2} width={DRAW_W} height={DRAW_H} fill="url(#dare-paper)" opacity={0.5} />
    <g transform={`translate(${DRAW_W / 2 - 230},${DRAW_H / 2 - 150})`}>
      <Star x={-40} y={-10} r={44} fill="#ffb800" stroke="#5a4a40" sw={4} />
      <text x={20} y={20} fontFamily={HAND_FONT} fontWeight={700} fontSize={84} fill="#4a3f6a">
        {"Milo".slice(0, Math.max(0, Math.min(4, Math.round(seg(t, at(21, "Milo.") - 0.1, at(21, "Milo.") + 0.4) * 4))))}
      </text>
    </g>
  </g>
);

const FloorNotes: React.FC<{ t: number; laid: number }> = ({ t, laid }) => (
  <g>
    <FloorTop t={t} />
    <defs>
      <clipPath id="fl-backs">
        {Array.from({ length: GRID_C * GRID_R }, (_, i) => {
          const c = i % GRID_C;
          const r = Math.floor(i / GRID_C);
          const p = seg(t, flipTime(i), flipTime(i) + 0.28);
          if (p <= 0.5) return null;
          const w = TILE * Math.sin(((p - 0.5) / 0.5) * (Math.PI / 2));
          return <rect key={i} x={gridX(c) - w / 2} y={gridY(r) - TILE / 2} width={w} height={TILE} />;
        })}
      </clipPath>
    </defs>
    {Array.from({ length: GRID_C * GRID_R }, (_, i) => {
      const c = i % GRID_C;
      const r = Math.floor(i / GRID_C);
      const drop = clamp(laid * 30 - i * 0.9);
      if (drop <= 0) return null;
      const p = seg(t, flipTime(i), flipTime(i) + 0.28);
      const sx = Math.abs(Math.cos(p * Math.PI));
      const lift = Math.sin(p * Math.PI) * 30;
      return (
        <g key={i} transform={`translate(${gridX(c)},${gridY(r) - (1 - drop) * 200 - lift})`} opacity={drop}>
          <rect x={-TILE / 2 + 10 + lift * 0.5} y={-TILE / 2 + 14 + lift} width={TILE * sx} height={TILE} fill="#2a1b3d" opacity={0.25} transform={`translate(${(TILE * (1 - sx)) / 2},0)`} />
          {p < 0.5 ? (
            <g transform={`scale(${sx},1)`}>
              <rect x={-TILE / 2} y={-TILE / 2} width={TILE} height={TILE} fill="#ffe45c" />
              <rect x={-TILE / 2} y={-TILE / 2} width={TILE} height={TILE * 0.16} fill="#f2d64e" />
              <text x={-TILE / 2 + 26} y={-TILE / 2 + 96} fontFamily={HAND_FONT} fontWeight={700} fontSize={58} fill="#2b2160">{`Dare #${i + 1}`}</text>
              <path d={`M${-TILE / 2 + 30} 20 h${150 + hash(i) * 60} M${-TILE / 2 + 30} 80 h${100 + hash(i * 3) * 90}`} stroke="#2b2160" strokeWidth={8} strokeLinecap="round" opacity={0.75} />
              <Star x={TILE / 2 - 50} y={TILE / 2 - 54} r={24} fill="#ffb800" stroke="#2b2160" sw={3} />
            </g>
          ) : null}
        </g>
      );
    })}
    <g clipPath="url(#fl-backs)">
      <DrawingArt t={t} />
    </g>
  </g>
);
add("floor", start(18), start(19), (t) => {
  const t0 = start(18);
  const laid = seg(t, at(18, "lay") - 0.05, at(18, "floor,") + 0.3);
  return {
    cam: drift(mixCam(cam(0, 0, 0.62), cam(0, 0, 0.55), seg(t, t0, start(19))), t, 4),
    content: <FloorNotes t={t} laid={laid} />,
  };
}, { kind: "fade", d: 0.3 });
add("drawing", start(19), start(20), (t) => ({
  cam: drift(mixCam(cam(0, 0, 0.55), cam(0, 60, 0.6), easeInOut(seg(t, start(19), start(20)))), t, 3),
  content: (
    <>
      <FloorNotes t={t} laid={1} />
      <Motes x={-900} y={-1200} w={1800} h={2400} n={30} t={t} seed={23} size={8} op={0.8} />
    </>
  ),
}));
add("its-you", start(20), start(21), (t) => {
  const k = easeInOut(seg(t, start(20), start(21)));
  return {
    cam: drift(mixCam(cam(0, 200, 0.75), cam(0, 330, 1.35), k), t, 3),
    content: <FloorNotes t={t} laid={1} />,
  };
}, { kind: "fade", d: 0.25 });
add("signed", start(21), start(22), (t) => ({
  cam: drift(mixCam(cam(DRAW_W / 2 - 260, DRAW_H / 2 - 170, 1.9), cam(DRAW_W / 2 - 240, DRAW_H / 2 - 170, 2.4), easeOut(seg(t, start(21), at(21, "Milo.")))), t, 3),
  content: (
    <>
      <FloorNotes t={t} laid={1} />
      <Sparkle x={DRAW_W / 2 - 270} y={DRAW_H / 2 - 160} s={1.4} k={seg(t, at(21, "star.") - 0.1, at(21, "star.") + 0.5)} color="#fff6a0" />
    </>
  ),
}), { kind: "flash", d: 0.15 });

// 31. Milo
add("milo", start(22), at(22, "He") - 0.06, (t) => {
  const t0 = start(22);
  return {
    cam: drift(mixCam(cam(0, -640, 1.6), cam(0, -660, 1.95), easeInOut(seg(t, t0, at(22, "He")))), t),
    milo: [0, -400, 300],
    content: (
      <>
        <Hall t={t} x0={-1200} x1={1200} />
        <Bokeh x={-700} y={-1500} w={1400} h={1200} n={12} t={t} seed={31} op={0.6} />
        <Char look={MILO} x={0} y={60} s={1.05} pose={{ ...POSES.hold, headTilt: -5 }} holdL="sketchbook" glow={0.5} face={F(t, 5, { mouth: "smile", eyes: "open", brows: "up", blush: 0.7, look: [0, 0] })} />
      </>
    ),
  };
}, { kind: "fade", d: 0.3 });

// 32. the stall next to yours: the cutaway lifts
add("nextstall", at(22, "He") - 0.06, start(23), (t) => {

  const lift = easeInOut(seg(t, at(22, "lunch") - 0.1, at(22, "stall") + 0.3));
  const pull = easeInOut(seg(t, at(22, "lunch"), at(22, "yours.")));
  return {
    cam: drift(mixCam(cam(80, -600, 1.25), cam(STALL_NEXT / 2, -640, 0.72), pull), t),
    milo: [STALL_NEXT, -400, 260],
    content: (
      <Stall
        t={t}
        hide={1 - lift}
        next={
          <Char
            look={MILO}
            x={STALL_NEXT}
            y={0}
            s={0.95}
            pose={{ sit: true, legR: { a: 8, b: -8 }, legL: { a: 8, b: -8 }, armL: { a: 16, b: -112 }, armR: { a: 30, b: -130 }, headTurn: -0.5, headNod: 8 }}
            holdL="sketchbook"
            holdR="pen"
            face={F(t, 5, { eyes: "down", mouth: "smile", look: [-0.6, 0.5] })}
          />
        }
      >
        {stallYou(t)}
      </Stall>
    ),
  };
}, { kind: "fade", d: 0.25 });

// 33. "Go back and look": replays, Milo lit up
const REPLAYS: [string, number][] = [
  ["school", 1.8],
  ["stall", 3.6],
  ["zombie", 14.2],
  ["who", 22.6],
  ["lunch", 34.4],
  ["barber", 46.9],
  ["stage", 52.25],
];
export const REPLAY_T0 = start(23);
export const REPLAY_DT = (start(24) - start(23)) / REPLAYS.length;
add("replay", start(23), start(24), (t) => {
  const i = Math.min(REPLAYS.length - 1, Math.floor((t - start(23)) / REPLAY_DT));
  const [name, tt] = REPLAYS[i];
  const sh = S.find((s) => s.name === name)!;
  const local = tt + (t - start(23) - i * REPLAY_DT) * 0.5;
  const out = sh.make(local, local - sh.t0);
  return { ...out, grade: { desat: 0.92, dark: 0.35 }, flash: clamp(0.35 - (t - start(23) - i * REPLAY_DT) * 3) };
}, { kind: "flash", d: 0.15 });

// 34. last year: Milo alone, rain on the windows; his locker, empty
add("lastyear", start(24), at(24, "Nobody") - 0.06, (t) => {
  const t0 = start(24);
  const mx = -400 + (t - t0) * 110;
  return {
    cam: drift(mixCam(cam(mx, -620, 1.15), cam(mx, -640, 1.4), seg(t, t0, at(24, "Nobody"))), t),
    milo: [mx, -400, 260],
    content: (
      <>
        <Hall t={t} x0={-1400} x1={1400} cold />
        <Char look={extra(81)} x={mx + 600} y={-40} s={0.8} pose={{ armR: { a: 70, b: -10 }, headTurn: -0.5 }} face={{ mouth: "grin", eyes: "happy" }} opacity={0.75} />
        <Char look={extra(82)} x={mx + 820} y={-40} s={0.8} pose={{ headTurn: -0.5 }} face={{ mouth: "smirk" }} opacity={0.75} />
        <Char look={MILO_LAST} x={mx} y={80} s={0.95} pose={{ ...walkPose((t - t0) * 1.1, 0.5), ...POSES.hunch, liftR: walkPose((t - t0) * 1.1, 0.5).liftR, liftL: walkPose((t - t0) * 1.1, 0.5).liftL, armL: { a: 16, b: -112 } }} holdL="sketchbook" face={F(t, 5, { eyes: "down", brows: "worry", mouth: "frown" })} />
      </>
    ),
    grade: { desat: 0.45, tint: "#3a4a9a", tintOp: 0.22 },
  };
}, { kind: "fade", d: 0.4 });
add("empty", at(24, "Nobody") - 0.06, start(25), (t) => {
  const t0 = at(24, "Nobody") - 0.06;
  const open = easeOut(seg(t, t0 + 0.1, t0 + 0.7));
  return {
    cam: drift(mixCam(cam(0, -450, 0.78), cam(0, -520, 1.15), easeInOut(seg(t, t0, start(25)))), t),
    content: <LockerOpen t={t} open={open} col="#7b8ec6" cold inner={null} />,
    grade: { desat: 0.5, tint: "#3a4a9a", tintOp: 0.25 },
  };
}, { kind: "fade", d: 0.3 });

// 35. now: you, at his locker, with a blank note. The vote.
add("choice", start(25), DURATION + 1, (t) => {
  const t0 = start(25);
  return {
    cam: drift(mixCam(cam(-120, -700, 1.25), cam(-80, -720, 1.5), easeInOut(seg(t, t0, t0 + 5))), t),
    content: (
      <>
        <Hall t={t} x0={-1400} x1={1400} />
        <g transform="translate(240,0)">
          <rect x={-70} y={-1000} width={140} height={880} rx={10} fill="#ffd23f" stroke="#5a4a7a" strokeWidth={4} />
          <Star x={0} y={-860} r={26} fill="#ffffff" stroke="#5a4a7a" sw={3} />
        </g>
        <Char look={you(1)} x={-160} y={100} s={1.0} pose={{ armR: { a: 40, b: -110 }, armL: { a: 30, b: -120 }, headTurn: 0.4 }} holdR="note" holdL="pen" face={youFace(t, { mouth: "smile", brows: "flat", look: [0.7, 0.3] })} />
      </>
    ),
  };
}, { kind: "fade", d: 0.4 });

export const SHOTS = S;
export const shotAt = (t: number) => {
  let i = S.findIndex((s) => t >= s.t0 && t < s.t1);
  if (i < 0) i = t < S[0].t0 ? 0 : S.length - 1;
  return { shot: S[i], prev: i > 0 ? S[i - 1] : undefined, u: t - S[i].t0 };
};
export type { Look };
