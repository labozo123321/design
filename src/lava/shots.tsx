import React from "react";
import * as THREE from "three";
import { Cam, mixCam, shake } from "../lift/rig";
import { Grade, Ink, Lens } from "../lift/Post";
import { V, smooth, smoother, easeOut, easeIn, lerp, clamp01, hash } from "../lift/toon";
import { Blocky, Bucket, CAST, POSE, Pose, Look, crowdLook, mixPose, handPos, headPos, BlockyProps, HEIGHT } from "./Blocky";
import { World, WorldProps } from "./world/World";
import { domeY, ROOF_Y, SPAWN, TOWER, SPECTATOR, HOUSES, houseRoofY, BASE_LEDGE_Y, MID_LEDGE_Y } from "./world/Town";
import { Puffs, smokeBurst, LavaSplash, Crate, Rope, Debris } from "./world/Effects";
import { at, DURATION } from "./timeline";
import { COUNT_START, COUNT_STEP, VOTE_AT } from "./Captions";

/**
 * The edit for part 1: every shot starts on a word of the narration (a hair before it). make(t, u):
 * t is the film's second, u the second into the shot. The story's clock (the lava's level, the
 * weather, the alarm, the cracks, the portal) is shared by every shot, and so is the staging of each
 * phase (the spawn, the ledges, the roof), so the cuts keep continuity.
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
const CV = (p: THREE.Vector3, tg: THREE.Vector3, fov = 34, roll = 0): Cam => ({ pos: p.clone(), target: tg.clone(), fov, roll });
const lens = (cam: Cam, focusAt: THREE.Vector3, aperture: number, maxR?: number): Lens => ({ focus: cam.pos.distanceTo(focusAt), aperture, maxR });
const seg = (t: number, a: number, b: number) => clamp01((t - a) / (b - a));

const S: Shot[] = [];
const shot = (id: string, t0: number, make: Shot["make"]) => S.push({ id, t0, make });
const cut = (i: number, w: number | string = 0, lead = 0.1) => at(i, w) - lead;

// ======================================================================= the story's clock
const R1 = at(7, 0);
const R2 = at(8, 0);
const FALL = at(9, 0);
const DARK = at(13, 0);
const R3 = at(14, 0);
const SLIP = at(18, "slips.");
const CRACK = at(20, 0);
export const lavaLevel = (t: number) => {
  if (t < R1) return -0.8 + 0.04 * Math.sin(t * 0.9);
  if (t < R2) return lerp(-0.8, 0.75, smoother(seg(t, R1 + 0.4, R1 + 3.8)));
  if (t < R3) return lerp(0.75, 5.8, smoother(seg(t, R2 + 0.2, R2 + 3.6)));
  if (t < R3 + 7.4) return lerp(5.8, 13.0, smoother(seg(t, R3 + 0.3, R3 + 7.4)));
  return lerp(13.0, 13.9, seg(t, R3 + 7.4, VOTE_AT));
};
const surge = (t: number) => clamp01(Math.abs(lavaLevel(t + 0.1) - lavaLevel(t - 0.1)) / 0.2 / 1.6);
const mood = (t: number) => {
  if (t < 4.12) return 1;
  if (t < R2) return 0;
  if (t < FALL) return lerp(0, 0.25, seg(t, R2, FALL));
  if (t < R3) return lerp(0.25, 0.85, smooth(FALL + 1.2, DARK + 0.6, t));
  return lerp(0.85, 1, seg(t, R3, R3 + 2));
};
const beacon = (t: number) => {
  const on = (a: number, b: number) => (t >= a && t < b ? 1 : 0);
  const k = on(R1, R1 + 2.6) + on(R2, R2 + 2.6) + (t >= R3 ? 1 : 0);
  return k > 0 ? 0.55 + 0.45 * Math.max(0, Math.sin(t * 9)) : 0;
};
const crack = (t: number) => 0.55 * smooth(CRACK - 0.1, CRACK + 1.6, t) + 0.45 * seg(t, COUNT_START, VOTE_AT);
const portalPower = (t: number) => (t < DARK - 0.15 ? 1 : 1 - smooth(DARK - 0.15, DARK + 0.45, t));
/** the world's settings at story time ts (cameras pass their own position) */
const W = (ts: number, cam: Cam, o: Partial<WorldProps> = {}): WorldProps => ({
  t: ts,
  m: mood(ts),
  level: lavaLevel(ts),
  cam: cam.pos,
  surge: surge(ts),
  beacon: beacon(ts),
  crack: crack(ts),
  portal: portalPower(ts),
  erupt: ts > R3 ? 1 : 0,
  ...o,
});
/** the story's time in the flash-forward and after the freeze */
const FREEZE = VOTE_AT;
const climaxT = (t: number) => Math.min(t, FREEZE);

// ======================================================================= the cast
// 0 you, 1 jetpack guy, 2 rocket boots, 3 grappling hook kid, 4..19 the rest of the server
const LOOKS: Look[] = [CAST.you, CAST.jet, CAST.boots, CAST.hook, ...Array.from({ length: 16 }, (_, i) => crowdLook(i + 1))];
const YOU = 0;
const JET = 1;
const BOOTS = 2;
const HOOK = 3;

type Player = BlockyProps & { key: string | number };
const P = (i: number, o: Partial<BlockyProps>): Player => ({ key: i, look: LOOKS[i], ...o });
/** Players; with a camera, anyone standing between it and what it looks at (or right at the lens) is
 * left out, so a crowd never fills a close-up with the back of someone's head. */
const Players: React.FC<{ t: number; list: Player[]; cam?: Cam; keep?: number[] }> = ({ t, list, cam, keep = [] }) => {
  let shown = list;
  if (cam) {
    const a = cam.pos;
    const ab = cam.target.clone().sub(a);
    const L = ab.length();
    const d = ab.clone().normalize();
    const half = Math.tan(THREE.MathUtils.degToRad(cam.fov * 0.5));
    const blocks = (c: THREE.Vector3) => {
      if (c.distanceTo(a) < 1.3) return true;
      const s = c.clone().sub(a).dot(d);
      if (s <= 0 || s >= L - 0.6) return false;
      const off = c.clone().sub(a).sub(d.clone().multiplyScalar(s)).length();
      if (off <= 0.85) return true;
      // well in front of the subject and inside the frame: it would loom in the foreground
      return s < L * 0.7 && (off - 0.4) / s < half;
    };
    shown = list.filter((p) => {
      if (keep.includes(p.key as number)) return true;
      const base = V(...(p.pos ?? [0, 0, 0]));
      return !blocks(base.clone().add(V(0, 1.1, 0))) && !blocks(base.clone().add(V(0, 1.95, 0)));
    });
  }
  return (
    <>
      {shown.map((p) => {
        const { key, ...rest } = p;
        return <Blocky key={key} t={t} {...rest} />;
      })}
    </>
  );
};

// ----------------------------------------------------------------------- the spawn (before round 1)
const SP = { x: SPAWN.x, z: SPAWN.z };
const spawnSpot = (i: number): [number, number] => {
  if (i === YOU) return [SP.x + 0.3, SP.z + 1.4];
  if (i === JET) return [SP.x + 2.1, SP.z - 0.6];
  if (i === BOOTS) return [SP.x - 1.9, SP.z - 0.5];
  if (i === HOOK) return [SP.x - 1.3, SP.z + 1.9];
  // the rest in a loose ring round the four (never on top of them)
  const k = i - 4;
  const a = -0.4 + (k / 16) * Math.PI * 2;
  const r = 3.5 + (k % 3) * 0.55;
  return [SP.x + Math.cos(a) * r * 1.05, SP.z - 0.6 + Math.sin(a) * r * 0.95];
};
const spawnTime = (i: number) => (i === YOU ? cut(1, 5, 0.1) + 0.15 : 4.3 + ((i * 7) % 20) * 0.14);
const gy = (x: number, z: number) => domeY(x, z) + 0.06;

/** Everyone at the spawn; o.face/pose/yaw override per player. */
const spawnCrowd = (t: number, o: { only?: number[]; except?: number[]; faceTo?: [number, number]; laugh?: boolean; crates?: boolean; open?: number[] } = {}): Player[] => {
  const out: Player[] = [];
  for (let i = 0; i < 20; i++) {
    if (o.only && !o.only.includes(i)) continue;
    if (o.except?.includes(i)) continue;
    const [x, z] = spawnSpot(i);
    const k = clamp01((t - spawnTime(i)) / 0.55);
    if (k <= 0) continue;
    const yaw = o.faceTo ? Math.atan2(o.faceTo[0] - x, o.faceTo[1] - z) + (hash(i) - 0.5) * 0.3 : (hash(i * 3.3) - 0.5) * 0.9;
    const laughing = o.laugh && i !== YOU;
    const pose = laughing ? (i % 3 === 0 ? POSE.point(t, i) : POSE.laugh(t, i)) : POSE.stand(t, i);
    const face: BlockyProps["face"] = laughing ? { eyes: i % 2 ? "happy" : "closed", mouth: "laugh" } : { eyes: "open" as const, mouth: "smile" as const, look: [Math.sin(t * 0.7 + i) * 0.4, 0] as [number, number] };
    out.push(P(i, { pos: [x, gy(x, z), z], yaw, pose, face, spawn: k, gear: gearOf(i, t) }));
  }
  return out;
};
const gearOf = (i: number, t: number): BlockyProps["gear"] => {
  if (i === JET) return { jetpack: true, jet: 0 };
  if (i === BOOTS) return { boots: true, thrust: 0 };
  if (i === HOOK) return { hook: true };
  if (i === YOU) return t > cut(5, 0, 0.1) + 0.2 ? { bucket: true } : {};
  return {};
};
const Crates: React.FC<{ t: number; open?: Record<number, number>; only?: number[] }> = ({ t, open = {}, only }) => (
  <>
    {Array.from({ length: 20 }, (_, i) => {
      if (only && !only.includes(i)) return null;
      const [x, z] = spawnSpot(i);
      const yaw = (hash(i * 3.3) - 0.5) * 0.9;
      const cx = x + Math.sin(yaw) * 0.95;
      const cz = z + Math.cos(yaw) * 0.95;
      const appear = clamp01((t - (cut(3, 0, 0.1) + 0.3 + i * 0.05)) / 0.3);
      if (appear <= 0) return null;
      return <Crate key={i} t={t} pos={[cx, gy(cx, cz) - 0.9 * (1 - appear), cz]} yaw={yaw} open={open[i] ?? 0} color={i === YOU ? "#5fd3ff" : ["#ffcf33", "#ff5fae", "#57ff6a"][i % 3]} />;
    })}
  </>
);

// ----------------------------------------------------------------------- the tower's ledges (round 2)
type Spot = { x: number; y: number; z: number; yaw: number };
const ledgeSpots = (): Spot[] => {
  const b = BASE_LEDGE_Y;
  const m = MID_LEDGE_Y;
  const s: Spot[] = [];
  // base ledge (radius ~3.3 round the middle stage)
  for (const x of [-2.6, -1.2, 0.4, 2.2]) s.push({ x, y: b, z: 3.3, yaw: 0 });
  for (const z of [-2.0, 0.8]) s.push({ x: 3.3, y: b, z, yaw: Math.PI / 2 });
  for (const x of [-1.5, 1.5]) s.push({ x, y: b, z: -3.3, yaw: Math.PI });
  s.push({ x: -3.3, y: b, z: 1.6, yaw: -Math.PI / 2 });
  s.push({ x: -3.3, y: b, z: -1.4, yaw: -Math.PI / 2 });
  // middle ledge (radius ~2.45 round the top stage)
  for (const x of [-1.3, 0.2]) s.push({ x, y: m, z: 2.45, yaw: 0 });
  for (const z of [-1.0, 1.1]) s.push({ x: 2.45, y: m, z, yaw: Math.PI / 2 });
  s.push({ x: 0.5, y: m, z: -2.45, yaw: Math.PI });
  s.push({ x: -2.45, y: m, z: -1.0, yaw: -Math.PI / 2 });
  s.push({ x: -2.45, y: m, z: 1.0, yaw: -Math.PI / 2 });
  return s;
};
const LEDGE = ledgeSpots();
// who stands where on the ledges: you on the middle ledge's west side by the plank
const ledgeOf = (i: number): Spot => {
  if (i === YOU) return { x: -2.45, y: MID_LEDGE_Y, z: 0.0, yaw: -Math.PI / 2 };
  if (i === BOOTS) return LEDGE[11];
  if (i === HOOK) return LEDGE[12];
  const order = [4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19];
  const k = order.indexOf(i);
  const free = [0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 13, 14, 15, 16];
  const s = LEDGE[free[k % free.length]];
  return k >= free.length ? { ...s, x: s.x * 1.02 + 0.4, z: s.z * 1.02 } : s;
};
const ledgeCrowd = (t: number, o: { except?: number[]; worried?: boolean; lookAt?: THREE.Vector3 } = {}): Player[] => {
  const out: Player[] = [];
  for (let i = 0; i < 20; i++) {
    if (i === JET || o.except?.includes(i)) continue;
    const s = ledgeOf(i);
    let yaw = s.yaw + (hash(i * 2.1) - 0.5) * 0.6;
    if (o.lookAt) yaw = Math.atan2(o.lookAt.x - s.x, o.lookAt.z - s.z);
    const face = o.worried ? { eyes: "wide" as const, mouth: "wavy" as const, brows: "worry" as const } : { eyes: "open" as const, mouth: "flat" as const, brows: "worry" as const };
    out.push(P(i, { pos: [s.x, s.y, s.z], yaw, pose: POSE.tense(t, i), face, gear: gearOf(i, 99), sweat: o.worried ? 0.8 : 0 }));
  }
  return out;
};

// ----------------------------------------------------------------------- the roof (the climax)
const EDGE = TOWER.top.w / 2 + 0.15; // the parapet's outer face
const ROOF: Record<number, [number, number]> = {};
{
  const xs = [-1.5, -0.5, 0.5, 1.5];
  const zs = [-1.65, -0.82, 0.0, 0.82];
  let k = 4;
  for (const z of zs)
    for (const x of xs) {
      if (k > 19) break;
      if (z === 0.0 && x === 1.5) continue; // the shoved one's spot is by the east edge
      ROOF[k++] = [x + (hash(k) - 0.5) * 0.12, z + (hash(k * 2) - 0.5) * 0.12];
    }
  ROOF[YOU] = [0.45, 1.66];
  ROOF[BOOTS] = [1.45, 1.7];
  ROOF[HOOK] = [0.95, 0.05];
}
const VICTIM = 9; // the one the hook kid shoves
const SHOVE = cut(17, 0, 0.1) + 0.55;
/** her hand on the parapet, and where she hangs from it */
const GRIP = new THREE.Vector3(1.4, ROOF_Y + TOWER.parapet, EDGE - 0.02);

/** Rocket Boots through the slip: standing, knocked back over the edge, catching the parapet, hanging. */
const bootsAt = (ts: number): Player => {
  const k = seg(ts, SLIP - 0.35, SLIP + 0.75);
  // hanging facing the wall, the right hand on the parapet, the left reaching up for you, looking up
  const reach = 0.5 + 0.5 * Math.sin(ts * 1.7);
  const hangPose: Pose = { armR: [Math.PI - 0.18, -0.06], armL: [2.2 + 0.5 * reach, 0.25 + 0.2 * Math.sin(ts * 5.1)], legL: [0.3 * Math.sin(ts * 4.7), 0.1], legR: [-0.3 * Math.sin(ts * 4.7 + 1), 0.1], head: [-1.0 + 0.12 * Math.sin(ts * 1.3), 0.15 * Math.sin(ts * 0.8), 0] };
  const face = { eyes: "wide" as const, mouth: "bigo" as const, brows: "worry" as const, look: [Math.sin(ts * 0.8) * 0.3, 0.6] as [number, number] };
  const hang = (): Player => {
    const yaw = Math.PI;
    const base: [number, number, number] = [0, 0, 0];
    const h = handPos(base, yaw, hangPose, -1);
    const sway = 0.04 * Math.sin(ts * 2.1);
    return P(BOOTS, { pos: [GRIP.x - h.x + sway, GRIP.y - h.y, GRIP.z - h.z + 0.12], yaw, pose: hangPose, face, gear: { boots: true, thrust: 0.35 + 0.3 * Math.max(0, Math.sin(ts * 23)) }, sweat: 1 });
  };
  if (k >= 1) return hang();
  const [x, z] = ROOF[BOOTS];
  if (k <= 0) {
    const wob = smooth(SLIP - 1.4, SLIP - 0.35, ts);
    return P(BOOTS, { pos: [x, ROOF_Y, z], yaw: Math.PI + 0.2, pose: mixPose(POSE.tense(ts, 2), POSE.flail(ts, 2), wob), face, gear: { boots: true, thrust: 0 }, sweat: wob });
  }
  // over the edge: tip backward and drop, the hand finding the parapet at the end
  const fall = easeIn(k);
  const hp = hang();
  const p0: [number, number, number] = [x, ROOF_Y, z];
  const p1 = hp.pos as [number, number, number];
  const pos: [number, number, number] = [lerp(p0[0], p1[0], k), lerp(p0[1] + 0.4 * Math.sin(k * Math.PI), p1[1], fall), lerp(p0[2], p1[2], easeOut(k))];
  return P(BOOTS, { pos, yaw: lerp(Math.PI + 0.2, Math.PI, k), pose: mixPose(POSE.flail(ts, 2), hangPose, k), face, gear: { boots: true, thrust: 0.5 }, sweat: 1 });
};

/** you on the roof: watching, then at the edge over her, the bucket held out to the side */
const youRoofPose = (ts: number): { pose: Pose; yaw: number; face: BlockyProps["face"] } => {
  const lean = smooth(SLIP + 0.3, SLIP + 1.3, ts);
  const torn = Math.sin(ts * 2.3);
  const p: Pose = mixPose(POSE.hold(ts), { lean: 0.42, armL: [0.35, 0.42], armR: [0.35, 1.05], head: [0.15, 0.2, 0] }, lean);
  const face =
    ts < SLIP
      ? { eyes: "wide" as const, mouth: "flat" as const, brows: "worry" as const }
      : { eyes: "wide" as const, mouth: "o" as const, brows: "worry" as const, look: [lean > 0.5 ? 0.35 * torn : 0, -0.6] as [number, number] };
  return { pose: p, yaw: lerp(0.15 * Math.sin(ts * 0.6), 0.3, lean), face };
};

const roofCrowd = (ts: number, o: { except?: number[] } = {}): Player[] => {
  const out: Player[] = [];
  for (let i = 0; i < 20; i++) {
    if (i === JET || o.except?.includes(i)) continue;
    if (i === BOOTS) {
      out.push(bootsAt(ts));
      continue;
    }
    if (i === YOU) {
      const y = youRoofPose(ts);
      const [x, z] = ROOF[YOU];
      out.push(P(YOU, { pos: [x, ROOF_Y, z], yaw: y.yaw, pose: y.pose, face: y.face, gear: { bucket: true }, sweat: 0.9 }));
      continue;
    }
    let [x, z] = ROOF[i] ?? [0, 0];
    let pose: Pose = POSE.tense(ts, i);
    let yaw = Math.atan2(-x, -z) + Math.PI + (hash(i * 5.1) - 0.5) * 1.2;
    let face: BlockyProps["face"] = { eyes: "wide", mouth: i % 3 ? "wavy" : "o", brows: "worry", look: [Math.sin(ts * 0.9 + i) * 0.5, -0.3] };
    if (i === HOOK) {
      const k = seg(ts, SHOVE - 0.5, SHOVE + 0.1);
      const back = seg(ts, SHOVE + 0.25, SHOVE + 1.2);
      pose = mixPose(mixPose(POSE.stand(ts, i), POSE.push(1), k), POSE.stand(ts, i), back);
      yaw = Math.PI / 2 - 0.25;
      face = { eyes: "half", mouth: "grin", brows: "down" };
      x += 0.25 * k * (1 - back);
    }
    if (i === VICTIM) {
      [x, z] = [1.55, 0.35];
      const k = seg(ts, SHOVE, SHOVE + 0.35);
      x += 0.42 * easeOut(k);
      yaw = Math.PI / 2 + 0.3;
      pose = k > 0 ? mixPose(POSE.flail(ts, i), POSE.tense(ts, i), seg(ts, SHOVE + 1.4, SHOVE + 2.4)) : POSE.tense(ts, i);
      if (k > 0) pose = { ...pose, lean: -0.35 * (1 - seg(ts, SHOVE + 1.0, SHOVE + 2.4)) };
      face = { eyes: "wide", mouth: "bigo", brows: "worry" };
    }
    out.push(P(i, { pos: [x, ROOF_Y, z], yaw, pose, face, gear: gearOf(i, 99), sweat: 0.6 }));
  }
  return out;
};

// ======================================================================= the shots
// -------------------------------------------------------------- cold open: a flash-forward to the end
shot("co-bucket", 0, (t, u) => {
  const ts = 66.2 + u * 0.4;
  const you = roofCrowd(ts, { except: [] }).filter((p) => p.key === YOU || p.key === BOOTS);
  const hand = handPos([ROOF[YOU][0], ROOF_Y, ROOF[YOU][1]], youRoofPose(ts).yaw, youRoofPose(ts).pose, -1);
  const cam = CV(hand.clone().add(V(-1.9, 1.0 - 0.1 * u, 3.4 - 0.25 * u)), hand.clone().add(V(0.6, -0.9, -0.1)), 40);
  return {
    cam: shake(cam, t, 0.012, 2),
    content: (
      <World {...W(ts, cam, { focus: [0, 4], shadowAt: [0, ROOF_Y, 1.5], shadowSize: 8 })}>
        <Players t={ts} list={you} />
      </World>
    ),
    lens: lens(cam, hand.clone().add(V(0, -0.5, 0)), 0.05),
    grade: { vig: 0.55, fade: smooth(0, 0.25, t), con: 1.12 },
  };
});
shot("co-hand", cut(0, 4, 0.1), (t, u) => {
  const ts = 67.4 + u * 0.3;
  const bp = V(...(bootsAt(ts).pos as [number, number, number]));
  const cam = C(bp.x - 3.0, bp.y + 1.9, bp.z + 3.4, bp.x + 0.1, bp.y + 1.6, bp.z, 38);
  return {
    cam: shake(cam, t, 0.008, 3),
    content: (
      <World {...W(ts, cam, { focus: [0, 4], shadowAt: [0, ROOF_Y, 1.5], shadowSize: 6 })}>
        <Players t={ts} list={roofCrowd(ts).filter((q) => q.key === YOU || q.key === BOOTS)} />
      </World>
    ),
    lens: lens(cam, bp.clone().add(V(0, 1.6, 0)), 0.03),
    grade: { vig: 0.55, con: 1.12 },
  };
});
shot("co-wide", cut(0, 6, 0.1), (t, u) => {
  const ts = 68.0 + u * 0.5;
  const a = 0.55 + u * 0.05;
  const cam = C(Math.sin(a) * 40, 17.5 + u * 0.4, Math.cos(a) * 40, 0, 15.2, 0, 38);
  const end = cut(1, 0, 0.12);
  return {
    cam,
    content: (
      <World {...W(ts, cam, { focus: [0, 0], shadowAt: [0, 10, 0], shadowSize: 24 })}>
        <Players t={ts} list={roofCrowd(ts)} />
      </World>
    ),
    grade: { vig: 0.5, con: 1.1, fade: 1 - smooth(end - 0.35, end - 0.05, t), flash: Math.max(0, 1 - Math.abs(u - 0.45) / 0.06) * 0.5 },
  };
});

// -------------------------------------------------------------- 1-2: you join; the floor is lava
shot("join-aerial", cut(1, 0, 0.12), (t, u) => {
  const k = smoother(u / 1.25);
  const cam = mixCam(C(62, 46, 70, 0, 3, 2, 40), C(30, 17, 38, 0, 4, 4, 38), k);
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [12, 18], shadowSize: 34 })}>
        <Players t={t} list={spawnCrowd(t, { except: [YOU] })} />
      </World>
    ),
    grade: { fade: smooth(0, 0.12, u) },
  };
});
shot("join-spawn", cut(1, 5, 0.1), (t, u) => {
  const [x, z] = spawnSpot(YOU);
  const y = gy(x, z);
  const cam = C(x + 2.0, y + 2.3, z + 6.6 - 0.3 * u, x, y + 1.5, z, 32);
  const list = spawnCrowd(t);
  const you = list.find((p) => p.key === YOU);
  if (you) you.face = { eyes: "open", mouth: "smile", look: [Math.sin(u * 2.2) * 0.7, 0.1] };
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [x, z + 8], shadowAt: [x, y, z], shadowSize: 9 })}>
        <Players t={t} list={list} cam={cam} keep={[YOU]} />
      </World>
    ),
    lens: lens(cam, V(x, y + 1.7, z), 0.03),
  };
});
shot("rises", cut(2, 0, 0.1), (t, u) => {
  const ex = 23.4;
  const lvl = -0.85 + 0.3 * smooth(0.2, 1.3, u);
  const cam = C(ex + 5.2, 1.5, 3.8, ex - 0.3, 0.3, 0.1, 38);
  const a: Player[] = [
    P(6, { pos: [ex - 0.5, 0.02, 0.9], yaw: Math.PI / 2 + 0.2, pose: POSE.tense(t, 6), face: { eyes: "wide", mouth: "o", brows: "worry", look: [0, -0.7] } }),
    P(12, { pos: [ex - 0.7, 0.04, -0.6], yaw: Math.PI / 2 - 0.3, pose: POSE.tense(t, 12), face: { eyes: "open", mouth: "wavy", brows: "worry", look: [0, -0.7] } }),
  ];
  return {
    cam,
    content: (
      <World {...W(t, cam, { level: lvl, focus: [ex + 4, 1], shadowAt: [ex, 0, 0], shadowSize: 8, bubbles: 34 })}>
        <Players t={t} list={a} />
      </World>
    ),
    lens: lens(cam, V(ex, 1.2, 0.2), 0.04),
  };
});

// -------------------------------------------------------------- 3-6: power-ups; the bucket; laughter
shot("spawn-crowd", cut(3, 0, 0.1), (t, u) => {
  const cam = C(SP.x - 4.0, 5.2 - 0.3 * u, SP.z + 11.5, SP.x, 1.3, SP.z - 0.6, 38);
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [0, 20], shadowAt: [SP.x, 0.5, SP.z], shadowSize: 12 })}>
        <Players t={t} list={spawnCrowd(t)} />
        <Crates t={t} />
      </World>
    ),
    lens: lens(cam, V(SP.x, 1.4, SP.z), 0.02),
  };
});
shot("pu-boots", cut(4, 0, 0.1), (t, u) => {
  const [x, z] = spawnSpot(BOOTS);
  const lift = 1.4 * easeOut(seg(u, 0.12, 0.75));
  const y = gy(x, z) + lift;
  const list = spawnCrowd(t, { except: [BOOTS] });
  const cam = C(x + 1.2, gy(x, z) + 2.2, z + 4.8, x, y + 1.2, z, 34);
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [x, z + 10], shadowAt: [x, 0.5, z], shadowSize: 8 })}>
        <Players t={t} cam={cam} keep={[BOOTS]} list={[...list, P(BOOTS, { pos: [x, y, z], yaw: 0.25, pose: lift > 0.1 ? POSE.jump(0.8) : POSE.stand(t, 2), face: { eyes: "happy", mouth: "grin" }, gear: { boots: true, thrust: smooth(0.05, 0.2, u) } })]} />
        <Crates t={t} open={{ [BOOTS]: 1 }} />
      </World>
    ),
    lens: lens(cam, V(x, y + 1.6, z), 0.035),
  };
});
shot("pu-jet", cut(4, 2, 0.1), (t, u) => {
  const [x, z] = spawnSpot(JET);
  const lift = 2.2 * easeIn(seg(u, 0.1, 0.8));
  const y = gy(x, z) + lift;
  const cam = C(x - 0.9, gy(x, z) + 1.0, z + 4.4, x, y + 1.5, z, 38);
  const list = spawnCrowd(t, { except: [JET, BOOTS] });
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [x, z + 10], shadowAt: [x, 0.5, z], shadowSize: 8 })}>
        <Players t={t} cam={cam} keep={[JET]} list={[...list, P(JET, { pos: [x, y, z], yaw: -0.2, pose: { armL: [0.2, 0.5], armR: [0.2, 0.5], legL: [0.15, 0.05], legR: [-0.1, 0.05] }, face: { eyes: "half", mouth: "smirk", brows: "smug" }, gear: { jetpack: true, jet: smooth(0.0, 0.15, u) } })]} />
        <Crates t={t} open={{ [JET]: 1, [BOOTS]: 1 }} />
      </World>
    ),
    lens: lens(cam, V(x, y + 1.6, z), 0.035),
  };
});
const LAMP = { x: -2.6, z: 6, top: () => domeY(-2.6, 6) + 3.3 };
shot("pu-hook", cut(4, 4, 0.1), (t, u) => {
  const [x, z] = spawnSpot(HOOK);
  const y = gy(x, z);
  const yaw = Math.atan2(LAMP.x - x, LAMP.z - z);
  const pose: Pose = { armR: [1.35, 0.0], armL: [0.3, 0.1], lean: 0.05 };
  const gun = handPos([x, y, z], yaw, pose, -1);
  const tip = V(LAMP.x, LAMP.top() + 0.1, LAMP.z);
  const k = easeOut(seg(u, 0.15, 0.45));
  const end = gun.clone().lerp(tip, k);
  const cam = C(x + 0.9, y + 2.4, z - 4.0, x, y + 1.6, z, 40);
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [x, z + 10], shadowAt: [x, 0.5, z - 2], shadowSize: 9 })}>
        <Players t={t} cam={cam} keep={[HOOK]} list={[...spawnCrowd(t, { except: [HOOK, BOOTS, JET] }), P(HOOK, { pos: [x, y, z], yaw, pose, face: { eyes: "half", mouth: "grin", brows: "down" }, gear: { hook: true } })]} />
        {k > 0 ? <Rope from={gun} to={end} /> : null}
        <Crates t={t} open={{ [HOOK]: 1, [BOOTS]: 1, [JET]: 1 }} />
      </World>
    ),
    lens: lens(cam, V(x, y + 1.6, z), 0.03),
  };
});
shot("pu-bucket", cut(5, 0, 0.1), (t, u) => {
  const [x, z] = spawnSpot(YOU);
  const y = gy(x, z);
  const lift = easeOut(seg(u, 0.25, 0.8));
  const pose: Pose = { armR: [0.35 + 0.75 * lift, 0.05], armL: [0.05, 0.08], head: [0.15 * lift, 0, 0] };
  const cam = C(x + 1.1, y + 1.7, z + 4.9 - 0.2 * u, x, y + 1.1, z, 34);
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [x, z + 10], shadowAt: [x, 0.5, z], shadowSize: 6 })}>
        <Players t={t} cam={cam} keep={[YOU]} list={[...spawnCrowd(t, { except: [YOU] }), P(YOU, { pos: [x, y, z], yaw: 0, pose, face: { eyes: "half", mouth: "flat", brows: "raise", look: [0, -0.4 * lift] }, gear: { bucket: true } })]} />
        <Crates t={t} open={{ [YOU]: 1, [HOOK]: 1, [BOOTS]: 1, [JET]: 1 }} only={[YOU]} />
      </World>
    ),
    lens: lens(cam, V(x, y + 1.8, z), 0.045),
  };
});
shot("laugh", cut(6, 0, 0.1), (t, u) => {
  const [x, z] = spawnSpot(YOU);
  const y = gy(x, z);
  const list = spawnCrowd(t, { faceTo: [x, z], laugh: true, except: [YOU, JET] });
  const [jx, jz] = spawnSpot(JET);
  // high behind you: you small at the bottom with your bucket, the whole server round you, laughing
  const cam = C(x + 0.6, y + 3.7, z + 6.4 + 0.25 * u, x - 0.3, y + 1.1, z - 3.6, 44);
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [x, z - 12], shadowAt: [x, 0.5, z - 3], shadowSize: 10 })}>
        <Players
          t={t}
          cam={cam}
          keep={[YOU, JET]}
          list={[
            ...list,
            P(YOU, { pos: [x, y, z], yaw: Math.PI + 0.1, pose: POSE.hold(t), face: { eyes: "half", mouth: "frown", brows: "worry" }, gear: { bucket: true } }),
            P(JET, { pos: [jx - 0.5, gy(jx, jz) + 2.3 + 0.1 * Math.sin(t * 3), jz], yaw: Math.atan2(x - jx, z - jz), pose: POSE.laugh(t, 1), face: { eyes: "half", mouth: "laugh", brows: "smug" }, gear: { jetpack: true, jet: 0.7 } }),
          ]}
        />
      </World>
    ),
    lens: lens(cam, V(x - 0.5, y + 1.8, z - 3.5), 0.025),
  };
});

// -------------------------------------------------------------- 7: round one
shot("r1-horn", cut(7, 0, 0.12), (t, u) => {
  const cam = C(5.5, 2.6, 19.5, 0.6, 15.6 - 1.5 * u, 0, 40);
  const list = spawnCrowd(t, { faceTo: [0, 0] }).map((p) => ({ ...p, pose: { ...POSE.stand(t), head: [-0.4, 0, 0] as [number, number, number] }, face: { eyes: "wide" as const, mouth: "o" as const, brows: "worry" as const, look: [0, 0.6] as [number, number] } }));
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [0, 20], shadowAt: [0, 4, 6], shadowSize: 18 })}>
        <Players t={t} list={list} />
      </World>
    ),
  };
});
shot("r1-flood", cut(7, "The", 0.1), (t, u) => {
  const cam = C(12.5 - 0.6 * u, 1.1, 0.5, 23, 0.3, 0.9, 40);
  const runners: Player[] = [4, 7, 11].map((i, k) => {
    const xx = 21 - (u + k * 0.35) * 3.6;
    const zz = 1.9 + (k - 1) * 0.8;
    return P(i, { pos: [xx, gy(xx, zz), zz], yaw: -Math.PI / 2, pose: POSE.run(t * 11 + k * 2), face: { eyes: "wide", mouth: "bigo", brows: "worry" } });
  });
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [22, 0], shadowAt: [18, 0.5, 0], shadowSize: 10, bubbles: 30 })}>
        <Players t={t} list={runners} />
      </World>
    ),
  };
});
const H2 = HOUSES[2];
const houseFront = (h: typeof H2, lx: number, lz: number, ly = 0): THREE.Vector3 => {
  const yaw = Math.atan2(-h.x, -h.z);
  const y0 = domeY(h.x, h.z) - 0.3;
  return V(h.x + Math.cos(yaw) * lx + Math.sin(yaw) * lz, y0 + ly, h.z - Math.sin(yaw) * lx + Math.cos(yaw) * lz);
};
shot("r1-run", cut(7, "and", 0.1), (t, u) => {
  const yaw = Math.atan2(-H2.x, -H2.z);
  const lad = houseFront(H2, H2.w / 2 - 0.55, H2.d / 2 + 0.55);
  const climbY = Math.min(H2.h - 0.6, 0.2 + u * 1.9);
  const roofY = houseRoofY(H2);
  const onRoof: Player[] = [5, 13, 16].map((i, k) => {
    const p = houseFront(H2, -1.4 + k * 1.1, 0.6 - k * 0.8, 0);
    return P(i, { pos: [p.x, roofY, p.z], yaw: yaw + Math.PI + (k - 1) * 0.4, pose: k === 1 ? POSE.cheer(t, i) : POSE.tense(t, i), face: { eyes: "wide", mouth: "o", brows: "worry", look: [0, -0.5] } });
  });
  const you = P(YOU, { pos: [lad.x, lad.y + climbY, lad.z - 0.0], yaw: yaw + Math.PI, pose: POSE.climb(t * 9), face: { eyes: "wide", mouth: "bigo", brows: "worry" }, gear: { bucket: true } });
  const runner = (() => {
    const p = houseFront(H2, 3.4 - u * 1.4, H2.d / 2 + 3.2 - u * 1.2);
    return P(14, { pos: [p.x, gy(p.x, p.z), p.z], yaw: yaw + Math.PI - 0.6, pose: POSE.run(t * 11), face: { eyes: "wide", mouth: "bigo", brows: "worry" } });
  })();
  const camP = houseFront(H2, 4.2, H2.d / 2 + 8.5, 3.2 + 0.4 * u);
  const camT = houseFront(H2, 0.3, 0.4, 3.0 + 0.3 * u);
  const cam = CV(camP, camT, 40);
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [H2.x, H2.z], shadowAt: [H2.x, 2, H2.z], shadowSize: 10, bubbles: 30 })}>
        <Players t={t} list={[...onRoof, you, runner]} />
      </World>
    ),
    lens: lens(cam, V(lad.x, lad.y + climbY + 1.2, lad.z), 0.02),
  };
});

// -------------------------------------------------------------- 8-9: round two; the jetpack
const JP = (ts: number): { pos: [number, number, number]; yaw: number; pose: Pose; jet: number; sputter: number } => {
  // a lap round the tower, then a hover off its south-east corner, then nothing
  const show0 = cut(8, "Jetpack", 0.1);
  const out0 = at(8, "out.");
  if (ts < out0) {
    const a = -0.6 + (ts - show0) * 0.9;
    const r = lerp(9, 6.5, seg(ts, show0, out0));
    const x = Math.sin(a) * r;
    const z = Math.cos(a) * r;
    return { pos: [x, 13.6 + 0.6 * Math.sin(ts * 2.4), z], yaw: a + Math.PI / 2, pose: { armL: [0.2, 1.4 + 0.3 * Math.sin(ts * 6)], armR: [0.3, 0.6], legL: [0.2, 0.05], legR: [-0.1, 0.05], lean: 0.25 }, jet: 0.9, sputter: smooth(out0 - 1.2, out0, ts) };
  }
  // falls from where the lap ended
  const a = -0.6 + (out0 - show0) * 0.9;
  const r = 6.5;
  const tf = ts - out0;
  const y0 = 13.6 + 0.6 * Math.sin(out0 * 2.4);
  const y = y0 + 0.8 * tf - 4.9 * tf * tf;
  return { pos: [Math.sin(a) * (r + tf * 0.8), y, Math.cos(a) * (r + tf * 0.8)], yaw: a + Math.PI / 2 + tf * 2, pose: POSE.flail(ts, 1), jet: 0, sputter: 1 };
};
const jpImpact = () => {
  const out0 = at(8, "out.");
  const y0 = 13.6 + 0.6 * Math.sin(out0 * 2.4);
  // solve y0 + 0.8 tf - 4.9 tf^2 = level (5.8)
  const a = 4.9;
  const b = -0.8;
  const c = 5.8 - y0;
  return out0 + (-b + Math.sqrt(b * b - 4 * a * c)) / (2 * a);
};
const JP_HIT = jpImpact();
const jetPlayer = (ts: number, face?: BlockyProps["face"]): Player | null => {
  if (ts > JP_HIT) return null;
  const j = JP(ts);
  return P(JET, { pos: j.pos, yaw: j.yaw, pose: j.pose, face: face ?? { eyes: "half", mouth: "smirk", brows: "smug" }, gear: { jetpack: true, jet: j.jet, sputter: j.sputter } });
};
shot("r2-rise", cut(8, 0, 0.12), (t, u) => {
  const cam = C(31 - 2 * u, 23 - u, 30, 0, 3.5, 1, 40);
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [6, 10], shadowSize: 30 })}>
        <Players t={t} list={ledgeCrowd(t)} />
      </World>
    ),
  };
});
shot("r2-show", cut(8, "Jetpack", 0.1), (t, u) => {
  const j = JP(t);
  const cam = C(2.2, 12.9 + 0.3 * u, 3.4, j.pos[0], j.pos[1] + 1.0, j.pos[2], 42);
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [5, 6], shadowAt: [2, 12, 3], shadowSize: 12 })}>
        <Players t={t} list={[...ledgeCrowd(t, { lookAt: V(j.pos[0], j.pos[1], j.pos[2]) }), jetPlayer(t)!].filter(Boolean)} />
      </World>
    ),
  };
});
shot("r2-fuel", cut(8, "until", 0.1), (t) => {
  const j = JP(t);
  const outT = at(8, "out.");
  const scared = t > outT - 0.25;
  const p = V(...j.pos);
  const cam = CV(p.clone().add(V(Math.sin(j.yaw + 0.75) * 4.2, 1.9, Math.cos(j.yaw + 0.75) * 4.2)), p.clone().add(V(0, 1.4, 0)), 36);
  const puffs = [0, 1, 2, 3].flatMap((k) => smokeBurst([p.x, p.y + 1.1, p.z], seg(t, outT - 1.0 + k * 0.28, outT - 0.1 + k * 0.28), 5, k * 13, 0.35, "#2a2626", 1.2));
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [p.x, p.z], shadowAt: [p.x, p.y, p.z], shadowSize: 8 })}>
        <Players t={t} list={[jetPlayer(t, scared ? { eyes: "wide", mouth: "bigo", brows: "worry", shades: false } : { eyes: "half", mouth: "smirk", brows: "smug" })!].filter(Boolean)} />
        <Puffs puffs={puffs} />
      </World>
    ),
    lens: lens(cam, p.clone().add(V(0, 1.8, 0)), 0.04),
  };
});
shot("fall", cut(9, 0, 0.1), (t) => {
  const j = JP(Math.min(t, JP_HIT - 0.01));
  const hitPos: [number, number, number] = [j.pos[0], 5.8, j.pos[2]];
  const cam = C(hitPos[0] - 5.5, 11.2, hitPos[2] + 7.5, hitPos[0], 6.8 + Math.max(0, j.pos[1] - 6) * 0.5, hitPos[2], 42);
  const k = seg(t, JP_HIT, JP_HIT + 1.1);
  return {
    cam: shake(cam, t, 0.03 * (1 - seg(t, JP_HIT, JP_HIT + 0.8)) * (t > JP_HIT ? 1 : 0), 3),
    content: (
      <World {...W(t, cam, { focus: [hitPos[0], hitPos[2]], shadowAt: [hitPos[0] * 0.6, 8, hitPos[2] * 0.6], shadowSize: 12 })}>
        <Players t={t} list={[jetPlayer(t, { eyes: "wide", mouth: "bigo", brows: "worry" })!].filter(Boolean)} />
        <LavaSplash pos={hitPos} k={k} size={1.1} seed={3} />
        <Puffs puffs={smokeBurst([hitPos[0], hitPos[1] + 0.3, hitPos[2]], seg(t, JP_HIT, JP_HIT + 1.6), 12, 5, 1.0, "#3a3030", 3)} />
      </World>
    ),
  };
});

// -------------------------------------------------------------- 10-13: the empty box; no way out
shot("box", cut(10, 0, 0.15), (t, u) => {
  const k = smoother(u / 2.8);
  const from = V(SPECTATOR.x + 21, SPECTATOR.y - 5, SPECTATOR.z + 25);
  const to = V(SPECTATOR.x + 15, SPECTATOR.y - 3, SPECTATOR.z + 18);
  const cam = CV(from.clone().lerp(to, k), V(SPECTATOR.x, SPECTATOR.y - 0.5, SPECTATOR.z), 38);
  return {
    cam,
    content: <World {...W(t, cam, { focus: [-6, -6], shadowAt: [SPECTATOR.x, SPECTATOR.y, SPECTATOR.z], shadowSize: 10 })} />,
    grade: { vig: 0.45 },
  };
});
shot("nobody", cut(11, 0, 0.1), (t, u) => {
  const cam = C(0.4 + 0.5 * u, BASE_LEDGE_Y + 2.0, 10.2, -0.2, BASE_LEDGE_Y + 1.2, 3.3, 40);
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [0, 6], shadowAt: [0, BASE_LEDGE_Y, 3], shadowSize: 8 })}>
        <Players t={t} list={ledgeCrowd(t, { worried: true })} />
      </World>
    ),
    lens: lens(cam, V(0, BASE_LEDGE_Y + 1.8, 3.3), 0.035),
    grade: { vig: 0.4 },
  };
});
const youRun = (ts: number): { x: number; pose: Pose } => {
  const t0 = cut(12, 0, 0.1);
  const k = seg(ts, t0 + 0.05, DARK - 0.15);
  return { x: lerp(-2.6, -8.6, easeOut(k) * 0.9 + k * 0.1), pose: k < 1 ? POSE.run(ts * 12) : POSE.stand(ts) };
};
shot("run-portal", cut(12, 0, 0.1), (t) => {
  const r = youRun(t);
  const y = MID_LEDGE_Y;
  // a side track along the plank: you running left toward the portal, the drop to the lava below
  const cam = C(r.x + 0.4, y + 2.0, 6.6, r.x - 0.9, y + 1.1, 0, 40);
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [-6, 0], shadowAt: [r.x - 2, y, 0], shadowSize: 9 })}>
        <Players t={t} list={[P(YOU, { pos: [r.x, y, 0], yaw: -Math.PI / 2, pose: r.pose, face: { eyes: "wide", mouth: "bigo", brows: "worry" }, gear: { bucket: true } }), ...ledgeCrowd(t, { except: [YOU] })]} />
      </World>
    ),
  };
});
shot("portal-dark", cut(13, 0, 0.1), (t) => {
  const y = MID_LEDGE_Y;
  const x = -8.9;
  const cam = C(-6.4, y + 2.15, 1.0, -10.2, y + 1.7, 0, 40);
  const pw = portalPower(t);
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [-9, 0], shadowAt: [x, y, 0], shadowSize: 6 })}>
        <Players t={t} list={[P(YOU, { pos: [x, y, 0], yaw: -Math.PI / 2, pose: { ...POSE.hold(t), armL: [0.9 * (1 - pw) + 0.6 * pw, 0.05] }, face: pw > 0.5 ? { eyes: "open", mouth: "smile" } : { eyes: "wide", mouth: "o", brows: "worry" }, gear: { bucket: true } })]} />
      </World>
    ),
    lens: lens(cam, V(x, y + 1.9, 0), 0.04),
    grade: { vig: 0.45 },
  };
});

// -------------------------------------------------------------- 14-16: round three; the tower; 19 players
shot("r3-alarm", cut(14, 0, 0.12), (t) => {
  const bx = TOWER.top.w / 2 - 0.25;
  const cam = C(bx + 3.4, ROOF_Y + 2.2, -bx - 4.6, bx - 0.7, ROOF_Y + 0.7, -bx + 0.7, 40);
  return {
    cam: shake(cam, t, 0.02, 2),
    content: <World {...W(t, cam, { focus: [6, -8], shadowAt: [bx, ROOF_Y, -bx], shadowSize: 6 })} />,
    bloom: { strength: 0.7, radius: 0.5, threshold: 0.95 },
  };
});
shot("r3-rise", cut(14, "The", 0.1), (t, u) => {
  const lvl = lavaLevel(t);
  const cam = C(8.5, lvl + 1.3, 9.5, 0, lvl + 4.0, 0, 42);
  // the ones from the base ledge scramble up the middle ladder
  const list: Player[] = [];
  for (const [i, k] of [
    [5, 0],
    [8, 1],
    [13, 2],
  ] as [number, number][]) {
    const yy = Math.min(MID_LEDGE_Y - 0.1, BASE_LEDGE_Y + 0.3 + (u * 1.5 + k * 1.3));
    list.push(P(i, { pos: [-1.0, yy, TOWER.mid.w / 2 + 0.55], yaw: Math.PI, pose: POSE.climb(t * 10 + k), face: { eyes: "wide", mouth: "bigo", brows: "worry" } }));
  }
  return {
    cam: shake(cam, t, 0.02, 2),
    content: (
      <World {...W(t, cam, { focus: [5, 6], shadowAt: [0, lvl + 3, 2], shadowSize: 12 })}>
        <Players t={t} list={[...ledgeCrowd(t, { except: [5, 8, 13], worried: true }).filter((p) => (p.pos?.[1] ?? 0) > lvl), ...list]} />
      </World>
    ),
  };
});
shot("climb", cut(15, 0, 0.1), (t, u) => {
  const z = TOWER.top.w / 2 + 0.55;
  const list: Player[] = [];
  for (const [i, k] of [
    [11, 0],
    [YOU, 1],
    [15, 2],
  ] as [number, number][]) {
    const yy = Math.min(ROOF_Y - 0.4, MID_LEDGE_Y + 0.2 + u * 1.6 + (2 - k) * 1.5);
    list.push(P(i, { pos: [1.0, yy, z], yaw: Math.PI, pose: POSE.climb(t * 10 + k * 2), face: { eyes: "wide", mouth: "bigo", brows: "worry" }, gear: i === YOU ? { bucket: true } : {} }));
  }
  const lvl = lavaLevel(t);
  const cam = C(4.2, MID_LEDGE_Y + 1.2, 6.8, 0.9, MID_LEDGE_Y + 2.6, 2.4, 40);
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [2, 6], shadowAt: [1, MID_LEDGE_Y + 2, 2], shadowSize: 8 })}>
        <Players t={t} list={list} />
        <Players t={t} list={ledgeCrowd(t, { except: [YOU, 11, 15, 5, 8, 13], worried: true }).filter((p) => (p.pos?.[1] ?? 0) > lvl + 0.2)} />
      </World>
    ),
  };
});
shot("tower-hero", cut(15, "The", 0.1), (t, u) => {
  const lvl = lavaLevel(t);
  const cam = C(22 - 2 * u, lvl + 2.2, 27 - 2 * u, 0, 12.4, 0, 34);
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [10, 14], shadowAt: [0, 14, 0], shadowSize: 10 })}>
        <Players t={t} list={roofCrowd(t)} />
      </World>
    ),
  };
});
shot("roof-top", cut(16, 0, 0.1), (t, u) => {
  const cam = C(0.4, ROOF_Y + 6.6 - 0.4 * u, 6.8, 0, ROOF_Y + 0.7, 0.1, 40);
  const list = roofCrowd(t).map((p) => {
    if (p.key === BOOTS || p.key === YOU) return p;
    const [x, , z] = p.pos ?? [0, 0, 0];
    return { ...p, yaw: Math.atan2(cam.pos.x - x, cam.pos.z - z) + (hash((p.key as number) * 1.7) - 0.5) * 0.7, pose: { ...(p.pose ?? {}), head: [-0.5, 0, 0] as [number, number, number] } };
  });
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [0, 0], shadowAt: [0, ROOF_Y, 0], shadowSize: 5 })}>
        <Players t={t} list={list} />
      </World>
    ),
  };
});
shot("roof-tight", cut(16, "One", 0.1), (t, u) => {
  const cam = C(5.4, ROOF_Y + 1.4, 1.8 - 0.2 * u, 0.4, ROOF_Y + 0.9, 0.3, 40);
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [3, 3], shadowAt: [0, ROOF_Y, 0], shadowSize: 5 })}>
        <Players t={t} list={roofCrowd(t)} cam={cam} />
      </World>
    ),
    lens: lens(cam, V(1.2, ROOF_Y + 1.6, 0.8), 0.03),
  };
});

// -------------------------------------------------------------- 17-20: the shove; she slips; cracks
shot("shove", cut(17, 0, 0.1), (t) => {
  const cam = C(5.2, ROOF_Y + 1.6, -0.9, 1.5, ROOF_Y + 1.0, 0.25, 40);
  return {
    cam: shake(cam, t, 0.01, 2),
    content: (
      <World {...W(t, cam, { focus: [5, 0], shadowAt: [0, ROOF_Y, 0], shadowSize: 5 })}>
        <Players t={t} list={roofCrowd(t)} cam={cam} keep={[HOOK, VICTIM]} />
      </World>
    ),
    lens: lens(cam, V(1.4, ROOF_Y + 1.6, 0.3), 0.025),
  };
});
shot("slip", cut(18, 0, 0.1), (_t, u) => {
  // slow motion through the fall itself
  const t0 = cut(18, 0, 0.1);
  const ts = t0 + (u < 0.55 ? u : 0.55 + (u - 0.55) * 0.55);
  const cam = C(3.3, ROOF_Y + 1.1, 3.9, -0.3, ROOF_Y + 0.6, 1.9, 38);
  return {
    cam,
    content: (
      <World {...W(ts, cam, { focus: [0, 4], shadowAt: [0, ROOF_Y, 1.5], shadowSize: 5 })}>
        <Players t={ts} list={roofCrowd(ts)} cam={cam} keep={[BOOTS, YOU]} />
      </World>
    ),
    lens: lens(cam, V(-0.4, ROOF_Y + 0.8, 2.0), 0.025),
  };
});
shot("hang", cut(19, 0, 0.1), (t) => {
  const b = bootsAt(t);
  const p = V(...(b.pos as [number, number, number]));
  const cam = C(p.x + 4.4, p.y + 1.4, p.z + 3.6, p.x - 0.4, p.y + 1.2, p.z, 38);
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [p.x + 2, p.z + 3], shadowAt: [p.x, p.y, p.z], shadowSize: 5, bubbles: 34 })}>
        <Players t={t} list={roofCrowd(t).filter((q) => q.key === BOOTS || q.key === YOU)} />
      </World>
    ),
    lens: lens(cam, p.clone().add(V(0, 1.8, 0)), 0.03),
  };
});
shot("hang-low", cut(19, "right", 0.1), (t) => {
  const lvl = lavaLevel(t);
  const cam = C(1.3, lvl + 0.32, EDGE + 2.5, -0.3, ROOF_Y - 0.4, EDGE, 46);
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [0.5, EDGE + 2], shadowAt: [0, ROOF_Y - 1, EDGE], shadowSize: 6, bubbles: 40 })}>
        <Players t={t} list={roofCrowd(t)} />
      </World>
    ),
  };
});
shot("crack", cut(20, 0, 0.1), (t) => {
  const cam = C(2.6, TOWER.clockY + 0.3, EDGE + 4.6, 0.1, TOWER.clockY + 0.6, EDGE - 0.1, 38);
  const k = seg(t, CRACK + 0.2, CRACK + 1.8);
  return {
    cam: shake(cam, t, 0.035 * smooth(CRACK, CRACK + 0.4, t), 3),
    content: (
      <World {...W(t, cam, { focus: [0.5, EDGE + 3], shadowAt: [0, ROOF_Y - 1, EDGE], shadowSize: 6 })}>
        <Players t={t} list={roofCrowd(t).filter((q) => q.key === BOOTS || q.key === YOU)} />
        <Debris origin={[0.5, TOWER.clockY + 1.0, EDGE - 0.05]} k={k} n={12} seed={4} out={[0.3, 1]} />
      </World>
    ),
  };
});

// -------------------------------------------------------------- 21-24: the choice
const youAt = (ts: number) => {
  const [x, z] = ROOF[YOU];
  const y = youRoofPose(ts);
  return { pos: [x, ROOF_Y, z] as [number, number, number], ...y };
};
shot("dilemma", cut(21, 0, 0.1), (t) => {
  const y = youAt(t);
  const head = headPos(y.pos, y.yaw, y.pose);
  const her = V(GRIP.x, GRIP.y - 0.35, GRIP.z + 0.15);
  const mid = head.clone().lerp(her, 0.5);
  const cam = C(mid.x - 0.4, ROOF_Y - 0.9, EDGE + 4.6, mid.x - 0.1, mid.y - 0.1, EDGE - 0.1, 40);
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [0, EDGE + 3], shadowAt: [0, ROOF_Y, EDGE], shadowSize: 5 })}>
        <Players t={t} list={roofCrowd(t)} cam={cam} keep={[YOU, BOOTS]} />
      </World>
    ),
    lens: lens(cam, mid, 0.02),
  };
});
// the bucket held out past the edge, over the drop to the lava
shot("optA", cut(22, 0, 0.1), (t, u) => {
  const y = youAt(t);
  const out = easeOut(seg(u, 0.0, 0.9));
  const pose: Pose = { ...y.pose, lean: 0.42 + 0.12 * out, armR: [lerp(0.35, 1.3, out), lerp(1.05, 0.45, out)] };
  const hand = handPos(y.pos, y.yaw, pose, -1);
  const head = headPos(y.pos, y.yaw, pose);
  const push = 0.25 * u;
  // outside, front right, just under the parapet top: the bucket held out past the edge, your face behind it
  const cam = C(hand.x - 1.5, ROOF_Y - 0.2, hand.z + 2.8 - push, lerp(hand.x, head.x, 0.45), lerp(hand.y, head.y, 0.45) - 0.2, lerp(hand.z, head.z, 0.45), 40);
  const list = roofCrowd(t).map((p) => (p.key === YOU ? { ...p, pose } : p));
  return {
    cam: shake(cam, t, 0.006, 2),
    content: (
      <World {...W(t, cam, { focus: [hand.x, hand.z + 3], shadowAt: [0, ROOF_Y, EDGE], shadowSize: 5 })}>
        <Players t={t} list={list} cam={cam} keep={[YOU, BOOTS]} />
      </World>
    ),
    lens: lens(cam, hand.clone().add(V(0, -0.3, 0)), 0.02),
  };
});
// a cold, grey "what if": the lava going to stone round the tower
shot("visionA", cut(22, "and", 0.1), (t, u) => {
  const cam = C(15 - 2 * u, 27, 17 - 2 * u, 0, 13.5, 0, 38);
  const r = 2 + 16 * easeOut(seg(u, 0.1, 1.5));
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [0, 0], shadowAt: [0, 14, 0], shadowSize: 10, stone: { x: 0, z: EDGE + 0.4, r, cool: 0.2 } })}>
        <Players t={t} list={roofCrowd(t)} />
        <Puffs puffs={Array.from({ length: 16 }, (_, i) => {
          const a = (i / 16) * Math.PI * 2;
          return { p: [Math.cos(a) * r, lavaLevel(t) + 0.8 + hash(i) * 1.5, EDGE + 0.4 + Math.sin(a) * r] as [number, number, number], s: 2.2 + hash(i * 3) * 2, o: 0.55, c: "#e8eef6" };
        })} />
      </World>
    ),
    grade: { sat: 0.25, tint: [0.82, 0.92, 1.12], vig: 0.6, exposure: 1.05 },
    lens: { focus: 30, aperture: 0.0, maxR: 0.01 },
  };
});
// the other "what if": the bucket let go over the edge, and her hand caught in yours
export const VB_LET = 0.35; // when you let the bucket go (s into the shot); the catch is at 1.05-1.45
shot("visionB", cut(23, 0, 0.1), (t, u) => {
  const y = youAt(t);
  const ext = easeOut(seg(u, 0, VB_LET)); // the bucket held out past the edge
  const reach = smoother(seg(u, VB_LET + 0.1, 1.1)); // then your empty hand, down for hers
  const caught = easeOut(seg(u, 1.05, 1.45)); // she lets go of the edge, you take her weight
  const poseAt = (e: number, r: number): Pose => ({
    ...y.pose,
    lean: lerp(lerp(0.42, 0.6, e), 1.1, r),
    armR: [lerp(lerp(0.35, 1.4, e), 0.95, r), lerp(lerp(1.05, 0.3, e), -0.05, r)],
  });
  const youPose = poseAt(ext, reach);
  const hand = handPos(y.pos, y.yaw, youPose, -1);
  // her: the left hand up for you; once caught, the right one off the edge and up too, and up she comes
  const b = bootsAt(t);
  b.pose = { ...(b.pose ?? {}), armL: [2.9, 0.3], armR: [lerp(Math.PI - 0.18, 2.9, caught), lerp(-0.06, -0.3, caught)] };
  const bp = b.pos as [number, number, number];
  const herHand = handPos(bp, b.yaw ?? 0, b.pose, 1);
  const off = hand.clone().sub(herHand).multiplyScalar(caught);
  b.pos = [bp[0] + off.x, bp[1] + off.y, bp[2] + off.z];
  // the bucket: let go past the edge, tumbling down into the lava, a burst of steam where it lands
  const rel = handPos(y.pos, y.yaw, poseAt(1, 0), -1);
  const dt = u - VB_LET;
  const lvl = lavaLevel(t);
  const fallY = rel.y - 4.9 * dt * dt;
  const tHit = Math.sqrt(Math.max(0, rel.y - 0.25 - lvl) / 4.9);
  const hitAt = cut(23, 0, 0.1) + VB_LET + tHit;
  const hitPos: [number, number, number] = [rel.x, lvl, rel.z + 0.35 * tHit];
  const face: BlockyProps["face"] = reach < 0.8 ? { eyes: "wide", mouth: "o", brows: "worry" } : { eyes: "open", mouth: "flat", brows: "down" };
  const target = V(0.42, 17.45, 2.48);
  const cam = C(-0.35 + 0.08 * u, 16.5, 6.2 - 0.15 * u, target.x, target.y, target.z, 44);
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [0, EDGE + 3], shadowAt: [0, ROOF_Y, EDGE], shadowSize: 5 })}>
        <Players t={t} list={[b, P(YOU, { pos: y.pos, yaw: y.yaw, pose: youPose, face, gear: dt > 0 ? {} : { bucket: true } })]} />
        {dt > 0 && fallY > lvl + 0.25 ? (
          <group position={[rel.x, fallY, rel.z + 0.35 * dt]} rotation={[dt * 2.2, 0, dt * 1.6]}>
            <Bucket />
          </group>
        ) : null}
        {/* below the frame: only its flash of light comes up onto the two of you */}
        <LavaSplash pos={hitPos} k={seg(t, hitAt, hitAt + 1.1)} size={0.7} seed={8} />
      </World>
    ),
    grade: { sat: 0.25, tint: [0.82, 0.92, 1.12], vig: 0.6, exposure: 1.05 },
    lens: lens(cam, target, 0.03),
  };
});

shot("five", cut(24, 0, 0.1), (t, u) => {
  const y = youAt(t);
  const head = headPos(y.pos, y.yaw, y.pose);
  const fwd = V(Math.sin(y.yaw), -0.75, Math.cos(y.yaw)).normalize();
  const cam = CV(head.clone().add(fwd.clone().multiplyScalar(1.7 - 0.2 * u)), head.clone().add(V(0, 0.02, 0)), 30);
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [0, EDGE + 3], shadowAt: [0, ROOF_Y, EDGE], shadowSize: 5 })}>
        <Players t={t} list={roofCrowd(t).filter((q) => q.key === YOU || q.key === BOOTS)} />
      </World>
    ),
    lens: lens(cam, head, 0.06),
    grade: { vig: 0.5 },
  };
});

// -------------------------------------------------------------- the countdown: five beats, then freeze
const CD = (n: number) => COUNT_START + (5 - n) * COUNT_STEP - 0.04;
shot("cd5", CD(5), (t, u) => {
  // your eyes, straight down over the edge: her face turned up to you, the lava right under her
  const b = bootsAt(t);
  const hh = headPos(b.pos as [number, number, number], b.yaw ?? 0, b.pose ?? {});
  const cam = C(hh.x - 0.05, hh.y + 2.1 - 0.15 * u, hh.z - 0.45, hh.x, hh.y - 0.45, hh.z + 0.2, 42);
  return {
    cam: shake(cam, t, 0.012, 3),
    content: (
      <World {...W(t, cam, { focus: [hh.x, hh.z + 1], shadowAt: [0, ROOF_Y - 1, EDGE], shadowSize: 5, bubbles: 40 })}>
        <Players t={t} list={[b]} />
      </World>
    ),
    lens: lens(cam, hh, 0.04),
    grade: { vig: 0.5 },
  };
});
shot("cd4", CD(4), (t) => {
  const lvl = lavaLevel(t);
  const b = bootsAt(t);
  const bp = V(...(b.pos as [number, number, number]));
  const cam = C(bp.x + 1.6, lvl + 0.25, bp.z + 1.4, bp.x, lvl + 0.55, bp.z, 40);
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [bp.x + 1, bp.z + 1], shadowAt: [0, ROOF_Y - 1, EDGE], shadowSize: 5, bubbles: 46 })}>
        <Players t={t} list={[b]} />
      </World>
    ),
    lens: lens(cam, V(bp.x, lvl + 0.6, bp.z), 0.05),
    grade: { vig: 0.5 },
  };
});
shot("cd3", CD(3), (t) => {
  const cam = C(1.2, TOWER.clockY + 0.6, EDGE + 2.2, 0.3, TOWER.clockY + 0.7, EDGE - 0.1, 36);
  return {
    cam: shake(cam, t, 0.04, 3),
    content: (
      <World {...W(t, cam, { focus: [0.5, EDGE + 3], shadowAt: [0, ROOF_Y - 1, EDGE], shadowSize: 5 })}>
        <Players t={t} list={[bootsAt(t)]} />
        <Debris origin={[0.4, TOWER.clockY + 1.3, EDGE - 0.05]} k={seg(t, CD(3), CD(3) + 0.9)} n={9} seed={9} out={[0.2, 1]} />
      </World>
    ),
    grade: { vig: 0.5 },
  };
});
shot("cd2", CD(2), (t, u) => {
  const y = youAt(t);
  const head = headPos(y.pos, y.yaw, y.pose);
  const cam = CV(head.clone().add(V(-0.8, -1.25, 1.9)), head.clone().add(V(0, -0.1, 0)), 32);
  const list = roofCrowd(t).filter((q) => q.key === YOU || q.key === BOOTS);
  const you = list.find((q) => q.key === YOU);
  if (you) you.face = { eyes: "wide", mouth: "o", brows: "worry", look: [u < 0.45 ? -0.6 : 0.5, -0.6] };
  return {
    cam,
    content: (
      <World {...W(t, cam, { focus: [0, EDGE + 3], shadowAt: [0, ROOF_Y, EDGE], shadowSize: 4 })}>
        <Players t={t} list={list} />
      </World>
    ),
    lens: lens(cam, head, 0.06),
    grade: { vig: 0.5 },
  };
});
shot("cd1", CD(1), (t, u) => {
  const ts = climaxT(t);
  const frozen = t >= FREEZE;
  const k = smoother(u / 6.5);
  const cam = mixCam(C(5.8, ROOF_Y + 0.6, EDGE + 5.6, 0.6, ROOF_Y - 0.2, EDGE, 40), C(4.8, ROOF_Y + 0.45, EDGE + 4.5, 0.6, ROOF_Y - 0.15, EDGE, 40), k);
  const dim = smooth(FREEZE, FREEZE + 0.4, t);
  return {
    cam,
    content: (
      <World {...W(ts, cam, { focus: [0, EDGE + 3], shadowAt: [0, ROOF_Y - 0.5, EDGE], shadowSize: 6 })}>
        <Players t={ts} list={roofCrowd(ts)} />
      </World>
    ),
    lens: lens(cam, V(0.8, ROOF_Y, EDGE), 0.02 + 0.03 * dim),
    grade: { vig: 0.5 + 0.2 * dim, sat: 1.12 - 0.3 * dim, exposure: 1 - 0.25 * dim, fade: 1 - 0.0 * (frozen ? 1 : 0) },
    blur: false,
  };
});

export const SHOTS = S.sort((a, b) => a.t0 - b.t0);
export const shotAt = (t: number): { shot: Shot; u: number } => {
  let s = SHOTS[0];
  for (const x of SHOTS) if (x.t0 <= t) s = x;
  return { shot: s, u: Math.max(0, t - s.t0) };
};
export const LAST_T = DURATION;
export const HEIGHT_OF = HEIGHT;
