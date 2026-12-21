import { Look } from "./Toon";
import { clamp } from "./lib";

/**
 * The cast. "You" changes over the story: `stage` 0 is day one (kitchen-scissors hair, acne, eye bags,
 * a hunch, the brown hand-me-down cardigan), 1 is day thirty.
 *   acne and eye bags fade over the first dares, the real haircut lands at Dare #12 (stage 0.4),
 *   the new jacket and the straight back at Dare #15 (stage 0.5).
 */
export const you = (stage: number): Look => {
  const st = clamp(stage);
  const cut = st >= 0.4;
  const fit = st >= 0.5;
  return {
    skin: "#c98b62",
    hair: cut ? "fresh" : "choppy",
    hairColor: "#2e1c16",
    top: fit ? "bomber" : "cardigan",
    topColor: fit ? "#16b3a3" : "#9c6b43",
    top2: fit ? "#ff6b6b" : undefined,
    pants: fit ? "#2d3d6b" : "#5d6377",
    shoes: fit ? "#ffffff" : "#8b8f9a",
    eyes: "#5a3418",
    acne: clamp(1 - st * 2.2),
    bags: clamp(1 - st * 2.6),
    posture: fit ? 1 : clamp(st * 0.6),
  };
};

export const MILO: Look = {
  skin: "#f6d2b8",
  hair: "milo",
  hairColor: "#e8743b",
  top: "raincoat",
  topColor: "#ffcf2e",
  pants: "#3a4f7a",
  shoes: "#ffd23f",
  boots: true,
  freckles: 0.85,
  eyes: "#3f8f5a",
  posture: 0.6,
  scale: 0.92,
};
export const miloHood: Look = { ...MILO, hood: true };
/** last year: the same kid, worn out */
export const MILO_LAST: Look = { ...MILO, hood: true, bags: 0.9, posture: 0, acne: 0.35 };

export const JULES: Look = {
  skin: "#7a4a2e",
  hair: "puffs",
  hairColor: "#1f1412",
  top: "overalls",
  topColor: "#ffd166",
  top2: "#8b5cf6",
  pants: "#8b5cf6",
  shoes: "#ff5d8f",
  eyes: "#3b2418",
};
export const DEV: Look = {
  skin: "#d9a066",
  hair: "beanie",
  hairColor: "#1b1b24",
  top: "hoodie",
  topColor: "#3ecf6e",
  top2: "#ff7a2f",
  pants: "#3b3f58",
  shoes: "#ff7a2f",
  glasses: true,
  eyes: "#4a3020",
};
export const LUNCH: Look = {
  skin: "#e7b48f",
  hair: "net",
  hairColor: "#b8b8c8",
  top: "apron",
  topColor: "#6fc3ff",
  top2: "#6fc3ff",
  pants: "#4b5a7a",
  shoes: "#ffffff",
  eyes: "#4a6a9a",
  scale: 1.05,
};
export const BULLY1: Look = {
  skin: "#efc6a4",
  hair: "cap",
  hairColor: "#c9a34a",
  top: "letterman",
  topColor: "#e2363c",
  top2: "#1e2a5a",
  pants: "#2b3150",
  shoes: "#1e1e28",
  eyes: "#4a6aa0",
  scale: 1.1,
};
export const BULLY2: Look = {
  skin: "#a86b45",
  hair: "buzz",
  hairColor: "#1d1410",
  top: "letterman",
  topColor: "#e2363c",
  pants: "#2b3150",
  shoes: "#ffffff",
  eyes: "#3b2418",
  scale: 1.12,
};
export const MOM: Look = {
  skin: "#b9774f",
  hair: "bob",
  hairColor: "#3a2016",
  top: "tee",
  topColor: "#ff8fab",
  pants: "#4b4f6b",
  shoes: "#ffffff",
  eyes: "#4a2a18",
  scale: 1.08,
};
export const BARBER: Look = {
  skin: "#8d5a3b",
  hair: "buzz",
  hairColor: "#141014",
  top: "tee",
  topColor: "#30303e",
  pants: "#2a2a36",
  shoes: "#ffffff",
  eyes: "#3b2418",
  scale: 1.1,
};

const SKINS = ["#f2c9a8", "#c98b62", "#8d5a3b", "#e7b48f", "#6b4028", "#f6d9c4", "#b57a52"];
const HAIRS: Look["hair"][] = ["short", "bob", "ponytail", "spiky", "long", "buzz", "puffs", "short"];
const HCOL = ["#2e1c16", "#5a3a22", "#1d1410", "#c98a3a", "#7a3a22", "#141014", "#3a2a5a"];
const TOPS: Look["top"][] = ["tee", "hoodie", "tee", "bomber", "hoodie", "tee"];
const TCOL = ["#ff6b8b", "#4fa3ff", "#8b5cf6", "#ff9f43", "#2ec4b6", "#f15bb5", "#00bbf9", "#9b5de5", "#fee440", "#ef476f"];
const PCOL = ["#2d3d6b", "#3b3f58", "#5d6377", "#1f2a44", "#6b4f3a"];
/** a background student, deterministic per seed */
export const extra = (seed: number): Look => {
  const p = (n: number, k: number) => Math.abs(Math.floor(Math.sin(seed * 91.7 + k * 13.1) * 10000)) % n;
  return {
    skin: SKINS[p(SKINS.length, 1)],
    hair: HAIRS[p(HAIRS.length, 2)],
    hairColor: HCOL[p(HCOL.length, 3)],
    top: TOPS[p(TOPS.length, 4)],
    topColor: TCOL[p(TCOL.length, 5)],
    top2: TCOL[p(TCOL.length, 6)],
    pants: PCOL[p(PCOL.length, 7)],
    shoes: ["#ffffff", "#1e1e28", "#ff5d8f", "#4fa3ff"][p(4, 8)],
    glasses: p(5, 9) === 0,
    freckles: p(4, 10) === 0 ? 0.6 : 0,
    eyes: ["#4a2a18", "#3f6f9a", "#3f8f5a", "#5a3418"][p(4, 11)],
    scale: 0.94 + p(10, 12) * 0.014,
  };
};
