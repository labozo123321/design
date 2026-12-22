"""Who is in the film: Wes, his sister June, his mom, his aunt Dee, his grandpa, the kids at school, a teacher, a poodle."""
import math
import numpy as np
from sdf import A, cap, ell, fbm, length, mesh, noise, polycap, smax, smin, sphere
from bl import cube, cyl, lathe, link, meshobj, pbr, N, MATS, srgb
import bpy
import head as H
from body import Char, cloth


def key(k):
    def d(f):
        f.key = k
        return f
    return d


def sleek(back=1.0, L0=0.10, down=0.2, stiff=0.1, n=11000, clumps=200, frizz=0.0015, clump=0.5, line=None):
    """hair pulled back toward a point behind the crown"""
    def h(S):
        def st(p, r):
            nn = H.grad(H.skull(S), p)
            c = A((0, 0.125, 0.085)) - p
            dist = length(c)
            comb = c / dist[:, None] * back - A((0, 0, down))
            return nn * 0.35 + comb, comb * 1.6 + A((0, 0, 0.9)), np.minimum(dist * 1.02, 0.24), np.full(len(p), stiff)
        return H.groom(S, st, n=n, k=12, clumps=clumps, clump=clump, frizz=frizz, line=line)
    h.key = (back, L0, down, stiff, n, clumps, frizz, clump)
    return h


def long_hair(L0=0.24, part=0.0, wave=0.0, n=13000, fringe=0.0, seed=4):
    def h(S):
        def st(p, r):
            nn = H.grad(H.skull(S), p)
            x, y, z = p.T
            f = np.clip((-y) / 0.06, 0, 1) * np.clip((z - 0.05) / 0.05, 0, 1)
            sg = np.where(x > part, 1.0, -1.0)
            comb = np.stack([sg * (0.55 * f + 0.10), 0.20 + 0.25 * f - 1.2 * f * fringe, -0.7 + 0 * x], -1)
            return nn * 0.6 + comb * 0.7 + A((0, 0, 0.2)) * f[:, None], comb, L0 * (0.75 + 0.35 * np.clip((z + 0.05) / 0.2, 0, 1)) * (1 - 0.55 * f * fringe), np.full(len(p), 0.1)
        P, ra = H.groom(S, st, n=n, k=16, seed=seed, clumps=240, clump=0.6, frizz=0.003)
        if wave:
            u = np.linspace(0, 1, 16)[None, :]
            P[..., 0] += wave * u * np.sin(u * 14 + P[:, :1, 1] * 40)
            P[..., 1] += wave * u * np.cos(u * 14 + P[:, :1, 0] * 40)
        return P, ra
    h.key = (L0, part, wave, n, fringe, seed)
    return h


def curly(L0=0.075, n=9000, curl=0.010, out=1.0, turns=5, k=16, seed=6):
    def h(S):
        root, r = H.scalp_points(S, n, seed)
        nn = H.grad(H.skull(S), root)
        ci = r.choice(n, 420, replace=False)
        b = np.concatenate([((root[s:s + 2000, None] - root[ci][None]) ** 2).sum(-1).argmin(1) for s in range(0, n, 2000)])
        d = nn * out + 0.55 * r.normal(size=(420, 3))[b] + A((0, 0, -0.15))
        d /= length(d)[:, None]
        L = L0 * (0.8 + 0.4 * r.random(420)[b]) * r.uniform(0.85, 1.05, n)
        u = np.linspace(0, 1, k)
        P = root[:, None] + d[:, None] * (u[None, :, None] * L[:, None, None])
        a = np.cross(d, A((0.3, 0.5, 0.8)))
        a /= length(a)[:, None]
        c = np.cross(d, a)
        ph = r.uniform(0, 6.28, 420)[b][:, None] + u[None] * turns * 6.28
        rr = curl * np.minimum(1, u * 4)[None] * r.uniform(0.8, 1.2, n)[:, None]
        P += a[:, None] * (np.cos(ph) * rr)[..., None] + c[:, None] * (np.sin(ph) * rr)[..., None]
        P[..., 2] -= 0.02 * u[None] ** 2
        return P, 0.0006 * (1 - 0.4 * u ** 2)
    h.key = (L0, n, curl, out, turns, k, seed)
    return h


def crop(L0=0.022, top=0.035, up=0.6, n=12000, seed=8, fwd=-0.4):
    def h(S):
        def st(p, r):
            nn = H.grad(H.skull(S), p)
            z = p[:, 2]
            t = np.clip((z - 0.06) / 0.06, 0, 1)
            comb = np.stack([0.1 * np.sign(p[:, 0]), fwd + 0 * z, up * t - 0.3 * (1 - t)], -1)
            return nn * 0.8 + comb, comb + A((0, 0, 0.9)) * t[:, None], L0 * (1 - t) + top * t, np.full(len(p), 0.5)
        return H.groom(S, st, n=n, k=7, seed=seed, clumps=420, clump=0.35, frizz=0.002)
    h.key = (L0, top, up, n, seed, fwd)
    return h


def tail(c, d, L, n=2600, r0=0.018, color="#2b1b12", seed=2, curl=0.0, fall=1.0, k=14):
    """a ponytail or bun wisp: strands from a disc at c, setting off along d and falling"""
    r = np.random.default_rng(seed)
    c, d = A(c, float), A(d, float)
    d /= np.linalg.norm(d)
    o = r.normal(size=(n, 3)) * r0 * 0.5
    p = c + o
    v = d + 0.35 * r.normal(size=(n, 3)) * 0.6 + o / r0 * 0.5
    v /= length(v)[:, None]
    P = np.zeros((n, k, 3))
    l = L * r.uniform(0.75, 1.05, n)[:, None] / (k - 1)
    for i in range(k):
        P[:, i] = p
        v = v + A((0, 0, -0.22 * fall)) 
        v /= length(v)[:, None]
        p = p + v * l
    u = np.linspace(0, 1, k)
    mid = P.mean(0, keepdims=True)
    P = P * (1 - 0.45 * u[None, :, None]) + mid * 0.45 * u[None, :, None]
    if curl:
        ph = r.integers(0, 40, n)[:, None] * 0.8 + u[None] * 22
        P[..., 0] += curl * u * np.cos(ph)
        P[..., 1] += curl * u * np.sin(ph)
    return H.curves_obj("tail", P, 0.0006 * (1 - 0.6 * u ** 2), H.hair_mat(color))


def bun(c, R, color, n=3000, seed=3):
    r = np.random.default_rng(seed)
    k = 18
    a = r.normal(size=(n, 3))
    a /= length(a)[:, None]
    b = np.cross(a, r.normal(size=(n, 3)) * 0.35 + A((0, 1, 0.2)))
    b /= length(b)[:, None]
    t = np.linspace(0, 2.4, k)
    P = a[:, None] * np.cos(t)[None, :, None] + b[:, None] * np.sin(t)[None, :, None]
    P = P * (R * (r.uniform(0.86, 1.03, n)[:, None, None] + 0.05 * np.sin(t * 3 + a[:, :1])[..., None])) * A((1, 0.9, 0.95)) + A(c)
    return H.curves_obj("bun", P, 0.0006, H.hair_mat(color))


def scrunchie(c, d, r, color):
    import mathutils
    pts = [(math.cos(a) * r, math.sin(a) * r, 0) for a in np.linspace(0, 2 * math.pi, 26)[:-1]]
    v, t, _ = mesh(f"scr{r}", lambda p: length(np.stack([np.hypot(p[:, 0], p[:, 1]) - r, p[:, 2]], -1)) - r * 0.42 - r * 0.10 * np.sin(np.arctan2(p[:, 1], p[:, 0]) * 11), (-r * 1.8,) * 3, (r * 1.8,) * 3, r / 9)
    o = meshobj("scr", v, t, cloth(color, 1500))
    o.location = c
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = mathutils.Vector(d).to_track_quat("Z", "Y")
    return o


BR = "#2a1a10"


def wes(hands=("relax", "relax"), hood_up=False, back=0.0, top="#56616f", hoodie=True):
    S = H.spec(name="wes", skin="#c68b66", acne=92, bad=0.60, bags=1.0, w=0.96, jaw=0.90, chin=0.74, cheek=0.88, nose=1.36, nose_w=1.12, ear=1.28, lips=0.82, lipc="#9c5a50", brow_w=1.5, stache=230, iris="#6b4a2a")
    C = dict(top=top, pants="#39424f", shoe="#8f8a80", hood=None if hood_up else "down", pocket=True, loose=1.06)
    hr = H.wes_hair
    if back:
        hr = lambda S_: H.wes_hair(S_, back=back)
        hr.key = ("wes", back, __import__("inspect").getsource(H.wes_hair))
    return Char(S, C, hr, BR, hs=1.10, hands=hands, hood_up=hood_up)


def young_wes(hands=("relax", "relax")):
    """fourteen: no hood, no hair to hide behind"""
    S = H.spec(name="wesy", skin="#c68b66", bags=0.35, w=1.0, jaw=0.95, cheek=1.05, nose=1.02, iris="#6b4a2a", freckles=10, seed=3)
    C = dict(top="#0d0e12", pants="#0c0d10", shoe="#111114", collar=True, loose=1.0)
    return Char(S, C, crop(0.030, 0.050, n=11000, fwd=-0.7), BR, s=0.93, hs=1.14, hands=hands)


def june(hands=("relax", "relax")):
    S = H.spec(name="june", skin="#cd9470", w=1.04, jaw=1.03, chin=0.9, cheek=1.22, nose=0.62, nose_w=0.85, eye_r=0.0315, eye=(0.0405, -0.069, 0.004), freckles=34, iris="#6b4a2a", brow_w=0.7, lash=1.2, flush=0.5, lips=0.85, seed=5)
    C = dict(top="#e9a820", pants="#4a6fa5", shoe="#d4473a", sleeve="long", collar=False, loose=0.98, fat=0.96, seed=4)
    c = Char(S, C, sleek(n=9000), BR, s=0.66, hs=1.46, hands=hands)
    for s in (-1, 1):
        o = tail((s * 0.088, 0.060, 0.098), (s * 0.9, 0.35, 0.45), 0.13, color=BR, seed=3 + s, curl=0.006)
        q = scrunchie((s * 0.086, 0.058, 0.096), (s * 0.9, 0.35, 0.45), 0.013, "#e8543f")
        o.parent = q.parent = c.head.e
    return c


def mom(hands=("relax", "relax"), black=False):
    S = H.spec(name="mom", skin="#c68b66", w=0.96, jaw=0.92, chin=0.85, cheek=1.02, nose=0.9, nose_w=0.85, bags=0.45, iris="#5b3f22", brow_w=0.65, lash=1.5, lips=1.12, lipc="#b0564f", ear=0.9, seed=7)
    C = dict(top="#6c9098", pants="#6c9098", shoe="#efece6", sleeve="short", rib=False, hem=0.84, loose=1.0, vneck=1.285)
    if black:  # the night before the funeral
        C.update(top="#0c0d11", pants="#0c0d10", sleeve="long", rib=True, hem=0.885, vneck=1.315)
    c = Char(S, C, sleek(n=11000), BR, s=0.955, hs=1.06, hands=hands)
    o = bun((0, 0.145, 0.105), 0.046, BR)
    o.parent = c.head.e
    # what has come loose since the morning
    for i, (x, y, z, dx, dy, L) in enumerate(((-.083, -.040, .062, -.30, -.30, .135), (.083, -.042, .060, .34, -.34, .115), (-.089, -.016, .044, -.40, .0, .10), (.090, -.012, .042, .40, .0, .12))):
        q = tail((x, y, z), (dx, dy, -.75), L, n=30, r0=.0032, color=BR, seed=20 + i, curl=.003, fall=1.2)
        q.parent = c.head.e
    return c


def dee(hands=("relax", "relax")):
    S = H.spec(name="dee", skin="#c08560", w=1.05, jaw=1.05, chin=1.0, cheek=1.2, nose=0.95, iris="#4a3a20", brow_w=0.8, lash=1.8, lips=1.15, lipc="#c0364a", flush=0.5, seed=8)
    C = dict(top="#d65a8a", pants="#3a3550", shoe="#ffffff", sleeve="short", rib=False, hem=0.83, loose=1.14, fat=1.1)
    return Char(S, C, curly(0.095, 9000, 0.012), "#8a3a1c", s=0.95, hs=1.08, hands=hands)


def grandpa(hands=("relax", "relax"), black=False, track=False):
    S = H.spec(name="gramps", skin="#b97e5a", w=1.0, jaw=1.08, chin=1.2, cheek=0.95, nose=1.4, nose_w=1.25, bags=0.6, iris="#4a4038", brow="#b8b2a8", brow_w=1.5, ear=1.25, lash=0, seed=9)
    C = dict(top="#8c4b36", pants="#6f6552", shoe="#4a3a2c", collar=True, loose=1.05, fat=1.08, seed=6)
    if black:
        C.update(top="#101116", pants="#0f1013")
    if track:  # dressed for five in the morning
        C.update(top="#8f2f2a", pants="#2a2d36", shoe="#ece8de")
    return Char(S, C, crop(0.018, 0.014, n=6000), "#d8d4cc", s=0.98, hs=1.06, hands=hands)


KIDS = [
    dict(sp=dict(skin="#8a5638", w=1.0, jaw=1.0, nose=0.95, nose_w=1.2, lips=1.25, iris="#2e1c10"), hair=("curly", 0.06), hc="#17100c", C=dict(top="#d9563b", pants="#2f3a52", shoe="#f2f0ea", hood="down", pocket=True, loose=1.0), s=1.02),
    dict(sp=dict(skin="#efc3a2", w=0.95, jaw=0.9, chin=0.85, nose=0.8, iris="#3f6f8f", lash=1.5, brow_w=0.7), hair=("long", 0.27), hc="#c98f45", C=dict(top="#e7dfd0", pants="#5a7fa8", shoe="#ffffff", collar=True, loose=0.95), s=0.95),
    dict(sp=dict(skin="#d9a27c", w=1.05, jaw=1.12, chin=1.25, nose=1.0, iris="#5b4326"), hair=("crop", 0.05), hc="#5a3820", C=dict(top="#3f7d5a", pants="#c2b190", shoe="#f2f0ea", sleeve="short", rib=False, hem=0.84, fat=1.08), s=1.05),
    dict(sp=dict(skin="#c99062", w=0.98, cheek=1.1, jaw=0.95, nose=0.75, lash=1.5, iris="#3a2414"), hair=("wave", 0.22), hc="#1d1410", C=dict(top="#7d5ba6", pants="#2b2f3f", shoe="#ffffff", loose=1.0, hood="down"), s=0.94),
    dict(sp=dict(skin="#6f4430", w=1.0, jaw=1.02, nose=1.0, nose_w=1.25, lips=1.25, iris="#20130c"), hair=("crop", 0.012), hc="#120c0a", C=dict(top="#e2b13c", pants="#3c4a63", shoe="#d9563b", loose=1.02, collar=True), s=1.03),
    dict(sp=dict(skin="#f0cdb0", w=1.06, cheek=1.2, jaw=1.05, nose=0.85, freckles=30, iris="#4a7a55"), hair=("mop", 0.09), hc="#a8481f", C=dict(top="#4f86b8", pants="#6a5a48", shoe="#e8e4da", loose=1.05, fat=1.1), s=0.97),
]


def kid(i, hands=("relax", "relax"), smile=False, h=0.0085, hh=0.0025):
    K = KIDS[i % len(KIDS)]
    kind, L = K["hair"]
    hr = dict(curly=lambda: curly(L, 7000), long=lambda: long_hair(L, 0.01, n=9000, fringe=0.25), crop=lambda: crop(0.016, L, n=9000), wave=lambda: long_hair(L, -0.02, 0.012, 9000, fringe=0.25), mop=lambda: long_hair(L, 0.02, 0.006, 9000, fringe=1.0))[kind]()
    return Char(H.spec(name=f"kid{i}", seed=20 + i, **K["sp"]), dict(K["C"], seed=20 + i), hr, K["hc"], s=K["s"], hs=1.08, hands=hands, h=h, hh=hh)


def miles(hands=("relax", "relax")):
    """the best friend"""
    return kid(5, hands, h=.0068, hh=.0021)


def poodle(half=True):
    """a groomed poodle, groomed on one side only"""
    root = link(bpy.data.objects.new("dog", None))
    fur = pbr("#f3ece2", 0.95, sheen=0.6, bump=(140, 0.8, 0.004))
    skin = pbr("#e9b9a4", 0.7)

    def curl(p, a=0.010, f=55):
        return a * np.abs(noise(p, f, 1)) + a * 0.7 * np.abs(noise(p, f * 1.9, 2))

    def body(p):
        d = smin(ell(p, (0, 0.02, 0.36), (0.085, 0.17, 0.09)), cap(p, (0, -0.13, 0.40), (0, -0.19, 0.53), 0.045, 0.04), 0.04)
        for x in (-0.05, 0.05):
            d = smin(d, cap(p, (x, -0.10, 0.33), (x, -0.105, 0.03), 0.024, 0.020), 0.02)
            d = smin(d, cap(p, (x, 0.15, 0.33), (x, 0.17, 0.03), 0.028, 0.020), 0.02)
        d = smin(d, ell(p, (0, -0.215, 0.585), (0.046, 0.055, 0.045)), 0.03)
        d = smin(d, cap(p, (0, -0.24, 0.575), (0, -0.325, 0.560), 0.026, 0.017), 0.015)
        d = smin(d, cap(p, (0, 0.18, 0.42), (0, 0.24, 0.52), 0.010, 0.008), 0.01)
        return d

    def puffs(p):
        q = p.copy()
        d = ell(p, (0, -0.195, 0.655), (0.070, 0.068, 0.062))
        d = np.minimum(d, sphere(p, (0, 0.25, 0.545), 0.040))
        for x in (-0.05, 0.05):
            d = np.minimum(d, ell(p, (x, -0.105, 0.075), (0.045, 0.045, 0.050)))
            d = np.minimum(d, ell(p, (x, 0.168, 0.075), (0.045, 0.045, 0.050)))
        big = smin(ell(p, (0, -0.07, 0.385), (0.135, 0.135, 0.135)), ell(p, (0, -0.15, 0.475), (0.095, 0.095, 0.10)), 0.04)
        if half:
            big = smax(big, p[:, 0] - 0.012, 0.02)
        d = np.minimum(d, big)
        for s in (-1, 1):
            d = np.minimum(d, ell(p, (s * 0.082, -0.195, 0.575), (0.030, 0.040, 0.070)))
        return d - curl(p)

    v, t, _ = mesh("dogb2", body, (-0.12, -0.36, 0.0), (0.12, 0.28, 0.72), 0.006)
    meshobj("dog", v, t, skin).parent = root
    v, t, _ = mesh(f"dogp2{half}", puffs, (-0.17, -0.30, 0.0), (0.17, 0.32, 0.75), 0.005)
    meshobj("puff", v, t, fur).parent = root
    blk = pbr("#120d0c", 0.15, coat=1.0)
    for c, r in (((0, -0.340, 0.566), 0.013), ((-0.026, -0.262, 0.602), 0.0105), ((0.026, -0.262, 0.602), 0.0105)):
        o = lathe([(0.0001, -1), (0.5, -0.86), (0.86, -0.5), (1, 0), (0.86, 0.5), (0.5, 0.86), (0.0001, 1)], blk, c, 20)
        o.scale = (r, r, r)
        o.parent = root
    return root
