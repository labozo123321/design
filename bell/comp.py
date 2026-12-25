"""Rendered frames -> finished picture: glow, grade, a little grain; word captions, the card and the vote.
   python3 comp.py FRAMES_DIR OUT_DIR [--rough STEP] [--part i/n] [--stills f1,f2]
"""
import argparse, json, math, os, re, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, "timeline.json")))
W, H, FPS = 1080, 1920, TL["fps"]
SH, L, WORDS = TL["shots"], TL["lines"], TL["words"]
START = {k: v["start"] for k, v in SH.items()}
WHT, GOLD, BLUE, PINK = (255, 255, 255), (255, 200, 64), (150, 214, 255), (255, 190, 168)
KEY = set("giant asleep bell down father three went never ring missed birthdays king sleep melt dinner best hills stood ran hammer no head stopped holding door shut other rang back short ones".split())


def F(px, w=700):
    f = ImageFont.truetype(os.path.join(HERE, "fonts", "Fredoka.ttf"), px)
    f.set_variation_by_axes([w, 100] if len(f.get_variation_axes()) == 2 else [w])
    return f


def ease(u):
    u = max(0., min(1., u))
    return u * u * (3 - 2 * u)


# ------------------------------------------------------------------------------------------ captions
def chunks():
    """one to three words at a time, on the beat they are said"""
    out, cur = [], []

    def flush():
        nonlocal cur
        if cur:
            out.append(cur)
        cur = []
    for w in WORDS:
        t = " ".join(q["w"] for q in cur)
        if cur and (w["line"] != cur[0]["line"] or len(cur) >= 3 or len(t) + 1 + len(w["w"]) > 15 or re.search(r"[.?!,]$", cur[-1]["w"]) or w["s"] - cur[-1]["e"] > .28):
            flush()
        cur.append(w)
    flush()
    r = []
    for i, c in enumerate(out):
        nx = out[i + 1][0]["s"] if i + 1 < len(out) else 1e9
        r.append((c, c[0]["s"] - .04, min(nx - .04, c[-1]["e"] + .40)))
    return r


CH = chunks()
LOWER = dict(s02=1530, s34a=1560, s40=1540)  # shots where the usual height would cover a face
CACHE = {}


def outlined(words, px, cols, stroke=13, gap=None):
    """bold round letters, a thick black edge, a soft shadow"""
    k = ("out", tuple(words), px, tuple(cols), stroke)
    if k not in CACHE:
        q = 2
        f = F(px * q)
        sp = f.getlength(" ")
        ws = [f.getlength(w) for w in words]
        tw = sum(ws) + sp * (len(ws) - 1)
        im = Image.new("RGBA", (int(tw) + 120 * q, int(px * 1.9) * q), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        y = im.height / 2
        for ps in range(2):
            x = 60 * q
            for w, l_, c in zip(words, ws, cols):
                if ps == 0:
                    d.text((x, y), w, font=f, fill=(12, 8, 14, 255), anchor="lm", stroke_width=stroke * q, stroke_fill=(12, 8, 14, 255))
                else:
                    d.text((x, y), w, font=f, fill=(*c, 255), anchor="lm")
                x += l_ + sp
        a = im.getchannel("A")
        sh = Image.new("RGBA", im.size, (0, 0, 0, 0))
        sh.putalpha(a.filter(ImageFilter.GaussianBlur(9 * q)).point(lambda v: int(v * .55)))
        o = Image.new("RGBA", im.size, (0, 0, 0, 0))
        o.alpha_composite(sh, (0, 8 * q)); o.alpha_composite(im)
        CACHE[k] = o.resize((im.width // q, im.height // q), Image.LANCZOS)
    return CACHE[k]


def paste(base, im, x, y, a=1.0):
    if a <= 0:
        return
    if a < 1:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    base.paste(im, (int(round(x)), int(round(y))), im)


def centre(base, im, y, a=1.0, x=W / 2, s=1.0):
    if s != 1.0:
        im = im.resize((max(1, int(im.width * s)), max(1, int(im.height * s))), Image.BICUBIC)
    paste(base, im, x - im.width / 2, y - im.height / 2, a)


def caption(im, t):
    for c, a, b in CH:
        if a <= t < b:
            words = [w["w"] for w in c]
            who = c[0]["who"]
            base = dict(giant=BLUE, wren=PINK).get(who, WHT)
            cols = [GOLD if re.sub(r"[^a-z']", "", w.lower()) in KEY and who != "giant" else base for w in words]
            px = 92 if who == "giant" else 84
            n = F(px).getlength(" ".join(words))
            if n > 900:
                px = int(px * 900 / n)
            u = min(1, (t - a) / .11)
            centre(im, outlined(words, px, cols), LOWER.get(max((k for k in START if START[k] <= (a + .06) * FPS), key=START.get), 1290), min(1, .35 + u), s=.80 + .20 * (1 - (1 - u) ** 3) + .05 * math.sin(math.pi * u))
            return


# ---------------------------------------------------------------------------------------------- the card
def thumb(frames, shot, frac, box, size):
    k = ("thumb", shot)
    if k not in CACHE:
        n = SH[shot]["frames"]
        fs = sorted(int(x[:4]) for x in os.listdir(f"{frames}/{shot}") if re.match(r"\d{4}\.png$", x))
        f = min(fs, key=lambda a: abs(a - frac * n))
        im = Image.open(f"{frames}/{shot}/{f:04d}.png").convert("RGB")
        w, h = im.size
        im = im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h))).resize(size, Image.LANCZOS)
        im = Image.fromarray((np.clip(finish(np.asarray(im, np.float32) / 255, 0, False), 0, 1) * 255).astype("uint8"))
        m = Image.new("L", (size[0] * 2, size[1] * 2), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width - 1, m.height - 1), 64, fill=255)
        o = Image.new("RGBA", (size[0] + 20, size[1] + 20), (0, 0, 0, 0))
        ImageDraw.Draw(o).rounded_rectangle((0, 0, o.width - 1, o.height - 1), 42, fill=(255, 255, 255, 255))
        im.putalpha(m.resize(size, Image.LANCZOS))
        o.alpha_composite(im, (10, 10))
        CACHE[k] = o
    return CACHE[k]


def vote(im, t, frames):
    u = lambda t0, n=.30: ease((t - t0) / n)
    pop = lambda t0: .80 + .20 * u(t0) + .06 * math.sin(math.pi * u(t0))
    centre(im, outlined(["PART", "ONE"], 116, [GOLD, GOLD], 15), 285, u(.05), s=pop(.05))
    A = thumb(frames, "s39", .52, (.0, .22, 1.0, .85), (450, 510))
    B = thumb(frames, "s34a", .55, (.04, .24, .96, .82), (450, 510))
    for x, th, c, l1, l2, t0, col in ((285, A, "A", "Open", "the door", .55, GOLD), (795, B, "B", "Hold it", "shut", .85, BLUE)):
        centre(im, th, 800, u(t0), x, pop(t0))
        centre(im, outlined([c], 170, [col], 16), 560, u(t0 + .10), x, pop(t0 + .10))
        centre(im, outlined(l1.split(), 72, [WHT] * len(l1.split()), 11), 1120, u(t0 + .15), x)
        centre(im, outlined(l2.split(), 72, [WHT] * len(l2.split()), 11), 1202, u(t0 + .15), x)
    k = 1 + .025 * math.sin(max(0, t - 1.7) * 6)
    centre(im, outlined(["Comment", "A", "or", "B"], 96, [WHT, GOLD, WHT, BLUE], 14), 1400, u(1.3), s=pop(1.3) * k)


# ---------------------------------------------------------------------------------------------- look
VG = None


def blur(x, r):
    im = Image.fromarray((np.clip(x, 0, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(r))
    return np.asarray(im, np.float32) / 255


def finish(x, f, full=True):
    """strong soft glow round every light, richer colour, clean shadows"""
    global VG
    h, w = x.shape[:2]
    q = np.asarray(Image.fromarray((np.clip(x, 0, 1) * 255).astype("uint8")).resize((w // 4, h // 4), Image.BOX), np.float32) / 255
    mx, mn = q.max(-1, keepdims=True), q.min(-1, keepdims=True)
    hot = q * np.clip((mx - .60) / .34, 0, 1) ** 1.4
    hot = hot * (.55 + .75 * (mx - mn) / (mx + 1e-4))  # coloured light spills more than white walls do
    gl = blur(hot, 4) * .55 + blur(hot, 16) * .85 + blur(hot, 46) * .80
    up = lambda a: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), np.float32) / 255
    x = 1 - (1 - np.clip(x, 0, 1)) * (1 - .40 * up(gl))
    l_ = (x @ np.array((.27, .60, .13), np.float32))[..., None]
    x = l_ + (x - l_) * 1.12
    sh, hi = np.clip(1 - l_ * 2.4, 0, 1), np.clip(l_ * 1.5 - .5, 0, 1)
    x = x + sh * np.array((.004, .001, .018), np.float32) + hi * np.array((.016, .006, -.012), np.float32)
    x = np.clip(x * 1.06, 0, 1) ** .93
    x = x * .78 + (x * x * (3 - 2 * x)) * .22
    if not full:
        return x
    if VG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        VG = (1 - .26 * np.clip(np.hypot((xx - W / 2) / (W * .80), (yy - H / 2) / (H * .64)) - .46, 0, 1) ** 1.5)[..., None]
    x = x * VG
    r = np.random.default_rng(f)
    n = np.asarray(Image.fromarray(r.normal(0, 1, (H // 2, W // 2)).astype(np.float32)).resize((W, H), Image.BICUBIC), np.float32)[..., None]
    return x + n * (.005 * (1 - .65 * l_)) + .002


FL = {}


def flash(im, s, k, f):
    """the frame the hammer lands"""
    if s == "s30":
        u = k / FPS - SH["s30"]["ev"]["hit"]
        if 0 <= u < .5:
            im = Image.blend(im, Image.new("RGB", im.size, (255, 236, 190)), .72 * math.exp(-u * 11))
    if s == "s40":
        u = (SH["s40"]["frames"] - k) / FPS
        if u < .25:
            im = Image.blend(Image.new("RGB", im.size), im, ease(u / .25))
    return im


def main():
    p = argparse.ArgumentParser()
    p.add_argument("frames"); p.add_argument("out"); p.add_argument("--rough", type=int, default=0); p.add_argument("--part", default="0/1"); p.add_argument("--stills", default="")
    a = p.parse_args()
    os.makedirs(a.out, exist_ok=True)
    order = [(f + SH[s]["start"], s, f) for s in SH for f in range(SH[s]["frames"])]
    i, n = map(int, a.part.split("/"))
    if a.stills:
        order = [o for o in order if o[0] in {int(x) for x in a.stills.split(",")}]
    elif not a.rough:
        q = [round(len(order) * k / n) for k in range(n + 1)]
        order = order[q[i]:q[i + 1]]
    ow, oh = (540, 960) if a.rough else (W, H)
    ff = None
    if not a.stills:
        name = "rough" if a.rough else f"part_{i}"
        ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ow}x{oh}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast" if a.rough else "medium", "-crf", "24" if a.rough else "17", "-pix_fmt", "yuv420p", "-threads", "2", f"{a.out}/{name}.mp4"], stdin=subprocess.PIPE)
    last = Image.new("RGB", (W, H))
    bg = None
    for f, s, k in order:
        if s == "end":
            if bg is None:  # his face, out of focus and far down
                n_ = SH["s40"]["frames"]
                fs = sorted(x for x in os.listdir(f"{a.frames}/s39") if x.endswith(".png"))
                bg = Image.open(f"{a.frames}/s39/{fs[len(fs) // 2]}").convert("RGB").resize((W, H), Image.BICUBIC).filter(ImageFilter.GaussianBlur(26))
                bg = Image.fromarray((np.asarray(bg, np.float32) * .42 + np.array((4, 6, 16), np.float32)).clip(0, 255).astype("uint8"))
            im = Image.blend(Image.new("RGB", (W, H)), bg, ease(k / FPS / .3))
            vote(im, k / FPS, a.frames)
        else:
            fn = f"{a.frames}/{s}/{(k // a.rough * a.rough if a.rough else k):04d}.png"
            if os.path.exists(fn):
                im = last = Image.open(fn).convert("RGB")
            elif a.rough or a.stills:
                im = last
            else:
                raise SystemExit("missing " + fn)
            im = im.resize((W, H), Image.LANCZOS if not a.rough else Image.BILINEAR)
            if not a.rough:
                im = im.filter(ImageFilter.UnsharpMask(1.2, 70, 2))
                im = Image.fromarray((np.clip(finish(np.asarray(im, np.float32) / 255, f), 0, 1) * 255 + .5).astype(np.uint8))
            im = flash(im, s, k, f)
            caption(im, f / FPS)
        if a.stills:
            im.save(f"{a.out}/still_{f:04d}.png")
        else:
            ff.stdin.write((im.resize((ow, oh)) if a.rough else im).tobytes())
    if ff:
        ff.stdin.close()
        ff.wait()


if __name__ == "__main__":
    main()
