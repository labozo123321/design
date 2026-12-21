import React from "react";
import * as THREE from "three";
import { RoundedBoxGeometry } from "three/examples/jsm/geometries/RoundedBoxGeometry.js";
import { canvasTex, flat, gloss, toon } from "../lift/toon";
import { LIFT_FONT } from "../lift/fonts";

/**
 * The phone: its screens are drawn on a 720x1440 canvas (a generic messenger, no real app), and the hero
 * phone is a rounded slab held up close, lit by its own screen.
 *
 * A screen is a plain description (what app, which bubbles, how far each has popped in); everything
 * that moves is quantised so each distinct look is drawn once and cached.
 */

export const NUMBER = "(555) 014-0347"; // the unknown number, which is also yours

export type Msg = { me?: boolean; text?: string; img?: "abs" | "beach"; k?: number; name?: string };
export type Notif = { title: string; body: string; k: number; tint?: string };
export type Screen =
  | { kind: "lock"; time: string; date?: string; notif?: Notif; dim?: number }
  | { kind: "chat"; title: string; avatar: Avatar; sub?: string; msgs: Msg[]; draft?: string; attach?: "abs"; sendGlow?: number; dots?: number; notif?: Notif; delivered?: boolean; keyboard?: boolean }
  | { kind: "ai"; prompt: string; progress: number; result: number }
  | { kind: "gallery"; del: number }
  | { kind: "contact"; stage: "new" | "exists" | "card"; name: string; k: number };
export type Avatar = "unknown" | "maya" | "group" | "me";

const W = 720;
const H = 1440;
const F = (w: number, px: number) => `${w} ${px}px ${LIFT_FONT}`;
const q = (x: number, n = 8) => Math.round(Math.max(0, Math.min(1, x)) * n) / n;
const BLUE = "#2f7cf6";
const GREY = "#e9e9ee";

const wrap = (g: CanvasRenderingContext2D, text: string, maxW: number): string[] => {
  const words = text.split(" ");
  const lines: string[] = [];
  let cur = "";
  for (const w of words) {
    const t = cur ? cur + " " + w : w;
    if (g.measureText(t).width > maxW && cur) {
      lines.push(cur);
      cur = w;
    } else cur = t;
  }
  if (cur) lines.push(cur);
  return lines;
};

/** a round avatar */
const avatar = (g: CanvasRenderingContext2D, kind: Avatar, cx: number, cy: number, r: number) => {
  g.save();
  g.beginPath();
  g.arc(cx, cy, r, 0, Math.PI * 2);
  g.clip();
  if (kind === "unknown") {
    g.fillStyle = "#b9bcc6";
    g.fillRect(cx - r, cy - r, 2 * r, 2 * r);
    g.fillStyle = "#eef0f4";
    g.beginPath();
    g.arc(cx, cy - r * 0.18, r * 0.36, 0, Math.PI * 2);
    g.fill();
    g.beginPath();
    g.ellipse(cx, cy + r * 0.78, r * 0.66, r * 0.5, 0, 0, Math.PI * 2);
    g.fill();
  } else if (kind === "maya") {
    g.fillStyle = "#ffb3cf";
    g.fillRect(cx - r, cy - r, 2 * r, 2 * r);
    g.fillStyle = "#4a2c22";
    g.beginPath();
    g.arc(cx, cy - r * 0.05, r * 0.62, 0, Math.PI * 2);
    g.fill();
    g.fillStyle = "#f6f3ee";
    g.beginPath();
    g.arc(cx, cy + r * 0.05, r * 0.48, 0, Math.PI * 2);
    g.fill();
    g.fillStyle = "#17171c";
    for (const s of [-1, 1]) {
      g.beginPath();
      g.arc(cx + s * r * 0.17, cy + r * 0.02, r * 0.06, 0, Math.PI * 2);
      g.fill();
    }
    g.strokeStyle = "#17171c";
    g.lineWidth = r * 0.05;
    g.beginPath();
    g.arc(cx, cy + r * 0.16, r * 0.14, 0.2, Math.PI - 0.2);
    g.stroke();
  } else if (kind === "group") {
    g.fillStyle = "#ffd36b";
    g.fillRect(cx - r, cy - r, 2 * r, 2 * r);
    // a sun over a wave
    g.fillStyle = "#ff8a3d";
    g.beginPath();
    g.arc(cx, cy + r * 0.05, r * 0.36, Math.PI, 0);
    g.fill();
    g.fillStyle = "#2fa7d8";
    g.fillRect(cx - r, cy + r * 0.1, 2 * r, r);
  } else {
    // you, ripped, on a beach at sunset: the contact photo of "Me"
    const gr = g.createLinearGradient(0, cy - r, 0, cy + r);
    gr.addColorStop(0, "#ff9a56");
    gr.addColorStop(0.55, "#ffcf7a");
    gr.addColorStop(0.56, "#3b9fd1");
    gr.addColorStop(1, "#2a6f9c");
    g.fillStyle = gr;
    g.fillRect(cx - r, cy - r, 2 * r, 2 * r);
    g.fillStyle = "#e6b58e";
    g.beginPath();
    g.moveTo(cx - r * 0.75, cy + r);
    g.quadraticCurveTo(cx - r * 0.7, cy + r * 0.25, cx, cy + r * 0.25);
    g.quadraticCurveTo(cx + r * 0.7, cy + r * 0.25, cx + r * 0.75, cy + r);
    g.fill();
    g.fillStyle = "#f6f3ee";
    g.beginPath();
    g.arc(cx, cy - r * 0.15, r * 0.42, 0, Math.PI * 2);
    g.fill();
    g.fillStyle = "#6e4127";
    g.beginPath();
    g.arc(cx, cy - r * 0.32, r * 0.4, Math.PI * 1.05, Math.PI * 1.95);
    g.fill();
    g.fillStyle = "#17171c";
    g.fillRect(cx - r * 0.3, cy - r * 0.2, r * 0.6, r * 0.12);
    g.strokeStyle = "#17171c";
    g.lineWidth = r * 0.05;
    g.beginPath();
    g.arc(cx + r * 0.02, cy + r * 0.02, r * 0.12, 0.3, Math.PI - 0.6);
    g.stroke();
  }
  g.restore();
};

/** the picture you send: the AI's version of you, or the beach poster */
const photo = (g: CanvasRenderingContext2D, kind: "abs" | "beach" | "ribs", x: number, y: number, w: number, h: number) => {
  g.save();
  g.beginPath();
  g.roundRect(x, y, w, h, 26);
  g.clip();
  if (kind === "beach") {
    const gr = g.createLinearGradient(0, y, 0, y + h);
    gr.addColorStop(0, "#ff8c5a");
    gr.addColorStop(0.5, "#ffd27d");
    gr.addColorStop(0.51, "#2b9fd4");
    gr.addColorStop(0.78, "#1f7fb4");
    gr.addColorStop(0.79, "#f3d9a4");
    gr.addColorStop(1, "#e8c487");
    g.fillStyle = gr;
    g.fillRect(x, y, w, h);
    g.fillStyle = "#fff4cf";
    g.beginPath();
    g.arc(x + w * 0.62, y + h * 0.48, w * 0.12, Math.PI, 0);
    g.fill();
    // a palm
    g.strokeStyle = "#3a2a1c";
    g.lineWidth = w * 0.025;
    g.beginPath();
    g.moveTo(x + w * 0.18, y + h);
    g.quadraticCurveTo(x + w * 0.2, y + h * 0.5, x + w * 0.28, y + h * 0.3);
    g.stroke();
    g.fillStyle = "#1f5a33";
    for (let i = 0; i < 6; i++) {
      const a = -Math.PI + i * 0.55;
      g.beginPath();
      g.ellipse(x + w * 0.28 + Math.cos(a) * w * 0.1, y + h * 0.3 + Math.sin(a) * w * 0.05, w * 0.12, w * 0.025, a, 0, Math.PI * 2);
      g.fill();
    }
  } else {
    // a mirror selfie: wardrobe behind, the head, the torso, the phone
    const rip = kind === "abs";
    g.fillStyle = rip ? "#3a3f63" : "#2c2f45";
    g.fillRect(x, y, w, h);
    g.fillStyle = rip ? "#ffcf6a" : "#555b78";
    g.globalAlpha = rip ? 0.25 : 0.2;
    g.beginPath();
    g.arc(x + w * 0.5, y + h * 0.4, w * 0.6, 0, Math.PI * 2);
    g.fill();
    g.globalAlpha = 1;
    const cx = x + w * 0.5;
    const bw = rip ? w * 0.62 : w * 0.42;
    // torso
    g.fillStyle = rip ? "#f1c9a8" : "#f2efe9";
    g.beginPath();
    g.moveTo(cx - bw / 2, y + h);
    g.quadraticCurveTo(cx - bw * 0.55, y + h * 0.5, cx - bw * 0.3, y + h * 0.43);
    g.lineTo(cx + bw * 0.3, y + h * 0.43);
    g.quadraticCurveTo(cx + bw * 0.55, y + h * 0.5, cx + bw / 2, y + h);
    g.fill();
    g.strokeStyle = rip ? "rgba(150,85,60,0.75)" : "rgba(120,110,120,0.5)";
    g.lineWidth = w * 0.012;
    if (rip) {
      for (const s of [-1, 1]) {
        g.beginPath();
        g.moveTo(cx, y + h * 0.5);
        g.quadraticCurveTo(cx + s * bw * 0.25, y + h * 0.6, cx + s * bw * 0.42, y + h * 0.5);
        g.stroke();
        for (let r = 0; r < 3; r++) {
          g.beginPath();
          g.roundRect(cx + (s < 0 ? -w * 0.13 : w * 0.01), y + h * (0.64 + r * 0.1), w * 0.12, h * 0.08, 10);
          g.stroke();
        }
      }
    } else {
      for (let i = 0; i < 4; i++)
        for (const s of [-1, 1]) {
          g.beginPath();
          g.moveTo(cx + s * w * 0.03, y + h * (0.55 + i * 0.06));
          g.quadraticCurveTo(cx + s * w * 0.12, y + h * (0.58 + i * 0.06), cx + s * bw * 0.45, y + h * (0.56 + i * 0.07));
          g.stroke();
        }
    }
    // the hoodie rolled up
    g.fillStyle = "#3f4558";
    g.fillRect(cx - bw * 0.48, y + h * 0.4, bw * 0.96, h * 0.06);
    // head
    g.fillStyle = "#f6f3ee";
    g.beginPath();
    g.arc(cx, y + h * 0.25, w * 0.19, 0, Math.PI * 2);
    g.fill();
    g.fillStyle = "#6e4127";
    g.beginPath();
    g.arc(cx, y + h * 0.2, w * 0.19, Math.PI * 1.02, Math.PI * 1.98);
    g.fill();
    g.fillStyle = "#17171c";
    if (rip) {
      g.fillRect(cx - w * 0.1, y + h * 0.24, w * 0.2, w * 0.045);
      g.lineWidth = w * 0.012;
      g.strokeStyle = "#17171c";
      g.beginPath();
      g.arc(cx + w * 0.01, y + h * 0.29, w * 0.04, 0.3, Math.PI - 0.5);
      g.stroke();
    } else {
      for (const s of [-1, 1]) {
        g.beginPath();
        g.arc(cx + s * w * 0.06, y + h * 0.255, w * 0.018, 0, Math.PI * 2);
        g.fill();
      }
      g.fillRect(cx - w * 0.03, y + h * 0.3, w * 0.06, w * 0.008);
    }
    // the phone in the mirror
    g.fillStyle = "#17171c";
    g.beginPath();
    g.roundRect(cx + w * 0.2, y + h * 0.3, w * 0.12, h * 0.13, 8);
    g.fill();
    if (rip) {
      g.fillStyle = "rgba(255,240,180,0.9)";
      for (const [sx, sy, sr] of [
        [0.15, 0.12, 0.03],
        [0.85, 0.2, 0.04],
        [0.8, 0.75, 0.025],
        [0.2, 0.7, 0.02],
      ]) {
        g.beginPath();
        const px = x + w * sx;
        const py = y + h * sy;
        const r = w * sr;
        g.moveTo(px, py - r * 2);
        g.lineTo(px + r * 0.5, py - r * 0.5);
        g.lineTo(px + r * 2, py);
        g.lineTo(px + r * 0.5, py + r * 0.5);
        g.lineTo(px, py + r * 2);
        g.lineTo(px - r * 0.5, py + r * 0.5);
        g.lineTo(px - r * 2, py);
        g.lineTo(px - r * 0.5, py - r * 0.5);
        g.closePath();
        g.fill();
      }
    }
  }
  g.restore();
};

const statusBar = (g: CanvasRenderingContext2D, time: string, dark: boolean) => {
  g.fillStyle = dark ? "#ffffff" : "#111114";
  g.font = F(800, 30);
  g.textAlign = "left";
  g.fillText(time, 64, 62);
  // signal and battery
  for (let i = 0; i < 4; i++) g.fillRect(W - 210 + i * 13, 54 - i * 6, 9, 8 + i * 6);
  g.strokeStyle = dark ? "#ffffff" : "#111114";
  g.lineWidth = 3;
  g.beginPath();
  g.roundRect(W - 140, 36, 62, 30, 8);
  g.stroke();
  g.fillRect(W - 135, 41, 30, 20);
  // the island
  g.fillStyle = "#050507";
  g.beginPath();
  g.roundRect(W / 2 - 100, 22, 200, 56, 28);
  g.fill();
};

const banner = (g: CanvasRenderingContext2D, n: Notif) => {
  const k = q(n.k);
  if (k <= 0) return;
  const y = -150 + 260 * (1 - Math.pow(1 - k, 3));
  g.save();
  g.shadowColor = "rgba(0,0,0,0.35)";
  g.shadowBlur = 30;
  g.fillStyle = "rgba(246,246,250,0.97)";
  g.beginPath();
  g.roundRect(30, y, W - 60, 150, 40);
  g.fill();
  g.restore();
  g.fillStyle = n.tint ?? "#43c463";
  g.beginPath();
  g.roundRect(58, y + 34, 82, 82, 20);
  g.fill();
  // a speech bubble glyph
  g.fillStyle = "#ffffff";
  g.beginPath();
  g.ellipse(99, y + 72, 26, 21, 0, 0, Math.PI * 2);
  g.fill();
  g.beginPath();
  g.moveTo(82, y + 84);
  g.lineTo(76, y + 100);
  g.lineTo(94, y + 90);
  g.fill();
  g.fillStyle = "#111114";
  g.textAlign = "left";
  g.font = F(900, 32);
  g.fillText(n.title, 162, y + 68);
  g.font = F(600, 32);
  g.fillStyle = "#2a2a30";
  g.fillText(n.body, 162, y + 112);
  g.fillStyle = "#8a8a92";
  g.font = F(600, 24);
  g.textAlign = "right";
  g.fillText("now", W - 64, y + 64);
};

const drawChat = (g: CanvasRenderingContext2D, s: Extract<Screen, { kind: "chat" }>) => {
  g.fillStyle = "#ffffff";
  g.fillRect(0, 0, W, H);
  statusBar(g, "3:47", false);
  // header
  g.fillStyle = "#f6f6f8";
  g.fillRect(0, 90, W, 190);
  g.fillStyle = "#d9d9de";
  g.fillRect(0, 279, W, 2);
  avatar(g, s.avatar, W / 2, 158, 50);
  g.fillStyle = "#111114";
  g.textAlign = "center";
  g.font = F(800, 30);
  g.fillText(s.title, W / 2, 246);
  if (s.sub) {
    g.fillStyle = "#8a8a92";
    g.font = F(600, 22);
    g.fillText(s.sub, W / 2, 272);
  }
  g.strokeStyle = BLUE;
  g.lineWidth = 7;
  g.lineCap = "round";
  g.beginPath();
  g.moveTo(58, 140);
  g.lineTo(38, 160);
  g.lineTo(58, 180);
  g.stroke();
  // messages, from the bottom up
  const kb = s.keyboard ? 430 : 0;
  let y = H - 150 - kb - (s.attach ? 270 : 0);
  const items = [...s.msgs].reverse();
  const drawn: (() => void)[] = [];
  if (s.dots !== undefined && s.dots > 0) {
    const yy = y - 84;
    drawn.push(() => {
      g.fillStyle = GREY;
      g.beginPath();
      g.roundRect(40, yy, 130, 74, 37);
      g.fill();
      for (let i = 0; i < 3; i++) {
        const a = 0.35 + 0.65 * Math.max(0, Math.sin((s.dots! * 3 - i * 0.6) * Math.PI));
        g.fillStyle = `rgba(120,120,128,${a})`;
        g.beginPath();
        g.arc(76 + i * 29, yy + 37, 10, 0, Math.PI * 2);
        g.fill();
      }
    });
    y = yy - 18;
  }
  if (s.delivered) {
    y -= 34;
    const yy = y;
    drawn.push(() => {
      g.fillStyle = "#8a8a92";
      g.font = F(600, 22);
      g.textAlign = "right";
      g.fillText("Delivered", W - 48, yy + 24);
    });
  }
  for (const m of items) {
    const k = q(m.k ?? 1);
    if (k <= 0) continue;
    g.font = F(600, 36);
    const lines = m.text ? wrap(g, m.text, 430) : [];
    const tw = Math.max(...lines.map((l) => g.measureText(l).width), 0);
    const ih = m.img ? 420 : 0;
    const bh = m.img ? ih : lines.length * 46 + 34;
    const bw = m.img ? 320 : tw + 52;
    y -= bh + (m.name ? 34 : 0);
    const yy = y;
    const x0 = m.me ? W - 40 - bw : 40;
    drawn.push(() => {
      const pop = 0.6 + 0.4 * (1 - Math.pow(1 - k, 3));
      g.save();
      g.globalAlpha = Math.min(1, k * 2);
      const ox = m.me ? x0 + bw : x0;
      const oy = yy + bh;
      g.translate(ox, oy);
      g.scale(pop, pop);
      g.translate(-ox, -oy);
      if (m.name) {
        g.fillStyle = "#8a8a92";
        g.font = F(600, 22);
        g.textAlign = "left";
        g.fillText(m.name, x0 + 18, yy - 10);
      }
      if (m.img) photo(g, m.img, x0, yy, bw, bh);
      else {
        g.fillStyle = m.me ? BLUE : GREY;
        g.beginPath();
        g.roundRect(x0, yy, bw, bh, 34);
        g.fill();
        g.fillStyle = m.me ? "#ffffff" : "#111114";
        g.font = F(600, 36);
        g.textAlign = "left";
        lines.forEach((l, i) => g.fillText(l, x0 + 26, yy + 56 + i * 46));
      }
      g.restore();
    });
    y -= 16;
  }
  drawn.forEach((f) => f());
  // the input bar
  const iy = H - 130 - kb;
  g.fillStyle = "#ffffff";
  g.fillRect(0, iy - 10, W, 140 + kb);
  if (s.attach) photo(g, s.attach, 120, iy - 250, 170, 230);
  g.strokeStyle = "#d0d0d6";
  g.lineWidth = 3;
  g.beginPath();
  g.roundRect(100, iy, W - 140, 80, 40);
  g.stroke();
  g.fillStyle = s.draft ? "#111114" : "#a8a8b0";
  g.font = F(600, 32);
  g.textAlign = "left";
  g.fillText(s.draft || "Message", 130, iy + 52);
  g.fillStyle = "#a8a8b0";
  g.font = F(700, 50);
  g.fillText("+", 42, iy + 58);
  if (s.draft || s.attach) {
    const gl = s.sendGlow ?? 0;
    if (gl > 0) {
      g.fillStyle = `rgba(47,124,246,${0.25 * gl})`;
      g.beginPath();
      g.arc(W - 84, iy + 40, 52 + 14 * gl, 0, Math.PI * 2);
      g.fill();
    }
    g.fillStyle = BLUE;
    g.beginPath();
    g.arc(W - 84, iy + 40, 30, 0, Math.PI * 2);
    g.fill();
    g.strokeStyle = "#ffffff";
    g.lineWidth = 6;
    g.beginPath();
    g.moveTo(W - 84, iy + 56);
    g.lineTo(W - 84, iy + 24);
    g.moveTo(W - 98, iy + 38);
    g.lineTo(W - 84, iy + 24);
    g.lineTo(W - 70, iy + 38);
    g.stroke();
  }
  if (s.keyboard) {
    g.fillStyle = "#d4d6dc";
    g.fillRect(0, H - 430 - 40, W, 470);
    const rows = ["qwertyuiop", "asdfghjkl", "zxcvbnm"];
    rows.forEach((r, ri) => {
      const kw = 62;
      const x0 = (W - r.length * (kw + 8)) / 2;
      for (let i = 0; i < r.length; i++) {
        g.fillStyle = "#ffffff";
        g.beginPath();
        g.roundRect(x0 + i * (kw + 8), H - 440 + ri * 100, kw, 84, 10);
        g.fill();
        g.fillStyle = "#111114";
        g.font = F(600, 34);
        g.textAlign = "center";
        g.fillText(r[i], x0 + i * (kw + 8) + kw / 2, H - 440 + ri * 100 + 54);
      }
    });
    g.fillStyle = "#ffffff";
    g.beginPath();
    g.roundRect(170, H - 140, 380, 84, 10);
    g.fill();
  }
  if (s.notif) banner(g, s.notif);
};

const drawLock = (g: CanvasRenderingContext2D, s: Extract<Screen, { kind: "lock" }>) => {
  const gr = g.createLinearGradient(0, 0, 0, H);
  gr.addColorStop(0, "#1a1640");
  gr.addColorStop(0.6, "#3a1f5c");
  gr.addColorStop(1, "#0e0b22");
  g.fillStyle = gr;
  g.fillRect(0, 0, W, H);
  // a soft glow
  const rg = g.createRadialGradient(W * 0.7, H * 0.75, 10, W * 0.7, H * 0.75, 600);
  rg.addColorStop(0, "rgba(120,90,255,0.45)");
  rg.addColorStop(1, "rgba(120,90,255,0)");
  g.fillStyle = rg;
  g.fillRect(0, 0, W, H);
  statusBar(g, "", true);
  g.fillStyle = "#ffffff";
  g.textAlign = "center";
  g.font = F(600, 34);
  g.fillText(s.date ?? "Tuesday, May 14", W / 2, 230);
  g.font = F(900, 210);
  g.fillText(s.time, W / 2, 430);
  if (s.notif && q(s.notif.k) > 0) {
    const k = q(s.notif.k);
    const y = 620 + (1 - k) * 60;
    g.save();
    g.globalAlpha = k;
    g.fillStyle = "rgba(255,255,255,0.88)";
    g.beginPath();
    g.roundRect(36, y, W - 72, 160, 36);
    g.fill();
    g.fillStyle = s.notif.tint ?? "#43c463";
    g.beginPath();
    g.roundRect(64, y + 38, 84, 84, 20);
    g.fill();
    g.fillStyle = "#ffffff";
    g.beginPath();
    g.ellipse(106, y + 78, 26, 21, 0, 0, Math.PI * 2);
    g.fill();
    g.fillStyle = "#111114";
    g.textAlign = "left";
    g.font = F(900, 32);
    g.fillText(s.notif.title, 172, y + 72);
    g.font = F(600, 32);
    g.fillText(s.notif.body, 172, y + 118);
    g.fillStyle = "#6a6a72";
    g.font = F(600, 24);
    g.textAlign = "right";
    g.fillText("now", W - 66, y + 68);
    g.restore();
  }
  if (s.dim) {
    g.fillStyle = `rgba(0,0,0,${s.dim})`;
    g.fillRect(0, 0, W, H);
  }
};

const drawAI = (g: CanvasRenderingContext2D, s: Extract<Screen, { kind: "ai" }>) => {
  const gr = g.createLinearGradient(0, 0, 0, H);
  gr.addColorStop(0, "#0f1020");
  gr.addColorStop(1, "#1c1236");
  g.fillStyle = gr;
  g.fillRect(0, 0, W, H);
  statusBar(g, "3:52", true);
  // the app's mark: a spark
  g.fillStyle = "#b28bff";
  g.save();
  g.translate(W / 2, 190);
  for (let i = 0; i < 4; i++) {
    g.rotate(Math.PI / 2);
    g.beginPath();
    g.moveTo(0, -46);
    g.quadraticCurveTo(6, -6, 46, 0);
    g.quadraticCurveTo(6, 6, 0, 46);
    g.quadraticCurveTo(-6, 6, -46, 0);
    g.quadraticCurveTo(-6, -6, 0, -46);
    g.fill();
  }
  g.restore();
  g.fillStyle = "#ffffff";
  g.font = F(900, 40);
  g.textAlign = "center";
  g.fillText("Photo Magic", W / 2, 290);
  // the source photo, and the result
  const p = q(s.progress, 12);
  const r = q(s.result, 8);
  if (r > 0) {
    photo(g, "abs", 90, 360, W - 180, 700);
    if (r < 1) {
      g.fillStyle = `rgba(255,255,255,${1 - r})`;
      g.beginPath();
      g.roundRect(90, 360, W - 180, 700, 26);
      g.fill();
    }
  } else {
    photo(g, "ribs", 90, 360, W - 180, 700);
    if (p > 0) {
      // a shimmer sweeping down
      const yy = 360 + 700 * p;
      const sg = g.createLinearGradient(0, yy - 120, 0, yy + 20);
      sg.addColorStop(0, "rgba(178,139,255,0)");
      sg.addColorStop(1, "rgba(220,200,255,0.85)");
      g.fillStyle = sg;
      g.fillRect(90, Math.max(360, yy - 120), W - 180, Math.min(140, yy - 360 + 20));
    }
  }
  // the prompt box
  g.fillStyle = "#26233f";
  g.beginPath();
  g.roundRect(50, H - 260, W - 100, 120, 60);
  g.fill();
  g.fillStyle = s.prompt ? "#ffffff" : "#8a86a8";
  g.font = F(700, 38);
  g.textAlign = "left";
  g.fillText(s.prompt || "Describe a change...", 100, H - 186);
  g.fillStyle = "#b28bff";
  g.beginPath();
  g.arc(W - 120, H - 200, 38, 0, Math.PI * 2);
  g.fill();
  g.fillStyle = "#ffffff";
  g.font = F(900, 40);
  g.textAlign = "center";
  g.fillText("→", W - 120, H - 186);
};

const drawGallery = (g: CanvasRenderingContext2D, s: Extract<Screen, { kind: "gallery" }>) => {
  g.fillStyle = "#000000";
  g.fillRect(0, 0, W, H);
  statusBar(g, "3:50", true);
  const d = q(s.del, 10);
  // the photo shrinks and drops into the bin
  const sc = 1 - 0.85 * d;
  const cx = W / 2 + 200 * d;
  const cy = 680 + 520 * d * d;
  g.save();
  g.translate(cx, cy);
  g.rotate(0.6 * d);
  g.scale(sc, sc);
  photo(g, "ribs", -270, -420, 540, 840);
  g.restore();
  // the bar, delete in red
  g.fillStyle = "#1c1c20";
  g.fillRect(0, H - 170, W, 170);
  g.strokeStyle = d > 0 ? "#ff453a" : "#3a82f7";
  g.lineWidth = 6;
  const bx = W / 2 + 200;
  const by = H - 110;
  g.beginPath();
  g.moveTo(bx - 26, by - 30);
  g.lineTo(bx + 26, by - 30);
  g.moveTo(bx - 20, by - 30);
  g.lineTo(bx - 16, by + 28);
  g.lineTo(bx + 16, by + 28);
  g.lineTo(bx + 20, by - 30);
  g.moveTo(bx - 10, by - 40);
  g.lineTo(bx + 10, by - 40);
  g.stroke();
  if (d > 0 && d < 0.6) {
    g.fillStyle = "rgba(40,40,46,0.96)";
    g.beginPath();
    g.roundRect(60, H - 420, W - 120, 200, 30);
    g.fill();
    g.fillStyle = "#ff453a";
    g.font = F(800, 40);
    g.textAlign = "center";
    g.fillText("Delete Photo", W / 2, H - 304);
  }
};

const drawContact = (g: CanvasRenderingContext2D, s: Extract<Screen, { kind: "contact" }>) => {
  g.fillStyle = "#f2f2f7";
  g.fillRect(0, 0, W, H);
  statusBar(g, "3:58", false);
  const k = q(s.k);
  if (s.stage === "card") {
    // the contact: a big photo of you, older and ripped, named Me
    avatar(g, "me", W / 2, 420, 200 + 30 * k);
    g.fillStyle = "#111114";
    g.textAlign = "center";
    g.font = F(900, 110);
    g.fillText(s.name, W / 2, 790);
    g.fillStyle = "#8a8a92";
    g.font = F(700, 34);
    g.fillText("my number", W / 2, 850);
    g.fillStyle = "#ffffff";
    g.beginPath();
    g.roundRect(50, 920, W - 100, 140, 26);
    g.fill();
    g.fillStyle = "#8a8a92";
    g.font = F(600, 28);
    g.textAlign = "left";
    g.fillText("mobile", 90, 975);
    g.fillStyle = BLUE;
    g.font = F(700, 40);
    g.fillText(NUMBER, 90, 1030);
    return;
  }
  // a new contact
  g.fillStyle = BLUE;
  g.font = F(600, 32);
  g.textAlign = "left";
  g.fillText("Cancel", 40, 160);
  g.textAlign = "right";
  g.font = F(800, 32);
  g.fillText("Done", W - 40, 160);
  g.fillStyle = "#111114";
  g.textAlign = "center";
  g.font = F(800, 34);
  g.fillText("New Contact", W / 2, 160);
  avatar(g, "unknown", W / 2, 330, 110);
  g.fillStyle = "#ffffff";
  g.beginPath();
  g.roundRect(40, 500, W - 80, 220, 24);
  g.fill();
  g.fillStyle = "#111114";
  g.font = F(700, 38);
  g.textAlign = "left";
  g.fillText(s.name, 80, 580);
  g.fillStyle = "#e0e0e6";
  g.fillRect(80, 612, W - 160, 2);
  g.fillStyle = BLUE;
  g.fillText(NUMBER, 80, 680);
  if (s.stage === "exists") {
    g.fillStyle = `rgba(0,0,0,${0.35 * k})`;
    g.fillRect(0, 0, W, H);
    const sc = 0.8 + 0.2 * (1 - Math.pow(1 - k, 3));
    g.save();
    g.translate(W / 2, 760);
    g.scale(sc, sc);
    g.globalAlpha = k;
    g.fillStyle = "rgba(250,250,252,0.98)";
    g.beginPath();
    g.roundRect(-270, -170, 540, 340, 36);
    g.fill();
    g.fillStyle = "#111114";
    g.textAlign = "center";
    g.font = F(900, 40);
    g.fillText("Contact already exists", 0, -70);
    g.font = F(600, 30);
    g.fillStyle = "#4a4a52";
    g.fillText("This number is saved as", 0, -10);
    g.fillStyle = "#111114";
    g.font = F(900, 40);
    g.fillText("“Me”", 0, 50);
    g.fillStyle = "#d9d9de";
    g.fillRect(-270, 96, 540, 2);
    g.fillStyle = BLUE;
    g.font = F(800, 34);
    g.fillText("View", 0, 148);
    g.restore();
  }
};

/** The screen's texture (cached per look). */
export const screenTex = (s: Screen): THREE.Texture => {
  const key = "screen|" + JSON.stringify(s, (_k, v) => (typeof v === "number" ? Math.round(v * 40) / 40 : v));
  return canvasTex(key, W, H, (g) => {
    if (s.kind === "chat") drawChat(g, s);
    else if (s.kind === "lock") drawLock(g, s);
    else if (s.kind === "ai") drawAI(g, s);
    else if (s.kind === "gallery") drawGallery(g, s);
    else drawContact(g, s);
  }, { mip: false });
};

// --------------------------------------------------------------------------------------- the hero phone
const PW = 0.36;
const PH = 0.74;
const body = new RoundedBoxGeometry(PW, PH, 0.035, 6, 0.055);
const screenGeo = (() => {
  // the screen: a rounded rectangle
  const sh = new THREE.Shape();
  const w = PW - 0.024;
  const h = PH - 0.024;
  const r = 0.045;
  sh.moveTo(-w / 2 + r, -h / 2);
  sh.lineTo(w / 2 - r, -h / 2);
  sh.quadraticCurveTo(w / 2, -h / 2, w / 2, -h / 2 + r);
  sh.lineTo(w / 2, h / 2 - r);
  sh.quadraticCurveTo(w / 2, h / 2, w / 2 - r, h / 2);
  sh.lineTo(-w / 2 + r, h / 2);
  sh.quadraticCurveTo(-w / 2, h / 2, -w / 2, h / 2 - r);
  sh.lineTo(-w / 2, -h / 2 + r);
  sh.quadraticCurveTo(-w / 2, -h / 2, -w / 2 + r, -h / 2);
  const g = new THREE.ShapeGeometry(sh, 8);
  const p = g.attributes.position;
  const uv = g.attributes.uv;
  for (let i = 0; i < p.count; i++) uv.setXY(i, p.getX(i) / w + 0.5, p.getY(i) / h + 0.5);
  return g;
})();

/** The phone up close (0.36 x 0.74 units), in a hand: a thumb, fingers round the side. */
export const HeroPhone: React.FC<{ screen: Screen; pos?: [number, number, number]; rot?: [number, number, number]; thumb?: [number, number, number]; buzz?: number; light?: number; hand?: boolean }> = ({ screen, pos = [0, 0, 0], rot = [0, 0, 0], thumb, buzz = 0, light = 1, hand = true }) => {
  const jig = buzz > 0 ? Math.sin(buzz * 90) * 0.012 * buzz : 0;
  const skin = toon("#f4f2ee");
  return (
    <group position={[pos[0] + jig, pos[1], pos[2]]} rotation={new THREE.Euler(rot[0], rot[1], rot[2] + jig * 2, "YXZ")}>
      <mesh geometry={body} material={gloss("#17171d", 0.22)} castShadow />
      <mesh geometry={screenGeo} position={[0, 0, 0.0181]} material={flat("#ffffff", 0.8 * light, { map: screenTex(screen) })} />
      {/* the side buttons */}
      <mesh position={[PW / 2 + 0.002, 0.18, 0]} material={gloss("#2a2a32", 0.3)}>
        <boxGeometry args={[0.008, 0.08, 0.014]} />
      </mesh>
      {hand ? (
        <group>
          {/* fingers round the left edge, the palm behind */}
          {[0, 1, 2, 3].map((i) => (
            <mesh key={i} position={[-PW / 2 - 0.004, -0.06 - i * 0.075, 0.004]} scale={[0.036, 0.034, 0.03]} material={skin}>
              <sphereGeometry args={[1, 14, 10]} />
            </mesh>
          ))}
          <mesh position={[0.03, -0.2, -0.055]} scale={[0.2, 0.2, 0.05]} material={skin}>
            <sphereGeometry args={[1, 18, 12]} />
          </mesh>
          {/* the thumb, from the bottom right */}
          {(() => {
            const tp = thumb ?? [0.11, -0.25, 0.04];
            const base = new THREE.Vector3(PW / 2 + 0.03, -PH / 2 + 0.05, -0.01);
            const tip = new THREE.Vector3(...tp);
            const mid = base.clone().lerp(tip, 0.5);
            const len = base.distanceTo(tip);
            const qq = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), tip.clone().sub(base).normalize());
            return (
              <group>
                <mesh position={mid} quaternion={qq} material={skin}>
                  <capsuleGeometry args={[0.034, len, 6, 12]} />
                </mesh>
              </group>
            );
          })()}
        </group>
      ) : null}
      {/* the screen's light on whatever is in front */}
      <pointLight position={[0, 0, 0.6]} intensity={0.05 * light} distance={0.6} decay={2} color="#cfe0ff" />
    </group>
  );
};
