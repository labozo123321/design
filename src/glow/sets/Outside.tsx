import React, { useMemo } from "react";
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { canvasTex, flat, gloss, hash, toon } from "../../lift/toon";
import { Fx } from "../../lift/Fx";
import { SkyDome } from "../../lift/sets/common";
import { LIFT_FONT } from "../../lift/fonts";

/**
 * The school hallway (lockers, tiles, ceiling lights, a bright window at the end; autumn leaves for
 * the October memory) and the beach at sunset (the goal: sand, the sea with the sun's path on it,
 * palms, a towel).
 */

// ============================================================================================ hallway
export const HALL = { x: 1.7, z0: 5, z1: -16, h: 2.7 };

const lockerTex = (col: string) =>
  canvasTex(`glow-locker|${col}`, 256, 512, (g) => {
    g.fillStyle = col;
    g.fillRect(0, 0, 256, 512);
    for (let i = 0; i < 2; i++) {
      const x = i * 128;
      g.fillStyle = "rgba(0,0,0,0.28)";
      g.fillRect(x, 0, 4, 512);
      g.fillStyle = "rgba(255,255,255,0.12)";
      g.fillRect(x + 4, 0, 3, 512);
      // vents
      g.fillStyle = "rgba(0,0,0,0.3)";
      for (let v = 0; v < 4; v++) g.fillRect(x + 34, 40 + v * 14, 60, 6);
      for (let v = 0; v < 4; v++) g.fillRect(x + 34, 420 + v * 14, 60, 6);
      // handle
      g.fillStyle = "#cfd4dc";
      g.fillRect(x + 100, 230, 10, 50);
      g.fillStyle = "rgba(0,0,0,0.25)";
      g.fillRect(x + 104, 226, 10, 6);
    }
  });

const tileTex = () =>
  canvasTex("glow-tiles", 512, 512, (g) => {
    for (let r = 0; r < 8; r++)
      for (let c = 0; c < 8; c++) {
        const k = (r + c) % 2 === 0;
        g.fillStyle = k ? "#e8e4da" : "#d9d3c6";
        if (hash(r * 8 + c) > 0.88) g.fillStyle = "#6fa8a0";
        g.fillRect(c * 64, r * 64, 64, 64);
      }
    g.strokeStyle = "rgba(0,0,0,0.08)";
    g.lineWidth = 2;
    for (let i = 0; i <= 8; i++) {
      g.beginPath();
      g.moveTo(i * 64, 0);
      g.lineTo(i * 64, 512);
      g.moveTo(0, i * 64);
      g.lineTo(512, i * 64);
      g.stroke();
    }
  }, { repeat: [3, 22] });

let floorM: THREE.MeshStandardMaterial | null = null;
const floorMat = () => (floorM ??= new THREE.MeshStandardMaterial({ map: tileTex(), roughness: 0.22, metalness: 0 }));

const boardTex = () =>
  canvasTex("glow-board", 512, 300, (g) => {
    g.fillStyle = "#b88a5a";
    g.fillRect(0, 0, 512, 300);
    const notes = ["#fff3a8", "#ffc7d9", "#bfe6ff", "#d4f5c4", "#ffffff"];
    for (let i = 0; i < 9; i++) {
      g.save();
      g.translate(40 + (i % 5) * 95 + hash(i) * 20, 40 + Math.floor(i / 5) * 130 + hash(i + 5) * 30);
      g.rotate((hash(i + 2) - 0.5) * 0.3);
      g.fillStyle = notes[i % 5];
      g.fillRect(0, 0, 80, 95);
      g.fillStyle = "rgba(0,0,0,0.35)";
      for (let l = 0; l < 4; l++) g.fillRect(10, 22 + l * 16, 40 + hash(i * 3 + l) * 22, 5);
      g.fillStyle = "#e5484d";
      g.beginPath();
      g.arc(40, 6, 6, 0, Math.PI * 2);
      g.fill();
      g.restore();
    }
    g.fillStyle = "#ffffff";
    g.font = `900 36px ${LIFT_FONT}`;
    g.fillText("SPRING DANCE", 140, 285);
  });

const daylightTex = () =>
  canvasTex("glow-daylight", 256, 256, (g) => {
    const gr = g.createLinearGradient(0, 0, 0, 256);
    gr.addColorStop(0, "#bfe3ff");
    gr.addColorStop(0.7, "#f4fbff");
    gr.addColorStop(0.71, "#9ccf7a");
    gr.addColorStop(1, "#7fb85f");
    g.fillStyle = gr;
    g.fillRect(0, 0, 256, 256);
    g.fillStyle = "#6a9e52";
    for (let i = 0; i < 6; i++) {
      g.beginPath();
      g.arc(20 + i * 45, 180, 26 + hash(i) * 14, 0, Math.PI * 2);
      g.fill();
    }
  });

const rbox = new Map<string, THREE.BufferGeometry>();
const RB = (w: number, h: number, d: number, r = 0.02) => {
  const k = `${w}|${h}|${d}|${r}`;
  let g = rbox.get(k);
  if (!g) rbox.set(k, (g = new RoundedBoxGeometry(w, h, d, 2, r)));
  return g;
};

/** Autumn leaves drifting down (the October memory): instanced, positions from t. */
export const Leaves: React.FC<{ t: number; n?: number; center?: [number, number, number]; spread?: [number, number, number]; amount?: number }> = ({ t, n = 70, center = [0, 1.4, -2], spread = [3, 1.6, 5], amount = 1 }) => {
  const geo = useMemo(() => {
    const s = new THREE.Shape();
    s.moveTo(0, -0.05);
    s.quadraticCurveTo(0.045, 0, 0, 0.05);
    s.quadraticCurveTo(-0.045, 0, 0, -0.05);
    return new THREE.ShapeGeometry(s, 4);
  }, []);
  const cols = ["#f28c28", "#e5484d", "#f5b82e", "#c8571b"];
  return (
    <group>
      {Array.from({ length: Math.round(n * amount) }, (_, i) => {
        const fall = 0.35 + hash(i * 3) * 0.3;
        const y = center[1] + spread[1] - (((t * fall + hash(i) * 10) % 3.2) / 3.2) * spread[1] * 2;
        const x = center[0] + (hash(i + 7) - 0.5) * spread[0] * 2 + 0.15 * Math.sin(t * 1.4 + i);
        const z = center[2] + (hash(i + 13) - 0.5) * spread[2] * 2;
        return <mesh key={i} geometry={geo} position={[x, y, z]} rotation={[t * (1 + hash(i)) + i, t * 0.8 + i * 2, i]} material={toon(cols[i % 4], { side: THREE.DoubleSide })} />;
      })}
    </group>
  );
};

export const Hallway: React.FC<{ t: number; warm?: number }> = ({ t, warm = 0 }) => {
  const { x: X, z0, z1, h } = HALL;
  const L = z0 - z1;
  const cz = (z0 + z1) / 2;
  const lockers = ["#2f8f9d", "#2f8f9d", "#e0a63a", "#2f8f9d", "#2f8f9d"];
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, cz]} receiveShadow material={floorMat()}>
        <planeGeometry args={[2 * X, L]} />
      </mesh>
      <mesh rotation={[Math.PI / 2, 0, 0]} position={[0, h, cz]} material={toon("#f2efe8")}>
        <planeGeometry args={[2 * X, L]} />
      </mesh>
      {/* walls above the lockers */}
      {[-1, 1].map((s) => (
        <mesh key={s} position={[s * X, h / 2, cz]} rotation={[0, -s * Math.PI / 2, 0]} material={toon("#efe6d2")} receiveShadow>
          <planeGeometry args={[L, h]} />
        </mesh>
      ))}
      {/* lockers: runs of eight with a gap for a door or a board */}
      {[-1, 1].map((s) =>
        Array.from({ length: 5 }, (_, k) => {
          const zc = z0 - 2 - k * 4.1 + (s > 0 ? 1.2 : 0);
          return (
            <group key={`${s}${k}`}>
              <mesh geometry={RB(0.32, 1.55, 2.4, 0.015)} position={[s * (X - 0.16), 0.8, zc]} castShadow receiveShadow material={toon("#ffffff", { map: lockerTex(lockers[(k + (s > 0 ? 2 : 0)) % 5]) })} />
              {k % 2 === 0 ? (
                <mesh position={[s * (X - 0.005), 1.45, zc - 2.05]} rotation={[0, -s * Math.PI / 2, 0]} material={toon("#ffffff", { map: boardTex() })}>
                  <planeGeometry args={[1.3, 0.76]} />
                </mesh>
              ) : (
                <mesh geometry={RB(0.08, 2.0, 1.0, 0.02)} position={[s * (X - 0.02), 1.0, zc - 2.05]} material={toon("#9a6b45")} />
              )}
            </group>
          );
        }),
      )}
      {/* ceiling lights */}
      <Fx>
        {Array.from({ length: 7 }, (_, i) => (
          <mesh key={i} position={[0, h - 0.01, z0 - 1.5 - i * 3]} rotation={[Math.PI / 2, 0, 0]} material={flat("#fffaf0", 1.6)}>
            <planeGeometry args={[0.6, 1.3]} />
          </mesh>
        ))}
        {/* the window at the end: daylight */}
        <mesh position={[0, 1.35, z1 + 0.01]} material={flat("#ffffff", 1.35, { map: daylightTex() })}>
          <planeGeometry args={[2.4, 1.9]} />
        </mesh>
      </Fx>
      <mesh position={[0, h / 2, z1]} material={toon("#efe6d2")}>
        <planeGeometry args={[2 * X, h]} />
      </mesh>
      {/* lights */}
      <hemisphereLight args={[warm > 0 ? "#ffe2b8" : "#fff6e6", "#8a7a66", 1.3]} />
      <ambientLight intensity={0.35} />
      <directionalLight position={[2, 5, 3]} intensity={1.6} color={warm > 0 ? "#ffcf8f" : "#fffaf0"} castShadow shadow-mapSize={[1024, 1024]} shadow-camera-left={-5} shadow-camera-right={5} shadow-camera-top={8} shadow-camera-bottom={-8} shadow-bias={-0.0006} />
      <pointLight position={[0, 1.5, z1 + 1]} intensity={3} distance={8} color="#fff4dc" />
      {warm > 0 ? <Leaves t={t} amount={warm} center={[0, 1.4, -3]} /> : null}
    </group>
  );
};

// ============================================================================================== beach
const seaTex = () =>
  canvasTex("glow-sea", 512, 1024, (g) => {
    const gr = g.createLinearGradient(0, 0, 0, 1024);
    gr.addColorStop(0, "#ffb27a");
    gr.addColorStop(0.08, "#e98f7a");
    gr.addColorStop(0.3, "#5f78b8");
    gr.addColorStop(1, "#1f5d8c");
    g.fillStyle = gr;
    g.fillRect(0, 0, 512, 1024);
    // ripples
    for (let i = 0; i < 400; i++) {
      const y = Math.pow(hash(i), 1.6) * 1024;
      const w = 6 + (y / 1024) * 50;
      g.fillStyle = `rgba(255,255,255,${0.06 + 0.1 * hash(i + 3)})`;
      g.fillRect(hash(i + 1) * 512, y, w, 1 + y / 400);
    }
  });

const glintTex = () =>
  canvasTex("glow-glints", 256, 512, (g) => {
    g.clearRect(0, 0, 256, 512);
    for (let i = 0; i < 260; i++) {
      const y = Math.pow(hash(i * 1.7), 1.3) * 512;
      const spread = 20 + (y / 512) * 100;
      const x = 128 + (hash(i * 2.3) - 0.5) * spread * 2;
      const w = 4 + (y / 512) * 26;
      g.fillStyle = `rgba(255,230,170,${0.5 + 0.5 * hash(i)})`;
      g.fillRect(x - w / 2, y, w, 1.5 + y / 200);
    }
  });

const sandTex = () =>
  canvasTex("glow-sand", 512, 512, (g) => {
    g.fillStyle = "#f0d3a0";
    g.fillRect(0, 0, 512, 512);
    for (let i = 0; i < 2500; i++) {
      g.fillStyle = hash(i) > 0.5 ? "rgba(255,240,210,0.5)" : "rgba(180,140,90,0.35)";
      g.fillRect(hash(i + 1) * 512, hash(i + 2) * 512, 2, 2);
    }
  }, { repeat: [6, 6] });

const towelTex = () =>
  canvasTex("glow-towel", 256, 512, (g) => {
    const c = ["#ff5d8f", "#ffffff", "#ffd166", "#ffffff", "#2ec4b6"];
    for (let i = 0; i < 10; i++) {
      g.fillStyle = c[i % 5];
      g.fillRect(0, i * 51.2, 256, 51.2);
    }
  });

/** A palm: a bending trunk of rings and a crown of leaves. */
const Palm: React.FC<{ p: [number, number, number]; h?: number; bend?: number; rot?: number; t: number; seed?: number }> = ({ p, h = 3.2, bend = 0.7, rot = 0, t, seed = 0 }) => {
  const rings = 14;
  const top = new THREE.Vector3(bend, h, 0);
  const leaf = useMemo(() => {
    const s = new THREE.Shape();
    s.moveTo(0, 0);
    s.quadraticCurveTo(0.6, 0.28, 1.4, -0.1);
    s.quadraticCurveTo(0.6, 0.06, 0, 0);
    const g = new THREE.ExtrudeGeometry(s, { depth: 0.01, bevelEnabled: false, curveSegments: 10 });
    return g;
  }, []);
  return (
    <group position={p} rotation={[0, rot, 0]}>
      {Array.from({ length: rings }, (_, i) => {
        const k = i / rings;
        const x = bend * k * k;
        const y = h * k;
        return (
          <mesh key={i} position={[x, y + h / rings / 2, 0]} rotation={[0, 0, -2 * bend * k / h * 1.2]} material={toon(i % 2 ? "#8a5a3b" : "#7a4e33")} castShadow>
            <cylinderGeometry args={[0.1 - 0.035 * k, 0.12 - 0.035 * k, h / rings + 0.02, 10]} />
          </mesh>
        );
      })}
      <group position={top.toArray()}>
        {Array.from({ length: 8 }, (_, i) => (
          <mesh key={i} geometry={leaf} rotation={[0.2 * Math.sin(t * 1.3 + i + seed), (i / 8) * Math.PI * 2, -0.35 + 0.06 * Math.sin(t * 1.7 + i * 2 + seed)]} material={toon(i % 2 ? "#2f7d4a" : "#3a9a58", { side: THREE.DoubleSide })} castShadow />
        ))}
        {[0, 1, 2].map((i) => (
          <mesh key={i} position={[0.08 * Math.cos(i * 2), -0.08, 0.08 * Math.sin(i * 2)]} material={toon("#6b4a2b")}>
            <sphereGeometry args={[0.08, 10, 8]} />
          </mesh>
        ))}
      </group>
    </group>
  );
};

/** The beach faces -z (the sea and the sun out there). */
export const Beach: React.FC<{ t: number; gold?: number }> = ({ t, gold = 1 }) => {
  const glint = glintTex();
  glint.wrapT = THREE.RepeatWrapping;
  glint.offset.y = (t * 0.05) % 1;
  return (
    <group>
      <SkyDome
        stops={[
          [0, "#3b3f8f"],
          [0.3, "#8c5fb0"],
          [0.43, "#ff8a6b"],
          [0.5, "#ffd38a"],
          [0.52, "#ffe7b0"],
          [1, "#ffe7b0"],
        ]}
      />
      {/* the sun, low, and its halo */}
      <Fx>
        <mesh position={[0, 6, -180]} material={flat("#fff2c4", 2.6)}>
          <circleGeometry args={[11, 48]} />
        </mesh>
        <mesh position={[0, 6, -181]} material={flat("#ffb36b", 1.1, { opacity: 0.35, additive: true })}>
          <circleGeometry args={[30, 48]} />
        </mesh>
        {/* the sea */}
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.08, -95]} material={flat("#ffffff", 1, { map: seaTex() })}>
          <planeGeometry args={[400, 180]} />
        </mesh>
        <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.07, -60]} material={flat("#ffffff", 1.5, { map: glint, additive: true })}>
          <planeGeometry args={[40, 110]} />
        </mesh>
        {/* foam lines rolling in */}
        {[0, 1, 2].map((i) => {
          const ph = ((t * 0.22 + i / 3) % 1);
          return (
            <mesh key={i} rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.06 + 0.002 * i, -6.5 + ph * 3.2]} material={flat("#ffffff", 1.1, { opacity: 0.55 * Math.sin(ph * Math.PI), additive: false })}>
              <planeGeometry args={[60, 0.12 + 0.1 * ph]} />
            </mesh>
          );
        })}
      </Fx>
      {/* sand, a wet band */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0, 10]} receiveShadow material={toon("#ffffff", { map: sandTex() })}>
        <planeGeometry args={[120, 34]} />
      </mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.03, -5]} material={gloss("#c9a477", 0.25)}>
        <planeGeometry args={[120, 4]} />
      </mesh>
      <Palm p={[-3.2, 0, -1.5]} t={t} bend={0.9} rot={0.2} />
      <Palm p={[4.2, 0, -0.5]} t={t} h={3.8} bend={-0.6} rot={0.4} seed={2} />
      <Palm p={[-6.5, 0, 1.5]} t={t} h={2.8} bend={0.5} rot={2} seed={4} />
      {/* a towel and an umbrella */}
      <mesh rotation={[-Math.PI / 2, 0, 0.25]} position={[1.6, 0.01, 1.2]} material={toon("#ffffff", { map: towelTex() })} receiveShadow>
        <planeGeometry args={[0.7, 1.4]} />
      </mesh>
      <group position={[2.4, 0, 0.6]} rotation={[0.08, 0, -0.1]}>
        <mesh position={[0, 0.8, 0]} material={toon("#f4f2ee")} castShadow>
          <cylinderGeometry args={[0.02, 0.02, 1.6, 8]} />
        </mesh>
        <mesh position={[0, 1.55, 0]} material={toon("#ff5d8f", { side: THREE.DoubleSide })} castShadow>
          <coneGeometry args={[0.9, 0.35, 12, 1, true]} />
        </mesh>
      </group>
      <hemisphereLight args={["#ffd9b8", "#c9905e", 1.25 * gold]} />
      <ambientLight intensity={0.3} color="#ffe2c8" />
      <directionalLight position={[2, 4, -12]} intensity={2.2 * gold} color="#ffbe7a" castShadow shadow-mapSize={[1024, 1024]} shadow-camera-left={-6} shadow-camera-right={6} shadow-camera-top={6} shadow-camera-bottom={-6} shadow-bias={-0.0006} />
      <directionalLight position={[-3, 3, 6]} intensity={0.7} color="#b7a8ff" />
    </group>
  );
};
