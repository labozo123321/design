"""Where it happens: open sea, a ship's deck, the pirates' beach, a governor's hall, a hill, and the dark stage of Rome. One colour rules each."""
import math, os, sys
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../bell"))
from kit import *
import kit
from sdf import box, cap, ell, fbm, length, mesh, noise, polycap, smax, smin, sphere
import folk, face
from folk import bronze, gold, leather, linen, steel

WALL = .62
HERE = os.path.dirname(os.path.abspath(__file__))


def wall(color="#0b1a3a", top="#02040a", y=9.0, w=40, h=22, z=4, mid=.35, glow=None, gx=0.0, gz=1.6, gr=3.0, s=1.0):
    """a backdrop that is only colour: dark at the top where the words go, a soft bloom behind the actors"""
    g = N("wall")
    u = g.n("ShaderNodeSeparateXYZ", Vector=g.coord("Object"))
    col = g.ramp(g.math("ADD", g.math("DIVIDE", u.outputs[1], h), .5), [(0.0, color), (mid, color), (min(.95, mid + .30), top)])
    if glow:
        dx = g.math("SUBTRACT", u.outputs[0], gx)
        dz = g.math("SUBTRACT", u.outputs[1], gz - z)
        r2 = g.math("ADD", g.math("MULTIPLY", dx, dx), g.math("MULTIPLY", dz, dz))
        k = g.math("EXPONENT", g.math("MULTIPLY", r2, -1 / gr ** 2))
        col = g.mix(k, col, glow)
    e = g.n("ShaderNodeEmission", Color=col, Strength=s * WALL)
    g.t.links.new(e.outputs[0], g.out.inputs[0])
    g.m.cycles.emission_sampling = "NONE"
    o = plane((0, y, z), w, h, g.m, (PI / 2, 0, 0), "wall")
    o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
    return o


def cone(c, r0, r1, L, color="#ffd9a0", s=.5, power=2.2):
    """a shaft of light you can see: brighter in the middle, gone at the edges. c: the lamp; it shines down"""
    g = N("cone")
    lw = g.n("ShaderNodeLayerWeight", Blend=.5).outputs["Facing"]
    u = g.n("ShaderNodeSeparateXYZ", Vector=g.coord("Object"))
    a = g.math("POWER", g.math("SUBTRACT", 1.0, lw, clamp=True), power)
    a = g.math("MULTIPLY", a, g.math("SUBTRACT", 1.0, g.math("DIVIDE", u.outputs[2], L), clamp=True))
    e = g.n("ShaderNodeEmission", Color=color, Strength=s)
    m = g.n("ShaderNodeMixShader")
    g.set(m, "0", g.math("MULTIPLY", a, .5))
    g.t.links.new(g.n("ShaderNodeBsdfTransparent").outputs[0], m.inputs[1])
    g.t.links.new(e.outputs[0], m.inputs[2])
    g.t.links.new(m.outputs[0], g.out.inputs[0])
    g.m.cycles.emission_sampling = "NONE"
    seg = 384
    V = [((r0 if i == 0 else r1) * math.cos(2 * PI * k / seg), (r0 if i == 0 else r1) * math.sin(2 * PI * k / seg), i * L) for i in (0, 1) for k in range(seg)]
    o = meshobj("cone", A(V), A([(k, (k + 1) % seg, seg + (k + 1) % seg, seg + k) for k in range(seg)]), g.m)
    o.location, o.rotation_euler = c, (PI, 0, 0)
    o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
    return o


# ------------------------------------------------------------------------------------------------- water
def water_mat(deep="#06222e", crest="#4fb3b0", foam="#d5f0ee", foam_at=.55):
    g = N("water")
    p = g.coord("Object")
    n = g.noise(1.0, 3, vec=g.mapv(p, (1.1, 2.6, 1.0)))
    n2 = g.noise(1.0, 3, vec=g.mapv(p, (5, 11, 1.0)))
    h = g.math("ADD", g.math("MULTIPLY", g.attr("h"), .75), g.math("MULTIPLY", g.math("SUBTRACT", n, .5), .55))
    col = g.ramp(h, [(.10, deep), (.75, crest)])
    f = g.math("MULTIPLY", g.math("SUBTRACT", g.math("ADD", h, g.math("MULTIPLY", n2, .55)), foam_at + .28), 5.0, clamp=True)
    col = g.mix(f, col, foam)
    g.pbr(Base_Color=col, Roughness=g.math("ADD", .16, g.math("MULTIPLY", f, .5)), Specular_IOR_Level=.6, Normal=g.bump(g.math("ADD", n2, g.math("MULTIPLY", n, 1.5)), .7, .10))
    return g.m


class Sea:
    """rolling water: six shape keys, a sine and a cosine for each of three swells"""

    def __init__(self, w=60, d=60, y0=0.0, z=0.0, amp=.25, n=190, mat=None, chop=1.0, seed=2, big=1.0):
        r = np.random.default_rng(seed)
        u, v = np.meshgrid(np.linspace(-.5, .5, n), np.linspace(0, 1, n) ** 1.7, indexing="ij")
        x, y = (u * w * (.35 + .65 * v)).ravel(), (y0 + v * d).ravel()
        W = []
        for om, lam, a in ((1.1, 9.0 * big, 1.0), (1.9, 4.0 * big, .45), (3.1, 1.7 * big, .16 * chop)):
            L = [(lam * r.uniform(.8, 1.3), r.uniform(-.9, .9) - PI / 2, a * r.uniform(.6, 1.0), r.uniform(0, 6)) for _ in range(4)]
            W.append((om, L))
        s_, c_, h = [], [], np.zeros(len(x))
        for om, L in W:
            S, C = np.zeros((len(x), 3)), np.zeros((len(x), 3))
            for lam, th, a, ph in L:
                k = 2 * PI / lam
                q = k * (x * math.cos(th) + y * math.sin(th)) + ph
                sh = .55 * a * amp  # crests pulled together
                S += np.stack([-math.cos(th) * sh * np.cos(q) * 0 + math.cos(th) * sh * np.sin(q) * 0, 0 * q, a * amp * np.sin(q)], -1) + np.stack([math.cos(th) * sh * np.cos(q), math.sin(th) * sh * np.cos(q), 0 * q], -1)
                C += np.stack([0 * q, 0 * q, -a * amp * np.cos(q)], -1) + np.stack([math.cos(th) * sh * np.sin(q), math.sin(th) * sh * np.sin(q), 0 * q], -1)
                h += a * np.sin(q)
            s_.append(S); c_.append(C)
        P = np.stack([x, y, np.full(len(x), z)], -1)
        i = (np.arange(n - 1)[:, None] * n + np.arange(n - 1)[None]).ravel()
        o = self.o = meshobj("sea", P, np.stack([i, i + n, i + n + 1, i + 1], -1), mat or water_mat(), dict(h=np.clip(.45 + h * .22, 0, 1)))
        o.shape_key_add(name="Basis")
        for j in range(3):
            for nm, D in (("s", s_[j]), ("c", c_[j])):
                sk = o.shape_key_add(name=f"{nm}{j}")
                sk.slider_min = -1.0
                sk.data.foreach_set("co", (P + D).astype(np.float32).ravel())
        self.om = [w_[0] for w_ in W]
        self.KB = o.data.shape_keys.key_blocks

    def key(self, f, t, sp=1.0):
        for j, om in enumerate(self.om):
            for nm, v in (("s", math.cos(om * t * sp)), ("c", math.sin(om * t * sp))):
                self.KB[f"{nm}{j}"].value = v
                self.KB[f"{nm}{j}"].keyframe_insert("value", frame=f)


# ------------------------------------------------------------------------------------------------- the ship
def planks(w, d, z=0.0, y0=0.0, c="#6b4428", pw=.24, gap=.012, along="y"):
    m = [wood(x, .55, 3.0) for x in (c, tuple(A(srgb(c)) * .8), tuple(A(srgb(c)) * 1.2))]
    r = np.random.default_rng(1)
    n = int((w if along == "y" else d) / pw)
    for i in range(n):
        q = (i - (n - 1) / 2) * pw
        if along == "y":
            cube((q, y0 + d / 2, z - .03 + r.uniform(-.002, .002)), (pw - gap, d, .06), m[i % 3], .008)
        else:
            cube((0, y0 + (i + .5) * pw, z - .03 + r.uniform(-.002, .002)), (w, pw - gap, .06), m[i % 3], .008)


def rail(x0, x1, y, z=.82, c="#5a3820"):
    m = wood(c, .5, 4)
    cube(((x0 + x1) / 2, y, z), (x1 - x0, .13, .085), m, .02)
    cube(((x0 + x1) / 2, y + .02, z * .48), (x1 - x0, .06, z * .55), wood(c, .6, 2.0), .01)
    for k in range(int((x1 - x0) / .62) + 1):
        cube((x0 + k * .62, y - .01, z / 2), (.085, .10, z), m, .015)


def rope(pts, r=.014, c="#b89a68", twist=True):
    cu = bpy.data.curves.new("rope", "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.resolution_u = "3D", r, 3, 10
    sp = cu.splines.new("BEZIER")
    sp.bezier_points.add(len(pts) - 1)
    for b, q in zip(sp.bezier_points, pts):
        b.co = q
        b.handle_left_type = b.handle_right_type = "AUTO"
    cu.materials.append(rope_mat(c))
    return link(bpy.data.objects.new("rope", cu))


def rope_mat(c="#b89a68"):
    def f():
        g = N("rope")
        w = g.n("ShaderNodeTexWave", {"wave_type": "BANDS", "bands_direction": "DIAGONAL"}, Vector=g.coord("Object"), Scale=16.0, Distortion=1.0).outputs[1]
        k = A(srgb(c))
        g.pbr(Base_Color=g.ramp(w, [(.2, tuple(k * .45)), (.6, tuple(k))]), Roughness=.9, Normal=g.bump(w, .8, .006))
        return g.m
    return kit.cached(("ropem", c), f)


def sail(c=(0, 2.6, 3.4), w=4.6, h=3.6, belly=.65, color="#d8c7a2", stripe="#8f2a22", rot=0.0):
    g = N("sail")
    u = g.n("ShaderNodeSeparateXYZ", Vector=g.coord("UV"))
    k = A(srgb(color))
    col = g.ramp(g.noise(3, 4), [(.3, tuple(k * .78)), (.7, tuple(k))])
    if stripe:
        s = g.math("GREATER_THAN", g.math("SINE", g.math("MULTIPLY", u.outputs[0], 2 * PI * 3.5)), .15)
        col = g.mix(g.math("MULTIPLY", s, .9), col, stripe)
    seam = g.math("LESS_THAN", g.math("ABSOLUTE", g.math("SINE", g.math("MULTIPLY", u.outputs[1], PI * 6))), .03)
    col = g.mix(g.math("MULTIPLY", seam, .5), col, tuple(k * .3))
    g.pbr(Base_Color=col, Roughness=.92, Normal=g.bump(g.noise(40, 3), .3, .01))
    o = grid(40, 30, lambda a, b: ((a - .5) * w * (1 - .06 * np.sin(b * PI)), -belly * np.sin(a * PI) ** .8 * np.sin(b * PI * .92 + .1) + .03 * np.sin(a * 30), (b - .5) * h), g.m, "sail")
    o.location, o.rotation_euler = c, (0, 0, rot)
    return o


def deck(day=False, sailc="#d8c7a2", stripe="#8f2a22", y_rail=2.1, mast=True, w=6.0, c="#6b4428"):
    planks(w, 7.0, 0, -3.2, c)
    rail(-w / 2, w / 2, y_rail)
    for s in (-1, 1):
        cube((s * w / 2, -.6, .45), (.12, 5.6, .9), wood("#5a3820", .6, 2), .02)
    if mast:
        cyl((-.95, 1.55, 0), (-.95, 1.55, 7), .13, wood("#59391f", .55, 5), 24)
        cyl((-3.6, 1.30, 5.3), (2.2, 1.30, 5.1), .065, wood("#59391f", .55, 5), 16)
        for k in range(5):
            cyl((-.95, 1.55, .9 + k * .05), (-.95, 1.55, .94 + k * .05), .150, rope_mat(), 24)
        sail((-.75, 1.25, 3.55), 4.7, 3.1, .55, sailc, stripe)
        for a, b in (((-.95, 1.55, 5.6), (2.9, 2.0, .8)), ((-.95, 1.55, 5.6), (-2.9, 2.0, .8)), ((2.2, 1.3, 5.1), (2.7, -.5, .8))):
            rope([a, tuple((A(a) + A(b)) / 2 + A((0, 0, -.08))), b], .016)


def galley(at=(0, 0, 0), s=1.0, rot=0.0, sailc="#8f1c1c", stripe=None, oars=9, lamp=True, detail=1.0):
    """a warship seen from outside; everything hangs on one empty so it can ride the swell"""
    root = link(bpy.data.objects.new("galley", None))
    hull = wood("#4a2d1a", .6, 1.4)

    def f(p):
        q = p.copy(); q[:, 0] = np.abs(q[:, 0])
        y = p[:, 1]
        zt = 1.05 + .040 * (y / 2.0) ** 2 + .9 * np.clip((y - 4.2) / 2.4, 0, 1) ** 2 + .35 * np.clip((-y - 4.6) / 1.8, 0, 1) ** 2
        w = 1.05 * np.sqrt(np.clip(1 - (np.abs(y) / 6.2) ** 3.2, .0006, 1))
        w = w * np.interp(p[:, 2] / zt, [-.4, .1, .6, 1.0], [.25, .72, .95, 1.0])
        d = (q[:, 0] - w) * .75
        d = smax(d, p[:, 2] - zt, .03)
        d = smax(d, -.4 - p[:, 2], .1)
        d = smax(d, -smax((q[:, 0] - w + .09) * .75, .55 - p[:, 2], .02), .02)
        d = smin(d, smax((np.abs(q[:, 0] - w - .02) - .035), np.abs(p[:, 2] - zt + .10) - .05, .02), .02)
        d = smin(d, polycap(p, [(0, -5.6, .35), (0, -6.6, .22), (0, -7.4, .20)], [.22, .16, .08]), .1)  # ram
        return smin(d, polycap(p, [(0, 5.9, 1.5), (0, 6.5, 2.4), (0, 6.3, 3.1), (0, 5.7, 3.4)], [.16, .13, .10, .05]), .08)
    v, t, _ = mesh("galley2", f, (-1.4, -7.7, -.6), (1.4, 6.9, 3.6), .055)
    O = [meshobj("hull", v, t, hull)]
    O.append(cyl((0, .3, .4), (0, .3, 5.4), .09, wood("#59391f"), 14))
    O.append(cyl((-1.9, .22, 5.0), (1.9, .22, 5.0), .05, wood("#59391f"), 10))
    q = sail((0, .20, 3.55), 3.5, 2.8, .55, sailc, stripe); O.append(q)
    for s_ in (-1, 1):  # eyes on the bow
        e = lathe([(0, 0), (.16, 0), (.16, .03), (0, .03)], pbr("#e9e0c8", .6), seg=20); e.location, e.rotation_euler = (s_ * .62, -5.0, .82), (0, s_ * PI / 2, -s_ * .52); O.append(e)
        e = lathe([(0, 0), (.08, 0), (.08, .05), (0, .05)], pbr("#101010", .4), seg=16); e.location, e.rotation_euler = (s_ * .635, -5.0, .82), (0, s_ * PI / 2, -s_ * .52); O.append(e)
        for k in range(oars):
            y = -3.6 + k * .85
            O.append(cyl((s_ * .85, y, .75), (s_ * 2.7, y + .35, -.35), .030, wood("#7a5630"), 8))
    if lamp:
        O.append(ico((0, 5.6, 2.6), .12, glow("#ffb050", 14)))
    for o in O:
        o.parent = root
    root.location, root.rotation_euler, root.scale = at, (0, 0, rot), (s,) * 3
    return root


# ------------------------------------------------------------------------------------------- fire and dust
class Fire:
    def __init__(self, c, s=1.0, logs=True, light_=60, seed=0, color="#ff8a3a"):
        self.c, self.s, self.F, self.seed = Vector(c), s, [], seed
        r = np.random.default_rng(seed)
        for k, (col, st, sc) in enumerate((("#ff5a14", 5, 1.0), ("#ff9a2c", 9, .72), ("#ffe08a", 16, .42))):
            for j in range(4 if k == 0 else 3):
                v, t, _ = mesh("flame2", lambda p: smin(ell(p, (0, 0, .10), (.085, .085, .10)), cap(p, (0, 0, .12), (.02, 0, .40), .06, .004), .08), (-.12, -.12, -.02), (.12, .12, .44), .010)
                o = meshobj("flame", v, t, glow(col, st))
                o.location = self.c + Vector((r.uniform(-.09, .09) * s * sc, r.uniform(-.07, .07) * s * sc, .03 * s))
                o.visible_shadow = False
                self.F.append((o, sc * s * r.uniform(.8, 1.1), r.uniform(0, 9)))
        self.l = light("POINT", tuple(self.c + Vector((0, 0, .35 * s))), (0, 0, 0), light_, color, .18 * s)
        self.e = light_
        if logs:
            for k in range(6):
                a = k * PI / 3 + .2
                cyl((self.c.x + math.cos(a) * .30 * s, self.c.y + math.sin(a) * .30 * s, self.c.z + .03), (self.c.x + math.cos(a + .2) * .02, self.c.y + math.sin(a + .2) * .02, self.c.z + .13 * s), .038 * s, wood("#2a1a10", .9, 8), 10)
        self.em = Embers(self.c, 26, s) if logs else None

    def key(self, f, t):
        for i, (o, s, ph) in enumerate(self.F):
            z = 1 + .28 * math.sin(t * 9 + ph) + .14 * math.sin(t * 17 + ph * 2)
            o.scale = (s * (1.05 - .15 * math.sin(t * 9 + ph)), s, s * z)
            o.rotation_euler = (.16 * math.sin(t * 7 + ph), .18 * math.sin(t * 6 + ph * 1.7), ph)
            o.keyframe_insert("scale", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        self.l.data.energy = self.e * (1 + .10 * math.sin(t * 11 + self.seed) + .07 * math.sin(t * 23 + 1))
        self.l.data.keyframe_insert("energy", frame=f)
        if self.em:
            self.em.key(f, t)


class Embers:
    """small round lights that drift; never popping in or out: they shrink to nothing at both ends"""

    def __init__(self, c, n=30, s=1.0, color="#ff7a22", size=(.0025, .006), rise=.9, spread=.5, st=5, seed=1, life=2.4):
        r = np.random.default_rng(seed)
        self.c, self.s, self.rise, self.life = Vector(c), s, rise, life
        m = glow(color, st)
        me = ico((0, 0, 0), 1, m, 3)
        self.P = []
        for k in range(n):
            o = me if k == 0 else dup(me)
            o.visible_shadow = False
            self.P.append((o, r.uniform(0, life), r.uniform(*size), r.uniform(-1, 1) * spread, r.uniform(-1, 1) * spread, r.uniform(0, 6), r.uniform(.7, 1.3)))

    def key(self, f, t):
        for o, t0, sz, dx, dy, ph, v in self.P:
            u = ((t * v + t0) % self.life) / self.life
            o.location = self.c + Vector((dx * (.3 + u) + .06 * math.sin(t * 2.4 + ph), dy * (.3 + u) + .05 * math.cos(t * 2 + ph), .15 + self.rise * 2 * u)) * self.s
            k = sz * math.sin(PI * u) ** .7 + 1e-5
            o.scale = (k,) * 3
            o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)


# --------------------------------------------------------------------------------------------------- things
def coin_mesh(c="#d5d9e0", r=.016):
    return lathe([(0, 0), (r * .96, 0), (r, .0008), (r, .0030), (r * .96, .0038), (r * .80, .0038), (r * .78, .0030), (0, .0032)], steel(c, .24) if c[1] in "bcd" and c != "#d9a33c" else gold(c), seg=22, name="coin")


def heap(c, R=.35, H=.22, n=420, seed=1, r=.020, mat=None):
    """a hill of silver: a smooth mound underneath, coins lying on it"""
    rg = np.random.default_rng(seed)
    m = mat or steel("#b9bec6", .26)
    g = grid(40, 40, lambda u, v: (u * 0 + (v * R) * np.cos(u * 2 * PI), (v * R) * np.sin(u * 2 * PI), H * np.cos(v * PI / 2) ** 1.2 - .012), pbr("#9aa0a8", .42, .35, bump=(1.1 / r * .5, .9, r * .5), var=.35), "mound")
    g.location = c
    k0 = coin_mesh(r=r)
    for i in range(int(n * 2.0)):
        o = k0 if i == 0 else dup(k0)
        rr, a = R * math.sqrt(rg.uniform(0, 1)) * 1.04, rg.uniform(0, 2 * PI)
        z = H * max(0, math.cos(min(1, rr / R) * PI / 2)) ** 1.2
        sl = -H * 1.3 * math.sin(min(1, rr / R) * PI / 2) / R
        o.location = (c[0] + rr * math.cos(a), c[1] + rr * math.sin(a), c[2] + z + rg.uniform(-.004, .008))
        nz = Vector((-sl * math.cos(a), -sl * math.sin(a), 1)).normalized()
        q = nz.to_track_quat("Z", "Y").to_euler()
        o.rotation_euler = (q.x + rg.normal(0, .17), q.y + rg.normal(0, .17), q.z)
    return g


class Shower:
    """coins in the air"""

    def __init__(self, box_, n=60, seed=2, r=.022, up=False, spin=7.0, vz=(-1.6, -.9)):
        rg = np.random.default_rng(seed)
        self.b, k0 = box_, coin_mesh(r=r)
        self.P = [(k0 if i == 0 else dup(k0), rg.uniform(0, 1, 3), rg.uniform(*vz), rg.uniform(-spin, spin, 2), rg.uniform(0, 6, 2)) for i in range(n)]

    def key(self, f, t):
        (x0, y0, z0), (x1, y1, z1) = self.b
        for o, u, v, w, ph in self.P:
            z = (u[2] * (z1 - z0) + v * t) % (z1 - z0)
            o.location = (x0 + u[0] * (x1 - x0), y0 + u[1] * (y1 - y0), z0 + z)
            o.rotation_euler = (ph[0] + w[0] * t, ph[1] + w[1] * t, 0)
            k = min(1, z / .15, (z1 - z0 - z) / .15)
            o.scale = (max(1e-4, k),) * 3
            for p in ("location", "rotation_euler", "scale"):
                o.keyframe_insert(p, frame=f)


def sack(c, s=1.0, col="#8a6a42", rot=0.0):
    v, t, _ = mesh("sack2", lambda p: smin(smin(ell(p, (0, 0, .15), (.17, .15, .155)), ell(p, (0, 0, .335), (.055, .052, .035)), .05), ell(p, (0, 0, .385), (.085, .080, .025)), .03) - .008 * np.sin(np.arctan2(p[:, 1], p[:, 0]) * 9 + 3 * noise(p, 6, 1)) * np.clip((p[:, 2] - .12) / .2, 0, 1) - .008 * fbm(p, 9, 2, 3), (-.22, -.20, -.02), (.22, .20, .44), .008)
    o = meshobj("sack", v, t, cloth(col, 160))
    o.location, o.scale, o.rotation_euler = c, (s,) * 3, (0, 0, rot)
    r = lathe([(.060, .322), (.072, .328), (.072, .342), (.060, .348)], rope_mat(), seg=24); r.parent = o
    return o


def chest(c, w=.62, rot=0.0, open_=True):
    e = link(bpy.data.objects.new("chest", None))
    m, b = wood("#5a3018", .5, 4), bronze("#a97a34")
    P = [cube((0, 0, .17), (w, w * .62, .34), m, .012)]
    for x in (-w * .36, w * .36):
        P.append(cube((x, 0, .17), (.05, w * .64, .352), b, .004))
    lid_ = [cube((0, .02, .03), (w, w * .62, .07), m, .02)] + [cube((x, .02, .03), (.05, w * .64, .085), b, .004) for x in (-w * .36, w * .36)]
    h = link(bpy.data.objects.new("lid", None)); h.location = (0, w * .31, .35); h.parent = e
    for o in lid_:
        o.location.y -= w * .31; o.parent = h
    h.rotation_euler = (-1.75 if open_ else 0, 0, 0)
    for o in P:
        o.parent = e
    e.location, e.rotation_euler = c, (0, 0, rot)
    return e


def sword(L=.62, curved=True, hilt="#b98a44"):
    """grip at the origin, blade along +z, edge to -y"""
    e = link(bpy.data.objects.new("sword", None))

    def f(p):
        z = p[:, 2]
        u = np.clip((z - .06) / L, 0, 1)
        yc = (-.16 * u ** 2.2 + .03 * u) if curved else 0 * u
        w = np.interp(u, [0, .55, .85, 1], [.028, .044, .034, .004] if curved else [.034, .034, .032, .003])
        y = p[:, 1] - yc
        th = .0046 * np.clip(1 - np.abs(y) / np.maximum(w, 1e-4), 0, 1) + .0016
        d = np.maximum(np.abs(p[:, 0]) - th, np.abs(y) - w)
        return np.maximum(d, np.maximum(.05 - z, z - .06 - L)) * .8
    v, t, _ = mesh(f"blade4{L}{curved}", f, (-.010, -.23, .04), (.010, .08, .08 + L), .0018)
    P = [meshobj("blade", v, t, steel("#c3c9d2", .22))]
    P.append(cyl((0, 0, -.07), (0, 0, .045), .0145, leather("#3a2014"), 18))
    P.append(cube((0, 0, .050), (.022, .11, .018), bronze(hilt), .006))
    P.append(ico((0, 0, -.082), .022, bronze(hilt), 3))
    for o in P:
        o.parent = e
    return e


def spear(L=2.3):
    e = link(bpy.data.objects.new("spear", None))
    a = cyl((0, 0, -L * .5), (0, 0, L * .5), .013, wood("#7a5630", .5, 9), 12)
    b = lathe([(.0, 0), (.014, .0), (.014, .05), (.034, .10), (.020, .20), (0, .29)], steel(), seg=4); b.location = (0, 0, L * .5 - .01); b.scale = (1, .35, 1)
    for o in (a, b):
        o.parent = e
    return e


def shield(c="#8f1c1c"):
    """a tall curved shield, its boss and a plain gold border: no emblem"""
    e = link(bpy.data.objects.new("shield", None))
    R_ = .42

    def sh(u, v, k=1.0, off=0.0):
        a = (u - .5) * 1.5 * k
        return (np.sin(a) * (R_ + off), -np.cos(a) * (R_ + off) + R_ * .8, (v - .5) * 1.02 * k)
    a = grid(24, 4, lambda u, v: sh(u, v), pbr(c, .5, var=.1), "sh", thick=.018)
    o = lathe([(.0, .055), (.05, .045), (.075, .018), (.085, 0)], bronze(), seg=26); o.rotation_euler, o.location = (PI / 2, 0, 0), (0, -R_ * .2 - .008, 0)
    P = [a, o]
    n = 64
    for k in (.98, .80):
        pts = [sh(A(x), A(z), k, .012) for x, z in ([(i / 15, 0) for i in range(16)] + [(1, 1)] + [(1 - i / 15, 1) for i in range(16)])]
        q = rope([tuple(float(x) for x in z) for z in pts] + [tuple(float(x) for x in pts[0])], .009, "#c9973c"); q.data.materials.clear(); q.data.materials.append(gold())
        P.append(q)
    for x in P:
        x.parent = e
    return e


def scroll(L=.30, open_=.0, rods=True):
    """held at the origin; open_: length of loose papyrus hanging below"""
    e = link(bpy.data.objects.new("scroll", None))
    pm = pbr("#e6d3a3", .8, bump=(90, .25, .001), var=.10)
    P = [cyl((-L / 2, 0, 0), (L / 2, 0, 0), .026, pm, 26)]
    if rods:
        for s in (-1, 1):
            P.append(cyl((s * L / 2, 0, 0), (s * (L / 2 + .035), 0, 0), .009, wood("#6b3d20"), 14)); P.append(ico((s * (L / 2 + .042), 0, 0), .015, gold(), 2))
    if open_:
        g = N("page")
        u = g.n("ShaderNodeSeparateXYZ", Vector=g.coord("UV"))
        ln = g.math("MULTIPLY", g.math("GREATER_THAN", g.math("SINE", g.math("MULTIPLY", u.outputs[1], 2 * PI * 13)), .35), g.math("GREATER_THAN", g.n("ShaderNodeTexNoise", {"noise_dimensions": "2D"}, Vector=g.mapv(g.coord("UV"), (34, 13, 1)), Scale=1.0, Detail=1.0).outputs[0], .44))
        ed = g.math("MULTIPLY", g.math("GREATER_THAN", u.outputs[0], .12), g.math("LESS_THAN", u.outputs[0], .88))
        g.pbr(Base_Color=g.mix(g.math("MULTIPLY", g.math("MULTIPLY", ln, ed), .75), "#e6d3a3", "#3a2416"), Roughness=.85)
        P.append(grid(12, 30, lambda a, b: ((a - .5) * L * .94, -.026 - .05 * np.sin(b * 3.0) + .015 * np.sin(b * 7), -b * open_), g.m, "page", thick=.0015))
        P.append(cyl((-L / 2 * .94, -.030 - .05 * math.sin(3), -open_), (L / 2 * .94, -.030 - .05 * math.sin(3), -open_), .020, pm, 22))
    for o in P:
        o.parent = e
    return e


def cup(c="#b9843c"):
    return lathe([(0, 0), (.030, 0), (.026, .008), (.010, .016), (.010, .034), (.034, .052), (.044, .085), (.046, .110), (.042, .110), (.038, .080), (0, .060)], bronze(c), seg=28, name="cup")


def amphora(c, s=1.0, col="#a5603a"):
    o = lathe([(0, 0), (.05, .01), (.09, .10), (.17, .30), (.18, .42), (.12, .54), (.055, .60), (.05, .70), (.075, .73), (.07, .745), (.04, .73)], pbr(col, .75, var=.15, bump=(20, .2, .004)), seg=36)
    o.location, o.scale = c, (s,) * 3
    for sd in (-1, 1):
        h = rope([(sd * .05, 0, .70), (sd * .14, 0, .69), (sd * .15, 0, .58), (sd * .13, 0, .52)], .014); h.data.materials.clear(); h.data.materials.append(pbr(col, .75)); h.parent = o
    return o


def crate(c, s=.5, rot=0.0):
    m = wood("#7a5230", .7, 5)
    e = link(bpy.data.objects.new("crate", None))
    P = [cube((0, 0, s / 2), (s * .96, s * .96, s * .96), wood("#5a3a20", .8, 5), .005)]
    for a in (-1, 1):
        for b in (-1, 1):
            P += [cube((a * s * .46, b * s * .46, s / 2), (s * .1, s * .1, s * 1.02), m, .006), cube((0, a * s * .48, s * (.5 + b * .46)), (s, s * .06, s * .1), m, .006), cube((a * s * .48, 0, s * (.5 + b * .46)), (s * .06, s, s * .1), m, .006)]
    for o in P:
        o.parent = e
    e.location, e.rotation_euler = c, (0, 0, rot)
    return e


def torch(c, h=1.9, lit=90, s=.42, seed=0):
    cyl((c[0], c[1], c[2]), (c[0], c[1], c[2] + h), .024, wood("#4a2d1a", .7, 7), 12, r2=.032)
    lathe([(.03, 0), (.055, .03), (.065, .10), (.05, .11), (0, .10)], bronze("#6b4a24"), (c[0], c[1], c[2] + h - .06), 20)
    return Fire((c[0], c[1], c[2] + h), s, False, lit, seed)


def pendant(c, L=3.0, on=26, color="#ffd9a0", r=.16):
    """an oil lamp on a chain"""
    cyl(c, (c[0], c[1], c[2] + L), .006, pbr("#1a1512", .5), 8)
    lathe([(r * .15, .09), (r * .4, .07), (r, .0), (r * .96, -.004), (r * .36, .058), (0, .07)], bronze("#8a5f2a"), c, 34)
    ico((c[0], c[1], c[2] - .012), .042, glow(color, 22), 3)
    return light("POINT", (c[0], c[1], c[2] - .09), (0, 0, 0), on, color, .05)


def beach(z=0.0, c="#8a6f4c"):
    m = pbr(c, .95, bump=(26, .5, .02), var=.20)
    o = grid(80, 80, lambda u, v: ((u - .5) * 26, -5 + v * 14, z + .09 * np.sin(u * 23 + 3 * v) * np.sin(v * 19) + .05 * np.sin(u * 61 + v * 40) - .10 * np.clip(v - .72, 0, 1) * 14 * .5), m, "sand")
    return o


def tent(c, s=1.0, col="#8a3a22", rot=0.0):
    m = linen(col, dirt=.6)
    e = link(bpy.data.objects.new("tent", None))
    for sd in (-1, 1):
        o = grid(14, 14, lambda u, v: (sd * (.04 + 1.25 * v), (u - .5) * 2.4, 1.75 * (1 - v) - .13 * np.sin(v * PI) + .02 * np.sin(u * 20) * v), m, "flap", thick=.02); o.parent = e
    for y in (-1.2, 1.2):
        q = cyl((-.12, y, -.02), (.12, y, 1.95), .03, wood("#4a2d1a"), 10); q.parent = e
        q = cyl((.12, y, -.02), (-.12, y, 1.95), .03, wood("#4a2d1a"), 10); q.parent = e
    e.location, e.scale, e.rotation_euler = c, (s,) * 3, (0, 0, rot)
    return e


def column(c, h=4.6, r=.26, col="#b9b2a4"):
    m = stone(col, 3.0, .7, .75)
    v, t, _ = mesh("colm2", lambda p: np.hypot(p[:, 0], p[:, 1]) - 1.0 + .045 * np.abs(np.sin(np.arctan2(p[:, 1], p[:, 0]) * 10)), (-1.1, -1.1, 0), (1.1, 1.1, .3), .03)
    n = 120
    a = np.linspace(0, 2 * PI, n, endpoint=False)
    R_ = 1 - .06 * np.abs(np.sin(a * 10)) ** .6
    V = [(R_[k] * r * k2 * math.cos(a[k]), R_[k] * r * k2 * math.sin(a[k]), z) for z, k2 in ((0, 1), (h * .5, .96), (h, .84)) for k in range(n)]
    o = meshobj("col", A(V), A([(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(2) for k in range(n)]), m)
    o.location = c
    for z, k in ((0, 1.35), (.10, 1.2), (h, 1.15), (h + .1, 1.4)):
        lathe([(0, 0), (r * k, 0), (r * k * 1.04, .05), (r * k, .10), (0, .10)], m, (c[0], c[1], c[2] + z), 40)
    return o


def crowd(n=60, y=(2.4, 7.0), w=5.0, dark=True, helmets=True, seed=3, step=.52, z=0.0, color="#1a2238", arms=False):
    """rows of soldiers made once and copied; far enough away to be shapes and rims of light"""
    S = face.spec(name="cw", skin="#8a6a58")
    m = pbr(color, .55, .3) if dark else None
    parts = []
    H = face.Head(S, None, h=.006)
    P = type("P", (), {})(); P.S, P.head = S, H
    if helmets:
        folk.helmet(P, m or bronze("#a97a34"), "#6b1a1a" if not dark else color, h=.006)
    for o in [H.o, *[c for c in H.e.children if c.name.startswith(("helm", "crest", "eye", "lid"))], *H.eyes]:
        if o not in parts:
            parts.append(o)
    if dark:
        for o in parts:
            if o.type == "MESH":
                o.data.materials.clear(); o.data.materials.append(m)
    v, t, _ = mesh("cwb2", lambda p: smin(ell(p, (0, 0, -.72), (.25, .17, .46)), cap(np.abs(p) * A((1, 0, 0)) + p * A((0, 1, 1)), (.10, .02, -.33), (.27, .02, -.44), .07, .085), .06), (-.42, -.3, -1.25), (.42, .3, -.18), .018)
    parts.append(meshobj("cwb", v, t, m or pbr("#8f2020", .8)))
    r = np.random.default_rng(seed)
    out, k = [], 0
    ys = np.arange(y[0], y[1], step * 1.15)
    for j, yy in enumerate(ys):
        ww = w * (.55 + .45 * j / max(1, len(ys) - 1))
        for x in np.arange(-ww / 2 + (j % 2) * step / 2, ww / 2, step):
            if k >= n:
                break
            M = T(x + r.normal(0, .03), yy + r.normal(0, .05), z + 1.60 + r.normal(0, .03)) @ R(r.normal(0, .05), r.normal(0, .05), r.normal(0, .18)) @ Matrix.Scale(1.12, 4)
            e = link(bpy.data.objects.new("cw", None)); e.matrix_world = M
            for q in parts:
                o = q.copy(); link(o); o.parent = e; o.matrix_parent_inverse = Matrix()
            out.append(e); k += 1
    for q in parts:
        q.hide_render = True
    for q in H.e.children_recursive:
        q.hide_render = True
    return out
