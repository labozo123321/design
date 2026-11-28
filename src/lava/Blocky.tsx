import React, { useMemo } from "react";
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { faceTexture, Face } from "../lift/faces";
import { canvasTex, flat, hash } from "../lift/toon";
import { Fx } from "../lift/Fx";
import { plastic, glowMat } from "./mats";

/**
 * The blocky avatars of a block-world game: a rounded cube head with a drawn face, a box body and four
 * stiff box limbs that swing from the shoulders and hips. Faces facing +z; 1 unit = 1 m, 2.2 m tall.
 * Everything a player wears or holds hangs off the same rig: hair and hats, shades, a jetpack, rocket
 * boots, a grappling gun, a bucket of water.
 */

export type V3 = [number, number, number];

export const LEG_H = 0.8;
export const LEG_W = 0.38;
export const TORSO_W = 0.8;
export const TORSO_H = 0.8;
export const TORSO_D = 0.42;
export const ARM_W = 0.34;
export const ARM_H = 0.78;
export const HEAD_W = 0.66;
export const HEAD_H = 0.62;
export const HEAD_D = 0.62;
export const HIP_Y = LEG_H;
export const SHOULDER_Y = TORSO_H - 0.09; // above the hips, in the upper body's frame
export const NECK_Y = TORSO_H + 0.02;
export const HEIGHT = HIP_Y + NECK_Y + HEAD_H;

export type Hair = "short" | "spiky" | "ponytail" | "bun" | "afro" | "long" | "mohawk" | "none";
export type Hat = "cap" | "beanie" | "headband" | "crown" | "none";
export type Emblem = "flame" | "bolt" | "star" | "heart" | "drop" | "wave" | "none";

export type Look = {
  skin: string;
  shirt: string;
  sleeves?: string;
  pants: string;
  shoes: string;
  hair?: Hair;
  hairColor?: string;
  hat?: Hat;
  hatColor?: string;
  shades?: boolean;
  emblem?: Emblem;
  emblemColor?: string;
};

/** A limb's pose: swing forward (rad, + = forward/up in front), out to the side (+ = away from the body), twist. */
export type Limb = [number, number, number?];
export type Pose = {
  armL?: Limb;
  armR?: Limb;
  legL?: Limb;
  legR?: Limb;
  /** pitch (+ = down), yaw (+ = to its left), roll */
  head?: V3;
  /** the upper body: lean forward (+), twist (yaw), tilt (roll) */
  lean?: number;
  twist?: number;
  tilt?: number;
  /** the whole body raised (jumps, bobs) */
  bob?: number;
};

export type Gear = {
  jetpack?: boolean;
  /** jetpack thrust 0..1 (flame size); sputter > 0 flickers it out */
  jet?: number;
  sputter?: number;
  boots?: boolean;
  /** rocket boot thrust 0..1 */
  thrust?: number;
  hook?: boolean;
  /** where the grappling rope runs to (world space), if it is out */
  rope?: THREE.Vector3 | null;
  /** the bucket in the right hand: 0 = hanging, 1 = tipped right over (pouring) */
  bucket?: boolean;
  pour?: number;
  /** a power-up held up in the left hand: "bucket" (for the reveal) */
  crate?: boolean;
};

export type BlockyProps = {
  look: Look;
  pos?: V3;
  yaw?: number;
  pose?: Pose;
  face?: Face;
  gear?: Gear;
  scale?: number;
  shadow?: boolean;
  /** 0..1: the spawn-in shimmer (scale pop + glow) */
  spawn?: number;
  /** a sweat drop by the head */
  sweat?: number;
};

// ------------------------------------------------------------------------------------- geometry
const geos = new Map<string, THREE.BufferGeometry>();
const rbox = (w: number, h: number, d: number, r: number, seg = 2) => {
  const k = `rb|${w}|${h}|${d}|${r}|${seg}`;
  let g = geos.get(k);
  if (!g) {
    g = new RoundedBoxGeometry(w, h, d, seg, r);
    geos.set(k, g);
  }
  return g;
};

/** The head: a rounded cube whose front is mapped straight onto the face square; every other side
 * reads one skin-coloured corner of it. */
const headGeo = (() => {
  const g = new RoundedBoxGeometry(HEAD_W, HEAD_H, HEAD_D, 5, 0.13);
  const p = g.attributes.position;
  const n = g.attributes.normal;
  const uv = g.attributes.uv;
  // the face square covers a little less than the head's front, so the features read bigger
  const sx = 1 / (HEAD_W * 0.84);
  const sy = 1 / (HEAD_H * 0.84);
  for (let i = 0; i < p.count; i++) {
    if (n.getZ(i) > 0.35) uv.setXY(i, 0.5 + p.getX(i) * sx, 0.5 + p.getY(i) * sy);
    else uv.setXY(i, 0.012, 0.988);
  }
  uv.needsUpdate = true;
  return g;
})();

const coneGeo = new THREE.ConeGeometry(0.09, 0.26, 4);
const cylGeo = new THREE.CylinderGeometry(1, 1, 1, 20);
const sphereGeo = new THREE.SphereGeometry(1, 20, 14);

// ------------------------------------------------------------------------------------- textures
const emblemTex = (kind: Emblem, color: string) =>
  canvasTex(`emblem|${kind}|${color}`, 256, 256, (g) => {
    g.clearRect(0, 0, 256, 256);
    g.fillStyle = color;
    g.strokeStyle = "rgba(0,0,0,0.25)";
    g.lineWidth = 8;
    g.beginPath();
    if (kind === "bolt") {
      g.moveTo(150, 20);
      g.lineTo(70, 140);
      g.lineTo(125, 140);
      g.lineTo(100, 236);
      g.lineTo(190, 106);
      g.lineTo(135, 106);
      g.closePath();
    } else if (kind === "star") {
      for (let k = 0; k < 10; k++) {
        const a = -Math.PI / 2 + (k * Math.PI) / 5;
        const r = k % 2 ? 46 : 110;
        g.lineTo(128 + Math.cos(a) * r, 134 + Math.sin(a) * r);
      }
      g.closePath();
    } else if (kind === "heart") {
      g.moveTo(128, 220);
      g.bezierCurveTo(20, 140, 40, 40, 128, 90);
      g.bezierCurveTo(216, 40, 236, 140, 128, 220);
    } else if (kind === "drop") {
      g.moveTo(128, 24);
      g.bezierCurveTo(170, 100, 205, 140, 200, 170);
      g.arc(128, 166, 72, 0.05, Math.PI - 0.05);
      g.bezierCurveTo(51, 140, 86, 100, 128, 24);
    } else if (kind === "wave") {
      g.lineWidth = 26;
      g.strokeStyle = color;
      for (const y of [96, 160]) {
        g.moveTo(30, y);
        g.bezierCurveTo(70, y - 40, 100, y + 40, 128, y);
        g.bezierCurveTo(156, y - 40, 186, y + 40, 226, y);
      }
      g.stroke();
      return;
    } else {
      // flame
      g.moveTo(128, 232);
      g.bezierCurveTo(40, 230, 40, 130, 92, 80);
      g.bezierCurveTo(96, 120, 110, 130, 118, 126);
      g.bezierCurveTo(104, 80, 130, 40, 160, 20);
      g.bezierCurveTo(150, 70, 220, 110, 214, 160);
      g.bezierCurveTo(210, 210, 170, 232, 128, 232);
    }
    g.fill();
    g.stroke();
  });

// ------------------------------------------------------------------------------------- the parts
const Box: React.FC<{ g: THREE.BufferGeometry; m: THREE.Material; p?: V3; r?: V3; s?: V3; shadow?: boolean }> = ({ g, m, p, r, s, shadow = true }) => (
  <mesh geometry={g} material={m} position={p} rotation={r} scale={s} castShadow={shadow} receiveShadow />
);

/** Euler for a limb on side (+1 = left, the +x side; -1 = right) from swing/out/twist. */
const limbRot = (l: Limb | undefined, side: 1 | -1): V3 => {
  const [sw, out, tw] = l ?? [0, 0, 0];
  return [-sw, side * (tw ?? 0), side * out];
};

const HairPiece: React.FC<{ look: Look; shadow: boolean }> = ({ look, shadow }) => {
  const hair = look.hair ?? "none";
  const m = plastic(look.hairColor ?? "#3b2a1e", 0.6);
  const W = HEAD_W + 0.05;
  const D = HEAD_D + 0.05;
  const top = HEAD_H / 2;
  const cap = (
    <>
      <Box g={rbox(W, 0.17, D, 0.07)} m={m} p={[0, top - 0.035, -0.0]} shadow={shadow} />
      <Box g={rbox(W, HEAD_H * 0.62, 0.11, 0.05)} m={m} p={[0, top - HEAD_H * 0.31, -HEAD_D / 2 + 0.03]} shadow={shadow} />
      <Box g={rbox(0.09, HEAD_H * 0.42, D * 0.92, 0.04)} m={m} p={[W / 2 - 0.04, top - HEAD_H * 0.21, -0.02]} shadow={shadow} />
      <Box g={rbox(0.09, HEAD_H * 0.42, D * 0.92, 0.04)} m={m} p={[-W / 2 + 0.04, top - HEAD_H * 0.21, -0.02]} shadow={shadow} />
      <Box g={rbox(W * 0.98, 0.1, 0.12, 0.04)} m={m} p={[0, top - 0.09, D / 2 - 0.05]} r={[0.25, 0, 0]} shadow={shadow} />
    </>
  );
  if (hair === "none") return null;
  if (hair === "afro")
    return <Box g={rbox(HEAD_W + 0.3, 0.5, HEAD_D + 0.28, 0.2, 3)} m={m} p={[0, top + 0.04, -0.06]} shadow={shadow} />;
  if (hair === "spiky")
    return (
      <>
        {cap}
        {[
          [0, 0.0, 0.18, 0],
          [-0.2, 0.0, 0.12, 0.3],
          [0.2, 0.0, 0.12, -0.3],
          [-0.12, -0.02, -0.08, 0.2],
          [0.12, -0.02, -0.08, -0.2],
          [0, -0.03, -0.2, 0],
        ].map(([x, y, z, rz], i) => (
          <mesh key={i} geometry={coneGeo} material={m} position={[x, top + 0.12 + y, z]} rotation={[z * 1.6, Math.PI / 4, rz]} castShadow={shadow} />
        ))}
      </>
    );
  if (hair === "ponytail")
    return (
      <>
        {cap}
        <Box g={rbox(0.2, 0.2, 0.2, 0.08)} m={m} p={[0, top - 0.05, -D / 2 - 0.06]} shadow={shadow} />
        <Box g={rbox(0.17, 0.5, 0.17, 0.07)} m={m} p={[0, top - 0.32, -D / 2 - 0.12]} r={[-0.25, 0, 0]} shadow={shadow} />
      </>
    );
  if (hair === "bun")
    return (
      <>
        {cap}
        <Box g={rbox(0.3, 0.24, 0.3, 0.11)} m={m} p={[0, top + 0.14, -0.06]} shadow={shadow} />
      </>
    );
  if (hair === "long")
    return (
      <>
        {cap}
        <Box g={rbox(0.12, HEAD_H * 0.95, D * 0.7, 0.05)} m={m} p={[W / 2 - 0.02, top - HEAD_H * 0.48, -0.08]} shadow={shadow} />
        <Box g={rbox(0.12, HEAD_H * 0.95, D * 0.7, 0.05)} m={m} p={[-W / 2 + 0.02, top - HEAD_H * 0.48, -0.08]} shadow={shadow} />
        <Box g={rbox(W, HEAD_H * 1.0, 0.12, 0.05)} m={m} p={[0, top - HEAD_H * 0.5, -D / 2 + 0.02]} shadow={shadow} />
      </>
    );
  if (hair === "mohawk")
    return (
      <>
        <Box g={rbox(0.14, 0.26, D * 0.9, 0.05)} m={m} p={[0, top + 0.1, -0.02]} shadow={shadow} />
      </>
    );
  return cap;
};

const HatPiece: React.FC<{ look: Look; shadow: boolean }> = ({ look, shadow }) => {
  const hat = look.hat ?? "none";
  const m = plastic(look.hatColor ?? "#d33b3b", 0.5);
  const top = HEAD_H / 2;
  if (hat === "cap")
    return (
      <>
        <Box g={rbox(HEAD_W + 0.06, 0.22, HEAD_D + 0.06, 0.09)} m={m} p={[0, top + 0.03, 0]} shadow={shadow} />
        <Box g={rbox(HEAD_W * 0.9, 0.04, 0.3, 0.02)} m={m} p={[0, top - 0.04, HEAD_D / 2 + 0.12]} r={[0.08, 0, 0]} shadow={shadow} />
      </>
    );
  if (hat === "beanie")
    return (
      <>
        <Box g={rbox(HEAD_W + 0.07, 0.3, HEAD_D + 0.07, 0.12, 3)} m={m} p={[0, top + 0.02, 0]} shadow={shadow} />
        <mesh geometry={sphereGeo} material={plastic("#ffffff", 0.7)} position={[0, top + 0.22, 0]} scale={0.08} castShadow={shadow} />
      </>
    );
  if (hat === "headband")
    return (
      <>
        <Box g={rbox(HEAD_W + 0.035, 0.09, HEAD_D + 0.035, 0.04)} m={m} p={[0, top - 0.12, 0]} shadow={shadow} />
        <Box g={rbox(0.06, 0.26, 0.05, 0.02)} m={m} p={[0.06, top - 0.24, -HEAD_D / 2 - 0.04]} r={[-0.4, 0, 0.3]} shadow={shadow} />
        <Box g={rbox(0.06, 0.22, 0.05, 0.02)} m={m} p={[-0.05, top - 0.23, -HEAD_D / 2 - 0.05]} r={[-0.5, 0, -0.25]} shadow={shadow} />
      </>
    );
  if (hat === "crown")
    return (
      <>
        <mesh geometry={cylGeo} material={plastic("#ffcf33", 0.3, 0.6)} position={[0, top + 0.06, 0]} scale={[0.24, 0.12, 0.24]} castShadow={shadow} />
        {Array.from({ length: 5 }, (_, i) => {
          const a = (i / 5) * Math.PI * 2;
          return <mesh key={i} geometry={coneGeo} material={plastic("#ffcf33", 0.3, 0.6)} position={[Math.sin(a) * 0.2, top + 0.17, Math.cos(a) * 0.2]} scale={[0.6, 0.6, 0.6]} castShadow={shadow} />;
        })}
      </>
    );
  return null;
};

// ------------------------------------------------------------------------------------- gear
/** A jet flame: a bright core and a soft outer cone, pointing down (-y) from the origin. */
export const Flame: React.FC<{ len: number; r: number; t: number; seed?: number }> = ({ len, r, t, seed = 0 }) => {
  if (len <= 0.01) return null;
  const fl = 1 + 0.12 * Math.sin(t * 61 + seed) + 0.08 * Math.sin(t * 37 + seed * 2);
  const L = len * fl;
  return (
    <Fx>
      <mesh position={[0, -L * 0.5, 0]} rotation={[Math.PI, 0, 0]} material={glowMat("#ff8a2a", 2.2, 0.75)}>
        <coneGeometry args={[r, L, 14, 1, true]} />
      </mesh>
      <mesh position={[0, -L * 0.32, 0]} rotation={[Math.PI, 0, 0]} material={glowMat("#fff1b0", 3.5, 0.95)}>
        <coneGeometry args={[r * 0.5, L * 0.62, 12, 1, true]} />
      </mesh>
      <mesh position={[0, 0, 0]} material={glowMat("#ffd27a", 3.0, 0.9)} scale={r * 0.95}>
        <sphereGeometry args={[1, 12, 8]} />
      </mesh>
    </Fx>
  );
};

const Jetpack: React.FC<{ jet: number; sputter: number; t: number; shadow: boolean }> = ({ jet, sputter, t, shadow }) => {
  const metal = plastic("#c9ced8", 0.28, 0.65);
  const dark = plastic("#2b2f39", 0.4);
  const flick = sputter > 0 ? (Math.sin(t * 47) > 0.2 - sputter ? 0 : 1) * (1 - sputter) : 1;
  const len = 0.9 * jet * flick;
  return (
    <group position={[0, TORSO_H * 0.55, -TORSO_D / 2 - 0.13]}>
      <Box g={rbox(0.5, 0.42, 0.12, 0.04)} m={dark} p={[0, 0.05, 0.04]} shadow={shadow} />
      {[-1, 1].map((s) => (
        <group key={s} position={[s * 0.17, 0, -0.06]}>
          <mesh geometry={cylGeo} material={metal} scale={[0.12, 0.62, 0.12]} castShadow={shadow} />
          <mesh geometry={sphereGeo} material={metal} position={[0, 0.31, 0]} scale={[0.12, 0.08, 0.12]} castShadow={shadow} />
          <mesh geometry={cylGeo} material={dark} position={[0, -0.36, 0]} scale={[0.08, 0.1, 0.08]} />
          <group position={[0, -0.41, 0]}>
            <Flame len={len} r={0.08} t={t} seed={s * 3} />
          </group>
        </group>
      ))}
      <mesh position={[0, 0.2, 0.02]} material={glowMat("#ff4b3a", 1.6 + jet, 1)}>
        <boxGeometry args={[0.12, 0.05, 0.02]} />
      </mesh>
    </group>
  );
};

/** The bucket, hanging from the hand (its rim up), or tipped to pour (it tips toward +z, away from the holder). */
export const Bucket: React.FC<{ pour?: number; shadow?: boolean; t?: number }> = ({ pour = 0, shadow = true }) => {
  const body = plastic("#2f7de1", 0.35);
  const rim = plastic("#1f5fb3", 0.35);
  const water = useMemo(() => {
    const m = new THREE.MeshStandardMaterial({ color: "#7fd4ff", roughness: 0.08, metalness: 0.1, emissive: new THREE.Color("#2a9fe0"), emissiveIntensity: 0.25, transparent: true, opacity: 0.92 });
    return m;
  }, []);
  const tip = pour * 2.0;
  return (
    <group rotation={[tip, 0, 0]}>
      {/* handle up to the hand at the origin */}
      <mesh position={[0, -0.12, 0]} rotation={[0, Math.PI / 2, 0]} material={plastic("#d9dde6", 0.3, 0.5)}>
        <torusGeometry args={[0.2, 0.014, 8, 24, Math.PI]} />
      </mesh>
      <group position={[0, -0.36, 0]}>
        <mesh material={body} castShadow={shadow}>
          <cylinderGeometry args={[0.21, 0.16, 0.36, 24, 1, true]} />
        </mesh>
        <mesh material={body} position={[0, -0.18, 0]} rotation={[Math.PI / 2, 0, 0]}>
          <circleGeometry args={[0.16, 24]} />
        </mesh>
        <mesh material={rim} position={[0, 0.18, 0]} rotation={[Math.PI / 2, 0, 0]}>
          <torusGeometry args={[0.21, 0.02, 8, 28]} />
        </mesh>
        {/* the inside, then the water (level with the world while it isn't pouring) */}
        <mesh material={plastic("#245fb0", 0.5)} position={[0, 0, 0]}>
          <cylinderGeometry args={[0.2, 0.15, 0.35, 24, 1, true, 0, Math.PI * 2]} />
        </mesh>
        {pour < 0.6 ? (
          <mesh material={water} position={[0, 0.1 - pour * 0.15, 0]} rotation={[-Math.PI / 2 - tip, 0, 0]}>
            <circleGeometry args={[0.195, 24]} />
          </mesh>
        ) : null}
      </group>
    </group>
  );
};

const GrappleGun: React.FC<{ shadow: boolean }> = ({ shadow }) => (
  <group rotation={[Math.PI / 2, 0, 0]}>
    <Box g={rbox(0.12, 0.34, 0.14, 0.03)} m={plastic("#3a3f4c", 0.35)} p={[0, 0.12, 0]} shadow={shadow} />
    <Box g={rbox(0.06, 0.16, 0.06, 0.02)} m={plastic("#ffb21f", 0.3)} p={[0, 0.34, 0]} shadow={shadow} />
    <mesh position={[0, 0.44, 0]} material={plastic("#cfd5df", 0.25, 0.7)}>
      <coneGeometry args={[0.06, 0.1, 4]} />
    </mesh>
  </group>
);

// ------------------------------------------------------------------------------------- the avatar
export const Blocky: React.FC<BlockyProps & { t?: number }> = ({ look, pos = [0, 0, 0], yaw = 0, pose = {}, face = {}, gear = {}, scale = 1, shadow = true, spawn = 1, sweat = 0, t = 0 }) => {
  const skin = plastic(look.skin, 0.55);
  const shirt = plastic(look.shirt, 0.5);
  const sleeves = plastic(look.sleeves ?? look.shirt, 0.5);
  const pants = plastic(look.pants, 0.55);
  const shoes = plastic(look.shoes, 0.4);
  const faceMat = useMemo(() => new THREE.MeshStandardMaterial({ roughness: 0.55 }), []);
  faceMat.map = faceTexture({ skin: look.skin, shades: look.shades, ...face });
  faceMat.color.set("#ffffff");
  // spawning in: pop up from nothing with a little overshoot
  const s = scale * (spawn >= 1 ? 1 : Math.max(0.001, Math.min(1, spawn * 1.5) * (1 + 0.18 * Math.sin(Math.min(1, spawn) * Math.PI))));
  const bob = pose.bob ?? 0;
  const boots = gear.boots;
  const thrust = gear.thrust ?? 0;
  const armR = limbRot(pose.armR, -1);
  const armL = limbRot(pose.armL, 1);
  const legR = limbRot(pose.legR, -1);
  const legL = limbRot(pose.legL, 1);
  const shoeH = 0.14;
  const leg = (side: 1 | -1, r: V3) => (
    <group position={[side * 0.2, HIP_Y, 0]} rotation={r}>
      <Box g={rbox(LEG_W, LEG_H - shoeH, LEG_W, 0.05)} m={pants} p={[0, -(LEG_H - shoeH) / 2, 0]} shadow={shadow} />
      {boots ? (
        <group position={[0, -LEG_H + 0.12, 0.02]}>
          <Box g={rbox(LEG_W + 0.06, 0.28, LEG_W + 0.14, 0.05)} m={plastic("#e8eaf0", 0.3, 0.3)} p={[0, 0.0, 0.02]} shadow={shadow} />
          <Box g={rbox(LEG_W + 0.08, 0.07, LEG_W + 0.16, 0.03)} m={plastic("#57ff6a", 0.35)} p={[0, 0.06, 0.02]} shadow={false} />
          <mesh geometry={cylGeo} material={plastic("#3a3f4c", 0.35)} position={[0, -0.16, -0.06]} scale={[0.09, 0.08, 0.09]} />
          <group position={[0, -0.2, -0.06]}>
            <Flame len={0.7 * thrust} r={0.09} t={t} seed={side * 5} />
          </group>
        </group>
      ) : (
        <Box g={rbox(LEG_W + 0.02, shoeH, LEG_W + 0.1, 0.04)} m={shoes} p={[0, -LEG_H + shoeH / 2, 0.04]} shadow={shadow} />
      )}
    </group>
  );
  const arm = (side: 1 | -1, r: V3, child?: React.ReactNode) => (
    <group position={[side * (TORSO_W / 2 + ARM_W / 2 + 0.01), SHOULDER_Y, 0]} rotation={r}>
      <Box g={rbox(ARM_W, ARM_H - 0.17, ARM_W, 0.05)} m={sleeves} p={[0, 0.09 - (ARM_H - 0.17) / 2, 0]} shadow={shadow} />
      <Box g={rbox(ARM_W - 0.04, 0.2, ARM_W - 0.04, 0.06)} m={skin} p={[0, 0.09 - ARM_H + 0.1, 0]} shadow={shadow} />
      <group position={[0, 0.09 - ARM_H + 0.04, 0]}>{child}</group>
    </group>
  );
  // the bucket hangs plumb from the hand: undo the arm's swing (and the body's lean), then tip it to pour
  const hangX = -(armR[0] ?? 0) - (pose.lean ?? 0);
  const rightHand = gear.bucket ? (
    <group rotation={[hangX, 0, -(armR[2] ?? 0)]}>
      <Bucket pour={gear.pour ?? 0} shadow={shadow} />
    </group>
  ) : gear.hook ? (
    <GrappleGun shadow={shadow} />
  ) : null;
  return (
    <group position={pos} rotation={[0, yaw, 0]} scale={s}>
      <group position={[0, bob, 0]}>
        {leg(-1, legR)}
        {leg(1, legL)}
        <group position={[0, HIP_Y, 0]} rotation={new THREE.Euler(pose.lean ?? 0, pose.twist ?? 0, pose.tilt ?? 0, "YXZ")}>
          <Box g={rbox(TORSO_W, TORSO_H, TORSO_D, 0.07)} m={shirt} p={[0, TORSO_H / 2, 0]} shadow={shadow} />
          {look.emblem && look.emblem !== "none" ? (
            <mesh position={[0, TORSO_H * 0.56, TORSO_D / 2 + 0.004]} material={flat("#ffffff", 1, { map: emblemTex(look.emblem, look.emblemColor ?? "#ffd23f"), opacity: 0.999 })}>
              <planeGeometry args={[0.34, 0.34]} />
            </mesh>
          ) : null}
          {arm(-1, armR, rightHand)}
          {arm(1, armL)}
          {gear.jetpack ? <Jetpack jet={gear.jet ?? 0} sputter={gear.sputter ?? 0} t={t} shadow={shadow} /> : null}
          <group position={[0, NECK_Y, 0]} rotation={new THREE.Euler(pose.head?.[0] ?? 0, pose.head?.[1] ?? 0, pose.head?.[2] ?? 0, "YXZ")}>
            <group position={[0, HEAD_H / 2, 0]}>
              <mesh geometry={headGeo} material={faceMat} castShadow={shadow} receiveShadow />
              <HairPiece look={look} shadow={shadow} />
              <HatPiece look={look} shadow={shadow} />
              {sweat > 0.01 ? (
                <mesh position={[HEAD_W / 2 + 0.06, 0.16, 0.12]} scale={[0.07 * sweat, 0.1 * sweat, 0.05 * sweat]} material={plastic("#7fd0ff", 0.1, 0.0, 0.4)}>
                  <sphereGeometry args={[1, 14, 10]} />
                </mesh>
              ) : null}
            </group>
          </group>
        </group>
      </group>
      {spawn < 1 ? <SpawnGlow k={spawn} /> : null}
    </group>
  );
};

/** The shimmer a player spawns in with: a ring on the ground and a column of light. */
const SpawnGlow: React.FC<{ k: number }> = ({ k }) => {
  const a = Math.sin(Math.min(1, k) * Math.PI);
  return (
    <Fx>
      <mesh position={[0, HEIGHT * 0.55, 0]} material={glowMat("#9ff3ff", 1.1, 0.22 * a, true)}>
        <cylinderGeometry args={[0.75, 0.75, HEIGHT * 1.2, 24, 1, true]} />
      </mesh>
      <mesh position={[0, 0.03, 0]} rotation={[-Math.PI / 2, 0, 0]} material={glowMat("#bff8ff", 1.5, 0.7 * a, true)} scale={0.7 + 0.5 * k}>
        <ringGeometry args={[0.8, 1.0, 40]} />
      </mesh>
    </Fx>
  );
};

// ------------------------------------------------------------------------------------- poses
const sn = Math.sin;
export const POSE = {
  stand: (t = 0, seed = 0): Pose => ({ armL: [0.03 * sn(t * 1.7 + seed), 0.06], armR: [0.03 * sn(t * 1.7 + seed + 1), 0.06], bob: 0.005 * sn(t * 2.2 + seed) }),
  run: (ph: number, amt = 1): Pose => ({
    legL: [0.95 * amt * sn(ph), 0.02],
    legR: [-0.95 * amt * sn(ph), 0.02],
    armL: [-1.0 * amt * sn(ph), 0.1],
    armR: [1.0 * amt * sn(ph), 0.1],
    lean: 0.22 * amt,
    bob: 0.07 * amt * Math.abs(sn(ph)),
  }),
  walk: (ph: number): Pose => ({ legL: [0.5 * sn(ph), 0], legR: [-0.5 * sn(ph), 0], armL: [-0.5 * sn(ph), 0.06], armR: [0.5 * sn(ph), 0.06], bob: 0.03 * Math.abs(sn(ph)) }),
  jump: (k = 1): Pose => ({ legL: [0.7 * k, 0.05], legR: [0.2 * k, 0.05], armL: [0.4 * k, 1.9 * k], armR: [0.4 * k, 1.9 * k], lean: 0.1 * k }),
  flail: (t: number, seed = 0): Pose => ({
    armL: [0.4 * sn(t * 11 + seed), 2.4 + 0.45 * sn(t * 14 + seed)],
    armR: [0.4 * sn(t * 12 + seed + 1), 2.4 + 0.45 * sn(t * 15 + seed + 2)],
    legL: [0.6 * sn(t * 12 + seed), 0.15],
    legR: [-0.6 * sn(t * 12 + seed), 0.15],
    head: [-0.15, 0, 0.1 * sn(t * 9)],
  }),
  laugh: (t: number, seed = 0): Pose => {
    const b = Math.abs(sn(t * 12 + seed));
    return { armL: [0.55, -0.25], armR: [0.55, -0.25], lean: -0.1 + 0.18 * b, head: [-0.32 + 0.12 * b, 0, 0], bob: 0.05 * b };
  },
  point: (t: number, seed = 0): Pose => {
    const b = Math.abs(sn(t * 12 + seed));
    return { armR: [1.45, 0.05], armL: [0.55, -0.25], lean: 0.05 * b, head: [-0.1 + 0.08 * b, 0, 0], bob: 0.04 * b };
  },
  cheer: (t: number, seed = 0): Pose => ({
    armL: [0.15, 2.65 + 0.2 * sn(t * 9 + seed)],
    armR: [0.15, 2.65 + 0.2 * sn(t * 9 + seed + 1.6)],
    bob: 0.12 * Math.abs(sn(t * 7 + seed)),
    head: [-0.15, 0, 0],
  }),
  push: (k = 1): Pose => ({ armL: [1.45 * k, -0.05], armR: [1.45 * k, -0.05], lean: 0.28 * k, legL: [0.35 * k, 0], legR: [-0.35 * k, 0] }),
  scream: (t: number, seed = 0): Pose => ({
    armL: [0.2 * sn(t * 17 + seed), 2.7 + 0.25 * sn(t * 19 + seed)],
    armR: [0.2 * sn(t * 16 + seed), 2.7 + 0.25 * sn(t * 18 + seed + 1)],
    bob: 0.06 * Math.abs(sn(t * 15 + seed)),
    head: [-0.2, 0.15 * sn(t * 8 + seed), 0],
  }),
  /** hanging from a ledge by the left hand (the ledge above and in front) */
  hang: (t: number): Pose => ({ armL: [Math.PI - 0.1, 0.15], armR: [0.5 + 0.5 * sn(t * 7), 0.5 + 0.3 * sn(t * 9)], legL: [0.3 * sn(t * 6), 0.1], legR: [-0.3 * sn(t * 6), 0.1], head: [-0.35, 0, 0] }),
  /** sitting on the floor, arms folded across */
  sulk: (): Pose => ({ legL: [1.45, 0.12], legR: [1.45, 0.12], armL: [0.75, -0.55], armR: [0.85, -0.6], bob: -0.68, lean: -0.05, head: [0.08, 0, 0] }),
  hold: (t = 0): Pose => ({ armR: [0.6, 0.05], armL: [0.03 * sn(t * 1.7), 0.06] }),
  /** climbing a ladder (facing it): hands and feet take turns */
  climb: (ph: number): Pose => ({ armL: [2.7 + 0.35 * sn(ph), 0.08], armR: [2.7 - 0.35 * sn(ph), 0.08], legL: [0.55 + 0.45 * sn(ph), 0.04], legR: [0.55 - 0.45 * sn(ph), 0.04], head: [-0.3, 0, 0] }),
  /** tense: shoulders up, arms in, a little shake */
  tense: (t: number, seed = 0): Pose => ({ armL: [0.25 + 0.03 * sn(t * 21 + seed), -0.08], armR: [0.25 + 0.03 * sn(t * 23 + seed), -0.08], bob: 0.012 * sn(t * 19 + seed), head: [0.1, 0.25 * sn(t * 0.9 + seed), 0] }),
};

export const mixPose = (a: Pose, b: Pose, k: number): Pose => {
  const L = (x?: Limb, y?: Limb): Limb => [(x?.[0] ?? 0) * (1 - k) + (y?.[0] ?? 0) * k, (x?.[1] ?? 0) * (1 - k) + (y?.[1] ?? 0) * k, (x?.[2] ?? 0) * (1 - k) + (y?.[2] ?? 0) * k];
  const n = (x?: number, y?: number) => (x ?? 0) * (1 - k) + (y ?? 0) * k;
  return {
    armL: L(a.armL, b.armL),
    armR: L(a.armR, b.armR),
    legL: L(a.legL, b.legL),
    legR: L(a.legR, b.legR),
    head: [n(a.head?.[0], b.head?.[0]), n(a.head?.[1], b.head?.[1]), n(a.head?.[2], b.head?.[2])],
    lean: n(a.lean, b.lean),
    twist: n(a.twist, b.twist),
    tilt: n(a.tilt, b.tilt),
    bob: n(a.bob, b.bob),
  };
};

// ------------------------------------------------------------------------------------- the cast
export const CAST: Record<string, Look> = {
  // you: the default look, nothing bought
  you: { skin: "#f2c9a5", shirt: "#f4f5f7", pants: "#3b66c4", shoes: "#2a2d36", hair: "short", hairColor: "#2d2420" },
  jet: { skin: "#e8b48f", shirt: "#e23b3b", sleeves: "#c42f2f", pants: "#22252e", shoes: "#f4f5f7", hair: "spiky", hairColor: "#ffd54a", shades: true, emblem: "flame", emblemColor: "#ffd23f" },
  boots: { skin: "#8d5a3b", shirt: "#8b4dff", pants: "#20c46a", shoes: "#f4f5f7", hair: "ponytail", hairColor: "#ff5fae", emblem: "bolt", emblemColor: "#c8ff3f" },
  hook: { skin: "#f2d0b0", shirt: "#23252d", pants: "#23252d", shoes: "#3a3f4c", hair: "short", hairColor: "#111216", hat: "headband", hatColor: "#e23b3b", emblem: "star", emblemColor: "#e23b3b" },
};
const SHIRTS = ["#ff8a2a", "#2fb3ff", "#ffd23f", "#ff5fae", "#4cd964", "#a066ff", "#ffffff", "#ff4b4b", "#1ec9b5", "#ffb3c7", "#7a8bff", "#f2f2f2", "#ffcc00", "#34c4ff", "#ff7aa8", "#57d17a"];
const PANTS = ["#2c3e66", "#3b3f4a", "#6b4a2f", "#22252e", "#4a4f5c", "#1f5fb3", "#5b3b8c", "#2e6b46"];
const SKINS = ["#f2c9a5", "#e8b48f", "#c98c63", "#8d5a3b", "#f6dcc4", "#6b4430", "#ffd9b8"];
const HAIRS: Hair[] = ["short", "spiky", "ponytail", "bun", "afro", "long", "mohawk", "short", "long", "short"];
const HAIRC = ["#2d2420", "#111216", "#7a4a26", "#ffd54a", "#c9473b", "#ff5fae", "#4aa8ff", "#e8e8e8", "#3b2a1e", "#8b4dff"];
const HATS: Hat[] = ["none", "cap", "none", "beanie", "none", "none", "crown", "none", "cap", "none"];
const EMB: Emblem[] = ["star", "none", "heart", "bolt", "none", "wave", "none", "star", "none", "flame"];
/** The rest of the server: sixteen players, all different. */
export const crowdLook = (i: number): Look => ({
  skin: SKINS[(i * 3 + 1) % SKINS.length],
  shirt: SHIRTS[i % SHIRTS.length],
  pants: PANTS[(i * 5 + 2) % PANTS.length],
  shoes: ["#2a2d36", "#f4f5f7", "#e23b3b", "#2a2d36"][i % 4],
  hair: HAIRS[(i * 7 + 3) % HAIRS.length],
  hairColor: HAIRC[(i * 3 + 2) % HAIRC.length],
  hat: HATS[(i * 3) % HATS.length],
  hatColor: ["#e23b3b", "#2f7de1", "#ffcf33", "#4cd964"][i % 4],
  emblem: EMB[(i * 7) % EMB.length],
  emblemColor: ["#ffffff", "#ffd23f", "#2a2d36", "#ff5fae"][(i + 1) % 4],
  shades: hash(i * 9.1) > 0.8,
});

/** Where a player's hand is in the world (side +1 = left, -1 = right), for ropes, grips and cameras. */
export const handPos = (pos: V3, yaw: number, pose: Pose, side: 1 | -1, scale = 1): THREE.Vector3 => {
  const limb = limbRot(side === 1 ? pose.armL : pose.armR, side);
  const m = new THREE.Matrix4();
  const root = new THREE.Matrix4().compose(new THREE.Vector3(...pos), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, yaw, 0)), new THREE.Vector3(scale, scale, scale));
  const bob = new THREE.Matrix4().makeTranslation(0, pose.bob ?? 0, 0);
  const hip = new THREE.Matrix4().compose(new THREE.Vector3(0, HIP_Y, 0), new THREE.Quaternion().setFromEuler(new THREE.Euler(pose.lean ?? 0, pose.twist ?? 0, pose.tilt ?? 0, "YXZ")), new THREE.Vector3(1, 1, 1));
  const sh = new THREE.Matrix4().compose(new THREE.Vector3(side * (TORSO_W / 2 + ARM_W / 2 + 0.01), SHOULDER_Y, 0), new THREE.Quaternion().setFromEuler(new THREE.Euler(limb[0], limb[1], limb[2])), new THREE.Vector3(1, 1, 1));
  m.multiply(root).multiply(bob).multiply(hip).multiply(sh);
  return new THREE.Vector3(0, 0.09 - ARM_H + 0.04, 0).applyMatrix4(m);
};
/** Where a player's head centre is in the world. */
export const headPos = (pos: V3, yaw: number, pose: Pose, scale = 1): THREE.Vector3 => {
  const m = new THREE.Matrix4();
  const root = new THREE.Matrix4().compose(new THREE.Vector3(...pos), new THREE.Quaternion().setFromEuler(new THREE.Euler(0, yaw, 0)), new THREE.Vector3(scale, scale, scale));
  const bob = new THREE.Matrix4().makeTranslation(0, pose.bob ?? 0, 0);
  const hip = new THREE.Matrix4().compose(new THREE.Vector3(0, HIP_Y, 0), new THREE.Quaternion().setFromEuler(new THREE.Euler(pose.lean ?? 0, pose.twist ?? 0, pose.tilt ?? 0, "YXZ")), new THREE.Vector3(1, 1, 1));
  m.multiply(root).multiply(bob).multiply(hip);
  return new THREE.Vector3(0, NECK_Y + HEAD_H / 2, 0).applyMatrix4(m);
};
