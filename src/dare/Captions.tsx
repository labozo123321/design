import React from "react";
import { AbsoluteFill } from "remotion";
import { CAPTIONS, SENTENCES, at, start } from "./timeline";
import { UI_FONT } from "./fonts";
import { DARE_COUNT } from "./shots";
import { clamp } from "./lib";

/**
 * The overlay: short captions (off while a note on screen already says the words), the dare counter
 * that pops each time a dare lands, and the vote card at the end.
 */

/** while a sticky note shows the words, the captions stay off */
const ON_NOTE: [number, number][] = [
  [start(5) - 0.05, start(6)],
  [at(14, "Finish") - 0.1, start(15)],
  [start(15) - 0.05, start(16)],
  [start(17) - 0.05, start(18)],
];
const onNote = (t: number) => ON_NOTE.some(([a, b]) => t >= a && t < b);

export const VOTE_AT = at(25, "Do") - 0.1;
const A_AT = at(25, "find") - 0.06;
const B_AT = at(25, "Or") - 0.05;
const COMMENT_AT = start(26) - 0.05;
const PART_AT = at(26, "Part") - 0.05;

const HUD_ON = at(5, 0) - 0.05;
const HUD_OFF = start(18) + 0.2;

const INKC = "#2a1b3d";
const stroke = (w: number, c = INKC): React.CSSProperties => ({ WebkitTextStroke: `${w}px ${c}`, paintOrder: "stroke fill" });
const ease = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
const backE = (x: number) => {
  const k = clamp(x);
  return 1 + 2.7 * Math.pow(k - 1, 3) + 1.7 * Math.pow(k - 1, 2);
};
const COLORS: Record<string, string> = { n: "#ffffff", j: "#ffd1f0" };

const Caption: React.FC<{ t: number }> = ({ t }) => {
  if (t >= VOTE_AT) return null;
  const c = CAPTIONS.find((x) => t >= x.show && t < x.hide);
  if (!c || onNote(t)) return null;
  const pop = backE((t - c.show) / 0.16);
  const who = SENTENCES[c.sent].who;
  return (
    <div
      style={{
        position: "absolute",
        left: 60,
        right: 60,
        top: 1420,
        transform: `translateY(-50%) scale(${0.85 + 0.15 * pop})`,
        textAlign: "center",
        fontFamily: UI_FONT,
        fontWeight: 900,
        fontSize: 64,
        lineHeight: 1.08,
        letterSpacing: 0.5,
        color: COLORS[who] ?? "#ffffff",
        ...stroke(13),
        textShadow: "0 6px 0 rgba(42,27,61,0.55)",
      }}
    >
      {c.text}
    </div>
  );
};

const countAt = (t: number) => {
  let n = 0;
  let since = 99;
  for (const [tm, v] of DARE_COUNT)
    if (t >= tm) {
      n = v;
      since = t - tm;
    }
  return { n, since };
};

/** the counter: a star badge and n/30 with a progress bar */
const Counter: React.FC<{ t: number; k: number; top?: number }> = ({ t, k, top = 120 }) => {
  const { n, since } = countAt(t);
  const bump = since < 0.5 ? Math.sin((since / 0.5) * Math.PI) : 0;
  const e = ease(k);
  const done = n >= 30;
  return (
    <div
      style={{
        position: "absolute",
        left: 0,
        right: 0,
        top,
        display: "flex",
        justifyContent: "center",
        opacity: e,
        transform: `translateY(${(1 - e) * -50}px) scale(${1 + 0.12 * bump})`,
      }}
    >
      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: 22,
          padding: "16px 34px 16px 22px",
          borderRadius: 60,
          background: done ? "linear-gradient(90deg,#ffb800,#ff7a2f)" : "#fffaf0",
          border: `6px solid ${INKC}`,
          boxShadow: `0 8px 0 ${INKC}${bump > 0 ? `, 0 0 ${40 * bump}px #ffd23f` : ""}`,
        }}
      >
        <svg width={74} height={74} viewBox="-40 -40 80 80" style={{ transform: `rotate(${bump * 30 - 8}deg)` }}>
          <path d="M0 -36 L10 -12 L35 -11 L15 5 L22 30 L0 16 L-22 30 L-15 5 L-35 -11 L-10 -12Z" fill="#ffd23f" stroke={INKC} strokeWidth={5} strokeLinejoin="round" />
        </svg>
        <div style={{ display: "flex", flexDirection: "column" }}>
          <div style={{ fontFamily: UI_FONT, fontWeight: 900, fontSize: 52, color: done ? "#ffffff" : INKC, lineHeight: 1, ...(done ? stroke(8) : {}) }}>
            DARE {n}
            <span style={{ fontSize: 36, opacity: 0.7 }}> / 30</span>
          </div>
          <div style={{ marginTop: 10, width: 300, height: 16, borderRadius: 8, background: done ? "rgba(255,255,255,0.4)" : "#e9e0f5", overflow: "hidden", border: `3px solid ${INKC}` }}>
            <div style={{ width: `${(n / 30) * 100}%`, height: "100%", background: "linear-gradient(90deg,#ffd23f,#ff7a2f)" }} />
          </div>
        </div>
      </div>
    </div>
  );
};

const Option: React.FC<{ letter: string; color: string; text: string; sub: string; y: number; k: number; pulse: number }> = ({ letter, color, text, sub, y, k, pulse }) => {
  const e = backE(k);
  return (
    <div
      style={{
        position: "absolute",
        left: 70,
        width: 940,
        top: y,
        height: 210,
        transform: `translateX(${(1 - clamp(k * 1.4)) * 160}px) scale(${(0.9 + 0.1 * e) * (1 + 0.02 * pulse)})`,
        opacity: clamp(k * 3),
        borderRadius: 40,
        background: "#fffaf0",
        border: `7px solid ${INKC}`,
        boxShadow: `0 12px 0 ${INKC}, 0 0 ${24 + 30 * pulse}px ${color}`,
        display: "flex",
        alignItems: "center",
      }}
    >
      <div
        style={{
          width: 150,
          height: 150,
          marginLeft: 26,
          borderRadius: 75,
          background: color,
          border: `6px solid ${INKC}`,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontFamily: UI_FONT,
          fontWeight: 900,
          fontSize: 100,
          color: "#ffffff",
          ...stroke(9),
        }}
      >
        {letter}
      </div>
      <div style={{ marginLeft: 30, display: "flex", flexDirection: "column" }}>
        <div style={{ fontFamily: UI_FONT, fontWeight: 900, fontSize: 60, color: INKC, lineHeight: 1.02 }}>{text}</div>
        <div style={{ fontFamily: UI_FONT, fontWeight: 800, fontSize: 36, color: "#6a5a8a", marginTop: 8 }}>{sub}</div>
      </div>
    </div>
  );
};

const VoteCard: React.FC<{ t: number }> = ({ t }) => {
  if (t < VOTE_AT) return null;
  const k = t - VOTE_AT;
  const fade = clamp(k / 0.45);
  const pulse = 0.5 + 0.5 * Math.sin(k * 4.2);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 45%, rgba(26,15,46,${0.5 * fade}) 0%, rgba(26,15,46,${0.85 * fade}) 100%)` }} />
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 430,
          textAlign: "center",
          fontFamily: UI_FONT,
          fontWeight: 900,
          fontSize: 84,
          lineHeight: 1.05,
          color: "#ffd23f",
          opacity: fade,
          transform: `scale(${0.8 + 0.2 * backE(k / 0.5)})`,
          ...stroke(14),
          textShadow: `0 8px 0 ${INKC}`,
        }}
      >
        WHAT DO YOU DO?
      </div>
      <Option letter="A" color="#2fd27a" text="FIND HIM" sub="and say thank you" y={640} k={(t - A_AT) / 0.45} pulse={pulse} />
      <Option letter="B" color="#ffb800" text="LEAVE A NOTE" sub="Dare #1, for Milo" y={910} k={(t - B_AT) / 0.45} pulse={1 - pulse} />
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 1220,
          textAlign: "center",
          fontFamily: UI_FONT,
          fontWeight: 900,
          fontSize: 86,
          color: "#ffffff",
          opacity: ease((t - COMMENT_AT) / 0.3),
          transform: `scale(${(0.8 + 0.2 * backE((t - COMMENT_AT) / 0.4)) * (1 + 0.04 * pulse)})`,
          ...stroke(14),
          textShadow: `0 8px 0 ${INKC}`,
        }}
      >
        COMMENT A OR B
      </div>
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 1345,
          textAlign: "center",
          fontFamily: UI_FONT,
          fontWeight: 800,
          fontSize: 48,
          color: "#ffffff",
          opacity: 0.95 * ease((t - PART_AT) / 0.3),
          ...stroke(8),
        }}
      >
        Part 2 starts with your choice
      </div>
    </AbsoluteFill>
  );
};

export const Captions: React.FC<{ t: number }> = ({ t }) => {
  const hudK = t >= HUD_ON && t < HUD_OFF ? Math.min((t - HUD_ON) / 0.35, (HUD_OFF - t) / 0.3) : 0;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {hudK > 0 ? <Counter t={t} k={hudK} /> : null}
      <Caption t={t} />
      <VoteCard t={t} />
    </AbsoluteFill>
  );
};
