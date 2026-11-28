import React from "react";
import * as THREE from "three";
import { canvasTex, hash } from "../../lift/toon";
import { Fx } from "../../lift/Fx";
import { plastic, glowMat } from "../mats";

/** Effects: smoke and steam puffs, a lava splash, the power-up crates, a rope, falling debris. */

const puffTex = () =>
  canvasTex("fx-puff", 128, 128, (g) => {
    const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    gr.addColorStop(0, "rgba(255,255,255,1)");
    gr.addColorStop(0.5, "rgba(255,255,255,0.7)");
    gr.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = gr;
    g.fillRect(0, 0, 128, 128);
    // a little lumpiness
    for (let i = 0; i < 7; i++) {
      const a = (i / 7) * Math.PI * 2;
      const r2 = g.createRadialGradient(64 + Math.cos(a) * 26, 64 + Math.sin(a) * 26, 0, 64 + Math.cos(a) * 26, 64 + Math.sin(a) * 26, 30);
      r2.addColorStop(0, "rgba(255,255,255,0.35)");
      r2.addColorStop(1, "rgba(255,255,255,0)");
      g.fillStyle = r2;
      g.fillRect(0, 0, 128, 128);
    }
  });

export type Puff = { p: [number, number, number]; s: number; o: number; c: string };

const spriteMats = new Map<string, THREE.SpriteMaterial>();
const spriteMat = (c: string, o: number) => {
  const q = Math.round(Math.max(0, Math.min(1, o)) * 30) / 30;
  const k = `${c}|${q}`;
  let m = spriteMats.get(k);
  if (!m) {
    m = new THREE.SpriteMaterial({ map: puffTex(), color: c, transparent: true, opacity: q, depthWrite: false });
    spriteMats.set(k, m);
  }
  return m;
};

export const Puffs: React.FC<{ puffs: Puff[] }> = ({ puffs }) => (
  <Fx>
    {puffs.map((p, i) => (p.o > 0.01 ? <sprite key={i} position={p.p} scale={[p.s, p.s, 1]} material={spriteMat(p.c, p.o)} /> : null))}
  </Fx>
);

/** A burst of smoke: k 0..1 from the moment it starts. */
export const smokeBurst = (c: [number, number, number], k: number, n = 14, seed = 0, size = 1, color = "#5a5250", rise = 3): Puff[] => {
  if (k <= 0 || k >= 1) return [];
  const out: Puff[] = [];
  for (let i = 0; i < n; i++) {
    const a = hash(seed + i * 1.7) * Math.PI * 2;
    const sp = (0.6 + hash(seed + i * 2.9)) * size;
    const e = 1 - Math.pow(1 - k, 2.2);
    out.push({
      p: [c[0] + Math.cos(a) * sp * e * 1.6, c[1] + e * rise * (0.5 + hash(seed + i * 4.1)) + 0.2, c[2] + Math.sin(a) * sp * e * 1.6],
      s: size * (0.8 + 1.8 * e) * (0.7 + 0.6 * hash(seed + i * 3.3)),
      o: 0.9 * Math.sin(Math.min(1, k * 6) * Math.PI * 0.5) * (1 - k),
      c: color,
    });
  }
  return out;
};

/** Lava thrown up where something falls in: blobs on arcs, a bright flash and a ring. */
export const LavaSplash: React.FC<{ pos: [number, number, number]; k: number; size?: number; seed?: number }> = ({ pos, k, size = 1, seed = 0 }) => {
  if (k <= 0 || k >= 1) return null;
  const tt = k * 1.2;
  return (
    <Fx>
      <group position={pos}>
        {Array.from({ length: 22 }, (_, i) => {
          const a = hash(seed + i * 2.3) * Math.PI * 2;
          const v = (2 + hash(seed + i * 5.1) * 4) * size;
          const up = (5 + hash(seed + i * 1.1) * 6) * size;
          const y = up * tt - 9.8 * tt * tt;
          if (y < -0.2) return null;
          return (
            <mesh key={i} position={[Math.cos(a) * v * tt, y, Math.sin(a) * v * tt]} scale={0.16 * size * (1 - k * 0.4)} material={glowMat(i % 3 ? "#ff7a22" : "#ffd27a", 2.6)}>
              <sphereGeometry args={[1, 10, 8]} />
            </mesh>
          );
        })}
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.05, 0]} scale={size * (0.6 + 4 * k)} material={glowMat("#ffb35a", 2.4, (1 - k) * 0.9, true)}>
          <ringGeometry args={[0.7, 1.0, 40]} />
        </mesh>
        <mesh position={[0, 0.4, 0]} scale={size * (0.4 + 1.4 * k)} material={glowMat("#ffcf7a", 1.3, Math.max(0, 0.45 - k * 1.2), true)}>
          <sphereGeometry args={[1, 16, 12]} />
        </mesh>
        <pointLight position={[0, 1.2, 0]} color="#ff7a2a" intensity={40 * (1 - k)} distance={14} decay={1.6} />
      </group>
    </Fx>
  );
};

/** A power-up crate: glowing edges, a lid that flips back as it opens, light pouring out. */
export const Crate: React.FC<{ pos: [number, number, number]; yaw?: number; open?: number; color?: string; t: number }> = ({ pos, yaw = 0, open = 0, color = "#ffcf33", t }) => {
  const s = 0.9;
  const lid = Math.min(1, open * 1.4) * 1.9;
  const bob = open > 0 ? 0 : 0.06 * Math.sin(t * 3 + pos[0]);
  return (
    <group position={[pos[0], pos[1] + bob, pos[2]]} rotation={[0, yaw, 0]}>
      <mesh material={plastic("#2a2f3a", 0.35, 0.3)} position={[0, s * 0.4, 0]} castShadow>
        <boxGeometry args={[s, s * 0.8, s]} />
      </mesh>
      {[-1, 1].map((x) =>
        [-1, 1].map((z) => (
          <mesh key={`${x}${z}`} material={glowMat(color, 2.0)} position={[x * s * 0.5, s * 0.4, z * s * 0.5]}>
            <boxGeometry args={[0.06, s * 0.82, 0.06]} />
          </mesh>
        )),
      )}
      <group position={[0, s * 0.8, -s / 2]} rotation={[-lid, 0, 0]}>
        <mesh material={plastic("#353b48", 0.35, 0.3)} position={[0, 0.04, s / 2]} castShadow>
          <boxGeometry args={[s + 0.04, 0.08, s + 0.04]} />
        </mesh>
        <mesh material={glowMat(color, 2.2)} position={[0, 0.09, s / 2]}>
          <boxGeometry args={[s * 0.3, 0.02, s * 0.3]} />
        </mesh>
      </group>
      {open > 0 ? (
        <Fx>
          <mesh position={[0, s * 0.8 + 0.9, 0]} material={glowMat(color, 1.6, 0.35 * Math.sin(Math.min(1, open) * Math.PI), true)}>
            <cylinderGeometry args={[0.55, 0.35, 1.8, 20, 1, true]} />
          </mesh>
        </Fx>
      ) : null}
    </group>
  );
};

/** A straight rope between two points. */
export const Rope: React.FC<{ from: THREE.Vector3; to: THREE.Vector3; r?: number }> = ({ from, to, r = 0.025 }) => {
  const mid = from.clone().add(to).multiplyScalar(0.5);
  const len = from.distanceTo(to);
  const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), to.clone().sub(from).normalize());
  return (
    <mesh position={mid} quaternion={q} material={plastic("#e8dcc0", 0.6)}>
      <cylinderGeometry args={[r, r, len, 6]} />
    </mesh>
  );
};

/** Bits of stone breaking off a wall and falling (k 0..1 over their fall). */
export const Debris: React.FC<{ origin: [number, number, number]; k: number; n?: number; seed?: number; out?: [number, number]; size?: number }> = ({ origin, k, n = 10, seed = 0, out = [0, 1], size = 1 }) => {
  if (k <= 0) return null;
  return (
    <group>
      {Array.from({ length: n }, (_, i) => {
        const delay = hash(seed + i * 3.1) * 0.5;
        const kk = Math.max(0, k - delay) * 1.6;
        if (kk <= 0) return null;
        const vx = out[0] * (0.6 + hash(seed + i) * 1.4) + (hash(seed + i * 7.3) - 0.5) * 1.2;
        const vz = out[1] * (0.6 + hash(seed + i * 5.5) * 1.4) + (hash(seed + i * 2.2) - 0.5) * 1.2;
        const y = 1.2 * kk - 4.9 * kk * kk;
        const s = (0.08 + hash(seed + i * 9.1) * 0.14) * size;
        return (
          <mesh key={i} position={[origin[0] + vx * kk + (hash(seed + i * 4.4) - 0.5) * 0.8, origin[1] + y, origin[2] + vz * kk]} rotation={[kk * 6 * hash(i), kk * 5, kk * 4]} scale={s} material={plastic("#b3a58d", 0.8)} castShadow>
            <boxGeometry args={[1.2, 0.9, 1.0]} />
          </mesh>
        );
      })}
    </group>
  );
};
