/** small maths for the edit */
export const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
export const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
/** 0..1 progress of t through [a, b] */
export const seg = (t: number, a: number, b: number) => clamp((t - a) / Math.max(1e-6, b - a));
export const easeOut = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
export const easeIn = (x: number) => Math.pow(clamp(x), 3);
export const easeInOut = (x: number) => {
  const k = clamp(x);
  return k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2;
};
/** a springy overshoot 0..1 (for pops) */
export const pop = (x: number) => {
  const k = clamp(x);
  return 1 + Math.pow(2, -10 * k) * Math.sin((k * 10 - 0.75) * ((2 * Math.PI) / 3)) * -1 * (k < 1 ? 1 : 0);
};
export const back = (x: number) => {
  const k = clamp(x);
  const c1 = 1.70158;
  const c3 = c1 + 1;
  return 1 + c3 * Math.pow(k - 1, 3) + c1 * Math.pow(k - 1, 2);
};
/** deterministic hash noise */
export const hash = (n: number) => {
  const s = Math.sin(n * 127.1 + 311.7) * 43758.5453;
  return s - Math.floor(s);
};
export const noise1 = (x: number, seed = 0) => {
  const i = Math.floor(x);
  const f = x - i;
  const u = f * f * (3 - 2 * f);
  return lerp(hash(i + seed * 17.3), hash(i + 1 + seed * 17.3), u) * 2 - 1;
};
/** talk flap from a time: 0..1 mouth openness while a line is being spoken */
export const talkAt = (t: number, a: number, b: number, seed = 0) => (t > a && t < b ? clamp(0.35 + 0.65 * Math.abs(Math.sin(t * 17 + seed) * Math.sin(t * 7.3 + seed * 2))) : 0);
