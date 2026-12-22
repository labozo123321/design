"""Rendered frames -> finished picture: upscale, bloom, halation, grade, grain; subtitles, the title, the vote.
   python3 comp.py FRAMES_DIR OUT_DIR [--rough STEP] [--part i/n] [--stills f1,f2]    writes OUT_DIR/part_i.mp4 (or rough.mp4)
"""
import argparse, json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, "timeline.json")))
W, H, FPS = 1080, 1920, TL["fps"]
SH, L, WORDS = TL["shots"], TL["lines"], TL["words"]
START = {k: v["start"] for k, v in SH.items()}
WHT, CREAM = (255, 255, 255), (244, 238, 226)


def F(px, n="Nunito-Bold"):
    return ImageFont.truetype(os.path.join(HERE, "fonts", n + ".ttf"), px)


def ease(u):
    u = max(0., min(1., u))
    return u * u * (3 - 2 * u)


# ------------------------------------------------------------------------------------------ subtitles
def chunks():
    """film subtitles: a sentence or two at a time, never more than two short lines"""
    sent, cur = [], []
    for w in WORDS:
        if cur and w["line"] != cur[0]["line"]:
            sent.append(cur); cur = []
        cur.append(w)
        if re.search(r"[.?!]$", w["w"]):
            sent.append(cur); cur = []
    if cur:
        sent.append(cur)
    tx = lambda c: " ".join(w["w"] for w in c)
    out = []
    for q in sent:
        if out and out[-1][0]["line"] == q[0]["line"] and len(tx(out[-1])) + len(tx(q)) < 27 and q[0]["s"] - out[-1][-1]["e"] < .5:
            out[-1] = out[-1] + q
        else:
            out.append(q)
    r = []
    for i, c in enumerate(out):
        nx = out[i + 1][0]["s"] if i + 1 < len(out) else 1e9
        r.append((tx(c), c[0]["s"] - .06, min(nx - .06, c[-1]["e"] + .45)))
    return r


CH = chunks()
CACHE = {}


def wrap(t, f, mx):
    ws = t.split()
    if f.getlength(t) <= mx:
        return [t]
    best = min(range(1, len(ws)), key=lambda i: max(f.getlength(" ".join(ws[:i])), f.getlength(" ".join(ws[i:]))))
    return [" ".join(ws[:best]), " ".join(ws[best:])]


def subtitle(t):
    k = ("sub", t)
    if k not in CACHE:
        f = F(56)
        ls = wrap(t, f, 800)
        im = Image.new("RGBA", (W, 260), (0, 0, 0, 0))
        m = Image.new("L", im.size, 0)
        d = ImageDraw.Draw(m)
        y0 = 130 - 34 * (len(ls) - 1)
        for i, l_ in enumerate(ls):
            d.text((W / 2, y0 + 68 * i), l_, font=f, fill=255, anchor="mm")
        sh = np.asarray(m.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(3)), np.float32) * .75 + np.asarray(m.filter(ImageFilter.GaussianBlur(16)), np.float32) * 1.5
        im = Image.merge("RGBA", (*[Image.new("L", im.size, 0)] * 3, Image.fromarray(np.clip(sh, 0, 215).astype("uint8"))))
        im.alpha_composite(Image.merge("RGBA", (*[Image.new("L", im.size, c) for c in CREAM], m)))
        CACHE[k] = im
    return CACHE[k]


def text(t, px, track=0, col=CREAM, font="Nunito-Bold"):
    """tracked type on nothing"""
    k = ("text", t, px, track, col, font)
    if k not in CACHE:
        f = F(px, font)
        w = sum(f.getlength(c) + track for c in t) - track
        im = Image.new("RGBA", (int(w) + 40, px * 2), (*col, 0))
        d, x = ImageDraw.Draw(im), 20
        for c in t:
            d.text((x, px), c, font=f, fill=(*col, 255), anchor="lm")
            x += f.getlength(c) + track
        CACHE[k] = im
    return CACHE[k]


def paste(base, im, x, y, a=1.0):
    if a <= 0:
        return
    if a < 1:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    base.paste(im, (int(round(x)), int(round(y))), im)


def centre(base, im, y, a=1.0, x=W / 2):
    paste(base, im, x - im.width / 2, y - im.height / 2, a)


def shade(im):
    """the same picture with a soft dark edge behind it, for type that sits on a shot"""
    k = ("shade", id(im))
    if k not in CACHE:
        o = Image.new("RGBA", (im.width + 80, im.height + 80), (0, 0, 0, 0))
        m = Image.new("L", o.size, 0)
        m.paste(im.getchannel("A"), (40, 40))
        o.putalpha(m.filter(ImageFilter.GaussianBlur(14)).point(lambda v: min(200, int(v * 1.5))))
        o.alpha_composite(im, (40, 40))
        CACHE[k] = o
    return CACHE[k]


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
        ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width - 1, m.height - 1), 28, fill=255)
        im.putalpha(m.resize(size, Image.LANCZOS))
        CACHE[k] = im
    return CACHE[k]


# ---------------------------------------------------------------------------------------------- cards
def title(im, t):
    n = SH["title"]["frames"] / FPS
    a = ease((t - .30) / .55) * (1 - ease((t - n + .55) / .45))
    centre(im, text("IN THE PICTURE", 74, 17), 930, a)
    centre(im, text("PART ONE", 34, 13, (168, 160, 148)), 1030, a * ease((t - 1.0) / .6))


def vote(im, t, frames):
    d = SH["end"]["frames"] / FPS
    u = lambda t0, n=.45: ease((t - t0) / n)
    A = thumb(frames, "a21", .30, (.02, .10, .98, .73), (480, 560))
    B = thumb(frames, "a22", .20, (.02, .22, .98, .85), (480, 560))
    for x, th, c, l1, l2, t0 in ((280, A, "A", "Aunt Dee", "cuts his hair", .34), (800, B, "B", "Grandpa trains him,", "5 a.m. every day", .62)):
        centre(im, th, 850, u(t0), x)
        centre(im, text(c, 130, 0, CREAM, "Nunito-Black"), 478, u(t0), x)
        centre(im, text(l1, 46, 0), 1190, u(t0 + .15), x)
        centre(im, text(l2, 46, 0), 1248, u(t0 + .15), x)
    centre(im, text("What do we fix first?", 54, 0), 330, u(.34))
    centre(im, text("Comment A or B", 84, 1, CREAM, "Nunito-Black"), 1408, u(1.05))
    centre(im, text("DAY 0 OF 100", 34, 12, (168, 160, 148)), 1515, u(1.45))


def overlay(im, s, k, f):
    t, u = f / FPS, k / FPS
    if s == "a06":
        centre(im, shade(text("Two years later", 58)), 270, ease((u - .35) / .5) * (1 - ease((u - 2.5) / .5)))
    if s in ("a20", "c20", "a20b", "a23"):  # his own phone is filming
        d = ImageDraw.Draw(im, "RGBA")
        sec = int(t - START["a20"] / FPS)
        if int(t * 1.6) % 2 == 0:
            d.ellipse((452, 196, 480, 224), fill=(235, 64, 52, 235))
        paste(im, shade(text(f"0:{sec:02d}", 44)), 462, 126, .92)
    if s in ("a21", "a22"):
        paste(im, shade(text("A" if s == "a21" else "B", 190, 0, CREAM, "Nunito-Black")), 40, 90, ease((u - .08) / .25))
    for c, a, b in CH:
        if a <= t < b:
            paste(im, subtitle(c), 0, 1330, min(1, (t - a) / .10) * min(1, max(0, (b - t) / .12)))
            break
    return im


# ---------------------------------------------------------------------------------------------- look
VG = None


def blur(x, r):
    h, w = x.shape[:2]
    im = Image.fromarray((np.clip(x, 0, 1) * 255).astype("uint8")).filter(ImageFilter.GaussianBlur(r))
    return np.asarray(im, np.float32) / 255


def finish(x, f, full=True):
    """what a lens and a print do: light spills, brightest first, red furthest; shadows cool a little and never reach zero; grain"""
    global VG
    h, w = x.shape[:2]
    q = np.asarray(Image.fromarray((np.clip(x, 0, 1) * 255).astype("uint8")).resize((w // 4, h // 4), Image.BOX), np.float32) / 255
    lum = q.max(-1, keepdims=True)
    hot = q * np.clip((lum - .62) / .38, 0, 1) ** 1.5
    gl = blur(hot, 5) * .55 + blur(hot, 20) * .75 + blur(hot, 52) * .55
    gl *= np.array((1.0, .82, .70), np.float32)
    mist = blur(q, 34)  # a trace of diffusion in the glass
    up = lambda a: np.asarray(Image.fromarray((np.clip(a, 0, 1) * 255).astype("uint8")).resize((w, h), Image.BICUBIC), np.float32) / 255
    x = 1 - (1 - np.clip(x, 0, 1)) * (1 - .30 * up(gl))
    x = x * .975 + up(mist) * .025
    l_ = (x @ np.array((.27, .60, .13), np.float32))[..., None]
    x = l_ + (x - l_) * .97
    sh, hi = np.clip(1 - l_ * 2.4, 0, 1), np.clip(l_ * 1.5 - .5, 0, 1)
    x = x + sh * np.array((-.006, .002, .012), np.float32) + hi * np.array((.014, .004, -.016), np.float32)
    x = np.clip(x, 0, 1)
    x = x * .80 + (x * x * (3 - 2 * x)) * .20
    if not full:
        return x
    if VG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        VG = (1 - .30 * np.clip(np.hypot((xx - W / 2) / (W * .80), (yy - H / 2) / (H * .64)) - .42, 0, 1) ** 1.5)[..., None]
    x = x * VG
    r = np.random.default_rng(f)
    n = r.normal(0, 1, (H // 2, W // 2, 1)).astype(np.float32)
    n = np.asarray(Image.fromarray(n[..., 0]).resize((W, H), Image.BICUBIC), np.float32)[..., None]
    return x + n * (.009 * (1 - .65 * l_)) + .004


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
    for f, s, k in order:
        if s in ("title", "end"):
            im = Image.new("RGB", (W, H), (4, 4, 5))
            (title(im, k / FPS) if s == "title" else vote(im, k / FPS, a.frames))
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
                im = im.filter(ImageFilter.UnsharpMask(1.1, 28, 2))
                im = Image.fromarray((np.clip(finish(np.asarray(im, np.float32) / 255, f), 0, 1) * 255 + .5).astype(np.uint8))
            im = overlay(im, s, k, f)
        if a.stills:
            im.save(f"{a.out}/still_{f:04d}.png")
        else:
            ff.stdin.write((im.resize((ow, oh)) if a.rough else im).tobytes())
    if ff:
        ff.stdin.close()
        ff.wait()


if __name__ == "__main__":
    main()
