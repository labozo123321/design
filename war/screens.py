"""what is on the phones and the television. python3 screens.py OUTDIR FONTDIR(vazirmatn.ttf, heebo.ttf)"""
import os, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
O, FD = sys.argv[1:3]; os.makedirs(O, exist_ok=True); HERE = os.path.dirname(os.path.abspath(__file__))
W, H = 600, 1240
TX = dict(f=("vazirmatn.ttf", "مامان", "خوبم. تو خوبی؟", "خوبم عزیزم", "#1f9a78"), m=("heebo.ttf", "אמא", "אני בסדר. את בסדר?", "אני בסדר, אהוב שלי", "#2f74e0"))


def chat(k, n):
    """n: 0 empty, 1 sent, 2 typing, 3 answered"""
    fn, who, me, her, c = TX[k]; F = lambda s: ImageFont.truetype(os.path.join(FD, fn), s); im = Image.new("RGB", (W, H), "#10151f"); d = ImageDraw.Draw(im)
    d.rectangle((0, 0, W, 190), fill="#1b2332"); d.ellipse((W - 150, 62, W - 50, 162), fill=c); d.text((W - 175, 112), who, font=F(58), fill="white", anchor="rm", direction="rtl")
    def bub(y, s, left, col):
        f = F(62); w = d.textlength(s, font=f, direction="rtl") + 70
        while w > W - 60:
            f = F(f.size - 2); w = d.textlength(s, font=f, direction="rtl") + 70
        x = 30 if left else W - 30 - w; d.rounded_rectangle((x, y, x + w, y + 130), 50, fill=col); d.text((x + w / 2, y + 63), s, font=f, fill="white", anchor="mm", direction="rtl")
    if n >= 1:
        bub(420, me, False, c)
    if n == 2:
        d.rounded_rectangle((30, 610, 230, 720), 50, fill="#2c374a"); [d.ellipse((75 + 42 * i, 650, 101 + 42 * i, 676), fill="#b8c4d8") for i in range(3)]
    if n == 3:
        bub(610, her, True, "#2c374a")
    d.rounded_rectangle((30, H - 130, W - 30, H - 40), 44, fill="#1b2332"); im.save(f"{O}/chat_{k}{n}.png")


for k in TX:
    for n in range(4):
        chat(k, n)
# the television: a street in another city, a building that is not there any more
w, h = 960, 600; y = np.linspace(0, 1, h)[:, None, None]; a = (np.array((70, 96, 140)) * (1 - y) + np.array((232, 168, 110)) * y) * np.ones((h, w, 1)); im = Image.fromarray(a.astype("uint8")); d = ImageDraw.Draw(im); r = np.random.default_rng(3)
for x in range(0, w, 120):
    t = int(r.uniform(210, 330)); c = int(r.uniform(60, 110)); d.rectangle((x, t, x + 112, h), fill=(c + 30, c + 14, c)); [d.rectangle((x + 14 + 32 * i, q, x + 32 + 32 * i, q + 26), fill=(40, 40, 52)) for i in range(3) for q in range(t + 20, h - 60, 50)]
d.polygon([(360, h), (360, 470), (410, 430), (450, 480), (520, 420), (575, 500), (610, 470), (610, h)], fill=(74, 62, 58))
sm = Image.new("RGBA", (w, h), (0, 0, 0, 0)); q = ImageDraw.Draw(sm)
for i in range(90):
    u = i / 90; rr = 40 + 90 * u; cx, cy = 480 + 210 * u * u + r.normal(0, 40 + 40 * u), 450 - 430 * u; g = int(48 + 46 * u + r.uniform(-10, 10)); q.ellipse((cx - rr, cy - rr, cx + rr, cy + rr), fill=(g, g - 4, g - 6, 90))
im.paste(sm.filter(ImageFilter.GaussianBlur(9)), (0, 0), sm.filter(ImageFilter.GaussianBlur(9))); d = ImageDraw.Draw(im)
d.rectangle((0, h - 96, w, h), fill=(178, 30, 34)); d.rectangle((0, h - 104, w, h - 96), fill="white"); d.text((w / 2, h - 50), "DAMASCUS", font=ImageFont.truetype(os.path.join(HERE, "fonts", "Anton.ttf"), 64), fill="white", anchor="mm"); im.save(f"{O}/tv.png")
