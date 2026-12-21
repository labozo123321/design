import { Look } from "../dare/Toon";
import { clamp } from "../dare/lib";

/**
 * Kai changes over the thirty days. `st` 0 is day one (a heavy mop of hair, acne, tired eyes, a slouch,
 * the stained grey hoodie), 1 is picture day. `mole` is the side of his cheek mole: +1 is right. From
 * the moment Rex notices him it is on the other side (as if the boy we follow were the reflection).
 */
export const kai = (st: number, mole = 1): Look => {
  const s = clamp(st);
  const cut = s >= 0.3;
  const fit = s >= 0.5;
  return {
    skin: "#e3a77a",
    hair: cut ? "fresh" : "mop",
    hairColor: "#1d1a24",
    top: fit ? "bomber" : "hoodie",
    topColor: fit ? "#262a3d" : "#8f95a3",
    top2: fit ? "#ffd23f" : undefined,
    stain: !fit,
    pants: fit ? "#3a4a7a" : "#5d6377",
    shoes: fit ? "#ffffff" : "#8b8f9a",
    eyes: "#4a2c1a",
    acne: clamp(1 - s * 1.8) * 0.85,
    bags: clamp(1 - s * 2.2) * 0.7,
    posture: clamp(s * 1.4),
    jaw: s * 0.95,
    mole,
  };
};

export const REX: Look = {
  skin: "#f2c9a8",
  hair: "swoop",
  hairColor: "#f5c542",
  top: "letterman",
  topColor: "#3a6bd6",
  pants: "#20283f",
  shoes: "#ffffff",
  eyes: "#3f8fd6",
  jaw: 1,
  posture: 1,
  scale: 1.1,
};
export const GIRL: Look = {
  skin: "#b57a52",
  hair: "long",
  hairColor: "#3a2016",
  top: "tee",
  topColor: "#ff6b8b",
  pants: "#3b3f58",
  shoes: "#ffffff",
  eyes: "#3b2418",
  scale: 0.96,
};
