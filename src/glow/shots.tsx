import React from "react";
import * as THREE from "three";
import { Cam, camQuat, mixCam, shake } from "../lift/rig";
import { Grade, Ink, Lens } from "../lift/Post";
import { V, smooth, smoother, easeOut, lerp, clamp01, hash, canvasTex, flat } from "../lift/toon";
import { Fx } from "../lift/Fx";
import { Chibi, ChibiProps, Look, arm, mixArm, walk, ArmPose, Vec3, CAST } from "./Kid";
import { HeroPhone, Screen, screenTex, NUMBER, Msg } from "./Phone";
import { Bedroom, Reflected, MirrorGlass, ROOM, CanPyramid, DESK, Can } from "./sets/Bedroom";
import { Hallway, Beach } from "./sets/Outside";
import { at, atEnd, DURATION } from "./timeline";

/**
 * The edit: every shot starts on a word of the narration (a hair before it). make(t, u): t is the
 * film's second, u the second into the shot.
 */

export type ShotState = {
  cam: Cam;
  content: React.ReactNode;
  lens?: Lens;
  grade?: Partial<Grade>;
  bloom?: { strength: number; radius?: number; threshold?: number };
  ink?: Ink;
  blur?: false;
  blurRef?: THREE.Vector3;
};
export type Shot = { id: string; t0: number; make: (t: number, u: number) => ShotState };

const C = (px: number, py: number, pz: number, tx: number, ty: number, tz: number, fov = 34, roll = 0): Cam => ({ pos: V(px, py, pz), target: V(tx, ty, tz), fov, roll });
const lens = (cam: Cam, focusAt: THREE.Vector3, aperture: number, maxR?: number): Lens => ({ focus: cam.pos.distanceTo(focusAt), aperture, maxR });
const seg = (t: number, a: number, b: number) => clamp01((t - a) / (b - a));
const S: Shot[] = [];
const shot = (id: string, t0: number, make: Shot["make"]) => S.push({ id, t0, make });
const cut = (i: number, w: number | string = 0, lead = 0.1) => at(i, w) - lead;
/** a gentle hand-held drift */
const hand = (c: Cam, t: number, amp = 0.006) => shake(c, t, amp, 0.35);

// ======================================================================================= the cast
const THEO: Look = { hair: "swoop", hairColor: "#3b2a20", body: "#5d6382", bodyGloss: false, limbs: "#2a2c3a", shoes: "#e9e9ee", emblem: "none", hood: "down", build: 0.86, limbR: 0.85 };
const THEO_UP: Look = { ...THEO, hood: "up" };
const THEO_RIBS: Look = { ...THEO, torso: "ribs", rolled: true };
const THEO_AI: Look = { ...THEO, torso: "abs", rolled: true, build: 1.22, limbR: 1.4 };
const FUTURE: Look = { hair: "swoop", hairColor: "#3b2a20", skin: "#f1d6bb", body: "#1f8a8a", bodyGloss: false, limbs: "#2f3f5f", shoes: "#f2f2f2", emblem: "none", build: 1.28, limbR: 1.5 };
const MAYA: Look = { hair: "long", hairColor: "#4a2c22", body: "#ff8fab", bodyGloss: false, limbs: "#3b4f78", shoes: "#ffffff", emblem: "none", build: 0.94 };
const crowd = (i: number): Look => ({ ...CAST.crowd(i), emblem: "none", limbs: ["#2a2c3a", "#3b4f78", "#5a4632"][i % 3] });

const blinkAt = (t: number, seed = 0) => {
  const period = 3.1 + (seed % 3) * 0.7;
  const ph = (t + seed * 1.37) % period;
  return ph < 0.06 ? ph / 0.06 : ph < 0.13 ? 1 - (ph - 0.06) / 0.07 : 0;
};
type PP = Partial<ChibiProps> & { t: number; seed?: number; look: Look };
const Kid: React.FC<PP> = ({ t, seed = 0, look, ...p }) => <Chibi look={look} {...p} face={{ blink: blinkAt(t, seed), ...(p.face ?? {}) }} />;
const idle = (t: number, seed = 0) => 0.006 * Math.sin(t * 2.2 + seed);

// staging
/** Theo on the front edge of his bed, the window (and the moon) behind his head */
const SEAT: Vec3 = [-1.4, -0.02, -1.42];
const SEAT_FEET = { right: [-0.08, 0.02, 0.3] as Vec3, left: [0.08, 0.02, 0.3] as Vec3 };
const SEAT_HEAD = V(SEAT[0], 0.98, SEAT[2] + 0.02);
/** the phone held up in front of the chest, screen up to the face */
const PHONE_ARM: ArmPose = { hand: [-0.04, 0.27, 0.27], bend: [-0.12, -0.06, 0.04] };
const PHONE_ROT: Vec3 = [-0.6, Math.PI - 0.15, 0];
/** at the mirror: Theo stands facing it (+x) */
const MIR_POS: Vec3 = [1.82, 0, 0.08];
const SELFIE_ARM: ArmPose = { hand: [-0.16, 0.3, 0.2], bend: [-0.16, -0.06, 0.0] };

const TheoSeated: React.FC<{ t: number; look?: Look; face?: ChibiProps["face"]; head?: ChibiProps["head"]; screen?: Screen; lean?: number; arms?: ChibiProps["arms"]; holding?: ChibiProps["holding"]; sweat?: number; bob?: number }> = ({ t, look = THEO, face, head, screen, lean = 0.06, arms, holding, sweat, bob }) => (
  <Kid
    t={t}
    look={look}
    pos={SEAT}
    yaw={0}
    sit
    lean={lean}
    feet={SEAT_FEET}
    bob={bob ?? idle(t)}
    head={head ?? { pitch: 0.32 }}
    face={face}
    holding={holding ?? (screen ? "phone" : "none")}
    screen={screen ? screenTex(screen) : undefined}
    phoneRot={PHONE_ROT}
    arms={arms ?? { right: PHONE_ARM, left: arm("belly", "left") }}
    sweat={sweat}
  />
);

/** the phone's glow on a face held over it */
const PhoneGlow: React.FC<{ p: THREE.Vector3; color?: string; k?: number }> = ({ p, color = "#cfe0ff", k = 1 }) => <pointLight position={p.toArray()} intensity={0.32 * k} distance={2.2} decay={2} color={color} />;

// ------------------------------------------------------------------------------- the phone up close
/** Theo's eyes, for the phone shots: on the bed, looking down past the desk's glow */
const POV = C(-1.15, 0.86, -1.78, 1.6, 0.62, -2.05, 34);
type PhoneOpts = { d?: number; ox?: number; oy?: number; tilt?: [number, number, number]; buzz?: number; thumb?: Vec3; fov?: number; push?: number; light?: number; cam?: Cam; v?: "theo" | "maya"; hand?: boolean; lamp?: number; dawn?: number };
const phoneShot = (t: number, u: number, screen: Screen, o: PhoneOpts = {}): ShotState => {
  const base = o.cam ?? POV;
  const cam = hand({ ...base, fov: o.fov ?? base.fov, near: 0.02, far: 80 }, t, 0.0025);
  const q = camQuat(cam);
  const fwd = V(0, 0, -1).applyQuaternion(q);
  const right = V(1, 0, 0).applyQuaternion(q);
  const up = V(0, 1, 0).applyQuaternion(q);
  const d = (o.d ?? 0.34) - (o.push ?? 0) * u;
  const p = cam.pos.clone().add(fwd.clone().multiplyScalar(d)).add(right.multiplyScalar(o.ox ?? 0)).add(up.multiplyScalar(o.oy ?? -0.004));
  const tl = o.tilt ?? [0.1, -0.06, 0.03];
  const pq = q.clone().multiply(new THREE.Quaternion().setFromEuler(new THREE.Euler(tl[0], tl[1], tl[2], "YXZ")));
  return {
    cam,
    content: (
      <>
        <Bedroom t={t} v={o.v ?? "theo"} lamp={o.lamp} dawn={o.dawn} />
        <group position={p} quaternion={pq} scale={0.2}>
          <HeroPhone screen={screen} buzz={o.buzz} thumb={o.thumb} light={o.light ?? 1} hand={o.hand ?? true} />
        </group>
      </>
    ),
    lens: { focus: d, aperture: 0.0085, maxR: 0.03 },
    bloom: { strength: 0.3, radius: 0.45, threshold: 1.25 },
    ink: { strength: 0.55, thick: 1.6 },
  };
};

const pop = (t: number, a: number, dur = 0.22) => clamp01((t - a) / dur);
const typed = (text: string, t: number, a: number, b: number) => text.slice(0, Math.round(text.length * seg(t, a, b)));
const THUMB_REST: Vec3 = [0.11, -0.25, 0.04];
const THUMB_SEND: Vec3 = [0.13, -0.27, 0.035];
const THUMB_HOVER: Vec3 = [0.135, -0.265, 0.07];

// Unknown / Maya / group chats
const unknownChat = (msgs: Msg[], extra: Partial<Extract<Screen, { kind: "chat" }>> = {}): Screen => ({ kind: "chat", title: NUMBER, avatar: "unknown", sub: "Unknown", msgs, ...extra });
const mayaChat = (msgs: Msg[], extra: Partial<Extract<Screen, { kind: "chat" }>> = {}): Screen => ({ kind: "chat", title: "Maya", avatar: "maya", msgs, ...extra });

// ====================================================================== 0-3: 3:47 AM, the text
const T_NOTIF = at(0, "texted") - 0.05;
shot("room-open", 0, (t, u) => {
  const k = smoother(u / 2.6);
  const cam = hand(mixCam(C(1.9, 2.15, 1.9, -1.1, 0.75, -1.6, 40), C(0.15, 1.2, 0.5, -1.35, 0.92, -1.5, 34), k), t);
  return {
    cam,
    content: (
      <>
        <Bedroom t={t} />
        <TheoSeated t={t} screen={{ kind: "lock", time: "3:47" }} face={{ eyes: "half", mouth: "flat", look: [0, -0.5] }} />
        <PhoneGlow p={V(SEAT[0], 0.72, SEAT[2] + 0.78)} />
      </>
    ),
    lens: lens(cam, SEAT_HEAD, 0.03),
    grade: { fade: smooth(0, 0.6, t), exposure: 0.95 },
  };
});
shot("phone-lock", cut(0, "a", 0.12), (t, u) =>
  phoneShot(t, u, { kind: "lock", time: "3:47", notif: { title: "Unknown number", body: "Don't send the photo.", k: pop(t, T_NOTIF, 0.3) } }, { buzz: t > T_NOTIF ? clamp01(1 - (t - T_NOTIF) / 0.7) : 0, push: 0.015, hand: true }),
);
shot("phone-dont", cut(1, 0, 0.12), (t, u) => {
  const s = phoneShot(t, u, unknownChat([{ text: "Don't send the photo.", k: pop(t, at(1, 0)) }]), { push: 0.03, tilt: [0.06, -0.04, 0.02] });
  return s;
});
shot("face-what", cut(2, 0, 0.12), (t, u) => {
  const cam = hand(C(-1.3 + 0.05 * u, 1.0, 0.42 - 0.1 * u, -1.4, 0.9, -1.45, 30), t);
  return {
    cam,
    content: (
      <>
        <Bedroom t={t} />
        <TheoSeated t={t} screen={unknownChat([{ text: "Don't send the photo." }])} face={{ eyes: "open", brows: "raise", mouth: "o", look: [0, -0.4] }} head={{ pitch: 0.22, roll: -0.12 }} />
        <PhoneGlow p={V(SEAT[0], 0.72, SEAT[2] + 0.78)} />
      </>
    ),
    lens: lens(cam, SEAT_HEAD, 0.05),
  };
});
shot("phone-whatphoto", cut(2, "photo?", 0.02), (t, u) => {
  const sent = at(2, "photo?") + 0.3;
  const draft = t < sent ? typed("what photo?", t, at(2, "photo?") - 0.2, sent - 0.1) : "";
  return phoneShot(t, u, unknownChat([{ text: "Don't send the photo." }, { me: true, text: "what photo?", k: pop(t, sent) }], { draft, keyboard: true, dots: t > sent + 0.4 ? (t * 1.3) % 1 : 0 }), { thumb: t < sent ? [0.04 + 0.03 * Math.sin(t * 22), -0.24, 0.035] : THUMB_REST });
});

// ====================================================================== 3-6: this is you
shot("this-is-you", cut(3, 0, 0.1), (t, u) => {
  const freeze = at(3, "This") - 0.05;
  const ft = Math.min(t, freeze);
  const k = smoother(seg(t, freeze - 0.1, freeze + 1.0));
  const cam = mixCam(C(0.5, 1.5, 1.4, -1.4, 0.75, -1.5, 34), C(-1.1, 1.05, 0.6, -1.4, 0.82, -1.45, 30), smoother(u / 1.0) * 0.3 + 0.7 * k);
  return {
    cam: t < freeze ? hand(cam, t) : cam,
    content: (
      <>
        <Bedroom t={ft} />
        <TheoSeated t={ft} screen={unknownChat([{ text: "Don't send the photo." }, { me: true, text: "what photo?" }])} face={{ eyes: t > freeze ? "open" : "half", mouth: t > freeze ? "flat" : "flat", look: t > freeze ? [0, 0] : [0, -0.5], blink: 0 }} head={{ pitch: lerp(0.3, 0.0, smoother(seg(t, freeze, freeze + 0.5))) }} />
        <PhoneGlow p={V(SEAT[0], 0.72, SEAT[2] + 0.78)} />
      </>
    ),
    lens: lens(cam, SEAT_HEAD, 0.04),
    grade: { sat: t > freeze ? 0.55 : 1.1, flash: t > freeze ? 0.35 * Math.exp(-(t - freeze) * 8) : 0 },
  };
});
shot("four-hours", cut(4, 0, 0.12), (t, u) => {
  const cam = hand(C(-1.05, 1.0, 0.42 - 0.08 * u, -1.4, 0.82, -1.45, 30), t);
  const yawn = smooth(0.2, 0.5, u) * (1 - smooth(1.0, 1.3, u));
  return {
    cam,
    content: (
      <>
        <Bedroom t={t} dawn={1} monitor={false} />
        <TheoSeated t={t} face={{ eyes: "sleepy", mouth: yawn > 0.3 ? "bigo" : "wavy", brows: "worry" }} head={{ pitch: 0.05 - 0.2 * yawn, roll: 0.15 }} lean={0.15} arms={{ right: yawn > 0.3 ? arm("cover") : arm("rest"), left: arm("rest", "left") }} bob={-0.02 + idle(t)} />
      </>
    ),
    lens: lens(cam, SEAT_HEAD, 0.04),
    grade: { tint: [1.06, 0.98, 0.92] },
  };
});
shot("four-cans", cut(4, 4, 0.1), (t, u) => {
  const P0 = V(DESK.x0 + 0.22, DESK.top, -2.0);
  const cam = hand(C(P0.x + 0.75 - 0.15 * u, P0.y + 0.32, P0.z + 0.95 - 0.1 * u, P0.x + 0.05, P0.y + 0.22, P0.z, 30), t);
  const drop = at(4, "drinks.") - 0.25;
  const fall = clamp01((t - drop) / 0.28);
  const y = P0.y + 0.4 * (1 - fall * fall) + 4 * 0.133 - 0.133 * 0;
  const bounce = t > drop + 0.28 ? 0.02 * Math.exp(-(t - drop - 0.28) * 10) * Math.abs(Math.sin((t - drop) * 30)) : 0;
  return {
    cam,
    content: (
      <>
        <Bedroom t={t} />
        <CanPyramid p={P0.toArray() as Vec3} glow={0.5} />
        {t > drop - 0.5 ? <Can p={[P0.x + 0.0, y + bounce, P0.z]} rot={t * 3} /> : null}
      </>
    ),
    lens: lens(cam, P0.clone().add(V(0, 0.25, 0)), 0.05),
    bloom: { strength: 0.55, radius: 0.5, threshold: 1.25 },
  };
});
shot("hoodie", cut(4, "The", 0.1), (t, u) => {
  const P0 = V(0.3, 0, -0.4);
  const a = 0.5 - 0.5 * smoother(u / 2.0);
  const cam = C(P0.x + Math.sin(a) * 1.9, 0.95, P0.z + Math.cos(a) * 1.9, P0.x, 0.75, P0.z, 32);
  const hoodUp = u > 1.25;
  return {
    cam: hand(cam, t),
    content: (
      <>
        <Bedroom t={t} />
        <Kid t={t} look={hoodUp ? THEO_UP : THEO} pos={P0.toArray() as Vec3} yaw={0.2} bob={idle(t)} arms={hoodUp ? { right: arm("belly"), left: arm("belly", "left") } : { right: mixArm(arm("rest"), arm("cheeks"), smooth(0.9, 1.2, u)), left: mixArm(arm("rest", "left"), arm("cheeks", "left"), smooth(0.9, 1.2, u)) }} face={{ eyes: "half", mouth: "flat", brows: "flat" }} head={{ pitch: hoodUp ? 0.25 : 0.05 }} />
        <pointLight position={[P0.x + 1.0, 1.6, P0.z + 1.5]} intensity={0.8} distance={4} color="#b8b4ff" />
      </>
    ),
    lens: lens(cam, P0.clone().add(V(0, 0.8, 0)), 0.035),
  };
});

// ====================================================================== 5-6: school, Maya, October
const Students: React.FC<{ t: number; list: { i: number; x: number; z0: number; v: number; yaw?: number; look?: [number, number]; talk?: boolean }[] }> = ({ t, list }) => (
  <>
    {list.map((s, k) => {
      const z = s.z0 + s.v * t;
      const w = s.v !== 0 ? walk(t * 1.5 + k * 0.37, 0.2) : { feet: undefined, bob: idle(t, k), swing: 0 };
      const yaw = s.yaw ?? (s.v > 0 ? 0 : Math.PI);
      return (
        <Kid
          key={k}
          t={t}
          seed={s.i}
          look={crowd(s.i)}
          pos={[s.x, 0, z]}
          yaw={yaw}
          feet={w.feet}
          bob={w.bob}
          arms={{ right: mixArm(arm("rest"), arm("hold"), s.i % 3 === 0 ? 1 : 0.15 + 0.15 * w.swing), left: mixArm(arm("rest", "left"), arm("hold", "left"), 0.15 - 0.15 * w.swing) }}
          holding={s.i % 3 === 0 ? "phone" : "none"}
          face={{ eyes: s.i % 3 === 0 ? "half" : "open", mouth: s.talk ? (Math.sin(t * 11 + k) > 0 ? "open" : "smile") : "smirk", look: s.look ?? [0, s.i % 3 === 0 ? -0.6 : 0] }}
          head={{ yaw: s.talk ? (s.x > 0 ? 0.5 : -0.5) : 0, pitch: s.i % 3 === 0 ? 0.35 : 0 }}
        />
      );
    })}
  </>
);
shot("school", cut(5, 0, 0.1), (t, u) => {
  const zT = -7.2 + 0.5 * u;
  const w = walk(u * 1.4, 0.18);
  const a = smoother(seg(t, at(5, "look") - 0.1, at(5, "look") + 0.6));
  const cam = hand(mixCam(C(0.45, 1.25, zT + 3.0, 0, 0.8, zT, 32), C(-0.75, 0.85, zT + 2.3, 0.05, 0.92, zT, 30), a), t);
  return {
    cam,
    content: (
      <>
        <Hallway t={t} />
        <Kid t={t} look={THEO_UP} pos={[0, 0, zT]} yaw={0} feet={w.feet} bob={w.bob} arms={{ right: arm("belly"), left: arm("belly", "left") }} face={{ eyes: "half", mouth: "flat", look: [0, -0.4] }} head={{ pitch: 0.28 }} />
        <Students
          t={u}
          list={[
            { i: 1, x: 0.75, z0: -13.5, v: 0.75, look: [0.6, 0] },
            { i: 2, x: 0.38, z0: -13.9, v: 0.75, talk: true },
            { i: 4, x: -0.95, z0: -9.6, v: 0, yaw: 0.9, talk: true },
            { i: 5, x: -0.55, z0: -9.9, v: 0, yaw: -0.9, talk: true },
            { i: 6, x: 0.95, z0: -11.5, v: 0, yaw: -1.2, talk: true },
            { i: 7, x: -0.6, z0: -5.4, v: -0.75 },
            { i: 9, x: 0.7, z0: -3.4, v: -0.85, look: [-0.7, 0.2] },
          ]}
        />
      </>
    ),
    lens: lens(cam, V(0, 0.9, zT), 0.03),
    grade: { sat: lerp(1.05, 0.72, a), tint: [0.95, 0.98, 1.04] },
  };
});
const MAYA_AT = V(-0.98, 0, -6.2);
shot("maya", cut(6, 0, 0.1), (t, u) => {
  const cam = hand(C(0.25 - 0.08 * u, 1.0, -3.6 - 0.2 * u, MAYA_AT.x, 0.95, MAYA_AT.z, 26), t);
  const turn = smoother(seg(u, 0.15, 0.75));
  const yaw = lerp(-Math.PI / 2, Math.atan2(cam.pos.x - MAYA_AT.x, cam.pos.z - MAYA_AT.z), turn);
  return {
    cam,
    content: (
      <>
        <Hallway t={t} />
        <Kid t={t} look={MAYA} pos={MAYA_AT.toArray() as Vec3} yaw={yaw} bob={idle(t)} arms={{ right: mixArm(arm("front"), arm("hold"), turn), left: arm("rest", "left") }} face={{ eyes: turn > 0.6 ? "happy" : "open", mouth: "smile", blush: turn > 0.6 }} head={{ yaw: 0.15 * (1 - turn), pitch: -0.05 }} />
        <Students t={u} list={[{ i: 11, x: 0.6, z0: -8, v: 0.4 }, { i: 12, x: -0.2, z0: -11, v: 0.6 }]} />
              </>
    ),
    lens: lens(cam, MAYA_AT.clone().add(V(0, 0.95, 0)), 0.06),
    bloom: { strength: 0.45, radius: 0.6, threshold: 1.25 },
    grade: { sat: 1.18, tint: [1.04, 0.99, 1.0] },
  };
});
shot("october", cut(6, "She", 0.12), (t, u) => {
  const TH = V(0.5, 0, -5.1);
  const MY = V(-0.3, 0, -5.3);
  const cam = hand(C(-0.75 + 0.12 * u, 1.05, -1.9 - 0.1 * u, 0.1, 0.72, -5.2, 32), t);
  const hi = smooth(at(6, "hi") - 0.3, at(6, "hi"), t);
  return {
    cam,
    content: (
      <>
        <Hallway t={t} warm={1} />
        <Kid t={t} look={THEO} pos={TH.toArray() as Vec3} yaw={-Math.PI / 2 - 0.35} holding="can" arms={{ right: arm("hold"), left: arm("rest", "left") }} face={{ eyes: hi > 0.5 ? "wide" : "open", mouth: hi > 0.5 ? "o" : "flat", blush: hi > 0.5, look: [0.3, 0] }} head={{ pitch: 0.02 }} bob={idle(t)} />
        <Kid t={t} look={MAYA} pos={MY.toArray() as Vec3} yaw={Math.PI / 2 + 0.25} arms={{ right: mixArm(arm("rest"), arm("wave"), hi), left: arm("hold", "left") }} face={{ eyes: "happy", mouth: hi > 0.5 && Math.sin(t * 9) > -0.3 ? "open" : "smile", blush: true }} head={{ roll: 0.12 * hi }} bob={idle(t, 2)} />
      </>
    ),
    lens: lens(cam, TH.clone().lerp(MY, 0.5).add(V(0, 0.9, 0)), 0.04),
    bloom: { strength: 0.5, radius: 0.65, threshold: 1.25 },
    grade: { tint: [1.14, 0.98, 0.82], sat: 1.15, vig: 0.42, grain: 0.07 },
  };
});
shot("still-think", cut(6, "You", 0.1), (t, u) => {
  const cam = hand(C(-1.15, 1.0, 0.4 - 0.1 * u, -1.4, 0.88, -1.45, 36), t);
  return {
    cam,
    content: (
      <>
        <Bedroom t={t} />
        <TheoSeated t={t} lean={-0.12} face={{ eyes: "half", mouth: "smile", blush: true, look: [0.3, 0.7] }} head={{ pitch: -0.3, yaw: 0.25 }} arms={{ right: arm("belly"), left: arm("belly", "left") }} />
      </>
    ),
    lens: lens(cam, SEAT_HEAD, 0.05),
    grade: { sat: 1.0 },
  };
});

// ====================================================================== 7-9: the trip, Maya texts
const GROUP: Msg[] = [
  { name: "Jay", text: "BEACH TRIP IS BOOKED" },
  { name: "Priya", img: "beach" },
  { name: "Sam", text: "30 days. we're actually going" },
];
shot("group-chat", cut(7, 0, 0.12), (t, u) => {
  const a = at(7, "booked") - 0.1;
  const msgs = GROUP.map((m, i) => ({ ...m, k: pop(t, a + i * 0.32 - 0.5) }));
  return phoneShot(t, u, { kind: "chat", title: "BEACH TRIP", avatar: "group", sub: "6 people", msgs }, { push: 0.02, buzz: clamp01(1 - (t - a) / 0.6) * (t > a ? 1 : 0) });
});
shot("beach-30", cut(7, "Thirty", 0.12), (t, u) => {
  const cam = mixCam(C(-2.6, 1.0, 5.5, -0.5, 1.6, -30, 34), C(0.6, 1.25, 4.2, 0.2, 1.8, -30, 34), smoother(u / 1.8));
  return {
    cam,
    content: <Beach t={t} />,
    lens: lens(cam, V(0, 1.5, -4), 0.01),
    bloom: { strength: 0.75, radius: 0.7, threshold: 1.25 },
    grade: { sat: 1.18, tint: [1.04, 1.0, 0.96] },
  };
});
shot("maya-notif", cut(8, 0, 0.12), (t, u) => {
  const a = at(8, "texts") - 0.1;
  return phoneShot(t, u, { kind: "chat", title: "BEACH TRIP", avatar: "group", sub: "6 people", msgs: GROUP, notif: { title: "Maya", body: "hey :)", k: pop(t, a, 0.3), tint: "#ff5d8f" } }, { buzz: t > a ? clamp01(1 - (t - a) / 0.6) : 0 });
});
shot("just-you", cut(8, "Just", 0.12), (t, u) => {
  const cam = C(-1.4, 0.98, 0.6 - 0.4 * easeOut(u / 0.5), -1.4, 0.92, -1.45, 28);
  return {
    cam,
    content: (
      <>
        <Bedroom t={t} />
        <TheoSeated t={t} lean={-0.05} screen={mayaChat([{ text: "hey :)" }])} face={{ eyes: "wide", mouth: "tiny", blush: true, look: [0, -0.5] }} head={{ pitch: 0.18 }} bob={0.02 * Math.exp(-u * 5)} />
        <PhoneGlow p={V(SEAT[0], 0.72, SEAT[2] + 0.78)} color="#ffc2d6" k={1.3} />
      </>
    ),
    lens: lens(cam, SEAT_HEAD, 0.05),
  };
});
shot("maya-chat", cut(9, 0, 0.12), (t, u) =>
  phoneShot(t, u, mayaChat([{ text: "hey :)" }, { text: "Wait, which one is Theo?", k: pop(t, at(9, 0)) }], { dots: t > at(9, "Theo?") + 0.3 ? (t * 1.3) % 1 : 0 }), { push: 0.02 }),
);
shot("maya-room", cut(9, "Send", 0.12), (t, u) => {
  const MP: Vec3 = [-1.4, -0.02, -1.42];
  const cam = hand(C(-1.15, 1.0, 0.45 - 0.08 * u, -1.4, 0.9, -1.45, 30), t);
  return {
    cam,
    content: (
      <>
        <Bedroom t={t} v="maya" />
        <Kid t={t} look={MAYA} pos={MP} sit lean={0.05} feet={SEAT_FEET} bob={idle(t)} holding="phone" screen={screenTex(mayaChat([{ text: "Wait, which one is Theo?" }, { text: "Send a pic!" }]))} phoneRot={PHONE_ROT} arms={{ right: PHONE_ARM, left: arm("chin", "left") }} face={{ eyes: "happy", mouth: Math.sin(t * 10) > 0 ? "open" : "grin", blush: true }} head={{ pitch: 0.12, roll: -0.15 }} />
        <PhoneGlow p={V(MP[0], 0.72, MP[2] + 0.78)} color="#ffd6e4" />
      </>
    ),
    lens: lens(cam, V(MP[0], 0.98, MP[2]), 0.05),
    bloom: { strength: 0.6, radius: 0.6, threshold: 1.25 },
    grade: { sat: 1.12 },
  };
});

// ====================================================================== 10-12: the mirror
const mirrorCam = (k = 0) => mixCam(C(0.85, 1.05, 1.05, 2.98, 0.82, 0.08, 32), C(1.15, 1.0, 0.85, 2.98, 0.8, 0.08, 28), k);
const TheoMirror: React.FC<{ t: number; look: Look; face?: ChibiProps["face"]; head?: ChibiProps["head"]; screen?: Screen; arms?: ChibiProps["arms"] }> = ({ t, look, face, head, screen, arms }) => (
  <Kid t={t} look={look} pos={MIR_POS} yaw={Math.PI / 2} bob={idle(t)} holding="phone" screen={screen ? screenTex(screen) : undefined} phoneRot={[0, Math.PI + 0.35, 0]} arms={arms ?? { right: SELFIE_ARM, left: arm("belly", "left") }} face={face} head={head ?? { pitch: 0.05 }} />
);
/** the real Theo and his reflection (which may be someone else) */
const MirrorScene: React.FC<{ t: number; look: Look; mirrorLook?: Look; face?: ChibiProps["face"]; mface?: ChibiProps["face"]; head?: ChibiProps["head"]; arms?: ChibiProps["arms"]; marms?: ChibiProps["arms"]; extra?: React.ReactNode; screen?: Screen }> = ({ t, look, mirrorLook, face, mface, head, arms, marms, extra, screen }) => (
  <>
    <Bedroom t={t} />
    <TheoMirror t={t} look={look} face={face} head={head} arms={arms} screen={screen} />
    <Reflected t={t}>
      <TheoMirror t={t} look={mirrorLook ?? look} face={mface ?? face} head={head} arms={marms ?? arms} screen={screen} />
      {extra}
    </Reflected>
    <MirrorGlass />
    <pointLight position={[1.2, 1.6, 1.3]} intensity={0.7} distance={3} color="#c9c4ff" />
  </>
);
shot("mirror-lift", cut(10, 0, 0.1), (t, u) => {
  const lifted = t > at(10, "hoodie") + 0.05;
  const cam = hand(mirrorCam(smoother(u / 2.2) * 0.6), t);
  const snap = at(10, "pic.");
  return {
    cam,
    content: <MirrorScene t={t} look={lifted ? THEO_RIBS : THEO} face={{ eyes: "open", mouth: "flat", brows: "flat" }} screen={{ kind: "lock", time: "3:50" }} />,
    lens: lens(cam, V(2.4 + 1.0, 0.85, 0.05), 0.03),
    grade: { flash: t > snap ? 0.9 * Math.exp(-(t - snap) * 9) : 0 },
  };
});
shot("ribs", cut(10, "Ribs.", 0.1), (t, u) => {
  const d0 = at(10, "Delete.");
  const s = phoneShot(t, u, { kind: "gallery", del: clamp01((t - d0 - 0.1) / 0.55) }, { push: 0.04, thumb: t < d0 - 0.05 ? THUMB_HOVER : THUMB_SEND });
  return { ...s, grade: { sat: 0.9 } };
});
shot("ai-app", cut(11, 0, 0.12), (t, u) => {
  const p = "make me ripped";
  const a = at(11, "Make") - 0.1;
  const b = atEnd(11, "ripped.");
  return phoneShot(t, u, { kind: "ai", prompt: typed(p, t, a, b), progress: seg(t, b + 0.1, b + 0.6), result: 0 }, { push: 0.03, thumb: t > a && t < b ? [0.05 + 0.03 * Math.sin(t * 25), -0.22, 0.035] : THUMB_REST });
});

/** gold sparkles (4-point stars) around a point, facing the camera */
const starTex = () =>
  canvasTex("glow-star4", 128, 128, (g) => {
    g.clearRect(0, 0, 128, 128);
    const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    gr.addColorStop(0, "rgba(255,255,255,1)");
    gr.addColorStop(0.2, "rgba(255,240,190,0.6)");
    gr.addColorStop(1, "rgba(255,220,150,0)");
    g.fillStyle = gr;
    g.beginPath();
    g.moveTo(64, 0);
    g.quadraticCurveTo(70, 58, 128, 64);
    g.quadraticCurveTo(70, 70, 64, 128);
    g.quadraticCurveTo(58, 70, 0, 64);
    g.quadraticCurveTo(58, 58, 64, 0);
    g.fill();
  });
const Sparkles: React.FC<{ t: number; c: THREE.Vector3; cam: Cam; k: number; n?: number; r?: [number, number, number] }> = ({ t, c, cam, k, n = 46, r = [0.35, 0.65, 0.35] }) => {
  const q = camQuat(cam);
  const m = flat("#ffe9a8", 1.8, { map: starTex(), additive: true });
  return (
    <Fx>
      {Array.from({ length: n }, (_, i) => {
        const ph = (t * (0.4 + hash(i) * 0.5) + hash(i + 3)) % 1;
        const s = k * Math.sin(ph * Math.PI) * (0.03 + 0.05 * hash(i + 9));
        if (s <= 0.001) return null;
        const p = c.clone().add(V((hash(i + 1) - 0.5) * 2 * r[0], (hash(i + 2) - 0.5) * 2 * r[1] + ph * 0.25, (hash(i + 5) - 0.5) * 2 * r[2]));
        return (
          <mesh key={i} position={p} quaternion={q} scale={s} material={m}>
            <planeGeometry args={[1, 1]} />
          </mesh>
        );
      })}
    </Fx>
  );
};
shot("and-it-does", cut(12, 0, 0.12), (t, u) => {
  const a = at(12, "does.") - 0.15;
  const k = clamp01((t - a) / 0.25);
  const cam = hand(mirrorCam(0.75 + 0.25 * smoother(u / 1.2)), t);
  const RC = V(2 * ROOM.x - MIR_POS[0], 0.7, MIR_POS[2]);
  return {
    cam,
    content: (
      <>
        <MirrorScene t={t} look={THEO_RIBS} mirrorLook={k > 0.5 ? THEO_AI : THEO_RIBS} face={{ eyes: "wide", mouth: "o" }} mface={k > 0.5 ? { eyes: "open", mouth: "smirk", brows: "smug" } : { eyes: "wide", mouth: "o" }} screen={{ kind: "ai", prompt: "make me ripped", progress: 1, result: 1 }} />
        <Sparkles t={t} c={RC} cam={cam} k={k * (1 - 0.4 * clamp01((t - a - 0.8) / 0.6))} />
        {k > 0 ? <pointLight position={[1.7, 1.5, 1.3]} intensity={1.2 * k} distance={3.5} color="#ffd58a" /> : null}
      </>
    ),
    lens: lens(cam, RC, 0.03),
    bloom: { strength: 0.6 + 0.6 * k, radius: 0.7, threshold: 1.25 },
    grade: { flash: k > 0 ? 0.7 * Math.exp(-(t - a) * 6) : 0, tint: k > 0 ? [1.06, 1.0, 0.92] : [1, 1, 1] },
  };
});

// ====================================================================== 13-18: send it
const AI_SENT: Msg = { me: true, img: "abs" };
shot("thumb-on-send", cut(13, 0, 0.12), (t, u) => {
  const n = at(13, "texts") - 0.1;
  const hover = 0.5 + 0.5 * Math.sin(t * 6);
  return phoneShot(t, u, mayaChat([{ text: "Wait, which one is Theo?" }, { text: "Send a pic!" }], { attach: "abs", sendGlow: hover, notif: { title: "Unknown number", body: "Theo. Don't.", k: pop(t, n, 0.3) } }), { thumb: [0.135 - 0.004 * hover, -0.262, 0.06 + 0.012 * hover], buzz: t > n ? clamp01(1 - (t - n) / 0.6) : 0, push: 0.02 });
});
shot("theo-dont", cut(14, 0, 0.12), (t, u) => {
  const s = phoneShot(t, u, mayaChat([{ text: "Wait, which one is Theo?" }, { text: "Send a pic!" }], { attach: "abs", sendGlow: 0.5, notif: { title: "Unknown number", body: "Theo. Don't.", k: 1 } }), { d: 0.25, oy: -0.045, push: 0.03, thumb: THUMB_HOVER, tilt: [0.04, -0.02, 0.0] });
  return { ...s, grade: { vig: 0.45 } };
});
shot("knows-name", cut(15, 0, 0.12), (t, u) => {
  const cam = C(-1.4, 0.98, 0.55 - 0.45 * smoother(u / 1.5), -1.4, 0.92, -1.45, 28);
  return {
    cam,
    content: (
      <>
        <Bedroom t={t} />
        <TheoSeated t={t} screen={mayaChat([], { notif: { title: "Unknown number", body: "Theo. Don't.", k: 1 } })} face={{ eyes: "wide", mouth: "wavy", brows: "worry", look: [0, 0] }} head={{ pitch: 0.02 }} sweat={smooth(0.3, 0.8, u)} />
        <PhoneGlow p={V(SEAT[0], 0.72, SEAT[2] + 0.78)} color="#b4ffc8" k={1.2} />
      </>
    ),
    lens: lens(cam, SEAT_HEAD, 0.05),
    grade: { sat: 0.9, vig: 0.4 },
  };
});
shot("send-anyway", cut(16, 0, 0.12), (t, u) => {
  const press = at(16, "send") + 0.05;
  const sent = t > press + 0.12;
  const scr = mayaChat([{ text: "Wait, which one is Theo?" }, { text: "Send a pic!" }, ...(sent ? [{ ...AI_SENT, k: pop(t, press + 0.12, 0.3) }] : [])], { attach: sent ? undefined : "abs", sendGlow: sent ? 0 : 1, delivered: t > press + 0.7 });
  const thumb: Vec3 = t < press ? THUMB_HOVER : t < press + 0.18 ? THUMB_SEND : THUMB_REST;
  return phoneShot(t, u, scr, { thumb, buzz: t > press && t < press + 0.2 ? 0.3 : 0 });
});
shot("okay-wow", cut(17, 0, 0.12), (t, u) =>
  phoneShot(t, u, mayaChat([{ text: "Send a pic!" }, AI_SENT, { text: "Okay, wow", k: pop(t, at(17, 0)) }], { dots: t < at(17, 0) ? (t * 1.3) % 1 : 0 }), { push: 0.02 }),
);
shot("see-you", cut(17, "See", 0.12), (t, u) => {
  const cam = hand(C(-1.0, 1.1, 0.65 - 0.1 * u, -1.4, 0.82, -1.45, 32), t);
  const fall = smoother(seg(u, 0.5, 1.1));
  return {
    cam,
    content: (
      <>
        <Bedroom t={t} />
        <TheoSeated t={t} lean={-0.15 - 0.35 * fall} screen={mayaChat([{ text: "Okay, wow" }, { text: "See you at the beach!" }])} face={{ eyes: "happy", mouth: "grin", blush: true }} head={{ pitch: -0.15 }} arms={{ right: mixArm(PHONE_ARM, arm("cheer"), fall), left: mixArm(arm("belly", "left"), arm("cheer", "left"), fall) }} bob={0.03 * Math.abs(Math.sin(u * 9)) * (1 - fall)} />
        <PhoneGlow p={V(SEAT[0], 0.8, SEAT[2] + 0.78)} color="#ffc2d6" />
      </>
    ),
    lens: lens(cam, SEAT_HEAD, 0.04),
    grade: { sat: 1.15 },
  };
});
shot("fine", cut(18, 0, 0.12), (t, u) =>
  phoneShot(t, u, unknownChat([{ text: "Don't send the photo." }, { me: true, text: "what photo?" }, { text: "Theo. Don't." }, { text: "Fine.", k: pop(t, at(18, 0)) }, { text: "Now you have 30 days to become him.", k: pop(t, at(18, "Now")) }]), { push: 0.025, tilt: [0.08, 0.05, -0.03] }),
);
shot("become-him", cut(18, "to", 0.1), (t, u) => {
  const cam = hand(mirrorCam(0.4 + 0.6 * smoother(u / 1.6)), t);
  const RC = V(2 * ROOM.x - MIR_POS[0], 0.75, MIR_POS[2]);
  return {
    cam,
    content: (
      <>
        <MirrorScene
          t={t}
          look={THEO}
          mirrorLook={FUTURE}
          face={{ eyes: "wide", mouth: "tiny" }}
          mface={{ eyes: "open", mouth: "smirk", brows: "smug" }}
          arms={{ right: arm("rest"), left: arm("rest", "left") }}
          marms={{ right: arm("hip"), left: arm("hip", "left") }}
        />
        <Sparkles t={t} c={RC} cam={cam} k={0.45} n={24} />
        <pointLight position={[1.7, 1.5, 1.3]} intensity={1.0} distance={3.5} color="#ffcf8a" />
      </>
    ),
    lens: lens(cam, RC, 0.03),
    bloom: { strength: 0.75, radius: 0.7, threshold: 1.25 },
  };
});

// ====================================================================== 19-23: the twist
shot("save-number", cut(19, 0, 0.12), (t, u) => {
  const name = typed("Who is this", t, at(19, "see") - 0.1, at(19, "is.") + 0.1);
  const done = at(19, "is.") + 0.35;
  return phoneShot(t, u, { kind: "contact", stage: "new", name: name || "Name", k: 0 }, { push: 0.02, thumb: t < done ? [0.05 + 0.03 * Math.sin(t * 24), -0.22, 0.035] : [0.12, 0.31, 0.04] });
});
shot("exists", cut(20, 0, 0.12), (t, u) => {
  const s = phoneShot(t, u, { kind: "contact", stage: "exists", name: "Who is this", k: pop(t, at(20, 0) - 0.05, 0.3) }, { push: 0.05, thumb: THUMB_REST });
  return { ...s, grade: { vig: 0.35 + 0.1 * u } };
});
shot("me", cut(21, 0, 0.12), (t, u) => {
  const s = phoneShot(t, u, { kind: "contact", stage: "card", name: "Me", k: pop(t, at(21, 0), 0.5) }, { d: 0.3 - 0.06 * easeOut(u / 0.6), thumb: THUMB_REST, tilt: [0.02, 0, 0] });
  return { ...s, grade: { vig: 0.5, flash: 0.5 * Math.exp(-u * 7) }, bloom: { strength: 0.6, radius: 0.6, threshold: 1.25 } };
});
shot("own-number", cut(22, 0, 0.12), (t, u) => {
  // the dolly zoom: the camera pulls back while the lens closes in, the face holds its size
  const k = smoother(clamp01(u / 1.6));
  const d = lerp(1.9, 3.75, k);
  const H = 1.1;
  const fov = THREE.MathUtils.radToDeg(2 * Math.atan(H / (2 * d)));
  const cam: Cam = { pos: V(-1.4, 0.97, -1.43 + d), target: V(-1.4, 0.97, -1.45), fov };
  return {
    cam,
    content: (
      <>
        <Bedroom t={t} />
        <TheoSeated t={t} screen={{ kind: "contact", stage: "card", name: "Me", k: 1 }} face={{ eyes: "wide", mouth: "o", brows: "up", look: [0, 0] }} head={{ pitch: 0.0 }} sweat={1} />
        <PhoneGlow p={V(SEAT[0], 0.72, SEAT[2] + 0.78)} k={1.2} />
      </>
    ),
    lens: lens(cam, SEAT_HEAD, 0.02),
    blur: false,
    grade: { vig: 0.5, sat: 0.85 },
  };
});
// future you, on the beach at sunset
const FP: Vec3 = [0, 0, 1.6];
const FutureKid: React.FC<{ t: number; u: number; mode: "reveal" | "text" | "point" }> = ({ t, u, mode }) => {
  const look = mode === "text" ? 0.35 : 0;
  const pt = mode === "point" ? smoother(clamp01(u / 0.35)) : 0;
  return (
    <Kid
      t={t}
      look={FUTURE}
      pos={FP}
      yaw={0}
      bob={idle(t)}
      holding="phone"
      screen={screenTex(unknownChat([{ me: true, text: "Day 1." }]))}
      phoneRot={mode === "text" ? PHONE_ROT : [-1.2, 0.2, 0]}
      arms={{ right: mode === "text" ? PHONE_ARM : arm("rest"), left: mode === "point" ? mixArm(arm("hip", "left"), arm("point", "left"), pt) : arm("hip", "left") }}
      face={mode === "point" && u > 0.4 ? { eyes: "wink", mouth: "grin", brows: "smug" } : { eyes: "open", mouth: "smirk", brows: "smug", look: [0, mode === "text" ? -0.6 : 0] }}
      head={{ pitch: look, roll: mode === "point" ? -0.08 : 0 }}
    />
  );
};
shot("future-reveal", cut(23, 0, 0.12), (t, u) => {
  const k = smoother(u / 1.5);
  const cam = mixCam(C(0.3, 0.3, 3.4, 0, 0.35, 1.4, 34), C(0.35, 1.1, 3.8, 0, 0.95, 1.6, 30), k);
  return {
    cam,
    content: (
      <>
        <Beach t={t} />
        <FutureKid t={t} u={u} mode="reveal" />
      </>
    ),
    lens: lens(cam, V(0, 0.9, FP[2]), 0.03),
    bloom: { strength: 0.8, radius: 0.7, threshold: 1.25 },
    grade: { sat: 1.15, flash: 0.6 * Math.exp(-u * 5) },
  };
});
shot("one-text", cut(23, "I", 0.1), (t, u) => {
  const cam = hand(C(-0.7 + 0.12 * u, 1.1, 3.45, 0, 0.82, FP[2], 30), t);
  return {
    cam,
    content: (
      <>
        <Beach t={t} />
        <FutureKid t={t} u={u} mode="text" />
        <PhoneGlow p={V(0, 0.72, FP[2] + 0.78)} k={0.6} />
      </>
    ),
    lens: lens(cam, V(0, 0.9, FP[2]), 0.04),
    bloom: { strength: 0.75, radius: 0.7, threshold: 1.25 },
    grade: { sat: 1.15 },
  };
});
shot("they-pick", cut(23, "They", 0.1), (t, u) => {
  const cam = C(0.05, 1.0, 3.75 - 0.3 * smoother(u / 1.2), 0, 0.85, FP[2], 28);
  return {
    cam: hand(cam, t),
    content: (
      <>
        <Beach t={t} />
        <FutureKid t={t} u={u} mode="point" />
      </>
    ),
    lens: lens(cam, V(0, 0.92, FP[2]), 0.04),
    bloom: { strength: 0.75, radius: 0.7, threshold: 1.25 },
    grade: { sat: 1.15 },
  };
});

// ====================================================================== 24-25: day one, the vote
shot("day-one", cut(24, 0, 0.1), (t, u) => {
  const P0 = V(DESK.x0 + 0.22, DESK.top, -2.0);
  const cam = hand(C(P0.x + 0.6 - 0.12 * u, P0.y + 0.38, P0.z + 1.15 - 0.12 * u, P0.x, P0.y + 0.25, P0.z, 30), t);
  return {
    cam,
    content: (
      <>
        <Bedroom t={t} dawn={1} monitor={false} />
        <CanPyramid p={P0.toArray() as Vec3} glow={0.7} />
      </>
    ),
    lens: lens(cam, P0.clone().add(V(0, 0.25, 0)), 0.05),
    bloom: { strength: 0.6, radius: 0.6, threshold: 1.25 },
  };
});
/** push-ups by the bed: the whole body tips over its toes; hands stay planted */
const PushUp: React.FC<{ t: number; ph: number; pos: Vec3 }> = ({ t, ph, pos }) => {
  const down = 0.5 - 0.5 * Math.cos(ph * Math.PI * 2);
  const th = THREE.MathUtils.degToRad(lerp(64, 71, down));
  const c = Math.cos(th);
  const s = Math.sin(th);
  const hz = 0.6;
  const hy = 0.03;
  const ly = hy * c + hz * s - 0.4;
  const lz = -hy * s + hz * c;
  const hands = (side: number): ArmPose => ({ hand: [side * 0.19, ly, lz], bend: [side * 0.1, 0.02, -0.02] });
  return (
    <group position={pos} rotation={[th, 0, 0]}>
      <Kid t={t} look={THEO} shadow={false} arms={{ right: hands(-1), left: hands(1) }} feet={{ right: [-0.06, 0, 0], left: [0.06, 0, 0] }} face={{ eyes: down > 0.5 ? "closed" : "half", mouth: "wavy", brows: "worry" }} head={{ pitch: -0.75 }} sweat={0.8} />
    </group>
  );
};
shot("push-ups", cut(24, "Or", 0.1), (t, u) => {
  const PP: Vec3 = [-0.6, 0, -0.95];
  const cam = hand(C(0.95, 1.15, 1.75 - 0.1 * u, -0.6, 0.22, -0.4, 34), t);
  return {
    cam,
    content: (
      <>
        <Bedroom t={t} lamp={1} />
        <PushUp t={t} ph={u * 0.7} pos={PP} />
      </>
    ),
    lens: lens(cam, V(-0.6, 0.3, -0.35), 0.03),
  };
});
shot("tomorrow", cut(25, 0, 0.12), (t, u) => {
  const s = phoneShot(t, u, { kind: "lock", time: "11:59", date: "Day 1", notif: { title: "Me", body: "Tomorrow's text is up to them.", k: pop(t, at(25, 0) + 0.1, 0.35), tint: "#2fd27a" } }, { cam: C(-0.9, 0.7, -1.2, 0.2, 0.2, -1.7, 34), hand: false, tilt: [0.25, 0.1, 0.05], d: 0.38, push: 0.015, lamp: 1 });
  return { ...s, grade: { vig: 0.35 } };
});

export const SHOTS = [...S].sort((a, b) => a.t0 - b.t0);
export const shotAt = (t: number): { shot: Shot; u: number } => {
  let s = SHOTS[0];
  for (const x of SHOTS) if (x.t0 <= t) s = x;
  return { shot: s, u: Math.max(0, t - s.t0) };
};
export const LAST_T = DURATION;
