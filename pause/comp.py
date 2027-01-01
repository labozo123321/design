"""Rendered frames -> finished picture: a little glow, a grade, what they say, then the sound underneath.
   python3 comp.py FRAMES_DIR OUT.mp4 [--part i/n] [--step 1]"""
import argparse, os, subprocess
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from script import SH, TOTAL, FPS, SAID
from lines import LINES

HERE = os.path.dirname(os.path.abspath(__file__)); W, H = 1080, 1920
COL = dict(ace=(255, 200, 84), mum=(255, 190, 176), you=(255, 255, 255), kid=(255, 255, 255)); TXT = {l[0]: (l[1], l[2]) for l in LINES}
# how each line is broken up: groups of this many words, shown as they are said
SPLIT = dict(m1=(2,), k1=(3,), a1=(2, 4), y1=(3,), a2=(2, 1), a3=(5,), y2=(3,), a4=(4,), a5=(2, 6), y3=(5,), a6=(4,), y4=(3,), a7=(1, 3), a8=(1, 3), y5=(3,), y6=(5, 3), a9=(6, 4), y7=(1,), a10=(6, 2), y8=(2,))


def font(px): return ImageFont.truetype(os.path.join(HERE, "fonts", "Anton.ttf"), px)


def cues():
    """(first frame, last frame, text, colour) on the film's own clock"""
    Q = []
    for shot, L in SAID.items():
        for l, v in L.items():
            if l == "a1x": continue
            s0 = SH[shot]["start"]; end = s0 + (v["t"] * FPS) + len(v["a"])
            if l == "m2a": G = [("IT'S GETTING CO\u2014", 0.0)]
            elif l == "m2b": w = v["W"]; G = [("\u2014COLD, SWEETHEART.", 0.0), ("COME AND SIT WITH ME.", next(x[1] for x in w if x[0].startswith("Come")) - .05)]
            else:
                ws = TXT[l][1].split(); assert sum(SPLIT[l]) == len(ws), (l, ws); tm = [x[1] for x in v["W"]]; G, i = [], 0
                for n in SPLIT[l]: G.append((" ".join(ws[i:i + n]).upper(), max(0, tm[min(i, len(tm) - 1)] - .04) if i else 0.0)); i += n
            for k, (tx, t) in enumerate(G): Q.append([round(s0 + (v["t"] + t) * FPS), round(s0 + (v["t"] + G[k + 1][1]) * FPS) if k + 1 < len(G) else round(end + 5), tx, COL[v["who"]]])
    Q.sort()
    for a, b in zip(Q, Q[1:]): a[1] = min(a[1], b[0])
    for q in Q:
        if q[2].endswith("CO\u2014"): q[1] = SH["leap"]["start"] + 84 + 10  # hangs there, like everything else
    return Q


def card(tx, c, q=2):
    px = 84
    while font(px).getlength(tx) > 940: px -= 2
    im = Image.new("RGBA", (W * q, 200 * q), (0, 0, 0, 0)); ed = Image.new("L", im.size, 0); f = font(px * q); ImageDraw.Draw(ed).text((W * q / 2, 100 * q), tx, font=f, fill=255, anchor="mm", stroke_width=5 * q); ImageDraw.Draw(im).text((W * q / 2, 100 * q), tx, font=f, fill=(*c, 255), anchor="mm")
    out = Image.new("RGBA", im.size, (0, 0, 0, 0)); k = Image.new("RGBA", im.size, (0, 0, 0, 0)); k.putalpha(ed.filter(ImageFilter.GaussianBlur(14 * q)).point(lambda v: min(255, int(v * .8)))); out.alpha_composite(k, (0, 5 * q)); k = Image.new("RGBA", im.size, (18, 10, 20, 255)); k.putalpha(ed); out.alpha_composite(k); out.alpha_composite(im); return out.resize((W, 200), Image.LANCZOS)


YY, XX = np.mgrid[0:H, 0:W].astype(np.float32); SHADE = (1 - np.clip((((XX / W - .5) / .74) ** 2 + ((YY / H - .5) / .80) ** 2), 0, 1.4) ** 1.7 * .26)[..., None]
R0 = {k: v["start"] for k, v in SH.items()}
#        frame, white amount: the press of a button, the waterfall, home
WHITE = [(0, 0), (R0["leap"] + 215, 0), (R0["leap"] + 216, .30), (R0["leap"] + 222, 0), (R0["fly"] + 274, 0), (R0["fly"] + 284, .55), (R0["fly"] + 287, .95), (R0["sit"], .95), (R0["sit"] + 4, .75), (R0["sit"] + 22, 0), (R0["door"] + 181, 0), (TOTAL - 8, 1.0), (TOTAL, 1.0)]


def grade(im, n, white, old):
    im = im.resize((W, H), Image.LANCZOS).filter(ImageFilter.UnsharpMask(1.6, 55, 1)); a = np.asarray(im, np.float32) / 255
    s = Image.fromarray((np.clip((a - .62) / .38, 0, 1) * 255).astype("uint8")).resize((W // 6, H // 6), Image.BILINEAR); g = sum(np.asarray(s.filter(ImageFilter.GaussianBlur(r)).resize((W, H), Image.BICUBIC), np.float32) / 255 * k for r, k in ((4, .13), (18, .15)))
    a = 1 - (1 - a) * (1 - np.clip(g * np.float32((1.0, .92, .80)), 0, 1)); a = a * SHADE; lum = a.mean(-1, keepdims=True); a = lum + (a - lum) * (1.08 - .30 * old); a = np.clip(a, 0, 1); a = a * .86 + .14 * (a * a * (3 - 2 * a))
    a += (np.float32((1.0, .965, .90)) - a) * white; gr = np.random.default_rng(n % 7).normal(0, .008, (H // 2, W // 2)).astype(np.float32); a += np.repeat(np.repeat(gr, 2, 0), 2, 1)[..., None] * (1 - a); return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype("uint8"))


def frame(d, shot, i, Q, C, step=1):
    n = R0[shot] + i; old = float(np.interp(n, [84, 90, 210, 216], [0, .9, .9, 0])); w = float(np.interp(n, *zip(*WHITE))); p = f"{d}/{shot}/{i // step * step:04d}.png"; im = grade(Image.open(p).convert("RGB"), n, w, old)
    for k, (a, b, tx, c) in enumerate(Q):
        if a <= n < b:
            if k not in C: C[k] = card(tx, c)
            u = min(1, (n - a + 1) / 3); z = .90 + .10 * u; t = C[k] if z == 1 else C[k].resize((int(W * z), int(200 * z)), Image.BICUBIC)
            if u < 1: t = t.copy(); t.putalpha(t.getchannel("A").point(lambda v: int(v * (.35 + .65 * u))))
            im.paste(t, ((W - t.width) // 2, 1400 - t.height // 2), t)
    return im


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("frames"); a.add_argument("out"); a.add_argument("--part", default="0/1"); a.add_argument("--step", type=int, default=1); a = a.parse_args(); p, n = map(int, a.part.split("/"))
    todo = [(s, i) for s, v in SH.items() for i in range(v["frames"])]; todo = todo[len(todo) * p // n:len(todo) * (p + 1) // n]; Q, C = cues(), {}
    x = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-c:v", "libx264", "-preset", "medium", "-crf", "15", "-threads", "2", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", a.out], stdin=subprocess.PIPE)
    for s, i in todo: x.stdin.write(frame(a.frames, s, i, Q, C, a.step).tobytes())
    x.stdin.close(); assert x.wait() == 0
