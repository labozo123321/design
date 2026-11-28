import React, { useMemo } from "react";
import * as THREE from "three";
import { canvasTex, hash } from "../../lift/toon";
import { Fx } from "../../lift/Fx";
import { plastic, glowMat } from "../mats";
import { Merged } from "./Merged";

/**
 * Sky and weather, all driven by one mood (0 = a bright game afternoon, 1 = a dark ash storm lit red
 * from below): the sky dome, the clouds, the volcano on the horizon with its plume (and lightning in
 * it once things turn), falling ash, the sun and the lava's glow.
 */

const mixHex = (a: string, b: string, k: number) => "#" + new THREE.Color(a).lerp(new THREE.Color(b), Math.max(0, Math.min(1, k))).getHexString();

export const skyColors = (m: number) => ({
  top: mixHex("#3d8fff", "#16090f", m),
  mid: mixHex("#8cc6ff", "#4a1a1a", m),
  hor: mixHex("#e4f3ff", "#c8522a", m),
  low: mixHex("#f2f7ff", "#ff7a36", m),
});

const SkyDome: React.FC<{ m: number }> = ({ m }) => {
  const q = Math.round(Math.max(0, Math.min(1, m)) * 24) / 24;
  const c = skyColors(q);
  const tex = canvasTex(`lava-sky|${q}`, 8, 512, (g) => {
    const gr = g.createLinearGradient(0, 0, 0, 512);
    gr.addColorStop(0, c.top);
    gr.addColorStop(0.3, c.mid);
    gr.addColorStop(0.49, c.hor);
    gr.addColorStop(0.53, c.low);
    gr.addColorStop(1, c.low);
    g.fillStyle = gr;
    g.fillRect(0, 0, 8, 512);
  });
  const mat = useMemo(() => new THREE.MeshBasicMaterial({ side: THREE.BackSide, depthWrite: false, toneMapped: true }), []);
  mat.map = tex;
  mat.needsUpdate = true;
  return (
    <Fx>
      <mesh material={mat} renderOrder={-10}>
        <sphereGeometry args={[1800, 32, 32]} />
      </mesh>
    </Fx>
  );
};

/** Puffy clouds, white in the sun and bruised grey-red in the storm. */
const Clouds: React.FC<{ m: number; t: number }> = ({ m, t }) => {
  // colours in a dozen steps, so the merged clouds rebuild only a dozen times in the whole film
  const mq = Math.round(Math.max(0, Math.min(1, m)) * 12) / 12;
  const col = mixHex("#ffffff", "#3b2a2e", mq);
  const under = mixHex("#e6eefc", "#8a3a22", mq);
  const items = useMemo(() => {
    const out: { x: number; y: number; z: number; s: number; seed: number }[] = [];
    for (let i = 0; i < 26; i++) {
      const a = hash(i * 3.7) * Math.PI * 2;
      const r = 140 + hash(i * 5.1) * 420;
      out.push({ x: Math.cos(a) * r, y: 70 + hash(i * 2.3) * 90, z: Math.sin(a) * r, s: 10 + hash(i * 1.9) * 16, seed: i });
    }
    return out;
  }, []);
  return (
    <group position={[t * 0.6, 0, 0]}>
      <Merged key={col}>
      {items.map((c) => (
        <group key={c.seed} position={[c.x, c.y, c.z]} scale={c.s}>
          {[0, 1, 2, 3, 4].map((j) => {
            const x = (j - 2) * 0.62 + (hash(c.seed + j) - 0.5) * 0.3;
            const r = 0.55 + hash(c.seed * 3 + j) * 0.4 - Math.abs(x) * 0.12;
            return (
              <mesh key={j} position={[x, r * 0.3, (hash(c.seed * 2 + j) - 0.5) * 0.5]} scale={[r, r * 0.8, r]} material={plastic(j % 2 ? col : under, 0.95)}>
                <sphereGeometry args={[1, 16, 12]} />
              </mesh>
            );
          })}
        </group>
      ))}
      </Merged>
    </group>
  );
};

const puffTex = () =>
  canvasTex("soft-puff", 128, 128, (g) => {
    const gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
    gr.addColorStop(0, "rgba(255,255,255,1)");
    gr.addColorStop(0.45, "rgba(255,255,255,0.75)");
    gr.addColorStop(1, "rgba(255,255,255,0)");
    g.fillStyle = gr;
    g.fillRect(0, 0, 128, 128);
  });

export const VOLCANO = { x: -170, z: -330, r: 120, h: 95 };

/** The volcano on the horizon: a dark cone with a glowing crater, lava running down it, and a plume. */
const Volcano: React.FC<{ m: number; t: number; erupt: number }> = ({ m, t, erupt }) => {
  const { x, z, r, h } = VOLCANO;
  const rock = plastic(mixHex("#6b5a55", "#2a1d1c", m), 0.95);
  const geo = useMemo(() => {
    const g = new THREE.CylinderGeometry(r * 0.16, r, h, 64, 10, true);
    const p = g.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const px = p.getX(i);
      const py = p.getY(i);
      const pz = p.getZ(i);
      const a = Math.atan2(pz, px);
      const k = 1 + 0.06 * Math.sin(a * 9 + py * 0.05) + 0.04 * Math.sin(a * 23);
      p.setXYZ(i, px * k, py, pz * k);
    }
    g.computeVertexNormals();
    return g;
  }, [r, h]);
  const plume: React.ReactNode[] = [];
  const pc = mixHex("#d8d2cc", "#2b1f22", m);
  for (let i = 0; i < 34; i++) {
    const life = 14;
    const ph = (t / life + hash(i * 2.7)) % 1;
    const y = h + ph * (160 + erupt * 80);
    const s = 14 + ph * 60 + hash(i) * 12;
    const dx = (hash(i * 5.3) - 0.5) * 30 * ph + ph * 70;
    plume.push(
      <sprite key={i} position={[dx, y, (hash(i * 1.1) - 0.5) * 30]} scale={[s, s, 1]}>
        <spriteMaterial map={puffTex()} color={pc} transparent opacity={0.85 * Math.sin(Math.min(1, ph * 6) * Math.PI * 0.5) * (1 - ph * 0.6)} depthWrite={false} />
      </sprite>,
    );
  }
  const bolt = m > 0.55 ? lightning(t) : 0;
  return (
    <group position={[x, 0, z]}>
      <mesh geometry={geo} material={rock} position={[0, h / 2, 0]} />
      <Fx>
        <mesh position={[0, h + 0.5, 0]} rotation={[-Math.PI / 2, 0, 0]} material={glowMat("#ff6a1f", 2.6 + erupt * 2)}>
          <circleGeometry args={[r * 0.15, 32]} />
        </mesh>
        {[0.3, 1.4, 2.6, 4.1, 5.2].map((a, i) => (
          <mesh key={i} position={[Math.cos(a) * r * 0.45, h * 0.55, Math.sin(a) * r * 0.45]} rotation={[0, -a + Math.PI / 2, Math.atan2(r * 0.84, h)]} material={glowMat("#ff5a14", 2.0 + erupt)}>
            <planeGeometry args={[3 + i, h * 0.95]} />
          </mesh>
        ))}
        <group>{plume}</group>
        {bolt > 0 ? <Bolt t={t} k={bolt} h={h} /> : null}
      </Fx>
    </group>
  );
};

/** Volcanic lightning: on for a few frames every couple of seconds. */
export const lightning = (t: number) => {
  const period = 2.3;
  const ph = t % period;
  const n = Math.floor(t / period);
  if (hash(n * 1.37) < 0.25) return 0;
  return ph < 0.08 ? 1 : ph > 0.13 && ph < 0.18 ? 0.7 : 0;
};
const Bolt: React.FC<{ t: number; k: number; h: number }> = ({ t, k, h }) => {
  const n = Math.floor(t / 2.3);
  const pts: THREE.Vector3[] = [];
  let px = (hash(n * 3.1) - 0.5) * 40;
  let py = h + 150;
  for (let i = 0; i < 9; i++) {
    pts.push(new THREE.Vector3(px, py, 0));
    px += (hash(n * 7 + i) - 0.5) * 26;
    py -= 16 + hash(n + i * 2) * 8;
  }
  const geo = new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), 40, 0.9, 5, false);
  return (
    <mesh geometry={geo} material={glowMat("#e8e4ff", 5 * k)} position={[0, 0, 20]} />
  );
};

/** Ash drifting down through the shot (only in the storm). */
export const Ash: React.FC<{ t: number; center: THREE.Vector3; n?: number; amount: number }> = ({ t, center, n = 260, amount }) => {
  const geo = useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3));
    return g;
  }, [n]);
  const mat = useMemo(() => new THREE.PointsMaterial({ size: 0.07, color: "#9a8f8c", transparent: true, opacity: 0.8, depthWrite: false, map: puffTex() }), []);
  mat.opacity = 0.8 * amount;
  const p = geo.attributes.position as THREE.BufferAttribute;
  const box = 16;
  for (let i = 0; i < n; i++) {
    const fall = 0.6 + hash(i * 1.9) * 0.8;
    const y = ((hash(i * 3.3) * box - t * fall) % box + box) % box;
    const x = ((hash(i * 7.7) * box + t * 0.7 + Math.sin(t * 0.8 + i) * 0.4) % box + box) % box;
    const z = ((hash(i * 5.5) * box + Math.cos(t * 0.6 + i) * 0.4) % box + box) % box;
    p.setXYZ(i, center.x + x - box / 2, center.y + y - box / 2, center.z + z - box / 2);
  }
  p.needsUpdate = true;
  if (amount <= 0.01) return null;
  return (
    <Fx>
      <points geometry={geo} material={mat} frustumCulled={false} />
    </Fx>
  );
};

/** Lights for the mood: the sun (casting shadows over `shadowAt`), the sky/lava fill, the lava's glow from below. */
export const Lights: React.FC<{ m: number; glow: number; shadowAt?: [number, number, number]; shadowSize?: number; flash?: number }> = ({ m, glow, shadowAt = [0, 0, 0], shadowSize = 30, flash = 0 }) => {
  const sunDir = new THREE.Vector3(0.55, 0.75, 0.38).normalize();
  const target = useMemo(() => new THREE.Object3D(), []);
  target.position.set(...shadowAt);
  const sunPos = new THREE.Vector3(...shadowAt).add(sunDir.clone().multiplyScalar(80));
  return (
    <>
      <primitive object={target} />
      <directionalLight
        position={sunPos}
        target={target}
        intensity={2.7 * (1 - m) + 0.55 * m}
        color={mixHex("#fff4e2", "#ff9a7a", m)}
        castShadow
        shadow-mapSize={[2048, 2048]}
        shadow-camera-left={-shadowSize}
        shadow-camera-right={shadowSize}
        shadow-camera-top={shadowSize}
        shadow-camera-bottom={-shadowSize}
        shadow-camera-near={1}
        shadow-camera-far={200}
        shadow-bias={-0.0004}
        shadow-normalBias={0.03}
      />
      <hemisphereLight args={[mixHex("#cfe6ff", "#4a2a33", m), mixHex("#ffc79a", "#ff6a2a", m), 0.95 - 0.25 * m]} />
      <directionalLight position={[0.3, -1, 0.2]} intensity={glow} color="#ff6a28" />
      <directionalLight position={[-0.4, 0.8, -0.6]} intensity={2.5 * flash} color="#dcd8ff" />
    </>
  );
};

export const Sky: React.FC<{ m: number; t: number; erupt?: number }> = ({ m, t, erupt = 0 }) => (
  <group>
    <SkyDome m={m} />
    <Clouds m={m} t={t} />
    <Volcano m={m} t={t} erupt={erupt} />
  </group>
);
