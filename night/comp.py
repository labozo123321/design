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
RC = [p[2] for p in PARTS[:5]] + ["#ff8a2a", "#ff5cae", "#ffcf4a"]   # the colour of each ring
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
    """everything that shines: the nest of rings, the ball and its tail, sparks"""
    G = np.zeros((RH, RW, 3), np.float32); K = ball.inside(bt); x, y, k, since = ball.at(min(bt, OUT)); out = bt - ball.q_(OUT); F_ = ball.force(k); hit = math.exp(-since / .20) * F_ if out < 0 else 0; c = np.float32(rgb(RC[K]))
    hush = np.clip((bt - HUSH) / .3, 0, 1) * (1 - np.clip((bt - DROP + .05) / .05, 0, 1)); fade = 1 - np.clip((bt - LAST - .9) / .7, 0, 1); beat = math.exp(-(bt % 1) / .28)
    v = (bt - ball.q_(BREAKS[K - 1])) / 1.5 if K else 9.0      # since it got into this one
    door = ball.TH[ball.HITS.index(BREAKS[K - 1])] if K else 0.0; off = lambda a: np.abs((RA - a + np.pi) % (2 * np.pi) - np.pi); th = ball.TH[k]

    def ring(r, ag, gp, wd, rgb_, alpha, white, bump=0.0):
        """one hoop with rounded ends at its opening"""
        q = np.abs(RR - r - bump); edge = q - wd; capd = np.minimum(np.hypot(RX - r * math.cos(ag + gp), RY - r * math.sin(ag + gp)), np.hypot(RX - r * math.cos(ag - gp), RY - r * math.sin(ag - gp))) - wd
        a = np.where((off(ag) > gp) if gp > 0 else True, np.clip(.5 - edge / 1.3, 0, 1), np.clip(.5 - capd / 1.3, 0, 1)) * alpha; core = np.clip(.5 - (q - wd * .42) / 2.2, 0, 1) * (a > 0); w = np.clip(.10 * np.minimum(1, white * 9) + .62 * core * np.minimum(1, white * 9) + white - .1, 0, 1)[..., None]
        G[:] = np.maximum(G, a[..., None] * (rgb_ * (1 - w) + w))
    # the ones still to come: thin, in their own colour, breathing with the beat
    for j in range(len(RC) - 1, K, -1):
        s = ball.seen(j, bt)
        if s > 0: ring(ball.size(j, bt), ball.gap_of(j, bt), ball.GAP[j], 3.0 + .8 * beat, lin(rgb(RC[j])), (.40 + .16 * beat) * s * (1 - .75 * hush) * fade, 0.0)
    # the one it has just left: the opening runs all the way round while it melts into the next
    if K and v < 1:
        e = 1 - (1 - v) ** 2.4; r0 = ball.size(K - 1, bt); ag, gp = ball.gap_of(K - 1, bt), ball.GAP[K - 1]; ring(r0 + (ball.size(K, bt) - r0) * e, ag, gp + (np.pi - gp) * min(1, e * 1.02), 8.0 * (1 - .6 * v), lin(rgb(RC[K - 1])) * (1 - v) + lin(c) * v, (1 - v) ** .8, .1 + .6 * math.exp(-v / .12))
    # the one it is in: it catches light where the ball came through, and the light runs round both ways
    gp = ball.GAP[K] * (1 if out < 0 else max(0, 1 - out / .35)); lit = np.clip((-.1 + 4.3 * (1 - (1 - min(1, v)) ** 2.2) - off(door)) / .55, 0, 1) if v < 1 else np.float32(1)
    e = off(th); heat = np.exp(-(e / .50) ** 2) * math.exp(-since / .30) * F_ if out < 0 else np.float32(math.exp(-out / .5)); bump = 15 * F_ * math.exp(-since / .16) * math.cos(since * 13) * np.exp(-(e / .42) ** 2) if out < 0 else 0.0
    front = np.exp(-((lit - .5) / .28) ** 2) * (1 - v) if v < 1 else 0.0
    ring(ball.size(K, bt), ball.gap_of(K, bt), gp, 3.0 + (5.6 + 2.6 * hit) * lit, lin(c), (.45 + .55 * lit) * (1 - .66 * hush) * fade, np.clip(.1 * lit + .75 * heat + .8 * front, 0, 1), bump)
    G *= 1 + .35 * min(1, hit)
    # shock: a thin ring runs out from the wall when a new layer lands
    for j, p in enumerate(BREAKS):
        u = (bt - ball.q_(p)) / 1.3
        if 0 <= u < 1: q = ball.size(j + 1, bt) + (560 if p == DROP else 300) * (1 - (1 - u) ** 2.2); G += (np.clip(1 - np.abs(RR - q) / (2 + 9 * (1 - u)), 0, 1) * (1 - u) ** 1.5 * .8)[..., None] * lin(rgb(RC[j + 1]), .35)
    if 0 <= out < 1.3: u = out / 1.3; q = ball.radius(bt) + 900 * (1 - (1 - u) ** 2); G += (np.clip(1 - np.abs(RR - q) / (3 + 12 * (1 - u)), 0, 1) * (1 - u) ** 1.5)[..., None] * lin(c, .5)
    # the ball and where it has been
    def pos(b):
        if b < ball.q_(OUT): q = ball.at(max(0, b)); return q[0], q[1]
        o = (b - ball.q_(OUT)) * BEAT; ra = ball.radius(OUT); return (ra + 1500 * o) * math.cos(ball.OUTA), (ra + 1500 * o) * math.sin(ball.OUTA) - 500 * o * o
    n = 46
    for j in range(n, 0, -1):
        b = bt - j / n * .95
        if b < 0: continue
        px, py = pos(b); u = 1 - j / n; blob(G, px, py, 2.5 + (ball.RB - 4) * u ** 1.3, lin(c, .15 + .35 * u) * (.10 + .75 * u ** 1.8) * (1 - .6 * hush), 3)
    px, py = pos(bt); blob(G, px, py, ball.RB * (1 + .12 * min(1.3, hit)), (1.35, 1.35, 1.35), 1.3)
    # sparks off the wall
    for i in range(max(0, k - 2), k + 1):
        a_ = (bt - ball.TQ[i]) * BEAT; fo = ball.force(i)
        if 0 <= a_ < .55:
            g = np.random.default_rng(i * 13 + 5); big = fo > 1.5; m = 34 if big else int(5 + 12 * fo); t0 = ball.TH[i]; rr = ball.TR[i] + 12; nx, ny = math.cos(t0), math.sin(t0)
            for _ in range(m):
                vv, w, sz = g.uniform(180, 620) * (1.5 if big else .7 + .4 * fo), g.normal(0, .75), g.uniform(2.0, 4.6); ca, sa = math.cos(w), math.sin(w); vx, vy = -(nx * ca - ny * sa) * vv, -(nx * sa + ny * ca) * vv; u = a_ / .55; t_ = (1 - math.exp(-4 * a_)) / 4; blob(G, rr * nx + vx * t_, rr * ny + vy * t_ - 420 * a_ * a_, sz * (1 - u) + .4, lin(c, .55) * (1 - u) * 1.1)
    # and off the whole ring when it breaks
    for when, rr, m in ((ball.q_(BREAKS[K - 1]), ball.size(K - 1, bt), 60) if K else (99, 0, 0), (ball.q_(OUT), ball.radius(OUT), 110)):
        a_ = (bt - when) * BEAT
        if 0 <= a_ < .75:
            g = np.random.default_rng(99 + int(when)); cc = lin(rgb(RC[K - 1]) if when < OUT - 1 else c, .5)
            for _ in range(m):
                t = g.uniform(-np.pi, np.pi); vv = g.uniform(120, 900) * (1 if m > 60 else .62); u = a_ / .75; t_ = (1 - math.exp(-3 * a_)) / 3; sz = g.uniform(2, 5.5); blob(G, math.cos(t) * (rr + vv * t_), math.sin(t) * (rr + vv * t_) - 300 * a_ * a_, sz * (1 - u) + .4, cc * (1 - u) * 1.2)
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
    tx, hx = PARTS[k][1], PARTS[k][2]; m = label(tx, hx); e = u * BEAT; z = 1 + .55 * math.exp(-e / .055) + .030 * math.exp(-(bt % 1) / .25) + sum(.10 * math.exp(-(bt - p) / .22) for p in (42, 50) if bt >= p); z = min(z, 1030 / np.ptp(np.flatnonzero(m.max(0) > .02))); op = min(1, (e + .02) / .05) * (1 - np.clip((bt - LAST - .9) / .6, 0, 1))
    if HUSH <= bt < DROP: op *= max(.0, 1 - (bt - HUSH) / .5)
    if op > 0:
        M = np.float32([[z, 0, CX * (1 - z)], [0, z, 130 * (1 - z)]]); q = cv2.warpAffine(m, M, (W, 260), flags=cv2.INTER_LINEAR if z > 1.001 else cv2.INTER_NEAREST) * op; y0 = 5; sh = cv2.GaussianBlur(q, (0, 0), 9)[..., None]; hl = cv2.GaussianBlur(q, (0, 0), 20)[..., None]; r = a[y0:y0 + 260]; r = r * (1 - .55 * sh); r = 1 - (1 - r) * (1 - hl * lin(rgb(hx)) * .75); f = math.exp(-e / .12); col = np.float32(rgb(hx)) * (1 - .35 - .65 * f) + (.35 + .65 * f); a[y0:y0 + 260] = r * (1 - q[..., None]) + col * q[..., None]
    fl = .0
    for p, v in ((MEL, .10), (DRU, .16), (BAS, .24), (DROP, .55), (42, .12), (50, .12), (58, .12), (LAST, .28)):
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
