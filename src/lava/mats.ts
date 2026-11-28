import * as THREE from "three";

/**
 * The block world's materials: smooth coloured plastic (soft sun highlights, a little of the sky and the
 * lava in its sheen) and unlit glows for flames, lights and effects. Cached by key.
 */
const mats = new Map<string, THREE.Material>();
const cached = <T extends THREE.Material>(key: string, make: () => T): T => {
  let m = mats.get(key);
  if (!m) {
    m = make();
    mats.set(key, m);
  }
  return m as T;
};

export const plastic = (color: string, rough = 0.5, metal = 0, opacity = 1, emissive?: string, ei = 0): THREE.MeshStandardMaterial =>
  cached(`plastic|${color}|${rough}|${metal}|${opacity}|${emissive ?? ""}|${ei}`, () => {
    const m = new THREE.MeshStandardMaterial({ color, roughness: rough, metalness: metal });
    if (opacity < 1) {
      m.transparent = true;
      m.opacity = opacity;
      m.depthWrite = opacity > 0.6;
    }
    if (emissive) {
      m.emissive = new THREE.Color(emissive);
      m.emissiveIntensity = ei;
    }
    return m;
  });

/** Textured plastic (signs, the clock face, rock): the map multiplies the colour. */
export const plasticMap = (map: THREE.Texture, rough = 0.6, emissiveMap?: THREE.Texture | null, ei = 0, emissive = "#ffffff"): THREE.MeshStandardMaterial =>
  cached(`plasticMap|${map.uuid}|${rough}|${emissiveMap?.uuid ?? ""}|${ei}|${emissive}`, () => {
    const m = new THREE.MeshStandardMaterial({ color: "#ffffff", map, roughness: rough, metalness: 0 });
    if (emissiveMap) {
      m.emissiveMap = emissiveMap;
      m.emissive = new THREE.Color(emissive);
      m.emissiveIntensity = ei;
    }
    return m;
  });

/** Unlit glow; glow > 1 feeds the bloom. Additive glows don't write depth. */
export const glowMat = (color: string, glow = 1, opacity = 1, additive = false): THREE.MeshBasicMaterial => {
  const op = Math.round(Math.max(0, Math.min(1, opacity)) * 40) / 40;
  return cached(`glow|${color}|${glow}|${op}|${additive}`, () => {
    const m = new THREE.MeshBasicMaterial({ color: new THREE.Color(color).multiplyScalar(glow), toneMapped: true });
    if (op < 1 || additive) {
      m.transparent = true;
      m.opacity = op;
      m.depthWrite = false;
    }
    if (additive) m.blending = THREE.AdditiveBlending;
    return m;
  });
};
