"""Rendered frames -> finished picture: upscale, grain and vignette, captions, the front-camera screen, the vote.
   python3 comp.py FRAMES_DIR OUT_DIR [--rough STEP] [--part i/n]    writes OUT_DIR/part_i.mp4 (or rough.mp4)
"""
import argparse, json, math, os, re, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
TL = json.load(open(os.path.join(HERE, "timeline.json")))
W, H, FPS = 1080, 1920, TL["fps"]
SH, L, WORDS = TL["shots"], TL["lines"], TL["words"]
START = {k: v["start"] for k, v in SH.items()}
YEL, WHT, INK = (255, 214, 92), (255, 255, 255), (18, 20, 30)


def F(px, n="Nunito-Black"):
    return ImageFont.truetype(os.path.join(HERE, "fonts", n + ".ttf"), px)


def ev(s, n):
    return START[s] / FPS + SH[s]["ev"][n]


def ease(u):
    u = max(0., min(1., u))
    return 1 - (1 - u) ** 3


def back(u):
    u = max(0., min(1., u))
    c = 1.4
    return 1 + (c + 1) * (u - 1) ** 3 + c * (u - 1) ** 2


# ------------------------------------------------------------------------------------------- captions
SHOW = {"four thousand": "4,000", "a hundred": "100", "ten p.m.": "10 PM"}


def tokens():
    o, i = [], 0
    while i < len(WORDS):
        w = dict(WORDS[i])
        if i + 1 < len(WORDS) and WORDS[i + 1]["line"] == w["line"]:
            p = (w["w"] + " " + WORDS[i + 1]["w"]).lower()
            for k, v in SHOW.items():
                if p.startswith(k):
                    w["w"], w["e"] = v + p[len(k):], WORDS[i + 1]["e"]
                    i += 1
                    break
        w["w"] = w["w"].replace("“", "").replace("”", "")
        o.append(w)
        i += 1
    return o


def chunks():
    """sentences, cut into pieces of even length that fit one line, preferring to break after a comma"""
    sent, cur = [], []
    for w in tokens():
        if cur and w["line"] != cur[0]["line"]:
            sent.append(cur)
            cur = []
        cur.append(w)
        if re.search(r"[.?!]$", w["w"]):
            sent.append(cur)
            cur = []
    if cur:
        sent.append(cur)
    out = []
    for q in sent:
        ln = lambda i, j: len(" ".join(w["w"] for w in q[i:j]))
        n = len(q)
        best = [(0, 0)] + [(1e9, 0)] * n
        aim = ln(0, n) / max(1, math.ceil(ln(0, n) / 19))
        for j in range(1, n + 1):
            for i in range(j):
                l_ = ln(i, j)
                if l_ > 21 and j - i > 1:
                    continue
                c = best[i][0] + (l_ - aim) ** 2 + 14 + (0 if j == n or q[j - 1]["w"].endswith(",") else 10) + (18 if j < n and q[j - 1]["w"].lower() in ("a", "the", "my", "of", "to", "i", "in", "so", "and", "this", "where") else 0)
                if c < best[j][0]:
                    best[j] = (c, i)
        cut, j = [], n
        while j:
            cut.append(q[best[j][1]:j])
            j = best[j][1]
        out += cut[::-1]
    return out


CH = chunks()
for i, c in enumerate(CH):
    nx = CH[i + 1][0]["s"] if i + 1 < len(CH) else 1e9
    c[0]["_t"] = (c[0]["s"] - .04, min(nx - .04, c[-1]["e"] + .35))
CACHE = {}


def caption(c, k):
    key = (id(c), k)
    if key in CACHE:
        return CACHE[key]
    f = F(82)
    ws = [w["w"].rstrip(",") if j == len(c) - 1 else w["w"] for j, w in enumerate(c)]
    sp = f.getlength(" ")
    wd = [f.getlength(x) for x in ws]
    tw = sum(wd) + sp * (len(ws) - 1)
    im = Image.new("RGBA", (W, 200), (0, 0, 0, 0))
    s = min(1.0, 960 / tw)
    if s < 1:
        f = F(int(82 * s)); sp = f.getlength(" "); wd = [f.getlength(x) for x in ws]; tw = sum(wd) + sp * (len(ws) - 1)
    sh = Image.new("L", im.size, 0)
    d = ImageDraw.Draw(sh)
    x = (W - tw) / 2
    xs = []
    for a, b in zip(ws, wd):
        xs.append(x)
        d.text((x, 104), a, font=f, fill=255, anchor="lm", stroke_width=5, stroke_fill=255)
        x += b + sp
    soft = sh.filter(ImageFilter.GaussianBlur(13)).point(lambda v: min(255, int(v * .85)))
    im.paste(Image.new("RGBA", im.size, (0, 0, 0, 255)), (0, 4), soft)
    im.putalpha(soft)
    im = Image.composite(Image.new("RGBA", im.size, (*INK, 235)), im, sh.point(lambda v: int(v * .92)))
    d = ImageDraw.Draw(im)
    for j, (a, x) in enumerate(zip(ws, xs)):
        d.text((x, 104), a, font=f, fill=(*(YEL if j == k else WHT), 255), anchor="lm")
    CACHE[key] = im
    return im


def paste(base, im, x, y, a=1.0, s=1.0):
    if s != 1.0:
        w, h = max(1, int(im.width * s)), max(1, int(im.height * s))
        x, y = x + (im.width - w) / 2, y + (im.height - h) / 2
        im = im.resize((w, h), Image.BICUBIC)
    if a < 1:
        im = im.copy()
        im.putalpha(im.getchannel("A").point(lambda v: int(v * a)))
    base.paste(im, (int(round(x)), int(round(y))), im)


# -------------------------------------------------------------------------------------------- pieces
def pill(text, px=50, bg=(18, 20, 30, 205), fg=WHT, pad=(38, 20), font="Nunito-Bold"):
    k = ("pill", text, px, bg, fg)
    if k not in CACHE:
        f = F(px, font)
        w = int(f.getlength(text) + pad[0] * 2)
        h = px + pad[1] * 2
        im = Image.new("RGBA", (w * 2, h * 2), (0, 0, 0, 0))
        ImageDraw.Draw(im).rounded_rectangle((0, 0, w * 2 - 1, h * 2 - 1), h, fill=bg)
        im = im.resize((w, h), Image.LANCZOS)
        ImageDraw.Draw(im).text((w / 2, h / 2 + 1), text, font=f, fill=(*fg, 255), anchor="mm")
        CACHE[k] = im
    return CACHE[k]


def selfie():
    if "selfie" not in CACHE:
        im = Image.new("RGBA", (W * 2, H * 2), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        for r in range(260):
            pass
        cx, cy = W, int(1690 * 2)
        d.ellipse((cx - 150, cy - 150, cx + 150, cy + 150), outline=(255, 255, 255, 235), width=16)
        d.ellipse((cx - 122, cy - 122, cx + 122, cy + 122), fill=(255, 255, 255, 235))
        # flip arrows, last-photo tile
        x, y = cx + 560, cy
        d.ellipse((x - 84, y - 84, x + 84, y + 84), fill=(30, 32, 42, 150))
        d.arc((x - 44, y - 44, x + 44, y + 44), 200, 340, fill="white", width=9)
        d.arc((x - 44, y - 44, x + 44, y + 44), 20, 160, fill="white", width=9)
        d.polygon([(x + 28, y - 34), (x + 58, y - 34), (x + 44, y - 4)], fill="white")
        d.polygon([(x - 28, y + 34), (x - 58, y + 34), (x - 44, y + 4)], fill="white")
        im = im.resize((W, H), Image.LANCZOS)
        t = Image.open(os.path.join(os.environ["FILM_TEX"], "p_group.png")).convert("RGB")
        s = min(t.size)
        t = t.crop((40, 40, 40 + s - 80, s - 40)).resize((104, 104), Image.LANCZOS)
        m = Image.new("L", (104, 104), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, 103, 103), 22, fill=255)
        im.paste(t, (W // 2 - 280 - 52, 1690 - 52), m)
        CACHE["selfie"] = im
    return CACHE["selfie"]


def badge(ch):
    k = ("badge", ch)
    if k not in CACHE:
        n = 190
        im = Image.new("RGBA", (n * 2 + 40, n * 2 + 40), (0, 0, 0, 0))
        c = (255, 108, 92, 255) if ch == "A" else (92, 150, 255, 255)
        ImageDraw.Draw(im).ellipse((20, 20, n * 2 + 20, n * 2 + 20), fill=c, outline=(255, 255, 255, 255), width=16)
        im = im.resize((n + 20, n + 20), Image.LANCZOS)
        ImageDraw.Draw(im).text((n / 2 + 10, n / 2 + 8), ch, font=F(130), fill="white", anchor="mm")
        CACHE[k] = im
    return CACHE[k]


def card(ch, head, sub, thumb):
    k = ("card", ch)
    if k not in CACHE:
        w, h, q = 490, 640, 2
        im = Image.new("RGBA", (w * q, h * q), (0, 0, 0, 0))
        col = (255, 108, 92, 255) if ch == "A" else (92, 150, 255, 255)
        d = ImageDraw.Draw(im)
        d.rounded_rectangle((0, 0, w * q - 1, h * q - 1), 52 * q, fill=(250, 246, 238, 255))
        im = im.resize((w, h), Image.LANCZOS)
        t = thumb.resize((w - 28, 392), Image.LANCZOS)
        m = Image.new("L", (t.width * 2, t.height * 2), 0)
        ImageDraw.Draw(m).rounded_rectangle((0, 0, m.width - 1, m.height - 1), 80, fill=255)
        im.paste(t, (14, 14), m.resize(t.size, Image.LANCZOS))
        d = ImageDraw.Draw(im)
        f = F(54)
        for i, l_ in enumerate(head):
            d.text((w / 2, 452 + i * 56), l_, font=f, fill=(24, 26, 38, 255), anchor="mm")
        d.text((w / 2, 452 + len(head) * 56 + 8), sub, font=F(34, "Nunito-Bold"), fill=(110, 108, 118, 255), anchor="mm")
        out = Image.new("RGBA", (w + 80, h + 120), (0, 0, 0, 0))
        s = Image.new("L", out.size, 0)
        ImageDraw.Draw(s).rounded_rectangle((40, 72, 40 + w, 72 + h), 52, fill=150)
        out.putalpha(s.filter(ImageFilter.GaussianBlur(20)))
        out.alpha_composite(im, (40, 60))
        b = badge(ch).resize((132, 132), Image.LANCZOS)
        out.alpha_composite(b, (40 + w // 2 - 66, 0))
        CACHE[k] = out
    return CACHE[k]


def thumb(frames, shot, frac, box):
    n = SH[shot]["frames"]
    fs = sorted(int(x[:4]) for x in os.listdir(f"{frames}/{shot}") if re.match(r"\d{4}\.png$", x))
    f = min(fs, key=lambda a: abs(a - frac * n))
    im = Image.open(f"{frames}/{shot}/{f:04d}.png").convert("RGB")
    w, h = im.size
    return im.crop((int(box[0] * w), int(box[1] * h), int(box[2] * w), int(box[3] * h)))


# ------------------------------------------------------------------------------------------- overlay
def overlay(im, f, frames):
    t = f / FPS
    a, b = START["s17"] / FPS, START["s18"] / FPS
    # the front camera, until the phone falls
    e = START["s02"] / FPS
    if .20 <= t < e - .42:
        paste(im, selfie(), 0, 0, min(1, (t - .20) / .08))
    if START["s03"] <= f < START["s04"]:
        u = (t - START["s03"] / FPS - .15) / .3
        p = pill("4,012 photos")
        paste(im, p, (W - p.width) / 2, 214 - 30 * (1 - ease(u)), ease(u))
        z = ev("s03", "zero")
        if t > z:
            q = pill("Photos with you in them: 0", 50, (255, 255, 255, 240), INK, font="Nunito-Black")
            v = back((t - z) / .28)
            paste(im, q, (W - q.width) / 2, 322, min(1, (t - z) / .1), max(.3, v))
    for s, ch in (("s15", "A"), ("s16", "B")):
        if START[s] <= f < START[s] + SH[s]["frames"]:
            u = t - START[s] / FPS - .10
            if u > 0:
                paste(im, badge(ch), 70, 190, min(1, u / .08), max(.2, back(u / .34)))
    if a <= t < b:
        for ch, x in (("A", -10), ("B", 520)):
            k = ev("s17", ch.lower())
            u = t - k + .10
            if u > 0:
                cd = card("A", ["Cut the hair"], "by a dog groomer", thumb(frames, "s15", .42, (.10, .20, .90, .583))) if ch == "A" else card("B", ["No phone", "in my room"][0:2], "after 10 PM, every night", thumb(frames, "s16", .22, (.0, .32, 1.0, .80)))
                paste(im, cd, x, 1062 + 120 * (1 - back(u / .38)), min(1, u / .12))
        u = t - a - .05
        p = pill("Comment A or B", 72, (255, 214, 92, 255), INK, (56, 26), "Nunito-Black")
        if u > 0:
            paste(im, p, (W - p.width) / 2, 930, min(1, u / .12), max(.3, back(u / .32)) * (1 + .025 * math.sin(t * 6)))
    else:
        for c in CH:
            t0, t1 = c[0]["_t"]
            if t0 <= t < t1:
                k = max([j for j, w in enumerate(c) if w["s"] - .03 <= t], default=0)
                u = (t - t0) / .12
                y = 1330 if START["s01"] / FPS <= t < e else 1360
                paste(im, caption(c, k), 0, y + 14 * (1 - ease(u)), ease(u * 1.4))
                break
    off = ev("s18", "off")
    if t > off + .55:
        u = (t - off - .55) / .5
        p = pill("DAY 0 OF 100", 58, (0, 0, 0, 0), WHT, font="Nunito-Black")
        paste(im, p, (W - p.width) / 2, 1370, ease(u))
    return im


VG = None


def grade(x, f):
    """x float 0..1. a soft vignette, fine grain, gentle halation"""
    global VG
    if VG is None:
        yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
        r = np.hypot((xx - W / 2) / (W * .78), (yy - H / 2) / (H * .66))
        VG = (1 - .26 * np.clip(r - .45, 0, 1) ** 1.6)[..., None]
    x = x * VG
    g_ = np.random.default_rng(f).normal(0, 1, (H // 2, W // 2, 1)).astype(np.float32)
    g_ = np.repeat(np.repeat(g_, 2, 0), 2, 1)
    lum = x.mean(-1, keepdims=True)
    return x + g_ * .010 * (1 - .6 * lum)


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
        ff = subprocess.Popen(["ffmpeg", "-loglevel", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{ow}x{oh}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "veryfast" if a.rough else "medium", "-crf", "24" if a.rough else "16", "-pix_fmt", "yuv420p", "-threads", "2", f"{a.out}/{name}.mp4"], stdin=subprocess.PIPE)
    last = None
    for f, s, k in order:
        fn = f"{a.frames}/{s}/{(k // a.rough * a.rough if a.rough else k):04d}.png"
        if os.path.exists(fn):
            im = Image.open(fn).convert("RGB")
            last = im
        elif a.rough:
            im = last
        else:
            raise SystemExit("missing " + fn)
        im = im.resize((W, H), Image.LANCZOS if not a.rough else Image.BILINEAR)
        if not a.rough:
            im = im.filter(ImageFilter.UnsharpMask(2.2, 45, 2))
            x = grade(np.asarray(im, np.float32) / 255, f)
            im = Image.fromarray((np.clip(x, 0, 1) * 255 + .5).astype(np.uint8))
        im = overlay(im, f, a.frames)
        if a.stills:
            im.save(f"{a.out}/still_{f:04d}.png")
        else:
            ff.stdin.write((im.resize((ow, oh)) if a.rough else im).tobytes())
    if ff:
        ff.stdin.close()
        ff.wait()


if __name__ == "__main__":
    main()
