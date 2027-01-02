"""Rendered frames -> finished picture: bloom, grade, the ring and the ball drawn at full size on the beat, the name of each layer, then the sound.
   python3 comp.py FRAMES_DIR OUT.mp4 [--part i/n] | --still f,f,f OUTDIR"""
import argparse, math, os, subprocess
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from script import *
import ball
cv2.setNumThreads(2)
HERE = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920; CX, CY = 540, 560
GA, GP = ball.gap, ball.GAP
YY, XX = np.mgrid[0:H, 0:W].astype(np.float32); SHADE = (1 - np.clip((((XX / W - .5) / .78) ** 2 + ((YY / H - .52) / .84) ** 2), 0, 1.4) ** 1.8 * .30)[..., None]
RW, RH = W, 1120                                   # everything that glows lives in the top part of the picture
RX, RY = np.meshgrid(np.arange(RW, dtype=np.float32) - CX, CY - np.arange(RH, dtype=np.float32)); RR = np.hypot(RX, RY); RA = np.arctan2(RY, RX)


def lin(c, w=0.0): c = np.float32(c) ** 1.6; return c + (1 - c) * w


def seg(a, b):
    """distance of every pixel to a line from a to b, and how far along it"""
    ax, ay = a; dx, dy = b[0] - ax, b[1] - ay; L = dx * dx + dy * dy + 1e-6; return ax, ay, dx, dy, L


def blob(G, x, y, r, col, soft=1.2):
    """a disc with a clean edge"""
    px, py = CX + x, CY - y; q = int(r + 4); x0, x1, y0, y1 = max(0, int(px) - q), min(RW, int(px) + q + 1), max(0, int(py) - q), min(RH, int(py) + q + 1)
    if x0 >= x1 or y0 >= y1: return
    d = np.hypot(RX[y0:y1, x0:x1] - x, RY[y0:y1, x0:x1] - y); G[y0:y1, x0:x1] = np.maximum(G[y0:y1, x0:x1], np.clip((r - d) / soft + .5, 0, 1)[..., None] * np.float32(col))


def light_layer(bt):
    """(glow source, how much of the picture it hides): the ring, the ball and its tail, sparks"""
    G = np.zeros((RH, RW, 3), np.float32); c = np.float32(tint(bt)); R = ball.radius(bt); ag = ball.gap(bt); x, y, k, since = ball.at(min(bt, OUT)); hit = math.exp(-since / .22) if bt < OUT else 0; out = bt - OUT
    hush = np.clip((bt - HUSH) / .3, 0, 1) * (1 - np.clip((bt - DROP + .05) / .05, 0, 1)); fade = 1 - np.clip((bt - LAST - .9) / .7, 0, 1)
    gp = ball.GAP * (1 if out < 0 else max(0, 1 - out / .35))  # once the ball is out, the O closes
    d = np.abs((RA - ag + np.pi) % (2 * np.pi) - np.pi); wd = 8.5 + 3.5 * hit
    bump = 0
    if bt < OUT:  # the wall gives way a little where it is struck
        th = ball.TH[k]; e = np.abs((RA - th + np.pi) % (2 * np.pi) - np.pi); bump = 15 * math.exp(-since / .16) * math.cos(since * 13) * np.exp(-(e / .42) ** 2); heat = np.exp(-(e / .55) ** 2) * math.exp(-since / .35)
    else: heat = np.float32(math.exp(-out / .5))
    edge = np.abs(RR - R - bump) - wd; capd = np.hypot(RX - R * np.cos(ag + gp), RY - R * np.sin(ag + gp)); capd = np.minimum(capd, np.hypot(RX - R * np.cos(ag - gp), RY - R * np.sin(ag - gp))) - wd
    a = np.where((d > gp) if gp > 0 else True, np.clip(.5 - edge / 1.3, 0, 1), np.clip(.5 - capd / 1.3, 0, 1)) * (1 - .72 * hush) * fade
    core = np.clip(.5 - (np.abs(RR - R - bump) - wd * .42) / 2.2, 0, 1) * (a > 0); mixw = np.clip(.10 + .62 * core + .8 * heat, 0, 1)[..., None]
    G += a[..., None] * (lin(c) * (1 - mixw) + mixw) * np.float32(1.0 + .5 * hit)[None]
    # shock: a thin ring runs out from the wall when a new layer lands
    for i, (p, _, h) in enumerate(PARTS[1:5], 1):
        u = (bt - p) / 1.3
        if 0 <= u < 1: q = R + (560 if p == DROP else 300) * (1 - (1 - u) ** 2.2); G += (np.clip(1 - np.abs(RR - q) / (2 + 9 * (1 - u)), 0, 1) * (1 - u) ** 1.5 * .9)[..., None] * lin(rgb(h), .35)
    if 0 <= out < 1.3: u = out / 1.3; q = R + 900 * (1 - (1 - u) ** 2); G += (np.clip(1 - np.abs(RR - q) / (3 + 12 * (1 - u)), 0, 1) * (1 - u) ** 1.5)[..., None] * lin(c, .5)
    # the ball and where it has been
    def pos(b):
        if b < OUT: q = ball.at(max(0, b)); return q[0], q[1]
        o = (b - OUT) * BEAT; ra = ball.radius(OUT); return (ra + 1500 * o) * math.cos(ball.OUTA), (ra + 1500 * o) * math.sin(ball.OUTA) - 500 * o * o
    n = 46
    for j in range(n, 0, -1):
        b = bt - j / n * 1.15
        if b < 0: continue
        px, py = pos(b); u = 1 - j / n; blob(G, px, py, 2.5 + (ball.RB - 4) * u ** 1.3, lin(c, .15 + .35 * u) * (.10 + .75 * u ** 1.8) * (1 - .6 * hush), 3)
    px, py = pos(bt); sq = .16 * hit; r = ball.RB * (1 + sq * .6); blob(G, px, py, r, (1.35, 1.35, 1.35), 1.3)
    # sparks off the wall
    for i in range(max(0, k - 4), k + 1):
        a_ = (bt - HITS[i]) * BEAT
        if 0 <= a_ < .55:
            g = np.random.default_rng(i * 13 + 5); big = any(abs(HITS[i] - p[0]) < .01 for p in PARTS[1:]); m = 34 if big else 11; th = ball.TH[i]; rr = ball.radius(HITS[i]) - 8; nx, ny = math.cos(th), math.sin(th)
            for _ in range(m):
                v, w, sz = g.uniform(180, 620) * (1.5 if big else 1), g.normal(0, .75), g.uniform(2.0, 4.6); ca, sa = math.cos(w), math.sin(w); vx, vy = -(nx * ca - ny * sa) * v, -(nx * sa + ny * ca) * v; u = a_ / .55; t_ = (1 - math.exp(-4 * a_)) / 4; blob(G, rr * nx + vx * t_, rr * ny + vy * t_ - 420 * a_ * a_, sz * (1 - u) + .4, lin(c, .55) * (1 - u) * 1.1)
    if 0 <= out < 3:
        g = np.random.default_rng(99); a_ = out * BEAT; rr = ball.radius(OUT)
        for _ in range(110):
            t = g.uniform(-np.pi, np.pi); v = g.uniform(120, 900); u = a_ / .75; t_ = (1 - math.exp(-3 * a_)) / 3; sz = g.uniform(2, 5.5)
            if u < 1: blob(G, math.cos(t) * (rr + v * t_), math.sin(t) * (rr + v * t_) - 300 * a_ * a_, sz * (1 - u) + .4, lin(c, .5) * (1 - u) * 1.2)
    return G


_F = {}


def font(px): return _F.setdefault(px, ImageFont.truetype(os.path.join(HERE, "fonts", "Anton.ttf"), px))


_L = {}


def label(tx, c):
    """(alpha, glow) once"""
    if tx not in _L:
        s = tx.replace("\n", " "); px = 118
        while font(px).getlength(s) > 900: px -= 2
        q = 3; im = Image.new("L", (W * q, 260 * q), 0); ImageDraw.Draw(im).text((W * q / 2, 130 * q), s, font=ImageFont.truetype(os.path.join(HERE, "fonts", "Anton.ttf"), px * q), fill=255, anchor="mm"); _L[tx] = np.asarray(im.resize((W, 260), Image.LANCZOS), np.float32) / 255
    return _L[tx]


def frame(im, n, ma=None):
    bt = n / FB; k, u = part(bt); c = np.float32(tint(bt)); im = im.convert("RGB").resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.5, 60, 1)); a = np.asarray(im, np.float32) / 255
    s = cv2.resize(np.clip((a - .58) / .42, 0, 1) ** 1.3, (W // 4, H // 4), interpolation=cv2.INTER_AREA); g = .22 * cv2.GaussianBlur(s, (0, 0), 4) + .26 * cv2.GaussianBlur(s, (0, 0), 16) + .16 * cv2.GaussianBlur(s, (0, 0), 48); a = 1 - (1 - a) * (1 - np.clip(cv2.resize(g, (W, H), interpolation=cv2.INTER_CUBIC), 0, 1))
    a = a * SHADE; lum = a.mean(-1, keepdims=True); a = np.clip(lum + (a - lum) * 1.14, 0, 1); a = a * .80 + .20 * (a * a * (3 - 2 * a))
    dark = np.clip((bt - LAST - .7) / 1.0, 0, 1); a *= 1 - .85 * dark
    G = light_layer(bt); F = np.zeros((H // 4, W // 4, 3), np.float32); F[:RH // 4] = cv2.resize(np.minimum(G, 1.6), (W // 4, RH // 4), interpolation=cv2.INTER_AREA)
    pul = 1 + .45 * math.exp(-(bt % 1) / .4); gl = (1.0 * cv2.GaussianBlur(F, (0, 0), 3) + 1.1 * cv2.GaussianBlur(F, (0, 0), 10) + 1.7 * cv2.GaussianBlur(F, (0, 0), 34)) * pul; gl = cv2.resize(gl, (W, H), interpolation=cv2.INTER_CUBIC); gl = np.maximum(gl, 0) * .95
    if ma is not None: gl = gl * (1 - .72 * (np.asarray(ma.getchannel("A").resize((W, H), Image.BILINEAR), np.float32) / 255)[..., None])
    a = 1 - (1 - a) * np.exp(-gl)
    if ma is not None:  # he stands in front of it: the light only spills round his edges
        q = np.asarray(ma.getchannel("A").resize((W, H), Image.LANCZOS), np.float32)[:RH, :, None] / 255; G = G * (1 - q)
    al = np.clip(G.max(-1), 0, 1)[..., None]; a[:RH] = np.maximum(a[:RH], a[:RH] * (1 - al) + np.clip(G, 0, 1) * 1.0)
    # the name of the layer: it lands on its beat
    tx, hx = PARTS[k][1], PARTS[k][2]; m = label(tx, hx); e = u * BEAT; z = 1 + .55 * math.exp(-e / .055) + .030 * math.exp(-(bt % 1) / .25); op = min(1, (e + .02) / .05) * (1 - np.clip((bt - LAST - .9) / .6, 0, 1))
    if HUSH <= bt < DROP: op *= max(.0, 1 - (bt - HUSH) / .5)
    if op > 0:
        M = np.float32([[z, 0, CX * (1 - z)], [0, z, 130 * (1 - z)]]); q = cv2.warpAffine(m, M, (W, 260), flags=cv2.INTER_LINEAR if z > 1.001 else cv2.INTER_NEAREST) * op; y0 = 5; sh = cv2.GaussianBlur(q, (0, 0), 9)[..., None]; hl = cv2.GaussianBlur(q, (0, 0), 20)[..., None]; r = a[y0:y0 + 260]; r = r * (1 - .55 * sh); r = 1 - (1 - r) * (1 - hl * lin(rgb(hx)) * .75); f = math.exp(-e / .12); col = np.float32(rgb(hx)) * (1 - .35 - .65 * f) + (.35 + .65 * f); a[y0:y0 + 260] = r * (1 - q[..., None]) + col * q[..., None]
    fl = .0
    for p, v in ((MEL, .10), (DRU, .16), (BAS, .24), (DROP, .55), (LAST, .28)):
        if bt >= p - 1e-6: fl = max(fl, v * math.exp(-(bt - p) * BEAT / .07))
    a += (1 - a) * fl * lin(c, .6); gr = np.random.default_rng(n % 7).normal(0, .007, (H // 2, W // 2)).astype(np.float32); a += np.repeat(np.repeat(gr, 2, 0), 2, 1)[..., None] * (1 - a); return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype("uint8"))


if __name__ == "__main__":
    p = argparse.ArgumentParser(); p.add_argument("frames"); p.add_argument("out"); p.add_argument("--part", default="0/1"); p.add_argument("--still", default=""); p.add_argument("--mask", default=""); p = p.parse_args(); i, n = map(int, p.part.split("/"))
    op_ = lambda f: Image.open(f"{p.frames}/{f:04d}.png"); ms_ = lambda f: Image.open(f"{p.mask}/{f:04d}.png") if p.mask else None
    if p.still:
        os.makedirs(p.out, exist_ok=True)
        for f in map(int, p.still.split(",")): frame(op_(f), f, ms_(f)).save(f"{p.out}/{f:04d}.png")
    else:
        x = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-threads", "2", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", p.out], stdin=subprocess.PIPE)
        for f in range(TOTAL * i // n, TOTAL * (i + 1) // n): x.stdin.write(frame(op_(f), f, ms_(f)).tobytes())
        x.stdin.close(); assert x.wait() == 0
