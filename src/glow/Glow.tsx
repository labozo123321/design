import React, { useEffect, useLayoutEffect, useState } from "react";
import * as THREE from "three";
import { ThreeCanvas } from "@remotion/three";
import { AbsoluteFill, getInputProps, useCurrentFrame } from "remotion";
import { useThree } from "@react-three/fiber";
import { Cam, camBlur, camQuat } from "../lift/rig";
import { LiftPost } from "../lift/Post";
import { fontReady, onFontReady } from "../lift/fonts";
import { Captions } from "./Captions";
import { FPS } from "./timeline";
import { shotAt } from "./shots";

/**
 * Glow, day 1: a narrated POV story reel. 3:47 AM, a number you don't know texts "Don't send the
 * photo." You send it anyway, and the number turns out to be yours: you, from day 30. The comments
 * write tomorrow's text. Chibi toon 3D (drawn faces, ink lines), cuts on the words, short captions.
 */

const CamRig: React.FC<{ c: Cam }> = ({ c }) => {
  const camera = useThree((s) => s.camera) as THREE.PerspectiveCamera;
  camera.position.copy(c.pos);
  camera.quaternion.copy(camQuat(c));
  camera.fov = c.fov;
  camera.near = c.near ?? 0.1;
  camera.far = c.far ?? 2000;
  camera.updateProjectionMatrix();
  camera.updateMatrixWorld();
  return null;
};

/** What the glossy things reflect: a soft violet room above, dark below, one bright light. Built once per page. */
const Env: React.FC = () => {
  const gl = useThree((s) => s.gl);
  const scene = useThree((s) => s.scene);
  useLayoutEffect(() => {
    const pm = new THREE.PMREMGenerator(gl);
    const env = new THREE.Scene();
    const geo = new THREE.SphereGeometry(10, 48, 24);
    const col: number[] = [];
    const top = new THREE.Color("#a9b4ff");
    const hor = new THREE.Color("#f2eefc");
    const low = new THREE.Color("#5a4a6a");
    const c = new THREE.Color();
    const p = geo.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const y = p.getY(i) / 10;
      if (y >= 0) c.copy(hor).lerp(top, Math.pow(y, 0.6));
      else c.copy(hor).lerp(low, Math.min(1, Math.pow(-y, 0.5) * 1.1));
      col.push(c.r, c.g, c.b);
    }
    geo.setAttribute("color", new THREE.Float32BufferAttribute(col, 3));
    env.add(new THREE.Mesh(geo, new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide })));
    const sun = new THREE.Mesh(new THREE.SphereGeometry(1.4, 16, 8), new THREE.MeshBasicMaterial({ color: new THREE.Color(5, 4.7, 4.2) }));
    sun.position.set(5, 7, 4);
    env.add(sun);
    const rt = pm.fromScene(env, 0.035);
    scene.environment = rt.texture;
    scene.environmentIntensity = 0.5;
    pm.dispose();
    return () => {
      scene.environment = null;
      rt.dispose();
    };
  }, [gl, scene]);
  return null;
};

export const Glow: React.FC = () => {
  const frame = useCurrentFrame();
  const [fontOk, setFontOk] = useState(fontReady());
  useEffect(() => {
    onFontReady(() => setFontOk(true));
  }, []);
  // times: a contact sheet (frame k shows the film at times[k]), for checking every shot quickly
  const props = getInputProps() as { noCaptions?: boolean; t?: number; times?: number[] };
  const t = props.t ?? (props.times ? props.times[Math.min(frame, props.times.length - 1)] : frame / FPS);
  const { shot, u } = shotAt(t);
  const st = shot.make(t, u);
  const prevT = Math.max(shot.t0, t - 0.5 / FPS);
  const prev = prevT < t ? shot.make(prevT, prevT - shot.t0).cam : st.cam;
  const blur = st.blur === false ? { dir: [0, 0] as [number, number], zoom: 0 } : camBlur(st.cam, prev, 0.55, 1080 / 1920, st.blurRef);
  return (
    <AbsoluteFill style={{ background: "#000" }}>
      {fontOk ? (
        <ThreeCanvas
          width={1080}
          height={1920}
          shadows
          camera={{ fov: 35, near: 0.1, far: 2000, position: [0, 2, 8] }}
          gl={{ antialias: false, preserveDrawingBuffer: true, toneMapping: THREE.NeutralToneMapping, toneMappingExposure: 1.0 }}
        >
          <Env />
          <CamRig c={st.cam} />
          {st.content}
          <LiftPost
            grade={{ time: t, vig: 0.24, sat: 1.1, con: 1.05, grain: 0.03, ...(st.grade ?? {}) }}
            lens={st.lens ?? { focus: 5, aperture: 0 }}
            bloom={st.bloom ?? { strength: 0.35, radius: 0.45, threshold: 1.3 }}
            blur={blur}
            ink={st.ink}
          />
        </ThreeCanvas>
      ) : null}
      {!props.noCaptions ? <Captions t={t} /> : null}
    </AbsoluteFill>
  );
};

/** The captions alone, on a transparent frame: rendered at full size and laid over the picture. */
export const GlowCaptionsOnly: React.FC = () => {
  const frame = useCurrentFrame();
  return (
    <AbsoluteFill>
      <Captions t={frame / FPS} />
    </AbsoluteFill>
  );
};
