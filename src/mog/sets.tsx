import React from "react";
import { BG } from "../dare/sets";
import { hash } from "../dare/lib";
import { UI_FONT } from "../dare/fonts";

/** Mog's own pieces on top of Dare's sets: the bathroom mirror, the shower, a classroom door, the
 * yearbook page, the "ascending" beam, the rivalry bolt. Same world units (floor y = 0). */

export const MIRROR = { x: -20, y: -1300, w: 600, h: 940 };

/** the mirror on the bathroom wall. `inside` is the reflected world (drawn in the same coordinates,
 * clipped to the glass). `lit` 0 turns the glass dark. */
export const Mirror: React.FC<{ t: number; inside: React.ReactNode; lit?: number }> = ({ t, inside, lit = 1 }) => {
  const { x, y, w, h } = MIRROR;
  return (
    <g>
      <defs>
        <clipPath id="mg-glass">
          <rect x={x} y={y} width={w} height={h} rx={40} />
        </clipPath>
        <linearGradient id="mg-sheen" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0" stopColor="#ffffff" stopOpacity={0.35} />
          <stop offset="0.4" stopColor="#ffffff" stopOpacity={0.05} />
          <stop offset="1" stopColor="#bfe6ff" stopOpacity={0.2} />
        </linearGradient>
      </defs>
      <rect x={x - 34} y={y - 34} width={w + 68} height={h + 68} rx={60} fill="#ffd23f" stroke={BG} strokeWidth={5} />
      <rect x={x - 20} y={y - 20} width={w + 40} height={h + 40} rx={50} fill="#f2b62a" />
      <g clipPath="url(#mg-glass)">
        <rect x={x} y={y} width={w} height={h} fill="#cfc2ff" />
        {Array.from({ length: 16 }, (_, i) => (
          <path key={i} d={`M${x} ${y + i * 70} H${x + w} M${x + ((i * 70) % w)} ${y} V${y + h}`} stroke="#b9a8f5" strokeWidth={4} />
        ))}
        {inside}
        <rect x={x} y={y} width={w} height={h} fill="url(#mg-sheen)" />
        <path d={`M${x + 60} ${y + 300} L${x + 260} ${y + 40} M${x + 120} ${y + 360} L${x + 300} ${y + 120}`} stroke="#ffffff" strokeWidth={18} opacity={0.3} strokeLinecap="round" />
        {lit < 1 ? <rect x={x} y={y} width={w} height={h} fill="#0b0716" opacity={1 - lit} /> : null}
      </g>
      <rect x={x} y={y} width={w} height={h} rx={40} fill="none" stroke={BG} strokeWidth={5} />
      <circle cx={x + w - 50} cy={y + 50} r={10 + Math.sin(t * 3) * 0} fill="#ffffff" opacity={0.6} />
    </g>
  );
};

/** a light switch on the wall */
export const Switch: React.FC<{ x: number; y: number; on: boolean }> = ({ x, y, on }) => (
  <g transform={`translate(${x},${y})`}>
    <rect x={-40} y={-60} width={80} height={120} rx={14} fill="#fffaf0" stroke={BG} strokeWidth={5} />
    <rect x={-14} y={on ? -34 : 0} width={28} height={34} rx={6} fill="#c9d4e2" stroke={BG} strokeWidth={4} />
  </g>
);

/** a shower: tiles, head, curtain, falling cold water */
export const Shower: React.FC<{ t: number; on: number }> = ({ t, on }) => (
  <g>
    <defs>
      <pattern id="sh-tile" width={80} height={80} patternUnits="userSpaceOnUse">
        <rect width={80} height={80} fill="#7fd0ff" />
        <rect x={3} y={3} width={74} height={74} rx={6} fill="#9fdcff" />
      </pattern>
    </defs>
    <rect x={-1400} y={-2400} width={2800} height={3200} fill="url(#sh-tile)" />
    <path d="M200 -2400 V-1640 Q200 -1560 120 -1560 H40" stroke="#c0c8d6" strokeWidth={30} fill="none" strokeLinecap="round" />
    <ellipse cx={0} cy={-1540} rx={150} ry={46} fill="#dfe6f0" stroke={BG} strokeWidth={5} />
    {on > 0
      ? Array.from({ length: 40 }, (_, i) => {
          const x0 = -130 + (i % 14) * 20;
          const sp = 2200;
          const ph = (t * sp + hash(i) * 1600) % 1600;
          const y0 = -1500 + ph;
          const spread = (x0 / 130) * (ph / 1600) * 260;
          return <path key={i} d={`M${x0 + spread} ${y0} l${spread * 0.04} 110`} stroke="#e6f7ff" strokeWidth={7} strokeLinecap="round" opacity={0.85 * on} />;
        })
      : null}
    {/* the curtain, pulled to the left */}
    <path d="M-1400 -1900 H-640 Q-600 -800 -700 400 H-1400Z" fill="#ffd23f" stroke={BG} strokeWidth={5} />
    {Array.from({ length: 5 }, (_, i) => (
      <path key={i} d={`M${-1340 + i * 150} -1900 Q${-1300 + i * 150} -700 ${-1340 + i * 150} 400`} stroke="#ffffff" strokeWidth={26} opacity={0.4} fill="none" />
    ))}
    <path d="M-1400 -1910 H-560" stroke="#c0c8d6" strokeWidth={18} strokeLinecap="round" />
  </g>
);

/** icicles hanging off a head (centre x, the top of the hair y) */
export const Icicles: React.FC<{ x: number; y: number; k: number }> = ({ x, y, k }) =>
  k <= 0 ? null : (
    <g opacity={Math.min(1, k * 2)}>
      {[-110, -70, -30, 10, 50, 90].map((dx, i) => {
        const len = (40 + hash(i) * 50) * Math.min(1, k * 1.4);
        return <path key={i} d={`M${x + dx - 12} ${y} L${x + dx + 12} ${y} L${x + dx} ${y + len}Z`} fill="#dff6ff" stroke="#6fb8e8" strokeWidth={3} strokeLinejoin="round" />;
      })}
    </g>
  );

/** a classroom door in the hallway wall, with a window */
export const Door: React.FC<{ x: number }> = ({ x }) => (
  <g transform={`translate(${x},0)`}>
    <rect x={-170} y={-1180} width={340} height={1180} rx={10} fill="#fff1e0" stroke={BG} strokeWidth={5} />
    <rect x={-140} y={-1150} width={280} height={1150} rx={8} fill="#c97b4a" stroke={BG} strokeWidth={5} />
    <rect x={-90} y={-1060} width={180} height={260} rx={10} fill="#bfe9ff" stroke={BG} strokeWidth={4} />
    <path d="M-60 -840 L40 -1040" stroke="#ffffff" strokeWidth={12} opacity={0.6} strokeLinecap="round" />
    <circle cx={100} cy={-560} r={22} fill="#ffd23f" stroke={BG} strokeWidth={4} />
  </g>
);

/** pain stars orbiting a head */
export const Dizzy: React.FC<{ x: number; y: number; t: number; k: number; color?: string }> = ({ x, y, t, k, color = "#ffd23f" }) =>
  k <= 0 ? null : (
    <g opacity={Math.min(1, k * 3)}>
      {[0, 1, 2, 3].map((i) => {
        const a = t * 5 + (i * Math.PI) / 2;
        const px = x + Math.cos(a) * 150;
        const py = y + Math.sin(a) * 36;
        return (
          <path
            key={i}
            d="M0 -26 L7 -8 L26 -8 L11 4 L17 24 L0 12 L-17 24 L-11 4 L-26 -8 L-7 -8Z"
            transform={`translate(${px},${py}) scale(${0.8 + 0.3 * Math.sin(a)})`}
            fill={color}
            stroke="#2a1b3d"
            strokeWidth={4}
            strokeLinejoin="round"
          />
        );
      })}
    </g>
  );

/** the zig-zag rivalry bolt between two points */
export const Bolt: React.FC<{ x0: number; y0: number; x1: number; y1: number; t: number; k: number }> = ({ x0, y0, x1, y1, t, k }) => {
  if (k <= 0) return null;
  const n = 9;
  const pts = Array.from({ length: n + 1 }, (_, i) => {
    const u = i / n;
    const j = i === 0 || i === n ? 0 : (hash(i * 7 + Math.floor(t * 20)) - 0.5) * 90;
    return `${x0 + (x1 - x0) * u},${y0 + (y1 - y0) * u + j}`;
  }).join(" ");
  return (
    <g style={{ mixBlendMode: "screen" }} opacity={k}>
      <polyline points={pts} fill="none" stroke="#ffe94a" strokeWidth={40} opacity={0.35} strokeLinejoin="round" />
      <polyline points={pts} fill="none" stroke="#fff9c4" strokeWidth={14} strokeLinejoin="round" />
    </g>
  );
};

/** the "ascending" beam of light from above */
export const Beam: React.FC<{ x: number; t: number; k: number }> = ({ x, t, k }) =>
  k <= 0 ? null : (
    <g style={{ mixBlendMode: "screen" }} opacity={k}>
      <defs>
        <linearGradient id="mg-beam" x1="0" y1="0" x2="1" y2="0">
          <stop offset="0" stopColor="#fff3a0" stopOpacity={0} />
          <stop offset="0.5" stopColor="#fff8d0" stopOpacity={0.95} />
          <stop offset="1" stopColor="#fff3a0" stopOpacity={0} />
        </linearGradient>
      </defs>
      <path d={`M${x - 160} -2600 L${x + 160} -2600 L${x + 330} 100 L${x - 330} 100Z`} fill="url(#mg-beam)" />
      {Array.from({ length: 14 }, (_, i) => {
        const py = -2400 + ((t * 300 + hash(i) * 2400) % 2400);
        return <circle key={i} cx={x + (hash(i * 3) - 0.5) * 400} cy={py} r={8 + hash(i * 5) * 10} fill="#ffffff" opacity={0.8} />;
      })}
    </g>
  );

/** the yearbook spread: two portrait slots with tallies */
export const Yearbook: React.FC<{ t: number; left: React.ReactNode; right: React.ReactNode; tallyL: number; tallyR: number; stamp: number }> = ({ left, right, tallyL, tallyR, stamp }) => (
  <g>
    <rect x={-2000} y={-2400} width={4000} height={4800} fill="#3a2a6b" />
    {Array.from({ length: 40 }, (_, i) => (
      <circle key={i} cx={-1800 + hash(i) * 3600} cy={-2200 + hash(i * 3) * 4400} r={6 + hash(i * 5) * 10} fill="#ffffff" opacity={0.15} />
    ))}
    <g transform="rotate(-3)">
      <rect x={-900} y={-760} width={1800} height={1300} rx={30} fill="#2a1b3d" opacity={0.4} transform="translate(20,30)" />
      <rect x={-900} y={-760} width={1800} height={1300} rx={30} fill="#fff6e4" stroke={BG} strokeWidth={6} />
      <path d="M0 -760 V540" stroke="#e2d2b8" strokeWidth={10} />
      <text x={0} y={-640} textAnchor="middle" fontFamily={UI_FONT} fontWeight={900} fontSize={84} fill="#3a6bd6" letterSpacing={6}>
        YEARBOOK
      </text>
      {[
        { x: -450, node: left, tally: tallyL, c: "#3a6bd6" },
        { x: 450, node: right, tally: tallyR, c: "#16b3a3" },
      ].map(({ x, node, tally, c }, i) => (
        <g key={i}>
          <clipPath id={`yb-${i}`}>
            <rect x={x - 300} y={-540} width={600} height={720} rx={16} />
          </clipPath>
          <rect x={x - 300} y={-540} width={600} height={720} rx={16} fill={i ? "#c9f2ec" : "#cfe0ff"} />
          <g clipPath={`url(#yb-${i})`}>{node}</g>
          <rect x={x - 300} y={-540} width={600} height={720} rx={16} fill="none" stroke={c} strokeWidth={14} />
          {Array.from({ length: Math.floor(tally) }, (_, k) => (
            <rect key={k} x={x - 280 + (k % 14) * 40} y={230 + Math.floor(k / 14) * 60} width={24} height={46} rx={6} fill={c} transform={`rotate(${(hash(k + i * 50) - 0.5) * 16},${x - 268 + (k % 14) * 40},${253 + Math.floor(k / 14) * 60})`} />
          ))}
        </g>
      ))}
      {stamp > 0 ? (
        <g transform={`translate(450,-180) rotate(-14) scale(${1 + (1 - Math.min(1, stamp)) * 1.5})`} opacity={Math.min(1, stamp * 2)}>
          <rect x={-250} y={-80} width={500} height={160} rx={20} fill="none" stroke="#ff2e4d" strokeWidth={18} />
          <text x={0} y={46} textAnchor="middle" fontFamily={UI_FONT} fontWeight={900} fontSize={120} fill="#ff2e4d" letterSpacing={8}>
            BEFORE
          </text>
        </g>
      ) : null}
    </g>
  </g>
);
