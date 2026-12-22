"""The head: sculpted face with expression shapes, eyes with rolling lids, groomed hair strands."""
import math
import numpy as np
import bpy
from mathutils import Matrix, Vector
from sdf import A, box, cap, ell, fbm, length, mesh, noise, polycap, smax, smin, sphere
from bl import MATS, N, link, meshobj, srgb

EYE_R = 0.0285


def spec(**k):
    d = dict(name="x", skin="#c98d68", w=1.0, jaw=1.0, chin=1.0, cheek=1.0, nose=1.0, nose_w=1.0, eye=(0.0395, -0.0715, 0.006), eye_r=EYE_R,
             ear=1.0, lips=1.0, acne=0, bad=0.0, bags=0.0, freckles=0, iris="#5b3a22", flush=0.35, brow_h=0.0, brow="#2b1c14", brow_w=1.0, seed=1, lash=1.0, lipc="#a8584c", old=0.0, stache=0)
    d.update(k)
    return d


def acne_pts(S):
    r = np.random.default_rng(S["seed"])
    pts = []
    n = S["acne"]
    for side, cnt in ((-1, int(n * S["bad"])), (1, n - int(n * S["bad"]))):
        for _ in range(cnt):
            z = r.uniform(-0.092, -0.022) if r.random() < 0.8 else r.uniform(0.05, 0.085)
            x = side * (r.uniform(0.034, 0.078) if z < 0.03 else r.uniform(0.0, 0.05))
            pts.append((x, z, r.uniform(0.0024, 0.0050)))
    if not pts:
        return []
    f = skull(S)
    q = A([(x, -0.16, z) for x, z, _ in pts])
    d = np.stack([-q[:, 0] * 0.55, np.full(len(q), 0.16), 0 * q[:, 0]], -1)
    d /= length(d)[:, None]
    for _ in range(60):
        q = q + d * np.maximum(f(q), 0)[:, None]
    return [(*q[i], pts[i][2]) for i in range(len(pts))]


def head_f(S):
    w, jw = S["w"], S["jaw"]
    ex, ey, ez = S["eye"]
    er = S["eye_r"]

    def f(p):
        q = p.copy()
        q[:, 0] = np.abs(q[:, 0])
        d = ell(p, (0, 0.016, 0.045), (0.098 * w, 0.113, 0.104))
        d = smin(d, ell(p, (0, -0.014, -0.045), (0.077 * w * jw, 0.086, 0.092)), 0.045)
        d = smin(d, ell(p, (0, -0.066, -0.112), (0.030 * S["chin"], 0.026, 0.024)), 0.04)
        d = smin(d, sphere(q, (0.044 * w, -0.058, -0.042), 0.034 * S["cheek"]), 0.035)
        d = smin(d, cap(q, (0.02, -0.088, 0.037), (0.062 * w, -0.070, 0.036), 0.012), 0.022)
        # sockets
        d = smax(d, -ell(q, (ex, ey - 0.012, ez), (er * 1.055, er * 1.12, er * 1.02)), 0.007)
        # the cheek comes up to meet the lower lid, so only a thin rim of it shows; tired eyes keep a pouch
        a = 0.60 + 0.05 * S["bags"]
        e = q - A((ex, ey, ez))
        fill = smax(length(e) - er * 1.150, (e[:, 2] * math.cos(0.30) + e[:, 1] * math.sin(0.30) * 0.35 + er * 1.15 * math.sin(a)), 0.006)
        d = smin(d, fill, 0.011)
        if S["bags"] > 0.3:  # the bag itself is skin: a soft swelling with a fold under it
            b = S["bags"]
            arc = e[:, 2] + er * (1.10 - 0.22 * (e[:, 0] / er) ** 2)
            on = np.exp(-(e[:, 0] / (er * 0.80)) ** 4) * (e[:, 1] < 0)
            d = d - 0.0032 * b * np.exp(-(arc / (er * 0.20)) ** 2) * on
            d = d + 0.0030 * b * np.exp(-((arc + er * 0.36) / (er * 0.095)) ** 2) * on
            d = d + 0.0011 * b * np.exp(-((arc + er * 0.60 + 0.10 * e[:, 0]) / (er * 0.07)) ** 2) * on
        # nose
        ns, nw = S["nose"], S["nose_w"]
        d = smin(d, cap(p, (0, -0.088, 0.016), (0, -0.094 - 0.026 * ns, -0.026), 0.0085, 0.0125 * nw), 0.018)
        d = smin(d, ell(p, (0, -0.098 - 0.026 * ns, -0.030), (0.0165 * nw, 0.0155, 0.014)), 0.008)
        d = smin(d, sphere(q, (0.0155 * nw, -0.106, -0.034), 0.0098), 0.008)
        d = smax(d, -ell(q, (0.0078 * nw, -0.110 - 0.010 * ns, -0.0435), (0.0042, 0.006, 0.006)), 0.004)
        # mouth: soft mound, lips, slit, cavity
        d = smin(d, ell(p, (0, -0.073, -0.072), (0.038, 0.030, 0.024)), 0.02)
        L = S["lips"]
        zc = -0.0715 + 0.0025 * np.cos(np.clip(p[:, 0] / 0.031, -1, 1) * math.pi * 1.0) * 0.5
        up = polycap(q, [(0.0, -0.1005, -0.0665), (0.012, -0.0998, -0.0650), (0.031, -0.0865, -0.0705)], [0.0050 * L, 0.0056 * L, 0.0022], 0.004)
        lo = polycap(q, [(0.0, -0.0990, -0.0780), (0.014, -0.0970, -0.0772), (0.029, -0.0860, -0.0725)], [0.0070 * L, 0.0064 * L, 0.0022], 0.004)
        d = smin(d, up, 0.006)
        d = smin(d, lo, 0.006)
        sl = np.maximum(np.maximum(np.abs(p[:, 2] - zc) - 0.0011, q[:, 0] - 0.0315), np.maximum(-0.125 - p[:, 1], p[:, 1] + 0.070))
        d = smax(d, -sl, 0.0022)
        d = np.maximum(d, -ell(p, (0, -0.068, -0.072), (0.027, 0.021, 0.014)))
        # philtrum, chin crease
        d = smax(d, -cap(p, (0, -0.108, -0.050), (0, -0.107, -0.059), 0.0028), 0.006)
        # ears
        if S["ear"] > 0:
            s = S["ear"]
            e = ell(q, (0.101 * w, 0.018, -0.002), (0.011 * s, 0.023 * s, 0.033 * s))
            e = smax(e, -ell(q, (0.113 * w, 0.010, 0.000), (0.011 * s, 0.014 * s, 0.021 * s)), 0.005)
            d = smin(d, e, 0.010)
        d = smin(d, cap(p, (0, 0.024, -0.075), (0, 0.040, -0.26), 0.043 * (0.5 + 0.5 * w), 0.050 * (0.5 + 0.5 * w)), 0.022)
        for *c, r in S["_acne"]:
            m = np.abs(p - A(c)).max(-1) < 0.018
            if m.any():
                rr = length(p[m] - A(c)) / r
                d[m] -= 0.42 * r * np.exp(-rr * rr * 1.5)
        return d

    return f


def paint(S):
    ex, ey, ez = S["eye"]

    def g(c, r):
        return lambda p: np.exp(-(((p - A(c)) / A(r)) ** 2).sum(-1))

    def red(p):
        q = np.abs(p[:, 0])
        front = np.clip((-p[:, 1] - 0.02) / 0.04, 0, 1)
        o = S["flush"] * (np.exp(-((q - 0.052) / 0.022) ** 2 - ((p[:, 2] + 0.040) / 0.022) ** 2) * front)
        o += S["flush"] * 0.9 * np.exp(-(((p - A((0, -0.122, -0.030))) / 0.015) ** 2).sum(-1))
        o += S["flush"] * 0.8 * (q > 0.095)
        for *c, r in S["_acne"]:
            rr = length(p - A(c)) / r
            o += 1.0 * np.exp(-rr * rr * 1.1) + 0.035 * np.exp(-rr * rr * 0.12)
        return np.clip(o, 0, 1)

    def white(p):
        o = np.zeros(len(p))
        for i, (*c, r) in enumerate(S["_acne"]):
            if i % 3 == 0:
                rr = length(p - A(c)) / r
                o += 1.5 * np.exp(-rr * rr * 6)
        return np.clip(o, 0, 1)

    def dark(p):
        q = np.abs(p[:, 0])
        rr = np.hypot((q - ex) / 0.030, (p[:, 2] - (ez - 0.030)) / 0.0125)
        o = S["bags"] * np.exp(-rr ** 2 * 1.1) * (p[:, 1] < -0.02)
        o += 0.25 * S["bags"] * np.exp(-(np.hypot((q - ex) / 0.04, (p[:, 2] - ez) / 0.036)) ** 2) * (p[:, 1] < -0.02)
        return np.clip(o, 0, 1)

    def lip(p):
        q = np.abs(p[:, 0])
        k = np.clip(q / 0.032, 0, 1)
        top = -0.0600 - 0.0095 * k ** 2 + 0.0016 * np.exp(-((q - 0.010) / 0.006) ** 2)
        bot = -0.0855 + 0.0130 * k ** 2
        e = np.minimum(top - p[:, 2], p[:, 2] - bot) / 0.0022
        return np.clip(e + 0.5, 0, 1) * (q < 0.033) * (p[:, 1] < -0.080)

    def inside(p):
        return ((p[:, 1] > -0.0945 + 6.0 * p[:, 0] ** 2) & (p[:, 1] < -0.04) & (np.abs(p[:, 0]) < 0.0325) & (np.abs(p[:, 2] + 0.072) < 0.0135)).astype(float) * (np.abs(p[:, 2] + 0.0715) < 0.013)

    def oil(p):
        o = np.exp(-(((p - A((0, -0.09, 0.075))) / A((0.05, 0.05, 0.03))) ** 2).sum(-1)) + np.exp(-(((p - A((0, -0.115, -0.015))) / 0.022) ** 2).sum(-1))
        return np.clip(o, 0, 1)

    def freck(p):
        if not S["freckles"]:
            return np.zeros(len(p))
        r = np.random.default_rng(S["seed"] + 9)
        o = np.zeros(len(p))
        for _ in range(S["freckles"]):
            x, z, rad = r.normal(0, 0.038), r.normal(-0.026, 0.012), r.uniform(0.0012, 0.0024)
            o += np.exp(-((p[:, 0] - x) ** 2 + (p[:, 2] - z) ** 2) / rad ** 2) * (p[:, 1] < -0.05)
        return np.clip(o, 0, 1)

    return dict(red=red, white=white, dark=dark, lip=lip, inside=inside, oil=oil, freck=freck)


def skin_mat(S, face=True):
    k = ("skin", S["skin"], S["lipc"], face, S["acne"] > 0)
    if k in MATS:
        return MATS[k]
    g = N("skin")
    c = A(srgb(S["skin"]))
    nz = g.noise(14, 3)
    col = g.ramp(nz, [(0.3, tuple(c * 0.93)), (0.7, tuple(np.minimum(1, c * 1.06)))])
    rough = 0.52
    if face:
        redc = tuple(np.minimum(1, c * A((1.02, 0.42, 0.36))))
        col = g.mix(g.math("MULTIPLY", g.attr("red"), 0.85), col, redc)
        col = g.mix(g.math("MULTIPLY", g.attr("dark"), 0.45), col, tuple(c * A((0.42, 0.27, 0.36))))
        col = g.mix(g.math("MULTIPLY", g.attr("freck"), 0.6), col, tuple(c * A((0.5, 0.32, 0.22))))
        col = g.mix(g.math("MULTIPLY", g.attr("white"), 0.55), col, "#f1dcb4")
        col = g.mix(g.math("MULTIPLY", g.attr("lip"), 0.62), col, S["lipc"])
        col = g.mix(g.attr("inside"), col, "#4a1a1a")
        o = g.math("MULTIPLY", g.attr("oil"), 0.24 if S["acne"] else 0.10)
        o = g.math("ADD", o, g.math("MULTIPLY", g.attr("lip"), 0.16))
        rough = g.math("SUBTRACT", 0.54, o)
    # pores: small pits, uneven oil, and the blotchy blood under the skin that keeps it from being plastic
    vo = g.n("ShaderNodeTexVoronoi", {"feature": "F1"}, Vector=g.coord("Object"), Scale=430.0).outputs[0]
    pit = g.math("ADD", g.math("MULTIPLY", g.math("POWER", vo, 0.6), 1.0), g.math("MULTIPLY", g.noise(900, 2), 0.35))
    if face:  # lips: fine upright creases
        cr = g.noise(1.0, 3, vec=g.mapv(g.coord("Object"), (520, 60, 70)), rough=0.6)
        pit = g.math("ADD", pit, g.math("MULTIPLY", g.math("MULTIPLY", g.attr("lip"), cr), 1.0))
        col = g.mix(g.math("MULTIPLY", g.math("MULTIPLY", g.attr("lip"), g.math("SUBTRACT", 0.52, cr, clamp=True)), 1.3), col, tuple(c * A((0.42, 0.20, 0.18))))
    fine = g.noise(1500, 2)
    col = g.mix(g.math("MULTIPLY", g.math("SUBTRACT", 0.36, vo, clamp=True), 0.62), col, tuple(c * A((0.60, 0.40, 0.34))))
    pores = g.bump(g.math("ADD", pit, g.math("MULTIPLY", fine, 0.25)), 0.42, 0.0011)
    blot = g.noise(46, 4, rough=0.65)
    col = g.mix(g.math("MULTIPLY", g.math("SUBTRACT", blot, 0.44, clamp=True), 1.3), col, tuple(np.minimum(1, c * A((1.0, 0.62, 0.52)))))
    mot = g.math("MULTIPLY", g.math("SUBTRACT", g.noise(120, 3), 0.5), 0.26)
    rough = g.math("ADD", rough, mot)
    g.pbr(Base_Color=col, Roughness=rough, Subsurface_Weight=0.34, Subsurface_Radius=(0.012, 0.004, 0.002), Subsurface_Scale=1.0, Normal=pores, Sheen_Weight=0.16, Sheen_Roughness=0.35, Specular_IOR_Level=0.45)
    MATS[k] = g.m
    return g.m


def eye_mat(iris):
    k = ("eye", iris)
    if k in MATS:
        return MATS[k]
    g = N("eye")
    co = g.coord("Object")
    sep = g.n("ShaderNodeSeparateXYZ", Vector=co)
    # angle from -y in units of the unit sphere: r = sqrt(x^2 + z^2) on the front half
    r = g.math("SQRT", g.math("ADD", g.math("POWER", sep.outputs[0], 2.0), g.math("POWER", sep.outputs[2], 2.0)))
    r = g.math("ADD", r, g.math("MULTIPLY", g.math("GREATER_THAN", sep.outputs[1], 0.0), 2.0))
    ang = g.math("ARCTAN2", sep.outputs[0], sep.outputs[2])
    fib = g.n("ShaderNodeTexNoise", {"noise_dimensions": "1D"}, W=g.math("MULTIPLY", ang, 15.0), Detail=3.0).outputs[0]
    c = A(srgb(iris))
    ic = g.ramp(g.math("ADD", g.math("MULTIPLY", r, 1.4), g.math("MULTIPLY", g.math("SUBTRACT", fib, 0.2), 0.62)), [(0.30, tuple(np.minimum(1, c * 2.9))), (0.52, tuple(c * 1.1)), (0.66, tuple(np.minimum(1, c * 1.7))), (0.90, tuple(c * 0.22))])
    white = g.ramp(g.math("MULTIPLY", r, 1.0), [(0.5, "#ece6df"), (0.95, "#d9b9a8")])
    vein = g.math("ABSOLUTE", g.math("SUBTRACT", g.noise(3.2, 5, rough=0.62), 0.5))
    vein = g.math("MULTIPLY", g.math("SUBTRACT", 0.016, vein, clamp=True), g.math("MULTIPLY", g.math("SUBTRACT", r, 0.55, clamp=True), 60.0))
    white = g.mix(g.math("MINIMUM", vein, 0.42), white, "#b5564a")
    col = g.mix(g.math("SMOOTH_MIN", 1.0, g.math("MULTIPLY", g.math("SUBTRACT", r, 0.50), 28.0), 0.1, True), ic, white)
    pup = g.math("MULTIPLY", g.math("SUBTRACT", r, 0.215), 30.0, clamp=True)
    col = g.mix(pup, "#050304", col)
    g.pbr(Base_Color=col, Roughness=0.32, Coat_Weight=1.0, Coat_Roughness=0.03, Specular_IOR_Level=0.4)
    MATS[k] = g.m
    return g.m


def lashes(r, up, k):
    rr = np.random.default_rng(4 if up else 6)
    n = 110 if up else 46
    a = np.sort(rr.uniform(-1.22, 1.22, n)) + 0.0
    out = np.stack([np.sin(a), -np.cos(a), 0 * a], -1)
    L = (0.0098 if up else 0.0034) * k * (0.72 + 0.28 * np.cos(a)) * rr.uniform(0.72, 1.08, n)
    a2 = a * 1.28 + rr.normal(0, 0.07, n)
    fan = np.stack([np.sin(a2), -np.cos(a2), 0 * a], -1)
    u = np.linspace(0, 1, 7)[None, :, None]
    curl = (0.62 * u ** 2 - 0.62 * u) if up else (0.10 * u - 0.35 * u ** 2)
    P = out[:, None] * r * 1.045 + L[:, None, None] * (fan[:, None] * u * (1 - 0.25 * u) + A((0, 0, 1)) * curl)
    return curves_obj("lashes", P, 0.00026 * np.linspace(1, 0.25, 7), hair_mat("#120b09", 0.35, 0.1))


def lid(er, up, S, lash):
    """a spherical wedge hinged on x; its free edge is at angle 0 (straight ahead), rotate to open or close"""
    na, nb = 34, 22
    r = er * 1.055
    a = np.linspace(-1.5, 1.5, na)  # around
    b = np.linspace(0, 2.4, nb)  # up from the edge
    aa, bb = np.meshgrid(a, b, indexing="ij")
    # hinge axis x: points = (sin a, -cos a cos b, cos a sin b)
    sg = 1 if up else -1
    rr = r * (1 + 0.028 * np.exp(-bb / 0.10))
    p = np.stack([np.sin(aa) * rr, -np.cos(aa) * np.cos(bb) * rr, sg * np.cos(aa) * np.sin(bb) * rr], -1).reshape(-1, 3)
    i = (np.arange(na - 1)[:, None] * nb + np.arange(nb - 1)[None]).ravel()
    q = np.stack([i, i + nb, i + nb + 1, i + 1], -1)
    if not up:
        q = q[:, ::-1]
    n = len(p)
    zero = np.zeros(n)
    dk = np.full(n, 0.45 * S["bags"] if up else 0.75 * S["bags"])
    o = meshobj("lid", p, q, skin_mat(S), dict(red=zero + 0.12, white=zero, dark=dk, lip=zero, inside=zero, oil=zero + 0.3, freck=zero))
    m = o.modifiers.new("s", "SOLIDIFY")
    m.thickness, m.offset = 0.0022, 1
    if up and lash:
        # lash line: a dark thin tube along the free edge, thicker toward the outer corner
        s = np.linspace(-1.35, 1.35, 30)
        g = N("lash") if ("lash",) not in MATS else None
        if g:
            g.pbr(Base_Color="#120b09", Roughness=0.6)
            MATS[("lash",)] = g.m
        cu = bpy.data.curves.new("lash", "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 1.0, 2
        sp = cu.splines.new("POLY")
        sp.points.add(len(s) - 1)
        for j, t in enumerate(s):
            rad = r * 1.052
            sp.points[j].co = (math.sin(t) * rad, -math.cos(t) * rad, 0.0, 1)
            sp.points[j].radius = 0.0007 * lash * (0.35 + 0.65 * math.cos(t * 1.0) ** 0.5 if abs(t) < 1.5 else 0.2)
        cu.materials.append(MATS[("lash",)])
        l = link(bpy.data.objects.new("lash", cu))
        l.parent = o
    lashes(r, up, max(0.55, lash) if up else 0.5).parent = o
    if not up:
        # the wet line where the lid meets the eye
        if ("tear",) not in MATS:
            g = N("tear")
            g.pbr(Base_Color="#d9988a", Roughness=0.08, Coat_Weight=1.0, Coat_Roughness=0.02, Specular_IOR_Level=0.8)
            MATS[("tear",)] = g.m
        cu = bpy.data.curves.new("tear", "CURVE")
        cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.00085, 3
        s = np.linspace(-1.38, 1.38, 30)
        sp = cu.splines.new("POLY")
        sp.points.add(len(s) - 1)
        for j, t in enumerate(s):
            sp.points[j].co = (math.sin(t) * er * 1.022, -math.cos(t) * er * 1.022, 0.0004, 1)
        cu.materials.append(MATS[("tear",)])
        l = link(bpy.data.objects.new("tear", cu))
        l.parent = o
    return o


# ------------------------------------------------------------------------------------------------ hair
def hair_mat(color, rough=0.30, var=0.35):
    k = ("hair", str(color), rough)
    if k in MATS:
        return MATS[k]
    # opaque: a matt strand with a sheen along it. nothing shines through, so three samples a pixel are enough to draw every one
    g = N("hair")
    info = g.n("ShaderNodeHairInfo")
    c = A(srgb(color))
    m = c.mean()
    lt = float(np.clip((m - 0.03) / 0.07, 0, 1))  # brown hair needs its warmth back, light hair its brightness
    c = np.clip(m + (c - m) * (1.35 - 0.68 * lt), 0.002, 1) * (A((0.92, 0.82, 0.72)) * (1 - lt) + 1.25 * lt)
    v = 0.6 - 0.25 * lt
    base = g.ramp(info.outputs["Random"], [(0.0, tuple(c * (1 - v))), (0.5, tuple(c)), (1.0, tuple(np.minimum(1, c * (1 + 1.8 * v))))])
    base = g.mix(g.math("MULTIPLY", info.outputs["Intercept"], 0.35), base, tuple(np.minimum(1, c * 1.9)))
    d = g.n("ShaderNodeBsdfDiffuse", Color=base)
    r = g.n("ShaderNodeBsdfHair", {"component": "Reflection"}, Color=(0.55, 0.50, 0.45, 1), RoughnessU=0.28, RoughnessV=0.9)
    h = g.n("ShaderNodeMixShader", Fac=0.10)
    g.t.links.new(d.outputs[0], h.inputs[1])
    g.t.links.new(r.outputs[0], h.inputs[2])
    g.t.links.new(h.outputs[0], g.out.inputs[0])
    MATS[k] = g.m
    return g.m


def cached(key, fn):
    import hashlib, os
    from sdf import CACHE
    os.makedirs(CACHE, exist_ok=True)
    f = os.path.join(CACHE, "h" + hashlib.sha1(key.encode()).hexdigest()[:20] + ".npz")
    if os.path.exists(f):
        z = np.load(f)
        return z["P"].astype(np.float64), z["r"]
    P, r = fn()
    np.savez(f, P=P.astype(np.float32), r=r)
    return P, r


def curves_obj(name, P, rad, mat):
    """P (n strands, k points, 3); rad (k,) or (n, k)"""
    n, k = P.shape[:2]
    cu = bpy.data.hair_curves.new(name)
    cu.add_curves([k] * n)
    cu.attributes["position"].data.foreach_set("vector", P.astype(np.float32).ravel()) if "position" in cu.attributes else cu.points.foreach_set("position", P.astype(np.float32).ravel())
    ra = cu.attributes.get("radius") or cu.attributes.new("radius", "FLOAT", "POINT")
    ra.data.foreach_set("value", np.broadcast_to(rad, (n, k)).astype(np.float32).ravel())
    cu.materials.append(mat)
    o = link(bpy.data.objects.new(name, cu))
    return o


def skull(S, grow=0.0):
    w = S["w"]

    def f(p):
        d = ell(p, (0, 0.016, 0.045), (0.098 * w, 0.113, 0.104))
        d = smin(d, ell(p, (0, -0.014, -0.045), (0.077 * w * S["jaw"], 0.086, 0.092)), 0.045)
        q = p.copy()
        q[:, 0] = np.abs(q[:, 0])
        d = smin(d, sphere(q, (0.044 * w, -0.058, -0.042), 0.034 * S["cheek"]), 0.035)
        d = smin(d, cap(p, (0, -0.088, 0.016), (0, -0.115, -0.026), 0.010, 0.014), 0.018)
        d = smin(d, cap(p, (0, 0.024, -0.075), (0, 0.040, -0.26), 0.044 * w, 0.052 * w), 0.022)
        return d - grow

    return f


def grad(f, p, e=0.002):
    n = np.stack([f(p + A(o) * e) - f(p - A(o) * e) for o in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], -1)
    return n / np.maximum(length(n), 1e-9)[:, None]


def hairline(p, front=0.088, nape=-0.075):
    """height above which hair grows, by depth y"""
    return np.interp(p[:, 1], [-0.10, -0.065, -0.030, -0.002, 0.03, 0.09], [front, front - 0.004, 0.040, -0.004, -0.030, nape])


def scalp_points(S, n, seed, line=None):
    r = np.random.default_rng(seed)
    f = skull(S)
    pts = np.zeros((0, 3))
    while len(pts) < n:
        d = r.normal(size=(n * 3, 3))
        d /= length(d)[:, None]
        p = A((0, 0.016, 0.03)) + d * 0.112
        for _ in range(4):
            p = p - f(p)[:, None] * grad(f, p)
        m = p[:, 2] > (line or hairline)(p) + r.normal(0, 0.0025, len(p))
        pts = np.vstack([pts, p[m]])
    return pts[:n], r


def groom(S, style, n=9000, k=12, seed=3, clumps=260, clump=0.75, frizz=0.004, line=None, rad=0.00055, fine=1.7):
    """grow strands: style(root) -> (initial dir, comb dir, length, stiffness 0..1). Returns (n, k, 3) points."""
    # strands a pixel can hold: finer than this and the picture has to guess them, differently every frame
    n, clumps, rad = int(n * fine), int(clumps * (0.8 + 0.75 * fine)), rad * 1.42 / (0.5 + 0.5 * fine) ** 1.55 * 0.9
    f = skull(S)
    root, r = scalp_points(S, n, seed, line)
    d0, comb, L, stiff = style(root, r)
    cidx = r.choice(n, clumps, replace=False)
    # each strand belongs to its nearest clump
    best = np.empty(n, int)
    for s in range(0, n, 2000):
        dd = ((root[s:s + 2000, None] - root[cidx][None]) ** 2).sum(-1)
        best[s:s + 2000] = dd.argmin(1)
    cg = cidx[best]
    cr = r.normal(size=(clumps, 3))[best]
    clen = (1 + 0.16 * r.normal(size=clumps))[best]
    L = L * np.clip(clen, 0.7, 1.35) * r.uniform(0.86, 1.06, n)
    lift = r.uniform(0.001, 0.013, n)
    P = np.zeros((n, k, 3))
    P[:, 0] = root - 0.002 * grad(f, root)
    p, d = root.copy(), d0 / length(d0)[:, None]
    seg = (L / (k - 1))[:, None]
    g = A((0, 0, -1.0))
    for i in range(1, k):
        u = i / (k - 1)
        tgt = comb * (1 - 0.55 * u) + g * (0.45 + 1.5 * u)
        tgt = tgt + 0.38 * cr * u + 0.10 * r.normal(size=(n, 3))
        tgt /= length(tgt)[:, None]
        b = (1 - stiff)[:, None] * (0.42 + 0.25 * u)
        d = d * (1 - b) + tgt * b
        d /= length(d)[:, None]
        p = p + d * seg
        dist = f(p) - (0.002 + lift * min(1, u * 3))
        push = dist < 0
        if push.any():
            nn = grad(f, p[push])
            p[push] -= dist[push][:, None] * nn
            dn = (d[push] * nn).sum(-1)
            d[push] -= np.minimum(dn, 0)[:, None] * nn
        P[:, i] = p
    # clumping: pull toward the clump's leader, more at the tips
    u = np.linspace(0, 1, k)[None, :, None]
    lead = P[cg]
    off = (P[:, :1] - lead[:, :1])
    tgt = lead + off * (1 - u) ** 1.2
    fly = (r.uniform(size=n) < 0.045)[:, None, None]
    ck = clump * r.uniform(0.55, 1.0, n)[:, None, None] * np.where(fly, 0.1, 1.0)
    P = P * (1 - ck * u ** 0.8) + tgt * ck * u ** 0.8
    P += fly * u ** 1.3 * (0.010 * r.normal(size=(n, 1, 3)) + A((0, 0, 0.004)))
    P += frizz * u * np.cumsum(r.normal(size=P.shape), 1) / math.sqrt(k)
    ra = rad * (1.0 - 0.65 * np.linspace(0, 1, k) ** 2)
    return P, ra


class Head:
    """objects in head space, all parented to self.e (an empty at the head pivot)"""

    def __init__(self, S, hair=None, hair_color="#2b1b12", h=0.0019, brows=True):
        self.S = S
        S["_acne"] = acne_pts(S)
        sig = repr({k: v for k, v in S.items() if k not in ("skin", "iris", "brow", "lipc", "name", "flush", "bags", "freckles", "stache")})
        tip = 0.114 + 0.026 * S["nose"]  # a long nose must not touch the edge of the box, or its tip is cut open
        y0 = -0.150 if tip < 0.146 else -tip - 0.010
        v, t, at = mesh("head8" + sig + ("" if y0 == -0.150 else f"y{y0:.3f}"), head_f(S), (-0.135, y0, -0.25), (0.135, 0.150, 0.165), h if S["acne"] == 0 else min(h, 0.00135), paint(S))
        self.e = link(bpy.data.objects.new(S["name"] + "_head", None))
        self.o = meshobj("head", v, t, skin_mat(S), at)
        self.o.parent = self.e
        self.shapes(v)
        self.teeth()
        self.eyes, self.lids = [], []
        ex, ey, ez = S["eye"]
        me = bpy.data.meshes.new("eye")
        import bmesh

        bm = bmesh.new()
        bmesh.ops.create_uvsphere(bm, u_segments=40, v_segments=28, radius=1.0)
        bm.to_mesh(me)
        bm.free()
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
        me.materials.append(eye_mat(S["iris"]))
        for s in (-1, 1):
            o = link(bpy.data.objects.new("eye", me))
            o.parent, o.location, o.scale = self.e, (s * ex, ey, ez), (S["eye_r"],) * 3
            self.eyes.append(o)
            u, l = lid(S["eye_r"], True, S, S["lash"]), lid(S["eye_r"], False, S, 0)
            for x in (u, l):
                x.parent, x.location = self.e, (s * ex, ey, ez)
                x.rotation_mode = "XYZ"
            self.lids.append((u, l))
        self.brows = []
        if brows:
            r = np.random.default_rng(5)
            n = 480
            for s in (-1, 1):
                a = r.uniform(0, 1, n)
                x = 0.014 + a * 0.050
                z = 0.047 + 0.010 * np.sin(a * 2.2) - 0.004 * a + r.normal(0, 0.0030 * S["brow_w"] * 1, n) * (1.15 - a * 0.7)
                p = np.stack([x, np.full(n, -0.13), z], -1)
                f = head_f(dict(S, _acne=[]))
                for _ in range(40):
                    p[:, 1] += np.clip(f(p), 0.0001, 0.01)
                dirv = np.stack([np.full(n, 0.9), 0.25 * a, 0.55 * (1 - 1.5 * a)], -1) + r.normal(0, 0.12, (n, 3))
                dirv /= length(dirv)[:, None]
                P = p[:, None] + dirv[:, None] * (np.linspace(0, 1, 5) * 0.0125)[None, :, None]
                nn = grad(f, p)
                P += nn[:, None] * (0.0012 + 0.0022 * np.sin(np.linspace(0, 1, 5) * 3.0))[None, :, None]
                P -= A((0.036, -0.092, 0.048))
                P[..., 0] *= s
                o = curves_obj("brow", P, 0.00030 * np.linspace(1, 0.3, 5), hair_mat(S["brow"]))
                o.parent, o.location = self.e, (s * 0.036, -0.092, 0.048)
                self.brows.append((o, s))
        if S["stache"]:  # the moustache of a boy who has never shaved, and the few hairs that join his brows
            r = np.random.default_rng(21)
            n = int(S["stache"])
            f = head_f(dict(S, _acne=[]))
            x = np.r_[r.uniform(-1, 1, n) * 0.027, r.normal(0, 0.007, n // 4)]
            z = np.r_[-0.0535 - 0.006 * r.uniform(0, 1, n) - 0.0035 * (x[:n] / 0.027) ** 2, 0.047 + r.normal(0, 0.003, n // 4)]
            keep = (np.abs(x) > 0.0035) | (z > 0)
            x, z = x[keep], z[keep]
            p = np.stack([x, np.full(len(x), -0.15), z], -1)
            for _ in range(60):
                p[:, 1] += np.clip(f(p) + 0.0002, -0.002, 0.01)
            up = z > 0
            dv = np.stack([np.where(up, r.normal(0, .7, len(x)), np.sign(x) * 0.55), np.full(len(x), -0.45), np.where(up, 0.6, -0.8)], -1) + r.normal(0, 0.20, (len(x), 3))
            dv /= length(dv)[:, None]
            L = r.uniform(0.0045, 0.0085, len(x))[:, None, None]
            curves_obj("stache", p[:, None] + dv[:, None] * np.linspace(0, 1, 4)[None, :, None] * L, 0.00030 * np.linspace(1, 0.35, 4), hair_mat("#1d120c")).parent = self.e
        self.hair = None
        if hair is not None:
            import inspect
            P, ra = cached(repr(sorted(S.items(), key=lambda kv: kv[0])) + inspect.getsource(hair) + repr(getattr(hair, "key", "")) + inspect.getsource(groom), lambda: hair(S))
            self.hair = curves_obj("hair", P, ra, hair_mat(hair_color))
            self.hair.parent = self.e
            self.hairP = P
        self.pose()

    def teeth(self):
        """a real row of upper teeth, a lower row on the jaw, gums and a tongue"""
        if ("tooth",) not in MATS:
            for k, c, r, s in ((("tooth",), "#e9dfcb", 0.22, 0.25), (("gum",), "#b4564f", 0.30, 0.3), (("tongue",), "#b85f5c", 0.38, 0.3)):
                g = N(k[0])
                g.pbr(Base_Color=c, Roughness=r, Coat_Weight=0.35, Coat_Roughness=0.1, Subsurface_Weight=s, Subsurface_Radius=(0.004, 0.002, 0.001), Subsurface_Scale=1.0)
                MATS[k] = g.m
        self.jaw = link(bpy.data.objects.new("jaw", None))
        self.jaw.parent = self.e

        def arch(top):
            W = [0.0043, 0.0034, 0.0037, 0.0033, 0.0033] if top else [0.0029, 0.0030, 0.0034, 0.0032, 0.0033]
            Hh = [0.0062, 0.0056, 0.0061, 0.0050, 0.0048] if top else [0.0050, 0.0050, 0.0054, 0.0048, 0.0046]
            x = [0.0]
            out = []
            for w, h in zip(W, Hh):
                c = x[-1] + w / 2 * 0.98
                x.append(x[-1] + w * 0.98)
                out.append((c, w, h))
            R_ = 0.0215 if top else 0.0200
            z0 = -0.0662 if top else -0.0797
            y0 = -0.0950 if top else -0.0928

            def f(p):
                q = p.copy()
                q[:, 0] = np.abs(q[:, 0])
                d = np.full(len(p), 1.0)
                for c, w, h in out:
                    a = c / R_
                    cx, cy = R_ * math.sin(a), y0 + R_ * 1.25 * (1 - math.cos(a))
                    u = (q[:, 0] - cx) * math.cos(a) + (q[:, 1] - cy) * math.sin(a)
                    n_ = -(q[:, 0] - cx) * math.sin(a) + (q[:, 1] - cy) * math.cos(a)
                    zc = z0 - h / 2 if top else z0 + h / 2
                    e = A((w * 0.46, 0.0017, h * 0.5)) - 0.0008
                    dd = np.abs(np.stack([u, n_, q[:, 2] - zc], -1)) - e
                    dd = length(np.maximum(dd, 0)) + np.minimum(dd.max(-1), 0) - 0.0008
                    d = np.minimum(d, dd)
                return d
            return f

        def gum(top):
            t = arch(top)
            z0 = -0.0650 if top else -0.0810
            y0 = -0.0930 if top else -0.0908

            def f(p):
                q = np.abs(p[:, 0])
                R_ = 0.0215 if top else 0.0200
                a = np.clip(q / R_, 0, 1)
                cy = y0 + R_ * 1.25 * (1 - np.sqrt(1 - np.minimum(a, 0.95) ** 2))
                r = np.hypot((p[:, 1] - cy) * 0.8, p[:, 2] - z0) - 0.0030 - 0.0004 * np.sin(q * 1700)
                return np.maximum(r, q - 0.0175)
            return f
        for top in (True, False):
            par = self.e if top else self.jaw
            for fn, mt, nm in ((arch(top), ("tooth",), "tooth3"), (gum(top), ("gum",), "gum3")):
                v, t, _ = mesh(nm + str(top), fn, (-0.022, -0.100, -0.090), (0.022, -0.066, -0.056), 0.00062)
                meshobj("teeth", v, t, MATS[mt]).parent = par
        v, t, _ = mesh("tongue3", lambda p: ell(p, (0, -0.0755, -0.0800), (0.0135, 0.0145, 0.0045)) + 0.0010 * np.exp(-(p[:, 0] / 0.0016) ** 2), (-0.016, -0.092, -0.087), (0.016, -0.055, -0.072), 0.0010)
        meshobj("tongue", v, t, MATS[("tongue",)]).parent = self.jaw

    def shapes(self, v):
        o = self.o
        o.shape_key_add(name="Basis")
        x, y, z = v.T
        q = np.abs(x)
        front = np.clip((-y - 0.045) / 0.03, 0, 1)

        def G(cx, cz, rx, rz):
            return np.exp(-(((q - cx) / rx) ** 2 + ((z - cz) / rz) ** 2)) * front

        sg = np.sign(x)
        mid = 1 / (1 + np.exp((z + 0.0715) / 0.0009))  # 1 below the lip line
        K = {}
        corner = G(0.031, -0.071, 0.016, 0.014)
        smile = np.zeros_like(v)
        smile[:, 2] += 0.0125 * corner - 0.0025 * G(0, -0.072, 0.014, 0.012) + 0.0065 * G(0.052, -0.040, 0.022, 0.020)
        smile[:, 0] += sg * 0.0085 * corner
        smile[:, 1] += 0.0045 * corner - 0.004 * G(0.052, -0.040, 0.022, 0.02)
        K["smile"] = smile
        fr = np.zeros_like(v)
        fr[:, 2] += -0.0075 * corner + 0.0022 * G(0, -0.074, 0.016, 0.012)
        fr[:, 0] += -sg * 0.002 * corner
        K["frown"] = fr
        op = np.zeros_like(v)
        jawm = np.clip((-0.0715 - z) / 0.012, 0, 1) * np.exp(-((q / 0.050) ** 4)) * np.clip((-y - 0.01) / 0.05, 0, 1)
        below = np.clip((-0.0735 - z) / 0.010, 0, 1)
        w = np.maximum(mid * np.exp(-(q / 0.0215) ** 2.6) * front, jawm * 0.9 * below)
        op[:, 2] += -0.0042 * mid * np.exp(-(q / 0.013) ** 2) * front * np.exp(-((z + 0.077) / 0.010) ** 2)
        op[:, 2] += -0.020 * w
        op[:, 1] += 0.005 * w
        op[:, 2] += 0.0022 * (1 - mid) * G(0, -0.064, 0.02, 0.008)
        K["open"] = op
        pr = np.zeros_like(v)  # pressed / thin lips
        lipb = G(0.0, -0.079, 0.030, 0.008)
        lipt = G(0.0, -0.064, 0.030, 0.007)
        pr[:, 1] += 0.0045 * (lipb + lipt)
        pr[:, 2] += 0.0025 * lipb - 0.0020 * lipt
        K["press"] = pr
        # speech: rounded lips (oo, w), spread lips (ee), lower lip under the teeth (f, v)
        zone = np.exp(-(q / 0.037) ** 4) * np.exp(-((z + 0.0715) / 0.018) ** 2) * front
        ro = np.zeros_like(v)
        ro[:, 0] += -0.40 * x * zone
        ro[:, 1] += -0.0065 * G(0, -0.0715, 0.024, 0.014)
        ro[:, 2] += -0.0042 * mid * G(0, -0.078, 0.016, 0.012) + 0.0022 * (1 - mid) * G(0, -0.064, 0.016, 0.010)
        K["round"] = ro
        sp = np.zeros_like(v)
        sp[:, 0] += 0.17 * x * zone
        sp[:, 1] += 0.0020 * zone
        sp[:, 2] += -0.0030 * mid * G(0, -0.078, 0.026, 0.010) + 0.0016 * (1 - mid) * G(0, -0.064, 0.026, 0.010) + 0.0015 * corner
        K["spread"] = sp
        fv = np.zeros_like(v)
        fv[:, 1] += 0.0060 * mid * lipb
        fv[:, 2] += 0.0035 * mid * lipb + 0.0020 * (1 - mid) * lipt
        K["fv"] = fv
        for k, d in K.items():
            sk = o.shape_key_add(name=k)
            sk.slider_min, sk.slider_max = -1.0, 1.5
            sk.data.foreach_set("co", (v + d).astype(np.float32).ravel())
        self.K = o.data.shape_keys.key_blocks

    def neck_key(self, M, k, frame, slim=1.0):
        """M: where a point of the neck sits, in head space, when the head goes back but the neck stays put. k: how far back the head is, 1 = the pose M was made for."""
        if "neck" not in self.K:
            n = len(self.o.data.vertices)
            v = np.empty(n * 3, np.float32)
            self.K["Basis"].data.foreach_get("co", v)
            v = v.reshape(-1, 3).astype(float)
            ax = np.hypot(v[:, 0], v[:, 1] - np.interp(-v[:, 2], [0.075, 0.26], [0.024, 0.040]))
            t = np.clip((-0.105 - v[:, 2]) / 0.105, 0, 1)
            w = (t * t * (3 - 2 * t) * np.clip((0.075 - ax) / 0.015, 0, 1))[:, None]
            sk = self.o.shape_key_add(name="neck")
            sk.slider_min, sk.slider_max = -1.0, 2.0
            sk.data.foreach_set("co", (v * (1 - w) + (v @ M[:3, :3].T + M[:3, 3]) * w).astype(np.float32).ravel())
            if slim < 1:  # a big head brings a neck wider than the collar: narrow it where it goes in
                a = np.column_stack([np.zeros(n), np.interp(-v[:, 2], [0.075, 0.26], [0.024, 0.040]), v[:, 2]])
                sk = self.o.shape_key_add(name="slim")
                sk.data.foreach_set("co", (v + (a - v) * w * (1 - slim)).astype(np.float32).ravel())
                sk.value = 1.0
            self.K = self.o.data.shape_keys.key_blocks
        self.K["neck"].value = max(-1.0, min(2.0, k))
        if frame is not None:
            self.K["neck"].keyframe_insert("value", frame=frame)

    def pose(self, frame=None, blink=0.0, wide=0.0, squint=0.0, look=(0, 0), smile=0.0, frown=0.0, open=0.0, press=0.0, brow=(0, 0), worry=0.0, sleepy=0.0, wink=0.0, round=0.0, spread=0.0, fv=0.0):
        """look = (yaw right-of-character +x, pitch up) in radians; brow = (his right, his left) raise in -1..1"""
        yaw, pit = look
        for i, o in enumerate(self.eyes):
            o.rotation_euler = (-pit, 0, yaw)
        for i, (u, l) in enumerate(self.lids):
            b = blink if i else max(blink, wink)
            op = 0.47 + 0.36 * wide - 0.17 * sleepy - 0.18 * squint + 0.55 * pit * (1 if pit < 0 else 0.6)
            lo = -0.42 - 0.12 * wide + 0.20 * squint + 0.25 * min(pit, 0) + 0.10 * max(smile, 0)
            cl = -0.34
            u.rotation_euler = (-(op * (1 - b) + cl * b), 0, 0)
            l.rotation_euler = (-(lo * (1 - b) + (cl - 0.02) * b), 0, 0)
        for (o, s), r in zip(self.brows, brow):
            ex = 0.036
            o.location = (s * (ex - 0.003 * worry), -0.092 - 0.001 * max(r, 0) - 0.0008, 0.048 + self.S["brow_h"] + 0.0085 * r + 0.002 * worry)
            o.rotation_euler = (0, s * 0.30 * worry + s * -0.10 * min(r, 0) * -1, 0)
        for k, v in (("smile", smile), ("frown", frown), ("open", open), ("press", press), ("round", round), ("spread", spread), ("fv", fv)):
            self.K[k].value = v - (0.085 if k == "open" else 0)  # lips meet at rest
        if frame is not None:
            for o in self.eyes:
                o.keyframe_insert("rotation_euler", frame=frame)
            for u, l in self.lids:
                u.keyframe_insert("rotation_euler", frame=frame)
                l.keyframe_insert("rotation_euler", frame=frame)
            for o, _ in self.brows:
                o.keyframe_insert("rotation_euler", frame=frame)
                o.keyframe_insert("location", frame=frame)
            self.jaw.location = (0, 0.004 * open, -0.0175 * open)
            self.jaw.keyframe_insert("location", frame=frame)
            for k in ("smile", "frown", "open", "press", "round", "spread", "fv"):
                self.K[k].keyframe_insert("value", frame=frame)


# ------------------------------------------------------------------------------------------ hair styles
def wes_hair(S, seed=3, back=0.0):
    """a grown-out mop: parted on his left, the fringe swept across and down over his right eye. back 0..1 pushes it off his face"""

    def st(p, r):
        n = grad(skull(S), p)
        x, y, z = p.T
        front = np.clip((-y - 0.0) / 0.06, 0, 1) * np.clip((z - 0.045) / 0.05, 0, 1)
        top = np.clip((z - 0.09) / 0.05, 0, 1)
        right = x < 0.030 + 0.01 * np.sin(y * 60)
        cx = np.where(right, -0.62 - 0.25 * (x + 0.03) / 0.08, 0.75) * np.clip(np.abs(x - 0.030) / 0.012, 0.45, 1)  # the parting closes over a little
        comb = np.stack([front * cx + (1 - front) * 0.30 * np.sign(x), -0.95 * front * np.where(right, 1.0, 0.55) + 0.30 * (1 - front) * (y > 0.02), -0.12 - 0.10 * front - 0.5 * (1 - top)], -1)
        L = 0.092 + 0.070 * front * right - 0.004 * front * ~right + 0.030 * top
        if back:
            f = np.clip(front * 1.6, 0, 1)[:, None]
            comb = comb * (1 - back * f) + back * f * np.stack([-0.10 + 1.2 * np.clip(-x - 0.03, 0, 1) * 6, 1.25 + 0 * x, 0.40 + 0 * x], -1)
            L = L * (1 - 0.30 * back * f[:, 0])
        d0 = n * 0.75 + comb * 0.6 + A((0, 0, 0.30)) * front[:, None]
        return d0, comb, L, np.full(len(p), 0.15)

    return groom(S, st, n=15000, k=14, seed=seed, clumps=300, clump=0.80, frizz=0.0034, fine=1.3)  # unwashed: heavy locks
