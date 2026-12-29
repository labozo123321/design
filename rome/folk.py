"""The cast: a young Roman, the pirates who took him, a governor, soldiers, a crowd. Clothes, armour and what they wear on their heads."""
import math, os, sys
import numpy as np
import bpy
from mathutils import Matrix, Vector, Euler
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import face as F
from sdf import A, box, cap, ell, fbm, length, mesh, noise, polycap, smax, smin, sphere
from bl import *
import body as B
import groove
from body import AD, joint, prof, sewn, weights
B.H = F
from anim import put, T, R

B.HANDS.update({
    "open": ([(0.04, 0.10, 0.08), (0.02, 0.10, 0.08), (0.04, 0.12, 0.08), (0.10, 0.14, 0.10)], (0.85, 0.30, 0.10)),
    "grab": ([(0.62, 0.95, 0.55), (0.66, 1.0, 0.6), (0.70, 1.0, 0.6), (0.75, 1.05, 0.6)], (1.05, 0.95, 0.70)),
})


# ------------------------------------------------------------------------------------------- materials
def linen(color, stripe=None, sx=0.052, sw=0.013, dirt=0.0, rough=0.86, sheen=0.25):
    """hand-woven cloth in rest coordinates; stripe = the two purple bands of a Roman tunic"""
    k = ("linen", str(color), str(stripe), dirt, sx)
    if k in MATS:
        return MATS[k]
    g = N("linen")
    c = A(srgb(color))
    rest = g.vattr("rest")
    n = g.noise(6, 4, vec=rest)
    col = g.ramp(n, [(0.3, tuple(c * 0.86)), (0.72, tuple(np.minimum(1, c * 1.08)))])
    if stripe:
        x = g.math("ABSOLUTE", g.n("ShaderNodeSeparateXYZ", Vector=rest).outputs[0])
        m = g.math("MULTIPLY", g.math("SUBTRACT", sw, g.math("ABSOLUTE", g.math("SUBTRACT", x, sx))), 900.0, clamp=True)
        col = g.mix(m, col, stripe)
    if dirt:
        d = g.math("MULTIPLY", g.math("SUBTRACT", g.noise(9, 5, vec=rest, rough=0.7), 0.50, clamp=True), 4.0 * dirt, clamp=True)
        col = g.mix(d, col, tuple(c * A((0.34, 0.27, 0.20))))
    w = g.noise(1.0, 2, vec=g.mapv(rest, (900, 900, 260)))
    h = g.math("ADD", g.math("MULTIPLY", w, 0.35), g.math("MULTIPLY", g.noise(40, 4, vec=rest), 0.9))
    g.pbr(Base_Color=col, Roughness=rough, Sheen_Weight=sheen, Sheen_Roughness=0.45, Specular_IOR_Level=0.2, Normal=g.bump(h, 0.55, 0.0028))
    MATS[k] = g.m
    return g.m


def gold(c="#d9a33c", rough=0.30):
    return pbr(c, rough, 1.0, bump=(60, 0.12, 0.002), var=0.10)


def bronze(c="#b9843c", rough=0.36):
    return pbr(c, rough, 1.0, bump=(35, 0.16, 0.003), var=0.18)


def steel(c="#aeb4bd", rough=0.28):
    return pbr(c, rough, 1.0, bump=(50, 0.10, 0.002), var=0.12)


def leather(c="#4a2a18"):
    return pbr(c, 0.50, bump=(120, 0.30, 0.002), var=0.18)


# ---------------------------------------------------------------------------------------- body pieces
UP = ["hips", "chest", "uaR", "faR", "uaL", "faL"]


def bare_f(fat, cover=0.0):
    """skin of the torso; cover > 0: only what shows at a neckline, tucked well inside the shirt"""
    def f(p):
        q = p.copy()
        q[:, 0] = np.abs(q[:, 0])
        k = fat * (1 - .10 * (cover > 0))
        d = prof(p, [0.80, 0.93, 1.02, 1.18, 1.30, 1.39, 1.47], A([0.13, 0.142, 0.138, 0.150, 0.142, 0.082, 0.052]) * k, A([0.10, 0.108, 0.106, 0.106, 0.092, 0.066, 0.050]) * k, [0, 0, 0.002, 0.008, 0.016, 0.028, 0.036])
        if cover:
            d = smin(d, cap(q, (0.018, -0.040, 1.378), (0.090, -0.004, 1.375), 0.007), 0.016)
            return smin(d, cap(q, (0.03, 0.032, 1.365), joint("sh") - A((.03, 0, .01)), 0.036, 0.034), 0.03)
        d = smin(d, ell(q, (0.066, -0.066 * fat, 1.255), (0.066, 0.036, 0.050)), 0.040)  # chest
        if fat > 1.1:
            d = smin(d, ell(p, (0, -0.048 * fat, 1.045), (0.125 * fat, 0.100 * fat, 0.120)), 0.05)
            d = smax(d, -sphere(p, (0, -0.150 * fat, 1.02), 0.007), 0.006)
        d = smin(d, cap(q, (0.018, -0.050, 1.385), (0.130, -0.004, 1.390), 0.007), 0.016)  # collarbones
        d = smin(d, cap(q, (0.045, 0.032, 1.375), joint("sh"), 0.046, 0.054), 0.035)
        d = smax(d, -cap(p, (0, -0.116 * fat, 1.21), (0, -0.104 * fat, 1.32), 0.003), 0.016)
        return smin(d, cap(q, joint("sh"), joint("sh") + AD * 0.10, 0.053, 0.046), 0.02)
    return f


def limbs_f(p):
    """arms with some meat on them"""
    q = p.copy()
    q[:, 0] = np.abs(q[:, 0])
    sh, el, wr = joint("sh"), joint("el"), joint("wr")
    d = smin(cap(q, sh, el, 0.047, 0.036), cap(q, el, wr, 0.037, 0.0255), 0.012)
    d = smin(d, ell(q, sh + AD * 0.135 + A((0, -.012, 0)), (0.036, 0.040, 0.070)), 0.02)
    return smin(d, ell(q, el + AD * 0.070, (0.038, 0.040, 0.070)), 0.02)


def tunic_f(fat=1.0, hem=0.60, neck=1.31, seed=1, belted=True):
    """a wide wool shirt: gathered at the belt, falling in long folds, short loose sleeves"""
    def f(p):
        q = p.copy()
        q[:, 0] = np.abs(q[:, 0])
        z = p[:, 2]
        w = .012 if belted else 0
        d = prof(p, [hem - .05, 0.90, 0.985, 1.05, 1.18, 1.30, 1.39, 1.46], A([0.196, 0.168, 0.156 - w, 0.166, 0.168, 0.156, 0.092, 0.066]) * fat, A([0.166, 0.134, 0.122 - w, 0.132, 0.130, 0.112, 0.078, 0.062]) * fat, [0, 0, 0, 0.002, 0.008, 0.016, 0.028, 0.034])
        a = np.arctan2(p[:, 0], -p[:, 1])
        lo = np.clip((0.985 - z) / 0.12, 0, 1)
        d = d - lo * 0.0085 * (np.abs(np.sin(a * 7 + 1.4 * noise(p, 5, seed) + seed)) * 2 - 1.0)
        up = np.exp(-((z - 1.06) / 0.07) ** 2)
        d = d - up * 0.0050 * np.sin(a * 13 + 2.0 * noise(p, 7, seed + 2))
        d = d - 0.0045 * fbm(p * A((1, 1, .5)), 12, 2, seed + 4)
        d = d - 0.0045 * np.sin((z + 0.75 * q[:, 0]) * 85 + 3 * noise(p, 8, 7)) * np.exp(-((z - 1.25) / 0.07) ** 2 - ((q[:, 0] - 0.10) / 0.06) ** 2)
        d = smin(d, cap(q, (0.045, 0.032, 1.385), joint("sh"), 0.050, 0.058), 0.035)
        t = (q - joint("sh")) @ AD
        s_ = cap(q, joint("sh"), joint("sh") + AD * 0.17, 0.062, 0.071)
        pr = np.arctan2(q[:, 1], (q - joint("sh")) @ A((math.cos(B.ARM), 0, math.sin(B.ARM))))
        s_ = s_ - 0.0040 * np.sin(pr * 7 + seed) * np.clip(t / .1, 0, 1)
        s_ = smax(s_, t - 0.150, 0.006)
        s_ = smax(s_, -(cap(q, joint("sh") + AD * .09, joint("sh") + AD * 0.30, 0.050, 0.064)), 0.004)
        d = smin(d, s_, 0.028)
        d = smax(d, hem - z, 0.006)
        d = smax(d, -prof(p, [hem - .06, hem + .10], A([0.184, 0.10]) * fat, A([0.154, 0.08]) * fat) if False else -smax(prof(p, [hem - .06, hem + .10], A([0.184, 0.10]) * fat, A([0.154, 0.08]) * fat), z - hem - .10, .01), 0.004)
        d = smax(d, z - 1.436, 0.018)
        d = smax(d, -cap(p, (0, 0.028, 1.412), (0, 0.030, 1.60), 0.060, 0.066), 0.008)
        v = (q[:, 0] - np.clip(z - neck, 0, 1) * 0.55) * 0.88
        v = np.maximum(v, p[:, 1] - 0.02)
        return smax(d, -v, 0.009)
    return f


def cuirass_f(p):
    q = p.copy()
    q[:, 0] = np.abs(q[:, 0])
    d = prof(p, [0.86, 0.93, 1.02, 1.18, 1.30, 1.39, 1.46], A([0.178, 0.168, 0.166, 0.178, 0.170, 0.112, 0.074]), A([0.140, 0.134, 0.131, 0.134, 0.124, 0.096, 0.068]), [0, 0, 0.002, 0.008, 0.014, 0.026, 0.034])
    d = smin(d, ell(q, (0.070, -0.050, 1.255), (0.092, 0.078, 0.064)), 0.045)
    for z in (1.172, 1.112, 1.052):
        d = smin(d, ell(q, (0.036, -0.098, z), (0.038, 0.040, 0.033)), 0.018)
    d = smax(d, -cap(p, (0, -0.152, 1.02), (0, -0.146, 1.33), 0.006), 0.012)
    d = np.abs(d + 0.004) - 0.0045
    d = smax(d, -cap(p, (0, 0.010, 1.40), (0, 0.010, 1.62), 0.088, 0.105), 0.006)
    d = smax(d, -cap(q, joint("sh") + A((0.028, 0, 0.004)), joint("sh") + A((0.2, 0, -0.06)), 0.066, 0.075), 0.006)
    d = smax(d, 0.905 + 0.03 * np.cos(q[:, 0] * 14) - p[:, 2], 0.004)
    rim = np.abs(length(np.stack([q[:, 0] * 0, 0 * q[:, 0], p[:, 2] - 0.921 - 0.03 * np.cos(q[:, 0] * 14)], -1))) - 0.007
    return smin(d, smax(d - 0.005, rim, 0.004), 0.002)


def straps_f(p):
    """leather strips at the shoulders and under the armour"""
    q = p.copy()
    q[:, 0] = np.abs(q[:, 0])
    a = np.arctan2(p[:, 0], -p[:, 1])
    z = p[:, 2]
    r1 = np.interp(z, [0.68, 0.95], [0.226, 0.170])
    d = np.abs(np.sqrt((p[:, 0]) ** 2 + (p[:, 1] * 1.22) ** 2) - r1) - 0.0045
    d = smax(d, np.abs(z - 0.81) - 0.125, 0.004)
    w = 2 * math.pi / 22
    d = smax(d, 0.0036 - np.abs((a + w / 2) % w - w / 2) * r1, 0.003)
    sh = joint("sh")
    t = (q - sh) @ AD
    s = q - sh - t[:, None] * AD
    rr = length(s)
    e = np.abs(rr - np.interp(t, [0.0, 0.16], [0.069, 0.084])) - 0.0042
    e = smax(e, np.abs(t - 0.075) - 0.070, 0.004)
    b = np.arctan2(s[:, 1], s @ A((math.cos(B.ARM), 0, math.sin(B.ARM))))
    w = 2 * math.pi / 11
    e = smax(e, 0.0030 - np.abs((b + w / 2) % w - w / 2) * rr, 0.003)
    return np.minimum(d, e)


def toga_f(fat):
    """a heavy sheet wound under the right arm and thrown over the left shoulder; the folds run with it"""
    def f(p):
        pts = [(-0.175 * fat, 0.030, 1.02), (-0.135 * fat, -0.110 * fat, 1.07), (-0.02, -0.150 * fat, 1.16), (0.075, -0.112 * fat, 1.28), (0.100, -0.005, 1.415), (0.095, 0.090 * fat, 1.30), (0.0, 0.140 * fat, 1.15), (-0.13 * fat, 0.105 * fat, 1.04), (-0.175 * fat, 0.030, 1.02)]
        d = None
        W = [.070, .078, .080, .062, .030, .050, .075, .075, .070]
        for i in range(len(pts) - 1):
            a, b = A(pts[i], float), A(pts[i + 1], float)
            h = np.clip(((p - a) @ (b - a)) / ((b - a) @ (b - a)), 0, 1)
            c = p - a - h[:, None] * (b - a)
            t = (b - a) / np.linalg.norm(b - a)
            o = np.cross(t, A((t[1], -t[0], 0)) / max(1e-6, math.hypot(t[0], t[1])))
            v = c @ o
            u = length(c - v[:, None] * o)
            vw = W[i] + (W[i + 1] - W[i]) * h
            e = np.sqrt((u / 0.026) ** 2 + (v / vw) ** 2)
            e = (e - 1) * 0.026 - 0.0075 * np.abs(np.sin(v * 95 + 2.0 * noise(p, 9, 3)))
            d = e if d is None else smin(d, e, 0.02)
        s = prof(p, [0.10, 0.50, 0.95, 1.10], A([0.26, 0.23, 0.175, 0.150]) * fat, A([0.23, 0.20, 0.140, 0.120]) * fat)  # the skirt of it
        an = np.arctan2(p[:, 0], -p[:, 1])
        s = s - 0.010 * np.abs(np.sin(an * 9 + 2.2 * p[:, 2] + 1.2 * noise(p, 5, 8)))
        s = smax(smax(s, p[:, 2] - 1.06, 0.02), 0.13 - p[:, 2], 0.01)
        return smin(d, s, 0.02)
    return f


def belt_f(z0=0.985, r=(0.166, 0.130), fat=1.0, w=0.021):
    def f(p):
        k = np.sqrt((p[:, 0] / (r[0] * fat)) ** 2 + (p[:, 1] / (r[1] * fat)) ** 2)
        d = np.abs((k - 1) * r[1] * fat) - 0.006
        d = smax(d, np.abs(p[:, 2] - z0) - w, 0.004)
        b = box(p, (0, -r[1] * fat - 0.004, z0), (0.026, 0.008, w + 0.005), 0.004)
        return smin(d, smax(b, -box(p, (0, -r[1] * fat - 0.012, z0), (0.016, 0.010, w - 0.006), 0.003), 0.002), 0.002)
    return f


def vest_f(fat):
    """a leather vest, open at the front"""
    sk = bare_f(fat)

    def f(p):
        q = p.copy()
        q[:, 0] = np.abs(q[:, 0])
        d = np.abs(sk(p) - 0.0095 - 0.002 * noise(p, 26, 2)) - 0.0048
        d = smax(d, np.where(p[:, 1] < 0.02, np.interp(p[:, 2], [0.88, 1.05, 1.2, 1.42], [0.112, 0.112, 0.088, 0.062]) * fat - q[:, 0], -0.05), 0.005)
        t = (q - joint("sh")) @ AD
        d = smax(d, np.where(q[:, 0] > 0.12, t - 0.030, -0.05), 0.006)
        d = smax(d, p[:, 2] - 1.418, 0.006)
        return smax(d, 0.93 - p[:, 2], 0.006)
    return f


def sash_f(fat):
    sk = bare_f(fat)

    def f(p):
        z = p[:, 2] - 0.935 - 0.06 * np.clip(p[:, 1] + 0.02, -1, 1)
        d = np.abs(sk(p) - 0.010 - 0.004 * np.sin(z * 230 + 3 * noise(p, 12, 4))) - 0.007
        return smax(d, np.abs(z) - 0.040, 0.008)
    return f


def legs_f(p):
    q = p.copy()
    q[:, 0] = np.abs(q[:, 0])
    hp, kn, an = joint("hip"), joint("knee"), joint("ank")
    d = smin(cap(q, hp, kn, 0.074, 0.050), cap(q, kn, an, 0.049, 0.034), 0.02)
    d = smin(d, ell(q, kn + A((0, 0.022, -0.11)), (0.046, 0.044, 0.10)), 0.025)
    return smin(d, ell(q, kn + A((0, -0.030, 0.0)), (0.032, 0.022, 0.036)), 0.02)


class Person(B.Char):
    beat, count = 1.0, 0  # how hard this body follows the beat; who is who

    def __init__(self, S, C, hair=None, hair_color="#2b1b12", s=1.0, hs=1.17, hands=("relax", "relax"), h=0.0065, hh=0.0018, legs=True):
        Person.made = getattr(Person, "made", -1) + 1; self.count = Person.made
        self.fat = C.get("fat", 1.0)
        C.setdefault("sleeve", "short"); C.setdefault("rib", False)
        super().__init__(S, C, hair, hair_color, s=s, hs=hs, hands=hands, h=h, hh=hh, legs=legs)
        self.h_ = h
        sk = F.skin_mat(S, False)
        bpy.data.objects.remove(self.top)
        bpy.data.objects.remove(self.armskin)
        self.on("limbs1", limbs_f, (-0.48, -0.08, 0.80), (0.48, 0.10, 1.42), sk, UP[2:])
        no = C.get("notop")
        if not C.get("armour"): self.on("bare4%.2f%d" % (self.fat, bool(no)), bare_f(self.fat, 0.0 if no else 1.0), (-0.26, -0.24, 0.84), (0.26, 0.18, 1.50), sk, UP)
        if not no:
            hem = C.get("hem", .60)
            self.on("tunic4%.2f %s" % (self.fat * C.get("slim", 1.0), (hem, C.get("vneck", 1.31), C.get("seed", 1), bool(C.get("belt")))), tunic_f(self.fat * C.get("slim", 1.0), hem, C.get("vneck", 1.31), C.get("seed", 1), bool(C.get("belt"))), (-0.36, -0.27, hem - .03), (0.36, 0.27, 1.47), C["mat"], UP + ["thR", "thL"], h=0.0052)
        if C.get("sash"):
            self.on("sash1%.2f" % self.fat, sash_f(self.fat), (-0.28, -0.26, 0.84), (0.28, 0.24, 1.03), C["sash"], ["hips", "chest"], h=0.0035)
        if C.get("pmat") is not None:
            bpy.data.objects.remove(self.pants)
            self.on("legs1", legs_f, (-0.20, -0.12, 0.05), (0.20, 0.14, 1.0), sk, ["hips", "thR", "shR", "thL", "shL"])
        if C.get("belt"):
            self.on("belt4%.2f%d" % (self.fat, bool(no)), belt_f(r=(0.153, 0.119) if not no else (0.148, 0.114), fat=self.fat), (-0.26, -0.24, 0.94), (0.26, 0.22, 1.03), C["belt"], ["hips", "chest"], h=0.003)
        if C.get("vest"):
            self.on("vest6%.2f" % self.fat, vest_f(self.fat), (-0.30, -0.24, 0.87), (0.30, 0.22, 1.47), C["vest"], UP, h=0.0045)
        if C.get("armour"):
            self.on("cuir6", cuirass_f, (-0.21, -0.18, 0.86), (0.21, 0.16, 1.46), C["armour"], ["hips", "chest"], h=0.0040)
            self.on("strap4", straps_f, (-0.34, -0.23, 0.66), (0.34, 0.23, 1.42), C.get("straps") or leather("#6b2018"), UP + ["thR", "thL"], h=0.0036)
        if C.get("toga"):
            self.on("toga5%.2f" % self.fat, toga_f(self.fat), (-0.32, -0.30, 0.10), (0.32, 0.30, 1.52), C["toga"], ["hips", "chest", "thR", "thL"], h=0.0065)

    def on(self, key, f, lo, hi, mat, use, h=None):
        """sculpt something on the resting body and let the bones carry it"""
        v, t, _ = mesh(key, f, lo, hi, h or self.h_, relax=3)
        o = meshobj(self.name + "_" + key[:5], v, t, mat, dict(rest=v))
        W = weights(v, use)
        if len(use) > 2 and "uaR" in use and not key.startswith("limbs"):  # the side of a shirt belongs to the body, the sleeve to the arm
            for sd, n in ((-1, "R"), (1, "L")):
                a = joint("sh", sd); D = AD * A((sd, 1, 1)); q = v - a
                h = q @ D; rad = length(q - h[:, None] * D)
                k = 1 - np.clip((rad - .066) / .034, 0, 1) ** 1.5
                k = k * (1 - np.clip((h - .20) / .06, 0, 1))
                for b in ("ua", "fa"):
                    W[:, use.index(b + n)] *= k * (b == "ua")
            low = W.sum(1) < 1e-3
            W[low, use.index("chest")] = 1
            W = W / W.sum(1, keepdims=True)
        for i, b in enumerate(use):
            g = o.vertex_groups.new(name=b)
            idx = np.nonzero(W[:, i])[0]
            qw = np.round(W[idx, i] * 40).astype(int)
            for k in np.unique(qw):
                if k:
                    g.add(idx[qw == k].tolist(), k / 40, "REPLACE")
        m = o.modifiers.new("a", "ARMATURE")
        m.object = self.arm
        o.parent = self.arm
        return o

    def key(self, frame, headt=(0, 0, 0), **k):
        for n, sd in (("R", -1), ("L", 1)):  # wide people hold their arms wide
            if k.get("hand" + n) is None:
                k["hand" + n] = ("c", *(joint("sh", sd) + A((sd * (0.060 + 0.42 * max(0, self.fat - 1.0)), -0.045, -0.480))))
        if frame is not None and self.beat:  # everybody moves on the beat
            a = groove.accent(self.count, self.beat)
            for q in ("headr", "bend", "hip"):
                o = k.get(q, (0, 0, 0)); k[q] = tuple(u + v for u, v in zip(o, a[q]))
            k["shrug"] = k.get("shrug", 0) + a["shrug"]
            b = k.get("brow", (0, 0)); k["brow"] = (b[0] + a["brow"], b[1] + a["brow"])
        super().key(frame, headt=(headt[0], headt[1] - 0.004, headt[2] + 0.050), **k)
        if getattr(self, "cape", None):
            self.cape(frame)


# ----------------------------------------------------------------------------------------------- headwear
def on_head(P, o):
    o.parent = P.head.e
    return o


def band(P, color, z=0.066, w=0.017, tilt=0.12, knot=True, mat=None):
    """a rag tied round the head"""
    S = P.S
    sk = F.skull(S)

    def f(p):
        zz = p[:, 2] - z - tilt * p[:, 1] * -1 * -1
        d = np.abs(sk(p) - 0.0065) - 0.0042 - 0.0016 * np.sin(zz * 700 + 2.5 * noise(p, 30, 3))
        return smax(d, np.abs(zz) - w - 0.003 * noise(p, 18, 6), 0.004)
    v, t, _ = mesh("band4" + repr((sorted((k, x) for k, x in S.items() if k in ("w", "jaw", "long", "fat", "chin")), z, w, tilt)), f, (-0.13, -0.13, z - 0.06), (0.13, 0.16, z + 0.06), 0.0026)
    m = mat or linen(color)
    on_head(P, meshobj("band", v, t, m, dict(rest=v)))
    if knot:
        for s, L in ((-1, .11), (1, .085)):
            g = grid(8, 16, lambda u, w_: (s * (0.012 + 0.018 * w_) + (u - .5) * .034 * (1 + w_ * .5), 0.142 + .02 * np.sin(w_ * 5 + s) + .012 * w_, z + 0.03 - w_ * L + .004 * np.sin(u * 9)), m, "tail", thick=0.003)
            on_head(P, g)


def scarf(P, color, z=0.050, dots=None):
    """a cloth bound over the whole head"""
    S = P.S
    sk = F.skull(S)

    def f(p):
        zz = p[:, 2] - z - 0.50 * np.clip(-p[:, 1] - 0.0, -0.10, 0.1) * 0.35
        a = np.arctan2(p[:, 0], p[:, 1] - 0.10)
        d = np.abs(sk(p) - 0.0070 - 0.0024 * np.sin(a * 16 + 3 * noise(p, 14, 2))) - 0.0036
        d = smax(d, -zz, 0.004)
        return smin(d, ell(p, (0, 0.140, 0.035), (0.026, 0.020, 0.022)), 0.010)
    v, t, _ = mesh("scarf3" + repr((sorted((k, x) for k, x in S.items() if k in ("w", "jaw", "long", "fat", "chin")), z)), f, (-0.13, -0.13, -0.02), (0.13, 0.18, 0.18), 0.0028)
    on_head(P, meshobj("scarf", v, t, linen(color, dots), dict(rest=v)))


def patch(P, side=-1):
    f = F.head_f(P.S)
    ex, ey, ez = P.S["eye"]
    m = leather("#1a1210")
    n = 26
    a = np.linspace(0, 2 * math.pi, n, endpoint=False)
    V, Q = [], []
    for j, rr in enumerate(np.linspace(0.0, 0.029, 7)):
        for t in a:
            V.append((side * ex + rr * math.cos(t), -0.150, ez + 0.002 + rr * math.sin(t) * (0.92 if math.sin(t) > 0 else 1.05)))
    V = A(V)
    for _ in range(60):
        V[:, 1] += np.clip(f(V) - 0.003, -0.002, 0.01)
    er = P.S["eye_r"]
    V[:, 1] = np.minimum(V[:, 1], ey - er * 1.02)
    for j in range(6):
        for i in range(n):
            Q.append((j * n + i, j * n + (i + 1) % n, (j + 1) * n + (i + 1) % n, (j + 1) * n + i))
    o = meshobj("patch", V, A(Q), m)
    md = o.modifiers.new("s", "SOLIDIFY"); md.thickness, md.offset = 0.004, 0
    on_head(P, o)
    sk = F.skull(P.S)

    def g(p):
        zz = p[:, 2] - (0.034 - side * 0.45 * p[:, 0]) + 0.10 * p[:, 1]
        return smax(np.abs(sk(p) - 0.0045) - 0.0022, np.abs(zz) - 0.0040, 0.002)
    v, t, _ = mesh("strap4" + repr((side, P.S["w"], P.S["fat"])), g, (-0.13, -0.13, -0.08), (0.13, 0.15, 0.15), 0.0024)
    on_head(P, meshobj("strap", v, t, m))


def earring(P, side=1, r=0.013, mat=None):
    pts = [(math.cos(a) * r, math.sin(a) * r) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)]
    cu = bpy.data.curves.new("ring", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.0026, 3
    sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1); sp.use_cyclic_u = True
    for b, (x, z) in zip(sp.points, pts):
        b.co = (0, x, z, 1)
    cu.materials.append(mat or gold())
    o = link(bpy.data.objects.new("ring", cu))
    o.location = (side * 0.100 * P.S["w"], 0.014, -0.008 - 0.034 * P.S["ear"] - r * .8)
    on_head(P, o)


def laurel(P, c="#d9a33c"):
    """a wreath of gilded leaves"""
    sk = F.skull(P.S)
    m = gold(c, 0.32) if c != "green" else pbr("#4f6b2c", 0.45, var=.2)
    V, Q = [], []
    r = np.random.default_rng(4)
    for s in (-1, 1):
        for j in range(15):
            for row in range(3):
                a = s * (0.16 + j * 0.175 + row * 0.05)
                p = A([[math.sin(a) * 0.2, 0.016 - math.cos(a) * 0.2, 0.066 + 0.028 * (1 - math.cos(a)) * 0.0 - 0.018 * (1 - math.cos(a)) + (row - 1) * 0.010]])
                for _ in range(40):
                    d = sk(p) - 0.013
                    p[:, :2] -= (p[:, :2] - A((0, 0.016))) / length(p[:, :2] - A((0, 0.016)))[:, None] * d[:, None]
                n = F.grad(sk, p)[0]
                t = np.cross(n, A((0, 0, 1.0))) * -s  # toward the brow
                t = t + A((0, 0, (row - 1) * 0.62 + r.normal(0, .10))) + n * (0.28 + r.normal(0, .08))
                t /= np.linalg.norm(t)
                b = np.cross(t, n); b /= np.linalg.norm(b)
                k0 = len(V)
                L, Wd = 0.034, 0.0085
                for u, wd in ((0, .15), (.3, .85), (.6, .9), (.85, .45), (1, .02)):
                    for e in (-1, 0, 1):
                        V.append(p[0] + t * L * u + b * Wd * wd * e + n * (0.0035 * (1 - abs(e)) - 0.006 * (u - .5) ** 2 * 4 * .6))
                for u in range(4):
                    for e in range(2):
                        i = k0 + u * 3 + e
                        Q.append((i, i + 1, i + 4, i + 3))
    o = meshobj("laurel", A(V), A(Q), m)
    md = o.modifiers.new("s", "SOLIDIFY"); md.thickness = 0.0018
    on_head(P, o)


def helmet(P, mat=None, crest="#b3261e", h=0.0032):
    m = mat or bronze()

    def f(p):
        q = p.copy(); q[:, 0] = np.abs(q[:, 0])
        o = ell(p, (0, 0.020, 0.052), (0.112, 0.130, 0.122))
        o = smin(o, box(p, (0, 0.028, -0.010), (0.105, 0.105, 0.05), 0.05), 0.04)
        d = np.abs(o + 0.004) - 0.0038
        zc = np.interp(p[:, 1], [-0.10, -0.03, 0.0, 0.15], [0.058, 0.045, -0.02, -0.075])
        d = smax(d, zc - p[:, 2], 0.004)
        cheek = np.abs(o + 0.006) - 0.0036  # cheek guards
        cz = np.maximum(np.maximum(-0.120 - p[:, 2], p[:, 2] - 0.03), np.maximum(p[:, 1] - 0.012, -0.062 - p[:, 1] - 0.25 * (p[:, 2] + 0.03)))
        ck = box(q, (0.099, -0.028, -0.045), (0.006, 0.034, 0.070), 0.012)
        d = smin(d, smax(ck, cz - 0.01, 0.004), 0.003)
        brow = smax(np.abs(o - 0.001) - 0.0062, np.abs(p[:, 2] - zc - 0.007) - 0.0065, 0.003)
        d = np.minimum(d, smax(brow, p[:, 1] - 0.02, 0.003))
        nk = ell(p, (0, 0.165, -0.082), (0.112, 0.060, 0.012))
        d = smin(d, smax(nk, -(p[:, 1] - 0.10), 0.004), 0.006)
        if crest:
            d = smin(d, box(p, (0, 0.03, 0.180), (0.008, 0.085, 0.010), 0.006), 0.004)
        return d
    v, t, _ = mesh("helm5" + str(bool(crest)), f, (-0.14, -0.14, -0.14), (0.14, 0.24, 0.21), h)
    on_head(P, meshobj("helm", v, t, m))
    if crest:
        n = 420
        r = np.random.default_rng(2)
        a = np.linspace(-1.15, 1.75, n)
        o = np.stack([r.normal(0, 0.005, n), 0.025 + np.sin(a) * 0.112, 0.062 + np.cos(a) * 0.122], -1)
        dr = np.stack([r.normal(0, .10, n), np.sin(a), np.cos(a)], -1)
        k = 6
        P_ = o[:, None] + dr[:, None] * (np.linspace(0, 1, k)[None, :, None] * 0.062 * r.uniform(.88, 1.06, n)[:, None, None])
        on_head(P, F.curves("crest", P_, F.taper(k, 0.0040, .45, .7), F.lock_mat(crest)))


# ------------------------------------------------------------------------------------------------ capes
def cape(P, color, w=0.34, L=1.05, wind=0.0, lift=0.0, over=True, stripe=None):
    """a cloak pinned at the shoulders; two shape keys a quarter wave apart make it travel"""
    m = linen(color, stripe)
    nx, nz = 44, 40

    def at(u, v, ph, wd):
        a = (u - .5) * 2
        x = a * (w * (.60 + .55 * v))
        y = 0.095 + 0.055 * (1 - a ** 2) + 0.16 * v ** 1.2 + 0.035 * np.sin(a * 11 + ph) * (0.25 + v) + (0.05 + wd * .25) * v * np.sin(v * 6 - ph + a * 2)
        y = y + wd * (0.75 * v ** 1.3)
        z = 1.415 - 0.050 * a ** 2 - v * L * (1 - .38 * min(1, wd)) + lift * v ** 1.5 + 0.03 * wd * np.sin(v * 7 - ph) * v
        k = np.clip(1 - v / .10, 0, 1)
        y = y * (1 - k * a ** 2 * .75) + k * a ** 2 * .75 * -0.02
        return np.stack(np.broadcast_arrays(x, y, z), -1).reshape(-1, 3)
    uu, vv = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, nz), indexing="ij")
    b = at(uu, vv, 0, wind)
    i = (np.arange(nx - 1)[:, None] * nz + np.arange(nz - 1)[None]).ravel()
    q = np.stack([i, i + nz, i + nz + 1, i + 1], -1)
    o = meshobj("cape", b, q, m, dict(rest=b))
    o.shape_key_add(name="Basis")
    for n_, ph in (("a", math.pi / 2), ("b", math.pi), ("c", 3 * math.pi / 2)):
        sk = o.shape_key_add(name=n_)
        sk.slider_min = -1
        sk.data.foreach_set("co", at(uu, vv, ph, wind).astype(np.float32).ravel())
    md = o.modifiers.new("s", "SOLIDIFY"); md.thickness = 0.007
    ss = o.modifiers.new("ss", "SUBSURF"); ss.levels = ss.render_levels = 1
    if over:  # the roll of cloth over the collar, and two brooches
        P.on("roll2", lambda p: polycap(np.abs(p) * A((1, 0, 0)) + p * A((0, 1, 1)), [(0.0, 0.100, 1.425), (0.085, 0.070, 1.445), (0.135, 0.005, 1.425), (0.105, -0.080, 1.385)], [0.026, 0.028, 0.026, 0.012], 0.02) - 0.004 * np.sin(p[:, 2] * 260 + 4 * noise(p, 14, 3)), (-0.19, -0.13, 1.34), (0.19, 0.16, 1.50), m, ["chest"], h=0.0045)
        for s in (-1, 1):
            g = lathe([(0.0, -0.006), (0.017, -0.004), (0.019, 0.002), (0.011, 0.007), (0.0, 0.009)], gold(), seg=24)
            g.parent, g.parent_type, g.parent_bone = P.arm, "BONE", "chest"
            g.matrix_parent_inverse = (P.arm.matrix_world @ P.B["chest"] @ Matrix.Translation((0, 0.1, 0))).inverted()
            g.location, g.rotation_euler = (s * 0.103, -0.094, 1.384), (math.pi / 2 - .3, 0, s * .4)
    sp = 5.0 + 5 * wind

    def key(frame):
        put(o, P.Hc, frame)
        if frame is None:
            return
        ph = frame / 24 * sp
        c, s = math.cos(ph), math.sin(ph)
        # weights on four quarter phases that add up to one travelling wave
        KB = o.data.shape_keys.key_blocks
        for n_, v_ in (("a", s / 2), ("b", (1 - c) / 2), ("c", -s / 2)):
            KB[n_].value = v_
            KB[n_].keyframe_insert("value", frame=frame)
    P.cape = key
    return o


# ------------------------------------------------------------------------------------------------- cast
PURPLE, CRIMSON = "#5b1740", "#8f1620"


def hero_spec(**k):
    return F.spec(**{**dict(name="hero", lips=.82, stub=.18, chin=1.12, jaw=.98, nose=1.08, hook=.25, iris="#4d8fb8", skin="#edbd98", brow="#4a2a16"), **k})


def hero(kind="tunic", hands=("relax", "relax"), wet=0.0, **k):
    """tunic: the student; captive: the same, a month later; armour: what comes back"""
    S = hero_spec()
    pm = F.skin_mat(S, False)
    base = dict(pants="#d9a27c", pmat=pm, shoe="#5a3420", sole="#3a2416")
    if kind == "armour" or kind == "triumph":
        C = dict(base, top=CRIMSON, mat=linen("#7d1a1c"), armour=gold("#c98f34", .30) if kind == "triumph" else bronze("#b07a34"), straps=leather("#5a1a14"), hem=.62, slim=.86, vneck=1.6)
    else:
        C = dict(base, top="#ece4d2", mat=linen("#efe6d3", "#6b1a3a", dirt=.55 if kind == "captive" else 0), vneck=1.30, hem=.62, belt=leather("#6b3d20"))
    P = Person(S, C, F.roman(L=.068, wet=wet), "#6e4322", hands=hands, **k)
    if kind == "triumph":
        laurel(P)
    return P


def boss(hands=("relax", "relax"), **k):
    S = F.spec(name="boss", skin="#a9704a", w=1.10, jaw=1.12, nose=1.35, nose_w=1.35, hook=.8, old=1.0, iris="#3a2414", brow="#17100c", brow_w=1.6, ear=1.15, neck=1.25, beard=dict(n=320, L=.095), beardc="#1c120d", lipc="#9a5140")
    C = dict(top="#3a2418", notop=True, bare=True, vest=leather("#5a2d18"), sash=linen("#a5762a"), pants="#5a2430", fat=1.14, shoe="#2e1c12", hem=.9)
    P = Person(S, C, None, s=1.05, hs=1.17, hands=hands, **k)
    band(P, "#a3231f")
    earring(P, 1); earring(P, -1)
    return P


def skinny(hands=("relax", "relax"), **k):
    S = F.spec(name="skinny", skin="#c98f63", w=.90, jaw=.86, chin=.9, long=1.05, nose=1.5, hook=1.0, nose_w=.95, old=.5, iris="#5a6b2c", brow="#20140d", ear=1.25, stub=.8, neck=.85)
    C = dict(top="#3f6f78", mat=linen("#3f7480", "#d8c08a", sx=.0, sw=.02, dirt=.5), vneck=1.31, hem=.74, belt=pbr("#b8862c", .7, bump=(90, .4, .003)), pants="#3a3128", loose=.92, shoe="#3a2416")
    P = Person(S, C, F.coils(n=420, L=.050, r0=.0048), "#1d1410", s=.99, hs=1.13, hands=hands, **k)
    earring(P, 1, .010)
    return P


def big(hands=("relax", "relax"), **k):
    S = F.spec(name="big", skin="#e2a07c", w=1.10, jaw=1.10, fat=1.05, nose=.9, nose_w=1.5, old=.3, iris="#4a7a8a", brow="#8a3a16", brow_w=1.4, neck=1.35, flush=.95, beard=dict(n=300, L=.060, wave=.007), beardc="#a5461a")
    C = dict(top="#6f7a35", mat=linen("#6d7a3a", dirt=.6), vneck=1.30, hem=.74, fat=1.24, belt=leather("#3a2014"), pants="#4a3a2c", shoe="#2e1c12")
    P = Person(S, C, None, s=1.0, hs=1.17, hands=hands, **k)
    scarf(P, "#c98a2e", dots="#7a2a1c")
    return P


def oldie(hands=("relax", "relax"), **k):
    S = F.spec(name="oldie", skin="#b98259", w=.98, jaw=.96, nose=1.3, nose_w=1.2, old=1.2, iris="#6b7a86", brow="#cfc8bc", brow_w=1.7, scar=1, neck=.95, beard=dict(n=280, L=.080, wave=.006), beardc="#bdb5a8")
    C = dict(top="#6b4a6b", mat=linen("#75506e", dirt=.7), vneck=1.29, hem=.74, belt=leather("#4a2a18"), pants="#3a3340", shoe="#2e1c12")
    P = Person(S, C, F.mane(L=.12), "#c9c2b6", s=.98, hs=1.12, hands=hands, **k)
    patch(P, -1)
    return P


def governor(hands=("relax", "relax"), **k):
    S = F.spec(name="governor", skin="#eab795", w=1.04, jaw=1.06, fat=1.0, nose=1.15, nose_w=1.25, hook=.5, old=.8, iris="#6b5a2c", brow="#8f8a80", brow_w=1.2, neck=1.3, flush=.9, ear=1.15, bags=.8)
    C = dict(top="#efe6d3", mat=linen("#efe6d3"), fat=1.22, hem=.62, toga=linen("#e9ddc6", PURPLE, sx=.02, sw=.012), pants="#d9a27c", shoe="#7a2018")
    P = Person(S, C, F.roman(n=420, L=.055, front=.112), "#b9b2a6", s=.98, hs=1.15, hands=hands, **k)
    return P


SOLD = [dict(skin="#e5b08a", jaw=1.08, chin=1.15, iris="#5a4326", stub=.7), dict(skin="#b87e55", w=1.02, nose=1.25, nose_w=1.2, iris="#2e1c10", stub=.5), dict(skin="#8a5638", w=1.02, nose_w=1.35, lips=1.25, iris="#20130c", brow="#120c0a"), dict(skin="#efc3a2", w=.95, jaw=.92, nose=.9, iris="#3f6f8f", brow="#9a5a24")]


def soldier(i=0, hands=("relax", "relax"), crest=True, **k):
    S = F.spec(name=f"sold{i}", seed=i + 2, **SOLD[i % 4])
    C = dict(top=CRIMSON, mat=linen("#8a1c1c"), armour=steel("#8f949c", .34), straps=leather("#4a1a14"), hem=.62, slim=.86, vneck=1.6, pants="#d9a27c", pmat=F.skin_mat(S, False), shoe="#3a2214")
    P = Person(S, C, None, s=1.0 + .02 * (i % 3), hs=1.13, hands=hands, **k)
    helmet(P, bronze("#b98a44"), "#b3261e" if crest else None)
    return P
