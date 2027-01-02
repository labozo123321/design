"""Stairs, rooms, rooftops, a map. Two homes side by side with a wall between them that is two thousand kilometres thick."""
import json, os, sys
HERE14 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE14)
import script, groove  # ours, before the other films' folders join the path
sys.path += [os.path.join(HERE14, "../elser"), os.path.join(HERE14, "../extra")]
from place13 import *
from people import tie
from troops import neckcloth, gloves, press, cap_flat, capmesh, tf_of, sig_of
TEAL, PLUM, SAND = "#2f6f78", "#6a4f8a", "#d8c8a8"
DARKW = "#10182c"


def key_(o, ch, v, f):
    setattr(o.data, ch, v); o.data.keyframe_insert(ch, frame=f)


class Flash:
    """a light that is only there on the beat: something far away went off"""

    def __init__(self, loc, tgt, e=600, c="#ffb060", size=1.0, base=0.0):
        self.l = light("AREA", loc, tgt, base, c, size); self.e, self.b = e, base

    def key(self, f, on=1.0):
        key_(self.l, "energy", self.b + self.e * on * math.exp(-NOW["s"] / .13), f)


def quad(x, z, w, h, mat, y=0.0, M=None):
    """a picture standing up, facing -y"""
    me = bpy.data.meshes.new("quad"); me.from_pydata([(-w / 2, 0, -h / 2), (w / 2, 0, -h / 2), (w / 2, 0, h / 2), (-w / 2, 0, h / 2)], [], [(0, 1, 2, 3)]); uv = me.uv_layers.new()
    for l, q in zip(uv.data, ((0, 0), (1, 0), (1, 1), (0, 1))):
        l.uv = q
    me.materials.append(mat); o = link(bpy.data.objects.new("quad", me)); o.location = (x, y, z); return o


class Phone:
    """screen to -y, up +z. several screens, one showing"""

    def __init__(self, shots=None, s=1.35, e=1.6, glow_="#cfe4ff", lum=3.0, back="#1c1e26"):
        b = pbr(back, .3, .3, coat=.6); P = [cube((0, .004, 0), (.074 * s, .0085 * s, .152 * s), b, .004)]; self.q = []
        for n in (shots or [None]):
            o = quad(0, 0, .068 * s, .140 * s, image_mat(os.path.join(HERE14, "screens", n), e) if n else glow(glow_, lum), -.0052 * s); self.q.append(o); P.append(o)
        P.append(cube((-.022 * s, .012 * s, .052 * s), (.022 * s, .006 * s, .030 * s), pbr("#0c0d12", .2, .5), .002)); self.e = bundle(P, "phone"); self.l = light("AREA", (0, -.02, 0), (0, -1, 0), 0, glow_, .10 * s); self.l.parent = self.e; self.y = [o.location.y for o in self.q]

    def key(self, f, M, n=0, lum=0.0):
        put(self.e, M, f); key_(self.l, "energy", lum, f)
        for i, o in enumerate(self.q):
            o.location.y = self.y[i] - (0 if i == n else -.008); o.keyframe_insert("location", frame=f)


def dusk_(c="#1a2c58", top="#04060f", g="#3a5a9a", **k):
    return wall(c, top, y=50, w=110, h=60, z=14, glow=g, gx=k.get("gx", 0), gz=k.get("gz", 4), gr=k.get("gr", 12), mid=.36)


def window(x, y, z, w=1.1, h=2.4, rot=0.0, c="#8fb8d8", e=1.6):
    """no two bars in the same plane: where they met, the ink saw a hole"""
    M = T(x, y, z) @ R(0, 0, rot); fr = pbr("#e8dcc0", .6)
    def bx(c_, s_, m, b=.01):
        o = cube((0, 0, 0), s_, m, b); o.matrix_world = M @ T(*c_)
    bx((0, .02, 0), (w, .04, h), glow(c, e), 0); bx((0, 0, h / 2 + .06), (w + .24, .17, .12), fr); bx((0, 0, -h / 2 - .06), (w + .30, .24, .12), fr)
    for s in (-1, 1):
        bx((s * (w / 2 + .05), 0, 0), (.10, .14, h + .1), fr)
    bx((0, -.010, 0), (.05, .06, h), fr, 0)
    for q in (-.25, .15):
        bx((0, -.014, q * h), (w, .061, .05), fr, 0)


def pane(x, y, z, w, h, c="#16264a", e=1.0, fr="#e8e2d4", rot=0.0):
    """a plain modern window"""
    window(x, y, z, w, h, rot, c, e)


def bulb(at=(0, .5, 2.3), on=60, c="#ffd8a0", L=.5):
    x, y, z = at; cyl((x, y, z), (x, y, z + L), .006, pbr("#1a1512", .5), 6); o = ell_(.048, glow(c, 14)); o.location = (x, y, z - .03); l = light("POINT", (x, y, z - .12), (0, 0, 0), on, c, .12)
    return o, l


def stairs(c="#2f6f78", step="#b8b0a4", x=0.0, w=1.5, n=13, rail_="#d8b25a", win="#1c3468", we=1.2):
    """a stairwell, seen from the bottom. y = .9 + .28 k, z = .17 k"""
    lo = pbr(tone(c, .72), .6, coat=.2); up = pbr("#e2dac8", .85, bump=(5, .3, .01), var=.06); st = pbr(step, .6, bump=(8, .2, .01), var=.1); plane((x, -.5, 0), 6, 3.0, st)
    for k in range(n):
        cube((x, .9 + .28 * k + .14, .085 + .17 * k), (w, .30, .17), st, .012); cube((x, .9 + .28 * k - .004, .17 + .17 * k - .02), (w, .03, .035), pbr(tone(step, .6), .6), .004)
    top = .9 + .28 * n; cube((x, top + 1.0, .17 * n - .05), (w, 2.0, .1), st, .01); cube((x, top + 2.0, 3.5), (w + .4, .1, 7), up, 0)
    for s in (-1, 1):
        cube((x + s * (w / 2 + .06), 2.0, 3.5), (.12, 9, 7.2), up, 0); o = cube((0, 0, 0), (.02, 5.2, 1.0), lo, .004); o.location = (x + s * (w / 2 - .008), 2.9, 1.65); o.rotation_euler = (math.atan2(.17, .28), 0, 0)
    a, b = (x + w / 2 - .10, .8, .92), (x + w / 2 - .10, .8 + .28 * n, .92 + .17 * n); cyl(a, b, .024, pbr(rail_, .35, .6), 14)
    for k in range(0, n, 2):
        cyl((x + w / 2 - .10, 1.0 + .28 * k, .12 + .17 * k), (x + w / 2 - .10, 1.0 + .28 * k, 1.03 + .17 * k), .010, pbr("#2a2c34", .4, .6), 8)
    pane(x, top + 1.93, .17 * n + 1.55, .9, 1.2, win, we)


UPST = lambda u: (.9 + .28 * u, .17 * u)  # where somebody on step u stands


class Split:
    """two rooms, one wall. she is on the left, he is on the right"""

    def __init__(self, cl=TEAL, cr=PLUM, floor=("#8a6a4a", "#8a8490"), y=2.2, win=("#1c3468", "#2a2458"), we=1.1, h=3.6, divide=True, wz=1.9, front=.12):
        for s, c, fl, wi in ((-1, cl, floor[0], win[0]), (1, cr, floor[1], win[1])):
            m = pbr(c, .85, bump=(5, .3, .01), var=.08); cube((s * 1.55, y, h / 2), (3.0, .1, h), m, 0); cube((s * 1.55, y - .05, .09), (3.0, .06, .18), pbr("#e8e0d0", .6), .01); plane((s * 1.53, .2, 0), 3.06, 5, wood(fl, .5, 6) if s < 0 else pbr(fl, .45, bump=(3, .2, .01), var=.1)); pane(s * .78, y - .07, wz, .62, .95, wi, we)
            cube((s * 2.9, .2, h / 2), (.1, 5, h), m, 0)
        if divide:
            cube((0, (front + 2.3) / 2, h / 2), (.09, 2.3 - front, h), pbr("#ece4d4", .8, bump=(6, .3, .01), var=.05), .006); cube((0, front - .01, h / 2), (.12, .03, h), pbr("#c9a25a", .4, .6), .004)


def duo(kl="#bfe6ff", kr="#ffd6b0", e=70, rim=130, amb="#1a2238", a=.75, y=.6, z=1.1):
    """each side keeps its own light"""
    world(amb, a)
    for s, c, r in ((-1, kl, "#39b6c8"), (1, kr, "#a06aff")):
        light("AREA", (s * .75, y - 2.4, z + 1.0), (s * .55, y, z), e, c, .7); light("AREA", (s * 1.7, y + 1.1, z + 1.2), (s * .5, y, z), rim, r, .7)


# ------------------------------------------------------------------------------------------------ cities
def flat_(at, w=3.4, h=7.0, d=3.0, rot=0.0, tint=SAND, seed=0, lit_=.35, win="#ffd08a", broken=0.0, dark="#1a2030"):
    """a plain block of flats: slabs, balconies, windows. broken: how much of the top is gone"""
    r = np.random.default_rng(seed); G = Group(); M = T(*at) @ R(0, 0, rot); m, sl, rl = pbr(tint, .9, bump=(6, .4, .02), var=.12), pbr(tone(tint, .78), .9, bump=(6, .4, .02), var=.1), pbr(tone(tint, .55), .7); wl, wd = glow(win, 2.2), pbr(dark, .25, coat=.4)
    bx = lambda c, s, mat, bev=.015, e=(0, 0, 0): G.box(M @ Vector(c), s, mat, bev, (M @ R(*e)).to_euler()); fl = int(h / 1.15); nx = max(2, int(w / 1.05)); hs = [h] * nx
    if broken:
        hs = [h * (1 - broken * r.uniform(.15, .95)) for _ in range(nx)]
    for i in range(nx):
        x = (i - (nx - 1) / 2) * w / nx; bx((x, d / 2, hs[i] / 2), (w / nx + .01, d, hs[i]), m, 0)
    for k in range(fl):
        z = (k + 1) * h / fl
        for i in range(nx):
            x = (i - (nx - 1) / 2) * w / nx
            if z > hs[i] + .1:
                continue
            bx((x, -.02, z), (w / nx + .02, .16, .09), sl, .008); on = r.uniform() < lit_; zz = z - .62
            bx((x, -.012, zz), (w / nx * .56, .05, .62), wl if on else wd, 0)
            if not broken and (i + seed) % 2 == 0:
                bx((x, -.34, z - 1.06), (w / nx * .86, .66, .07), sl, .01); bx((x, -.66, z - .86), (w / nx * .86, .04, .36), rl, .01)
            elif not broken and r.uniform() < .35:
                bx((x + w / nx * .1, -.18, z - 1.02), (.34, .24, .24), pbr("#d6d8d4", .5), .02)
    if broken:
        for k in range(7):
            x = r.uniform(-w / 2, w / 2); bx((x, r.uniform(-.5, .3), r.uniform(.4, h * .7)), (r.uniform(.6, 1.3), r.uniform(.5, 1.0), .10), sl, .01, (r.uniform(.3, 1.1), r.uniform(-.5, .5), r.uniform(-.4, .4)))
        for k in range(8):
            x = r.uniform(-w / 2, w / 2); z = r.uniform(.5, .9) * min(hs); cyl_ = cyl(M @ Vector((x, -.05, z)), M @ Vector((x + r.uniform(-.3, .3), -.5, z + r.uniform(-.1, .5))), .012, pbr("#5a3a2a", .7), 6); G.add(cyl_)
    else:
        bx((w * .25, d / 2, h + .28), (.5, .5, .55), rl, .05); bx((-w * .2, d / 2, h + .12), (.7, .5, .25), pbr("#c8ccd0", .4, .3), .03)
    return G.done("flats")


def blocks_(mood="night", seed=0, W=6.6, n=3, y0=1.5, tint=(SAND, "#c8b494", "#e0d4bc", "#b8a890"), lit_=.4, ground="#4a4e5c", end=True):
    """a street of them running away from us"""
    r = np.random.default_rng(seed + 50); plane((0, 14, 0), 30, 44, pbr(ground, .55, bump=(3, .3, .02), var=.15)); k = .42 if mood == "night" else 1.0
    for s in (-1, 1):
        yy = y0
        for i in range(n):
            w = r.uniform(3.2, 4.4); flat_((s * W / 2, yy + w / 2, 0), w - .15, r.uniform(5.2, 8.5), 3.0, -s * PI / 2, tone(tint[(i * 2 + (s > 0)) % 4], k), seed * 9 + i + 5 * (s > 0), lit_ if mood == "night" else .0); yy += w + .2
    if end:
        for i, x in enumerate((-4.2, -.4, 3.6)):
            flat_((x, y0 + n * 4.4 + 4, 0), 3.9, 7.5 + 1.6 * (i % 2), 3, 0, tone(tint[i], k * .9), seed + 30 + i, lit_ if mood == "night" else 0)


def far_city(y=24, w=46, seed=1, c="#26335a", win="#ffc46a", h=(2.2, 5.5), z=0.0, lit_=.5, hills=None):
    """the whole city, far away: boxes with a few lights on"""
    r = np.random.default_rng(seed); G = Group(); m = pbr(c, 1.0, spec=0) if lit_ < .4 else glow(c, .55); wl = glow(win, 2.4); x = -w / 2
    while x < w / 2:
        a = r.uniform(1.0, 2.4); hh = r.uniform(*h); yy = y + r.uniform(-3, 3); G.box((x + a / 2, yy, z + hh / 2), (a, 1.5, hh), m, 0)
        for _ in range(int(9 * lit_)):
            G.box((x + a * r.uniform(.15, .85), yy - .77, z + hh * r.uniform(.15, .95)), (.10, .03, .14), wl, 0)
        x += a * r.uniform(.75, 1.05)
    if hills:
        v = []; nn = 60
        for i in range(nn + 1):
            X_ = -70 + 140 * i / nn; v.append((X_, y + 14, z + 7 + 3.5 * math.sin(i * .55) + 2.2 * math.sin(i * 1.7 + 1) + 1.0 * math.sin(i * 3.1)))
        mm = pbr(hills, 1.0, spec=0); me = bpy.data.meshes.new("hills"); me.from_pydata([(a, b, z - 1) for a, b, _ in v] + v, [], [(i, i + 1, nn + 2 + i, nn + 1 + i) for i in range(nn)]); me.materials.append(mm); link(bpy.data.objects.new("hills", me))
    return G.done("far")


def rubble_(n=90, seed=1, box_=((-3, 3), (1.5, 7)), c=("#b8ac9c", "#a0968a", "#c8bca8"), s=(.08, .5), hmax=.6, keep=None):
    r = np.random.default_rng(seed); m = [pbr(x, .95, bump=(5, .6, .03), var=.2) for x in c]; G = Group()
    for i in range(n):
        x, y = r.uniform(*box_[0]), r.uniform(*box_[1]); q = r.uniform(*s) * (1 if r.uniform() < .35 else .5)
        if keep and abs(x - keep[0]) < keep[1]:
            continue
        G.box((x, y, q * .3 + r.uniform(0, hmax) * (abs(x) / 3) ** 1.5), (q * r.uniform(.7, 1.8), q, q * r.uniform(.3, .9)), m[i % 3], q * .05, tuple(r.uniform(-.6, .6, 3)))
    return G.done("rubble")


def gaza_(seed=3, y0=2.0, sky=("#e8d2b0", "#8fa4b4", "#fff2d8")):
    """grey dust, broken flats, a pale sun"""
    wall(sky[0], sky[1], y=60, w=130, h=70, z=16, glow=sky[2], gx=3, gz=8, gr=13, mid=.40); plane((0, 14, 0), 60, 50, pbr("#b0a696", .95, bump=(3, .7, .04), var=.18))
    for s in (-1, 1):
        for i, y in enumerate((y0 + 1.6, y0 + 6.4, y0 + 11.6)):
            flat_((s * (3.5 + .5 * i), y, 0), 4.2, 6.2 + i, 3.0, -s * PI / 2 * .92, ("#c0b6a6", "#b4aa9c", "#c8beac")[i], seed + i + 7 * (s > 0), 0, broken=.75, dark="#2a2a30")
    flat_((-2.2, y0 + 17, 0), 5, 8, 3, .1, "#bcb4a6", seed + 20, 0, broken=.6, dark="#34343a"); flat_((3.6, y0 + 19, 0), 5, 9, 3, -.1, "#b0a89c", seed + 21, 0, broken=.7, dark="#34343a"); rubble_(150, seed, ((-3.4, 3.4), (y0 - .5, y0 + 11)), keep=(0, .75))


# ------------------------------------------------------------------------------------------------ things in the sky
class Arc:
    """a light drawn across the sky: it grows, its tail fades"""

    def __init__(self, pts, r=.02, c="#ffb45a", e=8, tail=.55, head=2.2):
        cu = bpy.data.curves.new("arc", "CURVE"); cu.dimensions = "3D"; sp = cu.splines.new("POLY"); sp.points.add(len(pts) - 1)
        for p, q in zip(sp.points, pts):
            p.co = (*q, 1)
        for i, p in enumerate(sp.points):
            p.radius = 1
        cu.bevel_depth = r; cu.bevel_resolution = 2; cu.materials.append(glow(c, e * .34)); self.o = link(bpy.data.objects.new("arc", cu)); self.o.visible_shadow = False; self.p = [Vector(q) for q in pts]; self.tail = tail; self.h = ell_(r * head, glow("#fff4d8", e * 1.8)); self.h.visible_shadow = False

    def at(self, u):
        u = min(1, max(0, u)) * (len(self.p) - 1); i = min(len(self.p) - 2, int(u)); return self.p[i].lerp(self.p[i + 1], u - i)

    def key(self, f, u):
        cu = self.o.data; a, b = min(1, max(0, u)), min(1, max(0, u - self.tail)); cu.bevel_factor_end = max(a, b + 1e-4); cu.bevel_factor_start = b; cu.keyframe_insert("bevel_factor_end", frame=f); cu.keyframe_insert("bevel_factor_start", frame=f); on = 0 < u < 1
        self.h.location = self.at(u) if on else (0, 0, -60); self.h.keyframe_insert("location", frame=f); k = 1 if 0 < u and u - self.tail < 1 else 1e-3; self.o.scale = (k,) * 3; self.o.keyframe_insert("scale", frame=f)


def parab(a, b, h, n=26):
    a, b = Vector(a), Vector(b); return [a.lerp(b, i / n) + Vector((0, 0, 4 * h * (i / n) * (1 - i / n))) for i in range(n + 1)]


class Pop:
    """far up, one of them is stopped"""

    def __init__(self, at, r=.5, c="#ffe0a0", e=2200):
        self.a = Vector(at); self.r = r; self.o = ell_(r * .45, glow(c, 14)); self.o.visible_shadow = False; self.l = light("POINT", at, (0, 0, 0), 0, c, r); self.e = e; self.pf = Puffs(6, "#8a8490", int(abs(at[0] * 7)) % 9)

    def key(self, f, a):
        k = (1 - math.exp(-(a + 1 / 24) / .03)) * math.exp(-a / .16) if a >= 0 else 0; self.o.location = self.a if k > .02 else (0, 0, -60); self.o.scale = (max(1e-3, k * 1.6),) * 3; self.o.keyframe_insert("location", frame=f); self.o.keyframe_insert("scale", frame=f); key_(self.l, "energy", self.e * k, f)
        self.pf.key(f, a - .04 if a >= 0 else -1, tuple(self.a), reach=(.5, .3, .3), size=(self.r * .5, self.r * 1.5), life=1.6, span=.05, spread=(self.r, self.r * .5, self.r), a=.35)


# ------------------------------------------------------------------------------------------------ the map
LL0, SC_, ROT_ = (35.0, 31.6), .30, math.radians(80)


def ll(lon, lat, z=0.0):
    """degrees to the table: Israel at the origin, Iran away from us"""
    x, y = (lon - LL0[0]) * math.cos(math.radians(32)) * SC_, (lat - LL0[1]) * SC_; c, s = math.cos(ROT_), math.sin(ROT_); return Vector((c * x - s * y, s * x + c * y, z))


def land(name, mat, h=.10):
    D = json.load(open(os.path.join(HERE14, "lands.json")))[name]; cu = bpy.data.curves.new(name, "CURVE"); cu.dimensions = "2D"; cu.fill_mode = "BOTH"; cu.extrude = h / 2; cu.bevel_depth = .008; cu.bevel_resolution = 1
    for ring in D:
        sp = cu.splines.new("POLY"); ring = ring[:-1] if ring[0] == ring[-1] else ring; sp.points.add(len(ring) - 1); sp.use_cyclic_u = True
        for p, (a, b) in zip(sp.points, ring):
            v = ll(a, b); p.co = (v.x, v.y, 0, 1)
    cu.materials.append(mat); o = link(bpy.data.objects.new(name, cu)); o.location.z = h / 2; return o


ACT = dict(Israel=("#3f9fe8", .16), Palestine=("#e8566a", .17), Lebanon=("#58c08a", .16), Iran=("#f0a02c", .18))


def atlas():
    """the whole region, and four places that glow"""
    world("#16233c", .8); plane((0, 6, 0), 60, 60, pbr("#0c1a30", .35, bump=(2, .1, .02), coat=.3)); g = pbr("#3a4a62", .8, bump=(5, .3, .02), var=.1); O = {}
    for n in json.load(open(os.path.join(HERE14, "lands.json"))):
        if n not in ACT:
            land(n, g, .09)
    for n, (c, h) in ACT.items():
        O[n] = land(n, pbr(c, .55, bump=(5, .2, .01), coat=.2), h)
    light("AREA", (-5, -3, 7), (0, 4, 0), 1500, "#ffe2b8", 3); light("AREA", (7, 9, 5), (1, 4, 0), 1300, "#5a9aff", 3); light("AREA", (-6, 10, 5), (0, 5, 0), 900, "#ff8a4a", 3); wall("#16305a", "#03060f", y=40, w=100, h=50, z=8, glow="#3a6ab0", gx=2, gz=3, gr=12, mid=.36)
    return O


def sign_(s, at, size=.30, c="#fff8ea", e=2.0, lean=-.62):
    return text(s, size, glow(c, e), T(*at) @ R(lean, 0, 0), .020)
