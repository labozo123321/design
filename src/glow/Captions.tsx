import React from "react";
import { AbsoluteFill } from "remotion";
import { CAPTIONS, SENTENCES, at } from "./timeline";
import { LIFT_FONT } from "../lift/fonts";

/**
 * The overlay: short word-by-word captions (off while a text bubble on the phone already says the
 * words), the 30-day tracker that appears when the trip is booked, and the vote card at the end:
 * the comments write tomorrow's text from future you.
 */

/** while the phone shows the words as text bubbles, the captions stay off */
const ON_SCREEN: [number, number][] = [
  [at(1, 0) - 0.2, SENTENCES[1].e + 0.3],
  [at(9, 0) - 0.2, at(9, "Send") - 0.12],
  [at(14, 0) - 0.2, SENTENCES[14].e + 0.3],
  [at(17, 0) - 0.2, at(17, "See") - 0.12],
  [at(18, 0) - 0.2, at(18, "to") - 0.12],
];
const onScreen = (t: number) => ON_SCREEN.some(([a, b]) => t >= a && t < b);
const LAST = SENTENCES.length - 1;
export const VOTE_AT = at(LAST - 1, 0) - 0.1;
const A_AT = at(LAST - 1, "A,") - 0.08;
const B_AT = at(LAST - 1, "Or") - 0.05;
const COMMENT_AT = at(LAST, 0) - 0.05;
const DAY2_AT = at(LAST, "Day") - 0.05;

/** the tracker shows: from "Thirty days" for a while, again from "Now you have thirty days", and on the card */
const HUD_A = at(7, "Thirty") - 0.05;
const HUD_A_END = at(9, 0) - 0.2;
const HUD_B = at(18, "thirty") - 0.05;
const HUD_B_END = at(19, 0) + 1.2;

const stroke = (w: number, c = "#121216"): React.CSSProperties => ({ WebkitTextStroke: `${w}px ${c}`, paintOrder: "stroke fill" });
const ease = (x: number) => 1 - Math.pow(1 - Math.max(0, Math.min(1, x)), 3);

const COLORS: Record<string, string> = { n: "#ffffff", m: "#ffb3d1", x: "#8dffb0" };

const Caption: React.FC<{ t: number }> = ({ t }) => {
  if (t >= VOTE_AT) return null;
  const c = CAPTIONS.find((x) => t >= x.show && t < x.hide);
  if (!c || onScreen(t)) return null;
  const pop = Math.min(1, (t - c.show) / 0.07);
  const who = SENTENCES[c.sent].who;
  return (
    <div
      style={{
        position: "absolute",
        left: 60,
        right: 60,
        top: 1350,
        transform: `translateY(-50%) scale(${0.94 + 0.06 * pop})`,
        textAlign: "center",
        fontFamily: LIFT_FONT,
        fontWeight: 900,
        fontSize: 60,
        lineHeight: 1.1,
        letterSpacing: 0.5,
        color: COLORS[who] ?? "#ffffff",
        ...stroke(11),
        textShadow: "0 5px 10px rgba(0,0,0,0.45)",
      }}
    >
      {c.text}
    </div>
  );
};

/** The tracker: DAYS LEFT and a bar at 0%. */
const Tracker: React.FC<{ t: number; day?: number; k: number; top?: number }> = ({ t, day, k, top = 150 }) => {
  const e = ease(k);
  const tick = (Math.sin(t * 5) + 1) / 2;
  return (
    <div
      style={{
        position: "absolute",
        left: 140,
        right: 140,
        top,
        transform: `translateY(${(1 - e) * -40}px)`,
        opacity: e,
        borderRadius: 28,
        background: "rgba(12,12,20,0.78)",
        border: "3px solid rgba(255,255,255,0.18)",
        padding: "22px 34px 26px",
        boxShadow: "0 12px 30px rgba(0,0,0,0.45)",
      }}
    >
      <div style={{ display: "flex", justifyContent: "space-between", alignItems: "baseline", fontFamily: LIFT_FONT }}>
        <div style={{ fontWeight: 900, fontSize: 56, color: "#ffffff" }}>{day ? `DAY ${day} / 30` : "30 DAYS LEFT"}</div>
        <div style={{ fontWeight: 900, fontSize: 40, color: "#ffd166" }}>0%</div>
      </div>
      <div style={{ marginTop: 14, height: 22, borderRadius: 11, background: "rgba(255,255,255,0.14)", overflow: "hidden", position: "relative" }}>
        <div style={{ position: "absolute", left: 0, top: 0, bottom: 0, width: `${day ? 3.3 * e : 0.8 + 0.6 * tick}%`, background: "linear-gradient(90deg,#ffd166,#ff8a3d)", borderRadius: 11 }} />
      </div>
    </div>
  );
};

const Option: React.FC<{ letter: string; color: string; text: string; sub: string; y: number; k: number; pulse: number }> = ({ letter, color, text, sub, y, k, pulse }) => {
  const e = ease(k);
  return (
    <div
      style={{
        position: "absolute",
        left: 80,
        width: 920,
        top: y,
        height: 200,
        transform: `translateX(${(1 - e) * 140}px) scale(${1 + 0.02 * pulse})`,
        opacity: e,
        borderRadius: 34,
        background: "linear-gradient(180deg, rgba(20,22,36,0.93), rgba(10,10,20,0.93))",
        border: `5px solid ${color}`,
        boxShadow: `0 0 ${30 + 30 * pulse}px ${color}88, 0 14px 30px rgba(0,0,0,0.5)`,
        display: "flex",
        alignItems: "center",
      }}
    >
      <div
        style={{
          width: 140,
          height: 140,
          marginLeft: 30,
          borderRadius: 70,
          background: color,
          display: "flex",
          alignItems: "center",
          justifyContent: "center",
          fontFamily: LIFT_FONT,
          fontWeight: 900,
          fontSize: 98,
          color: "#ffffff",
          ...stroke(8),
        }}
      >
        {letter}
      </div>
      <div style={{ marginLeft: 32, display: "flex", flexDirection: "column" }}>
        <div style={{ fontFamily: LIFT_FONT, fontWeight: 900, fontSize: 58, color: "#ffffff", lineHeight: 1.05, ...stroke(9) }}>{text}</div>
        <div style={{ fontFamily: LIFT_FONT, fontWeight: 800, fontSize: 34, color: "#d9e4ff", marginTop: 8, opacity: 0.9 }}>{sub}</div>
      </div>
    </div>
  );
};

/** The vote: tomorrow's text from future you. */
const VoteCard: React.FC<{ t: number }> = ({ t }) => {
  if (t < VOTE_AT) return null;
  const k = t - VOTE_AT;
  const fade = Math.min(1, k / 0.4);
  const pulse = 0.5 + 0.5 * Math.sin(k * 4.2);
  const title = ease((t - A_AT + 0.3) / 0.4);
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      <AbsoluteFill style={{ background: `radial-gradient(ellipse at 50% 50%, rgba(6,6,16,${0.58 * fade}) 0%, rgba(6,6,16,${0.86 * fade}) 100%)` }} />
      <Tracker t={t} day={1} k={k / 0.4} top={170} />
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 520,
          textAlign: "center",
          fontFamily: LIFT_FONT,
          fontWeight: 900,
          fontSize: 76,
          lineHeight: 1.1,
          color: "#ffffff",
          opacity: title,
          transform: `scale(${0.85 + 0.15 * title})`,
          ...stroke(12),
          textShadow: "0 8px 20px rgba(0,0,0,0.55)",
        }}
      >
        TOMORROW'S TEXT
      </div>
      <Option letter="A" color="#2fd27a" text="NO MORE CANS" sub="zero energy drinks. all day." y={700} k={(t - A_AT) / 0.4} pulse={pulse} />
      <Option letter="B" color="#4f8bff" text="20 PUSH-UPS" sub="every night, before bed" y={950} k={(t - B_AT) / 0.4} pulse={1 - pulse} />
      <div
        style={{
          position: "absolute",
          left: 0,
          right: 0,
          top: 1250,
          textAlign: "center",
          fontFamily: LIFT_FONT,
          fontWeight: 900,
          fontSize: 80,
          color: "#ffe14a",
          opacity: ease((t - COMMENT_AT) / 0.3),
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
          top: 1365,
          textAlign: "center",
          fontFamily: LIFT_FONT,
          fontWeight: 800,
          fontSize: 46,
          color: "#ffffff",
          opacity: 0.9 * ease((t - DAY2_AT) / 0.3),
          ...stroke(7),
        }}
      >
        Day 2 starts with your choice
      </div>
    </AbsoluteFill>
  );
};

export const Captions: React.FC<{ t: number }> = ({ t }) => {
  const hudK = t >= HUD_A && t < HUD_A_END ? Math.min((t - HUD_A) / 0.35, (HUD_A_END - t) / 0.3) : t >= HUD_B && t < HUD_B_END ? Math.min((t - HUD_B) / 0.35, (HUD_B_END - t) / 0.3) : 0;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {hudK > 0 ? <Tracker t={t} k={hudK} /> : null}
      <Caption t={t} />
      <VoteCard t={t} />
    </AbsoluteFill>
  );
};
