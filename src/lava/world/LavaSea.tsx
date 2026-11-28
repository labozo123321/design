import React, { useMemo } from "react";
import * as THREE from "three";
import { Fx } from "../../lift/Fx";
import { canvasTex, hash } from "../../lift/toon";
import { glowMat } from "../mats";

/**
 * The lava sea: one big plane at the lava's level with a shader of drifting crust plates over bright
 * molten cracks (bright enough to bloom), open molten patches, and a heat haze toward the horizon. It
 * can also turn to stone in a spreading circle (where water hits it), with a hot steaming rim and
 * cracks that cool from orange to dark. Bubbles swell and pop on it; embers rise off it.
 */

const VERT = /* glsl */ `
varying vec3 vW;
void main() {
  vec4 w = modelMatrix * vec4(position, 1.0);
  vW = w.xyz;
  gl_Position = projectionMatrix * viewMatrix * w;
}`;

const FRAG = /* glsl */ `
uniform float uTime;
uniform vec3 uCam;
uniform vec3 uHaze;
uniform float uHazeNear;
uniform float uHazeFar;
uniform vec4 uStone;   // xz centre, radius, cool (0 hot .. 1 cold)
uniform float uSurge;  // 0..1 brighter and churning while it rises
uniform float uBright;
varying vec3 vW;

vec2 h2(vec2 p) { p = vec2(dot(p, vec2(127.1, 311.7)), dot(p, vec2(269.5, 183.3))); return fract(sin(p) * 43758.5453); }
float h1(vec2 p) { return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
float noise(vec2 p) {
  vec2 i = floor(p), f = fract(p);
  vec2 u = f * f * (3.0 - 2.0 * f);
  return mix(mix(h1(i), h1(i + vec2(1.0, 0.0)), u.x), mix(h1(i + vec2(0.0, 1.0)), h1(i + vec2(1.0, 1.0)), u.x), u.y);
}
float fbm(vec2 p) {
  float s = 0.0, a = 0.5;
  for (int i = 0; i < 4; i++) { s += a * noise(p); p = p * 2.07 + vec2(1.7, 9.2); a *= 0.5; }
  return s;
}
// distance between the nearest and second-nearest cell points: ~0 on a crack between plates
float cells(vec2 x, float speed) {
  vec2 n = floor(x), f = fract(x);
  float f1 = 8.0, f2 = 8.0;
  for (int j = -1; j <= 1; j++)
    for (int i = -1; i <= 1; i++) {
      vec2 g = vec2(float(i), float(j));
      vec2 o = h2(n + g);
      o = 0.5 + 0.42 * sin(uTime * speed + 6.2831 * o);
      vec2 r = g + o - f;
      float d = dot(r, r);
      if (d < f1) { f2 = f1; f1 = d; } else if (d < f2) { f2 = d; }
    }
  return sqrt(f2) - sqrt(f1);
}

void main() {
  float dist = length(vW - uCam);
  float haze = smoothstep(uHazeNear, uHazeFar, dist);
  if (haze > 0.995) { gl_FragColor = vec4(uHaze, 1.0); return; }
  vec2 p = vW.xz;
  vec2 q = p * 0.085;
  vec2 w = vec2(fbm(q * 0.7 + vec2(0.0, uTime * 0.03)), fbm(q * 0.7 + vec2(5.2, -uTime * 0.025)));
  vec2 cp = q * 1.8 + w * 1.5 + vec2(uTime * 0.02, uTime * 0.012) * (1.0 + 2.0 * uSurge);
  float e = cells(cp, 0.3 + uSurge * 0.6);
  // thin bright cracks, wider where the crust is breaking up
  float melt = smoothstep(0.5, 0.85, fbm(cp * 0.55 - uTime * 0.04));
  float crust = smoothstep(0.015, 0.09 + 0.2 * melt + 0.15 * uSurge, e);
  float heat = fbm(cp * 1.4 + uTime * 0.06);
  float pulse = 0.88 + 0.12 * sin(uTime * 1.9 + heat * 7.0);
  vec3 hot = mix(vec3(1.0, 0.26, 0.03), vec3(1.0, 0.72, 0.28), smoothstep(0.3, 0.85, heat)) * (1.9 + uSurge * 1.5) * pulse * uBright;
  vec3 crustC = mix(vec3(0.09, 0.03, 0.022), vec3(0.36, 0.085, 0.03), smoothstep(0.25, 0.9, heat)) * (0.8 + 0.4 * uBright);
  vec3 col = mix(hot, crustC, crust * (1.0 - melt * 0.8));
  // a faint glow over everything, so even the crust reads as hot
  col += vec3(0.25, 0.05, 0.0) * uBright;

  if (uStone.z > 0.0) {
    float d = length(p - uStone.xy);
    float rr = uStone.z * (1.0 + 0.16 * (fbm(p * 0.22) - 0.5) + 0.05 * (noise(p * 1.3) - 0.5));
    float inside = 1.0 - smoothstep(rr - 0.5, rr + 0.25, d);
    float rim = exp(-pow((d - rr) / 1.1, 2.0));
    float g = fbm(p * 0.9);
    vec3 rock = mix(vec3(0.13, 0.12, 0.13), vec3(0.32, 0.29, 0.28), g) * (0.85 + 0.3 * noise(p * 4.0));
    float cr = 1.0 - smoothstep(0.0, 0.06, cells(p * 0.55 + 3.1, 0.0));
    vec3 glowCr = mix(vec3(1.0, 0.32, 0.05) * 2.4, vec3(0.5, 0.06, 0.02), uStone.w) * (1.0 - uStone.w * 0.85) * cr;
    col = mix(col, rock + glowCr, inside);
    col += vec3(1.0, 0.5, 0.18) * 2.2 * rim * (1.0 - 0.75 * uStone.w);
  }
  col = mix(col, uHaze, haze);
  gl_FragColor = vec4(col, 1.0);
}`;

export type StoneState = { x: number; z: number; r: number; cool: number };

export const LavaSea: React.FC<{
  t: number;
  level: number;
  cam: THREE.Vector3;
  haze?: string;
  hazeNear?: number;
  hazeFar?: number;
  surge?: number;
  bright?: number;
  stone?: StoneState | null;
  /** where the bubbles and embers gather (the action) */
  focus?: [number, number];
  bubbles?: number;
  embers?: number;
  emberColor?: string;
}> = ({ t, level, cam, haze = "#ff9a5c", hazeNear = 90, hazeFar = 900, surge = 0, bright = 1, stone = null, focus = [0, 0], bubbles = 26, embers = 360 }) => {
  const mat = useMemo(
    () =>
      new THREE.ShaderMaterial({
        vertexShader: VERT,
        fragmentShader: FRAG,
        uniforms: {
          uTime: { value: 0 },
          uCam: { value: new THREE.Vector3() },
          uHaze: { value: new THREE.Color() },
          uHazeNear: { value: 90 },
          uHazeFar: { value: 900 },
          uStone: { value: new THREE.Vector4(0, 0, 0, 0) },
          uSurge: { value: 0 },
          uBright: { value: 1 },
        },
      }),
    [],
  );
  mat.uniforms.uTime.value = t;
  mat.uniforms.uCam.value.copy(cam);
  (mat.uniforms.uHaze.value as THREE.Color).set(haze);
  mat.uniforms.uHazeNear.value = hazeNear;
  mat.uniforms.uHazeFar.value = hazeFar;
  mat.uniforms.uSurge.value = surge;
  mat.uniforms.uBright.value = bright;
  if (stone) mat.uniforms.uStone.value.set(stone.x, stone.z, stone.r, stone.cool);
  else mat.uniforms.uStone.value.set(0, 0, 0, 0);
  return (
    <group>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, level, 0]} material={mat} receiveShadow={false}>
        <circleGeometry args={[1600, 96]} />
      </mesh>
      <Bubbles t={t} level={level} focus={focus} n={bubbles} stone={stone} />
      <Embers t={t} level={level} focus={focus} n={embers} />
    </group>
  );
};

/** Bubbles: domes of molten lava that swell for a second and pop, throwing a ring and a few drops. */
const Bubbles: React.FC<{ t: number; level: number; focus: [number, number]; n: number; stone: StoneState | null }> = ({ t, level, focus, n, stone }) => {
  const items: React.ReactNode[] = [];
  for (let i = 0; i < n; i++) {
    const period = 1.6 + hash(i * 3.3) * 1.6;
    const ph = (t / period + hash(i * 7.1)) % 1;
    const cycle = Math.floor(t / period + hash(i * 7.1));
    const a = hash(i * 1.7 + cycle * 0.37) * Math.PI * 2;
    const r = 3 + Math.sqrt(hash(i * 5.9 + cycle * 0.71)) * 26;
    const x = focus[0] + Math.cos(a) * r;
    const z = focus[1] + Math.sin(a) * r;
    if (stone && Math.hypot(x - stone.x, z - stone.z) < stone.r + 1) continue;
    const size = 0.25 + hash(i * 2.9 + cycle) * 0.45;
    if (ph < 0.78) {
      const k = ph / 0.78;
      const s = size * Math.pow(k, 0.7);
      items.push(
        <mesh key={i} position={[x, level - s * 0.25, z]} scale={[s, s * 0.8, s]} material={glowMat("#ff7a22", 1.9)}>
          <sphereGeometry args={[1, 14, 10]} />
        </mesh>,
      );
    } else {
      const k = (ph - 0.78) / 0.22;
      items.push(
        <group key={i} position={[x, level + 0.02, z]}>
          <mesh rotation={[-Math.PI / 2, 0, 0]} scale={size * (1 + 2.2 * k)} material={glowMat("#ffc46b", 2.6, 1 - k, true)}>
            <ringGeometry args={[0.7, 1.0, 24]} />
          </mesh>
          {[0, 1, 2, 3, 4].map((j) => {
            const b = (j / 5) * Math.PI * 2 + hash(i + j);
            const v = 1.5 + hash(i * 3 + j) * 1.5;
            const tt = k * 0.45;
            return (
              <mesh key={j} position={[Math.cos(b) * v * tt, v * 1.6 * tt - 4.9 * tt * tt, Math.sin(b) * v * tt]} scale={0.07 * (1 - k * 0.5)} material={glowMat("#ffb347", 2.8)}>
                <sphereGeometry args={[1, 8, 6]} />
              </mesh>
            );
          })}
        </group>,
      );
    }
  }
  return <Fx>{items}</Fx>;
};

const emberTex = () =>
  canvasTex("ember-dot", 64, 64, (g) => {
    const gr = g.createRadialGradient(32, 32, 0, 32, 32, 32);
    gr.addColorStop(0, "rgba(255,255,255,1)");
    gr.addColorStop(0.3, "rgba(255,220,160,0.9)");
    gr.addColorStop(1, "rgba(255,120,40,0)");
    g.fillStyle = gr;
    g.fillRect(0, 0, 64, 64);
  });

/** Embers: sparks drifting up off the lava, flickering out as they rise. */
export const Embers: React.FC<{ t: number; level: number; focus: [number, number]; n: number; height?: number; spread?: number; size?: number }> = ({ t, level, focus, n, height = 14, spread = 22, size = 0.16 }) => {
  const geo = useMemo(() => {
    const g = new THREE.BufferGeometry();
    g.setAttribute("position", new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3));
    g.setAttribute("color", new THREE.Float32BufferAttribute(new Float32Array(n * 3), 3));
    return g;
  }, [n]);
  const mat = useMemo(
    () => new THREE.PointsMaterial({ size, sizeAttenuation: true, map: emberTex(), vertexColors: true, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }),
    [size],
  );
  const p = geo.attributes.position as THREE.BufferAttribute;
  const c = geo.attributes.color as THREE.BufferAttribute;
  for (let i = 0; i < n; i++) {
    const sp = 0.8 + hash(i * 1.3) * 1.6;
    const life = height / sp;
    const ph = (t / life + hash(i * 4.7)) % 1;
    const y = level + ph * height;
    const a = hash(i * 2.1) * Math.PI * 2;
    const r = Math.sqrt(hash(i * 6.3)) * spread;
    const x = focus[0] + Math.cos(a) * r + Math.sin(t * 0.9 + i) * 0.6 * ph + ph * 2.0;
    const z = focus[1] + Math.sin(a) * r + Math.cos(t * 0.7 + i * 1.3) * 0.6 * ph;
    p.setXYZ(i, x, y, z);
    const fl = (0.6 + 0.4 * Math.sin(t * 13 + i * 2.7)) * Math.pow(1 - ph, 1.5);
    c.setXYZ(i, 2.2 * fl, 1.0 * fl, 0.35 * fl);
  }
  p.needsUpdate = true;
  c.needsUpdate = true;
  return (
    <Fx>
      <points geometry={geo} material={mat} frustumCulled={false} />
    </Fx>
  );
};
