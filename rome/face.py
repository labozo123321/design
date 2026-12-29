"""Clay heads: long jaws, heavy brows, small lidded eyes, a wide grin with a real row of teeth, hair in thick modelled locks.
Drop-in for film/head.py (body.Char only needs Head, skin_mat and spec)."""
import math, os, sys
import numpy as np
import bpy
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../film"))
from sdf import A, box, cap, ell, fbm, length, mesh, noise, polycap, smax, smin, sphere
from bl import MATS, N, link, meshobj, srgb
import head as H0

MZ, MW = -0.099, 0.041  # height of the lip line, half the width of the mouth
NECK0, NECK1 = (0, 0.026, -0.095), (0, 0.044, -0.37)


def spec(**k):
    d = dict(name="x", skin="#edbd98", w=1.0, jaw=1.0, chin=1.0, long=1.0, cheek=1.0, fat=0.0, nose=1.0, nose_w=1.0, hook=0.0, eye=(0.0365, -0.0765, 0.004), eye_r=0.0222, ear=1.0, lips=1.0,
             iris="#4f86a8", flush=0.5, brow="#4a2c18", brow_w=1.0, brow_h=0.0, seed=1, lipc="#b0604e", old=0.0, stub=0.0, scar=0, neck=1.0, bags=0.25)
    d.update(k)
    return d


def zl(S, z):
    """heads differ in length below the eyes"""
    return z


def skull(S, grow=0.0):
    w, L = S["w"], S["long"]

    def f(p):
        d = ell(p, (0, 0.018, 0.052), (0.091 * w, 0.110, 0.100))
        d = smin(d, box(p, (0, -0.006, -0.066 * L), (0.071 * w * S["jaw"], 0.076, 0.090 * L), 0.058), 0.055)
        d = smin(d, ell(p, (0, -0.066, -0.143 * L), (0.036 * S["chin"], 0.030, 0.027)), 0.035)
        if S["fat"]:
            q = np.abs(p) * A((1, 0, 0)) + p * A((0, 1, 1))
            d = smin(d, ell(q, (0.044, -0.030, -0.085), (0.052 * S["fat"], 0.058, 0.055)), 0.04)
            d = smin(d, ell(p, (0, -0.030, -0.165), (0.062 * S["fat"], 0.052, 0.036)), 0.04)
        return d - grow

    return f


def head_f(S):
    w, L = S["w"], S["long"]
    ex, ey, ez = S["eye"]
    er = S["eye_r"]
    sk = skull(S)

    def f(p):
        q = p.copy()
        q[:, 0] = np.abs(q[:, 0])
        d = sk(p)
        # cheekbone, brow shelf, temple hollow
        d = smin(d, ell(q, (0.052 * w, -0.058, -0.034), (0.026 * S["cheek"], 0.024, 0.020 * S["cheek"])), 0.034)
        d = smin(d, cap(q, (0.013, -0.090, 0.034), (0.060 * w, -0.070, 0.036), 0.0135), 0.020)
        d = smax(d, -ell(q, (0.108 * w, -0.045, 0.030), (0.022, 0.035, 0.030)), 0.03)
        # the hollow under the cheekbone
        d = smax(d, -ell(q, (0.096 * w * S["jaw"], -0.052, -0.080), (0.015 * (1 - S["fat"] * .6), 0.034, 0.028)), 0.03)
        # sockets, and the lower lid's bed
        d = smax(d, -ell(q, (ex, ey - 0.012, ez), (er * 1.06, er * 1.20, er * 1.03)), 0.007)
        e = q - A((ex, ey, ez))
        fill = smax(length(e) - er * 1.155, (e[:, 2] * math.cos(0.30) + e[:, 1] * math.sin(0.30) * 0.35 + er * 1.15 * math.sin(0.55)), 0.006)
        d = smin(d, fill, 0.010)
        hood = smax(length(e) - er * 1.19, er * 0.62 - e[:, 2] - 0.18 * e[:, 0], 0.006)  # heavy skin over the upper lid
        d = smin(d, hood, 0.008)
        b = S["bags"]
        if b:
            arc = e[:, 2] + er * (1.22 - 0.22 * (e[:, 0] / er) ** 2)
            on = np.exp(-(e[:, 0] / (er * 0.95)) ** 4) * (e[:, 1] < 0)
            d = d - 0.0020 * b * np.exp(-(arc / (er * 0.22)) ** 2) * on + 0.0032 * b * np.exp(-((arc + er * 0.38) / (er * 0.12)) ** 2) * on
        # nose
        ns, nw, hk = S["nose"], S["nose_w"], S["hook"]
        ty = -0.104 - 0.026 * ns
        d = smin(d, polycap(p, [(0, -0.089, 0.026), (0, -0.099 - 0.012 * ns - 0.010 * hk, -0.004), (0, ty, -0.040 - 0.004 * hk)], [0.0085, 0.0100, 0.0125 * nw], 0.01), 0.014)
        d = smin(d, ell(p, (0, ty - 0.002, -0.044 - 0.005 * hk), (0.0168 * nw, 0.0150, 0.0138)), 0.007)
        d = smin(d, ell(q, (0.0145 * nw, -0.107, -0.046), (0.0110, 0.0150, 0.0108)), 0.010)
        d = smax(d, -ell(q, (0.0082 * nw, ty + 0.010, -0.0575), (0.0046, 0.0068, 0.0060)), 0.004)
        # mouth: a mound, lips, a slit, a cavity
        d = smin(d, ell(p, (0, -0.074, MZ + 0.002), (0.052, 0.034, 0.034)), 0.022)
        fold = polycap(q, [(0.0235 * nw, -0.112, -0.046), (0.037, -0.105, -0.066), (0.050, -0.086, -0.093), (0.052, -0.080, -0.112)], [0.0030, 0.0030, 0.0026, 0.0012])
        d = smax(d, -fold, 0.010)
        li = S["lips"]
        zc = MZ + 0.0016 * np.cos(np.clip(p[:, 0] / MW, -1, 1) * math.pi)
        up = polycap(q, [(0.0, -0.1075, MZ + 0.0055), (0.013, -0.1068, MZ + 0.0070), (MW, -0.0850, MZ + 0.0010)], [0.0052 * li, 0.0056 * li, 0.0020], 0.004)
        lo = polycap(q, [(0.0, -0.1065, MZ - 0.0070), (0.018, -0.1040, MZ - 0.0062), (MW - 0.002, -0.0850, MZ - 0.0008)], [0.0075 * li, 0.0066 * li, 0.0020], 0.004)
        d = smin(smin(d, up, 0.007), lo, 0.007)
        sl = np.maximum(np.maximum(np.abs(p[:, 2] - zc) - 0.0024 * np.clip(1.15 - q[:, 0] / MW, 0.35, 1), q[:, 0] - MW), np.maximum(-0.135 - p[:, 1], p[:, 1] + 0.070))
        d = smax(d, -sl, 0.0012)
        d = np.maximum(d, -ell(p, (0, -0.066, MZ), (0.0385, 0.0350, 0.0170)))
        d = smax(d, -cap(p, (0, -0.119, -0.064), (0, -0.117, MZ + 0.015), 0.0030), 0.007)
        d = smax(d, -cap(q, (0, -0.112, MZ - 0.0215), (0.020, -0.103, MZ - 0.0205), 0.0035), 0.016)  # under the lip
        if S["chin"] > 1.0:
            d = smax(d, -cap(p, (0, -0.104, -0.139 * L), (0, -0.098, -0.156 * L), 0.0018), 0.008)
        if S["old"]:  # a life outdoors
            o, z = S["old"], p[:, 2]
            fr = np.clip((-p[:, 1] - 0.05) / 0.03, 0, 1)
            for k, zz in enumerate((0.068, 0.083, 0.098)):
                d = d + 0.0022 * o * fr * np.exp(-((z - zz - 0.004 * np.cos(q[:, 0] * 60 + k)) / 0.0022) ** 2) * np.clip((0.056 - q[:, 0]) / 0.012, 0, 1)
            for a in (-0.35, 0.05, 0.45):  # crow's feet
                x0 = ex + er * 1.25
                t = q[:, 0] - x0
                d = d + 0.0018 * o * np.exp(-((z - ez - a * t) / 0.0016) ** 2) * np.clip(t / 0.004, 0, 1) * np.clip((0.022 - t) / 0.008, 0, 1) * (p[:, 1] < 0)
        if S["ear"] > 0:
            s = S["ear"]
            c0 = 0.094 * w
            o = q - A((c0, 0.020, -0.008))
            ca, sa = math.cos(0.5), math.sin(0.5)
            o = np.stack([o[:, 0] * ca - o[:, 1] * sa, o[:, 0] * sa + o[:, 1] * ca, o[:, 2]], -1)
            e = ell(o, (0.004, 0, 0), (0.0095 * s, 0.022 * s, 0.034 * s))
            e = smax(e, -ell(o, (0.0145, -0.004, 0.003), (0.0095 * s, 0.013 * s, 0.022 * s)), 0.005)
            e = smin(e, ell(o, (0.006, -0.002, -0.027 * s), (0.008 * s, 0.011 * s, 0.011 * s)), 0.006)
            d = smin(d, e, 0.010)
        # a long neck with its cords
        nk = cap(p, NECK0, NECK1, 0.045 * S["neck"], 0.054 * S["neck"])
        nk = smin(nk, cap(q, (0.052 * w, 0.030, -0.085), (0.014, -0.010, -0.33), 0.0095, 0.010), 0.022)
        nk = smin(nk, ell(p, (0, -0.0130 + 0.004 * (1 - S["neck"]), -0.204), (0.012, 0.014, 0.017)), 0.022)
        d = smin(d, nk, 0.020)
        if S["scar"]:
            d = smax(d, -cap(p, (0.052, -0.098, 0.060), (0.030, -0.100, -0.040), 0.0022), 0.005)
        # thumb-worked clay, not plastic
        return d - 0.0006 * noise(p, 60, S["seed"]) - 0.0010 * noise(p, 24, S["seed"] + 3)

    return f


def paint(S):
    ex, ey, ez = S["eye"]

    def red(p):
        q = np.abs(p[:, 0])
        front = np.clip((-p[:, 1] - 0.02) / 0.04, 0, 1)
        o = np.exp(-((q - 0.054) / 0.024) ** 2 - ((p[:, 2] + 0.045) / 0.024) ** 2) * front
        o += 1.1 * np.exp(-(((p - A((0, -0.130, -0.044))) / 0.020) ** 2).sum(-1))
        o += 0.9 * (q > 0.095 * S["w"]) * (np.abs(p[:, 2]) < 0.05) + 0.4 * np.exp(-((p[:, 2] + 0.150) / 0.014) ** 2) * front
        return np.clip(o * S["flush"], 0, 1)

    def dark(p):
        q = np.abs(p[:, 0])
        o = 0.55 * np.exp(-np.hypot((q - ex) / 0.030, (p[:, 2] - ez) / 0.024) ** 2) * (p[:, 1] < -0.02)
        return np.clip(o, 0, 1)

    def stub(p):
        q = np.abs(p[:, 0])
        z = p[:, 2]
        top = np.interp(q, [0, 0.02, 0.045, 0.07, 0.09], [-0.062, -0.064, -0.070, -0.050, -0.010])
        o = np.clip((top - z) / 0.012, 0, 1) * np.clip((z + 0.178) / 0.02, 0, 1) * np.clip((0.045 - p[:, 1]) / 0.03, 0, 1)
        return o * S["stub"]

    def lip(p):
        q = np.abs(p[:, 0])
        k = np.clip(q / (MW + 0.001), 0, 1)
        top = MZ + 0.0125 * S["lips"] - 0.0105 * k ** 2 + 0.0014 * np.exp(-((q - 0.012) / 0.007) ** 2)
        bot = MZ - 0.0150 * S["lips"] + 0.0135 * k ** 2
        e = np.minimum(top - p[:, 2], p[:, 2] - bot) / 0.003
        return np.clip(e + 0.5, 0, 1) * (q < MW + 0.001) * (p[:, 1] < -0.080)

    def inside(p):
        return ((p[:, 1] > -0.0985 + 8.0 * p[:, 0] ** 2) & (p[:, 1] < -0.030) & (np.abs(p[:, 0]) < MW) & (np.abs(p[:, 2] - MZ) < 0.0145)).astype(float)

    return dict(red=red, dark=dark, stub=stub, lip=lip, inside=inside)


def skin_mat(S, face=True):
    k = ("clay", S["skin"], S["lipc"], face, S["stub"] > 0)
    if k in MATS:
        return MATS[k]
    g = N("clay")
    c = A(srgb(S["skin"]))
    col = g.ramp(g.noise(16, 3), [(0.3, tuple(c * 0.92)), (0.7, tuple(np.minimum(1, c * 1.07)))])
    if face:
        col = g.mix(g.math("MULTIPLY", g.attr("red"), 0.62), col, tuple(np.minimum(1, c * A((1.02, 0.50, 0.42)))))
        col = g.mix(g.math("MULTIPLY", g.attr("dark"), 0.42), col, tuple(c * A((0.55, 0.36, 0.36))))
        col = g.mix(g.math("MULTIPLY", g.attr("stub"), 0.42), col, tuple(c * A((0.42, 0.40, 0.42))))
        col = g.mix(g.math("MULTIPLY", g.attr("lip"), 0.60), col, S["lipc"])
        col = g.mix(g.attr("inside"), col, "#2a0b0c")
    rough = g.math("ADD", 0.40, g.math("MULTIPLY", g.noise(70, 3), 0.14))
    n = g.bump(g.math("ADD", g.noise(170, 3), g.math("MULTIPLY", g.noise(700, 2), 0.35)), 0.22, 0.0016)
    g.pbr(Base_Color=col, Roughness=rough, Subsurface_Weight=0.42, Subsurface_Radius=(0.016, 0.005, 0.0026), Subsurface_Scale=1.0, Normal=n, Specular_IOR_Level=0.42, Coat_Weight=0.08, Coat_Roughness=0.30)
    MATS[k] = g.m
    return g.m


def lock_mat(color, rough=0.46):
    """hair as clay: a painted lock with a soft shine"""
    k = ("lock", str(color))
    if k in MATS:
        return MATS[k]
    g = N("lock")
    info = g.n("ShaderNodeHairInfo")
    c = A(srgb(color))
    col = g.ramp(info.outputs["Random"], [(0.0, tuple(c * 0.62)), (0.5, tuple(c)), (1.0, tuple(np.minimum(1, c * 1.45)))])
    col = g.mix(g.math("MULTIPLY", g.math("SUBTRACT", 1.0, info.outputs["Intercept"], clamp=True), 0.45), col, tuple(c * 0.35))
    g.pbr(Base_Color=col, Roughness=rough, Specular_IOR_Level=0.45, Sheen_Weight=0.15)
    MATS[k] = g.m
    return g.m


def eye_mat(iris):
    k = ("ceye", iris)
    if k in MATS:
        return MATS[k]
    g = N("ceye")
    s = g.n("ShaderNodeSeparateXYZ", Vector=g.coord("Object"))
    r = g.math("SQRT", g.math("ADD", g.math("POWER", s.outputs[0], 2.0), g.math("POWER", s.outputs[2], 2.0)))
    r = g.math("ADD", r, g.math("MULTIPLY", g.math("GREATER_THAN", s.outputs[1], 0.0), 2.0))
    c = A(srgb(iris))
    ic = g.ramp(r, [(0.20, tuple(np.minimum(1, c * 1.7 + 0.03))), (0.38, tuple(c)), (0.475, tuple(c * 0.30))])
    col = g.mix(g.math("MULTIPLY", g.math("SUBTRACT", r, 0.475), 34.0, clamp=True), ic, g.ramp(r, [(0.5, "#efe8dc"), (0.95, "#d2b09c")]))
    col = g.mix(g.math("MULTIPLY", g.math("SUBTRACT", r, 0.215), 40.0, clamp=True), "#060404", col)
    g.pbr(Base_Color=col, Roughness=0.25, Coat_Weight=1.0, Coat_Roughness=0.04, Specular_IOR_Level=0.45)
    MATS[k] = g.m
    return g.m


def grad(f, p, e=0.002):
    return H0.grad(f, p, e)


def curves(name, P, rad, mat):
    return H0.curves_obj(name, P, np.nan_to_num(rad, nan=0.0008), mat)


# ------------------------------------------------------------------------------------------- hair in locks
def scalp(S, n, seed, line, jit=0.002):
    """evenly spread roots above the hairline"""
    r = np.random.default_rng(seed)
    f = skull(S)
    i = np.arange(n * 5) + 0.5
    ph, th = np.arccos(1 - 2 * i / (n * 5)), math.pi * (1 + 5 ** 0.5) * i
    d = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], -1)
    p = A((0, 0.016, 0.03)) + d * 0.112
    for _ in range(5):
        p = p - f(p)[:, None] * grad(f, p)
    p = p[p[:, 2] > line(p) + r.normal(0, jit, len(p))]
    return p, r


def flow(S, root, r, d0, comb, L, stiff, k=9, lift=(0.002, 0.009), jit=0.10, fall=0.35):
    """each lock sets off along d0, bends to comb and slides over the skull"""
    f = skull(S)
    n = len(root)
    P = np.zeros((n, k, 3))
    P[:, 0] = root - 0.003 * grad(f, root)
    p, d = root.copy(), d0 / length(d0)[:, None]
    off = r.uniform(*lift, n)
    own = r.normal(size=(n, 3)) * jit
    seg = (L / (k - 1))[:, None]
    for i in range(1, k):
        u = i / (k - 1)
        t = comb + A((0, 0, -fall * u)) + own
        t = t / length(t)[:, None]
        b = ((1 - stiff) * 0.55)[:, None]
        d = d * (1 - b) + t * b
        d /= length(d)[:, None]
        p = p + d * seg
        dist = f(p) - (0.003 + off * min(1, u * 3))
        m = dist < 0
        if m.any():
            nn = grad(f, p[m])
            p[m] -= dist[m][:, None] * nn
            d[m] -= np.minimum((d[m] * nn).sum(-1), 0)[:, None] * nn
        P[:, i] = p
    return P


def combed(S, root, r, field, L, lift, k=9, jit=0.05):
    """locks lying on the skull like comb marks in clay: they follow field() along the surface, lift (n,) above it at the crown of the arc"""
    f = skull(S)
    P = np.zeros((len(root), k, 3))
    p = root.copy()
    own = r.normal(size=(len(root), 3)) * jit
    seg = (L / (k - 1))[:, None]
    for i in range(k):
        u = i / (k - 1)
        n = grad(f, p)
        h = -0.002 + (lift + 0.002) * math.sin(math.pi * min(1, 0.12 + u * 0.80)) ** 0.7
        p = p + (h - f(p))[:, None] * n
        P[:, i] = p
        d = field(p) + own
        d = d - (d * n).sum(-1)[:, None] * n
        p = p + d / np.maximum(length(d), 1e-6)[:, None] * seg
    return P


def taper(k, r0, tip=0.22, belly=0.35):
    u = np.linspace(0, 1, k)
    return r0 * np.where(u < belly, 0.80 + 0.20 * u / belly, tip + (1 - tip) * np.maximum(np.cos((u - belly) / (1 - belly) * math.pi / 2), 0) ** 0.8)


def roman(n=900, L=0.088, r0=0.0036, seed=3, front=0.090, wet=0.0):
    """combed forward from the crown, a short fringe: the haircut that is named after him"""
    def h(S):
        line = lambda p: np.interp(p[:, 1], [-0.10, -0.06, -0.030, 0.0, 0.03, 0.09], [front, front - 0.004, 0.050, 0.004, -0.030, -0.070])
        p, r = scalp(S, n, seed, line)

        def field(q):
            c = A((0.014, 0.080, 0.135))
            v = (q - c) / np.maximum(length(q - c), 1e-6)[:, None]
            side = np.clip((np.abs(q[:, 0]) - 0.055) / 0.03, 0, 1)[:, None]
            fr = np.clip((0.07 - q[:, 1]) / 0.06, 0, 1)[:, None]
            sweep = A((0.30, 0, 0)) * np.clip((-q[:, 1] - 0.02) / 0.05, 0, 1)[:, None] * (1 - side)  # the fringe leans to one side
            return v * (1 - 0.6 * fr) + fr * (A((0, -1.0, 0)) * (1 - 0.55 * side) + side * A((0, 0, -0.75))) + sweep
        ed = np.clip((p[:, 2] - line(p)) / 0.05, 0, 1)
        ln = L * r.uniform(0.80, 1.12, len(p)) * np.interp(ed, [0, 0.3, 1], [0.30, 0.55, 1.0])
        return combed(S, p, r, field, ln, r.uniform(0.004, 0.0125, len(p)) * (0.45 + 0.55 * ed) * (1 - 0.5 * wet), jit=0.07 + 0.22 * wet), taper(9, r0, 0.30, 0.6)
    h.key = ("roman3", n, L, r0, seed, front, wet)
    return h


def coils(n=380, L=0.030, r0=0.0050, turn=0.0085, turns=2.2, seed=5, front=0.086, nape=-0.06, puff=1.0):
    """a head full of small modelled curls"""
    def h(S):
        line = lambda p: np.interp(p[:, 1], [-0.10, -0.06, -0.030, 0.0, 0.03, 0.09], [front, front - 0.006, 0.045, 0.0, -0.030, nape])
        p, r = scalp(S, n, seed, line)
        nn = grad(skull(S), p)
        d = nn * puff + 0.35 * r.normal(size=p.shape)
        d /= length(d)[:, None]
        k = 14
        u = np.linspace(0, 1, k)
        a = np.cross(d, A((0.3, 0.5, 0.8)))
        a /= length(a)[:, None]
        b = np.cross(d, a)
        ph = r.uniform(0, 6.28, len(p))[:, None] + u[None] * turns * 6.28 * np.where(r.random(len(p)) < .5, -1, 1)[:, None]
        rr = turn * np.minimum(1, u * 3 + 0.2)[None] * r.uniform(0.8, 1.25, len(p))[:, None]
        P = p[:, None] - 0.004 * nn[:, None] + d[:, None] * (u[None, :, None] * L * r.uniform(0.7, 1.2, len(p))[:, None, None])
        P = P + a[:, None] * (np.cos(ph) * rr)[..., None] + b[:, None] * (np.sin(ph) * rr)[..., None]
        return P, taper(k, r0, 0.5, 0.6)
    h.key = ("coils", n, L, r0, turn, turns, seed, front, nape, puff)
    return h


def mane(n=520, L=0.13, r0=0.0055, seed=7, front=0.090, back=0.8, wild=0.25, part=0.0):
    """shoulder-length, thrown back"""
    def h(S):
        line = lambda p: np.interp(p[:, 1], [-0.10, -0.06, -0.030, 0.0, 0.03, 0.09], [front, front - 0.004, 0.046, 0.0, -0.040, -0.09])
        p, r = scalp(S, n, seed, line)
        s = np.sign(p[:, 0] - part)
        f = np.clip((-p[:, 1] + 0.02) / 0.08, 0, 1)
        comb = np.stack([s * (0.55 + 0.4 * f), back * (0.4 + f), -0.55 - 0.3 * (1 - f)], -1)
        P = flow(S, p, r, grad(skull(S), p) * 0.7 + comb * 0.6 + A((0, 0, 0.5)) * f[:, None], comb, L * r.uniform(0.75, 1.15, len(p)), np.full(len(p), 0.3), k=12, lift=(0.002, 0.016), jit=wild, fall=1.0)
        return P, taper(12, r0, 0.25, 0.4)
    h.key = ("mane", n, L, r0, seed, front, back, wild, part)
    return h


def beard(S, n=300, L=0.075, r0=0.0048, seed=11, full=1.0, stache=True, wave=0.004, flat=0.0):
    """(locks on the jaw, locks over the lip). they start on the finished face, not the bare skull"""
    r = np.random.default_rng(seed)
    f = head_f(S)
    m = n * 9
    x = r.uniform(-0.088, 0.088, m) * S["w"]
    q = np.abs(x)
    z = r.uniform(-0.172, 0.0, m)
    top = np.interp(q, [0, 0.022, 0.034, 0.048, 0.066, 0.088], [MZ - 0.0155, MZ - 0.0160, MZ - 0.004, -0.076, -0.055, -0.005])
    keep = z < top * full + (1 - full) * -0.12
    x, z = x[keep], z[keep]
    d = A((0, 0.02, -0.07)) - np.stack([x * 1.9, np.full(len(x), -0.16), z * 1.0], -1)
    o = np.stack([x * 1.9, np.full(len(x), -0.16), z], -1)
    d /= length(d)[:, None]
    for _ in range(50):
        o = o + d * np.clip(f(o), -0.003, 0.02)[:, None]
    ok = (np.abs(f(o)) < 0.003) & (o[:, 1] < 0.030) & (np.interp(np.abs(o[:, 0]), [0, 0.022, 0.034, 0.048, 0.066, 0.088], [MZ - 0.0155, MZ - 0.0160, MZ - 0.004, -0.076, -0.055, -0.005]) > o[:, 2])
    o = o[ok]
    keep, cell = [], set()  # thin to an even spread
    for i, c in enumerate(np.floor(o / (0.0105 * (300 / n) ** 0.5)).astype(int)):
        if tuple(c) not in cell:
            cell.add(tuple(c))
            keep.append(i)
    o = o[keep][:n]
    nn = grad(f, o)
    k = 10
    u = np.linspace(0, 1, k)
    ln = L * r.uniform(0.7, 1.15, len(o)) * (0.45 + 0.55 * np.clip((-0.035 - o[:, 2]) / 0.09, 0, 1))
    P = np.zeros((len(o), k, 3))
    p, v = o - 0.003 * nn, nn * (0.75 - 0.4 * flat) + A((0, -0.05, -0.55))
    v /= length(v)[:, None]
    own = r.normal(size=o.shape) * 0.22
    for i in range(k):
        P[:, i] = p
        t = A((0, 0.06, -1.0)) + own - np.stack([np.sign(o[:, 0]) * 0.10, 0 * ln, 0 * ln], -1) * (np.abs(o[:, 0]) > 0.02)[:, None]
        v = v * 0.70 + t / length(t)[:, None] * 0.30
        v /= length(v)[:, None]
        p = p + v * (ln / (k - 1))[:, None]
        g_ = f(p) - 0.004
        mm = g_ < 0
        if mm.any():
            p[mm] -= g_[mm][:, None] * grad(f, p[mm])
    P[..., 0] += wave * np.sin(u * 9 + r.uniform(0, 6, len(o))[:, None]) * u
    out = [(P, taper(k, r0))]
    if stache:
        nm = 26
        sx = np.tile([-1, 1], nm)
        a = r.uniform(0.004, 0.032, nm * 2)
        o = np.stack([sx * a, np.full(nm * 2, -0.15), MZ + 0.0195 - 0.10 * a + r.uniform(-0.0035, 0.0035, nm * 2)], -1)
        for _ in range(50):
            o[:, 1] += np.clip(f(o), -0.002, 0.01)
        L2 = 0.034 * r.uniform(0.8, 1.2, nm * 2)
        P2 = np.zeros((nm * 2, 8, 3))
        p, v = o + A((0, 0.002, 0)), np.stack([sx * 0.8, np.full(nm * 2, -0.5), np.full(nm * 2, -0.10)], -1)
        for i in range(8):
            P2[:, i] = p
            v = v / length(v)[:, None] * 0.75 + np.stack([sx * 0.75, 0.30 + 0 * a, -0.65 + 0 * a], -1) * 0.25
            p = p + v / length(v)[:, None] * (L2 / 7)[:, None]
            g_ = f(p) - 0.004
            mm = g_ < 0
            if mm.any():
                p[mm] -= g_[mm][:, None] * grad(f, p[mm])
        out.append((P2, taper(8, r0 * 0.92)))
    return out


# ------------------------------------------------------------------------------------------------- the rig
class Head:
    def __init__(self, S, hair=None, hair_color="#6b3f1f", h=0.0018):
        self.S = S
        shape = {k: v for k, v in S.items() if k not in ("skin", "iris", "brow", "lipc", "name", "flush", "brow_w", "brow_h", "stub", "beard", "beardc")}
        sig = "clay7" + repr(sorted(shape.items()))
        zlo, zhi = NECK1[2] - 0.03, 0.165
        v, t, at = mesh(sig, head_f(S), (-0.150, -0.165, zlo), (0.150, 0.155, zhi), h, paint(S))
        self.e = link(bpy.data.objects.new(S["name"] + "_head", None))
        self.jaw = link(bpy.data.objects.new("jaw", None))
        self.jaw.parent = self.e
        self.o = meshobj("head", v, t, skin_mat(S), at)
        self.o.parent = self.e
        self.shapes(v)
        self.teeth()
        ex, ey, ez = S["eye"]
        er = S["eye_r"]
        import bmesh
        me = bpy.data.meshes.new("eye")
        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=28, radius=1.0)
        bm.to_mesh(me)
        bm.free()
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
        me.materials.append(eye_mat(S["iris"]))
        self.eyes, self.lids, self.brows = [], [], []
        for s in (-1, 1):
            o = link(bpy.data.objects.new("eye", me))
            o.parent, o.location, o.scale = self.e, (s * ex, ey, ez), (er,) * 3
            self.eyes.append(o)
            pr = []
            for up in (True, False):
                x = self.lid(er, up)
                x.parent, x.location, x.rotation_mode = self.e, (s * ex, ey, ez), "XYZ"
                pr.append(x)
            self.lids.append(tuple(pr))
        self.browline()
        self.hair = None
        if hair is not None:
            P, ra = H0.cached(sig + repr(getattr(hair, "key", id(hair))) + "v3", lambda: hair(S))
            self.hairP = P
            self.hair = curves("hair", P, ra, lock_mat(hair_color))
            self.hair.parent = self.e
        self.beard = []
        if S.get("beard"):
            for i, (P, ra) in enumerate(self._beard(sig, S)):
                o = curves("beard", P, ra, lock_mat(S.get("beardc", hair_color)))
                o.parent = self.jaw if i == 0 else self.e
                self.beard.append(o)
        self.pose()

    def lid(self, er, up):
        """a thick clay lid hinged on x; its free edge is at angle 0, turn it to open or close"""
        na, nb = 34, 20
        r = er * 1.055
        a, b = np.linspace(-1.5, 1.5, na), np.linspace(0, 2.3, nb)
        aa, bb = np.meshgrid(a, b, indexing="ij")
        sg = 1 if up else -1
        rr = r * (1 + 0.045 * np.exp(-(bb / 0.16) ** 2))
        p = np.stack([np.sin(aa) * rr, -np.cos(aa) * np.cos(bb) * rr, sg * np.cos(aa) * np.sin(bb) * rr], -1).reshape(-1, 3)
        i = (np.arange(na - 1)[:, None] * nb + np.arange(nb - 1)[None]).ravel()
        q = np.stack([i, i + nb, i + nb + 1, i + 1], -1)
        if not up:
            q = q[:, ::-1]
        n = len(p)
        edge = np.exp(-(bb.ravel() / 0.10) ** 2)
        z = np.zeros(n)
        o = meshobj("lid", p, q, skin_mat(self.S), dict(red=z + 0.10, dark=0.45 + 0.9 * edge * (1.0 if up else 0.35), stub=z, lip=z, inside=0.55 * edge * (1 if up else 0), scale=z))
        m = o.modifiers.new("s", "SOLIDIFY")
        m.thickness, m.offset = 0.0024, 1
        return o

    def browline(self):
        """brows as tapered strips of clay, scored along their length"""
        S = self.S
        f = head_f(S)
        W = S["brow_w"]
        r = np.random.default_rng(5)
        n = 34
        for s in (-1, 1):
            a = np.linspace(0, 1, n)
            row = (np.arange(n) % 3 - 1) * 0.0030 * W
            x = 0.0125 + a * 0.044
            z = 0.0375 + 0.0085 * np.sin(a * 2.3) - 0.004 * a + row * (1 - 0.65 * a)
            p = np.stack([x, np.full(n, -0.15), z], -1)
            for _ in range(50):
                p[:, 1] += np.clip(f(p), -0.002, 0.01)
            k = 6
            u = np.linspace(0, 1, k)
            dv = np.stack([np.full(n, 1.0), 0.32 + 0.5 * a, 0.42 - 0.85 * a], -1) + r.normal(0, 0.06, (n, 3))
            dv /= length(dv)[:, None]
            P = p[:, None] + dv[:, None] * u[None, :, None] * 0.0150
            for i in range(k):
                P[:, i] -= (f(P[:, i]) - 0.0012)[:, None] * grad(f, P[:, i])
            P -= A((0.034, -0.095, 0.040))
            P[..., 0] *= s
            o = curves("brow", P, taper(k, 0.0027 * (0.6 + 0.4 * W), 0.3), lock_mat(S["brow"]))
            o.parent, o.location = self.e, (s * 0.034, -0.095, 0.040)
            self.brows.append((o, s))

    def _beard(self, sig, S):
        out = []
        kw = S["beard"]
        for i in range(2 if kw.get("stache", True) else 1):
            P, ra = H0.cached(sig + "beard5" + repr(sorted(kw.items())) + str(i), lambda: beard(S, **kw)[i])
            out.append((P, ra))
        return out

    def teeth(self):
        for k, c, r in (("ctooth", "#f3ead6", 0.22), ("cgum", "#a8433f", 0.35), ("ctongue", "#b4504f", 0.40)):
            if (k,) not in MATS:
                g = N(k)
                g.pbr(Base_Color=c, Roughness=r, Coat_Weight=0.4, Coat_Roughness=0.12, Subsurface_Weight=0.2, Subsurface_Radius=(0.004, 0.002, 0.001))
                MATS[(k,)] = g.m

        def band(z0, z1, y0, hw):
            """one clean row, each tooth only just marked"""
            def f(p):
                q = np.abs(p[:, 0])
                yc = y0 + 11.0 * q ** 2
                n_ = (p[:, 1] - yc) / np.sqrt(1 + (22.0 * q) ** 2)
                zc, zh = (z0 + z1) / 2, abs(z1 - z0) / 2
                e = np.stack([np.abs(n_) - 0.0016, np.abs(p[:, 2] - zc) - (zh - 0.0016), q - hw], -1)
                d = length(np.maximum(e, 0)) + np.minimum(e.max(-1), 0) - 0.0014
                w = 0.0066
                g_ = np.abs((q + w / 2) % w - w / 2)
                return d + 0.0009 * np.exp(-((w / 2 - g_) / 0.0006) ** 2)
            return f

        for nm, z0, z1, y0, hw, par in (("up", MZ - 0.0085, MZ + 0.0125, -0.0975, 0.0315, self.e), ("lo", MZ - 0.0165, MZ - 0.0075, -0.0945, 0.0270, self.jaw)):
            v, t, _ = mesh("ctooth3" + nm, band(z0, z1, y0, hw), (-0.036, -0.103, MZ - 0.022), (0.036, -0.078, MZ + 0.018), 0.0008)
            meshobj("teeth", v, t, MATS[("ctooth",)]).parent = par
        v, t, _ = mesh("ctongue2", lambda p: ell(p, (0, -0.074, MZ - 0.0125), (0.021, 0.021, 0.0060)) + 0.0012 * np.exp(-(p[:, 0] / 0.002) ** 2), (-0.026, -0.098, MZ - 0.022), (0.026, -0.048, MZ - 0.003), 0.0013)
        meshobj("tongue", v, t, MATS[("ctongue",)]).parent = self.jaw

    def shapes(self, v):
        o = self.o
        o.shape_key_add(name="Basis")
        x, y, z = v.T
        q, sg = np.abs(x), np.sign(x)
        front = np.clip((-y - 0.040) / 0.035, 0, 1)
        front = front * front * (3 - 2 * front)
        L = self.S["long"]

        def G(cx, cz, rx, rz):
            return np.exp(-(((q - cx) / rx) ** 2 + ((z - cz) / rz) ** 2)) * front

        zc = MZ + 0.0016 * np.cos(np.clip(x / MW, -1, 1) * math.pi)
        mid = 1 / (1 + np.exp(np.clip((z - zc) / 0.0007, -50, 50)))  # 1 below the lip line
        K = {}
        co = G(MW, MZ, 0.017, 0.017)
        m = np.zeros_like(v)
        m[:, 2] += 0.0165 * co - 0.0020 * G(0, MZ, 0.018, 0.016) + 0.0085 * G(0.055, -0.052, 0.022, 0.022) + 0.0030 * G(0.040, -0.018, 0.018, 0.010)
        m[:, 0] += sg * (0.0095 * co + 0.0030 * G(0.058, -0.052, 0.022, 0.022))
        m[:, 1] += 0.0060 * co - 0.0085 * G(0.056, -0.050, 0.019, 0.019) + 0.0050 * G(0.047, -0.078, 0.007, 0.018)
        K["smile"] = m
        f = np.zeros_like(v)
        f[:, 2] += -0.0110 * co + 0.0030 * G(0, MZ - 0.002, 0.020, 0.014)
        f[:, 1] += -0.0025 * G(0, MZ - 0.006, 0.022, 0.012)
        K["frown"] = f
        # jaw: everything under the lip line swings down
        wide = np.exp(-(q / (MW * 0.93)) ** 6)
        lipz = mid * wide * np.clip((-y - 0.030) / 0.03, 0, 1)
        jawz = np.clip((MZ - 0.001 - z) / 0.016, 0, 1) * np.exp(-(q / 0.074) ** 6) * np.clip((0.012 - y) / 0.06, 0, 1) * np.clip((z + 0.215) / 0.045, 0, 1)
        w = np.maximum(lipz * np.clip(1 - (MZ - 0.03 - z) / 0.03, 0, 1), jawz)
        op = np.zeros_like(v)
        op[:, 2] += -0.0360 * w
        op[:, 1] += 0.0060 * w
        op[:, 2] += 0.0040 * (1 - mid) * G(0, MZ + 0.006, 0.028, 0.012)
        op[:, 0] += -sg * 0.0040 * G(MW, MZ, 0.014, 0.02)
        op[:, 1] += 0.0030 * G(0.056, -0.085, 0.018, 0.03)
        K["open"] = op
        gr = np.zeros_like(v)  # lips part and the teeth show from corner to corner
        lw = np.exp(-(q / (MW * 0.90)) ** 6) * front
        gr[:, 2] += 0.0080 * (1 - mid) * lw * np.exp(-((z - MZ) / 0.016) ** 2) - 0.0088 * mid * lw * np.exp(-((z - MZ) / 0.020) ** 2)
        gr[:, 1] += 0.0022 * lw * np.exp(-((z - MZ) / 0.014) ** 2)
        K["grin"] = gr
        pr = np.zeros_like(v)
        lb, lt = G(0, MZ - 0.007, 0.036, 0.009), G(0, MZ + 0.007, 0.036, 0.008)
        pr[:, 1] += 0.0055 * (lb + lt)
        pr[:, 2] += 0.0030 * lb - 0.0026 * lt
        K["press"] = pr
        zone = np.exp(-(q / 0.050) ** 4) * np.exp(-((z - MZ) / 0.024) ** 2) * front
        ro = np.zeros_like(v)
        ro[:, 0] += -0.42 * x * zone
        ro[:, 1] += -0.0075 * G(0, MZ, 0.030, 0.018)
        ro[:, 2] += -0.0050 * mid * G(0, MZ - 0.008, 0.020, 0.014) + 0.0036 * (1 - mid) * G(0, MZ + 0.008, 0.020, 0.012)
        K["round"] = ro
        bd = np.zeros_like(v)  # brow skin pulled down and together
        bd[:, 2] += -0.0060 * G(0.022, 0.040, 0.020, 0.013)
        bd[:, 0] += -sg * 0.0030 * G(0.016, 0.038, 0.014, 0.014)
        bd[:, 1] += -0.0030 * G(0.013, 0.034, 0.009, 0.011) + 0.0035 * np.exp(-(q / 0.0045) ** 2) * np.exp(-((z - 0.038) / 0.012) ** 2) * front
        K["scowl"] = bd
        bu = np.zeros_like(v)
        bu[:, 2] += 0.0075 * G(0.036, 0.044, 0.032, 0.018)
        for zz in (0.070, 0.084, 0.098):
            bu[:, 1] += 0.0026 * np.exp(-((z - zz) / 0.0030) ** 2) * np.clip((0.050 - q) / 0.015, 0, 1) * front
        K["lift"] = bu
        for k, d in K.items():
            sk = o.shape_key_add(name=k)
            sk.slider_min, sk.slider_max = -1.0, 1.6
            sk.data.foreach_set("co", (v + d).astype(np.float32).ravel())
        self.K = o.data.shape_keys.key_blocks

    def pose(self, frame=None, blink=0.0, wide=0.0, squint=0.0, look=(0, 0), smile=0.0, frown=0.0, open=0.0, grin=0.0, press=0.0, brow=(0, 0), worry=0.0, sleepy=0.0, wink=0.0, round=0.0, **_):
        """look = (yaw, pitch); brow = (his right, his left) -1..1; worry lifts the inner ends (negative = angry V)"""
        yaw, pit = look
        for o in self.eyes:
            o.rotation_euler = (-pit, 0, yaw)
        cheek = 0.16 * max(smile, 0) * (1 + 0.4 * grin)
        for i, (u, l) in enumerate(self.lids):
            b = max(blink, wink) if i == 0 else blink
            op = 0.36 + 0.42 * wide - 0.16 * sleepy - 0.16 * squint - 0.05 * max(0, -worry) + 0.5 * pit * (1 if pit < 0 else 0.6)
            lo = -0.44 - 0.12 * wide + 0.20 * squint + 0.25 * min(pit, 0) + cheek
            cl = -0.30
            lo = min(lo, op - 0.04)
            u.rotation_euler = (-(op * (1 - b) + cl * b), 0, 0)
            l.rotation_euler = (-(lo * (1 - b) + (cl - 0.02) * b), 0, 0)
        for (o, s), r in zip(self.brows, brow):
            o.location = (s * (0.034 - 0.0030 * abs(worry)), -0.095 - 0.0006, 0.040 + self.S["brow_h"] + 0.0085 * r - 0.0012 * max(0, -worry))
            o.rotation_euler = (0, s * 0.34 * worry, 0)
        mb = (brow[0] + brow[1]) / 2
        vals = dict(smile=smile, frown=frown, open=open, grin=grin, press=press, round=round, scowl=max(0, -worry) + max(0, -mb) * 0.7, lift=max(0, mb) + 0.5 * max(0, worry))
        for k, v in vals.items():
            self.K[k].value = v - (0.115 * (1 - min(1, grin + open * 4 + round)) if k == "open" else 0)
        self.jaw.location = (0, 0.0060 * open, -0.0360 * open - 0.0040 * grin)
        if frame is not None:
            for o in self.eyes:
                o.keyframe_insert("rotation_euler", frame=frame)
            for u, l in self.lids:
                u.keyframe_insert("rotation_euler", frame=frame)
                l.keyframe_insert("rotation_euler", frame=frame)
            for o, _s in self.brows:
                o.keyframe_insert("rotation_euler", frame=frame)
                o.keyframe_insert("location", frame=frame)
            self.jaw.keyframe_insert("location", frame=frame)
            for k in vals:
                self.K[k].keyframe_insert("value", frame=frame)
