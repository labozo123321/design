"""Blocky toy people: boxes with soft edges, drawn faces, chunky strands of hair. Face -y, z up, their right is -x.
Every part hangs from an empty; a pose is a dict, solved to world matrices and keyed once a frame."""
import hashlib, math, os, sys
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../film"))
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
from kit import *

PI = math.pi
TEX = os.environ.get("BELL_TEX", "/tmp/bell-tex")
os.makedirs(TEX, exist_ok=True)


# ------------------------------------------------------------------------------------------------ faces
def face_png(key, eye="#6a7f94", brow="#2a1d16", skin="#e2a27c", lash="#1c1512", blush=0.0, scar=False, bags=False, old=False, eyes="open", brows="flat", mouth="flat", look=(0, 0), size=.9):
    """one drawn expression on a transparent card, 768 px across; look is the gaze, -1..1"""
    q = f"v7{key}{eye}{brow}{skin}{blush}{scar}{bags}{old}{eyes}{brows}{mouth}{look}{size}"
    fn = f"{TEX}/{key}_{hashlib.sha1(q.encode()).hexdigest()[:14]}.png"
    if os.path.exists(fn):
        return fn
    S = 1536
    im = Image.new("RGBA", (S, S), (*ImageColor(skin), 0))
    d = ImageDraw.Draw(im)
    dark, bc = ImageColor(lash), ImageColor(brow)
    ex, ey, ew, eh = 345, 800, 152 * size, 190 * size  # half width, half height
    if blush:
        b = Image.new("L", (S, S), 0)
        for s in (-1, 1):
            ImageDraw.Draw(b).ellipse((S / 2 + s * 455 - 125, 1000 - 62, S / 2 + s * 455 + 125, 1000 + 62), fill=int(255 * blush))
        b = b.filter(ImageFilter.GaussianBlur(34))
        im.paste((226, 92, 84, 255), (0, 0), b)
    if bags:
        for s in (-1, 1):
            c = S / 2 + s * ex
            for k, a in ((0, 80), (34, 50)):
                d.arc((c - ew * 1.05, ey + eh * .2 + k, c + ew * 1.05, ey + eh * 1.35 + k), 25, 155, fill=(96, 52, 46, a), width=11)
    for s in (-1, 1):
        c = S / 2 + s * ex
        h = {"open": 1, "wide": 1.22, "half": .62, "angry": .74, "sad": .84, "shut": 0, "happy": 0, "soft": .86}[eyes]
        if eyes in ("shut", "happy"):
            if eyes == "shut":
                d.arc((c - ew, ey - 60, c + ew, ey + 90), 15, 165, fill=dark, width=26)
            else:
                d.arc((c - ew, ey - 40, c + ew, ey + 130), 195, 345, fill=dark, width=28)
        else:
            top, bot = ey - eh * h, ey + eh * .92
            e = Image.new("RGBA", (S, S), (0, 0, 0, 0))
            m = Image.new("L", (S, S), 0)
            ImageDraw.Draw(m).rounded_rectangle((c - ew, top, c + ew, bot), int(ew * .55), fill=255)
            if eyes in ("angry", "sad"):  # the upper lid cuts across
                k = 1 if eyes == "angry" else -1
                md = ImageDraw.Draw(m)
                a, b2 = (.55, -.02) if eyes == "angry" else (-.02, .42)
                inner, outer = c - s * ew * 1.1, c + s * ew * 1.1
                md.polygon([(inner, top - 90), (outer, top - 90), (outer, top + eh * max(0, b2)), (inner, top + eh * max(0, a))], fill=0)
            E = ImageDraw.Draw(e)
            E.rectangle((0, 0, S, S), fill=(244, 241, 236, 255))
            gx, gy = c + look[0] * ew * .42, (ey + 6) + look[1] * eh * .34
            r = ew * (.70 if eyes != "wide" else .56)
            ic = ImageColor(eye)
            E.ellipse((gx - r, gy - r * 1.22, gx + r, gy + r * 1.22), fill=tuple(int(v * .42) for v in ic) + (255,))
            E.ellipse((gx - r * .86, gy - r * 1.02, gx + r * .86, gy + r * 1.12), fill=ic + (255,))
            E.ellipse((gx - r * .74, gy + r * .10, gx + r * .74, gy + r * 1.05), fill=tuple(min(255, int(v * 1.35 + 18)) for v in ic) + (255,))
            E.ellipse((gx - r * .42, gy - r * .62, gx + r * .42, gy + r * .60), fill=(14, 12, 14, 255))
            E.ellipse((gx - r * .62, gy - r * .86, gx - r * .08, gy - r * .28), fill=(255, 255, 255, 255))
            E.ellipse((gx + r * .28, gy + r * .36, gx + r * .54, gy + r * .64), fill=(255, 255, 255, 200))
            sh = Image.new("L", (S, S), 0)
            ImageDraw.Draw(sh).rectangle((0, 0, S, top + eh * .42), fill=95)
            e.paste((60, 44, 50, 255), (0, 0), sh.filter(ImageFilter.GaussianBlur(16)))
            im.paste(e, (0, 0), m)
            # lash line follows the lid
            ma = np.asarray(m) > 128
            xs = np.where(ma.any(0))[0]
            pts = [(int(x), int(np.argmax(ma[:, x]))) for x in xs[::3]]
            d.line(pts, fill=dark, width=30, joint="curve")
            ox = xs[-1] if s > 0 else xs[0]
            oy = pts[-1][1] if s > 0 else pts[0][1]
            d.line([(ox, oy + 12), (ox + s * 34, oy - 16)], fill=dark, width=22)
            d.line([(c - ew * .7, bot + 4), (c + ew * .7, bot + 4)], fill=(*bc, 105), width=9)
        by = {"flat": (0, 0), "angry": (74, -44), "sad": (-66, 40), "up": (-52, -52), "worry": (-60, 18), "one": (0, 0)}[brows]
        lift = -88 if brows == "one" and s > 0 else 0
        y0 = ey - eh * 1.42 + lift
        a, b2 = (c - s * ew * 1.12, y0 + by[0]), (c + s * ew * 1.18, y0 + by[1])
        n = np.array((-(b2[1] - a[1]), b2[0] - a[0]), float); n /= np.linalg.norm(n) * (1 if s > 0 else -1)
        t1, t2 = 30, 11
        d.polygon([(a[0] - n[0] * t1, a[1] - n[1] * t1), (b2[0] - n[0] * t2, b2[1] - n[1] * t2), (b2[0] + n[0] * t2, b2[1] + n[1] * t2), (a[0] + n[0] * t1, a[1] + n[1] * t1)], fill=bc)
    if old:
        for s in (-1, 1):
            for k in (-1, 0, 1):
                c = S / 2 + s * (ex + ew * 1.35)
                d.line([(c, ey + 20 + k * 26), (c + s * 62, ey + 20 + k * 48)], fill=(110, 62, 48, 120), width=9)
    if scar:
        d.line([(S / 2 + ex - 120, ey - 330), (S / 2 + ex - 60, ey - 215)], fill=(178, 104, 88, 255), width=16)
        d.line([(S / 2 + ex - 10, ey + 190), (S / 2 + ex + 36, ey + 290)], fill=(178, 104, 88, 255), width=16)
    # nose: a soft shadow; mouth
    d.line([(S / 2 - 26, 1004), (S / 2 + 26, 1010)], fill=(150, 84, 62, 150), width=16)
    x, y = S / 2, 1178
    lip = (112, 48, 40)
    if mouth == "flat":
        d.line([(x - 92, y), (x + 92, y)], fill=lip, width=20)
    elif mouth == "sad":
        d.arc((x - 110, y - 10, x + 110, y + 120), 205, 335, fill=lip, width=20)
    elif mouth == "smile":
        d.arc((x - 150, y - 130, x + 150, y + 40), 25, 155, fill=lip, width=22)
    elif mouth == "smirk":
        d.arc((x - 130, y - 120, x + 210, y + 26), 25, 130, fill=lip, width=20)
    elif mouth in ("a", "e", "o", "big", "grit", "grin"):
        w, h = dict(a=(96, 74), e=(120, 40), o=(56, 62), big=(140, 128), grit=(130, 56), grin=(150, 84))[mouth]
        r = min(w, h) * .8 if mouth != "grit" else 24
        d.rounded_rectangle((x - w, y - h, x + w, y + h), r, fill=(74, 24, 26), outline=lip, width=12)
        if mouth in ("grit", "grin"):
            d.rounded_rectangle((x - w + 12, y - h + 12, x + w - 12, y + (h - 12 if mouth == "grit" else 0)), 14, fill=(244, 240, 230))
            for k in range(-2, 3):
                d.line([(x + k * w * .36, y - h + 12), (x + k * w * .36, y + (h - 12 if mouth == "grit" else 0))], fill=(188, 176, 164), width=7)
            if mouth == "grit":
                d.line([(x - w + 12, y), (x + w - 12, y)], fill=(188, 176, 164), width=8)
        elif mouth in ("a", "big", "e"):
            d.rounded_rectangle((x - w * .7, y - h + 10, x + w * .7, y - h + 10 + h * .42), 12, fill=(244, 240, 230))
            if mouth != "e":
                d.ellipse((x - w * .6, y + h * .2, x + w * .6, y + h * 1.2 - 14), fill=(196, 84, 82))
    im.resize((768, 768), Image.LANCZOS).save(fn)
    return fn


def ImageColor(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def face_mat(path, skin):
    k = ("face", path)
    if k in MATS:
        return MATS[k]
    g = N("face")
    im = g.n("ShaderNodeTexImage", {"image": bpy.data.images.load(path, check_existing=True), "extension": "CLIP"}, Vector=g.coord("UV"))
    g.pbr(Base_Color=im.outputs[0], Alpha=im.outputs[1], Roughness=.42, Specular_IOR_Level=.4)
    MATS[k] = g.m
    return g.m


# ------------------------------------------------------------------------------------------------- hair
def strands(paths, radii, mat, seed=0, sides=5, flat=.55, name="hair"):
    """tapered tubes along polylines, all in one mesh"""
    V, F, n0, shade = [], [], 0, []
    r = np.random.default_rng(seed)
    for p, rad in zip(paths, radii):
        p = np.asarray(p, float)
        m = len(p)
        t = np.gradient(p, axis=0); t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-9
        up = np.array((0.31, .2, .93)); a = np.cross(t, up); a /= np.linalg.norm(a, axis=1, keepdims=True) + 1e-9
        b = np.cross(t, a)
        u = np.linspace(0, 1, m)
        w = rad * (1 - .94 * u ** 2.2)
        ph = r.uniform(0, 6)
        for i in range(m):
            for k in range(sides):
                c, s = math.cos(ph + 2 * PI * k / sides), math.sin(ph + 2 * PI * k / sides) * flat
                V.append(p[i] + w[i] * (a[i] * c + b[i] * s))
        for i in range(m - 1):
            for k in range(sides):
                k2 = (k + 1) % sides
                F.append((n0 + i * sides + k, n0 + i * sides + k2, n0 + (i + 1) * sides + k2, n0 + (i + 1) * sides + k))
        shade += [r.uniform(0, 1)] * (m * sides)
        n0 += m * sides
    return meshobj(name, np.array(V), np.array(F), mat, dict(sh=np.array(shade)))


def hair_mat(c1, c2, rough=.42):
    k = ("hair", c1, c2, rough)
    if k in MATS:
        return MATS[k]
    g = N("hair")
    g.pbr(Base_Color=g.ramp(g.attr("sh"), [(0, c1), (1, c2)]), Roughness=rough, Specular_IOR_Level=.55)
    MATS[k] = g.m
    return g.m


HX, HY, HZ = .30, .275, .262  # half size of the head


def scalp(style, seed, n=420):
    """root points on the head box and the way each strand falls"""
    r = np.random.default_rng(seed)
    P, R_ = [], []
    for i in range(n):
        k = i / n
        if style == "swept":  # a side parting, combed over and back (Bram)
            x, y = r.uniform(-1, 1), r.uniform(-1, 1)
            root = np.array((x * HX * .97, y * HY - .012, HZ + .004))
            sd = 1 if x > -.42 else -1
            ln = r.uniform(.24, .40)
            d = np.array((sd * r.uniform(.45, .95), r.uniform(.15, .8), 0)); d /= np.linalg.norm(d)
            pts = []
            for u in np.linspace(0, 1, 9):
                q = root + d * ln * u
                over = max(0, abs(q[0]) - HX * 1.02) + max(0, q[1] - HY * 1.02)
                q[0] = np.clip(q[0], -HX * 1.02 - .035, HX * 1.02 + .035); q[1] = min(q[1], HY * 1.02 + .035)
                pts.append(q + np.array((0, 0, (.075 if y < -.2 else .055) * math.sin(PI * min(1, .15 + u * .95)) - 1.05 * over)))
            if i % 3 == 0:  # the back and the sides hang
                s = r.choice((-1, 1)); a = r.uniform(-.55, 1)
                back = r.uniform() < .5
                root = np.array((r.uniform(-1, 1) * HX, HY + .012, r.uniform(-.45, 1) * HZ)) if back else np.array((s * (HX + .004), a * HY, r.uniform(.35, 1) * HZ))
                ln = r.uniform(.12, .24)
                o = np.array((0, .22, 0)) if back else np.array((s * .16, .22, 0))
                pts = [root + o * ln * u * (1 - .3 * u) + np.array((0, 0, -ln * u ** 1.15)) for u in np.linspace(0, 1, 6)]
        elif style == "long":  # long, loose, past the shoulders, a parting (Wren)
            s = 1 if r.uniform() > .42 else -1
            a = r.uniform(-1, 1)
            x0 = -.06
            root = np.array((x0 * HX + s * r.uniform(0, .25) * HX, a * HY * .98, HZ + .006))
            ln = r.uniform(.55, .78) * (.72 if a < -.80 else 1)
            side = HX + .025 + r.uniform(0, .05)
            path = [root]
            xe = s * side
            ye = a * HY * 1.03 + (0.06 if a > .4 else -.012 if a < -.8 else 0)
            if a > .72:  # down the back
                xe = r.uniform(-1, 1) * HX; ye = HY + .03 + r.uniform(0, .03)
            for u in np.linspace(.15, 1, 9):
                q = u * ln
                top = .20
                if q < top:
                    v = q / top
                    path.append(np.array((root[0] + (xe - root[0]) * v ** .8, root[1] + (ye - root[1]) * v ** 1.6, HZ + .006 + .045 * math.sin(PI * v * .9) - .02 * v)))
                else:
                    v = q - top
                    path.append(np.array((xe + s * .05 * math.sin(v * 7 + i) * .5 + s * .05 * v, ye + .02 * math.sin(v * 9 + i * .7) + .05 * v, HZ - v * 1.15)))
            pts = path
        elif style == "mop":  # a boy's messy hair
            x, y = r.uniform(-1, 1), r.uniform(-1, 1)
            root = np.array((x * HX * .97, y * HY * .97, HZ + .004))
            d = np.array((x * .8 + r.normal(0, .4), y * .9 + r.normal(0, .4) - .1, .5)); d /= np.linalg.norm(d)
            ln = r.uniform(.13, .22)
            pts = [root + d * ln * u + np.array((0, 0, -.16 * u * u)) for u in np.linspace(0, 1, 6)]
            if i % 3 == 0:
                s = r.integers(0, 3)
                root = np.array([(-HX - .004, r.uniform(-.55, 1) * HY, r.uniform(.3, 1) * HZ), (HX + .004, r.uniform(-.55, 1) * HY, r.uniform(.3, 1) * HZ), (r.uniform(-1, 1) * HX, HY + .004, r.uniform(-.2, 1) * HZ)][s])
                o = np.array([(-.3, 0, 0), (.3, 0, 0), (0, .3, 0)][s]); ln = r.uniform(.10, .17)
                pts = [root + o * ln * u + np.array((0, 0, -ln * u)) for u in np.linspace(0, 1, 5)]
        elif style == "curl":  # the king: polished waves to the jaw
            s = 1 if r.uniform() > .5 else -1
            a = r.uniform(-.92, 1)
            root = np.array((s * r.uniform(0, .5) * HX, a * HY, HZ + .006))
            xe, ye = s * (HX + .03), a * HY
            if a > .7:
                xe, ye = r.uniform(-1, 1) * HX, HY + .04
            pts = [root]
            for u in np.linspace(.12, 1, 10):
                v = min(1, u / .42)
                x = root[0] + (xe - root[0]) * v ** .8
                y = root[1] + (ye - root[1]) * v ** 1.5
                z = HZ + .006 + .05 * math.sin(PI * v * .9)
                w = max(0, u - .42)
                pts.append(np.array((x + s * .035 * math.sin(w * 13), y + .02 * math.cos(w * 13), z - w * .62)))
        else:
            continue
        P.append(pts)
        R_.append(r.uniform(.011, .019) * (1.15 if style in ("swept", "mop") else 1))
    return P, R_


def beard(seed, ln=(.07, .13), n=330, full=True):
    r = np.random.default_rng(seed)
    P, R_ = [], []
    for i in range(n):
        x = r.uniform(-1, 1)
        q = r.uniform()
        if q < .62:  # jaw line, front
            z = -HZ * r.uniform(.62, 1.0) if abs(x) < .72 else -HZ * r.uniform(.05, 1.0)
            root = np.array((x * HX * .99, -HY - .004, z))
            d = np.array((x * .25, -.40, -1.0))
        elif q < .74:  # moustache
            x = r.uniform(-.5, .5)
            root = np.array((x * HX, -HY - .006, -HZ * .34 - abs(x) * .03))
            d = np.array((np.sign(x) * .95, -.32, -.42))
        else:  # sides
            s = r.choice((-1, 1))
            root = np.array((s * (HX + .003), -HY * r.uniform(-.1, 1), -HZ * r.uniform(.0, 1.0)))
            d = np.array((s * .42, -.10, -1.0))
        d = d / np.linalg.norm(d) + r.normal(0, .10, 3)
        l_ = r.uniform(*ln) * (.62 if .62 <= q < .74 else 1)
        P.append([root + d * l_ * u + np.array((0, .02 * u * u, -.02 * u * u)) for u in np.linspace(0, 1, 5)])
        R_.append(r.uniform(.010, .017))
    return P, R_


# ------------------------------------------------------------------------------------------------ people
def empty(name, parent=None):
    o = link(bpy.data.objects.new(name, None))
    o.parent = parent
    return o


SK = lambda c: pbr(c, .46, coat=.12, spec=.4, bump=(60, .05, .002))


class Toy:
    """hip height .74, shoulder height 1.40, crown about 1.95 (times scale s)"""

    def __init__(self, name, skin="#e2a27c", s=1.0, face=None, wide=1.0):
        self.name, self.skin, self.s, self.w = name, skin, s, wide
        self.face = dict(skin=skin, **(face or {}))
        self.E = {k: empty(f"{name}_{k}") for k in ("body", "head", "uR", "lR", "uL", "lL", "tR", "cR", "tL", "cL")}
        self.faces, self.M, self.last = {}, {}, None

    def add(self, part, o):
        o.parent = self.E[part]
        return o

    def box(self, part, c, size, mat, bev=.03, rot=(0, 0, 0)):
        o = cube(c, size, mat, 0, rot, f"{self.name}_{part}")
        b = min(bev, min(size) * .46)
        if b:
            bevel(o, b, 4)
        return self.add(part, o)

    def base(self, shirt, sleeve, trouser, boot, glove=None, belly=1.0):
        w = self.w
        sk = SK(self.skin)
        self.box("head", (0, 0, 0), (HX * 2, HY * 2, HZ * 2), sk, .085)
        self.box("body", (0, 0, .33), (.62 * w, .34, .68), shirt, .05)
        self.box("body", (0, 0, .69), (.20, .20, .10), sk, .03)
        for sd, q in ((-1, "R"), (1, "L")):
            self.box("u" + q, (0, 0, -.135), (.25 * w ** .5, .26, .37), sleeve, .055)
            self.box("l" + q, (0, 0, -.115), (.235 * w ** .5, .245, .31), sleeve, .05)
            self.box("l" + q, (0, 0, -.315), (.215, .225, .17), glove or sk, .055)
            self.box("t" + q, (0, 0, -.17), (.29, .31, .42), trouser, .045)
            self.box("c" + q, (0, 0, -.13), (.275, .295, .34), trouser, .045)
            self.box("c" + q, (0, -.03, -.31), (.30, .38, .15), boot, .05)
            self.box("c" + q, (0, 0, -.19), (.31, .33, .16), boot, .04)
        return self

    def hair(self, style, c1, c2, seed=1, n=420, beard_=None):
        m = hair_mat(c1, c2)
        P, r = scalp(style, seed, n)
        self.hairs = [self.add("head", strands(P, r, m, seed))]
        mid = "#%02x%02x%02x" % tuple((p + q) // 2 for p, q in zip(ImageColor(c1), ImageColor(c2)))
        # a cap of the same colour so no skin shows between the roots
        self.box("head", (0, .010, HZ * .985), (HX * 1.94, HY * 1.90, .055), pbr(mid, .6), .024)
        if style in ("long", "curl", "swept", "mop"):  # and down the back and behind the ears, to the nape
            c_ = pbr(mid, .6)
            self.box("head", (0, HY * .985, -HZ * .02), (HX * 1.93, .05, HZ * 1.94), c_, .022)
            for s in (-1, 1):
                self.box("head", (s * HX * .985, HY * .52, HZ * .10), (.05, HY * .98, HZ * 1.72), c_, .022)
        if beard_:
            P, r = beard(seed + 5, *beard_)
            self.hairs.append(self.add("head", strands(P, r, m, seed + 5)))
        return self

    # -- expressions: one card for each, one visible at a time
    def card(self, eyes, brows, mouth, look):
        look = (round(look[0] * 2) / 2, round(look[1] * 2) / 2)
        k = (eyes, brows, mouth, look)
        if k not in self.faces:
            m = face_mat(face_png(self.name, eyes=eyes, brows=brows, mouth=mouth, look=look, **self.face), self.skin)
            o = plane((0, -HY - .0035, .004), HX * 1.74, HX * 1.74, m, (PI / 2, 0, 0), "card")
            o.parent = self.E["head"]
            o.hide_render = True
            o.keyframe_insert("hide_render", frame=-50)
            o.visible_shadow = False
            self.faces[k] = o
        return self.faces[k]

    def express(self, f, eyes="open", brows="flat", mouth="flat", look=(0, 0), blink=False):
        if blink:
            eyes = "shut"
        o = self.card(eyes, brows, mouth, look)
        if o is not self.last:
            if self.last:
                self.last.hide_render = True
                self.last.keyframe_insert("hide_render", frame=f)
            o.hide_render = False
            o.keyframe_insert("hide_render", frame=f)
            self.last = o

    # -- the pose
    def key(self, f, at=(0, 0, 0), face=0.0, lean=(0, 0, 0), hip=(0, 0, 0), bend=(0, 0, 0), head=(0, 0, 0), R_=None, L_=None, rR=(0, 0, 0), rL=(0, 0, 0), eR=.18, eL=.18, legR=(0, 0), legL=(0, 0), root=None, handR=None, handL=None, wR=1.0, wL=1.0, pole=(0, .6, -1), poleL=None, aim=None, aimw=1.0, **ex):
        """rR/rL: shoulder (pitch forward, out, twist); eR/eL: elbow; handR/handL: a world point for the fist instead
        (wR/wL: how much of it, 0 is the shoulder pose);
        legR/legL: (thigh forward, knee back); lean turns the whole body about the feet; aim: a world point to look at"""
        s = self.s
        B0 = (root @ T(*at) if root is not None else T(*at)) @ R(0, 0, face) @ R(*lean) @ Matrix.Scale(s, 4)
        H = B0 @ T(hip[0], hip[1], .74 + hip[2])
        B = H @ R(*bend)
        out = dict(body=B)
        N_ = B @ T(0, 0, .72)
        Hd = N_ @ R(*head) @ T(0, 0, HZ + .012)
        if aim is not None:
            q = (N_.inverted() @ Vector(aim)) - Vector((0, 0, HZ))
            yaw = max(-1.0, min(1.0, math.atan2(q.x, -q.y))) * aimw
            pit = max(-.6, min(.6, math.atan2(q.z, math.hypot(q.x, q.y)))) * aimw
            Hd = N_ @ R(0, 0, yaw) @ R(-pit, 0, 0) @ R(*head) @ T(0, 0, HZ + .012)
        out["head"] = Hd
        for sd, q, r, e, tg, hw, pl in ((-1, "R", rR, eR, handR, wR, pole), (1, "L", rL, eL, handL, wL, poleL or pole)):
            Sh = B @ T(sd * (.31 * self.w + .125), 0, .565)
            U = Sh @ R(0, 0, 0) @ R(-r[0], 0, 0) @ R(0, -sd * r[1], 0) @ R(0, 0, sd * r[2])
            Lo = U @ T(0, 0, -.31) @ R(-e, 0, 0)
            if tg is not None and hw > 0:
                U2, L2 = self.reach(Sh, Vector(tg), pl, B)
                if hw < 1:
                    qa, qb = (m.to_quaternion().slerp(n.to_quaternion(), hw).to_matrix().to_4x4() @ Matrix.Scale(s, 4) for m, n in ((U, U2), (Lo, L2)))
                    U = Matrix.Translation(Sh.translation) @ qa
                    Lo = Matrix.Translation(U @ Vector((0, 0, -.31))) @ qb
                else:
                    U, Lo = U2, L2
            out["u" + q], out["l" + q] = U, Lo
        for sd, q, l_ in ((-1, "R", legR), (1, "L", legL)):
            Th = H @ T(sd * .155 * self.w ** .5, 0, 0) @ R(-l_[0], 0, 0)
            out["t" + q], out["c" + q] = Th, Th @ T(0, 0, -.36) @ R(l_[1], 0, 0)
        for k, m in out.items():
            e = self.E[k]
            put(e, m, f)
            if f <= 0 or not e.get("sc"):
                e["sc"] = 1
                e.keyframe_insert("scale", frame=f)
        self.M = out
        if ex:
            self.express(f, **ex)
        return out

    def reach(self, Sh, tg, pole, B):
        """two bones to a point: shoulder, elbow, fist"""
        s = self.s
        a, b = .31 * s, .315 * s
        o = Sh.translation
        d = tg - o
        n = max(1e-5, d.length)
        L_ = min(n, (a + b) * .998)
        d = d / n
        p = (B.to_3x3() @ Vector(pole)).normalized()
        p = (p - d * p.dot(d)).normalized()
        c = (a * a + L_ * L_ - b * b) / (2 * a * L_)
        c = max(-1, min(1, c))
        el = o + d * a * c + p * a * math.sqrt(1 - c * c)
        end = o + d * L_

        def frame(p0, p1):
            z = (p0 - p1).normalized()
            x = (B.to_3x3() @ Vector((1, 0, 0))).normalized()
            x = (x - z * x.dot(z))
            x = x.normalized() if x.length > 1e-3 else (B.to_3x3() @ Vector((0, 0, 1))).normalized()
            y = z.cross(x)
            return Matrix.Translation(p0) @ Matrix((x, y, z)).transposed().to_4x4() @ Matrix.Scale(s, 4)
        return frame(o, el), frame(el, end)

    def fist(self, q):
        return self.M["l" + q] @ Vector((0, 0, -.32))

    def show(self, vis, f):
        for k, e in self.E.items():
            for o in e.children:
                if o.name.startswith("card"):
                    continue
                o.hide_render = not vis
                o.keyframe_insert("hide_render", frame=f)


def walk(t, cad=.62, amp=.62, bob=.03):
    """legs and arms of a blocky walk; returns pose pieces"""
    a = 2 * PI * t / cad / 1.0
    c, s = math.cos(a), math.sin(a)
    knee = lambda x: .25 + .55 * max(0, x)
    return dict(legR=(amp * c, knee(-s) * amp * 1.3), legL=(-amp * c, knee(s) * amp * 1.3), rR=(-amp * .95 * c, .06, 0), rL=(amp * .95 * c, .06, 0), hip=(0, 0, -bob * 1.2 + bob * abs(s) ), bend=(-.05 - .06 * amp, 0, .10 * amp * c))


# talking: mouth shapes from the spoken words
def talk(tl, line, t0):
    """t (shot seconds) -> a mouth name, or None when silent"""
    ms = next(m for m in tl["mouth"] if m["id"] == line)
    f0 = ms["f0"]

    def at(f):
        i = f - f0
        if not 0 <= i < len(ms["v"]):
            return None
        o, rd, sp, pr, fv, on, en = ms["v"][i - i % 2]
        if on < .3:
            return None
        if pr > .4 or o < .10:
            return "flat"
        if rd > .42:
            return "o"
        return "a" if o > .42 else "e"
    return at
