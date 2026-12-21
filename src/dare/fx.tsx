import React from "react";
import { hash, clamp } from "./lib";

/** Light and air for the sets: sun shafts, floating dust, soft bokeh, confetti, sparkles. All plain SVG. */

export const FxDefs: React.FC = () => (
  <defs>
    <radialGradient id="fx-mote">
      <stop offset="0" stopColor="#ffffff" stopOpacity={1} />
      <stop offset="0.35" stopColor="#fff6d0" stopOpacity={0.7} />
      <stop offset="1" stopColor="#fff6d0" stopOpacity={0} />
    </radialGradient>
    <radialGradient id="fx-bokeh">
      <stop offset="0" stopColor="#ffffff" stopOpacity={0.55} />
      <stop offset="0.75" stopColor="#ffffff" stopOpacity={0.35} />
      <stop offset="1" stopColor="#ffffff" stopOpacity={0} />
    </radialGradient>
    <radialGradient id="fx-soft">
      <stop offset="0" stopColor="#ffffff" stopOpacity={1} />
      <stop offset="1" stopColor="#ffffff" stopOpacity={0} />
    </radialGradient>
    <linearGradient id="fx-shaft" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stopColor="#fffbe6" stopOpacity={0.75} />
      <stop offset="0.6" stopColor="#fff2c4" stopOpacity={0.25} />
      <stop offset="1" stopColor="#fff2c4" stopOpacity={0} />
    </linearGradient>
    <linearGradient id="fx-spot" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stopColor="#ffffff" stopOpacity={0.9} />
      <stop offset="1" stopColor="#fff5c8" stopOpacity={0.15} />
    </linearGradient>
  </defs>
);

/** sun shafts falling from (x, y) at an angle (deg from straight down), shimmering slowly */
export const Shafts: React.FC<{ x: number; y: number; n?: number; spread?: number; len?: number; w?: number; angle?: number; t: number; op?: number; color?: string }> = ({
  x,
  y,
  n = 4,
  spread = 260,
  len = 1800,
  w = 120,
  angle = 22,
  t,
  op = 0.5,
}) => (
  <g style={{ mixBlendMode: "screen" }} transform={`translate(${x},${y}) rotate(${-angle})`}>
    {Array.from({ length: n }, (_, k) => {
      const ox = (k - (n - 1) / 2) * spread;
      const ww = w * (0.7 + hash(k * 3.1) * 0.7);
      const flick = 0.65 + 0.35 * Math.sin(t * (0.6 + hash(k) * 0.8) + k * 2);
      return <path key={k} d={`M${ox - ww / 2} 0 L${ox + ww / 2} 0 L${ox + ww * 1.1} ${len} L${ox - ww * 1.1} ${len}Z`} fill="url(#fx-shaft)" opacity={op * flick} />;
    })}
  </g>
);

/** dust in the light: tiny glowing specks drifting up and sideways */
export const Motes: React.FC<{ x: number; y: number; w: number; h: number; n?: number; t: number; seed?: number; size?: number; op?: number }> = ({ x, y, w, h, n = 40, t, seed = 1, size = 7, op = 0.8 }) => (
  <g style={{ mixBlendMode: "screen" }}>
    {Array.from({ length: n }, (_, k) => {
      const a = hash(k * 7.7 + seed);
      const b = hash(k * 3.3 + seed * 2);
      const sp = 12 + hash(k + seed * 5) * 30;
      const px = x + ((a * w + Math.sin(t * 0.5 + k) * 30 + t * sp * 0.4) % w);
      const py = y + (((b * h - t * sp) % h) + h) % h;
      const r = size * (0.5 + hash(k * 1.9 + seed) * 1.2);
      const tw = 0.5 + 0.5 * Math.sin(t * 2.3 + k * 1.7);
      return <circle key={k} cx={px} cy={py} r={r * 2.4} fill="url(#fx-mote)" opacity={op * (0.4 + 0.6 * tw)} />;
    })}
  </g>
);

/** big soft out-of-focus circles, for depth */
export const Bokeh: React.FC<{ x: number; y: number; w: number; h: number; n?: number; t: number; seed?: number; colors?: string[]; op?: number; size?: number }> = ({
  x,
  y,
  w,
  h,
  n = 14,
  t,
  seed = 3,
  colors = ["#ffe08a", "#ff9ec7", "#9fe3ff", "#ffffff"],
  op = 0.35,
  size = 60,
}) => (
  <g style={{ mixBlendMode: "screen" }}>
    {Array.from({ length: n }, (_, k) => {
      const px = x + hash(k * 5.1 + seed) * w + Math.sin(t * 0.3 + k) * 20;
      const py = y + hash(k * 2.7 + seed * 3) * h + Math.cos(t * 0.25 + k) * 16;
      const r = size * (0.5 + hash(k * 9.3 + seed));
      return (
        <g key={k} opacity={op * (0.6 + 0.4 * Math.sin(t + k))}>
          <circle cx={px} cy={py} r={r} fill={colors[k % colors.length]} opacity={0.35} />
          <circle cx={px} cy={py} r={r} fill="url(#fx-bokeh)" />
        </g>
      );
    })}
  </g>
);

const CONF = ["#ff5d8f", "#ffd23f", "#3ecfff", "#7cf29c", "#a78bfa", "#ff8a3d"];
/** confetti burst from the top, starting at t0 */
export const Confetti: React.FC<{ t: number; t0: number; x: number; y: number; w: number; h: number; n?: number; seed?: number }> = ({ t, t0, x, y, w, h, n = 90, seed = 2 }) => {
  if (t < t0) return null;
  const k = t - t0;
  return (
    <g>
      {Array.from({ length: n }, (_, i) => {
        const a = hash(i * 3.7 + seed);
        const b = hash(i * 1.3 + seed * 2);
        const delay = b * 0.5;
        const kk = Math.max(0, k - delay);
        if (kk <= 0) return null;
        const px = x + a * w + Math.sin(kk * (2 + b * 3) + i) * 40;
        const py = y - 60 + kk * (260 + b * 260);
        if (py > y + h) return null;
        const rot = kk * (200 + a * 400) + i * 40;
        const flip = Math.abs(Math.cos(kk * (5 + a * 6) + i));
        return <rect key={i} x={px - 9} y={py - 14} width={18} height={28 * clamp(flip + 0.15)} rx={3} fill={CONF[i % CONF.length]} transform={`rotate(${rot},${px},${py})`} />;
      })}
    </g>
  );
};

/** a four-point twinkle */
export const Sparkle: React.FC<{ x: number; y: number; s?: number; k: number; color?: string }> = ({ x, y, s = 1, k, color = "#ffffff" }) => {
  if (k <= 0 || k >= 1) return null;
  const e = Math.sin(k * Math.PI);
  const r = 46 * s * e;
  return (
    <g transform={`translate(${x},${y}) rotate(${k * 90})`} style={{ mixBlendMode: "screen" }}>
      <circle r={r * 0.9} fill="url(#fx-soft)" opacity={0.6} />
      <path d={`M0 ${-r} Q${r * 0.12} ${-r * 0.12} ${r} 0 Q${r * 0.12} ${r * 0.12} 0 ${r} Q${-r * 0.12} ${r * 0.12} ${-r} 0 Q${-r * 0.12} ${-r * 0.12} 0 ${-r}Z`} fill={color} />
    </g>
  );
};

/** a five-point star path, centred */
export const starPath = (r: number, inner = 0.45) =>
  Array.from({ length: 10 }, (_, i) => {
    const a = -Math.PI / 2 + (i * Math.PI) / 5;
    const rr = i % 2 ? r * inner : r;
    return `${i ? "L" : "M"}${(Math.cos(a) * rr).toFixed(1)} ${(Math.sin(a) * rr).toFixed(1)}`;
  }).join(" ") + "Z";

/** a rounded hand-drawn star (the signature) */
export const Star: React.FC<{ x: number; y: number; r: number; rot?: number; fill?: string; stroke?: string; sw?: number }> = ({ x, y, r, rot = -8, fill = "#ffd23f", stroke = "#2a1b3d", sw = 5 }) => (
  <path d={starPath(r)} transform={`translate(${x},${y}) rotate(${rot})`} fill={fill} stroke={stroke} strokeWidth={sw} strokeLinejoin="round" />
);

/** sweeping speed lines, for whips and shocks */
export const SpeedLines: React.FC<{ cx: number; cy: number; t: number; n?: number; r0?: number; r1?: number; op?: number; color?: string }> = ({ cx, cy, t, n = 36, r0 = 520, r1 = 1400, op = 0.5, color = "#ffffff" }) => (
  <g opacity={op}>
    {Array.from({ length: n }, (_, i) => {
      const a = (i / n) * Math.PI * 2 + hash(i) * 0.1;
      const j = hash(i * 3 + Math.floor(t * 12));
      const ra = r0 + j * 120;
      const w = 6 + hash(i * 7) * 10;
      return (
        <path
          key={i}
          d={`M${cx + Math.cos(a - 0.01) * ra} ${cy + Math.sin(a - 0.01) * ra} L${cx + Math.cos(a) * r1} ${cy + Math.sin(a) * r1} L${cx + Math.cos(a + 0.012 * (w / 10)) * ra} ${cy + Math.sin(a + 0.012 * (w / 10)) * ra}Z`}
          fill={color}
        />
      );
    })}
  </g>
);
