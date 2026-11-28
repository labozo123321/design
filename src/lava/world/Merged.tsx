import React, { useLayoutEffect, useRef } from "react";
import * as THREE from "three";
import { mergeGeometries } from "three/examples/jsm/utils/BufferGeometryUtils.js";

/**
 * Static scenery, merged: the children render once, then every mesh in them is baked into one mesh per
 * material (and shadow setting) and the originals are hidden. Hundreds of boxes (windows, ladder rungs,
 * arches) become a handful of draw calls, which matters a lot in a software renderer. Only for things
 * that never change after they mount.
 */
export const Merged: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const src = useRef<THREE.Group>(null);
  const out = useRef<THREE.Group>(null);
  useLayoutEffect(() => {
    const g = src.current;
    const o = out.current;
    if (!g || !o) return;
    g.updateWorldMatrix(true, true);
    const inv = new THREE.Matrix4().copy(g.matrixWorld).invert();
    type Bucket = { mat: THREE.Material; cast: boolean; recv: boolean; geos: THREE.BufferGeometry[] };
    const buckets = new Map<string, Bucket>();
    const rel = new THREE.Matrix4();
    g.traverse((m) => {
      if (!(m instanceof THREE.Mesh) || Array.isArray(m.material)) return;
      const mat = m.material as THREE.Material;
      const key = `${mat.uuid}|${m.castShadow}|${m.receiveShadow}`;
      let b = buckets.get(key);
      if (!b) {
        b = { mat, cast: m.castShadow, recv: m.receiveShadow, geos: [] };
        buckets.set(key, b);
      }
      let geo = m.geometry.index ? m.geometry.toNonIndexed() : m.geometry.clone();
      for (const name of Object.keys(geo.attributes)) if (name !== "position" && name !== "normal" && name !== "uv") geo.deleteAttribute(name);
      if (!geo.attributes.normal) geo.computeVertexNormals();
      if (!geo.attributes.uv) geo.setAttribute("uv", new THREE.Float32BufferAttribute(new Float32Array(geo.attributes.position.count * 2), 2));
      geo.morphAttributes = {};
      rel.multiplyMatrices(inv, m.matrixWorld);
      geo = geo.applyMatrix4(rel);
      b.geos.push(geo);
    });
    const made: THREE.Mesh[] = [];
    for (const b of buckets.values()) {
      const merged = mergeGeometries(b.geos, false);
      b.geos.forEach((x) => x.dispose());
      if (!merged) continue;
      const mesh = new THREE.Mesh(merged, b.mat);
      mesh.castShadow = b.cast;
      mesh.receiveShadow = b.recv;
      mesh.frustumCulled = false;
      o.add(mesh);
      made.push(mesh);
    }
    g.visible = false;
    return () => {
      made.forEach((mm) => {
        o.remove(mm);
        mm.geometry.dispose();
      });
      g.visible = true;
    };
  }, []);
  return (
    <>
      <group ref={src}>{children}</group>
      <group ref={out} />
    </>
  );
};
