"""Tanks and trucks, and men who get knocked off their feet."""
from gear import *
from anim import walk


def tank_mat(c, v=.25):
    return pbr(c, .60, .12, bump=(22, .20, .006), var=v)


def hull_f(p):
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    lo = box(np.stack([x, y, z], -1), (0, 0, .62), (.80, 1.95, .30), .05)
    up = box(np.stack([x, y, z], -1), (0, .12, .98), (1.13, 1.86, .19), .05)
    d = smin(lo, up, .03)
    d = smax(d, (-(y + 1.42) * .80 + (z - .86) * .60) - .0, .05)  # the sloping front
    d = smax(d, (-(y + 1.72) * .75 - (z - .62) * .66) - .10, .05)
    d = smax(d, ((y - 1.86) * .9 + (z - .9) * .42), .05)
    fe = box(np.stack([x, y, z], -1), (.97, -.02, .845), (.20, 2.10, .022), .012)
    return np.minimum(d, fe) + .006 * fbm(p, 2.2, 2, 3)


def turret_f(p):
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    q = np.stack([x, y, z], -1)
    d = smin(ell(p, (0, -.02, .20), (.78, .92, .40)), box(q, (0, .42, .24), (.50, .46, .17), .08), .16)
    d = smax(d, -z - .02, .03)
    d = smax(d, z - .47, .07)
    d = smin(d, box(q, (0, -.86, .22), (.36, .14, .19), .09), .06)
    d = smin(d, smax(np.hypot(p[:, 0] - .26, y - .20) - .27, np.abs(z - .47) - .085, .02), .03)
    return d + .006 * fbm(p, 2.6, 2, 7)


def ring_path(u, R=.37, L=1.50):
    """a point and heading on the track's loop, u in metres"""
    P = 4 * L + 2 * PI * R; u = u % P
    if u < 2 * L:
        return L - u - L + L * 0 + 0 * u if False else (L - u), 0.0, 0.0
    u -= 2 * L
    if u < PI * R:
        a = u / R; return -L - R * math.sin(a), R - R * math.cos(a), a
    u -= PI * R
    if u < 2 * L:
        return -L + u, 2 * R, PI
    a = (u - 2 * L) / R
    return L + R * math.sin(a), R + R * math.cos(a), PI + a


class Tank:
    """front toward -y, tracks on the ground at the origin; everything keyed: place, turret, gun, tracks"""

    def __init__(self, c="#5c5a34", ger=False, hatch=True, lamps=True, load=True, seed=0):
        m, b, dk = tank_mat(c), GUNMETAL(), pbr("#17150f", .75, .3, bump=(30, .3, .004), var=.3)
        E = lambda n, p=None: (lambda o: (setattr(o, "parent", p), o)[1])(link(bpy.data.objects.new(n, None)))
        self.e, self.seed = E("tank"), seed
        v, t, _ = mesh("hull3", hull_f, (-1.22, -2.2, .28), (1.22, 2.1, 1.24), .022); H = meshobj("hull", v, t, m); H.parent = self.e
        self.t = E("turret", self.e); self.g = E("gun", self.t)
        v, t, _ = mesh("turret3", turret_f, (-.9, -1.08, -.06), (.9, 1.0, .62), .018); o = meshobj("tur", v, t, m); o.parent = self.t
        s = 1.18 if ger else 1.0
        L = -2.25 * s
        G = [lathe([(0, .0), (.105, .0), (.100, .5), (.075, .55), (.066, -L - .30), (.092, -L - .28), (.100, -L - .02), (.090, -L), (.052, -L), (.048, -L - .3)], m, seg=36), cyl((0, 0, .02), (0, -.22, .02), .17, m, 30)]
        G[0].rotation_euler = (PI / 2, 0, 0)
        for o in G:
            o.parent = self.g
        self.L = L
        P = [cyl((.26, .20, .54), (.26, .20, .575), .25, b, 36), cyl((-.32, .30, .44), (-.32, .30, .50), .16, m, 24), cyl((-.30, -.55, .42), (-.30, -.55, .50), .035, b, 12)]
        if not hatch:
            P.append(cyl((.26, .20, .57), (.26, .20, .60), .22, m, 30))
        else:
            for s_ in (-1, 1):
                P.append(cube((.26 + s_ * .30, .22, .68), (.03, .40, .24), m, .01, (0, s_ * .35, 0)))
        P += [cyl((-.42, .62, .40), (-.55, .80, 1.55), .008, b, 8, r2=.004)]
        for k in range(8):
            a = -1.2 + k * .34
            P.append(cyl((.80 * math.sin(a) * .97, -.90 * math.cos(a) * .92, .24), (.84 * math.sin(a), -.95 * math.cos(a), .24), .016, b, 10))
        for o in P:
            o.parent = self.t
        Q = []
        for k in range(15):
            for s_ in (-1, 1):
                Q.append(cyl((s_ * 1.125, -1.35 + k * .22, 1.06), (s_ * 1.142, -1.35 + k * .22, 1.06), .014, b, 8))
        for s_ in (-1, 1):  # lamps, hooks, spare links, bags and a bedroll
            Q += [cyl((s_ * .74, -1.60, 1.00), (s_ * .74, -1.74, 1.00), .088, b, 24), cyl((s_ * .74, -1.735, 1.00), (s_ * .74, -1.748, 1.00), .074, glow("#ffe6a8", 9 if lamps else .3), 24), lathe([(.05, -.015), (.075, 0), (.05, .015), (.03, 0), (.05, -.015)], b, (s_ * .45, -1.98, .62), 16, (0, PI / 2, 0))]
        for k in range(5):
            Q.append(cube((-.36 + k * .18, -1.70, .99 - .0), (.165, .05, .13), dk, .012, (-.92, 0, 0)))
        Q.append(cyl((-.26, -1.63, 1.02), (-.26, -1.98, 1.00), .022, b, 12))
        if load:
            Q += [cyl((-1.0, .6, 1.27), (-1.0, 1.5, 1.27), .12, linen("#6a6244", dirt=.5), 20), cube((1.0, 1.0, 1.29), (.24, .5, .22), wood("#6a4a2a", .5, 5), .012), cube((0, 1.55, 1.27), (.9, .36, .20), pbr("#5a5438", .9, bump=(8, .4, .02)), .08)]
        for o in Q:
            o.parent = self.e
        self.W, self.K = [], []
        disc = None
        for s_ in (-1, 1):
            for k, (y, r, z) in enumerate([(-1.50, .30, .37), (1.50, .30, .37)] + [(-1.02 + .51 * i, .235, .27) for i in range(5)]):
                w = E("w", self.e); w.location = (s_ * .96, y, z)
                o = lathe([(0, -.13), (r * .55, -.13), (r * .62, -.09), (r * .92, -.09), (r, -.12), (r, .12), (r * .92, .09), (r * .62, .09), (r * .55, .13), (0, .13)], m if k > 1 else b, seg=34, rot=(0, PI / 2, 0)); o.parent = w
                for i in range(6):
                    a = i * PI / 3
                    q = cyl((s_ * .10, .74 * r * math.cos(a), .74 * r * math.sin(a)), (s_ * .118, .74 * r * math.cos(a), .74 * r * math.sin(a)), r * .085, dk, 10); q.parent = w
                self.W.append((w, r))
            n = 47; self.n = n; self.P = 4 * 1.50 + 2 * PI * .37
            for i in range(n):
                k = link(bpy.data.objects.new("lk", None)); k.parent = self.e
                if disc is None:
                    a, b_ = cube((0, 0, 0), (.36, self.P / n * .90, .055), dk, .010), cube((0, 0, -.035), (.33, .045, .05), dk, .008); disc = (a, b_)
                    A_ = disc
                else:
                    A_ = tuple(dup(q) for q in disc)
                for q in A_:
                    q.parent = k
                self.K.append((k, s_ * .97, i))
        self.fire = Blast((0, 0, -20), .62, 10, seed=seed + 61, e=900, rocks=0, sparks=16, up=.5, life=.75, smoke=False)
        self.sm = Puffs(8, "#8a7c70", seed + 2); self.dust = Puffs(9, "#7a6450", seed + 5)

    def key(self, f, M, run=0.0, yaw=0.0, lift=-.06, shot=99, rock=0.0, tur=None, dusty=0.0, now=0.0):
        """M: where it stands. run: metres driven. shot: seconds since it last fired. rock: nose up"""
        k = math.exp(-shot / .16) if shot >= 0 else 0
        B_ = M @ T(0, 1.4, 0) @ R(-rock - .05 * k, 0, 0) @ T(0, -1.4, 0)
        put(self.e, B_, f)
        Tt = tur if tur is not None else T(0, -.10, 1.16) @ R(0, 0, yaw)
        put(self.t, Tt, f)
        put(self.g, T(0, -.88 + .38 * k, .23) @ R(lift, 0, 0), f)
        for w, r in self.W:
            put(w, T(*w.location) @ R(run / r, 0, 0), f)
        for o, x, i in self.K:
            y, z, a = ring_path((i + 0.0) * self.P / self.n + run)
            put(o, T(x, y, z + .03) @ R(-a, 0, 0), f)
        Z = B_ @ Tt @ T(0, -.88, .23) @ R(lift, 0, 0)
        p = (Z @ T(0, self.L - .25, 0)).translation
        self.fire.c = p.copy(); self.fire.key(f, shot if shot < 5 else -1)
        self.sm.key(f, shot if 0 <= shot < 5 else -1, p, reach=(.7, .7, .5), size=(.30, .62), life=1.2, span=.08, spread=(.12, .12, .1), a=.55)
        self.dust.key(f, now if dusty else -1, (B_ @ T(0, 1.6, .1)).translation, reach=(1.5, .8, .5), size=(.4, .9), life=3.2, spread=(1.0, .4, .1), a=.45 * dusty)
        return p


def canvas_f(p):
    x, y, z = np.abs(p[:, 0]), p[:, 1], p[:, 2]
    a = np.hypot(p[:, 0] / 1.0, (z - 1.55) * 1.25) - .86
    d = np.where(z > 1.55, a, x - .86)
    sag = .018 * np.cos(y * 2 * PI / .62)
    sh = np.abs(d + .012 + sag) - .016
    return smax(smax(sh, np.abs(y - .75) - 1.42, .02), .98 - z, .02) + .004 * fbm(p, 5, 2, 9)


class Truck:
    """front toward -y"""

    def __init__(self, c="#454c40", cloth="#6a6248", seed=0):
        m, b, dk = tank_mat(c), GUNMETAL(), pbr("#14120f", .8)
        self.e = link(bpy.data.objects.new("truck", None)); P = []
        v, t, _ = mesh("canvas2", canvas_f, (-.95, -.75, .94), (.95, 2.25, 2.32), .016); P.append(meshobj("canvas", v, t, pbr(cloth, .92, bump=(9, .35, .015), var=.25)))
        P += [cube((0, .75, .92), (1.80, 2.95, .12), wood("#4a3a24", .8, 5), .015), cube((0, 2.23, 1.12), (1.76, .07, .44), wood("#5a4a2c", .8, 5), .012), cube((0, -1.10, 1.20), (1.55, .75, 1.15), m, .10), cube((0, -1.85, .98), (1.05, .95, .55), m, .09), cube((0, -2.33, .95), (.80, .05, .48), b, .01), cube((0, -2.42, .58), (1.7, .10, .14), b, .02), cube((0, .2, .72), (.5, 4.6, .16), b, .02), cube((0, -1.49, 1.52), (1.2, .02, .36), pbr("#20262c", .08, coat=1), .004)]
        for s in (-1, 1):
            P += [cyl((s * .62, -2.30, 1.02), (s * .62, -2.42, 1.02), .10, b, 24), cyl((s * .62, -2.415, 1.02), (s * .62, -2.43, 1.02), .085, glow("#ffe6a8", 8), 24), cube((s * .62, 2.30, .80), (.14, .03, .10), glow("#ff2a14", 5), .008), cube((s * .74, -1.85, .92), (.36, 1.1, .05), m, .02)]
        self.W = []
        for x, y in ((-.78, -1.85), (.78, -1.85), (-.78, .9), (.78, .9), (-.78, 1.8), (.78, 1.8)):
            w = link(bpy.data.objects.new("w", None)); w.location = (x, y, .44); w.parent = self.e; self.W.append(w)
            o = lathe([(0, -.05), (.20, -.05), (.24, -.12), (.40, -.13), (.44, -.09), (.44, .09), (.40, .13), (.24, .12), (.20, .05), (0, .05)], dk, seg=36, rot=(0, PI / 2, 0)); o.parent = w
            o = lathe([(0, -.10), (.10, -.10), (.20, -.055), (.20, .055), (.10, .10), (0, .10)], m, seg=24, rot=(0, PI / 2, 0)); o.parent = w
        for o in P:
            o.parent = self.e

    def key(self, f, M, run=0.0):
        put(self.e, M, f)
        for w in self.W:
            put(w, T(*w.location) @ R(run / .44, 0, 0), f)


# ------------------------------------------------------------------------------------------- people in motion
def leap(s, later=()):
    """time for a thrown body: it goes on the hit, hangs, and goes again on every beat after it"""
    if s < 0:
        return -1.0
    a = .30 * (1 - math.exp(-(s + .02) / .06)) + .42 * s
    for q in later:
        if q >= 0:
            a += .13 * (1 - math.exp(-(q + .02) / .06))
    return a


def beats_after(b):
    return [since(k) for k in range(4) if k > b + .01]


def hitat(b):
    """seconds since beat b (halves allowed) of the shot"""
    j = math.floor(b)
    return since(j) - (b - j) * BEAT


def fling(P, f, b, at, v=(0, 1, 2), turn=(-PI / 2, 0, 0), face=0.0, alive=None, g=8.5, lie=.17, i=0, mid=.95, k=1.0):
    """he stands (alive) until beat b, then he is thrown: v is his speed, turn is how far he goes round before he lies still"""
    a = leap(hitat(b), beats_after(b))
    P.tumble = False
    if a < 0:
        P.key(f, **{**dict(at=at, face=face), **(alive or {})})
        return a
    P.tumble = True
    a *= k
    x, y, z = Vector(at) + Vector((v[0] * a, v[1] * a, 0))
    e = 1 - math.exp(-a / .22)
    rot = R(turn[0] * e, turn[1] * e, turn[2] * e) @ Matrix.Rotation(face, 4, "Z")
    up = abs((rot @ Vector((0, 0, 1, 0))).z)
    h0 = at[2] + mid + v[2] * a - .5 * g * a * a; fl = lie + (mid - lie) * up
    down = h0 < fl + .02 and a > .15
    M = Matrix.Translation((x, y, max(h0, fl))) @ rot @ T(0, 0, -mid)
    q = 1 - math.exp(-a / .07); w = math.sin(9 * a + i) * (0 if down else 1)
    fl_ = dict(handR=("c", -.42 * q - .16, -.10 - .22 * q + .08 * w, 1.10 + .42 * q + .06 * w), handL=("c", .42 * q + .16, -.06 - .16 * q - .08 * w, 1.10 + .30 * q - .06 * w), footR=(-.12 - .10 * q, -.10 - .28 * q, .10 + .26 * q), footL=(.12 + .08 * q, .04 + .16 * q, .09 + .10 * q), fpR=-.4 * q, fpL=.5 * q)
    fx = dict(SHOCK_, open=.9) if not down else dict(open=.25, blink=1.0, frown=.4, worry=.5)
    b0, P.beat = P.beat, 0.0
    P.key(f, base=M, bend=(-.25 * q, .10 * w, 0), headr=(-.35 * q + (.2 if down else 0), .15 * w, .10 * w), hip=(0, 0, 0), **fl_, **fx)
    P.beat = b0
    return a


SHOCK_ = dict(open=.8, worry=1.0, brow=(.8, .8), wide=.8)


def runner(P, f, g, at, face=0.0, sp=2.4, cad=.80, ph=0.0, arms="up", **k):
    """running for his life"""
    w = walk(g, sp, cad, ph, 1.5)
    if arms == "up":
        s = w["swing"]; h = dict(handR=("c", -.36, -.12 - .10 * s, 1.62 + .10 * s), handL=("c", .36, -.12 + .10 * s, 1.62 - .10 * s), poleR=(-1, .4, -.4), poleL=(1, .4, -.4))
    else:
        s = w["swing"]; h = dict(handR=("c", -.24, -.16 - .12 * s, 1.16 + .10 * s), handL=("c", .24, -.16 + .12 * s, 1.16 - .10 * s))
    q = {**h, **dict(hip=w["hip"], hipr=(.16, 0, w["hipr"][2]), bend=(.10, 0, w["bend"][2]), footR=w["footR"], footL=w["footL"], fpR=w["fpR"], fpL=w["fpL"], headr=(-.16, 0, 0)), **k}
    P.key(f, at=(at[0], at[1], at[2] + .06 * abs(math.sin(2 * PI * g / cad))), face=face, **q)
