import React from "react";
import { AbsoluteFill } from "remotion";
import { CAPTIONS, SENTENCES } from "./timeline";
import { LIFT_FONT } from "../lift/fonts";

/**
 * The overlay: word-by-word captions (one to three words, white, heavy and rounded, dark outline),
 * then the five-second countdown, then the vote card that ends part 1 (its words are on the card, so
 * the last line's captions stay off).
 */

const LAST = SENTENCES.length - 1;
/** when the countdown starts and how long each number lasts */
export const COUNT_START = SENTENCES[LAST - 1].e + 0.1;
export const COUNT_STEP = (SENTENCES[LAST].s - 0.15 - COUNT_START) / 5;
export const VOTE_AT = SENTENCES[LAST].s - 0.15;

const stroke = (w: number, c = "#121216"): React.CSSProperties => ({ WebkitTextStroke: `${w}px ${c}`, paintOrder: "stroke fill" });

const Caption: React.FC<{ t: number }> = ({ t }) => {
  const c = CAPTIONS.find((x) => t >= x.show && t < x.hide && x.sent !== LAST);
  if (!c) return null;
  const pop = Math.min(1, (t - c.show) / 0.07);
  return (
    <div
      style={{
        position: "absolute",
        left: 60,
        right: 60,
        top: 1344,
        transform: `translateY(-50%) scale(${0.94 + 0.06 * pop})`,
        textAlign: "center",
        fontFamily: LIFT_FONT,
        fontWeight: 900,
        fontSize: 60,
        lineHeight: 1.1,
        letterSpacing: 0.5,
        color: "#ffffff",
        ...stroke(11),
        textShadow: "0 5px 10px rgba(0,0,0,0.45)",
      }}
    >
      {c.text}
    </div>
  );
};

/** The countdown: a big number in a ring that drains each second. */
const Countdown: React.FC<{ t: number }> = ({ t }) => {
  if (t < COUNT_START || t >= VOTE_AT) return null;
  const i = Math.min(4, Math.floor((t - COUNT_START) / COUNT_STEP));
  const f = (t - COUNT_START) / COUNT_STEP - i;
  const n = 5 - i;
  const pop = 1 + 0.25 * Math.exp(-f * 9);
  const R = 118;
  const C = 2 * Math.PI * R;
  return (
    <div style={{ position: "absolute", left: 540 - 150, top: 330, width: 300, height: 300 }}>
      <svg width={300} height={300} style={{ position: "absolute", left: 0, top: 0 }}>
        <circle cx={150} cy={150} r={R + 18} fill="rgba(10,6,8,0.55)" />
        <circle cx={150} cy={150} r={R} fill="none" stroke="rgba(255,255,255,0.18)" strokeWidth={16} />
        <circle cx={150} cy={150} r={R} fill="none" stroke="#ff3b2a" strokeWidth={16} strokeLinecap="round" strokeDasharray={`${C * (1 - f)} ${C}`} transform="rotate(-90 150 150)" />
      </svg>
      <div
        style={{
          position: "absolute",
          inset: 0,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontFamily: LIFT_FONT,
          fontWeight: 900,
          fontSize: 150,
          color: n <= 2 ? "#ff4a3a" : "#ffffff",
          transform: `scale(${pop})`,
          ...stroke(12),
          textShadow: "0 8px 18px rgba(0,0,0,0.5)",
        }}
      >
        {n}
      </div>
    </div>
  );
};

const Option: React.FC<{ letter: string; color: string; text: string; sub: string; y: number; k: number; pulse: number }> = ({ letter, color, text, sub, y, k, pulse }) => {
  const e = 1 - Math.pow(1 - Math.min(1, k), 3);
  return (
    <div
      style={{
        position: "absolute",
        left: 90,
        width: 900,
        top: y,
        height: 210,
        transform: `translateX(${(1 - e) * 140}px) scale(${1 + 0.02 * pulse})`,
        opacity: e,
        borderRadius: 34,
        background: "linear-gradient(180deg, rgba(28,22,30,0.92), rgba(14,10,16,0.92))",
        border: `5px solid ${color}`,
        boxShadow: `0 0 ${30 + 30 * pulse}px ${color}88, 0 14px 30px rgba(0,0,0,0.5)`,
        display: "flex",
        alignItems: "center",
      }}
    >
      <div
        style={{
          width: 150,
          height: 150,
          marginLeft: 30,
          borderRadius: 75,
          background: color,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontFamily: LIFT_FONT,
          fontWeight: 900,
          fontSize: 104,
          color: "#ffffff",
          ...stroke(8),
        }}
      >
        {letter}
      </div>
      <div style={{ marginLeft: 34, display: "flex", flexDirection: "column" }}>
        <div style={{ fontFamily: LIFT_FONT, fontWeight: 900, fontSize: 64, color: "#ffffff", lineHeight: 1.05, ...stroke(9) }}>{text}</div>
        <div style={{ fontFamily: LIFT_FONT, fontWeight: 800, fontSize: 36, color: "#ffd9c9", marginTop: 8, opacity: 0.9 }}>{sub}</div>
      </div>
    </div>
  );
};

/** The vote: what do you do? A or B, in the comments. */
const VoteCard: React.FC<{ t: number }> = ({ t }) => {
  if (t < VOTE_AT) return null;
  const k = t - VOTE_AT;
  const fade = Math.min(1, k / 0.35);
  const pulse = 0.5 + 0.5 * Math.sin(k * 4.2);
  const title = 1 - Math.pow(1 - Math.min(1, k / 0.4), 3);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 50%, rgba(10,4,6,${0.35 * fade}) 0%, rgba(10,4,6,${0.72 * fade}) 100%)` }} />
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 420,
          textAlign: "center",
          fontFamily: LIFT_FONT,
          fontWeight: 900,
          fontSize: 92,
          color: "#ffffff",
          opacity: title,
          transform: `scale(${0.85 + 0.15 * title})`,
          ...stroke(13),
          textShadow: "0 8px 20px rgba(0,0,0,0.55)",
        }}
      >
        WHAT DO YOU DO?
      </div>
      <Option letter="A" color="#ff5a2a" text="POUR THE WATER" sub="on the lava, and hope it turns to stone" y={690} k={(k - 0.25) / 0.45} pulse={pulse} />
      <Option letter="B" color="#2f8bff" text="DROP IT. SAVE HER." sub="grab her hand before she falls" y={960} k={(k - 0.5) / 0.45} pulse={1 - pulse} />
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 1290,
          textAlign: "center",
          fontFamily: LIFT_FONT,
          fontWeight: 900,
          fontSize: 78,
          color: "#ffe14a",
          opacity: Math.min(1, Math.max(0, (k - 0.85) / 0.3)),
          transform: `scale(${1 + 0.04 * pulse})`,
          ...stroke(12),
          textShadow: "0 8px 18px rgba(0,0,0,0.55)",
        }}
      >
        COMMENT A OR B
      </div>
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 1400,
          textAlign: "center",
          fontFamily: LIFT_FONT,
          fontWeight: 800,
          fontSize: 44,
          color: "#ffffff",
          opacity: 0.85 * Math.min(1, Math.max(0, (k - 1.3) / 0.3)),
          ...stroke(7),
        }}
      >
        the comments decide part 2
      </div>
    </AbsoluteFill>
  );
};

export const Captions: React.FC<{ t: number }> = ({ t }) => (
  <AbsoluteFill style={{ pointerEvents: "none" }}>
    <Caption t={t} />
    <Countdown t={t} />
    <VoteCard t={t} />
  </AbsoluteFill>
);
