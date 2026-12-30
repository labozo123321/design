"""Rendered frames -> finished picture: a little glow, a grade, two lines of type, then the track underneath.
   python3 comp.py FRAMES_DIR OUT.mp4 --music a.wav [--part i/n]"""
import argparse, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from script import SH, LINES, TOTAL, FPS
import groove

HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 1080, 1920
DROP = ("bump", "car", "jump", "ride_", "tank", "dog", "riot", "edge", "truck", "pass_")  # the big hits open with a flash
COL = dict(gold=(255, 203, 92), red=(255, 72, 78))


def font(px):
    return ImageFont.truetype(os.path.join(HERE, "fonts", "Anton.ttf"), px)


def fit(txt, px, wmax):
    while font(px).getlength(txt) > wmax:
        px -= 2
    return px


def words(s):
    """the two lines of a card, once: heavy type, a thin dark edge, a soft shadow"""
    q = 2
    im = Image.new("RGBA", (W * q, 460 * q), (0, 0, 0, 0))
    ed = Image.new("L", im.size, 0)
    d, e = ImageDraw.Draw(im), ImageDraw.Draw(ed)
    for txt, px, y, c in ((s["a"], fit(s["a"], 86, 900), 108, (255, 255, 255)), (s["b"], fit(s["b"], 116, 960), 226, COL[s["c"]])):
        f = font(px * q)
        e.text((W * q / 2, y * q), txt, font=f, fill=255, anchor="mm", stroke_width=5 * q)
        d.text((W * q / 2, y * q), txt, font=f, fill=(*c, 255), anchor="mm")
    out = Image.new("RGBA", im.size, (0, 0, 0, 0))
    sh = ed.filter(ImageFilter.GaussianBlur(16 * q)).point(lambda v: min(255, int(v * .95)))
    k = Image.new("RGBA", im.size, (0, 0, 0, 0)); k.putalpha(sh); out.alpha_composite(k, (0, 6 * q))
    k = Image.new("RGBA", im.size, (6, 4, 6, 255)); k.putalpha(ed); out.alpha_composite(k)
    out.alpha_composite(im)
    return out.resize((W, 460), Image.LANCZOS)


YY, XX = np.mgrid[0:H, 0:W].astype(np.float32)
TOP = np.clip(1 - YY / (H * .34), 0, 1) ** 1.3 * .50  # the words always stand on something dark
VIG = np.clip((((XX / W - .5) / .74) ** 2 + ((YY / H - .52) / .80) ** 2), 0, 1.4) ** 1.7 * .30
SHADE = ((1 - TOP) * (1 - VIG))[..., None]


def grade(im, n, gain=1.0, white=0.0):
    im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 55, 1))
    a = np.clip(np.asarray(im, np.float32) / 255 * gain, 0, 1.25)
    s = Image.fromarray((np.clip((a - .58) / .42, 0, 1) * 255).astype("uint8")).resize((W // 6, H // 6), Image.BILINEAR)
    g = np.asarray(s.filter(ImageFilter.GaussianBlur(4)).resize((W, H), Image.BICUBIC), np.float32) / 255 * .16
    g += np.asarray(s.filter(ImageFilter.GaussianBlur(18)).resize((W, H), Image.BICUBIC), np.float32) / 255 * .15
    a = 1 - (1 - a) * (1 - np.clip(g, 0, 1))
    a = a * SHADE
    if white:
        a = a + (np.float32((1.0, .97, .92)) - a) * white
    lum = a.mean(-1, keepdims=True)
    a = lum + (a - lum) * 1.06
    a = np.clip(a, 0, 1)
    a = a * (1 - .16) + .16 * (a * a * (3 - 2 * a))
    gr = np.random.default_rng(n % 7).normal(0, .009, (H // 2, W // 2)).astype(np.float32)
    a += np.repeat(np.repeat(gr, 2, 0), 2, 1)[..., None] * (1 - a)
    return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype("uint8"))


LIFT = {s: 1.10 for s in ("mem", "jump", "ride_", "tank", "wake", "dog", "riot", "chase")} | {s: 1.05 for s in ("stroll", "bump", "crowd", "truck", "race", "late", "screen", "down")}


def frame(d, shot, i, cap):
    """cap: the two lines of the card this shot belongs to; they stay up while its shots change under them"""
    groove.at(shot, i)
    v = SH[shot]; L = LINES[v["card"]]; g = v["start"] + i; k = g - L["start"]
    J, first = groove.NOW["J"], groove.NOW["j"] == 0
    fl = ((.42, .15, .05) if shot in DROP else (.10, .03, 0))[i] if i < 3 and g > 2 else 0
    im = grade(Image.open(f"{d}/{shot}/{i:04d}.png").convert("RGB"), g, (1 + (.13 if first else .07) * J) * LIFT.get(shot, 1.0), fl)
    u = 1.0 if g < 40 and k < 40 and L["start"] == 0 else min(1.0, (k + 1) / 3)
    s = 1 + (.10 if k < 10 else .040) * max(0, J - .08)  # the words kick too
    c = cap if s == 1 else cap.resize((int(W * s), int(460 * s)), Image.BICUBIC)
    if u < 1:
        c = c.copy(); c.putalpha(c.getchannel("A").point(lambda v: int(v * (.25 + .75 * u))))
    im.paste(c, (int((W - c.width) / 2), 176 - int((c.height - 460) / 2)), c)
    if g >= TOTAL - 6:  # out on the last clink
        im = Image.eval(im, lambda v: int(v * max(0, (TOTAL - 1 - g) / 6)))
    return im


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("frames"); a.add_argument("out"); a.add_argument("--music"); a.add_argument("--part", default="0/1"); a.add_argument("--step", type=int, default=1)
    a = a.parse_args()
    p, n = map(int, a.part.split("/"))
    todo = [(s, i) for s, v in SH.items() for i in range(v["frames"])]
    todo = todo[len(todo) * p // n:len(todo) * (p + 1) // n]
    x = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-threads", "2", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", a.out], stdin=subprocess.PIPE)
    cap, was = None, None
    for s, i in todo:
        if s != was:
            cap, was = words(LINES[SH[s]["card"]]), s
        k = i // a.step * a.step
        x.stdin.write(frame(a.frames, s, i if os.path.exists(f"{a.frames}/{s}/{i:04d}.png") else k, cap).tobytes())
    x.stdin.close(); assert x.wait() == 0
