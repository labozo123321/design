import React from "react";
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { canvasTex, flat, gloss, hash, toon } from "../../lift/toon";
import { Fx } from "../../lift/Fx";
import { LIFT_FONT } from "../../lift/fonts";
import { canTex } from "../Kid";

/**
 * Theo's room at 3:47 AM: the bed under the window (the moon, the city asleep), the desk with the
 * monitor's glow and a pyramid of empty cans, posters, a purple light strip, and the wardrobe with a
 * mirror door on the right wall. The room is chibi-sized: about 4.8 x 4.8, 2.7 high.
 *
 * The mirror is real: the wall has a hole there, and the room is drawn again behind it, flipped
 * (<Reflected>), with whoever stands in front of it.
 */

export const ROOM = { x: 2.4, z: 2.4, h: 2.7 };
export const BED = { x0: -2.4, x1: -0.5, z0: -2.4, z1: -1.25, top: 0.36 };
export const DESK = { x0: 0.55, x1: 1.95, z0: -2.4, z1: -1.8, top: 0.6 };
/** the mirror on the wardrobe door: on the plane x = ROOM.x, centre z, from y0 to y1 */
export const MIRROR = { z0: -0.35, z1: 0.55, y0: 0.12, y1: 1.62 };
export const WINDOW = { x: -1.45, w: 1.4, y0: 1.0, y1: 2.15 };
export const NIGHTSTAND: [number, number, number] = [-0.22, 0, -2.12];

export type Variant = "theo" | "maya";
const PAL = {
  theo: { wall: "#3a3e66", wall2: "#343859", floor: "#5e4a43", rug: "#2c6a7a", blanket: "#4d5a8c", sheet: "#e8e6f0", strip: "#a35bff", trim: "#2a2d4a" },
  maya: { wall: "#e7b8c9", wall2: "#dba9bc", floor: "#8a6a58", rug: "#f2e2c4", blanket: "#f6c6d6", sheet: "#fffaf3", strip: "#ffc477", trim: "#c58aa1" },
};

const rb = new Map<string, THREE.BufferGeometry>();
const RB = (w: number, h: number, d: number, r = 0.04) => {
  const k = `${w}|${h}|${d}|${r}`;
  let g = rb.get(k);
  if (!g) {
    g = new RoundedBoxGeometry(w, h, d, 3, Math.min(r, w / 2 - 0.001, h / 2 - 0.001, d / 2 - 0.001));
    rb.set(k, g);
  }
  return g;
};
const Box: React.FC<{ s: [number, number, number]; p: [number, number, number]; m: THREE.Material; r?: number; rot?: [number, number, number]; shadow?: boolean }> = ({ s, p, m, r = 0.02, rot, shadow = true }) => (
  <mesh geometry={RB(s[0], s[1], s[2], r)} position={p} rotation={rot} material={m} castShadow={shadow} receiveShadow />
);

// ------------------------------------------------------------------------------------------ textures
/** The night outside the window: a deep sky, the moon, a few stars, and the city's lit windows. */
const nightTex = () =>
  canvasTex("glow-night", 512, 512, (g) => {
    const gr = g.createLinearGradient(0, 0, 0, 512);
    gr.addColorStop(0, "#0b0f2e");
    gr.addColorStop(0.6, "#1f2a63");
    gr.addColorStop(1, "#3f3f86");
    g.fillStyle = gr;
    g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 70; i++) {
      g.fillStyle = `rgba(255,255,255,${0.3 + 0.7 * hash(i * 3.1)})`;
      g.beginPath();
      g.arc(hash(i) * 512, hash(i + 40) * 260, 0.8 + hash(i + 9) * 1.4, 0, Math.PI * 2);
      g.fill();
    }
    // the moon
    const mg = g.createRadialGradient(360, 120, 10, 360, 120, 110);
    mg.addColorStop(0, "rgba(255,248,220,0.55)");
    mg.addColorStop(1, "rgba(255,248,220,0)");
    g.fillStyle = mg;
    g.fillRect(200, 0, 312, 260);
    g.fillStyle = "#fff6d8";
    g.beginPath();
    g.arc(360, 120, 38, 0, Math.PI * 2);
    g.fill();
    g.fillStyle = "#1a2458";
    g.beginPath();
    g.arc(376, 110, 34, 0, Math.PI * 2);
    g.fill();
    // the skyline, two layers
    for (const [base, col, lit] of [
      [330, "#1a1d45", 0.15],
      [390, "#10122e", 0.28],
    ] as [number, string, number][]) {
      let x = 0;
      let i = 0;
      while (x < 512) {
        const w = 30 + hash(base + i) * 50;
        const h = 40 + hash(base * 2 + i) * 120;
        g.fillStyle = col;
        g.fillRect(x, base + 60 - h, w, 512);
        for (let wy = base + 70 - h; wy < 500; wy += 12)
          for (let wx = x + 5; wx < x + w - 6; wx += 10)
            if (hash(wx * 7 + wy * 13 + base) < lit) {
              g.fillStyle = hash(wx + wy) > 0.4 ? "#ffd986" : "#9fd0ff";
              g.fillRect(wx, wy, 4, 6);
            }
        x += w + 2;
        i++;
      }
    }
  });

const posterTex = (kind: number, v: Variant) =>
  canvasTex(`glow-poster|${kind}|${v}`, 256, 360, (g) => {
    if (kind === 0) {
      // a game poster: a neon runner on a grid
      const gr = g.createLinearGradient(0, 0, 0, 360);
      gr.addColorStop(0, "#2a0e4a");
      gr.addColorStop(1, "#ff3d7f");
      g.fillStyle = gr;
      g.fillRect(0, 0, 256, 360);
      g.strokeStyle = "rgba(80,240,255,0.7)";
      g.lineWidth = 2;
      for (let i = 0; i < 9; i++) {
        g.beginPath();
        g.moveTo(128, 200);
        g.lineTo(-200 + i * 70, 360);
        g.stroke();
        g.beginPath();
        g.moveTo(0, 210 + i * i * 2.4);
        g.lineTo(256, 210 + i * i * 2.4);
        g.stroke();
      }
      g.fillStyle = "#ffe066";
      g.beginPath();
      g.arc(128, 150, 54, 0, Math.PI * 2);
      g.fill();
      g.fillStyle = "#ffffff";
      g.font = `900 40px ${LIFT_FONT}`;
      g.textAlign = "center";
      g.fillText("NEON RUN", 128, 60);
    } else if (kind === 1) {
      // mountains at dusk
      g.fillStyle = "#f6d7a7";
      g.fillRect(0, 0, 256, 360);
      g.fillStyle = "#ef8354";
      g.beginPath();
      g.arc(170, 150, 46, 0, Math.PI * 2);
      g.fill();
      g.fillStyle = "#4f5d75";
      g.beginPath();
      g.moveTo(0, 300);
      g.lineTo(80, 170);
      g.lineTo(140, 250);
      g.lineTo(200, 190);
      g.lineTo(256, 270);
      g.lineTo(256, 360);
      g.lineTo(0, 360);
      g.fill();
      g.fillStyle = "#2d3142";
      g.fillRect(0, 300, 256, 60);
      g.fillStyle = "#2d3142";
      g.font = `900 30px ${LIFT_FONT}`;
      g.textAlign = "center";
      g.fillText("GO FURTHER", 128, 50);
    } else {
      // a band-ish poster for Maya, a wave for Theo
      g.fillStyle = v === "maya" ? "#fff1e6" : "#14213d";
      g.fillRect(0, 0, 256, 360);
      g.strokeStyle = v === "maya" ? "#ff8fab" : "#4cc9f0";
      g.lineWidth = 10;
      for (let i = 0; i < 6; i++) {
        g.beginPath();
        for (let x = 0; x <= 256; x += 8) g.lineTo(x, 120 + i * 34 + Math.sin(x * 0.04 + i) * 14);
        g.stroke();
      }
      g.fillStyle = v === "maya" ? "#ff5d8f" : "#ffffff";
      g.font = `900 38px ${LIFT_FONT}`;
      g.textAlign = "center";
      g.fillText("WAVES", 128, 330);
    }
  });

/** the monitor: a game's pause screen, a glow */
const monitorTex = () =>
  canvasTex("glow-monitor", 512, 300, (g) => {
    const gr = g.createLinearGradient(0, 0, 512, 300);
    gr.addColorStop(0, "#3b1f8f");
    gr.addColorStop(1, "#0fb5c9");
    g.fillStyle = gr;
    g.fillRect(0, 0, 512, 300);
    g.fillStyle = "rgba(0,0,0,0.35)";
    g.fillRect(0, 0, 512, 300);
    g.fillStyle = "#ffffff";
    g.font = `900 54px ${LIFT_FONT}`;
    g.textAlign = "center";
    g.fillText("PAUSED", 256, 140);
    g.font = `700 26px ${LIFT_FONT}`;
    g.fillStyle = "rgba(255,255,255,0.75)";
    g.fillText("press any key", 256, 190);
  });

const woodTex = (v: Variant) =>
  canvasTex(`glow-floor|${v}`, 512, 512, (g) => {
    g.fillStyle = PAL[v].floor;
    g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 8; i++) {
      g.fillStyle = `rgba(0,0,0,${0.05 + 0.08 * hash(i + 3)})`;
      g.fillRect(0, i * 64, 512, 62);
      g.fillStyle = "rgba(0,0,0,0.25)";
      g.fillRect(0, i * 64 + 62, 512, 2);
      g.fillRect(((hash(i) * 512) | 0) % 512, i * 64, 2, 64);
    }
  }, { repeat: [3, 3] });

// --------------------------------------------------------------------------------------------- the room
/** One empty can standing up (cans: the energy drinks). */
export const Can: React.FC<{ p: [number, number, number]; rot?: number; tip?: number; s?: number }> = ({ p, rot = 0, tip = 0, s = 1 }) => {
  const m = canMatS();
  return (
    <group position={p} rotation={[tip, rot, 0]} scale={s}>
      <mesh position={[0, 0.065, 0]} material={m} castShadow>
        <cylinderGeometry args={[0.04, 0.04, 0.13, 20]} />
      </mesh>
      <mesh position={[0, 0.131, 0]} material={gloss("#b9bdc6", 0.3)}>
        <cylinderGeometry args={[0.036, 0.04, 0.006, 20]} />
      </mesh>
    </group>
  );
};
let canM: THREE.MeshStandardMaterial | null = null;
const canMatS = () => (canM ??= new THREE.MeshStandardMaterial({ map: canTex(), roughness: 0.32, metalness: 0.35 }));

/** The pyramid: 4, 3, 2, 1. `fall` knocks it over (0..1). */
export const CanPyramid: React.FC<{ p: [number, number, number]; glow?: number }> = ({ p, glow = 0 }) => {
  const cans: [number, number, number][] = [];
  for (let row = 0; row < 4; row++) for (let i = 0; i < 4 - row; i++) cans.push([(i - (3 - row) / 2) * 0.085, row * 0.133, 0]);
  return (
    <group position={p}>
      {cans.map((c, i) => (
        <Can key={i} p={c} rot={i * 1.3} />
      ))}
      {glow > 0 ? (
        <Fx>
          <pointLight position={[0, 0.3, 0.3]} intensity={1.6 * glow} distance={1.6} color="#b6ff3d" />
        </Fx>
      ) : null}
    </group>
  );
};

/** The room itself, no lights. */
const Room: React.FC<{ v: Variant; t: number; monitor?: boolean }> = ({ v, t, monitor = true }) => {
  const c = PAL[v];
  const wall = toon(c.wall);
  const wall2 = toon(c.wall2);
  const trim = toon(c.trim);
  const { x: X, z: Z, h: Hh } = ROOM;
  const W = WINDOW;
  const M = MIRROR;
  return (
    <group>
      {/* floor, ceiling */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow material={toon("#ffffff", { map: woodTex(v) })}>
        <planeGeometry args={[2 * X, 2 * Z]} />
      </mesh>
      <mesh rotation={[Math.PI / 2, 0, 0]} position={[0, Hh, 0]} material={toon(c.wall2)}>
        <planeGeometry args={[2 * X, 2 * Z]} />
      </mesh>
      {/* rug */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0.2, 0.004, -0.2]} receiveShadow material={toon(c.rug)}>
        <circleGeometry args={[1.0, 48]} />
      </mesh>
      {/* back wall, cut round the window */}
      <mesh position={[(-X + W.x - W.w / 2) / 2, Hh / 2, -Z]} material={wall} receiveShadow>
        <planeGeometry args={[W.x - W.w / 2 + X, Hh]} />
      </mesh>
      <mesh position={[(X + W.x + W.w / 2) / 2, Hh / 2, -Z]} material={wall} receiveShadow>
        <planeGeometry args={[X - W.x - W.w / 2, Hh]} />
      </mesh>
      <mesh position={[W.x, W.y0 / 2, -Z]} material={wall} receiveShadow>
        <planeGeometry args={[W.w, W.y0]} />
      </mesh>
      <mesh position={[W.x, (Hh + W.y1) / 2, -Z]} material={wall}>
        <planeGeometry args={[W.w, Hh - W.y1]} />
      </mesh>
      {/* the window: frame, cross bar, the night behind */}
      {[
        [W.x, W.y0 - 0.03, W.w + 0.12, 0.08],
        [W.x, W.y1 + 0.03, W.w + 0.12, 0.08],
        [W.x, (W.y0 + W.y1) / 2, W.w, 0.04],
      ].map(([x, y, w, h], i) => (
        <Box key={i} s={[w, h, 0.12]} p={[x, y, -Z + 0.02]} m={toon("#e9e6f2")} r={0.015} />
      ))}
      {[-1, 0, 1].map((k) => (
        <Box key={k} s={[0.05, W.y1 - W.y0, 0.1]} p={[W.x + (k * W.w) / 2, (W.y0 + W.y1) / 2, -Z + 0.02]} m={toon("#e9e6f2")} r={0.015} />
      ))}
      <Fx>
        <mesh position={[W.x, (W.y0 + W.y1) / 2 + 0.1, -Z - 0.6]} material={flat("#ffffff", 1.05, { map: nightTex() })}>
          <planeGeometry args={[W.w * 1.9, (W.y1 - W.y0) * 1.9]} />
        </mesh>
      </Fx>
      {/* left wall */}
      <mesh position={[-X, Hh / 2, 0]} rotation={[0, Math.PI / 2, 0]} material={wall2} receiveShadow>
        <planeGeometry args={[2 * Z, Hh]} />
      </mesh>
      {/* front wall (behind most cameras, seen in the mirror) with the door */}
      <mesh position={[0, Hh / 2, Z]} rotation={[0, Math.PI, 0]} material={wall2}>
        <planeGeometry args={[2 * X, Hh]} />
      </mesh>
      <Box s={[0.85, 1.75, 0.05]} p={[-1.1, 0.875, Z - 0.03]} m={toon("#d9d2c4")} r={0.02} />
      <mesh position={[-0.78, 0.9, Z - 0.07]} material={gloss("#c9a64b", 0.3)}>
        <sphereGeometry args={[0.035, 12, 8]} />
      </mesh>
      {/* right wall, cut round the mirror */}
      <mesh position={[X, Hh / 2, (-Z + M.z0) / 2]} rotation={[0, -Math.PI / 2, 0]} material={wall2} receiveShadow>
        <planeGeometry args={[M.z0 + Z, Hh]} />
      </mesh>
      <mesh position={[X, Hh / 2, (Z + M.z1) / 2]} rotation={[0, -Math.PI / 2, 0]} material={wall2} receiveShadow>
        <planeGeometry args={[Z - M.z1, Hh]} />
      </mesh>
      <mesh position={[X, M.y0 / 2, (M.z0 + M.z1) / 2]} rotation={[0, -Math.PI / 2, 0]} material={wall2}>
        <planeGeometry args={[M.z1 - M.z0, M.y0]} />
      </mesh>
      <mesh position={[X, (Hh + M.y1) / 2, (M.z0 + M.z1) / 2]} rotation={[0, -Math.PI / 2, 0]} material={wall2}>
        <planeGeometry args={[M.z1 - M.z0, Hh - M.y1]} />
      </mesh>
      {/* the wardrobe round the mirror: the frame stands proud of the wall */}
      <group position={[X, 0, (M.z0 + M.z1) / 2]}>
        <Box s={[0.06, M.y1 - M.y0 + 0.16, 0.08]} p={[-0.03, (M.y0 + M.y1) / 2, -(M.z1 - M.z0) / 2 - 0.04]} m={trim} r={0.02} />
        <Box s={[0.06, M.y1 - M.y0 + 0.16, 0.08]} p={[-0.03, (M.y0 + M.y1) / 2, (M.z1 - M.z0) / 2 + 0.04]} m={trim} r={0.02} />
        <Box s={[0.06, 0.08, M.z1 - M.z0 + 0.16]} p={[-0.03, M.y1 + 0.04, 0]} m={trim} r={0.02} />
        <Box s={[0.06, 0.08, M.z1 - M.z0 + 0.16]} p={[-0.03, M.y0 - 0.04, 0]} m={trim} r={0.02} />
        {/* the other door of the wardrobe, plain */}
        <Box s={[0.08, 1.85, 0.9]} p={[-0.04, 0.925, -1.02]} m={toon(v === "maya" ? "#f5efe6" : "#4b4f78")} r={0.02} />
        <mesh position={[-0.1, 0.95, -0.62]} material={gloss("#c9a64b", 0.3)}>
          <boxGeometry args={[0.02, 0.18, 0.02]} />
        </mesh>
      </group>
      {/* the bed: frame, mattress, blanket (rumpled), pillow, headboard */}
      <group>
        <Box s={[BED.x1 - BED.x0, 0.2, BED.z1 - BED.z0]} p={[(BED.x0 + BED.x1) / 2, 0.1, (BED.z0 + BED.z1) / 2]} m={toon(v === "maya" ? "#f2ebe0" : "#3a3150")} r={0.03} />
        <Box s={[BED.x1 - BED.x0 - 0.04, 0.12, BED.z1 - BED.z0 - 0.04]} p={[(BED.x0 + BED.x1) / 2, 0.27, (BED.z0 + BED.z1) / 2]} m={toon(c.sheet)} r={0.05} />
        <Box s={[1.25, 0.07, BED.z1 - BED.z0 + 0.02]} p={[BED.x1 - 0.66, 0.345, (BED.z0 + BED.z1) / 2]} m={toon(c.blanket)} r={0.035} rot={[0, 0, 0.02]} />
        <Box s={[0.45, 0.07, 0.4]} p={[BED.x1 - 0.95, 0.4, (BED.z0 + BED.z1) / 2 + 0.1]} m={toon(c.blanket)} r={0.035} rot={[0.1, 0.4, 0.05]} />
        <Box s={[0.42, 0.11, 0.72]} p={[BED.x0 + 0.32, 0.38, (BED.z0 + BED.z1) / 2]} m={toon("#f4f2f8")} r={0.05} rot={[0, 0, 0.15]} />
        <Box s={[0.08, 0.75, BED.z1 - BED.z0]} p={[BED.x0 + 0.04, 0.375, (BED.z0 + BED.z1) / 2]} m={toon(v === "maya" ? "#f2ebe0" : "#2c2540")} r={0.03} />
      </group>
      {/* the nightstand and its lamp */}
      <group position={NIGHTSTAND}>
        <Box s={[0.42, 0.42, 0.42]} p={[0, 0.21, 0]} m={toon(v === "maya" ? "#fff6ec" : "#4b4f78")} r={0.03} />
        <mesh position={[0.1, 0.5, -0.08]} material={toon("#d9d2c4")} castShadow>
          <cylinderGeometry args={[0.025, 0.05, 0.16, 16]} />
        </mesh>
        <mesh position={[0.1, 0.63, -0.08]} material={toon(v === "maya" ? "#ffe0b0" : "#f0e3c8", { emissive: "#ffd28a", ei: v === "maya" ? 0.9 : 0.1 })}>
          <cylinderGeometry args={[0.07, 0.11, 0.13, 20, 1, true]} />
        </mesh>
        {v === "theo" ? <Can p={[-0.12, 0.42, 0.06]} rot={0.6} /> : null}
      </group>
      {/* the desk, the monitor, the cans, the chair */}
      <group>
        <Box s={[DESK.x1 - DESK.x0, 0.05, DESK.z1 - DESK.z0]} p={[(DESK.x0 + DESK.x1) / 2, DESK.top - 0.025, (DESK.z0 + DESK.z1) / 2]} m={toon(v === "maya" ? "#fff6ec" : "#2b2b35")} r={0.015} />
        {[DESK.x0 + 0.05, DESK.x1 - 0.05].map((x, i) => (
          <Box key={i} s={[0.05, DESK.top - 0.05, DESK.z1 - DESK.z0 - 0.05]} p={[x, (DESK.top - 0.05) / 2, (DESK.z0 + DESK.z1) / 2]} m={toon(v === "maya" ? "#fff6ec" : "#2b2b35")} r={0.01} />
        ))}
        {v === "theo" ? (
          <>
            <group position={[(DESK.x0 + DESK.x1) / 2 + 0.15, DESK.top, -2.28]}>
              <Box s={[0.08, 0.2, 0.06]} p={[0, 0.1, 0]} m={gloss("#16161c", 0.4)} r={0.01} />
              <Box s={[0.84, 0.5, 0.035]} p={[0, 0.42, 0.03]} m={gloss("#121218", 0.35)} r={0.015} />
              <mesh position={[0, 0.42, 0.049]} material={flat("#ffffff", monitor ? 1.25 : 0.05, { map: monitorTex() })}>
                <planeGeometry args={[0.8, 0.46]} />
              </mesh>
              <Box s={[0.6, 0.02, 0.18]} p={[0, 0.01, 0.32]} m={gloss("#1d1d26", 0.4)} r={0.008} />
            </group>
            <CanPyramid p={[DESK.x0 + 0.22, DESK.top, -2.0]} />
            <Can p={[DESK.x1 - 0.12, DESK.top, -1.9]} rot={2} />
            <Can p={[1.3, 0.04, -1.2]} rot={1} tip={Math.PI / 2} />
            <Can p={[0.2, 0.04, 0.9]} rot={2.2} tip={Math.PI / 2} />
            {/* the chair, a hoodie over it */}
            <group position={[1.25, 0, -1.25]} rotation={[0, 0.5, 0]}>
              <Box s={[0.48, 0.06, 0.46]} p={[0, 0.42, 0]} m={gloss("#22222c", 0.5)} r={0.02} />
              <Box s={[0.46, 0.6, 0.06]} p={[0, 0.76, 0.22]} m={gloss("#22222c", 0.5)} r={0.03} />
              <Box s={[0.5, 0.3, 0.1]} p={[0, 0.88, 0.22]} m={toon("#5a5f7a")} r={0.04} rot={[0.1, 0, 0.05]} />
              <mesh position={[0, 0.2, 0]} material={gloss("#3a3a44", 0.4)}>
                <cylinderGeometry args={[0.03, 0.03, 0.4, 10]} />
              </mesh>
              <mesh position={[0, 0.02, 0]} material={gloss("#3a3a44", 0.4)}>
                <cylinderGeometry args={[0.25, 0.25, 0.03, 20]} />
              </mesh>
            </group>
          </>
        ) : (
          <>
            {/* Maya's desk: a mirror, a plant, books */}
            <mesh position={[DESK.x0 + 0.4, DESK.top + 0.08, -2.2]} material={toon("#7bbf7b")} castShadow>
              <sphereGeometry args={[0.12, 16, 12]} />
            </mesh>
            <mesh position={[DESK.x0 + 0.4, DESK.top + 0.03, -2.2]} material={toon("#e5a27a")}>
              <cylinderGeometry args={[0.07, 0.06, 0.08, 16]} />
            </mesh>
            {[0, 1, 2].map((i) => (
              <Box key={i} s={[0.06, 0.24, 0.18]} p={[DESK.x1 - 0.2 - i * 0.07, DESK.top + 0.12, -2.25]} m={toon(["#ff8fab", "#ffd166", "#90be6d"][i])} r={0.008} />
            ))}
          </>
        )}
      </group>
      {/* posters */}
      <mesh position={[0.6, 1.75, -Z + 0.01]} material={toon("#ffffff", { map: posterTex(0, v) })}>
        <planeGeometry args={[0.48, 0.68]} />
      </mesh>
      <mesh position={[1.55, 1.55, -Z + 0.01]} material={toon("#ffffff", { map: posterTex(1, v) })}>
        <planeGeometry args={[0.42, 0.6]} />
      </mesh>
      <mesh position={[-X + 0.01, 1.6, 0.3]} rotation={[0, Math.PI / 2, 0]} material={toon("#ffffff", { map: posterTex(2, v) })}>
        <planeGeometry args={[0.5, 0.7]} />
      </mesh>
      {/* the light strip along the top of the back and left walls */}
      <Fx>
        <mesh position={[0, Hh - 0.06, -Z + 0.02]} material={flat(c.strip, 2.4)}>
          <boxGeometry args={[2 * X, 0.025, 0.02]} />
        </mesh>
        <mesh position={[-X + 0.02, Hh - 0.06, 0]} material={flat(c.strip, 2.4)}>
          <boxGeometry args={[0.02, 0.025, 2 * Z]} />
        </mesh>
      </Fx>
      {/* fairy lights for Maya */}
      {v === "maya" ? (
        <Fx>
          {Array.from({ length: 18 }, (_, i) => {
            const x = BED.x0 + 0.1 + i * 0.12;
            const y = 2.15 - 0.12 * Math.sin((i / 17) * Math.PI);
            const on = 0.75 + 0.25 * Math.sin(t * 3 + i * 1.7);
            return (
              <mesh key={i} position={[x, y, -Z + 0.04]} material={flat("#ffcf7a", 2.2 * on)}>
                <sphereGeometry args={[0.022, 8, 6]} />
              </mesh>
            );
          })}
        </Fx>
      ) : null}
    </group>
  );
};

/** The lights of the room (night: moonlight through the window, the strip, the monitor; Maya's: warm). */
export const RoomLights: React.FC<{ v: Variant; lamp?: number; monitor?: boolean; dawn?: number }> = ({ v, lamp = 0, monitor = true, dawn = 0 }) => {
  const c = PAL[v];
  return (
    <>
      <hemisphereLight args={[v === "maya" ? "#ffd9e6" : "#6f7cff", v === "maya" ? "#7a4a52" : "#1c1830", v === "maya" ? 1.1 : 0.9 + dawn]} />
      <ambientLight intensity={v === "maya" ? 0.45 : 0.25} color={v === "maya" ? "#ffe8ef" : "#8a90ff"} />
      {/* moonlight through the window */}
      <directionalLight position={[WINDOW.x + 1.2, 4.2, -5.5]} intensity={v === "maya" ? 0.5 : 1.1 + 1.6 * dawn} color={dawn > 0 ? "#ffd2a8" : "#9fb4ff"} castShadow shadow-mapSize={[1024, 1024]} shadow-camera-left={-4} shadow-camera-right={4} shadow-camera-top={4} shadow-camera-bottom={-4} shadow-bias={-0.0006} />
      <pointLight position={[0, ROOM.h - 0.2, -ROOM.z + 0.3]} intensity={1.4} distance={4} color={c.strip} />
      {v === "theo" && monitor ? <pointLight position={[1.4, 1.1, -1.7]} intensity={2.2} distance={3.2} color="#7d6bff" /> : null}
      {lamp > 0 || v === "maya" ? <pointLight position={[NIGHTSTAND[0] + 0.1, 0.8, NIGHTSTAND[2] + 0.1]} intensity={(v === "maya" ? 2.2 : 2.5) * Math.max(lamp, v === "maya" ? 1 : 0)} distance={3.5} color="#ffc98a" /> : null}
    </>
  );
};

export const Bedroom: React.FC<{ v?: Variant; t: number; monitor?: boolean; lights?: boolean; lamp?: number; dawn?: number }> = ({ v = "theo", t, monitor, lights = true, lamp, dawn }) => (
  <group>
    <Room v={v} t={t} monitor={monitor} />
    {lights ? <RoomLights v={v} monitor={monitor} lamp={lamp} dawn={dawn} /> : null}
  </group>
);

/** What the mirror shows: the room and its children flipped across the mirror's plane. */
export const Reflected: React.FC<{ v?: Variant; t: number; children?: React.ReactNode }> = ({ v = "theo", t, children }) => (
  <group position={[2 * ROOM.x, 0, 0]} scale={[-1, 1, 1]}>
    <Room v={v} t={t} />
    {children}
  </group>
);

/** The mirror's glass: a faint cool sheen and a streak, over the reflection. */
export const MirrorGlass: React.FC<{ shine?: number }> = ({ shine = 1 }) => {
  const tex = canvasTex("glow-mirror-sheen", 128, 256, (g) => {
    g.clearRect(0, 0, 128, 256);
    const gr = g.createLinearGradient(0, 0, 128, 256);
    gr.addColorStop(0, "rgba(255,255,255,0)");
    gr.addColorStop(0.42, "rgba(255,255,255,0)");
    gr.addColorStop(0.47, "rgba(255,255,255,0.35)");
    gr.addColorStop(0.52, "rgba(255,255,255,0)");
    gr.addColorStop(0.6, "rgba(255,255,255,0.18)");
    gr.addColorStop(0.64, "rgba(255,255,255,0)");
    g.fillStyle = gr;
    g.fillRect(0, 0, 128, 256);
  });
  return (
    <Fx>
      <mesh position={[ROOM.x - 0.005, (MIRROR.y0 + MIRROR.y1) / 2, (MIRROR.z0 + MIRROR.z1) / 2]} rotation={[0, -Math.PI / 2, 0]} material={flat("#d8e6ff", 0.9 * shine, { map: tex, opacity: 0.6, additive: true })}>
        <planeGeometry args={[MIRROR.z1 - MIRROR.z0, MIRROR.y1 - MIRROR.y0]} />
      </mesh>
    </Fx>
  );
};
