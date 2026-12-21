import React from "react";

/**
 * Dare's cast, drawn in SVG: a bright, soft-shaded cartoon style (big heads, big glossy eyes, coloured
 * outlines, gradient shading lit from the upper left). One rig for everyone: a front / three-quarter
 * view with two-bone arms and legs, a head that tilts and turns (the features slide across the face),
 * and looks built from parts (hair, top, pants, shoes, extras).
 *
 * The narrator's "you" carries the glow-up: acne, eye bags, a kitchen-scissors haircut, a hunch and an
 * oversized hand-me-down cardigan on day one, each fading out over the dares.
 *
 * Local coordinates: origin between the feet, y down, about 760 px tall at scale 1.
 */

export const INK = "#2a1b3d";
const LW = 6;

// ------------------------------------------------------------------------------------------- colour
const hex = (h: string) => {
  const v = parseInt(h.slice(1), 16);
  return [(v >> 16) & 255, (v >> 8) & 255, v & 255];
};
const toHex = (c: number[]) => "#" + c.map((x) => Math.max(0, Math.min(255, Math.round(x))).toString(16).padStart(2, "0")).join("");
export const mix = (a: string, b: string, k: number) => {
  const A = hex(a);
  const B = hex(b);
  return toHex(A.map((x, i) => x + (B[i] - x) * k));
};
export const lighten = (c: string, k: number) => mix(c, "#ffffff", k);
export const darken = (c: string, k: number) => mix(c, "#2a1b3d", k);

/** a gradient per colour, lit from the upper left (defined inside each character; duplicates are harmless) */
const gid = (c: string) => `lg${c.slice(1)}`;
const Grad: React.FC<{ c: string }> = ({ c }) => (
  <linearGradient id={gid(c)} x1="0.1" y1="0" x2="0.75" y2="1">
    <stop offset="0" stopColor={lighten(c, 0.16)} />
    <stop offset="0.55" stopColor={c} />
    <stop offset="1" stopColor={darken(c, 0.2)} />
  </linearGradient>
);
const G = (c: string) => `url(#${gid(c)})`;

// -------------------------------------------------------------------------------------------- types
export type Hair = "mop" | "swoop" | "choppy" | "fresh" | "puffs" | "beanie" | "milo" | "net" | "cap" | "spiky" | "bob" | "ponytail" | "short" | "long" | "buzz";
export type Top = "cardigan" | "bomber" | "overalls" | "hoodie" | "raincoat" | "apron" | "letterman" | "tee" | "cape";
export type Look = {
  skin: string;
  hair: Hair;
  hairColor: string;
  top: Top;
  topColor: string;
  top2?: string;
  pants: string;
  shoes: string;
  eyes?: string;
  hood?: boolean;
  glasses?: boolean;
  freckles?: number;
  acne?: number;
  bags?: number;
  /** 0 hunched .. 1 standing tall */
  posture?: number;
  boots?: boolean;
  /** a mole on one cheek: +1 or -1 (the face's own right or left) */
  mole?: number;
  /** 0 soft .. 1 a sharp jawline */
  jaw?: number;
  /** a green face mask, 0..1 */
  mask?: number;
  /** a stain on the top */
  stain?: boolean;
  /** sunglasses: 1 on the eyes, 0.5 pulled down the nose */
  shades?: number;
  scale?: number;
};
export type EyeShape = "open" | "half" | "closed" | "happy" | "wide" | "sad" | "down" | "side";
export type Brow = "flat" | "up" | "down" | "worry" | "angry" | "raise";
export type Mouth = "tongue" | "chatter" | "smile" | "grin" | "flat" | "frown" | "o" | "open" | "smirk" | "wavy" | "sing" | "tiny" | "teeth";
export type Face = { wink?: number; eyes?: EyeShape; look?: [number, number]; blink?: number; brows?: Brow; mouth?: Mouth; talk?: number; blush?: number; sweat?: number; tears?: number };
export type Limb = { a: number; b: number };
export type Pose = {
  armR?: Limb;
  armL?: Limb;
  legR?: Limb;
  legL?: Limb;
  headTilt?: number;
  headTurn?: number;
  headNod?: number;
  bob?: number;
  lean?: number;
  sit?: boolean;
  /** raise a foot (px): a step in the three-quarter view */
  liftR?: number;
  liftL?: number;
};
export type Held = "none" | "tray" | "phone" | "note" | "mic" | "sketchbook" | "sandwich" | "bottle" | "soda" | "pen" | "clippers" | "towel" | "scissors";

export type CharProps = {
  look: Look;
  pose?: Pose;
  face?: Face;
  x?: number;
  y?: number;
  s?: number;
  flip?: boolean;
  holdR?: Held;
  holdL?: Held;
  shadow?: boolean;
  opacity?: number;
  /** wrap in a highlight (the reveal): a glow ring and full colour */
  glow?: number;
  /** hide the arms (under a barber's cape) */
  noArms?: boolean;
};

// --------------------------------------------------------------------------------------- geometry
const D = Math.PI / 180;
const HIP_Y = -250;
const SH_Y = -455;
const HEAD_Y = -608;
const HR = 118;
const UA = 118;
const FA = 110;
const TH = 122;
const SHIN = 122;

const limb = (x0: number, y0: number, l1: number, l2: number, side: number, L: Limb) => {
  const a = L.a * D;
  const b = (L.a + L.b) * D;
  const x1 = x0 + Math.sin(a) * l1 * side;
  const y1 = y0 + Math.cos(a) * l1;
  const x2 = x1 + Math.sin(b) * l2 * side;
  const y2 = y1 + Math.cos(b) * l2;
  return { x1, y1, x2, y2, ang: b };
};

/** a thick rounded stroke with an outline (sleeves, legs) */
const Bone: React.FC<{ d: string; w: number; c: string; hi?: boolean }> = ({ d, w, c, hi = true }) => (
  <>
    <path d={d} stroke={INK} strokeWidth={w + LW * 2} strokeLinecap="round" strokeLinejoin="round" fill="none" />
    <path d={d} stroke={c} strokeWidth={w} strokeLinecap="round" strokeLinejoin="round" fill="none" />
    {hi ? <path d={d} stroke={lighten(c, 0.25)} strokeWidth={w * 0.22} strokeLinecap="round" strokeLinejoin="round" fill="none" transform={`translate(${-w * 0.22},${-w * 0.1})`} opacity={0.55} /> : null}
  </>
);

// --------------------------------------------------------------------------------------------- hair
const HairBack: React.FC<{ look: Look }> = ({ look }) => {
  const c = look.hairColor;
  switch (look.hair) {
    case "puffs":
      return (
        <>
          {[-1, 1].map((s) => (
            <g key={s}>
              <circle cx={s * 112} cy={-112} r={62} fill={G(c)} stroke={INK} strokeWidth={LW} />
              {[0, 1, 2, 3, 4].map((k) => (
                <path key={k} d={`M${s * 112 + Math.cos(k * 1.3) * 34} ${-112 + Math.sin(k * 1.3) * 34} q8 -8 14 2`} stroke={darken(c, 0.35)} strokeWidth={4} fill="none" strokeLinecap="round" />
              ))}
            </g>
          ))}
        </>
      );
    case "long":
    case "bob":
      return <path d={`M-128 -20 Q-140 ${look.hair === "long" ? 150 : 70} -100 ${look.hair === "long" ? 170 : 90} L100 ${look.hair === "long" ? 170 : 90} Q140 ${look.hair === "long" ? 150 : 70} 128 -20 Z`} fill={G(c)} stroke={INK} strokeWidth={LW} />;
    case "ponytail":
      return <path d="M60 -100 Q190 -60 150 80 Q140 20 90 -40 Z" fill={G(c)} stroke={INK} strokeWidth={LW} />;
    case "net":
      return (
        <>
          <circle cx={0} cy={-128} r={58} fill={G(c)} stroke={INK} strokeWidth={LW} />
          <circle cx={0} cy={-128} r={58} fill="url(#dare-net)" opacity={0.7} />
        </>
      );
    case "milo":
      return look.hood ? <ellipse cx={0} cy={-6} rx={150} ry={152} fill={G(look.topColor)} stroke={INK} strokeWidth={LW} /> : null;
    default:
      return null;
  }
};

const HairFront: React.FC<{ look: Look; turn: number }> = ({ look, turn }) => {
  const c = look.hairColor;
  const sh = turn * 16;
  const dk = darken(c, 0.3);
  switch (look.hair) {
    case "choppy":
      // the kitchen-scissors cut: a lumpy dome, jagged uneven bangs with a chunk missing, a cowlick
      return (
        <g transform={`translate(${sh},0)`}>
          <path
            d="M-122 -8 Q-132 -110 -40 -128 Q40 -146 112 -98 Q134 -60 124 -6 L112 -34 L100 -2 L84 -46 L66 -40 L52 -70 L30 -58 L14 -76 L-6 -40 L-20 -64 L-34 -30 L-50 -62 L-70 -44 L-84 -60 L-100 -22 L-110 -48 Z"
            fill={G(c)}
            stroke={INK}
            strokeWidth={LW}
            strokeLinejoin="round"
          />
          <path d="M-10 -132 q-16 -40 8 -54 q-2 26 18 30 q-8 10 -26 24" fill={G(c)} stroke={INK} strokeWidth={LW} strokeLinejoin="round" />
          <path d="M40 -126 q22 -22 44 -6" stroke={dk} strokeWidth={5} fill="none" strokeLinecap="round" />
          <path d="M-70 -118 q-18 18 -24 40" stroke={dk} strokeWidth={5} fill="none" strokeLinecap="round" />
        </g>
      );
    case "fresh":
      // a fresh taper: short sides, a curly textured top, a clean line-up
      return (
        <g transform={`translate(${sh},0)`}>
          <path d="M-118 -20 Q-122 -86 -88 -110 L88 -110 Q122 -86 118 -20 Q110 -60 92 -70 L-92 -70 Q-110 -60 -118 -20 Z" fill={darken(c, 0.05)} opacity={0.85} stroke={INK} strokeWidth={4} />
          {Array.from({ length: 15 }, (_, k) => {
            const x = -88 + (k % 8) * 25 + (k >= 8 ? 12 : 0);
            const y = k >= 8 ? -150 : -118;
            return <circle key={k} cx={x} cy={y} r={k >= 8 ? 24 : 26} fill={G(c)} stroke={INK} strokeWidth={LW} />;
          })}
          {Array.from({ length: 15 }, (_, k) => {
            const x = -88 + (k % 8) * 25 + (k >= 8 ? 12 : 0);
            const y = k >= 8 ? -150 : -118;
            return <path key={k} d={`M${x - 10} ${y - 4} q8 -10 18 -2`} stroke={lighten(c, 0.3)} strokeWidth={4} fill="none" strokeLinecap="round" />;
          })}
          <path d="M-96 -92 L96 -92" stroke={c} strokeWidth={14} strokeLinecap="round" />
        </g>
      );
    case "puffs":
      return (
        <path d={`M${-118 + sh} -18 Q${-120 + sh} -122 ${sh} -130 Q${120 + sh} -122 ${118 + sh} -18 Q${100 + sh} -84 ${30 + sh} -94 Q${sh} -70 ${-40 + sh} -94 Q${-100 + sh} -84 ${-118 + sh} -18 Z`} fill={G(c)} stroke={INK} strokeWidth={LW} strokeLinejoin="round" />
      );
    case "beanie":
      return (
        <g transform={`translate(${sh},0)`}>
          <path d="M-120 -10 Q-126 -60 -110 -70 L110 -70 Q126 -60 120 -10 Q110 -50 0 -54 Q-110 -50 -120 -10Z" fill={G(c)} stroke={INK} strokeWidth={LW} />
          <path d="M-118 -66 Q-120 -170 0 -176 Q120 -170 118 -66 Z" fill={G(look.top2 ?? "#ff7a2f")} stroke={INK} strokeWidth={LW} />
          <rect x={-126} y={-92} width={252} height={40} rx={18} fill={G(darken(look.top2 ?? "#ff7a2f", 0.08))} stroke={INK} strokeWidth={LW} />
          {Array.from({ length: 11 }, (_, k) => (
            <path key={k} d={`M${-104 + k * 21} -88 v32`} stroke={darken(look.top2 ?? "#ff7a2f", 0.3)} strokeWidth={3} />
          ))}
          <circle cx={0} cy={-182} r={20} fill={G(lighten(look.top2 ?? "#ff7a2f", 0.2))} stroke={INK} strokeWidth={LW} />
        </g>
      );
    case "milo":
      return (
        <g transform={`translate(${sh},0)`}>
          <path d="M-116 -26 Q-126 -116 -30 -132 Q70 -144 116 -84 Q126 -50 118 -22 Q104 -64 70 -74 Q60 -50 34 -64 Q20 -40 -6 -66 Q-30 -44 -50 -70 Q-80 -64 -116 -26Z" fill={G(c)} stroke={INK} strokeWidth={LW} strokeLinejoin="round" />
          {look.hood ? <path d="M-150 10 Q-154 -150 0 -160 Q154 -150 150 10 Q132 -110 0 -124 Q-132 -110 -150 10Z" fill={G(look.topColor)} stroke={INK} strokeWidth={LW} /> : null}
        </g>
      );
    case "net":
      return <path d={`M${-118 + sh} -24 Q${-110 + sh} -128 ${sh} -130 Q${110 + sh} -128 ${118 + sh} -24 Q${80 + sh} -90 ${sh} -88 Q${-80 + sh} -90 ${-118 + sh} -24Z`} fill={G(c)} stroke={INK} strokeWidth={LW} />;
    case "cap":
      return (
        <g transform={`translate(${sh},0)`}>
          <path d="M-120 -40 Q-122 -150 0 -150 Q122 -150 120 -40 Q60 -70 0 -70 Q-60 -70 -120 -40Z" fill={G(look.top2 ?? "#d6312b")} stroke={INK} strokeWidth={LW} />
          <path d="M60 -128 Q140 -150 170 -110 Q130 -100 96 -96Z" fill={G(darken(look.top2 ?? "#d6312b", 0.15))} stroke={INK} strokeWidth={LW} />
          <path d="M-118 -40 Q-100 -20 -90 -40" stroke={INK} strokeWidth={LW} fill={c} />
        </g>
      );
    case "spiky":
      return <path d={`M${-118 + sh} -20 L${-120 + sh} -100 L${-80 + sh} -120 L${-70 + sh} -170 L${-30 + sh} -130 L${0 + sh} -180 L${30 + sh} -130 L${70 + sh} -170 L${80 + sh} -120 L${120 + sh} -100 L${118 + sh} -20 Q${80 + sh} -80 ${sh} -80 Q${-80 + sh} -80 ${-118 + sh} -20Z`} fill={G(c)} stroke={INK} strokeWidth={LW} strokeLinejoin="round" />;
    case "mop":
      // a heavy shaggy mop: bangs down over the brows, tufts sticking out
      return (
        <g transform={`translate(${sh},0)`}>
          <path
            d="M-132 30 Q-150 -120 -40 -140 Q60 -160 126 -96 Q150 -40 132 34 L118 -10 L104 22 L92 -28 L74 -6 L60 -44 L40 -16 L22 -50 L2 -14 L-16 -48 L-36 -12 L-54 -44 L-74 -8 L-90 -36 L-108 6 L-118 -26Z"
            fill={G(c)}
            stroke={INK}
            strokeWidth={LW}
            strokeLinejoin="round"
          />
          <path d="M-20 -146 q20 -40 50 -30 q-26 6 -30 34" fill={G(c)} stroke={INK} strokeWidth={LW} strokeLinejoin="round" />
          <path d="M-60 -120 q30 -16 60 -6 M30 -128 q30 0 50 16" stroke={lighten(c, 0.25)} strokeWidth={6} fill="none" strokeLinecap="round" opacity={0.7} />
        </g>
      );
    case "swoop":
      // a big glossy swoop: volume up and over to one side
      return (
        <g transform={`translate(${sh},0)`}>
          <path d="M-120 -10 Q-128 -110 -60 -140 Q20 -200 130 -150 Q170 -120 150 -80 Q120 -110 60 -100 Q90 -70 120 -30 Q60 -66 -10 -70 Q-70 -70 -100 -40 Q-112 -30 -120 -10Z" fill={G(c)} stroke={INK} strokeWidth={LW} strokeLinejoin="round" />
          <path d="M-60 -126 Q20 -170 110 -146" stroke={lighten(c, 0.5)} strokeWidth={12} fill="none" strokeLinecap="round" opacity={0.8} />
          <path d="M-30 -100 Q30 -130 90 -118" stroke={lighten(c, 0.3)} strokeWidth={7} fill="none" strokeLinecap="round" opacity={0.7} />
          <path d="M-120 -10 Q-126 20 -118 40 M120 -30 Q128 0 120 30" stroke={INK} strokeWidth={LW} fill={G(darken(c, 0.1))} />
        </g>
      );
    case "buzz":
      return <path d={`M${-118 + sh} -30 Q${-118 + sh} -126 ${sh} -128 Q${118 + sh} -126 ${118 + sh} -30 Q${60 + sh} -96 ${sh} -96 Q${-60 + sh} -96 ${-118 + sh} -30Z`} fill={G(c)} opacity={0.92} stroke={INK} strokeWidth={4} />;
    case "bob":
    case "long":
    case "ponytail":
    case "short":
    default:
      return (
        <path d={`M${-122 + sh} 10 Q${-132 + sh} -128 ${sh} -134 Q${132 + sh} -128 ${122 + sh} 10 Q${110 + sh} -60 ${70 + sh} -76 Q${20 + sh} -54 ${-40 + sh} -84 Q${-100 + sh} -70 ${-122 + sh} 10Z`} fill={G(c)} stroke={INK} strokeWidth={LW} strokeLinejoin="round" />
      );
  }
};

// ---------------------------------------------------------------------------------------------- face
const ACNE: [number, number, number][] = [
  [-62, 34, 7],
  [-80, 50, 5],
  [-50, 58, 6],
  [70, 40, 7],
  [56, 60, 5],
  [86, 30, 5],
  [-20, -64, 6],
  [18, -70, 5],
  [40, -56, 6],
  [10, 98, 6],
  [-14, 104, 5],
  [-92, 14, 5],
];

const Eye: React.FC<{ x: number; y: number; side: number; f: Face; look: Look; iris: string; turn: number }> = ({ x, y, side, f, look, iris, turn }) => {
  const kind = f.eyes ?? "open";
  const [lx, ly] = f.look ?? [turn * 0.6, 0];
  const blink = Math.max(f.blink ?? 0, kind === "half" ? 0.45 : kind === "down" ? 0.5 : kind === "sad" ? 0.3 : 0);
  const skin = look.skin;
  const rx = 27;
  const ry = kind === "wide" ? 34 : 31;
  if (kind === "closed" || blink > 0.92 || (f.wink !== undefined && f.wink === side)) {
    return <path d={`M${x - 26} ${y + 4} Q${x} ${y + 18} ${x + 26} ${y + 4}`} stroke={INK} strokeWidth={7} fill="none" strokeLinecap="round" />;
  }
  if (kind === "happy") {
    return <path d={`M${x - 26} ${y + 10} Q${x} ${y - 20} ${x + 26} ${y + 10}`} stroke={INK} strokeWidth={8} fill="none" strokeLinecap="round" />;
  }
  const ir = kind === "wide" ? 14 : 18;
  const px = x + lx * 9;
  const py = y + ly * 9 + (kind === "down" ? 7 : 0);
  const lid = y - ry + blink * ry * 2;
  const id = `clip-eye-${Math.round(x)}-${Math.round(y)}`;
  return (
    <g>
      <defs>
        <clipPath id={id}>
          <ellipse cx={x} cy={y} rx={rx} ry={ry} />
        </clipPath>
      </defs>
      <ellipse cx={x} cy={y} rx={rx} ry={ry} fill="#fffdf9" />
      <g clipPath={`url(#${id})`}>
        <ellipse cx={x} cy={y - ry * 0.85} rx={rx * 1.2} ry={ry * 0.5} fill="#dcd3ea" opacity={0.6} />
        <circle cx={px} cy={py} r={ir} fill={iris} />
        <circle cx={px} cy={py} r={ir} fill="none" stroke={darken(iris, 0.45)} strokeWidth={3} />
        <circle cx={px} cy={py + ir * 0.35} r={ir * 0.6} fill={lighten(iris, 0.25)} opacity={0.45} />
        <circle cx={px} cy={py} r={ir * 0.5} fill={INK} />
        <circle cx={px - ir * 0.38} cy={py - ir * 0.42} r={ir * 0.32} fill="#ffffff" />
        <circle cx={px + ir * 0.35} cy={py + ir * 0.35} r={ir * 0.14} fill="#ffffff" />
        {blink > 0 ? <rect x={x - rx - 4} y={y - ry - 4} width={rx * 2 + 8} height={lid - (y - ry) + 4} fill={darken(skin, 0.06)} /> : null}
      </g>
      <ellipse cx={x} cy={y} rx={rx} ry={ry} fill="none" stroke={INK} strokeWidth={3.5} />
      {/* the lash line on the lid, with a flick */}
      <path d={`M${x - rx - 2} ${lid + (blink > 0 ? 0 : ry * 0.45)} Q${x} ${lid - (blink > 0 ? 0 : 6)} ${x + rx + 2} ${lid + (blink > 0 ? 0 : ry * 0.45)}`} stroke={INK} strokeWidth={7} fill="none" strokeLinecap="round" />
      <path d={`M${x + side * (rx - 2)} ${lid + (blink > 0 ? 0 : ry * 0.3)} l${side * 9} -7`} stroke={INK} strokeWidth={5} strokeLinecap="round" />
    </g>
  );
};

const Brows: React.FC<{ kind: Brow; c: string; x: number; y: number }> = ({ kind, c, x, y }) => {
  const shape = (side: number): string => {
    const bx = x + side * 46;
    const inn = bx - side * 22;
    const out = bx + side * 24;
    switch (kind) {
      case "up":
        return `M${inn} ${y - 12} Q${bx} ${y - 30} ${out} ${y - 16}`;
      case "down":
      case "angry":
        return `M${inn} ${y + 6} Q${bx} ${y - 8} ${out} ${y - 14}`;
      case "worry":
        return `M${inn} ${y - 16} Q${bx} ${y - 12} ${out} ${y - 2}`;
      case "raise":
        return side > 0 ? `M${inn} ${y - 16} Q${bx} ${y - 34} ${out} ${y - 20}` : `M${inn} ${y - 4} Q${bx} ${y - 10} ${out} ${y - 6}`;
      default:
        return `M${inn} ${y - 6} Q${bx} ${y - 16} ${out} ${y - 8}`;
    }
  };
  return (
    <>
      {[-1, 1].map((s) => (
        <path key={s} d={shape(s)} stroke={darken(c, 0.15)} strokeWidth={11} fill="none" strokeLinecap="round" />
      ))}
    </>
  );
};

const MouthShape: React.FC<{ kind: Mouth; talk: number; x: number; y: number }> = ({ kind, talk, x, y }) => {
  const open = (w: number, h: number, teeth = false) => (
    <g>
      <path d={`M${x - w} ${y} Q${x} ${y + h * 2} ${x + w} ${y} Q${x} ${y + h * 0.4} ${x - w} ${y}Z`} fill="#6b1f3a" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
      <path d={`M${x - w * 0.5} ${y + h * 1.0} Q${x} ${y + h * 0.6} ${x + w * 0.5} ${y + h * 1.0} Q${x} ${y + h * 1.5} ${x - w * 0.5} ${y + h * 1.0}Z`} fill="#ff7a8f" opacity={h > 6 ? 1 : 0} />
      {teeth ? <path d={`M${x - w * 0.8} ${y + 3} Q${x} ${y + h * 0.7} ${x + w * 0.8} ${y + 3} L${x + w * 0.7} ${y + 1} Q${x} ${y + 4} ${x - w * 0.7} ${y + 1}Z`} fill="#ffffff" /> : null}
    </g>
  );
  if (talk > 0.05 && (kind === "smile" || kind === "flat" || kind === "smirk" || kind === "grin" || kind === "frown" || kind === "wavy" || kind === "tiny")) return open(22, 6 + 14 * talk, kind !== "frown");
  switch (kind) {
    case "smile":
      return <path d={`M${x - 26} ${y - 4} Q${x} ${y + 20} ${x + 26} ${y - 4}`} stroke={INK} strokeWidth={7} fill="none" strokeLinecap="round" />;
    case "grin":
      return open(32, 18, true);
    case "teeth":
      return (
        <g>
          <rect x={x - 30} y={y - 10} width={60} height={22} rx={10} fill="#ffffff" stroke={INK} strokeWidth={5} />
          <path d={`M${x - 10} ${y - 10} v22 M${x + 10} ${y - 10} v22`} stroke="#d9d0e4" strokeWidth={3} />
        </g>
      );
    case "frown":
      return <path d={`M${x - 22} ${y + 10} Q${x} ${y - 8} ${x + 22} ${y + 10}`} stroke={INK} strokeWidth={7} fill="none" strokeLinecap="round" />;
    case "o":
      return <ellipse cx={x} cy={y + 6} rx={12} ry={16} fill="#6b1f3a" stroke={INK} strokeWidth={5} />;
    case "open":
      return open(28, 16, true);
    case "sing":
      return (
        <g>
          <ellipse cx={x} cy={y + 8} rx={22} ry={26} fill="#6b1f3a" stroke={INK} strokeWidth={5} />
          <ellipse cx={x} cy={y + 20} rx={12} ry={9} fill="#ff7a8f" />
        </g>
      );
    case "smirk":
      return <path d={`M${x - 20} ${y + 2} Q${x + 4} ${y + 12} ${x + 24} ${y - 8}`} stroke={INK} strokeWidth={7} fill="none" strokeLinecap="round" />;
    case "wavy":
      return <path d={`M${x - 24} ${y + 4} q8 -8 16 0 q8 8 16 0 q8 -8 16 0`} stroke={INK} strokeWidth={6} fill="none" strokeLinecap="round" />;
    case "tongue":
      return (
        <g>
          <path d={`M${x - 24} ${y} Q${x} ${y + 26} ${x + 24} ${y}Z`} fill="#6b1f3a" stroke={INK} strokeWidth={5} strokeLinejoin="round" />
          <path d={`M${x - 14} ${y + 6} Q${x - 16} ${y + 40} ${x} ${y + 40} Q${x + 16} ${y + 40} ${x + 14} ${y + 6}Z`} fill="#ff7a8f" stroke={INK} strokeWidth={4} />
          <path d={`M${x} ${y + 12} v18`} stroke="#d84f6a" strokeWidth={3} />
        </g>
      );
    case "chatter":
      return (
        <g>
          <rect x={x - 30} y={y - 6} width={60} height={20} rx={8} fill="#ffffff" stroke={INK} strokeWidth={5} />
          <path d={`M${x - 30} ${y + 4} h60`} stroke={INK} strokeWidth={3} />
          {[-15, 0, 15].map((dx) => (
            <path key={dx} d={`M${x + dx} ${y - 6} v20`} stroke="#d9d0e4" strokeWidth={2} />
          ))}
        </g>
      );
    case "tiny":
      return <path d={`M${x - 8} ${y + 2} Q${x} ${y + 6} ${x + 8} ${y + 2}`} stroke={INK} strokeWidth={6} fill="none" strokeLinecap="round" />;
    case "flat":
    default:
      return <path d={`M${x - 18} ${y + 4} L${x + 18} ${y + 4}`} stroke={INK} strokeWidth={7} strokeLinecap="round" />;
  }
};

const Head: React.FC<{ look: Look; face: Face; pose: Pose }> = ({ look, face, pose }) => {
  const turn = pose.headTurn ?? 0;
  const fx = turn * 34;
  const skin = look.skin;
  const iris = look.eyes ?? "#6b3e1f";
  const acne = look.acne ?? 0;
  const bags = look.bags ?? 0;
  const eyeY = 8;
  const jw = look.jaw ?? 0;
  return (
    <g>
      <HairBack look={look} />
      {/* ears */}
      {[-1, 1].map((s) => (
        <g key={s} transform={`translate(${s * (HR - 6) - turn * 10},${14})`}>
          <ellipse cx={0} cy={0} rx={22} ry={28} fill={G(skin)} stroke={INK} strokeWidth={LW} />
          <path d={`M${-s * 2} -12 q${s * 10} 10 0 22`} stroke={darken(skin, 0.25)} strokeWidth={4} fill="none" />
        </g>
      ))}
      {/* the face */}
      <path d={`M0 ${-124} C${HR * 0.95} ${-124} ${HR + 4} -60 ${HR} 0 C${HR - 4 + jw * 8} ${70 + jw * 34} ${70 - jw * 6} ${126 + jw * 6} 0 ${128 + jw * 6} C${-70 + jw * 6} ${126 + jw * 6} ${-HR + 4 - jw * 8} ${70 + jw * 34} ${-HR} 0 C${-HR - 4} -60 ${-HR * 0.95} ${-124} 0 ${-124}Z`} fill={G(skin)} stroke={INK} strokeWidth={LW} />
      {jw > 0.3 ? <path d={`M${-HR + 10} 40 Q${-HR + 30} ${100 + jw * 20} ${-40} ${122 + jw * 6} M${HR - 10} 40 Q${HR - 30} ${100 + jw * 20} ${40} ${122 + jw * 6}`} stroke={darken(skin, 0.25)} strokeWidth={5} fill="none" opacity={(jw - 0.3) * 0.9} strokeLinecap="round" />
      : null}
      {/* soft shade on the far side, a rim of light on the near */}
      <path d={`M${HR * 0.55} -100 C${HR} -60 ${HR} 40 ${50} ${112} C${92} 40 ${96} -40 ${HR * 0.55} -100Z`} fill={darken(skin, 0.12)} opacity={0.35} />
      <g transform={`translate(${fx},0)`}>
        {/* cheeks */}
        {[-1, 1].map((s) => (
          <ellipse key={s} cx={s * 66} cy={eyeY + 52} rx={24} ry={14} fill="#ff6f8a" opacity={0.18 + 0.5 * (face.blush ?? 0)} />
        ))}
        {look.mole ? <circle cx={look.mole * 62} cy={eyeY + 70} r={6} fill={darken(skin, 0.55)} /> : null}
        {(look.mask ?? 0) > 0.01 ? (
          <g opacity={look.mask}>
            <path d={`M0 -96 C90 -96 104 -40 102 10 C100 80 60 116 0 118 C-60 116 -100 80 -102 10 C-104 -40 -90 -96 0 -96Z`} fill="#8fe07a" />
            {[-1, 1].map((sd) => (
              <ellipse key={sd} cx={sd * 44} cy={eyeY} rx={34} ry={36} fill={look.skin} />
            ))}
            <ellipse cx={0} cy={eyeY + 78} rx={34} ry={22} fill={look.skin} />
            {[0, 1, 2, 3, 4].map((k) => (
              <circle key={k} cx={-70 + k * 34} cy={-60 + (k % 2) * 16} r={6} fill="#c8f5b8" opacity={0.8} />
            ))}
          </g>
        ) : null}
        {/* freckles */}
        {(look.freckles ?? 0) > 0
          ? [-1, 1].map((s) =>
              [0, 1, 2, 3, 4].map((k) => <circle key={`${s}${k}`} cx={s * (50 + (k % 3) * 13)} cy={eyeY + 40 + Math.floor(k / 3) * 12 + (k % 2) * 4} r={3.2} fill={darken(skin, 0.35)} opacity={look.freckles} />),
            )
          : null}
        {/* acne: red bumps with a sore ring and a shine */}
        {acne > 0.02
          ? ACNE.slice(0, Math.max(2, Math.round(ACNE.length * Math.min(1, acne * 1.3)))).map(([ax, ay, r], k) => (
              <g key={k} opacity={Math.min(1, acne * 1.4)}>
                <circle cx={ax} cy={ay} r={r * 1.3 + 7} fill="#e0546a" opacity={0.3} />
                <circle cx={ax} cy={ay} r={r * 1.3} fill="#d9475f" stroke="#a8324a" strokeWidth={1.5} />
                <circle cx={ax - r * 0.4} cy={ay - r * 0.45} r={r * 0.42} fill="#ffd3d8" />
              </g>
            ))
          : null}
        {/* eye bags: dark crescents and a tired crease */}
        {bags > 0.02
          ? [-1, 1].map((s) => (
              <g key={s} opacity={bags}>
                <path d={`M${s * 44 - 30} ${eyeY + 24} Q${s * 44} ${eyeY + 58} ${s * 44 + 30} ${eyeY + 24} Q${s * 44} ${eyeY + 40} ${s * 44 - 30} ${eyeY + 24}Z`} fill="#6c4a7d" opacity={0.55} />
                <path d={`M${s * 44 - 24} ${eyeY + 44} Q${s * 44} ${eyeY + 58} ${s * 44 + 24} ${eyeY + 42}`} stroke="#5a3a68" strokeWidth={4} fill="none" strokeLinecap="round" opacity={0.7} />
              </g>
            ))
          : null}
        <Eye x={-44} y={eyeY} side={-1} f={face} look={look} iris={iris} turn={turn} />
        <Eye x={44} y={eyeY} side={1} f={face} look={look} iris={iris} turn={turn} />
        {(look.shades ?? 0) > 0 ? (
          <g transform={`translate(0,${(1 - (look.shades ?? 1)) * 44})`}>
            {[-1, 1].map((sd) => (
              <path key={sd} d={`M${sd * 44 - 40} ${eyeY - 26} H${sd * 44 + 40} Q${sd * 44 + 40} ${eyeY + 26} ${sd * 44} ${eyeY + 26} Q${sd * 44 - 40} ${eyeY + 26} ${sd * 44 - 40} ${eyeY - 26}Z`} fill="#1e1e2e" stroke={INK} strokeWidth={6} />
            ))}
            <path d={`M-6 ${eyeY - 20} H6`} stroke={INK} strokeWidth={8} />
            <path d={`M-70 ${eyeY - 14} l24 0 M30 ${eyeY - 14} l20 0`} stroke="#ffffff" strokeWidth={6} strokeLinecap="round" opacity={0.6} />
          </g>
        ) : null}
        {look.glasses ? (
          <g>
            {[-1, 1].map((s) => (
              <rect key={s} x={s * 46 - 38} y={eyeY - 32} width={76} height={62} rx={22} fill="#bfe6ff" fillOpacity={0.16} stroke={INK} strokeWidth={7} />
            ))}
            <path d={`M-8 ${eyeY - 8} Q0 ${eyeY - 16} 8 ${eyeY - 8}`} stroke={INK} strokeWidth={6} fill="none" />
            <path d={`M-70 ${eyeY - 22} l22 0`} stroke="#ffffff" strokeWidth={5} strokeLinecap="round" opacity={0.7} />
          </g>
        ) : null}
        <Brows kind={face.brows ?? "flat"} c={look.hair === "beanie" || look.hair === "cap" ? look.hairColor : look.hairColor} x={0} y={eyeY - 40} />
        {/* nose */}
        <path d={`M${4} ${eyeY + 30} q10 16 -4 22`} stroke={darken(skin, 0.3)} strokeWidth={5} fill="none" strokeLinecap="round" />
        <MouthShape kind={face.mouth ?? "smile"} talk={face.talk ?? 0} x={0} y={eyeY + 76} />
        {(face.sweat ?? 0) > 0 ? <path d={`M${96} ${-60} q14 26 0 34 q-14 -8 0 -34Z`} fill="#8fd8ff" stroke={INK} strokeWidth={4} opacity={face.sweat} /> : null}
        {(face.tears ?? 0) > 0
          ? [-1, 1].map((s) => <path key={s} d={`M${s * 44} ${eyeY + 30} q${s * 4} 30 0 ${46 * (face.tears ?? 0)}`} stroke="#8fd8ff" strokeWidth={9} fill="none" strokeLinecap="round" opacity={0.9} />)
          : null}
      </g>
      <HairFront look={look} turn={turn} />
    </g>
  );
};

// ---------------------------------------------------------------------------------------------- body
const Torso: React.FC<{ look: Look; slump: number }> = ({ look, slump }) => {
  const c = look.topColor;
  const t = look.top;
  const big = t === "cardigan" ? 18 : t === "raincoat" ? 10 : t === "letterman" ? 10 : 0;
  const sw = 92 + big - slump * 8;
  const hw = 60 + big * 0.6;
  const sy = SH_Y + slump * 14;
  const bottom = t === "raincoat" ? HIP_Y + 70 : t === "cardigan" ? HIP_Y + 40 : HIP_Y + 12;
  const body = `M${-sw + 20} ${sy} Q${-sw - 8} ${sy + 4} ${-sw} ${sy + 50} L${-hw - 4} ${bottom} Q0 ${bottom + 10} ${hw + 4} ${bottom} L${sw} ${sy + 50} Q${sw + 8} ${sy + 4} ${sw - 20} ${sy} Z`;
  const under = look.top2 ?? "#f4f1ea";
  return (
    <g>
      {/* neck */}
      <rect x={-26} y={sy - 40} width={52} height={60} rx={20} fill={G(darken(look.skin, 0.08))} stroke={INK} strokeWidth={LW} />
      {t === "hoodie" ? <path d={`M${-80} ${sy + 6} Q0 ${sy - 40} 80 ${sy + 6} Q0 ${sy + 40} -80 ${sy + 6}Z`} fill={G(darken(c, 0.08))} stroke={INK} strokeWidth={LW} /> : null}
      <path d={body} fill={G(c)} stroke={INK} strokeWidth={LW} strokeLinejoin="round" />
      {t === "cardigan" ? (
        <g>
          <path d={`M-30 ${sy + 2} L0 ${sy + 70} L30 ${sy + 2} Z`} fill={G("#9aa3b5")} stroke={INK} strokeWidth={5} />
          <path d={`M0 ${sy + 70} L0 ${bottom + 4}`} stroke={INK} strokeWidth={5} />
          {[0, 1, 2].map((k) => (
            <circle key={k} cx={12} cy={sy + 100 + k * 52} r={7} fill={G("#6e4a2c")} stroke={INK} strokeWidth={3} />
          ))}
          <rect x={-hw + 6} y={bottom - 78} width={48} height={40} rx={8} fill="none" stroke={darken(c, 0.3)} strokeWidth={4} />
          {/* pilled wool: little fuzz */}
          {Array.from({ length: 14 }, (_, k) => (
            <circle key={k} cx={-sw + 30 + ((k * 37) % (2 * sw - 60))} cy={sy + 60 + ((k * 53) % 160)} r={3} fill={lighten(c, 0.3)} opacity={0.6} />
          ))}
          <path d={`M-40 ${sy + 120} l10 8 M44 ${sy + 150} l-8 10`} stroke={darken(c, 0.35)} strokeWidth={4} strokeLinecap="round" />
        </g>
      ) : null}
      {t === "bomber" ? (
        <g>
          <path d={`M-34 ${sy + 2} Q0 ${sy + 46} 34 ${sy + 2}`} fill={G(under)} stroke={INK} strokeWidth={5} />
          <path d={`M0 ${sy + 30} L0 ${bottom - 18}`} stroke={darken(c, 0.4)} strokeWidth={5} />
          <rect x={-hw - 2} y={bottom - 22} width={2 * hw + 4} height={24} rx={10} fill={G(look.top2 ?? "#ff6b6b")} stroke={INK} strokeWidth={5} />
          <path d={`M${-hw} ${bottom - 12} L${hw} ${bottom - 12}`} stroke="#ffffff" strokeWidth={3} opacity={0.8} />
          <path d={`M-40 ${sy + 4} Q0 ${sy + 24} 40 ${sy + 4}`} stroke={look.top2 ?? "#ff6b6b"} strokeWidth={12} fill="none" strokeLinecap="round" />
          <path d={`M${-sw + 30} ${sy + 80} l30 0`} stroke={lighten(c, 0.4)} strokeWidth={5} strokeLinecap="round" opacity={0.7} />
        </g>
      ) : null}
      {t === "overalls" ? (
        <g>
          <path d={`M-52 ${sy + 90} L52 ${sy + 90} L${hw} ${bottom} L${-hw} ${bottom}Z`} fill={G(look.top2 ?? "#7a4bd6")} stroke={INK} strokeWidth={LW} />
          <path d={`M-48 ${sy + 92} L-60 ${sy + 4} M48 ${sy + 92} L60 ${sy + 4}`} stroke={look.top2 ?? "#7a4bd6"} strokeWidth={16} strokeLinecap="round" />
          {[-1, 1].map((s) => (
            <circle key={s} cx={s * 44} cy={sy + 100} r={9} fill="#ffd166" stroke={INK} strokeWidth={4} />
          ))}
          <rect x={-26} y={sy + 120} width={52} height={36} rx={8} fill="none" stroke={darken(look.top2 ?? "#7a4bd6", 0.35)} strokeWidth={4} />
        </g>
      ) : null}
      {look.stain ? <path d={`M18 ${sy + 120} q22 -18 40 4 q20 10 4 30 q-22 18 -40 2 q-18 -14 -4 -36Z`} fill={darken(c, 0.22)} opacity={0.75} /> : null}
      {t === "hoodie" ? (
        <g>
          <path d={`M-14 ${sy + 20} l-6 60 M14 ${sy + 20} l6 60`} stroke="#ffffff" strokeWidth={5} strokeLinecap="round" />
          <path d={`M-56 ${bottom - 70} L56 ${bottom - 70} L64 ${bottom - 18} L-64 ${bottom - 18}Z`} fill="none" stroke={darken(c, 0.3)} strokeWidth={5} />
        </g>
      ) : null}
      {t === "raincoat" ? (
        <g>
          <path d={`M0 ${sy + 20} L0 ${bottom}`} stroke={darken(c, 0.35)} strokeWidth={5} />
          {[0, 1, 2, 3].map((k) => (
            <rect key={k} x={-14} y={sy + 50 + k * 56} width={28} height={9} rx={4} fill={G("#e9e2d0")} stroke={INK} strokeWidth={3} />
          ))}
          <path d={`M${-hw + 4} ${bottom - 60} l44 0 M${hw - 48} ${bottom - 60} l44 0`} stroke={darken(c, 0.35)} strokeWidth={5} strokeLinecap="round" />
          <path d={`M${-sw + 26} ${sy + 40} q20 50 8 120`} stroke={lighten(c, 0.5)} strokeWidth={8} fill="none" strokeLinecap="round" opacity={0.6} />
        </g>
      ) : null}
      {t === "apron" ? <path d={`M-58 ${sy + 70} L58 ${sy + 70} L${hw + 6} ${bottom + 30} L${-hw - 6} ${bottom + 30}Z`} fill={G("#fbfaf6")} stroke={INK} strokeWidth={LW} /> : null}
      {t === "letterman" ? (
        <g>
          <path d={`M-34 ${sy + 2} Q0 ${sy + 40} 34 ${sy + 2}`} fill={G("#f4ecd8")} stroke={INK} strokeWidth={5} />
          <path d={`M-62 ${sy + 70} l18 0 l0 50 l-18 0 z`} fill={G("#f4ecd8")} stroke={INK} strokeWidth={4} />
          {[0, 1, 2].map((k) => (
            <circle key={k} cx={0} cy={sy + 70 + k * 50} r={6} fill="#f4ecd8" stroke={INK} strokeWidth={3} />
          ))}
          <rect x={-hw - 2} y={bottom - 20} width={2 * hw + 4} height={22} rx={8} fill={G("#f4ecd8")} stroke={INK} strokeWidth={4} />
        </g>
      ) : null}
      {t === "cape" ? <path d={`M${-sw} ${sy + 30} Q0 ${sy - 10} ${sw} ${sy + 30} L${sw + 30} ${bottom + 80} L${-sw - 30} ${bottom + 80}Z`} fill={G(c)} stroke={INK} strokeWidth={LW} /> : null}
    </g>
  );
};

const HeldThing: React.FC<{ kind: Held; x: number; y: number; ang: number }> = ({ kind, x, y, ang }) => {
  const r = (ang * 180) / Math.PI;
  switch (kind) {
    case "tray":
      return (
        <g transform={`translate(${x},${y})`}>
          <rect x={-90} y={-14} width={180} height={22} rx={8} fill={G("#7fc8e8")} stroke={INK} strokeWidth={LW} />
          <rect x={-70} y={-48} width={56} height={36} rx={10} fill={G("#f6c445")} stroke={INK} strokeWidth={5} />
          {[0, 1, 2, 3, 4].map((k) => (
            <rect key={k} x={-64 + k * 9} y={-76 + (k % 2) * 6} width={7} height={36} rx={3} fill={G("#ffd35c")} stroke={INK} strokeWidth={3} />
          ))}
          <circle cx={30} cy={-30} r={26} fill={G("#ffffff")} stroke={INK} strokeWidth={5} />
          <circle cx={30} cy={-34} r={14} fill={G("#8bd17c")} />
        </g>
      );
    case "phone":
      return (
        <g transform={`translate(${x},${y}) rotate(${r - 180})`}>
          <rect x={-22} y={-60} width={44} height={84} rx={9} fill={G("#2b2a3a")} stroke={INK} strokeWidth={5} />
          <rect x={-17} y={-54} width={34} height={70} rx={5} fill="#8fd0ff" />
        </g>
      );
    case "note":
      return (
        <g transform={`translate(${x},${y - 30}) rotate(-6)`}>
          <rect x={-40} y={-40} width={80} height={80} fill={G("#ffe45c")} stroke={INK} strokeWidth={4} />
          <path d="M-26 -16 h40 M-26 0 h52 M-26 16 h30" stroke="#7a6a2a" strokeWidth={4} strokeLinecap="round" />
        </g>
      );
    case "mic":
      return (
        <g transform={`translate(${x},${y}) rotate(${r - 180})`}>
          <rect x={-9} y={-10} width={18} height={70} rx={8} fill={G("#3b3b4f")} stroke={INK} strokeWidth={5} />
          <circle cx={0} cy={-26} r={22} fill={G("#c9cbd6")} stroke={INK} strokeWidth={5} />
        </g>
      );
    case "sketchbook":
      return (
        <g transform={`translate(${x},${y - 20}) rotate(-8)`}>
          <rect x={-62} y={-80} width={124} height={150} rx={8} fill={G("#3c7bd9")} stroke={INK} strokeWidth={5} />
          <rect x={-52} y={-70} width={104} height={130} rx={4} fill="#fffaf0" />
          <path d="M-36 -30 q20 -30 40 0 t40 0" stroke="#9aa0b5" strokeWidth={4} fill="none" />
          <path d="M-40 10 h70 M-40 30 h50" stroke="#c7cad6" strokeWidth={4} />
        </g>
      );
    case "sandwich":
      return (
        <g transform={`translate(${x},${y - 14})`}>
          <path d="M-46 10 L46 10 L0 -36Z" fill={G("#f2d29b")} stroke={INK} strokeWidth={5} strokeLinejoin="round" />
          <path d="M-40 6 L40 6" stroke="#7fc26a" strokeWidth={8} />
        </g>
      );
    case "bottle":
      return (
        <g transform={`translate(${x},${y - 40})`}>
          <rect x={-18} y={-50} width={36} height={100} rx={12} fill="#9fe2ff" fillOpacity={0.85} stroke={INK} strokeWidth={5} />
          <rect x={-10} y={-66} width={20} height={18} rx={4} fill={G("#3fb6ff")} stroke={INK} strokeWidth={4} />
          <path d="M-8 -30 v60" stroke="#ffffff" strokeWidth={5} opacity={0.7} strokeLinecap="round" />
        </g>
      );
    case "soda":
      return (
        <g transform={`translate(${x},${y - 36})`}>
          <rect x={-20} y={-44} width={40} height={88} rx={10} fill={G("#ff4f5e")} stroke={INK} strokeWidth={5} />
          <path d="M-14 -10 q14 -14 28 0" stroke="#ffffff" strokeWidth={5} fill="none" />
        </g>
      );
    case "pen":
      return <path d={`M${x} ${y} l30 -60`} stroke="#3c7bd9" strokeWidth={10} strokeLinecap="round" />;
    case "clippers":
      return (
        <g transform={`translate(${x},${y}) rotate(${r - 180})`}>
          <rect x={-16} y={-60} width={32} height={80} rx={12} fill={G("#3b3b4f")} stroke={INK} strokeWidth={5} />
          <rect x={-18} y={-72} width={36} height={16} rx={3} fill={G("#c9cbd6")} stroke={INK} strokeWidth={4} />
        </g>
      );
    case "scissors":
      return (
        <g transform={`translate(${x},${y}) rotate(${r - 160})`}>
          <path d="M-6 -10 L-14 -96 L2 -14Z M6 -10 L24 -92 L-2 -14Z" fill={G("#dfe3ee")} stroke={INK} strokeWidth={4} strokeLinejoin="round" />
          <circle cx={-12} cy={10} r={14} fill="none" stroke="#ff5d8f" strokeWidth={9} />
          <circle cx={14} cy={10} r={14} fill="none" stroke="#ff5d8f" strokeWidth={9} />
        </g>
      );
    case "towel":
      return <path d={`M${x - 40} ${y - 20} q40 -20 80 0 l-10 60 q-30 10 -60 0Z`} fill={G("#7fd6c2")} stroke={INK} strokeWidth={5} />;
    default:
      return null;
  }
};

// -------------------------------------------------------------------------------------------- the rig
export const Char: React.FC<CharProps> = ({ look, pose = {}, face = {}, x = 0, y = 0, s = 1, flip = false, holdR = "none", holdL = "none", shadow = true, opacity = 1, glow = 0, noArms = false }) => {
  const slump = 1 - (look.posture ?? 1);
  const bob = pose.bob ?? 0;
  const sc = (look.scale ?? 1) * s;
  const big = look.top === "cardigan" ? 18 : 0;
  const shX = 92 + big - slump * 8;
  const shY = SH_Y + slump * 14;
  const armR = limb(-shX + 16, shY + 22, UA, FA, -1, pose.armR ?? { a: 8, b: 6 });
  const armL = limb(shX - 16, shY + 22, UA, FA, 1, pose.armL ?? { a: 8, b: 6 });
  const sit = pose.sit ?? false;
  const legR = limb(-34, HIP_Y, sit ? 56 : TH, (sit ? 190 : SHIN) - (pose.liftR ?? 0), -1, pose.legR ?? { a: 2, b: -2 });
  const legL = limb(34, HIP_Y, sit ? 56 : TH, (sit ? 190 : SHIN) - (pose.liftL ?? 0), 1, pose.legL ?? { a: 2, b: -2 });
  const sleeve = look.top === "overalls" || look.top === "apron" ? look.top2 && look.top === "apron" ? look.top2 : look.top === "overalls" ? "#ffd166" : look.topColor : look.top === "letterman" ? "#f4ecd8" : look.topColor;
  const sleeveW = look.top === "cardigan" ? 50 : 42;
  const longSleeve = look.top === "cardigan";
  const headY = HEAD_Y + slump * 26 + (pose.headNod ?? 0);
  const headTilt = (pose.headTilt ?? 0) + slump * 6;
  const legC = look.top === "overalls" ? look.top2 ?? "#7a4bd6" : look.pants;
  const shoe = (L: ReturnType<typeof limb>, side: number) =>
    look.boots ? (
      <g>
        <rect x={L.x2 - 30} y={L.y2 - 54} width={60} height={60} rx={14} fill={G("#ffd23f")} stroke={INK} strokeWidth={LW} />
        <rect x={L.x2 - 34 + side * 6} y={L.y2 - 6} width={68} height={14} rx={7} fill={G("#e0a91c")} stroke={INK} strokeWidth={5} />
      </g>
    ) : (
      <g>
        <path d={`M${L.x2 - 30 + side * 6} ${L.y2 + 6} Q${L.x2 - 34 + side * 6} ${L.y2 - 30} ${L.x2 + side * 6} ${L.y2 - 28} Q${L.x2 + 40 * (side < 0 ? 0.6 : 1) + side * 6} ${L.y2 - 20} ${L.x2 + 34 + side * 6} ${L.y2 + 6}Z`} fill={G(look.shoes)} stroke={INK} strokeWidth={LW} strokeLinejoin="round" />
        <rect x={L.x2 - 34 + side * 6} y={L.y2} width={70} height={13} rx={6} fill="#ffffff" stroke={INK} strokeWidth={4} />
      </g>
    );
  const hand = (L: ReturnType<typeof limb>) =>
    longSleeve ? (
      <g>
        <circle cx={L.x2 + Math.sin(L.ang) * 10} cy={L.y2 + Math.cos(L.ang) * 10} r={16} fill={G(look.skin)} stroke={INK} strokeWidth={5} />
      </g>
    ) : (
      <g>
        <circle cx={L.x2} cy={L.y2} r={22} fill={G(look.skin)} stroke={INK} strokeWidth={5} />
      </g>
    );
  const colors = Array.from(new Set([look.skin, darken(look.skin, 0.08), look.hairColor, look.topColor, look.top2 ?? "#f4f1ea", look.pants, look.shoes, legC, sleeve, "#ffd23f", "#e0a91c", "#7fc8e8", "#f6c445", "#ffd35c", "#ffffff", "#8bd17c", "#2b2a3a", "#ffe45c", "#3b3b4f", "#c9cbd6", "#3c7bd9", "#f2d29b", "#3fb6ff", "#ff4f5e", "#7fd6c2", "#dfe3ee", darken(look.hairColor, 0.1), "#fbfaf6", "#f4ecd8", "#9aa3b5", "#6e4a2c", "#e9e2d0", "#ff7a2f", lighten("#ff7a2f", 0.2), darken("#ff7a2f", 0.08), look.top2 ? darken(look.top2, 0.08) : "#ffffff", look.top2 ? darken(look.top2, 0.15) : "#ffffff", look.top2 ? lighten(look.top2, 0.2) : "#ffffff", "#d6312b", darken("#d6312b", 0.15), "#7a4bd6", "#ff6b6b", darken(look.topColor, 0.08), darken(look.hairColor, 0.05)]));
  return (
    <g transform={`translate(${x},${y}) scale(${flip ? -sc : sc},${sc})`} opacity={opacity}>
      <defs>
        {colors.map((c) => (
          <Grad key={c} c={c} />
        ))}
      </defs>
      {shadow ? <ellipse cx={0} cy={6} rx={150} ry={22} fill="#2a1b3d" opacity={0.18} /> : null}
      {glow > 0 ? <ellipse cx={0} cy={-380} rx={300} ry={460} fill="url(#dare-glow)" opacity={glow} /> : null}
      <g transform={`translate(0,${bob})`}>
        {/* legs */}
        {[legR, legL].map((L, i) => (
          <g key={i}>
            <Bone d={`M${i ? 34 : -34} ${HIP_Y} L${L.x1} ${L.y1} L${L.x2} ${L.y2 - 18}`} w={sit ? 60 : 52} c={legC} />
            {sit ? <ellipse cx={L.x1} cy={L.y1} rx={36} ry={30} fill={G(legC)} stroke={INK} strokeWidth={LW} /> : null}
            {shoe(L, i ? 1 : -1)}
          </g>
        ))}
        {/* hips */}
        <path d={`M-62 ${HIP_Y - 30} L62 ${HIP_Y - 30} L64 ${HIP_Y + 18} Q0 ${HIP_Y + 30} -64 ${HIP_Y + 18}Z`} fill={G(legC)} stroke={INK} strokeWidth={LW} />
        <Torso look={look} slump={slump} />
        {/* arms */}
        {(noArms ? [] : [armR, armL]).map((L, i) => {
          const sx = i ? shX - 16 : -shX + 16;
          return (
            <g key={i}>
              <Bone d={`M${sx} ${shY + 22} L${L.x1} ${L.y1} L${L.x2} ${L.y2}`} w={sleeveW} c={sleeve} />
              {look.top === "bomber" ? <circle cx={L.x2 - Math.sin(L.ang) * 4} cy={L.y2 - Math.cos(L.ang) * 4} r={24} fill={G(look.top2 ?? "#ff6b6b")} stroke={INK} strokeWidth={4} /> : null}
              {hand(L)}
              <HeldThing kind={i ? holdL : holdR} x={L.x2} y={L.y2} ang={L.ang} />
            </g>
          );
        })}
        {/* head */}
        <g transform={`translate(0,${headY}) rotate(${headTilt})`}>
          <Head look={look} face={face} pose={pose} />
        </g>
      </g>
    </g>
  );
};

/** Shared defs every scene includes once (hairnet pattern, the reveal's glow). */
export const ToonDefs: React.FC = () => (
  <defs>
    <pattern id="dare-net" width="12" height="12" patternUnits="userSpaceOnUse">
      <path d="M0 0 L12 12 M12 0 L0 12" stroke="#ffffff" strokeWidth={1.5} />
    </pattern>
    <radialGradient id="dare-glow">
      <stop offset="0" stopColor="#fff3a0" stopOpacity={0.9} />
      <stop offset="0.6" stopColor="#ffd23f" stopOpacity={0.35} />
      <stop offset="1" stopColor="#ffd23f" stopOpacity={0} />
    </radialGradient>
  </defs>
);

// ------------------------------------------------------------------------------------------- poses
export const POSES = {
  stand: { armR: { a: 8, b: 6 }, armL: { a: 8, b: 6 } } as Pose,
  hunch: { armR: { a: 2, b: -18 }, armL: { a: 2, b: -18 }, headNod: 12 } as Pose,
  tray: { armR: { a: 12, b: -96 }, armL: { a: 12, b: -96 } } as Pose,
  phone: { armR: { a: 16, b: -128 }, armL: { a: 8, b: 6 } } as Pose,
  wave: { armR: { a: 135, b: 30 }, armL: { a: 8, b: 6 } } as Pose,
  hipsHands: { armR: { a: 34, b: -110 }, armL: { a: 34, b: -110 } } as Pose,
  cheer: { armR: { a: 160, b: -10 }, armL: { a: 160, b: -10 } } as Pose,
  mic: { armR: { a: 22, b: -150 }, armL: { a: 50, b: 40 } } as Pose,
  shield: { armR: { a: 70, b: 10 }, armL: { a: 70, b: 10 } } as Pose,
  hold: { armR: { a: 16, b: -112 }, armL: { a: 16, b: -112 } } as Pose,
};
/** a step cycle for the three-quarter view: feet lift in turn, arms swing, the body bobs. ph in cycles. */
export const walkPose = (ph: number, amp = 1, swagger = 0): Pose => {
  const s = Math.sin(ph * Math.PI * 2);
  return {
    legR: { a: 3, b: -3 },
    legL: { a: 3, b: -3 },
    liftR: Math.max(0, s) * 46 * amp,
    liftL: Math.max(0, -s) * 46 * amp,
    armR: { a: 10 + 14 * s * amp, b: -14 - 8 * s * amp },
    armL: { a: 10 - 14 * s * amp, b: -14 + 8 * s * amp },
    bob: -Math.abs(s) * 12 * amp,
    headTilt: s * (2 + 4 * swagger),
  };
};
export const blinkAt = (t: number, seed = 0) => {
  const period = 3.3 + (seed % 3) * 0.8;
  const ph = (t + seed * 1.37) % period;
  return ph < 0.07 ? ph / 0.07 : ph < 0.15 ? 1 - (ph - 0.07) / 0.08 : 0;
};
