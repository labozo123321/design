import React from "react";
import { HAND_FONT } from "./fonts";
import { Bokeh, Motes, Shafts, Star, starPath } from "./fx";
import { hash } from "./lib";
import { lighten, darken } from "./Toon";

/**
 * Dare's places, drawn flat and bright: soft gradients, coloured line work (lighter than the
 * characters' ink so the cast reads on top), light shafts and dust. World units: the floor is y = 0,
 * up is negative y, a standing kid is about 760 tall.
 */

export const BG = "#5a4a7a";
const BW = 4;

const VGrad: React.FC<{ id: string; stops: [number, string][]; x2?: number; y2?: number }> = ({ id, stops, x2 = 0, y2 = 1 }) => (
  <linearGradient id={id} x1="0" y1="0" x2={x2} y2={y2}>
    {stops.map(([o, c], i) => (
      <stop key={i} offset={o} stopColor={c} />
    ))}
  </linearGradient>
);

/** a rounded box with a top-lit gradient and a soft line */
const Panel: React.FC<{ x: number; y: number; w: number; h: number; c: string; r?: number; id: string; line?: boolean }> = ({ x, y, w, h, c, r = 10, id, line = true }) => (
  <>
    <defs>
      <VGrad id={id} stops={[[0, lighten(c, 0.18)], [0.5, c], [1, darken(c, 0.14)]]} />
    </defs>
    <rect x={x} y={y} width={w} height={h} rx={r} fill={`url(#${id})`} stroke={line ? BG : "none"} strokeWidth={BW} />
  </>
);

const Cloud: React.FC<{ x: number; y: number; s: number }> = ({ x, y, s }) => (
  <g transform={`translate(${x},${y}) scale(${s})`}>
    <ellipse cx={0} cy={30} rx={190} ry={50} fill="#dff3ff" />
    {[
      [-110, 10, 70],
      [-30, -30, 100],
      [70, -10, 85],
      [140, 20, 60],
    ].map(([cx, cy, r], i) => (
      <circle key={i} cx={cx} cy={cy} r={r} fill="#ffffff" />
    ))}
    <ellipse cx={0} cy={58} rx={170} ry={20} fill="#c9e6fb" />
  </g>
);

const Tree: React.FC<{ x: number; y: number; s: number; c?: string }> = ({ x, y, s, c = "#3ccf6e" }) => (
  <g transform={`translate(${x},${y}) scale(${s})`}>
    <rect x={-22} y={-260} width={44} height={260} rx={14} fill="#a8653a" stroke={BG} strokeWidth={BW} />
    {[
      [0, -420, 170],
      [-130, -330, 120],
      [130, -340, 125],
      [-60, -520, 120],
      [80, -500, 115],
    ].map(([cx, cy, r], i) => (
      <circle key={i} cx={cx} cy={cy} r={r} fill={i % 2 ? c : darken(c, 0.08)} stroke={BG} strokeWidth={BW} />
    ))}
    {[
      [-40, -470, 40],
      [70, -560, 30],
      [-140, -360, 28],
    ].map(([cx, cy, r], i) => (
      <circle key={i} cx={cx} cy={cy} r={r} fill={lighten(c, 0.3)} opacity={0.7} />
    ))}
  </g>
);

const Pennants: React.FC<{ x0: number; x1: number; y: number; sag?: number; t: number }> = ({ x0, x1, y, sag = 60, t }) => {
  const n = Math.max(2, Math.round((x1 - x0) / 70));
  const cols = ["#ff5d8f", "#ffd23f", "#3ecfff", "#7cf29c", "#a78bfa", "#ff8a3d"];
  return (
    <g>
      <path d={`M${x0} ${y} Q${(x0 + x1) / 2} ${y + sag * 2} ${x1} ${y}`} stroke={BG} strokeWidth={3} fill="none" />
      {Array.from({ length: n }, (_, i) => {
        const k = (i + 0.5) / n;
        const px = x0 + (x1 - x0) * k;
        const py = y + sag * 4 * k * (1 - k);
        const sw = Math.sin(t * 2 + i) * 4;
        return <path key={i} d={`M${px - 26} ${py} L${px + 26} ${py} L${px + sw} ${py + 56}Z`} fill={cols[i % cols.length]} stroke={BG} strokeWidth={3} strokeLinejoin="round" />;
      })}
    </g>
  );
};

// ------------------------------------------------------------------------------------- school front
export const SchoolFront: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <defs>
      <VGrad id="sf-sky" stops={[[0, "#3fb4ff"], [0.55, "#9fe0ff"], [1, "#fff1d0"]]} />
      <VGrad id="sf-walk" stops={[[0, "#f3e6d4"], [1, "#d9c6b0"]]} />
      <VGrad id="sf-glass" stops={[[0, "#bdf0ff"], [1, "#5fb8ef"]]} />
    </defs>
    <rect x={-1800} y={-2800} width={3600} height={2800} fill="url(#sf-sky)" />
    <circle cx={620} cy={-1650} r={420} fill="url(#fx-soft)" opacity={0.55} />
    <circle cx={620} cy={-1650} r={110} fill="#fff8d8" />
    <Cloud x={-560 + t * 14} y={-1780} s={1.1} />
    <Cloud x={380 + t * 9} y={-2050} s={0.8} />
    <Cloud x={-1100 + t * 11} y={-1450} s={0.7} />
    <Tree x={-980} y={-60} s={1.5} />
    <Tree x={1000} y={-60} s={1.4} c="#2fbf73" />
    {/* the building */}
    <Panel x={-800} y={-1320} w={1600} h={1290} c="#ff8a6b" r={6} id="sf-brick" />
    {Array.from({ length: 16 }, (_, r) => (
      <path key={r} d={`M-796 ${-1260 + r * 80} H796`} stroke="#e96f55" strokeWidth={3} opacity={0.5} />
    ))}
    <Panel x={-850} y={-1400} w={1700} h={100} c="#2ec4b6" r={20} id="sf-roof" />
    <path d="M-300 -1390 L0 -1600 L300 -1390Z" fill="#2ec4b6" stroke={BG} strokeWidth={BW} strokeLinejoin="round" />
    <circle cx={0} cy={-1470} r={70} fill="#fffbe9" stroke={BG} strokeWidth={BW} />
    <path d="M0 -1470 L0 -1515 M0 -1470 L30 -1458" stroke={BG} strokeWidth={6} strokeLinecap="round" />
    {[-1, 1].map((side) =>
      [0, 1].map((row) =>
        [0, 1, 2].map((col) => {
          const x = side * (260 + col * 170) - 60;
          const y = -1180 + row * 380;
          return (
            <g key={`${side}${row}${col}`}>
              <rect x={x} y={y} width={120} height={230} rx={12} fill="url(#sf-glass)" stroke="#ffffff" strokeWidth={14} />
              <rect x={x} y={y} width={120} height={230} rx={12} fill="none" stroke={BG} strokeWidth={BW} />
              <path d={`M${x + 20} ${y + 150} L${x + 90} ${y + 30}`} stroke="#ffffff" strokeWidth={14} opacity={0.6} strokeLinecap="round" />
              <path d={`M${x + 50} ${y + 190} L${x + 105} ${y + 95}`} stroke="#ffffff" strokeWidth={7} opacity={0.45} strokeLinecap="round" />
              <rect x={x - 12} y={y + 226} width={144} height={18} rx={6} fill="#fff1e0" stroke={BG} strokeWidth={3} />
            </g>
          );
        }),
      ),
    )}
    {/* the doors */}
    <rect x={-210} y={-560} width={420} height={530} rx={20} fill="#fff1e0" stroke={BG} strokeWidth={BW} />
    {[-1, 1].map((s) => (
      <g key={s}>
        <rect x={s > 0 ? 6 : -186} y={-520} width={180} height={490} rx={10} fill="#2ec4b6" stroke={BG} strokeWidth={BW} />
        <rect x={s > 0 ? 36 : -156} y={-490} width={120} height={200} rx={8} fill="url(#sf-glass)" stroke={BG} strokeWidth={3} />
        <rect x={s > 0 ? 22 : -38} y={-260} width={16} height={70} rx={8} fill="#ffd23f" stroke={BG} strokeWidth={3} />
      </g>
    ))}
    <Pennants x0={-640} x1={640} y={-660} t={t} />
    {/* steps */}
    {[0, 1, 2].map((k) => (
      <rect key={k} x={-300 - k * 40} y={-30 + k * 14} width={600 + k * 80} height={18} rx={4} fill={k % 2 ? "#e8dccb" : "#f5ecdf"} stroke={BG} strokeWidth={3} />
    ))}
    {/* bushes */}
    {[-640, -450, 450, 640].map((x, i) => (
      <g key={i}>
        <ellipse cx={x} cy={-40} rx={120} ry={80} fill="#35c26a" stroke={BG} strokeWidth={BW} />
        <ellipse cx={x - 30} cy={-70} rx={50} ry={26} fill="#6fe39a" opacity={0.8} />
        {[0, 1, 2].map((f) => (
          <circle key={f} cx={x - 60 + f * 55} cy={-60 + (f % 2) * 30} r={10} fill={["#ff5d8f", "#ffd23f", "#ffffff"][f]} />
        ))}
      </g>
    ))}
    <rect x={-1800} y={0} width={3600} height={900} fill="url(#sf-walk)" />
    {Array.from({ length: 14 }, (_, i) => (
      <path key={i} d={`M${-1800 + i * 280} 0 L${-1800 + i * 280 - 200} 900`} stroke="#cdb79e" strokeWidth={4} opacity={0.6} />
    ))}
    <path d="M-1800 300 H1800" stroke="#cdb79e" strokeWidth={4} opacity={0.6} />
    <Motes x={-900} y={-1800} w={1800} h={1700} n={26} t={t} seed={4} size={6} op={0.6} />
  </g>
);

// ------------------------------------------------------------------------------------- bathroom stall
/** two stalls side by side, cut away from the front: yours (centred on 0) and the next one (on 890) */
export const STALL_NEXT = 890;
export const Stall: React.FC<{ t: number; light?: number; children?: React.ReactNode; hide?: number; next?: React.ReactNode }> = ({ t, light = 1, children, hide = 1, next }) => (
  <g>
    <defs>
      <pattern id="st-tile" width={90} height={90} patternUnits="userSpaceOnUse">
        <rect width={90} height={90} fill="#8fe3cc" />
        <rect x={3} y={3} width={84} height={84} rx={6} fill="#a6eed9" />
        <path d="M10 14 h30" stroke="#d8fff2" strokeWidth={5} strokeLinecap="round" opacity={0.8} />
      </pattern>
      <pattern id="st-floor" width={120} height={120} patternUnits="userSpaceOnUse">
        <rect width={120} height={120} fill="#fff4f7" />
        <rect width={60} height={60} fill="#ffc4d4" />
        <rect x={60} y={60} width={60} height={60} fill="#ffc4d4" />
      </pattern>
      <VGrad id="st-wallshade" stops={[[0, "rgba(255,255,255,0.5)"], [0.45, "rgba(255,255,255,0)"], [1, "rgba(40,30,80,0.22)"]]} />
      <VGrad id="st-part" stops={[[0, "#ff9a8a"], [1, "#f0645a"]]} x2={1} y2={0} />
      <VGrad id="st-porc" stops={[[0, "#ffffff"], [1, "#d7e4f2"]]} x2={1} y2={1} />
    </defs>
    <rect x={-1600} y={-2400} width={4200} height={2400} fill="url(#st-tile)" />
    <rect x={-1600} y={-2400} width={4200} height={2400} fill="url(#st-wallshade)" />
    <rect x={-1600} y={0} width={4200} height={1000} fill="url(#st-floor)" />
    <rect x={-1600} y={0} width={4200} height={1000} fill="#5a3a7a" opacity={0.12} />
    <path d="M-1600 0 H2600" stroke={BG} strokeWidth={BW} />
    {/* the ceiling light */}
    <rect x={-260} y={-1880} width={520} height={46} rx={23} fill="#fffef6" stroke={BG} strokeWidth={BW} />
    <rect x={STALL_NEXT - 260} y={-1880} width={520} height={46} rx={23} fill="#fffef6" stroke={BG} strokeWidth={BW} />
    <Shafts x={0} y={-1840} n={3} spread={200} angle={0} len={1900} w={240} t={t} op={0.35 * light} />
    {[0, STALL_NEXT].map((cx, i) => (
      <g key={i}>
        {/* tank and bowl */}
        <rect x={cx - 120} y={-600} width={240} height={200} rx={26} fill="url(#st-porc)" stroke={BG} strokeWidth={BW} />
        <rect x={cx - 132} y={-610} width={264} height={34} rx={14} fill="#ffffff" stroke={BG} strokeWidth={BW} />
        <rect x={cx + 60} y={-560} width={44} height={14} rx={7} fill="#c9d6e6" stroke={BG} strokeWidth={3} />
        <path d={`M${cx - 70} -60 Q${cx - 90} -250 ${cx - 140} -270 L${cx + 140} -270 Q${cx + 90} -250 ${cx + 70} -60 L${cx + 80} 0 L${cx - 80} 0Z`} fill="url(#st-porc)" stroke={BG} strokeWidth={BW} strokeLinejoin="round" />
        <ellipse cx={cx} cy={-270} rx={150} ry={26} fill="#ffffff" stroke={BG} strokeWidth={BW} />
      </g>
    ))}
    {/* partitions (with the gap under them) */}
    {[-470, 420, 420 + STALL_NEXT].map((x, i) => (
      <g key={i}>
        <rect x={x} y={-1330} width={50} height={1220} rx={8} fill="url(#st-part)" stroke={BG} strokeWidth={BW} />
        <rect x={x + 16} y={-110} width={18} height={110} fill="#c0c8d6" stroke={BG} strokeWidth={3} />
        {[-1200, -300].map((y) => (
          <rect key={y} x={x - 8} y={y} width={66} height={30} rx={6} fill="#dfe6f0" stroke={BG} strokeWidth={3} />
        ))}
      </g>
    ))}
    <rect x={-1600} y={-1370} width={4200} height={30} fill="#d6dfeb" stroke={BG} strokeWidth={BW} />
    {/* the paper roll and your bag */}
    <rect x={-420} y={-560} width={70} height={16} rx={6} fill="#c9d6e6" stroke={BG} strokeWidth={3} />
    <ellipse cx={-380} cy={-520} rx={40} ry={44} fill="#ffffff" stroke={BG} strokeWidth={BW} />
    <ellipse cx={-380} cy={-520} rx={12} ry={13} fill="#c9d6e6" />
    <path d="M-420 -960 q10 -20 24 0" stroke={BG} strokeWidth={6} fill="none" />
    <path d="M-418 -940 L-300 -930 Q-270 -780 -300 -700 L-420 -700Z" fill="#8b5cf6" stroke={BG} strokeWidth={BW} strokeLinejoin="round" />
    <rect x={-400} y={-840} width={80} height={60} rx={12} fill="#a78bfa" stroke={BG} strokeWidth={3} />
    {/* a little scribble on the wall */}
    <path d="M200 -880 q20 -30 40 0 q20 30 40 0" stroke="#3f8f80" strokeWidth={5} fill="none" opacity={0.6} />
    <path d={starPath(22)} transform="translate(300,-950) rotate(12)" fill="none" stroke="#3f8f80" strokeWidth={4} opacity={0.5} />
    {next}
    {children}
    {/* from inside your stall the next one is a wall; the cutaway lifts it to show who is there */}
    {hide > 0.001 ? (
      <g transform={`translate(0,${-(1 - hide) * 1500})`}>
        <rect x={445} y={-2600} width={2400} height={2490} fill="url(#st-part)" stroke={BG} strokeWidth={BW} />
        <rect x={445} y={-2600} width={26} height={2490} fill="#ffb3a6" opacity={0.7} />
        <path d="M560 -700 q30 -40 60 0 t60 0" stroke="#c84a40" strokeWidth={5} fill="none" opacity={0.5} />
      </g>
    ) : null}
    <Motes x={-500} y={-1800} w={1000} h={1600} n={22} t={t} seed={7} size={5} op={0.55 * light} />
  </g>
);

/** Milo's boots, peeking under the partition (the first plant of the twist) */
export const PeekBoots: React.FC<{ x: number; tap: number }> = ({ x, tap }) => (
  <g>
    {[0, 1].map((k) => (
      <g key={k} transform={`translate(${x + k * 70},${k ? -Math.max(0, tap) * 10 : 0})`}>
        <rect x={-30} y={-58} width={60} height={60} rx={14} fill="#ffd23f" stroke="#2a1b3d" strokeWidth={6} />
        <rect x={-34} y={-6} width={70} height={14} rx={7} fill="#e0a91c" stroke="#2a1b3d" strokeWidth={5} />
        <path d="M-18 -44 v24" stroke="#fff3a0" strokeWidth={6} strokeLinecap="round" opacity={0.8} />
      </g>
    ))}
  </g>
);

// ------------------------------------------------------------------------------------- kitchen
export const Kitchen: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <defs>
      <VGrad id="kt-wall" stops={[[0, "#fff6c9"], [1, "#ffe08a"]]} />
      <VGrad id="kt-sky" stops={[[0, "#7fd3ff"], [1, "#d9f4ff"]]} />
      <pattern id="kt-check" width={80} height={80} patternUnits="userSpaceOnUse">
        <rect width={80} height={80} fill="#ffffff" />
        <rect width={40} height={40} fill="#ff9fb4" />
        <rect x={40} y={40} width={40} height={40} fill="#ff9fb4" />
      </pattern>
    </defs>
    <rect x={-1400} y={-2400} width={2800} height={2400} fill="url(#kt-wall)" />
    {Array.from({ length: 30 }, (_, i) => (
      <circle key={i} cx={-1300 + (i % 10) * 280 + ((Math.floor(i / 10) % 2) * 140)} cy={-2200 + Math.floor(i / 10) * 260} r={12} fill="#ffcf4a" opacity={0.6} />
    ))}
    {/* window */}
    <rect x={-640} y={-1500} width={520} height={460} rx={20} fill="url(#kt-sky)" stroke="#ffffff" strokeWidth={22} />
    <rect x={-640} y={-1500} width={520} height={460} rx={20} fill="none" stroke={BG} strokeWidth={BW} />
    <Cloud x={-430 + Math.sin(t * 0.2) * 20} y={-1360} s={0.5} />
    <path d="M-380 -1500 V-1040 M-640 -1270 H-120" stroke="#ffffff" strokeWidth={14} />
    {[-560, -300].map((x, i) => (
      <g key={i}>
        <path d={`M${x - 40} -1040 L${x + 40} -1040 L${x + 30} -980 L${x - 30} -980Z`} fill="#ff8a6b" stroke={BG} strokeWidth={3} />
        {[-1, 0, 1].map((k) => (
          <ellipse key={k} cx={x + k * 22} cy={-1080 - (k === 0 ? 20 : 0)} rx={16} ry={38} fill="#3ccf6e" stroke={BG} strokeWidth={3} transform={`rotate(${k * 25},${x + k * 22},-1060)`} />
        ))}
      </g>
    ))}
    <Shafts x={-380} y={-1300} n={3} spread={160} angle={-28} len={1700} w={140} t={t} op={0.45} />
    {/* cabinets */}
    <Panel x={40} y={-1640} w={900} h={420} c="#2ec4b6" id="kt-cab" />
    {[0, 1, 2].map((k) => (
      <g key={k}>
        <rect x={60 + k * 290} y={-1620} width={270} height={380} rx={10} fill="none" stroke={BG} strokeWidth={3} />
        <rect x={180 + k * 290} y={-1290} width={40} height={14} rx={7} fill="#ffd23f" stroke={BG} strokeWidth={3} />
      </g>
    ))}
    <Panel x={-1300} y={-560} w={2600} h={560} c="#2ec4b6" r={4} id="kt-low" />
    <rect x={-1320} y={-600} width={2640} height={50} rx={10} fill="#fff4e6" stroke={BG} strokeWidth={BW} />
    {/* fridge */}
    <Panel x={620} y={-1180} w={420} h={1180} c="#ff9fb4" r={40} id="kt-fridge" />
    <path d="M620 -760 H1040" stroke={BG} strokeWidth={BW} />
    <rect x={650} y={-1080} width={20} height={200} rx={10} fill="#ffffff" stroke={BG} strokeWidth={3} />
    {[
      [760, -980, "#ffd23f"],
      [900, -1050, "#3ecfff"],
      [840, -620, "#7cf29c"],
    ].map(([x, y, c], i) => (
      <circle key={i} cx={x as number} cy={y as number} r={20} fill={c as string} stroke={BG} strokeWidth={3} />
    ))}
    <rect x={720} y={-960} width={120} height={150} rx={6} fill="#ffffff" stroke={BG} strokeWidth={3} transform="rotate(-6,780,-880)" />
    <path d="M745 -920 q20 -30 40 0 t40 0" stroke="#ff5d8f" strokeWidth={5} fill="none" transform="rotate(-6,780,-880)" />
    {/* lamp */}
    <path d="M-60 -2400 V-1760" stroke={BG} strokeWidth={5} />
    <path d="M-170 -1640 Q-60 -1820 50 -1640Z" fill="#ff5d8f" stroke={BG} strokeWidth={BW} />
    <ellipse cx={-60} cy={-1600} rx={260} ry={80} fill="url(#fx-soft)" opacity={0.5} />
    <rect x={-1400} y={0} width={2800} height={1000} fill="url(#kt-check)" />
    <rect x={-1400} y={0} width={2800} height={1000} fill="#5a3a7a" opacity={0.1} />
  </g>
);

// ------------------------------------------------------------------------------------- home bathroom (seen from the mirror)
export const HomeBath: React.FC<{ t: number; night?: boolean }> = ({ t, night = false }) => (
  <g>
    <defs>
      <pattern id="hb-tile" width={70} height={70} patternUnits="userSpaceOnUse">
        <rect width={70} height={70} fill={night ? "#8e7fe0" : "#c8b8ff"} />
        <rect x={3} y={3} width={64} height={64} rx={6} fill={night ? "#9d8ff0" : "#d8ccff"} />
      </pattern>
      <VGrad id="hb-curt" stops={[[0, "#3ecfff"], [1, "#1fa6d8"]]} x2={1} y2={0} />
      <VGrad id="hb-sink" stops={[[0, "#ffffff"], [1, "#cfdcee"]]} />
    </defs>
    <rect x={-1400} y={-2400} width={2800} height={2600} fill="url(#hb-tile)" />
    {/* shower curtain */}
    <path d="M-1400 -1900 H-560 V400 H-1400Z" fill="url(#hb-curt)" />
    {Array.from({ length: 7 }, (_, i) => (
      <path key={i} d={`M${-1360 + i * 120} -1900 Q${-1330 + i * 120} -800 ${-1360 + i * 120} 400`} stroke="#ffffff" strokeWidth={30} opacity={0.55} fill="none" />
    ))}
    <path d="M-1400 -1910 H-540" stroke="#c0c8d6" strokeWidth={18} strokeLinecap="round" />
    {/* window */}
    <rect x={380} y={-1760} width={340} height={300} rx={24} fill={night ? "#1b1f5a" : "#9fe0ff"} stroke="#ffffff" strokeWidth={18} />
    {night ? (
      <g>
        <circle cx={620} cy={-1660} r={40} fill="#fff6c9" />
        <circle cx={640} cy={-1676} r={36} fill="#1b1f5a" />
        {[0, 1, 2, 3, 4].map((k) => (
          <circle key={k} cx={420 + k * 60} cy={-1720 + (k % 2) * 140} r={4} fill="#ffffff" />
        ))}
      </g>
    ) : (
      <circle cx={600} cy={-1640} r={70} fill="#fff8d8" />
    )}
    {/* towel and shelf */}
    <path d="M760 -1220 H1100" stroke="#c0c8d6" strokeWidth={14} strokeLinecap="round" />
    <path d="M800 -1220 H1060 V-760 Q930 -730 800 -760Z" fill="#ff8fab" stroke={BG} strokeWidth={BW} />
    <path d="M800 -820 H1060" stroke="#ffffff" strokeWidth={12} opacity={0.8} />
    <rect x={-500} y={-1160} width={300} height={22} rx={8} fill="#ffffff" stroke={BG} strokeWidth={3} />
    <rect x={-470} y={-1250} width={60} height={90} rx={10} fill="#ffd23f" stroke={BG} strokeWidth={3} />
    <path d="M-450 -1250 l-10 -60 M-430 -1250 l14 -70" stroke="#3ecfff" strokeWidth={10} strokeLinecap="round" />
    <path d="M-340 -1160 q-20 -60 10 -100 q30 40 10 100Z" fill="#3ccf6e" stroke={BG} strokeWidth={3} />
    {/* vanity bulbs */}
    {Array.from({ length: 7 }, (_, i) => (
      <g key={i}>
        <circle cx={-330 + i * 110} cy={-1920} r={70} fill="url(#fx-soft)" opacity={night ? 0.8 : 0.5} />
        <circle cx={-330 + i * 110} cy={-1920} r={26} fill="#fffbe0" stroke={BG} strokeWidth={3} />
      </g>
    ))}
    <Bokeh x={-600} y={-2000} w={1500} h={1400} n={10} t={t} seed={5} op={0.3} />
  </g>
);

/** the sink, in front of the character */
export const Sink: React.FC<{ t: number; water?: number }> = ({ t, water = 0 }) => (
  <g>
    <rect x={-1400} y={-330} width={2800} height={60} rx={14} fill="#fff4e6" stroke={BG} strokeWidth={BW} />
    <rect x={-1400} y={-270} width={2800} height={800} fill="#ff9fb4" stroke={BG} strokeWidth={BW} />
    <path d="M-260 -300 Q-250 -170 0 -160 Q250 -170 260 -300" fill="#ffffff" stroke={BG} strokeWidth={BW} />
    <g transform="translate(300,40)">
      <rect x={-30} y={-420} width={60} height={100} rx={14} fill="#dfe6f0" stroke={BG} strokeWidth={BW} />
      <path d="M0 -420 Q0 -460 -60 -460 H-110 V-430 H-60 Q-40 -430 -40 -410" fill="#dfe6f0" stroke={BG} strokeWidth={BW} />
      {water > 0 ? <path d={`M-100 -430 Q${-104 + Math.sin(t * 30) * 2} -380 -100 -340`} stroke="#8fe0ff" strokeWidth={14} strokeLinecap="round" opacity={water} /> : null}
    </g>
  </g>
);

// ------------------------------------------------------------------------------------- bedroom
export const Bedroom: React.FC<{ t: number; mode: "night" | "golden" }> = ({ t, mode }) => {
  const night = mode === "night";
  const wall = night ? "#33377e" : "#ff9e7a";
  return (
    <g>
      <defs>
        <VGrad id={`br-wall-${mode}`} stops={[[0, lighten(wall, 0.08)], [1, darken(wall, 0.18)]]} />
        <VGrad id={`br-win-${mode}`} stops={night ? [[0, "#0d1240"], [1, "#2c2f7a"]] : [[0, "#ff7a59"], [0.6, "#ffc36b"], [1, "#fff0b0"]]} />
      </defs>
      <rect x={-1500} y={-2500} width={3000} height={2500} fill={`url(#br-wall-${mode})`} />
      {/* window */}
      <rect x={-300} y={-1900} width={560} height={600} rx={30} fill={`url(#br-win-${mode})`} stroke="#ffffff" strokeWidth={22} />
      {night ? (
        <g>
          <circle cx={120} cy={-1760} r={56} fill="#fff6c9" />
          <circle cx={146} cy={-1780} r={50} fill="#0d1240" />
          {Array.from({ length: 12 }, (_, k) => (
            <circle key={k} cx={-260 + hash(k) * 480} cy={-1860 + hash(k * 3) * 520} r={3 + hash(k * 7) * 4} fill="#ffffff" opacity={0.5 + 0.5 * Math.sin(t * 3 + k)} />
          ))}
        </g>
      ) : (
        <g>
          <circle cx={-20} cy={-1440} r={130} fill="#fff3b0" />
          <path d="M-300 -1380 Q-100 -1470 260 -1400 V-1300 H-300Z" fill="#ff6b8b" opacity={0.6} />
        </g>
      )}
      <path d="M-20 -1900 V-1300 M-300 -1600 H260" stroke="#ffffff" strokeWidth={14} />
      <rect x={-300} y={-1900} width={560} height={600} rx={30} fill="none" stroke={BG} strokeWidth={BW} />
      {/* curtains */}
      {[-1, 1].map((s) => (
        <path key={s} d={`M${s > 0 ? 260 : -300} -1960 q${s * 160} 300 ${s * 80} 700 l${s * 120} 0 q${s * 20} -400 ${s * -20} -700Z`} fill={night ? "#7a4bd6" : "#ffd23f"} stroke={BG} strokeWidth={BW} />
      ))}
      {!night ? <Shafts x={-20} y={-1700} n={4} spread={150} angle={-35} len={2400} w={150} t={t} op={0.55} /> : null}
      {/* string lights */}
      <path d="M-1500 -2150 Q-750 -1950 0 -2150 T1500 -2150" stroke="#2a1b3d" strokeWidth={4} fill="none" opacity={0.6} />
      {Array.from({ length: 16 }, (_, i) => {
        const x = -1450 + i * 190;
        const u = ((x + 1500) % 1500) / 1500;
        const y = -2150 + Math.sin(u * Math.PI) * 200 * (x < 0 ? 1 : -1) * -1 + 20;
        const c = ["#ffd23f", "#ff5d8f", "#3ecfff", "#7cf29c"][i % 4];
        const tw = 0.6 + 0.4 * Math.sin(t * 2 + i * 1.3);
        return (
          <g key={i}>
            <circle cx={x} cy={y} r={70} fill={c} opacity={(night ? 0.35 : 0.18) * tw} />
            <ellipse cx={x} cy={y} rx={14} ry={20} fill={c} stroke={BG} strokeWidth={3} />
          </g>
        );
      })}
      {/* posters */}
      <g transform="translate(-1000,-1700) rotate(-4)">
        <rect x={-180} y={-240} width={360} height={480} rx={8} fill="#1fb5a8" stroke={BG} strokeWidth={BW} />
        <circle cx={0} cy={-20} r={110} fill="#ffd23f" stroke={BG} strokeWidth={BW} />
        <ellipse cx={0} cy={-20} rx={180} ry={40} fill="none" stroke="#ff5d8f" strokeWidth={14} transform="rotate(-18)" />
      </g>
      <g transform="translate(820,-1660) rotate(5)">
        <rect x={-150} y={-200} width={300} height={400} rx={8} fill="#ff5d8f" stroke={BG} strokeWidth={BW} />
        <path d="M-30 -120 L40 -120 L0 -10 L60 -10 L-40 150 L-10 30 L-60 30Z" fill="#ffd23f" stroke={BG} strokeWidth={4} strokeLinejoin="round" />
      </g>
      {/* bed */}
      <rect x={-1500} y={-820} width={120} height={820} rx={20} fill="#a8653a" stroke={BG} strokeWidth={BW} />
      <rect x={-1400} y={-480} width={1200} height={320} rx={40} fill="#fffaf0" stroke={BG} strokeWidth={BW} />
      <path d="M-1350 -520 Q-800 -620 -220 -520 L-200 -170 L-1380 -170Z" fill={night ? "#3a6bd6" : "#2ec4b6"} stroke={BG} strokeWidth={BW} strokeLinejoin="round" />
      {Array.from({ length: 5 }, (_, i) => (
        <circle key={i} cx={-1200 + i * 220} cy={-380} r={30} fill="#ffffff" opacity={0.35} />
      ))}
      <ellipse cx={-1240} cy={-560} rx={150} ry={70} fill="#ffffff" stroke={BG} strokeWidth={BW} />
      <rect x={-1400} y={-170} width={1200} height={170} fill="#a8653a" stroke={BG} strokeWidth={BW} />
      {/* nightstand + lamp */}
      <Panel x={300} y={-520} w={360} h={520} c="#ffd23f" id={`br-ns-${mode}`} />
      <path d="M300 -320 H660" stroke={BG} strokeWidth={3} />
      <rect x={455} y={-440} width={50} height={14} rx={7} fill="#ffffff" stroke={BG} strokeWidth={3} />
      <rect x={440} y={-700} width={30} height={180} fill="#3b3b4f" />
      <path d="M360 -700 L550 -700 L510 -820 L400 -820Z" fill="#ff8fab" stroke={BG} strokeWidth={BW} strokeLinejoin="round" />
      <ellipse cx={455} cy={-660} rx={300} ry={220} fill="url(#fx-soft)" opacity={night ? 0.35 : 0.2} />
      {/* floor */}
      <rect x={-1500} y={0} width={3000} height={1000} fill={night ? "#5a3a6b" : "#c9814f"} />
      {Array.from({ length: 10 }, (_, i) => (
        <path key={i} d={`M-1500 ${40 + i * 90} H1500`} stroke={night ? "#4a2f5a" : "#b06d3e"} strokeWidth={4} />
      ))}
      <Motes x={-900} y={-1900} w={1800} h={1800} n={night ? 14 : 30} t={t} seed={11} size={6} op={night ? 0.3 : 0.7} />
    </g>
  );
};

// ------------------------------------------------------------------------------------- hallway
const LOCKER_COLS = ["#3ab0ff", "#ff6b6b", "#ffd23f", "#2ec4b6", "#a78bfa"];
export const LOCKER_W = 150;
/** the x of locker k's centre */
export const lockerX = (k: number) => k * LOCKER_W;

export const Locker: React.FC<{ k: number; c?: string; sticker?: boolean; open?: number }> = ({ k, c, sticker }) => {
  const x = lockerX(k) - LOCKER_W / 2 + 5;
  const col = c ?? LOCKER_COLS[((k % 5) + 5) % 5];
  return (
    <g>
      <rect x={x} y={-1000} width={LOCKER_W - 10} height={880} rx={10} fill={col} stroke={BG} strokeWidth={BW} />
      <rect x={x} y={-1000} width={22} height={880} rx={6} fill={lighten(col, 0.25)} opacity={0.6} />
      <rect x={x + LOCKER_W - 40} y={-1000} width={30} height={880} rx={6} fill={darken(col, 0.15)} opacity={0.5} />
      {[0, 1, 2, 3].map((v) => (
        <rect key={v} x={x + 30} y={-950 + v * 26} width={LOCKER_W - 70} height={10} rx={5} fill={darken(col, 0.3)} />
      ))}
      <rect x={x + 44} y={-800} width={LOCKER_W - 98} height={22} rx={4} fill="#fffbe9" stroke={BG} strokeWidth={2} />
      <rect x={x + LOCKER_W - 46} y={-600} width={18} height={80} rx={9} fill="#e6ebf2" stroke={BG} strokeWidth={3} />
      {sticker ? <circle cx={x + 50} cy={-420} r={22} fill={["#ff5d8f", "#ffffff", "#7cf29c"][((k % 3) + 3) % 3]} stroke={BG} strokeWidth={3} /> : null}
    </g>
  );
};

export const Hall: React.FC<{ t: number; x0: number; x1: number; cold?: boolean; skip?: number[] }> = ({ t, x0, x1, cold = false, skip = [] }) => {
  const k0 = Math.floor(x0 / LOCKER_W) - 1;
  const k1 = Math.ceil(x1 / LOCKER_W) + 1;
  const w0 = Math.floor(x0 / 700) - 1;
  const w1 = Math.ceil(x1 / 700) + 1;
  return (
    <g>
      <defs>
        <VGrad id="hl-wall" stops={cold ? [[0, "#b9c6ea"], [1, "#8f9ccc"]] : [[0, "#fff6e4"], [1, "#ffe1c2"]]} />
        <VGrad id="hl-floor" stops={cold ? [[0, "#6f7fb0"], [1, "#4a5688"]] : [[0, "#d7e2f5"], [1, "#a9bce0"]]} />
        <VGrad id="hl-win" stops={cold ? [[0, "#5a6a9a"], [1, "#8a9ac6"]] : [[0, "#5ec8ff"], [1, "#d6f5ff"]]} />
      </defs>
      <rect x={x0 - 400} y={-2400} width={x1 - x0 + 800} height={2400} fill="url(#hl-wall)" />
      <rect x={x0 - 400} y={-1100} width={x1 - x0 + 800} height={40} fill={cold ? "#7a88ba" : "#ffb38a"} />
      {Array.from({ length: w1 - w0 + 1 }, (_, i) => {
        const wx = (w0 + i) * 700;
        return (
          <g key={i}>
            <rect x={wx - 200} y={-1900} width={400} height={640} rx={30} fill="url(#hl-win)" stroke="#ffffff" strokeWidth={20} />
            <path d={`M${wx} -1900 V-1260 M${wx - 200} -1580 H${wx + 200}`} stroke="#ffffff" strokeWidth={12} />
            <rect x={wx - 200} y={-1900} width={400} height={640} rx={30} fill="none" stroke={BG} strokeWidth={BW} />
            {cold
              ? Array.from({ length: 10 }, (_, r) => {
                  const ry = ((hash(r + i * 9) * 640 + t * 900) % 640) - 1900;
                  const rx = wx - 190 + hash(r * 3 + i) * 380;
                  return <path key={r} d={`M${rx} ${ry} l-8 40`} stroke="#d9e4ff" strokeWidth={4} opacity={0.7} />;
                })
              : null}
            {!cold ? <Shafts x={wx} y={-1600} n={2} spread={180} angle={-24} len={2000} w={180} t={t + i} op={0.42} /> : null}
          </g>
        );
      })}
      {!cold ? <Pennants x0={x0 - 400} x1={x1 + 400} y={-2150} sag={70} t={t} /> : null}
      {Array.from({ length: k1 - k0 + 1 }, (_, i) => (skip.includes(k0 + i) ? null : <Locker key={i} k={k0 + i} sticker={hash(k0 + i) > 0.7} c={cold ? ["#7b8ec6", "#8f86c4", "#6f9ac0"][((k0 + i) % 3 + 3) % 3] : undefined} />))}
      <rect x={x0 - 400} y={-120} width={x1 - x0 + 800} height={120} fill={cold ? "#4a4f7a" : "#6b5a9a"} />
      <rect x={x0 - 400} y={0} width={x1 - x0 + 800} height={1200} fill="url(#hl-floor)" />
      {Array.from({ length: w1 - w0 + 1 }, (_, i) => (
        <ellipse key={i} cx={(w0 + i) * 700 + 120} cy={220} rx={240} ry={40} fill="#ffffff" opacity={cold ? 0.1 : 0.35} />
      ))}
      <path d={`M${x0 - 400} 0 H${x1 + 400}`} stroke={BG} strokeWidth={BW} />
      {!cold ? <Motes x={x0} y={-1900} w={x1 - x0} h={1900} n={Math.round((x1 - x0) / 60)} t={t} seed={2} size={6} op={0.6} /> : null}
    </g>
  );
};

/** a vending machine on the hallway wall */
export const Vending: React.FC<{ x: number; t: number }> = ({ x }) => (
  <g transform={`translate(${x},0)`}>
    <Panel x={-220} y={-1160} w={440} h={1160} c="#3a6bd6" r={24} id="vm-body" />
    <rect x={-180} y={-1100} width={260} height={760} rx={12} fill="#c9ecff" stroke={BG} strokeWidth={BW} />
    {[0, 1, 2, 3, 4].map((r) =>
      [0, 1, 2, 3].map((c) => (
        <rect key={`${r}${c}`} x={-166 + c * 62} y={-1080 + r * 148} width={44} height={100} rx={10} fill={r % 2 ? "#ff4f5e" : "#9fe2ff"} stroke={BG} strokeWidth={3} />
      )),
    )}
    <rect x={100} y={-1000} width={90} height={160} rx={10} fill="#2a3a7a" stroke={BG} strokeWidth={3} />
    <rect x={-180} y={-280} width={360} height={110} rx={12} fill="#1e2a5a" stroke={BG} strokeWidth={3} />
    <ellipse cx={0} cy={-1100} rx={300} ry={160} fill="url(#fx-soft)" opacity={0.3} />
  </g>
);

// ------------------------------------------------------------------------------------- one locker, close
export const LockerOpen: React.FC<{ t: number; open: number; inner: React.ReactNode; col?: string; cold?: boolean }> = ({ open, inner, col = "#3ab0ff", cold = false }) => {
  const a = Math.max(0, Math.min(1, open));
  const dw = 600 * Math.cos((a * Math.PI) / 2 * 0.92);
  return (
    <g>
      <defs>
        <VGrad id="lo-in" stops={[[0, "#24285a"], [1, "#3a3f80"]]} />
      </defs>
      <rect x={-2000} y={-2600} width={4000} height={3600} fill={cold ? "#8f9ccc" : "#ffe1c2"} />
      {[-2, -1, 1, 2].map((k) => (
        <g key={k}>
          <rect x={k * 640 - 300} y={-1500} width={600} height={2600} rx={20} fill={cold ? "#7b8ec6" : LOCKER_COLS[(k + 5) % 5]} stroke={BG} strokeWidth={6} />
          {[0, 1, 2, 3].map((v) => (
            <rect key={v} x={k * 640 - 200} y={-1400 + v * 60} width={400} height={24} rx={12} fill={darken(cold ? "#7b8ec6" : LOCKER_COLS[(k + 5) % 5], 0.3)} />
          ))}
        </g>
      ))}
      {/* the opening */}
      <rect x={-300} y={-1500} width={600} height={2600} rx={16} fill="url(#lo-in)" stroke={BG} strokeWidth={6} />
      <rect x={-290} y={-900} width={580} height={24} fill="#5a5fa0" />
      {[0, 1, 2].map((b) => (
        <rect key={b} x={-250 + b * 70} y={-1110} width={60} height={210} rx={6} fill={["#ff6b6b", "#ffd23f", "#7cf29c"][b]} stroke={BG} strokeWidth={3} />
      ))}
      <path d="M150 -1050 q40 0 40 40" stroke="#c0c8d6" strokeWidth={10} fill="none" strokeLinecap="round" />
      <g>{inner}</g>
      {/* the door swinging toward us, hinged on the left */}
      {dw > 4 ? (
        <g>
          <path d={`M-300 -1500 L${-300 + dw} ${-1500 - (600 - dw) * 0.12} L${-300 + dw} ${1100 + (600 - dw) * 0.12} L-300 1100Z`} fill={darken(col, a * 0.25)} stroke={BG} strokeWidth={6} strokeLinejoin="round" />
          {[0, 1, 2, 3].map((v) => (
            <rect key={v} x={-300 + dw * 0.17} y={-1400 + v * 60} width={dw * 0.66} height={24} rx={12} fill={darken(col, 0.35)} />
          ))}
          <rect x={-300 + dw * 0.86} y={-300} width={Math.max(4, dw * 0.06)} height={160} rx={8} fill="#e6ebf2" stroke={BG} strokeWidth={4} />
        </g>
      ) : null}
    </g>
  );
};

/** a sticky note with handwriting: (x, y) centre, `size` the edge */
export const StickyNote: React.FC<{ x: number; y: number; size?: number; rot?: number; lines: string[]; star?: boolean; color?: string; write?: number; fontSize?: number }> = ({
  x,
  y,
  size = 360,
  rot = -3,
  lines,
  star = true,
  color = "#ffe45c",
  write = 1,
  fontSize,
}) => {
  const fs = fontSize ?? size * 0.15;
  const total = lines.join("").length;
  let used = 0;
  return (
    <g transform={`translate(${x},${y}) rotate(${rot})`}>
      <rect x={-size / 2 + 8} y={-size / 2 + 14} width={size} height={size} fill="#2a1b3d" opacity={0.18} />
      <path d={`M${-size / 2} ${-size / 2} H${size / 2} V${size / 2 - 30} Q${size / 2 - 10} ${size / 2 - 6} ${size / 2 - 40} ${size / 2} H${-size / 2}Z`} fill={color} />
      <rect x={-size / 2} y={-size / 2} width={size} height={size * 0.16} fill={darken(color, 0.06)} opacity={0.6} />
      <path d={`M${size / 2} ${size / 2 - 30} Q${size / 2 - 30} ${size / 2 - 26} ${size / 2 - 40} ${size / 2}`} fill={darken(color, 0.12)} />
      {lines.map((ln, i) => {
        const n = Math.max(0, Math.min(ln.length, Math.round(write * total - used)));
        used += ln.length;
        return (
          <text key={i} x={-size / 2 + size * 0.1} y={-size / 2 + size * 0.3 + i * fs * 1.15} fontFamily={HAND_FONT} fontWeight={700} fontSize={fs} fill="#2b2160">
            {ln.slice(0, n)}
          </text>
        );
      })}
      {star && write >= 0.98 ? <Star x={size / 2 - size * 0.17} y={size / 2 - size * 0.2} r={size * 0.08} fill="#ffb800" stroke="#2b2160" sw={3} /> : null}
    </g>
  );
};

// ------------------------------------------------------------------------------------- cafeteria
export const Cafeteria: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <defs>
      <VGrad id="cf-wall" stops={[[0, "#a8f0e0"], [1, "#6fdcc6"]]} />
      <VGrad id="cf-steel" stops={[[0, "#eef3f9"], [0.5, "#c9d4e2"], [1, "#9fb0c6"]]} />
      <VGrad id="cf-win" stops={[[0, "#5ec8ff"], [1, "#e6f8ff"]]} />
    </defs>
    <rect x={-1800} y={-2600} width={3600} height={2600} fill="url(#cf-wall)" />
    {[-1100, -300, 500, 1300].map((x, i) => (
      <g key={i}>
        <rect x={x - 260} y={-2200} width={520} height={560} rx={30} fill="url(#cf-win)" stroke="#ffffff" strokeWidth={20} />
        <path d={`M${x} -2200 V-1640`} stroke="#ffffff" strokeWidth={12} />
        <Shafts x={x} y={-1900} n={2} spread={200} angle={-20} len={2200} w={200} t={t + i} op={0.4} />
      </g>
    ))}
    {/* menu board: pictures only */}
    <rect x={-560} y={-1560} width={1120} height={300} rx={20} fill="#2a3a5a" stroke={BG} strokeWidth={BW} />
    {[-380, -130, 130, 380].map((x, i) => (
      <g key={i}>
        <circle cx={x} cy={-1410} r={80} fill={["#ffd23f", "#ff6b6b", "#7cf29c", "#ffb35c"][i]} stroke="#ffffff" strokeWidth={6} />
        {i === 0
          ? [0, 1, 2, 3].map((f) => <rect key={f} x={x - 40 + f * 22} y={-1460 + (f % 2) * 10} width={14} height={80} rx={5} fill="#fff2a8" stroke={BG} strokeWidth={2} />)
          : null}
      </g>
    ))}
    {/* heat lamps */}
    {[-600, -200, 200, 600].map((x, i) => (
      <g key={i}>
        <path d={`M${x} -1260 V-1060`} stroke={BG} strokeWidth={5} />
        <path d={`M${x - 90} -980 L${x - 60} -1070 L${x + 60} -1070 L${x + 90} -980Z`} fill="#ff6b6b" stroke={BG} strokeWidth={BW} />
        <ellipse cx={x} cy={-900} rx={220} ry={140} fill="#ffb35c" opacity={0.28} style={{ mixBlendMode: "screen" }} />
      </g>
    ))}
    <rect x={-1800} y={0} width={3600} height={1000} fill="#f3d9b8" />
  </g>
);

/** the counter goes in front of the lunch lady */
export const Counter: React.FC<{ t: number }> = () => (
  <g>
    <path d="M-1800 -700 H1800 L1800 -660 H-1800Z" fill="#ffffff" opacity={0.25} stroke="#ffffff" strokeWidth={4} />
    <rect x={-1800} y={-700} width={3600} height={240} fill="#ffffff" opacity={0.12} />
    <path d="M-1500 -690 L-1400 -470 M400 -690 L520 -470" stroke="#ffffff" strokeWidth={18} opacity={0.5} strokeLinecap="round" />
    <rect x={-1800} y={-470} width={3600} height={60} rx={10} fill="url(#cf-steel)" stroke={BG} strokeWidth={BW} />
    {[-900, -450, 0, 450, 900].map((x, i) => (
      <g key={i}>
        <rect x={x - 190} y={-470} width={380} height={50} rx={6} fill={["#ffcf4a", "#7cf29c", "#ffd35c", "#ff8a6b", "#c9a0ff"][i]} stroke={BG} strokeWidth={3} />
        {i === 2 ? Array.from({ length: 12 }, (_, f) => <rect key={f} x={x - 170 + f * 28} y={-500 + (f % 3) * 6} width={16} height={56} rx={5} fill="#ffe27a" stroke={BG} strokeWidth={2} transform={`rotate(${(f % 2 ? 8 : -8)},${x - 160 + f * 28},-480)`} />) : null}
      </g>
    ))}
    <rect x={-1800} y={-410} width={3600} height={410} fill="url(#cf-steel)" stroke={BG} strokeWidth={BW} />
    {Array.from({ length: 9 }, (_, i) => (
      <path key={i} d={`M${-1600 + i * 400} -380 V-30`} stroke="#8fa0b8" strokeWidth={4} />
    ))}
    <rect x={-1800} y={-260} width={3600} height={24} fill="#7fc8e8" />
  </g>
);

/** the long table in front of seated kids, front view */
export const Table: React.FC<{ y?: number; c?: string }> = ({ y = -300, c = "#ff8a6b" }) => (
  <g>
    <rect x={-1600} y={y} width={3200} height={46} rx={12} fill={lighten(c, 0.2)} stroke={BG} strokeWidth={BW} />
    <rect x={-1580} y={y + 46} width={3160} height={70} fill={darken(c, 0.12)} stroke={BG} strokeWidth={BW} />
    {[-1300, 1300].map((x) => (
      <rect key={x} x={x - 26} y={y + 116} width={52} height={-y - 116} fill="#6b5a9a" stroke={BG} strokeWidth={BW} />
    ))}
  </g>
);

/** the can robot Dev built: waves its claw, eyes blink */
export const CanRobot: React.FC<{ x: number; y: number; s?: number; t: number }> = ({ x, y, s = 1, t }) => {
  const wave = Math.sin(t * 6) * 22;
  const blink = (t % 2.2) < 0.12;
  return (
    <g transform={`translate(${x},${y}) scale(${s})`}>
      <rect x={-70} y={-170} width={140} height={170} rx={18} fill="#c9d4e2" stroke="#2a1b3d" strokeWidth={6} />
      <rect x={-70} y={-120} width={140} height={60} fill="#ff4f5e" />
      <rect x={-70} y={-170} width={140} height={170} rx={18} fill="none" stroke="#2a1b3d" strokeWidth={6} />
      <rect x={-56} y={-300} width={112} height={130} rx={16} fill="#ffd23f" stroke="#2a1b3d" strokeWidth={6} />
      {[-24, 24].map((ex) => (
        <g key={ex}>
          <circle cx={ex} cy={-240} r={20} fill="#ffffff" stroke="#2a1b3d" strokeWidth={5} />
          {blink ? <path d={`M${ex - 14} -240 h28`} stroke="#2a1b3d" strokeWidth={6} /> : <circle cx={ex + 4} cy={-238} r={9} fill="#2a1b3d" />}
        </g>
      ))}
      <path d="M0 -300 V-350" stroke="#2a1b3d" strokeWidth={6} />
      <circle cx={0} cy={-358} r={12} fill="#ff5d8f" stroke="#2a1b3d" strokeWidth={5} />
      <path d={`M70 -120 L130 ${-170 + wave} M130 ${-170 + wave} l24 -20 M130 ${-170 + wave} l28 6`} stroke="#2a1b3d" strokeWidth={10} strokeLinecap="round" />
      <path d="M-70 -120 L-120 -60" stroke="#2a1b3d" strokeWidth={10} strokeLinecap="round" />
      <ellipse cx={0} cy={6} rx={90} ry={14} fill="#2a1b3d" opacity={0.2} />
    </g>
  );
};

// ------------------------------------------------------------------------------------- barbershop
export const Barber: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <defs>
      <VGrad id="bb-wall" stops={[[0, "#7fe6d6"], [1, "#4ccdb8"]]} />
      <VGrad id="bb-street" stops={[[0, "#ffe7b0"], [1, "#ffc98a"]]} />
      <pattern id="bb-floor" width={140} height={140} patternUnits="userSpaceOnUse">
        <rect width={140} height={140} fill="#fdf6ff" />
        <rect width={70} height={70} fill="#2a2a3e" />
        <rect x={70} y={70} width={70} height={70} fill="#2a2a3e" />
      </pattern>
      <clipPath id="bb-winclip">
        <rect x={-1050} y={-1900} width={700} height={1100} rx={30} />
      </clipPath>
    </defs>
    <rect x={-1800} y={-2600} width={3600} height={2600} fill="url(#bb-wall)" />
    {Array.from({ length: 18 }, (_, i) => (
      <path key={i} d={`M-1800 ${-2500 + i * 120} H1800`} stroke="#ffffff" strokeWidth={3} opacity={0.25} />
    ))}
    {/* window to the street */}
    <rect x={-1050} y={-1900} width={700} height={1100} rx={30} fill="url(#bb-street)" />
    <g clipPath="url(#bb-winclip)">
      <rect x={-1050} y={-1100} width={700} height={300} fill="#d9c6b0" />
      <Tree x={-560} y={-1100} s={0.7} />
    </g>
    {/* barber pole */}
    <g transform="translate(1000,-1500)">
      <rect x={-50} y={-360} width={100} height={720} rx={50} fill="#ffffff" stroke={BG} strokeWidth={BW} />
      <clipPath id="bb-pole">
        <rect x={-46} y={-356} width={92} height={712} rx={46} />
      </clipPath>
      <g clipPath="url(#bb-pole)">
        {Array.from({ length: 14 }, (_, i) => (
          <path key={i} d={`M-60 ${-420 + i * 100 + ((t * 120) % 100)} l120 -80 v40 l-120 80Z`} fill={i % 2 ? "#ff4f5e" : "#3a6bd6"} />
        ))}
      </g>
      <rect x={-60} y={-400} width={120} height={50} rx={20} fill="#ffd23f" stroke={BG} strokeWidth={BW} />
      <rect x={-60} y={350} width={120} height={50} rx={20} fill="#ffd23f" stroke={BG} strokeWidth={BW} />
    </g>
    {/* shelf with bottles */}
    <rect x={300} y={-1300} width={520} height={24} rx={8} fill="#ffffff" stroke={BG} strokeWidth={3} />
    {[0, 1, 2, 3, 4].map((b) => (
      <rect key={b} x={330 + b * 95} y={-1420 + (b % 2) * 30} width={60} height={120 - (b % 2) * 30} rx={14} fill={["#ff5d8f", "#3ecfff", "#ffd23f", "#a78bfa", "#7cf29c"][b]} stroke={BG} strokeWidth={3} />
    ))}
    <rect x={-1800} y={0} width={3600} height={1000} fill="url(#bb-floor)" />
    <rect x={-1800} y={0} width={3600} height={1000} fill="#4ccdb8" opacity={0.15} />
    <Bokeh x={-1200} y={-2300} w={2400} h={1600} n={12} t={t} seed={9} op={0.3} />
  </g>
);

/** the chair back, behind the sitter */
export const BarberChair: React.FC = () => (
  <g>
    <rect x={-200} y={-860} width={400} height={560} rx={70} fill="#ff4f5e" stroke="#2a1b3d" strokeWidth={6} />
    <rect x={-160} y={-820} width={320} height={480} rx={50} fill="#ff6b78" />
    <rect x={-40} y={-960} width={80} height={110} rx={30} fill="#ff4f5e" stroke="#2a1b3d" strokeWidth={6} />
    <rect x={-60} y={-120} width={120} height={120} fill="#c9d4e2" stroke="#2a1b3d" strokeWidth={6} />
  </g>
);

/** the barbershop window frame and glare, drawn over whoever walks past */
export const BarberWindowFrame: React.FC = () => (
  <g>
    <rect x={-1050} y={-1900} width={700} height={1100} rx={30} fill="none" stroke="#ffffff" strokeWidth={24} />
    <rect x={-1050} y={-1900} width={700} height={1100} rx={30} fill="none" stroke={BG} strokeWidth={BW} />
    <path d="M-1030 -1300 L-860 -1880" stroke="#ffffff" strokeWidth={22} opacity={0.35} strokeLinecap="round" />
  </g>
);

// ------------------------------------------------------------------------------------- stage
export const Stage: React.FC<{ t: number; spot?: number }> = ({ t, spot = 1 }) => (
  <g>
    <defs>
      <VGrad id="sg-back" stops={[[0, "#3a1a6b"], [1, "#7a2f9a"]]} />
      <VGrad id="sg-curt" stops={[[0, "#c21f4a"], [0.5, "#ff3d6b"], [1, "#c21f4a"]]} x2={1} y2={0} />
      <VGrad id="sg-floor" stops={[[0, "#ffb35c"], [1, "#c26a2f"]]} />
    </defs>
    <rect x={-1800} y={-2800} width={3600} height={2800} fill="url(#sg-back)" />
    {Array.from({ length: 30 }, (_, i) => (
      <circle key={i} cx={-1600 + hash(i) * 3200} cy={-2600 + hash(i * 3) * 2000} r={4 + hash(i * 5) * 8} fill="#ffffff" opacity={0.3 + 0.4 * Math.sin(t * 3 + i)} />
    ))}
    {/* curtains */}
    {[-1, 1].map((s) => (
      <g key={s}>
        {Array.from({ length: 5 }, (_, i) => (
          <rect key={i} x={s < 0 ? -1800 + i * 150 : 1050 + i * 150} y={-2800} width={150} height={2800} fill="url(#sg-curt)" />
        ))}
        <path d={`M${s * 1050} -2800 Q${s * 1000} -1400 ${s * 1080} 0`} stroke={BG} strokeWidth={BW} fill="none" />
      </g>
    ))}
    <path d={`M-1800 -2500 ${Array.from({ length: 18 }, (_, i) => `Q${-1700 + i * 200} -2300 ${-1600 + i * 200} -2500`).join(" ")} V-2800 H-1800Z`} fill="#ff3d6b" stroke={BG} strokeWidth={BW} />
    <path d="M-1800 -2500 H1800" stroke="#ffd23f" strokeWidth={14} />
    {/* spotlight */}
    <g style={{ mixBlendMode: "screen" }} opacity={spot}>
      <path d="M-120 -2800 L120 -2800 L520 0 L-520 0Z" fill="url(#fx-spot)" opacity={0.55} />
      <ellipse cx={0} cy={0} rx={560} ry={110} fill="#fff6d0" opacity={0.6} />
      {[-1, 1].map((s) => (
        <path key={s} d={`M${s * 1500} -2600 L${s * 1450} -2600 L${s * 200} 0 L${s * 520} 0Z`} fill={s < 0 ? "#ff5dd2" : "#3ecfff"} opacity={0.22 + 0.1 * Math.sin(t * 2 + s)} />
      ))}
    </g>
    <rect x={-1800} y={0} width={3600} height={600} fill="url(#sg-floor)" />
    {Array.from({ length: 6 }, (_, i) => (
      <path key={i} d={`M-1800 ${30 + i * 50} H1800`} stroke="#a85a26" strokeWidth={4} opacity={0.6} />
    ))}
    <rect x={-1800} y={300} width={3600} height={40} fill="#2a1b3d" />
    {Array.from({ length: 9 }, (_, i) => (
      <ellipse key={i} cx={-1600 + i * 400} cy={290} rx={40} ry={16} fill="#fff3a0" />
    ))}
  </g>
);

/** the audience: heads and shoulders from behind, phones up */
export const Crowd: React.FC<{ t: number; y: number; cheer: number; miloX?: number }> = ({ t, y, cheer, miloX = -260 }) => {
  const cols = ["#ff6b8b", "#4fa3ff", "#8b5cf6", "#ff9f43", "#2ec4b6", "#f15bb5", "#00bbf9"];
  const hair = ["#2e1c16", "#5a3a22", "#1d1410", "#c98a3a", "#7a3a22", "#141014"];
  const row = (yy: number, n: number, x0: number, dx: number, s: number, seed: number) =>
    Array.from({ length: n }, (_, i) => {
      const x = x0 + i * dx + (hash(i + seed) - 0.5) * 40;
      const isMilo = seed === 1 && Math.abs(x - miloX) < dx / 2;
      const jump = cheer * Math.max(0, Math.sin(t * 9 + i * 1.7)) * 40;
      const phone = hash(i * 7 + seed) > 0.6;
      return (
        <g key={`${seed}-${i}`} transform={`translate(${isMilo ? miloX : x},${yy - jump}) scale(${s})`}>
          {phone && !isMilo ? (
            <g transform={`translate(80,-260) rotate(${10 + Math.sin(t * 2 + i) * 6})`}>
              <rect x={-18} y={-160} width={14} height={140} rx={6} fill={cols[i % cols.length]} stroke="#2a1b3d" strokeWidth={5} />
              <rect x={-36} y={-260} width={56} height={100} rx={10} fill="#2b2a3a" stroke="#2a1b3d" strokeWidth={5} />
              <circle cx={-8} cy={-246} r={26} fill="url(#fx-soft)" opacity={0.9} />
            </g>
          ) : null}
          <path d="M-150 0 Q-150 -170 0 -180 Q150 -170 150 0Z" fill={isMilo ? "#ffcf2e" : cols[(i + seed) % cols.length]} stroke="#2a1b3d" strokeWidth={6} />
          <circle cx={0} cy={-280} r={110} fill={isMilo ? "#ffcf2e" : hair[(i * 3 + seed) % hair.length]} stroke="#2a1b3d" strokeWidth={6} />
          {isMilo ? <path d="M-80 -230 Q0 -160 80 -230" stroke="#e0a91c" strokeWidth={10} fill="none" /> : <path d="M-60 -340 q40 -30 90 -10" stroke="#ffffff" strokeWidth={10} opacity={0.18} fill="none" strokeLinecap="round" />}
        </g>
      );
    });
  return (
    <g>
      {row(y - 140, 9, -1500, 380, 0.8, 2)}
      {row(y, 8, -1350, 400, 1, 1)}
    </g>
  );
};

// ------------------------------------------------------------------------------------- backdrops
/** a turning sunburst behind a close-up */
export const Burst: React.FC<{ t: number; c1: string; c2: string; cx?: number; cy?: number }> = ({ t, c1, c2, cx = 0, cy = 0 }) => (
  <g>
    <rect x={cx - 3000} y={cy - 3000} width={6000} height={6000} fill={c1} />
    <g transform={`translate(${cx},${cy}) rotate(${t * 8})`}>
      {Array.from({ length: 16 }, (_, i) => {
        const a = (i / 16) * Math.PI * 2;
        const b = a + Math.PI / 16;
        return <path key={i} d={`M0 0 L${Math.cos(a) * 4000} ${Math.sin(a) * 4000} L${Math.cos(b) * 4000} ${Math.sin(b) * 4000}Z`} fill={c2} opacity={0.55} />;
      })}
    </g>
    <circle cx={cx} cy={cy} r={900} fill="url(#fx-soft)" opacity={0.45} />
  </g>
);

/** the bedroom floor from above, with a round rug */
export const FloorTop: React.FC<{ t: number }> = ({ t }) => (
  <g>
    <rect x={-2000} y={-2400} width={4000} height={4800} fill="#c9814f" />
    {Array.from({ length: 22 }, (_, i) => (
      <g key={i}>
        <path d={`M${-2000 + i * 190} -2400 V2400`} stroke="#a8653a" strokeWidth={5} />
        <path d={`M${-2000 + i * 190} ${-2400 + hash(i) * 1200} h190 M${-2000 + i * 190} ${-600 + hash(i * 3) * 1600} h190`} stroke="#a8653a" strokeWidth={4} />
      </g>
    ))}
    <circle cx={0} cy={0} r={1300} fill="#7a4bd6" stroke={BG} strokeWidth={6} />
    <circle cx={0} cy={0} r={1150} fill="none" stroke="#ffd23f" strokeWidth={30} />
    <circle cx={0} cy={0} r={1000} fill="#8b5cf6" />
    {Array.from({ length: 24 }, (_, i) => (
      <circle key={i} cx={Math.cos((i / 24) * Math.PI * 2) * 1225} cy={Math.sin((i / 24) * Math.PI * 2) * 1225} r={18} fill="#ff5d8f" />
    ))}
    {/* golden light from the window, falling across the floor */}
    <path d="M-2000 -2400 L-600 -2400 L1600 2400 L200 2400Z" fill="#ffd27a" opacity={0.28} style={{ mixBlendMode: "screen" }} />
    <Motes x={-900} y={-1500} w={1800} h={3000} n={30} t={t} seed={13} size={7} op={0.7} />
  </g>
);
