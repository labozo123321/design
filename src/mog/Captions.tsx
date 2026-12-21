import React from "react";
import { AbsoluteFill } from "remotion";
import { CAPTIONS, SENTENCES, at, start } from "./timeline";
import { UI_FONT } from "../dare/fonts";
import { DAYS, GLOW, HUD_OFF, HUD_ON, OPT_A_AT, OPT_B_AT, VOTE_AT } from "./shots";
import { clamp } from "../dare/lib";

/**
 * The overlay: short captions, the day counter with its glow-up meter, the A/B tags over the two
 * option scenes, and the vote card (kept to the lower half so the mirror stays in view for the wink).
 */

const A_AT = VOTE_AT + 0.25;
const B_AT = VOTE_AT + 0.55;
const COMMENT_AT = at(19, "A") - 0.1;
const PART_AT = at(19, "You") - 0.05;
const OPT_END = start(19) - 0.05;

const INKC = "#2a1b3d";
const stroke = (w: number, c = INKC): React.CSSProperties => ({ WebkitTextStroke: `${w}px ${c}`, paintOrder: "stroke fill" });
const ease = (x: number) => 1 - Math.pow(1 - clamp(x), 3);
const backE = (x: number) => {
  const k = clamp(x);
  return 1 + 2.7 * Math.pow(k - 1, 3) + 1.7 * Math.pow(k - 1, 2);
};
const COLORS: Record<string, string> = { k: "#ffffff", r: "#ffe27a" };

const Caption: React.FC<{ t: number }> = ({ t }) => {
  if (t >= VOTE_AT) return null;
  const c = CAPTIONS.find((x) => t >= x.show && t < x.hide);
  if (!c) return null;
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

const stepAt = (sched: [number, number][], t: number) => {
  let n = 0;
  let since = 99;
  for (const [tm, v] of sched)
    if (t >= tm) {
      n = v;
      since = t - tm;
    }
  return { n, since };
};

/** the counter: DAY n / 30 and the glow-up meter */
const Counter: React.FC<{ t: number; k: number; top?: number }> = ({ t, k, top = 120 }) => {
  const { n, since } = stepAt(DAYS, t);
  const g = stepAt(GLOW, t);
  const bump = since < 0.5 ? Math.sin((since / 0.5) * Math.PI) : 0;
  const gk = clamp(g.since / 0.6);
  const prev = GLOW.filter(([tm]) => tm <= t).slice(-2)[0]?.[1] ?? 0;
  const glow = g.since < 99 ? prev + (g.n - prev) * (1 - Math.pow(1 - gk, 3)) : 0;
  const e = ease(k);
  const done = n >= 30;
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top, display: "flex", justifyContent: "center", opacity: e, transform: `translateY(${(1 - e) * -50}px) scale(${1 + 0.1 * bump})` }}>
      <div
        style={{
          display: "flex",
          alignItems: "center",
          gap: 26,
          padding: "16px 36px",
          borderRadius: 60,
          background: done ? "linear-gradient(90deg,#ff4f6b,#ff7a2f)" : "#fffaf0",
          border: `6px solid ${INKC}`,
          boxShadow: `0 8px 0 ${INKC}${bump > 0 ? `, 0 0 ${40 * bump}px #ffd23f` : ""}`,
        }}
      >
        <div style={{ fontFamily: UI_FONT, fontWeight: 900, fontSize: 54, color: done ? "#ffffff" : INKC, lineHeight: 1, whiteSpace: "nowrap", ...(done ? stroke(8) : {}) }}>
          {done ? "PICTURE DAY" : <>DAY {n}<span style={{ fontSize: 36, opacity: 0.65 }}> / 30</span></>}
        </div>
        {!done ? (
          <div style={{ display: "flex", flexDirection: "column", alignItems: "flex-start" }}>
            <div style={{ fontFamily: UI_FONT, fontWeight: 900, fontSize: 26, color: "#7a4bd6", letterSpacing: 2 }}>GLOW-UP {Math.round(glow)}%</div>
            <div style={{ marginTop: 6, width: 240, height: 18, borderRadius: 9, background: "#e9e0f5", overflow: "hidden", border: `3px solid ${INKC}` }}>
              <div style={{ width: `${glow}%`, height: "100%", background: "linear-gradient(90deg,#7a4bd6,#ff6b9a,#ffd23f)" }} />
            </div>
          </div>
        ) : null}
      </div>
    </div>
  );
};

/** the A / B tag over each option scene */
const Tag: React.FC<{ t: number; t0: number; t1: number; letter: string; color: string; text: string }> = ({ t, t0, t1, letter, color, text }) => {
  if (t < t0 || t >= t1) return null;
  const k = backE((t - t0) / 0.35);
  return (
    <div style={{ position: "absolute", left: 0, right: 0, top: 150, display: "flex", justifyContent: "center", transform: `scale(${0.7 + 0.3 * k})`, opacity: clamp((t - t0) / 0.15) }}>
      <div style={{ display: "flex", alignItems: "center", gap: 20, padding: "14px 34px 14px 16px", borderRadius: 60, background: "#fffaf0", border: `6px solid ${INKC}`, boxShadow: `0 8px 0 ${INKC}, 0 0 30px ${color}` }}>
        <div style={{ width: 96, height: 96, borderRadius: 48, background: color, border: `5px solid ${INKC}`, display: "flex", alignItems: "center", justifyContent: "center", fontFamily: UI_FONT, fontWeight: 900, fontSize: 64, color: "#ffffff", ...stroke(7) }}>
          {letter}
        </div>
        <div style={{ fontFamily: UI_FONT, fontWeight: 900, fontSize: 50, color: INKC, whiteSpace: "nowrap" }}>{text}</div>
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
        height: 200,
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
        <div style={{ fontFamily: UI_FONT, fontWeight: 900, fontSize: 54, color: INKC, lineHeight: 1.02 }}>{text}</div>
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
      <AbsoluteFill style={{ background: `linear-gradient(180deg, rgba(26,15,46,${0.55 * fade}) 0%, rgba(26,15,46,0) 16%, rgba(26,15,46,0) 52%, rgba(26,15,46,${0.82 * fade}) 66%, rgba(26,15,46,${0.9 * fade}) 100%)` }} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 70, textAlign: "center", fontFamily: UI_FONT, fontWeight: 900, fontSize: 84, lineHeight: 1.05, color: "#ffd23f", opacity: fade, transform: `scale(${0.8 + 0.2 * backE(k / 0.5)})`, ...stroke(14), textShadow: `0 8px 0 ${INKC}` }}>
        WHAT DO I DO?
      </div>
      <Option letter="A" color="#2fd27a" text="ASK REX FOR HELP" sub="in front of everyone" y={1110} k={(t - A_AT) / 0.45} pulse={pulse} />
      <Option letter="B" color="#ffb800" text="MAYO IN HIS GEL" sub="no going back" y={1350} k={(t - B_AT) / 0.45} pulse={1 - pulse} />
      <div style={{ position: "absolute", left: 0, right: 0, top: 1610, textAlign: "center", fontFamily: UI_FONT, fontWeight: 900, fontSize: 86, color: "#ffffff", opacity: ease((t - COMMENT_AT) / 0.3), transform: `scale(${(0.8 + 0.2 * backE((t - COMMENT_AT) / 0.4)) * (1 + 0.04 * pulse)})`, ...stroke(14), textShadow: `0 8px 0 ${INKC}` }}>
        COMMENT A OR B
      </div>
      <div style={{ position: "absolute", left: 0, right: 0, top: 1735, textAlign: "center", fontFamily: UI_FONT, fontWeight: 800, fontSize: 46, color: "#ffffff", opacity: 0.95 * ease((t - PART_AT) / 0.3), ...stroke(8) }}>
        You decide part 2
      </div>
    </AbsoluteFill>
  );
};

export const Captions: React.FC<{ t: number }> = ({ t }) => {
  const hudK = t >= HUD_ON && t < HUD_OFF ? Math.min((t - HUD_ON) / 0.35, (HUD_OFF - t) / 0.3, 1) : 0;
  return (
    <AbsoluteFill style={{ pointerEvents: "none" }}>
      {hudK > 0 ? <Counter t={t} k={hudK} /> : null}
      <Tag t={t} t0={OPT_A_AT} t1={OPT_B_AT} letter="A" color="#2fd27a" text="ASK REX FOR HELP" />
      <Tag t={t} t0={OPT_B_AT} t1={OPT_END} letter="B" color="#ffb800" text="MAYO IN HIS GEL" />
      <Caption t={t} />
      <VoteCard t={t} />
    </AbsoluteFill>
  );
};
