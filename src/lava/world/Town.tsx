import React, { useMemo } from "react";
import * as THREE from "three";
import { canvasTex, hash } from "../../lift/toon";
import { Fx } from "../../lift/Fx";
import { plastic, plasticMap, glowMat } from "../mats";
import { Merged } from "./Merged";

/**
 * The map: a round island town in a sea of lava. The ground domes gently up to a plaza in the middle,
 * so rising lava floods it from the edge inward. Six houses with flat roofs, a taller apartment block,
 * a park, street lamps, the spawn pad, and in the middle the clock tower: three stepped stages with
 * ledges to stand on, clock faces on the top stage, a ladder up the front, a beacon on the roof. Off
 * the tower's middle ledge a plank runs to a floating platform with the exit portal.
 */

export const ISLAND_R = 24;
export const DOME_H = 0.9;
export const domeY = (x: number, z: number) => {
  const r = Math.hypot(x, z);
  return r >= ISLAND_R ? 0 : DOME_H * (1 - (r / ISLAND_R) ** 2);
};

// the tower's stages (centre at the origin)
export const TOWER = {
  base: { w: 7.6, y0: 0.4, y1: 6.4 },
  mid: { w: 5.6, y1: 11.9 },
  top: { w: 4.2, y1: 16.4 },
  roofY: 16.6,
  parapet: 0.32,
  clockY: 14.2,
  clockR: 1.35,
};
export const ROOF_Y = TOWER.roofY;
export const BASE_LEDGE_Y = TOWER.base.y1;
export const MID_LEDGE_Y = TOWER.mid.y1;
/** the exit: a platform west of the tower at the middle ledge's height, reached by a plank */
export const PORTAL = { x: -9.6, z: 0, y: MID_LEDGE_Y, plankFrom: -TOWER.mid.w / 2, plankTo: -8.1 };
export const SPAWN = { x: 0, z: 11.5 };
export const SPECTATOR = { x: -15, y: 30, z: -16, s: 6 };

export type House = { x: number; z: number; w: number; h: number; d: number; wall: string; roof: string };
export const HOUSES: House[] = [
  { x: -11.5, z: -9, w: 5, h: 4.4, d: 5, wall: "#ffe3b3", roof: "#e0614f" },
  { x: -15, z: 5.5, w: 5, h: 4.4, d: 5, wall: "#bfe8d0", roof: "#3f8f6b" },
  { x: -7, z: 14.5, w: 4.6, h: 4.4, d: 4.6, wall: "#ffd0c2", roof: "#c24f5a" },
  { x: 9, z: 15, w: 5, h: 4.4, d: 5, wall: "#cfe3ff", roof: "#3d6fd6" },
  { x: 7.5, z: -13, w: 5, h: 4.4, d: 5, wall: "#e6d4ff", roof: "#7a52c9" },
  { x: -4.5, z: -16, w: 4.6, h: 4.4, d: 4.6, wall: "#fff1a8", roof: "#d99a1f" },
];
export const APARTMENT = { x: 14, z: -5, w: 6, h: 8.8, d: 6, wall: "#f2f2f4", roof: "#4a4f5c" };
export const houseRoofY = (h: House | typeof APARTMENT) => domeY(h.x, h.z) - 0.3 + h.h + 0.25;

// ------------------------------------------------------------------------------------- textures
const grassTex = () =>
  canvasTex(
    "grass",
    256,
    256,
    (g) => {
      g.fillStyle = "#62c556";
      g.fillRect(0, 0, 256, 256);
      for (let i = 0; i < 900; i++) {
        g.fillStyle = hash(i) > 0.5 ? "rgba(255,255,255,0.05)" : "rgba(0,60,0,0.06)";
        g.fillRect(hash(i * 3.1) * 256, hash(i * 7.3) * 256, 3 + hash(i) * 5, 3 + hash(i * 2) * 5);
      }
      g.strokeStyle = "rgba(0,70,0,0.12)";
      g.lineWidth = 2;
      g.strokeRect(0, 0, 256, 256);
    },
    { repeat: [24, 24] },
  );
const roadTex = () =>
  canvasTex(
    "road",
    256,
    64,
    (g) => {
      g.fillStyle = "#585d68";
      g.fillRect(0, 0, 256, 64);
      for (let i = 0; i < 300; i++) {
        g.fillStyle = hash(i * 1.7) > 0.5 ? "rgba(255,255,255,0.04)" : "rgba(0,0,0,0.06)";
        g.fillRect(hash(i * 3.3) * 256, hash(i * 5.1) * 64, 2, 2);
      }
      g.fillStyle = "#f4f1e6";
      g.fillRect(16, 29, 96, 6);
      g.fillStyle = "#3f434c";
      g.fillRect(0, 0, 256, 3);
      g.fillRect(0, 61, 256, 3);
    },
    { repeat: [12, 1] },
  );
const plazaTex = () =>
  canvasTex(
    "plaza",
    256,
    256,
    (g) => {
      g.fillStyle = "#d9d4ca";
      g.fillRect(0, 0, 256, 256);
      for (let y = 0; y < 4; y++)
        for (let x = 0; x < 4; x++) {
          const v = 200 + Math.floor(hash(x * 7 + y * 13) * 30);
          g.fillStyle = `rgb(${v},${v - 4},${v - 12})`;
          g.fillRect(x * 64 + 2, y * 64 + 2, 60, 60);
        }
    },
    { repeat: [6, 6] },
  );
const stoneTex = () =>
  canvasTex(
    "tower-stone",
    256,
    256,
    (g) => {
      g.fillStyle = "#bdb09a";
      g.fillRect(0, 0, 256, 256);
      for (let r = 0; r < 8; r++)
        for (let c = 0; c < 4; c++) {
          const off = r % 2 ? 32 : 0;
          const v = 222 + Math.floor((hash(r * 9 + c * 3) - 0.5) * 22);
          g.fillStyle = `rgb(${v},${v - 9},${v - 24})`;
          g.fillRect(c * 64 + off + 2 - 64 * (c * 64 + off + 2 > 250 ? 1 : 0), r * 32 + 2, 60, 28);
          if (off) g.fillRect(2, r * 32 + 2, 28, 28);
        }
    },
    { repeat: [2, 2] },
  );

/** The clock face: no numbers, just the hour marks; the hands are separate. */
const clockTex = () =>
  canvasTex("clock-face", 256, 256, (g) => {
    g.fillStyle = "#fbf6ea";
    g.beginPath();
    g.arc(128, 128, 124, 0, Math.PI * 2);
    g.fill();
    g.strokeStyle = "#2a2622";
    for (let i = 0; i < 60; i++) {
      const a = (i / 60) * Math.PI * 2;
      const big = i % 5 === 0;
      g.lineWidth = big ? 9 : 3;
      const r0 = big ? 92 : 104;
      g.beginPath();
      g.moveTo(128 + Math.cos(a) * r0, 128 + Math.sin(a) * r0);
      g.lineTo(128 + Math.cos(a) * 114, 128 + Math.sin(a) * 114);
      g.stroke();
    }
  });

/** Glowing cracks in a wall, drawn up to `k` (0..1) of their length. */
export const crackTex = (seed: number, k: number) => {
  const q = Math.round(Math.max(0, Math.min(1, k)) * 24) / 24;
  return canvasTex(`crack|${seed}|${q}`, 256, 256, (g) => {
    g.clearRect(0, 0, 256, 256);
    if (q <= 0) return;
    const paths: [number, number][][] = [];
    for (let c = 0; c < 3; c++) {
      let x = 40 + hash(seed * 7 + c) * 176;
      let y = 250;
      const pts: [number, number][] = [[x, y]];
      for (let i = 0; i < 9; i++) {
        x += (hash(seed + c * 11 + i * 1.7) - 0.5) * 60;
        y -= 18 + hash(seed * 3 + c + i * 2.3) * 22;
        pts.push([x, y]);
      }
      paths.push(pts);
    }
    for (const [wPx, col] of [
      [16, "rgba(255,120,30,0.35)"],
      [7, "rgba(255,190,90,0.95)"],
      [3, "rgba(255,245,210,1)"],
    ] as [number, string][]) {
      g.strokeStyle = col;
      g.lineWidth = wPx;
      g.lineCap = "round";
      g.lineJoin = "round";
      for (const pts of paths) {
        const n = (pts.length - 1) * q;
        g.beginPath();
        g.moveTo(pts[0][0], pts[0][1]);
        for (let i = 1; i <= Math.ceil(n); i++) {
          const f = Math.min(1, n - (i - 1));
          const [ax, ay] = pts[i - 1];
          const [bx, by] = pts[i];
          g.lineTo(ax + (bx - ax) * f, ay + (by - ay) * f);
        }
        g.stroke();
      }
    }
  });
};

// ------------------------------------------------------------------------------------- geometry
/** A flat geometry laid on the dome (x/z in the plane, y from domeY + lift). */
const draped = (g: THREE.BufferGeometry, lift: number, edgeDrop = 0) => {
  const p = g.attributes.position;
  for (let i = 0; i < p.count; i++) {
    const x = p.getX(i);
    const z = p.getZ(i);
    const r = Math.hypot(x, z);
    p.setY(i, domeY(x, z) + lift - (r > ISLAND_R - 0.5 ? edgeDrop : 0));
  }
  g.computeVertexNormals();
  return g;
};
const flatXZ = (g: THREE.BufferGeometry) => g.rotateX(-Math.PI / 2);

const useIslandGeos = () =>
  useMemo(() => {
    const top = draped(flatXZ(new THREE.RingGeometry(0.01, ISLAND_R, 128, 24)), 0);
    // world-scale UVs for the grass
    const uv = top.attributes.uv;
    const p = top.attributes.position;
    for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / (2 * ISLAND_R) + 0.5, p.getZ(i) / (2 * ISLAND_R) + 0.5);
    const cliff = new THREE.CylinderGeometry(ISLAND_R, ISLAND_R + 2.5, 9, 128, 8, true);
    cliff.translate(0, -4.5, 0);
    const cp = cliff.attributes.position;
    for (let i = 0; i < cp.count; i++) {
      const x = cp.getX(i);
      const y = cp.getY(i);
      const z = cp.getZ(i);
      const a = Math.atan2(z, x);
      const n = 0.35 * Math.sin(a * 23 + y * 1.3) + 0.25 * Math.sin(a * 57 - y * 2.1) + (y > -0.05 ? 0 : 0.2 * Math.sin(a * 11));
      const r = Math.hypot(x, z) + n;
      cp.setXYZ(i, Math.cos(a) * r, y, Math.sin(a) * r);
    }
    cliff.computeVertexNormals();
    const roadX = draped(flatXZ(new THREE.PlaneGeometry(2 * ISLAND_R - 1.2, 4, 120, 2)), 0.03);
    const roadZ = draped(flatXZ(new THREE.PlaneGeometry(4, 2 * ISLAND_R - 1.2, 2, 120)), 0.035);
    // the z road's texture runs along z
    const uz = roadZ.attributes.uv;
    for (let i = 0; i < uz.count; i++) uz.setXY(i, uz.getY(i), uz.getX(i));
    const plaza = draped(flatXZ(new THREE.RingGeometry(0.01, 7.4, 72, 8)), 0.05);
    const pp = plaza.attributes.position;
    const pu = plaza.attributes.uv;
    for (let i = 0; i < pp.count; i++) pu.setXY(i, pp.getX(i) / 14.8 + 0.5, pp.getZ(i) / 14.8 + 0.5);
    const spawn = draped(flatXZ(new THREE.CircleGeometry(3.2, 48)).translate(SPAWN.x, 0, SPAWN.z), 0.07);
    return { top, cliff, roadX, roadZ, plaza, spawn };
  }, []);

// ------------------------------------------------------------------------------------- parts
const Window: React.FC<{ p: [number, number, number]; ry: number; w?: number; h?: number; lit?: number }> = ({ p, ry, w = 0.95, h = 1.05, lit = 0 }) => (
  <group position={p} rotation={[0, ry, 0]}>
    <mesh material={plastic("#ffffff", 0.5)} position={[0, 0, 0.02]}>
      <boxGeometry args={[w + 0.16, h + 0.16, 0.08]} />
    </mesh>
    <mesh material={lit > 0 ? plastic("#ffd98a", 0.3, 0, 1, "#ffb84a", lit) : plastic("#2c4a78", 0.12, 0.4)} position={[0, 0, 0.065]}>
      <boxGeometry args={[w, h, 0.04]} />
    </mesh>
    <mesh material={plastic("#ffffff", 0.5)} position={[0, 0, 0.09]}>
      <boxGeometry args={[0.06, h, 0.02]} />
    </mesh>
  </group>
);

const HouseMesh: React.FC<{ h: House | typeof APARTMENT; floors?: number; shadow?: boolean }> = ({ h, floors = 2, shadow = true }) => {
  const y0 = domeY(h.x, h.z) - 0.3;
  const yaw = Math.atan2(-h.x, -h.z);
  const wall = plastic(h.wall, 0.6);
  const roof = plastic(h.roof, 0.5);
  const wins: React.ReactNode[] = [];
  const perSide = h.w > 5.5 ? 3 : 2;
  for (let f = 0; f < floors; f++) {
    const wy = y0 + 1.5 + f * (h.h - 1.2) / floors;
    for (let s = 0; s < 4; s++) {
      const ry = (s * Math.PI) / 2;
      for (let k = 0; k < perSide; k++) {
        const off = (k - (perSide - 1) / 2) * (h.w / perSide);
        if (s === 0 && f === 0 && k === Math.floor(perSide / 2) && perSide % 2) continue;
        if (s === 0 && f === 0 && perSide === 2) continue;
        const nx = Math.sin(ry) * (h.d / 2) + Math.cos(ry) * off;
        const nz = Math.cos(ry) * (h.d / 2) - Math.sin(ry) * off;
        wins.push(<Window key={`${f}-${s}-${k}`} p={[nx, wy - y0, nz]} ry={ry} />);
      }
    }
  }
  return (
    <group position={[h.x, y0, h.z]} rotation={[0, yaw, 0]}>
      <mesh material={wall} position={[0, h.h / 2, 0]} castShadow={shadow} receiveShadow>
        <boxGeometry args={[h.w, h.h, h.d]} />
      </mesh>
      <mesh material={roof} position={[0, h.h + 0.125, 0]} castShadow={shadow} receiveShadow>
        <boxGeometry args={[h.w + 0.3, 0.25, h.d + 0.3]} />
      </mesh>
      {[
        [0, (h.d + 0.3) / 2 - 0.08, h.w + 0.3, 0.16],
        [0, -(h.d + 0.3) / 2 + 0.08, h.w + 0.3, 0.16],
      ].map(([x, z, w, d], i) => (
        <mesh key={i} material={roof} position={[x, h.h + 0.42, z]} castShadow={shadow}>
          <boxGeometry args={[w, 0.34, d]} />
        </mesh>
      ))}
      {[1, -1].map((s) => (
        <mesh key={s} material={roof} position={[s * ((h.w + 0.3) / 2 - 0.08), h.h + 0.42, 0]} castShadow={shadow}>
          <boxGeometry args={[0.16, 0.34, h.d + 0.3]} />
        </mesh>
      ))}
      <group position={[0, 0, h.d / 2]}>
        <mesh material={plastic("#8a5a3a", 0.5)} position={[0, 1.05, 0.04]}>
          <boxGeometry args={[1.1, 1.9, 0.08]} />
        </mesh>
        <mesh material={plastic("#ffd23f", 0.3, 0.5)} position={[0.35, 1.0, 0.1]}>
          <sphereGeometry args={[0.06, 10, 8]} />
        </mesh>
      </group>
      {wins}
      <Ladder x={h.w / 2 - 0.55} z={h.d / 2 + 0.1} y0={0.3} y1={h.h + 0.55} />
    </group>
  );
};

const Tree: React.FC<{ x: number; z: number; s?: number; seed?: number }> = ({ x, z, s = 1, seed = 0 }) => {
  const y = domeY(x, z);
  const g = ["#3fae4a", "#4cc35a", "#2f9a44"][seed % 3];
  return (
    <group position={[x, y, z]} scale={s} rotation={[0, seed, 0]}>
      <mesh material={plastic("#7a4f2c", 0.7)} position={[0, 1.1, 0]} castShadow>
        <boxGeometry args={[0.45, 2.2, 0.45]} />
      </mesh>
      <mesh material={plastic(g, 0.6)} position={[0, 2.9, 0]} castShadow receiveShadow>
        <boxGeometry args={[2.4, 1.9, 2.4]} />
      </mesh>
      <mesh material={plastic(g, 0.6)} position={[0.1, 4.0, -0.1]} castShadow>
        <boxGeometry args={[1.5, 0.9, 1.5]} />
      </mesh>
    </group>
  );
};

const Lamp: React.FC<{ x: number; z: number; on?: number }> = ({ x, z, on = 0 }) => {
  const y = domeY(x, z);
  return (
    <group position={[x, y, z]}>
      <mesh material={plastic("#3a3f4c", 0.4, 0.4)} position={[0, 1.6, 0]} castShadow>
        <boxGeometry args={[0.14, 3.2, 0.14]} />
      </mesh>
      <mesh material={on > 0 ? plastic("#fff3c4", 0.3, 0, 1, "#ffd27a", 1.5 * on) : plastic("#f4f0e0", 0.3)} position={[0, 3.3, 0]}>
        <boxGeometry args={[0.4, 0.36, 0.4]} />
      </mesh>
    </group>
  );
};

/** The clock tower; crack 0..1 opens glowing cracks in the top stage; ring 0..1 lights the beacon. */
export const ClockTower: React.FC<{ t: number; crack?: number; beacon?: number; part?: "static" | "dynamic" | "all" }> = ({ t, crack = 0, beacon = 0, part = "all" }) => {
  const S = part !== "dynamic";
  const D = part !== "static";
  const st = stoneTex();
  const stone = plasticMap(st, 0.75);
  const trim = plastic("#a89377", 0.6);
  const roof = plastic("#7d4a3a", 0.55);
  const { base, mid, top } = TOWER;
  const clock = plasticMap(clockTex(), 0.4);
  const handH = ((t * 0.08) % 1) * Math.PI * 2;
  const handM = ((t * 0.9) % 1) * Math.PI * 2;
  const stage = (w: number, y0: number, y1: number, key: string) => (
    <group key={key}>
      <mesh material={stone} position={[0, (y0 + y1) / 2, 0]} castShadow receiveShadow>
        <boxGeometry args={[w, y1 - y0, w]} />
      </mesh>
      <mesh material={trim} position={[0, y1 - 0.12, 0]} castShadow receiveShadow>
        <boxGeometry args={[w + 0.24, 0.24, w + 0.24]} />
      </mesh>
    </group>
  );
  const archs: React.ReactNode[] = [];
  for (let s = 0; s < 4; s++) {
    const ry = (s * Math.PI) / 2;
    for (const [w, y, n] of [
      [base.w, 3.4, 2],
      [mid.w, 9.1, 2],
    ] as [number, number, number][]) {
      for (let k = 0; k < n; k++) {
        const off = (k - (n - 1) / 2) * (w / n);
        archs.push(
          <group key={`${s}-${y}-${k}`} rotation={[0, ry, 0]}>
            <mesh material={plastic("#2b2a33", 0.5)} position={[off, y, w / 2 + 0.01]}>
              <boxGeometry args={[0.9, 1.8, 0.06]} />
            </mesh>
            <mesh material={plastic("#2b2a33", 0.5)} position={[off, y + 0.9, w / 2 + 0.01]} rotation={[Math.PI / 2, 0, 0]}>
              <cylinderGeometry args={[0.45, 0.45, 0.06, 16, 1, false, -Math.PI / 2, Math.PI]} />
            </mesh>
          </group>,
        );
      }
    }
  }
  return (
    <group>
      {S ? (
        <>
          {stage(base.w, base.y0, base.y1, "base")}
          {stage(mid.w, base.y1, mid.y1, "mid")}
          {stage(top.w, mid.y1, top.y1, "top")}
          {archs}
          {/* the roof slab and its low wall */}
          <mesh material={roof} position={[0, TOWER.roofY - 0.1, 0]} castShadow receiveShadow>
            <boxGeometry args={[top.w + 0.3, 0.2, top.w + 0.3]} />
          </mesh>
          {[0, 1, 2, 3].map((s) => (
            <mesh key={s} material={roof} position={[Math.sin((s * Math.PI) / 2) * ((top.w + 0.3) / 2 - 0.09), TOWER.roofY + TOWER.parapet / 2, Math.cos((s * Math.PI) / 2) * ((top.w + 0.3) / 2 - 0.09)]} rotation={[0, (s * Math.PI) / 2, 0]} castShadow>
              <boxGeometry args={[top.w + 0.3, TOWER.parapet, 0.18]} />
            </mesh>
          ))}
          {[0, 1, 2, 3].map((s) => (
            <group key={s} rotation={[0, (s * Math.PI) / 2, 0]} position={[0, TOWER.clockY, 0]}>
              <mesh material={trim} position={[0, 0, top.w / 2 + 0.04]} rotation={[Math.PI / 2, 0, 0]}>
                <cylinderGeometry args={[TOWER.clockR + 0.14, TOWER.clockR + 0.14, 0.1, 40]} />
              </mesh>
              <mesh material={clock} position={[0, 0, top.w / 2 + 0.1]}>
                <circleGeometry args={[TOWER.clockR, 40]} />
              </mesh>
            </group>
          ))}
          {/* the ladders up the front (+z) */}
          <Ladder x={1.2} z={base.w / 2 + 0.12} y0={0.6} y1={base.y1} />
          <Ladder x={-1.0} z={mid.w / 2 + 0.12} y0={base.y1} y1={mid.y1} />
          <Ladder x={1.0} z={top.w / 2 + 0.12} y0={mid.y1} y1={TOWER.roofY + TOWER.parapet} />
          <mesh material={plastic("#3a3f4c", 0.4)} position={[top.w / 2 - 0.25, TOWER.roofY + TOWER.parapet + 0.3, -top.w / 2 + 0.25]}>
            <boxGeometry args={[0.12, 0.6, 0.12]} />
          </mesh>
        </>
      ) : null}
      {D ? (
        <>
          {[0, 1, 2, 3].map((s) => (
            <group key={s} rotation={[0, (s * Math.PI) / 2, 0]} position={[0, TOWER.clockY, 0]}>
              <mesh material={plastic("#1d1b1a", 0.4)} position={[0, 0, top.w / 2 + 0.13]} rotation={[0, 0, -handH]}>
                <boxGeometry args={[0.09, 0.75, 0.03]} />
              </mesh>
              <mesh material={plastic("#1d1b1a", 0.4)} position={[0, 0, top.w / 2 + 0.15]} rotation={[0, 0, -handM]}>
                <boxGeometry args={[0.06, 1.1, 0.03]} />
              </mesh>
              {crack > 0 ? (
                <Fx>
                  <mesh position={[s % 2 ? -0.5 : 0.6, -1.2, top.w / 2 + 0.03]} material={crackMat(s * 3 + 1, crack)}>
                    <planeGeometry args={[2.6, 3.6]} />
                  </mesh>
                </Fx>
              ) : null}
            </group>
          ))}
          {/* the beacon on a corner of the roof (its light is always there, dark when off, so the
              number of lights never changes and nothing recompiles mid-shot) */}
          <group position={[top.w / 2 - 0.25, TOWER.roofY + TOWER.parapet, -top.w / 2 + 0.25]}>
            <mesh material={beacon > 0 ? glowMat("#ff2a1f", 2.5 + 2 * beacon) : plastic("#7a1c18", 0.3)} position={[0, 0.72, 0]}>
              <sphereGeometry args={[0.16, 14, 10]} />
            </mesh>
            {beacon > 0 ? (
              <Fx>
                <group position={[0, 0.72, 0]} rotation={[0, t * 7, 0]}>
                  <mesh position={[2.2, 0, 0]} rotation={[0, 0, Math.PI / 2]} material={glowMat("#ff3a2a", 1.6, 0.28 * beacon, true)}>
                    <coneGeometry args={[0.9, 4.4, 16, 1, true]} />
                  </mesh>
                </group>
              </Fx>
            ) : null}
            <pointLight position={[0, 0.9, 0]} color="#ff3020" intensity={12 * beacon} distance={14} decay={1.6} />
          </group>
        </>
      ) : null}
    </group>
  );
};

const crackMats = new Map<string, THREE.MeshBasicMaterial>();
const crackMat = (seed: number, k: number) => {
  const tex = crackTex(seed, k);
  let m = crackMats.get(tex.uuid);
  if (!m) {
    m = new THREE.MeshBasicMaterial({ map: tex, color: new THREE.Color(2.2, 1.6, 1.2), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending });
    crackMats.set(tex.uuid, m);
  }
  return m;
};

export const Ladder: React.FC<{ x: number; z: number; y0: number; y1: number }> = ({ x, z, y0, y1 }) => {
  const m = plastic("#6b4a2f", 0.6);
  const h = y1 - y0;
  const rungs = Math.floor(h / 0.42);
  return (
    <group position={[x, y0, z]}>
      {[-0.32, 0.32].map((s) => (
        <mesh key={s} material={m} position={[s, h / 2, 0]} castShadow>
          <boxGeometry args={[0.08, h, 0.08]} />
        </mesh>
      ))}
      {Array.from({ length: rungs }, (_, i) => (
        <mesh key={i} material={m} position={[0, 0.3 + i * 0.42, 0]}>
          <boxGeometry args={[0.64, 0.06, 0.06]} />
        </mesh>
      ))}
    </group>
  );
};

/** The exit: a floating platform with a portal ring; power 1 swirls, 0 is dead and dark. */
export const ExitPortal: React.FC<{ t: number; power?: number; part?: "static" | "dynamic" | "all" }> = ({ t, power = 1, part = "all" }) => {
  const { x, z, y } = PORTAL;
  const flick = power > 0 && power < 1 ? (Math.sin(t * 53) > 0.3 ? 1 : 0.35) : 1;
  const pw = power * flick;
  const S = part !== "dynamic";
  const D = part !== "static";
  return (
    <group>
      {S ? (
        <>
          {/* the plank from the tower's middle ledge */}
          <mesh material={plastic("#8a5a3a", 0.7)} position={[(PORTAL.plankFrom + PORTAL.plankTo) / 2 - 0.2, y - 0.08, z]} castShadow receiveShadow>
            <boxGeometry args={[Math.abs(PORTAL.plankTo - PORTAL.plankFrom) + 0.6, 0.16, 1.0]} />
          </mesh>
          <group position={[x, y, z]}>
            <mesh material={plastic("#6c7385", 0.6)} position={[0, -0.35, 0]} castShadow receiveShadow>
              <boxGeometry args={[3.2, 0.7, 3.2]} />
            </mesh>
            <mesh material={plastic("#4b5263", 0.6)} position={[0, -0.95, 0]} castShadow>
              <boxGeometry args={[2.4, 0.5, 2.4]} />
            </mesh>
            <group position={[-0.6, 1.75, 0]} rotation={[0, Math.PI / 2, 0]}>
              <mesh material={plastic("#2b2f39", 0.35, 0.5)} castShadow>
                <torusGeometry args={[1.45, 0.17, 12, 48]} />
              </mesh>
            </group>
          </group>
        </>
      ) : null}
      {D ? (
        <group position={[x - 0.6, y + 1.75, z]} rotation={[0, Math.PI / 2, 0]}>
          {Array.from({ length: 12 }, (_, i) => {
            const a = (i / 12) * Math.PI * 2;
            return (
              <mesh key={i} position={[Math.cos(a) * 1.45, Math.sin(a) * 1.45, 0.15]} material={pw > 0.05 ? glowMat("#7ff0ff", 2.5 * pw) : plastic("#1b1e26", 0.4)}>
                <sphereGeometry args={[0.07, 8, 6]} />
              </mesh>
            );
          })}
          <Fx>
            {pw > 0.02 ? (
              <mesh material={portalMat(t, pw)} position={[0, 0, 0.01]}>
                <circleGeometry args={[1.32, 48]} />
              </mesh>
            ) : (
              <mesh material={plastic("#07080c", 0.9)} position={[0, 0, 0.01]}>
                <circleGeometry args={[1.32, 48]} />
              </mesh>
            )}
          </Fx>
          <pointLight position={[0, 0, 1.2]} color="#7fe8ff" intensity={10 * pw} distance={9} decay={1.5} />
        </group>
      ) : null}
    </group>
  );
};

const portalMatObj = { m: null as THREE.ShaderMaterial | null };
const portalMat = (t: number, power: number) => {
  if (!portalMatObj.m)
    portalMatObj.m = new THREE.ShaderMaterial({
      transparent: true,
      depthWrite: false,
      uniforms: { uTime: { value: 0 }, uPower: { value: 1 } },
      vertexShader: `varying vec2 vUv; void main(){ vUv = uv; gl_Position = projectionMatrix * modelViewMatrix * vec4(position,1.0); }`,
      fragmentShader: `uniform float uTime; uniform float uPower; varying vec2 vUv;
        void main(){ vec2 p = vUv*2.0-1.0; float r = length(p); float a = atan(p.y,p.x);
          float sw = sin(a*5.0 - r*9.0 + uTime*5.0)*0.5+0.5; float core = exp(-r*r*3.0);
          vec3 c = mix(vec3(0.15,0.55,1.0), vec3(0.6,1.0,1.0), sw*0.7+core*0.6) * (1.4+core*2.2);
          float alpha = smoothstep(1.0, 0.85, r) * (0.75 + 0.25*sw);
          gl_FragColor = vec4(c*uPower, alpha*uPower); }`,
    });
  portalMatObj.m.uniforms.uTime.value = t;
  portalMatObj.m.uniforms.uPower.value = power;
  return portalMatObj.m;
};

/** The spectator box: where players who fall should turn up. A glass room in the sky. */
export const SpectatorBox: React.FC<{ glow?: number }> = ({ glow = 0.4 }) => {
  const { x, y, z, s } = SPECTATOR;
  const frame = plastic("#f4f5f7", 0.4);
  const edges: React.ReactNode[] = [];
  const h = s / 2;
  for (const [ax, ay, az, len, rx, rz] of [
    [0, h, h, s, 0, 0],
    [0, -h, h, s, 0, 0],
    [0, h, -h, s, 0, 0],
    [0, -h, -h, s, 0, 0],
    [h, h, 0, s, 0, 1],
    [-h, h, 0, s, 0, 1],
    [h, -h, 0, s, 0, 1],
    [-h, -h, 0, s, 0, 1],
    [h, 0, h, s, 1, 0],
    [-h, 0, h, s, 1, 0],
    [h, 0, -h, s, 1, 0],
    [-h, 0, -h, s, 1, 0],
  ] as number[][]) {
    edges.push(
      <mesh key={edges.length} material={frame} position={[ax, ay, az]} rotation={[0, rz ? Math.PI / 2 : 0, rx ? Math.PI / 2 : 0]}>
        <boxGeometry args={[len + 0.2, 0.2, 0.2]} />
      </mesh>,
    );
  }
  return (
    <group position={[x, y, z]}>
      {edges}
      <mesh material={plastic("#dfe6ef", 0.6)} position={[0, -h - 0.15, 0]} castShadow receiveShadow>
        <boxGeometry args={[s + 0.2, 0.3, s + 0.2]} />
      </mesh>
      <mesh material={glassMat()}>
        <boxGeometry args={[s, s, s]} />
      </mesh>
      <Fx>
        <mesh position={[0, -h + 0.02, 0]} rotation={[-Math.PI / 2, 0, 0]} material={glowMat("#9fe8ff", 1.2 + glow, 0.35, true)}>
          <ringGeometry args={[s * 0.32, s * 0.36, 48]} />
        </mesh>
      </Fx>
    </group>
  );
};
const glassM = { m: null as THREE.MeshStandardMaterial | null };
export const glassMat = () => {
  if (!glassM.m) {
    glassM.m = new THREE.MeshStandardMaterial({ color: "#cfeaff", roughness: 0.05, metalness: 0.2, transparent: true, opacity: 0.18, depthWrite: false, side: THREE.DoubleSide });
  }
  return glassM.m;
};

/** The whole island. */
export const Town: React.FC<{ t: number; crack?: number; beacon?: number; portal?: number; lamps?: number; spawnGlow?: number; showPortal?: boolean }> = ({ t, crack = 0, beacon = 0, portal = 1, lamps = 0, spawnGlow = 1, showPortal = true }) => {
  const g = useIslandGeos();
  const grass = plasticMap(grassTex(), 0.8);
  const rock = plastic("#5a4640", 0.95);
  const road = plasticMap(roadTex(), 0.85);
  const plaza = plasticMap(plazaTex(), 0.8);
  const lampsAt: [number, number][] = [];
  for (const d of [6, 12, 18]) {
    lampsAt.push([d, 2.6], [-d, -2.6], [2.6, -d], [-2.6, d]);
  }
  return (
    <group>
      <Merged>
        <mesh geometry={g.top} material={grass} receiveShadow />
        <mesh geometry={g.cliff} material={rock} receiveShadow />
        <mesh geometry={g.roadX} material={road} receiveShadow />
        <mesh geometry={g.roadZ} material={road} receiveShadow />
        <mesh geometry={g.plaza} material={plaza} receiveShadow />
        <mesh geometry={g.spawn} material={plastic("#f4f5f7", 0.4)} receiveShadow />
        {HOUSES.map((h, i) => (
          <HouseMesh key={i} h={h} />
        ))}
        <HouseMesh h={APARTMENT} floors={3} />
        {[
          [-15, -14, 1.0, 0],
          [-18.5, -7.5, 0.9, 1],
          [-9.5, -19, 1.05, 2],
          [16.5, 9, 1.0, 1],
          [3, 20, 0.95, 0],
          [-19, 12, 0.9, 2],
          [19, -13, 1.0, 0],
        ].map(([x, z, s, seed], i) => (
          <Tree key={i} x={x} z={z} s={s} seed={seed} />
        ))}
        <ClockTower t={0} part="static" />
        {showPortal ? <ExitPortal t={0} part="static" /> : null}
        <SpectatorBox />
      </Merged>
      <Fx>
        <mesh position={[SPAWN.x, domeY(SPAWN.x, SPAWN.z) + 0.1, SPAWN.z]} rotation={[-Math.PI / 2, 0, 0]} material={glowMat("#5fd3ff", 0.9 + 0.5 * spawnGlow, 0.9)}>
          <ringGeometry args={[2.6, 3.0, 64]} />
        </mesh>
        <mesh position={[SPAWN.x, domeY(SPAWN.x, SPAWN.z) + 0.11, SPAWN.z]} rotation={[-Math.PI / 2, 0, Math.PI / 6]} material={glowMat("#8fe6ff", 0.8 + 0.4 * spawnGlow, 0.85)}>
          <ringGeometry args={[0.9, 1.15, 6]} />
        </mesh>
      </Fx>
      {lampsAt.map(([x, z], i) => (
        <Lamp key={i} x={x} z={z} on={lamps} />
      ))}
      <ClockTower t={t} crack={crack} beacon={beacon} part="dynamic" />
      {showPortal ? <ExitPortal t={t} power={portal} part="dynamic" /> : null}
    </group>
  );
};
