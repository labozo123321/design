"""The last free city: mud towers, domes, awnings, one great lantern. And the works where the Foreman builds."""
from robots import *
from places import ground_mat, WALL
import places


def wall(c, top, y=9.0, w=40, h=22, z=4, mid=.35, **k):
    """the same backdrop, tall enough that its upper edge is never in the picture"""
    b, h2 = z - h / 2, h * 1.9
    return places.wall(c, top, y=y, w=w, h=h2, z=b + h2 / 2, mid=mid / 1.9 * .92, **k)


MUD = ("#a8724a", "#8f5f42", "#b98556", "#7f5240")


def adobe(at, w=4.2, h=5.5, rot=0.0, tint="#a8724a", seed=0, win="#ffb25a", lit_=.45, ws=1.5):
    """thick walls with soft corners, round-headed windows, beams, an awning; its door to local -y"""
    r = np.random.default_rng(seed); G = Group(); M = T(*at) @ R(0, 0, rot); d = 3.4
    m = pbr(tint, .92, bump=(5, .5, .05), var=.20); tr, dk, bm = pbr(tone(tint, 1.35), .85, var=.1), pbr("#0e0b12", .5), wood("#4a2e1a", .8, 4)
    def bx(c, s, mat, bev=.02, e=(0, 0, 0)):
        return G.box(M @ Vector(c), s, mat, bev, (M @ R(*e)).to_euler())
    def cy(a, b, q, mat, n=20, r2=None):
        G.append(cyl(M @ Vector(a), M @ Vector(b), q, mat, n, r2=r2))
    bx((0, d / 2, h / 2), (w, d, h), m, .16); bx((0, d / 2, h + .10), (w + .10, d + .10, .24), tr, .07)
    k = r.integers(3); top = h + .2
    if k == 0:  # a dome
        q = lathe([(w * .36 * math.cos(a), w * .36 * math.sin(a) * 1.12) for a in np.linspace(0, PI / 2 - .03, 12)], pbr(("#2f7f86", "#c9973a", "#b8b0a0")[seed % 3], .45, bump=(8, .3, .02), var=.15), M @ Vector((0, d / 2, top)), 30); G.append(q)
        cy((0, d / 2, top + w * .40), (0, d / 2, top + w * .40 + .7), .04, bm, 10, .01)
    elif k == 1:  # a second, smaller floor
        w2, h2 = w * .62, 2.2; x = (w - w2) / 2 * (1 if seed % 2 else -1)
        bx((x, d / 2 + .3, top + h2 / 2), (w2, d - .6, h2), m, .14); bx((x, d / 2 + .3, top + h2 + .08), (w2 + .10, d - .5, .2), tr, .06)
        window(bx, cy, x, h + 1.3, .55, .8, r.uniform() < lit_ + .2, win, ws, tr, dk, .3)
    else:  # wind catchers
        for x in (-w * .28, w * .22):
            bx((x, d / 2, top + .8), (.7, .7, 1.6), m, .06); bx((x, d / 2 - .34, top + 1.0), (.42, .06, .9), dk, .01); bx((x, d / 2, top + 1.65), (.86, .86, .12), tr, .03)
    n = max(2, int(w / 1.5))
    for x in np.linspace(-w * .42, w * .42, n * 3):
        cy((x, .2, h - .45), (x, -.24, h - .45), .055, bm, 10)
    for fl in range(int(h // 2.1)):
        z = 1.25 + fl * 2.0
        for i in range(n):
            x = (i - (n - 1) / 2) * w / n * .92
            if fl == 0 and i == seed % n:
                bx((x, .0, .95), (1.0, .10, 1.9), tr, .03); cy((x, .05, 1.9), (x, -.05, 1.9), .50, tr, 26); bx((x, -.045, .92), (.78, .06, 1.84), wood(("#6a3a22", "#2f5a62")[seed % 2], .7, 5), .01); cy((x, .0, 1.84), (x, -.075, 1.84), .39, wood(("#6a3a22", "#2f5a62")[seed % 2], .7, 5), 26)
                if r.uniform() < .8:
                    c1 = ("#b8391e", "#2f7f86", "#d99a2a")[seed % 3]
                    for q in range(5):
                        bx((x - .64 + q * .32, -.58, 2.52), (.32, 1.25, .03), pbr(c1 if q % 2 else "#e6d8b8", .9), .006, (.34, 0, 0))
                continue
            if r.uniform() < .82:
                window(bx, cy, x, z, .62, .95, r.uniform() < lit_, win, ws, tr, dk, 0)
    return G.done("adobe")


def window(bx, cy, x, z, w, h, on, win, ws, tr, dk, y):
    m = glow(win, ws) if on else dk
    bx((x, y - .00, z - .1), (w + .18, .09, h), tr, .025); cy((x, y + .045, z + h / 2 - .1), (x, y - .045, z + h / 2 - .1), w / 2 + .09, tr, 24)
    bx((x, y - .035, z - .1), (w, .05, h - .06), m, .004); cy((x, y + .0, z + h / 2 - .13), (x, y - .06, z + h / 2 - .13), w / 2, m, 24)
    bx((x, y - .065, z - .1 + .12), (.04, .03, h + .3), tr, 0); bx((x, y - .065, z), (w, .03, .04), tr, 0)


def lantern(at=(0, 0, 0), s=1.0, on=True, c="#8f6a50", glow_="#48e0c8", ws=2.6):
    """the tower the whole city can see: a great lamp on tall shoulders. returns the empty it hangs on"""
    e = link(bpy.data.objects.new("tower", None)); m, tr = pbr(c, .9, bump=(4, .5, .05), var=.2), pbr(tone(c, 1.4), .8)
    P = [lathe([(1.9, 0), (1.75, .4), (1.25, 5.0), (1.15, 9.0), (1.5, 9.4), (1.55, 9.8), (0, 9.8)], m, seg=12), lathe([(1.0, 9.8), (1.05, 9.9), (1.05, 11.9), (0, 11.9)], glow(glow_, ws) if on else pbr("#14181c", .3), seg=12), lathe([(1.5, 11.9), (1.45, 12.1), (1.1, 12.8), (.5, 13.4), (.1, 13.7), (.04, 14.8)], tr, seg=12)]
    for k in range(6):
        a = k * PI / 3 + .26; P.append(cube((1.16 * math.cos(a), 1.16 * math.sin(a), 10.85), (.20, .20, 2.1), tr, .02, (0, 0, a)))
    for k in range(5):
        P.append(cube((0, -1.64 + k * .10, 1.6 + k * 1.55), (.42, .3, .85), glow("#ffb25a", 1.4) if k % 2 == 0 else pbr("#0e0b12", .5), .02))
    for z in (3.2, 6.4):
        P.append(lathe([(1.45, z), (1.58, z + .05), (1.58, z + .22), (1.40, z + .27)], tr, seg=12))
    o = join(P, "lantern"); o.parent = e; e.location = at; e.scale = (s,) * 3
    return e


def sand(c="#8a6444", c2="#b98a58", y0=-6, y1=50, w=70, rip=1.0, seed=2):
    g = N("sand"); p = g.coord("Object"); n = g.noise(.7, 4)
    w_ = g.math("SINE", g.math("ADD", g.math("MULTIPLY", g.n("ShaderNodeSeparateXYZ", Vector=p).outputs[1], 15.0), g.math("MULTIPLY", n, 22.0)))
    g.pbr(Base_Color=g.ramp(n, [(.35, c), (.65, c2)]), Roughness=.95, Normal=g.bump(g.math("ADD", g.math("MULTIPLY", w_, .35 * rip), g.math("MULTIPLY", g.noise(60, 3), .25)), .5, .04))
    return plane((0, (y0 + y1) / 2, 0), w, y1 - y0, g.m, name="sand")


def lane(seed=0, W=6.0, y0=.6, n=3, lit_=.45, ground="#7a5a42", tower=True, tint=MUD, on=True, rough=.55, win="#ffb25a", ws=1.5, tx=.6):
    """a street running away from us to the great lantern"""
    r = np.random.default_rng(seed)
    for s in (-1, 1):
        y = y0
        for i in range(n):
            w = r.uniform(3.8, 5.0)
            adobe((s * W / 2, y + w / 2, 0), w - .1, r.uniform(4.6, 7.2), -s * PI / 2, tint[(i + (s > 0) + seed) % 4], seed * 10 + i + 5 * (s > 0), win, lit_, ws); y += w + .1
    yy = y0 + n * 4.6 + 3
    for k, x in enumerate((-4.8, 4.9)):
        adobe((x, yy, 0), 4.6, 5.4 + k, 0, tint[k], seed + 40 + k, win, lit_, ws)
    cobbles(ground, rough, 0, W + 1)
    return lantern((tx, yy + 7, 0), 1.0, on) if tower else None


def sky(c="#141a4a", top="#03040c", glow_="#ff7a2a", gz=5, gr=11, gx=.5):
    return wall(c, top, y=46, w=100, h=54, z=13, glow=glow_, gx=gx, gz=gz, gr=gr, mid=.34)


def key3(key="#ffd9b0", ke=620, rim="#ff6a20", re=1000, rim2="#38c8d8", re2=700, amb="#141226", a=.85, y=1.2, z=1.1, d=1.0):
    """a warm key, one hot rim, one cold rim: everybody reads against the dark"""
    world(amb, a)
    light("AREA", (-2.4 * d, y - 3.6 * d, 3.6 * d), (0, y, z), ke * d * d, key, 1.5 * d)
    light("AREA", (3.4 * d, y + 3.0 * d, 3.4 * d), (0, y, z), re * d * d, rim, 1.3 * d)
    light("AREA", (-3.4 * d, y + 3.0 * d, 3.0 * d), (0, y, z), re2 * d * d, rim2, 1.3 * d)


class Walker:
    """a furnace on four crane legs, higher than the roofs. feet come down on the beat"""

    def __init__(self, s=1.0, seed=0):
        m, d, br = iron("#4a4648", .45), iron("#232326", .3), pbr("#a8763a", .35, 1.0, var=.2); self.s = s
        P = [lathe([(0, -.9), (.55, -.85), (1.05, -.35), (1.15, .25), (.85, .75), (.4, .95), (0, .95)], m, seg=36), lathe([(1.14, -.10), (1.24, -.06), (1.24, .16), (1.16, .20)], br, seg=36), cyl((0, -.95, .0), (0, -1.34, -.05), .46, d, 36), cyl((0, -1.30, -.045), (0, -1.40, -.06), .54, br, 36)]
        for x in (-.4, .4):
            P += [cyl((x, .4, .6), (x * 1.15, .6, 1.7), .16, d, 20), cyl((x * 1.15, .6, 1.7), (x * 1.16, .61, 1.8), .20, br, 20)]
        for k in range(5):
            P.append(cube((-.5 + k * .25, -.98 + .06 * abs(k - 2), -.52), (.09, .10, .30), fire_mat(1.7), .01))
        rivets(P, ring(24, 1.12, .32), d, .03)
        self.b = join(P, "pod"); self.eye = join([cyl((0, -1.35, -.05), (0, -1.415, -.062), .40, glow("#ff3a18", 2.4), 36), cyl((0, -1.40, -.06), (0, -1.43, -.065), .16, glow("#ffe0a0", 3.0), 24)], "eye")
        self.L = []; base = None
        for k in range(4):
            if base is None:
                a = join([ell_(.24, br), cyl((0, 0, 0), (0, 0, -2.9), .13, m, 18, r2=.10), cyl((0, .22, -.3), (0, .16, -2.4), .05, br, 12), cube((0, 0, -1.4), (.30, .34, .5), d, .04)], "lega")
                b = join([ell_(.19, br), lathe([(.10, 0), (.17, -.5), (.13, -2.6), (.09, -3.2)], m, seg=18)], "legb")
                c = join([lathe([(0, .30), (.12, .30), (.20, .12), (.44, .0), (.46, -.06), (0, -.06)], d, seg=24)] + [cube((.42 * math.cos(a_), .42 * math.sin(a_), -.02), (.34, .12, .10), br, .02, (0, 0, a_)) for a_ in (0, PI * 2 / 3, PI * 4 / 3)], "foot"); base = (a, b, c); self.L.append(base)
            else:
                self.L.append(tuple(dup(q) for q in base))
        self.l = light("SPOT", (0, 0, -60), (0, -1, -60), 0, "#ff5a28", .2, angle=.8, blend=.6)

    def key(self, f, at=(0, 0, 0), face=0.0, z=4.2, feet=None, tilt=(0, 0, 0), fire=1.0, fall=0.0):
        s = self.s; M = T(at[0], at[1], at[2] + z * s) @ R(0, 0, face) @ R(*tilt) @ Matrix.Scale(s, 4)
        put(self.b, M, f); put(self.eye, M, f)
        for k, (a, b, c) in enumerate(self.L):
            sx, sy = (-1, 1)[k % 2], (-1, 1)[k // 2]
            hj = M @ Vector((sx * .95, sy * .55, .0)); ft = Vector(feet[k]) if feet else Vector(at) + (R(0, 0, face) @ Vector((sx * 2.0 * s, sy * 1.7 * s, .08)))
            pw = R(0, 0, face).to_3x3() @ Vector((sx * 1.2, sy * .7, 1.0))
            kn, an = B.ik(hj, ft + Vector((0, 0, .3 * s)), 2.9 * s, 3.2 * s, pw); S4 = Matrix.Scale(s, 4)
            put(a, B.frame_m(hj, kn - hj, pw) @ S4, f); put(b, B.frame_m(kn, an - kn, pw) @ S4, f); put(c, T(an.x, an.y, an.z - .24 * s) @ S4, f)
        for o in (self.b, self.eye, *[q for l_ in self.L for q in l_]):
            o.keyframe_insert("scale", frame=f)
        p = M @ Vector((0, -1.5, -.06)); self.l.location = p; look(self.l, M @ Vector((0, -6, -3.5))); self.l.data.energy = 1500 * s * s * fire
        self.l.keyframe_insert("location", frame=f); self.l.keyframe_insert("rotation_quaternion", frame=f); self.l.data.keyframe_insert("energy", frame=f)
        return M


class Zip:
    """how he moves: on every beat he is suddenly somewhere else, and the ground between is on fire"""

    def __init__(self, n=9, seed=0, w=1.0, light_=True):
        r = np.random.default_rng(seed + 5)
        try:
            Blast.base[0].name
        except Exception:
            Blast.base = lumps()
        self.st = [cyl((0, 0, 0), (0, 0, 1), .5, glow(c, k), 10, r2=.12) for c, k in (("#ffe08a", 2.2), ("#ff9a1c", 1.8), ("#ff5a0a", 1.5), ("#ff9a1c", 1.8), ("#ff5a0a", 1.5), ("#ffc04a", 2.0))]
        for o in self.st:
            o.visible_shadow = False
        self.of = [(0, .0, .9), (.13, .05, 1.2), (-.14, 0, .62), (.05, -.03, .38), (-.08, .04, 1.42), (.10, .02, .16)]
        self.L = [(dup(Blast.base[i % 4]), r.uniform(size=5)) for i in range(n)]; self.pf = Puffs(8, "#b08a5c", seed + 3); self.w = w
        self.l = light("POINT", (0, 0, -60), (0, 0, 0), 0, "#ff8a30", .3) if light_ else None

    def key(self, f, P, j=None, z0=0.0, fat=1.0, burn=1.0):
        """P: where he is on each beat. returns (where he is now, unit direction)"""
        j = NOW["j"] if j is None else j; a = Vector(P[max(0, min(j, len(P) - 1))]); b = Vector(P[min(j + 1, len(P) - 1)]); s = NOW["s"]
        e = min(1.0, 1 - math.exp(-(s + 1 / 24) / .040)); p = a.lerp(b, e); d = b - a; L = d.length; u = d.normalized() if L > .05 else Vector((0, -1, 0))
        k = math.exp(-s / .10) if L > .05 else 0
        Q = u.to_track_quat("Z", "Y").to_matrix().to_4x4()
        side = Vector((0, 0, 1)).cross(u).normalized() if abs(u.z) < .95 else Vector((1, 0, 0))
        tail = a.lerp(b, max(0.0, 1 - math.exp(-max(0, s - .03) / .09)))
        for (x, y, z), o, q in zip(self.of, self.st, (1.0, .7, .6, .5, .45, .4)):
            A0 = tail + side * x + Vector((0, 0, z + z0)); B0 = p + side * x + Vector((0, 0, z + z0)) - u * .12; l_ = (B0 - A0).length
            on = k > .03 and l_ > .05
            put(o, Matrix.Translation(B0) @ Q @ Matrix.Rotation(PI, 4, "X") @ Matrix.Diagonal((.055 * q * k * self.w * fat, .055 * q * k * self.w * fat, l_, 1)) if on else T(0, 0, -70) @ Matrix.Scale(1e-4, 4), f); o.keyframe_insert("scale", frame=f)
        for i, (o, v) in enumerate(self.L):
            q = (i + v[0]) / len(self.L); t_ = s - .05 * q; on = L > .05 and t_ > 0
            c = a.lerp(b, q * .96) + side * (v[1] - .5) * .5; h = math.exp(-max(0, t_) / .22)
            g = (.13 + .20 * v[2]) * self.w * burn * (1 - math.exp(-t_ / .03)) * (.25 + .75 * math.exp(-t_ / .28)) if on else 1e-4
            o.location = c + Vector((0, 0, z0 * 0 + .10 + .5 * max(0, t_))) if on else (0, 0, -70); o.scale = (g, g, g * 1.35); o.color = (.25 + .72 * h,) * 3 + (1,); o.rotation_euler = (v[3] * 6, v[4] * 6, 3 * t_)
            for ch in ("location", "scale", "color", "rotation_euler"):
                o.keyframe_insert(ch, frame=f)
        self.pf.key(f, s if L > .05 else -1, a.lerp(b, .5) + Vector((0, 0, .15)), reach=(1.0, 1.0, .6), size=(.25, .6), life=.9, span=.1, spread=(abs(d.x) * .5 + .2, abs(d.y) * .5 + .2, .1), a=.32)
        if self.l:
            self.l.location = p + Vector((0, -.2, .3)) - u * .5; self.l.data.energy = 260 * k * burn; self.l.keyframe_insert("location", frame=f); self.l.data.keyframe_insert("energy", frame=f)
        return p, u


def wreck(n, box_, seed=0, s=1.1, mats=None):
    """parts of them all over the ground"""
    r = np.random.default_rng(seed); b = bot()
    keys = [k for k in b.P if k not in ("slit",)]
    for o in b.P.values():
        o.location = (0, 0, -90)
    for i in range(n):
        o = dup(b.P[keys[int(r.integers(len(keys)))]]); x, y = r.uniform(box_[0], box_[1]), r.uniform(box_[2], box_[3])
        o.rotation_mode = "XYZ"; o.location = (x, y, .10 + .05 * r.uniform()); o.rotation_euler = tuple(r.uniform(-1.6, 1.6, 2)) + (r.uniform(0, 6),); o.scale = (s,) * 3
