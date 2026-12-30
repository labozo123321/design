"""Weapons, blasts and the city: everything that goes bang, and everything it echoes off."""
from troops import *
from script import SH, FPS, BEAT
import groove
from groove import NOW, HITS

BLACK = lambda: pbr("#23262b", .42, .55, bump=(60, .12, .002), var=.25)
GUNMETAL = lambda: pbr("#3a3f47", .36, .75, bump=(60, .12, .002), var=.25)


def since(j):
    """seconds since beat j of this shot, in real time; negative before it"""
    k = NOW["k"] - NOW["j"] + j
    return NOW["s"] + (HITS[NOW["k"]] - HITS[k]) / FPS


def bundle(P, name="thing"):
    e = link(bpy.data.objects.new(name, None))
    for o in P:
        o.parent = e
    return e


# --------------------------------------------------------------------------------------------- weapons
# every gun: its grip at the origin, the muzzle toward -y, up is +z. rod(G) puts a hand on the grip.
def sten():
    b, w = BLACK(), GUNMETAL()
    P = [cyl((0, .10, .055), (0, -.23, .055), .0185, b, 20), cyl((0, -.22, .055), (0, -.34, .055), .0225, w, 20), cyl((0, -.33, .055), (0, -.45, .055), .0105, w, 14)]
    for k in range(4):
        P.append(cyl((0, -.235 - k * .026, .055), (0, -.243 - k * .026, .055), .0245, b, 20))
    P += [cyl((.012, -.17, .055), (.050, -.17, .055), .021, b, 16), cube((.125, -.17, .053), (.19, .036, .020), w, .004), cube((0, -.02, .022), (.024, .15, .04), b, .006),
          cube((0, 0, -.025), (.022, .036, .10), wood("#4a2c18", .5, 9), .009, (-.10, 0, 0)), cyl((0, .09, .055), (0, .30, .045), .0095, w, 12), cyl((0, .30, .062), (0, .305, -.075), .0095, w, 12), cyl((0, .08, .030), (0, .30, -.070), .0080, w, 12),
          cyl((.016, .02, .062), (.044, .02, .068), .006, w, 10), cube((0, -.44, .072), (.005, .012, .018), b, .001)]
    e = bundle(P, "sten"); e["muzzle"] = -.47
    return e


STEN_FORE = -.275  # where the other hand goes


def mg():
    b, w = BLACK(), GUNMETAL()
    P = [cube((0, .02, .05), (.052, .36, .075), b, .010), cyl((0, -.15, .055), (0, -.62, .055), .027, w, 24), cyl((0, -.62, .055), (0, -.76, .055), .013, b, 16), lathe([(.013, 0), (.030, .055), (.026, .055), (.010, .01)], b, seg=20)]
    P[-1].location, P[-1].rotation_euler = (0, -.75, .055), (PI / 2, 0, 0)
    for k in range(9):
        for a in range(6):
            t = a * PI / 3 + (k % 2) * .5
            P.append(cube((.0265 * math.cos(t), -.19 - k * .045, .055 + .0265 * math.sin(t)), (.006, .024, .012), pbr("#050506", .8), .002, (0, -t, 0)))
    P += [cube((0, .30, .035), (.040, .26, .09), wood("#5a3820", .5, 6), .018, (.12, 0, 0)), cube((0, 0, -.025), (.024, .038, .10), wood("#3a2414", .5, 9), .009, (-.12, 0, 0))]
    for s in (-1, 1):
        P.append(cyl((0, -.58, .035), (s * .13, -.62, -.24), .0085, w, 10))
    for k in range(11):  # the belt, curling down to the box
        a = k / 10
        P.append(cyl((-.045 - .10 * a, -.045, .060 - .22 * a * a), (-.045 - .10 * a - .008, .035, .060 - .22 * a * a), .0088, pbr("#c08a3a", .3, 1.0), 10))
    P.append(cube((-.155, 0, -.24), (.10, .15, .15), pbr("#4c5444", .6, .2, var=.2), .010))
    e = bundle(P, "mg"); e["muzzle"] = -.82
    return e


def pistol():
    b = BLACK()
    e = bundle([cube((0, -.05, .055), (.024, .19, .034), b, .006), cyl((0, -.14, .056), (0, -.165, .056), .008, GUNMETAL(), 12), cube((0, .012, .0), (.024, .044, .10), wood("#3a2414", .5, 9), .008, (-.18, 0, 0)), cube((0, -.045, .025), (.008, .05, .03), b, .003)], "pistol")
    e["muzzle"] = -.18
    return e


def rifle():
    w = wood("#6a4224", .5, 7)
    e = bundle([cube((0, -.10, .03), (.036, .62, .042), w, .012), cube((0, .30, .0), (.040, .30, .085), w, .018, (.16, 0, 0)), cyl((0, -.1, .056), (0, -.60, .056), .0095, BLACK(), 14), cyl((0, .10, .058), (0, -.10, .058), .013, GUNMETAL(), 14), cyl((-.012, .06, .06), (-.055, .07, .040), .006, GUNMETAL(), 10)], "rifle")
    e["muzzle"] = -.62
    return e


def grenade(s=1.0, pin=True):
    """a pineapple: body at the origin, lever along the side. returns (body, the ring that comes out)"""
    def f(p):
        a = np.arctan2(p[:, 1], p[:, 0])
        d = ell(p, (0, 0, 0), (.031, .031, .044))
        g = np.minimum(np.abs(np.sin(a * 4)) * .024, np.abs(np.sin(p[:, 2] * 210)) * .012)
        return (d + .0045 * np.exp(-(g / .0035) ** 2)) * .8
    v, t, _ = mesh("pine2", f, (-.04, -.04, -.052), (.04, .04, .052), .0011)
    m = GUNMETAL()
    P = [meshobj("pine", v, t, pbr("#4a5a34", .5, .15, bump=(90, .2, .002), var=.2)), cyl((0, 0, .038), (0, 0, .062), .012, m, 16), cube((.016, 0, .052), (.030, .012, .006), m, .002), cube((.036, 0, .022), (.005, .012, .062), m, .002, (0, .16, 0))]
    e = bundle(P, "gren"); e.scale = (s,) * 3
    q = None
    if pin:
        bpy.ops.mesh.primitive_torus_add(major_radius=.017, minor_radius=.0022, major_segments=28, minor_segments=10)
        q = bpy.context.object; q.data.materials.append(m); q.scale = (s,) * 3
        q.data.polygons.foreach_set("use_smooth", np.ones(len(q.data.polygons), bool))
    return e, q


def cannon(c="#5a5a36"):
    """a field gun: wheels on the ground at the origin, barrel toward -y. returns (all, the part that kicks)"""
    m, b = pbr(c, .55, .15, bump=(30, .15, .004), var=.22), GUNMETAL()
    e = link(bpy.data.objects.new("cannon", None)); k = link(bpy.data.objects.new("kick", None)); k.parent = e
    for s in (-1, 1):
        w = lathe([(.12, -.05), (.40, -.055), (.47, -.075), (.52, -.05), (.52, .05), (.47, .075), (.40, .055), (.12, .05)], pbr("#15130f", .8), (s * .72, 0, .52), 40, (0, PI / 2, 0)); w.parent = e
        for q in (-.058, .058):
            h = lathe([(0, 0), (.36, 0), (.36, .012), (.10, .03), (0, .03)], m, (s * .72 + q * .9, 0, .52), 30, (0, math.copysign(PI / 2, q), 0)); h.parent = e
        L = cyl((s * .28, .2, .55), (s * .62, 2.4, .06), .055, m, 12); L.parent = e
    for o in (cyl((-.8, 0, .52), (.8, 0, .52), .06, b, 14), cube((0, .05, .72), (.36, .5, .26), m, .03)):
        o.parent = e
    for s in (-1, 1):
        o = cube((s * .42, -.30, 1.02), (.62, .022, .95), m, .008, (-.16, 0, 0)); o.parent = e
    P = [lathe([(.075, .7), (.085, .5), (.10, .0), (.085, -.02), (.070, -.6), (.060, -1.75), (.085, -1.77), (.092, -1.98), (.050, -1.99), (.045, -1.7)], m, seg=36), cyl((0, 0, -.12), (0, -1.0, -.12), .050, m, 18), cube((0, .58, 0), (.22, .26, .22), b, .02)]
    P[0].rotation_euler = (-PI / 2, 0, 0)
    for o in P:
        o.parent = k
    k.location, k.rotation_euler = (0, 0, 1.02), (-.30, 0, 0)
    return e, k


def helmet_prop(ger=False):
    """the helmet on its own, crown up, rim near the origin"""
    n0 = set(bpy.data.objects)
    P = type("P", (), {})(); P.S = F.spec(name="hp"); P.head = type("Q", (), {})(); P.head.e = link(bpy.data.objects.new("hh", None))
    global chin
    c0, sys.modules["troops"].chin = sys.modules["troops"].chin, lambda *a: None
    (helm_ger if ger else helm_can)(P)
    sys.modules["troops"].chin = c0
    return P.head.e


# ----------------------------------------------------------------------------------------------- flashes
def flame_mat():
    """hot in the middle, orange at the tips, soft at every edge"""
    def f():
        g = N("mflame")
        p = g.n("ShaderNodeSeparateXYZ", Vector=g.coord("Object"))
        y = g.math("MULTIPLY", p.outputs[1], .22)
        r = g.math("SQRT", g.math("ADD", g.math("ADD", g.math("MULTIPLY", p.outputs[0], p.outputs[0]), g.math("MULTIPLY", p.outputs[2], p.outputs[2])), g.math("MULTIPLY", y, y)))
        q = g.math("ADD", g.math("MULTIPLY", r, 4.2), g.math("MULTIPLY", g.math("SUBTRACT", g.noise(16, 3), .5), .35), clamp=True)
        col = g.ramp(q, [(.0, "#fff0b8"), (.26, "#ffd040"), (.55, "#ff920c"), (1, "#ff5a02")])
        st = g.math("ADD", .85, g.math("MULTIPLY", g.math("SUBTRACT", 1.0, q, clamp=True), .75))
        lw = g.n("ShaderNodeLayerWeight", Blend=.5).outputs["Facing"]
        al = g.math("MULTIPLY", g.math("POWER", g.math("SUBTRACT", 1.0, lw, clamp=True), .30), g.math("MULTIPLY", g.math("SUBTRACT", 1.10, q, clamp=True), 5.0, clamp=True), clamp=True)
        m = g.n("ShaderNodeMixShader"); g.set(m, "0", al)
        g.t.links.new(g.n("ShaderNodeBsdfTransparent").outputs[0], m.inputs[1]); g.t.links.new(g.n("ShaderNodeEmission", Color=col, Strength=st).outputs[0], m.inputs[2]); g.t.links.new(m.outputs[0], g.out.inputs[0])
        g.m.cycles.emission_sampling = "NONE"
        return g.m
    return kit.cached(("mflame",), f)


def star_mesh(seed=0):
    """fire leaving a barrel: a long tongue forward, shorter ones thrown out to the sides"""
    r = np.random.default_rng(seed)
    T_ = [((0, -.02, 0), (0, -.42, 0), .060)]
    for k in range(11):
        a = k * 2 * PI / 11 + r.normal(0, .13); L = r.uniform(.15, .25) if k % 2 == 0 else r.uniform(.08, .13)
        T_.append(((0, -.02, 0), (math.cos(a) * L, -.10 - r.uniform(.02, .10), math.sin(a) * L), .034))
    def f(p):
        d = ell(p, (0, -.05, 0), (.070, .085, .070))
        for a, b, w in T_:
            d = smin(d, cap(p, a, b, w, .002), .016)
        return (d - .014 * fbm(p, 17, 2, 50 + seed)) * .8
    v, t, _ = mesh(f"mzl3{seed}", f, (-.27, -.56, -.27), (.27, .08, .27), .006)
    return meshobj("star", v, t, flame_mat())


class Muzzle:
    """a gun's flash, its light, its tracers and its brass, all on the sixteenth notes"""

    def __init__(self, gun, size=1.0, tracers=6, brass=14, e=60, every=3, last=10, dur=1, seed=0, color="#ffb35a", eject=(-1.6, .2, 1.6)):
        self.g, self.size, self.every, self.last, self.e, self.ej, self.dur = gun, size, every, last, e, Vector(eject), dur
        self.st = [star_mesh(seed + i) for i in range(2)]
        for o in self.st:
            o.visible_shadow = False
        self.l = light("POINT", (0, 0, -50), (0, 0, 0), 0, color, .06); self.l.visible_camera = False
        r = self.r = np.random.default_rng(seed + 9)
        tm = glow("#ffd890", 16)
        self.tr = []
        for i in range(tracers):
            self.tr.append(dup(self.tr[0]) if i else cyl((0, 0, 0), (0, -.55, 0), .0045, tm, 8))
        for o in self.tr:
            o.visible_shadow = False
        self.br = []
        for i in range(brass):
            self.br.append(dup(self.br[0]) if i else cyl((0, 0, -.012), (0, 0, .012), .0062, pbr("#d79a3c", .25, 1.0), 12))
        self.u = r.uniform(size=(64, 6)); self.shots = []; self.done = None

    def key(self, f, M, beats=(0, 1, 2, 3), off=0, speed=26.0):
        """M: the gun's world matrix now. beats: the beats it fires on; off: frames after the beat of the first round"""
        n = round(NOW["s"] * FPS) - off
        on = NOW["j"] in beats and 0 <= n < self.last and n % self.every < self.dur
        first = on and n % self.every == 0
        mz = M @ T(0, self.g["muzzle"], .055)
        if first and (not self.shots or self.shots[-1][0] < f):
            self.shots.append((f, mz.copy(), (M @ T(0, -.03, .07)).copy()))
        i = len(self.shots)
        for k, o in enumerate(self.st):
            q = on and k == i % 2
            put(o, mz @ R(0, i * 2.4, 0) @ Matrix.Scale(self.size * (.85 + .4 * self.u[i % 64][0]) if q else 1e-4, 4), f)
            o.keyframe_insert("scale", frame=f)
        self.l.location = (mz @ T(0, -.12, .05)).translation; self.l.data.energy = self.e if on else 0
        self.l.keyframe_insert("location", frame=f); self.l.data.keyframe_insert("energy", frame=f)
        for k, o in enumerate(self.tr):
            S_ = [s for s in range(len(self.shots)) if s % len(self.tr) == k and self.shots[s][0] < f]
            vis_ = False
            if S_:
                f0, m, _ = self.shots[S_[-1]]
                q = (f - f0) / FPS * speed
                vis_ = q < 16
                put(o, m @ R(.02 * (self.u[S_[-1] % 64][1] - .5), 0, .02 * (self.u[S_[-1] % 64][2] - .5)) @ T(0, -q + .5, 0) @ R(PI / 2, 0, 0) @ Matrix.Scale(1 if vis_ else 1e-4, 4), f)
            else:
                put(o, T(0, 0, -60) @ Matrix.Scale(1e-4, 4), f)
            o.keyframe_insert("scale", frame=f)
        for k, o in enumerate(self.br):
            S_ = [s for s in range(len(self.shots)) if s % len(self.br) == k and self.shots[s][0] <= f]
            if S_:
                s = S_[-1]; f0, _, m = self.shots[s]; u = self.u[(s * 7 + 3) % 64]; tt = (f - f0) / FPS
                v = m.to_3x3().normalized() @ (self.ej + Vector((-.5 * u[0], .6 * (u[1] - .3), .8 * u[2])))
                p = m.translation + v * tt + Vector((0, 0, -4.9 * tt * tt))
                put(o, Matrix.Translation(p) @ R(u[3] * 6 + tt * 22 * (u[4] - .3), u[5] * 6 + tt * 17, 0) @ Matrix.Scale(1.0 if p.z > .012 else 1e-4, 4), f)
            else:
                put(o, T(0, 0, -60) @ Matrix.Scale(1e-4, 4), f)
            o.keyframe_insert("scale", frame=f)


# ------------------------------------------------------------------------------------------------- blasts
def lump_mat():
    def f():
        g = N("lump")
        ob = g.n("ShaderNodeObjectInfo")
        h = g.n("ShaderNodeSeparateColor", Color=ob.outputs["Color"])
        n = g.noise(3.2, 4, rough=.6)
        q = g.math("ADD", h.outputs[0], g.math("MULTIPLY", g.math("SUBTRACT", n, .5), 1.15), clamp=True)
        col = g.ramp(q, [(0, "#1c1512"), (.24, "#4a1d10"), (.38, "#c02c06"), (.58, "#ff4a04"), (.80, "#ff7f0c"), (1, "#ffb52a")])
        st = g.math("MULTIPLY", g.math("POWER", q, 1.5), 1.45)
        b = g.pbr(Base_Color=g.ramp(q, [(0, "#3a322e"), (.35, "#3a2418"), (1, "#5a2a10")]), Roughness=.95, Specular_IOR_Level=.1, Emission_Color=col, Emission_Strength=st, Normal=g.bump(n, .8, .06))
        g.m.cycles.emission_sampling = "NONE"
        return g.m
    return kit.cached(("lump",), f)


def lumps():
    out = []
    for i in range(4):
        v, t, _ = mesh(f"lump3{i}", lambda p: (ell(p, (0, 0, 0), (.80, .80, .80)) - .30 * (1 - np.abs(2 * noise(p, 1.9, 20 + i) - 1) * 1.3) - .10 * fbm(p, 4.5, 2, 30 + i)) * .55, (-1.35, -1.35, -1.35), (1.35, 1.35, 1.35), .045)
        o = meshobj("lump", v, t, lump_mat()); o.location = (0, 0, -80); out.append(o)
    return out


class Blast:
    """a clay fireball: it jumps out on the beat, hangs, turns to smoke and is gone"""
    base = None

    def __init__(self, c, s=1.0, n=13, seed=0, e=520, rocks=16, sparks=16, rock="#4a3a30", up=1.0, life=1.25, smoke=True):
        r = np.random.default_rng(seed + 40)
        try:
            Blast.base[0].name
        except Exception:
            Blast.base = lumps()
        self.c, self.s, self.e, self.life, self.seed = Vector(c), s, e, life, seed
        self.L = []
        for i in range(n):
            o = dup(Blast.base[(i + seed) % 4])
            d = Vector((r.normal(), r.normal() * .7, abs(r.normal()) * 1.15 * up + .10)).normalized()
            core = i < 3
            self.L.append((o, d * (r.uniform(.15, .35) if core else r.uniform(.55, 1.10)), r.uniform(.42, .56) if core else r.uniform(.22, .42), r.uniform(0, 6, 3), r.uniform(.75, 1.2), r.uniform(-.8, .8)))
        self.l = light("POINT", tuple(self.c + Vector((0, -.3 * s, .7 * s))), (0, 0, 0), 0, "#ff9a48", .35 * s)
        self.rk = Chunks(rocks, pbr(rock, .85, var=.3), (.035 * s, .13 * s), seed) if rocks else None
        sm = glow("#ffc25a", 14); s0 = cyl((0, 0, 0), (0, 0, .16 * s), .006 * s, sm, 6, r2=.001); self.sp = [(s0 if i == 0 else dup(s0), Vector((r.normal(), r.normal() * .8, abs(r.normal()) + .35)).normalized() * r.uniform(5, 10) * s) for i in range(sparks)]
        for o, _ in self.sp:
            o.visible_shadow = False
        self.pf = Puffs(7, "#4a3c38", seed) if smoke else None

    def key(self, f, a):
        """a: seconds since it went off"""
        s, live = self.s, 0 <= a < self.life
        g = 1 - math.exp(-(a + 1 / 24) / .075) if live else 0
        for o, d, rad, rot, v, w in self.L:
            if not live:
                o.location, o.scale, o.color = (0, 0, -80), (1e-4,) * 3, (0, 0, 0, 1)
            else:
                q = a / self.life / v
                k = rad * s * g * (1 + .30 * a) * max(1e-4, 1 - smooth(max(0, (q - .42) / .56)))
                o.location = self.c + d * s * (g + .32 * a) + Vector((0, 0, .55 * s * a * a + .25 * s * g))
                o.scale = (k,) * 3
                h = max(0, .90 * math.exp(-a / (.46 * v)) + .02)
                o.color = (h, h, h, 1)
            o.rotation_euler = (rot[0] + w * max(0, a), rot[1], rot[2] + .5 * w * max(0, a))
            for ch in ("location", "scale", "rotation_euler", "color"):
                o.keyframe_insert(ch, frame=f)
        self.l.location = self.c + Vector((0, -.3 * s, .7 * s)); self.l.keyframe_insert("location", frame=f)
        self.l.data.energy = self.e * s * s * math.exp(-a / .16) if live else 0
        self.l.data.keyframe_insert("energy", frame=f)
        if self.rk:
            self.rk.key(f, a if a < 1.8 else -1, self.c + Vector((0, 0, .15)), (0, 0, 3.0 * s ** .5), spread=.18 * s, vs=2.7 * s ** .5)
        for o, v in self.sp:
            if 0 <= a < .55:
                p = self.c + Vector((0, 0, .2 * s)) + v * (1 - math.exp(-3.2 * a)) / 3.2 + Vector((0, 0, -2.5 * a * a))
                vv = v * math.exp(-3.2 * a) + Vector((0, 0, -5 * a))
                k = max(1e-4, 1 - a / .55)
                put(o, Matrix.Translation(p) @ vv.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Diagonal((k, k, k * (.4 + 1.8 * math.exp(-3 * a)), 1)), f)
            else:
                put(o, T(0, 0, -80) @ Matrix.Scale(1e-4, 4), f)
            o.keyframe_insert("scale", frame=f)
        if self.pf:
            self.pf.key(f, a - .10, self.c + Vector((0, .1, .4 * s)), reach=(1.0 * s, .6 * s, 1.5 * s), size=(.35 * s, .75 * s), life=1.5, span=.12, spread=(.3 * s, .2 * s, .2 * s), a=.42)


# ------------------------------------------------------------------------------------------------ the city
def tone(c, k):
    return tuple(float(x) for x in np.clip(A(srgb(c)) * k, 0, 1))


def house(at, w=4.2, h=6.4, rot=0.0, tint="#8a5a48", seed=0, win="#ffc46a", lit_=.5, gable=None, sill="#b9b2a4", ws=3.2, d=3.0):
    """a narrow Dutch front, its door to local -y. at: middle of the doorstep"""
    r = np.random.default_rng(seed)
    G = Group()
    M = T(*at) @ R(0, 0, rot)

    def box_(c, size, mat, bev=.012, ry=0.0):
        p = M @ Vector(c)
        return G.box(p, size, mat, bev, (0, ry, rot) if not ry else (M @ R(0, ry, 0)).to_euler())
    br = kit.bricks(tint, tone(tint, .45), 1.0, w=.46, h=.15, coord="Object") if False else pbr(tint, .88, bump=(9, .5, .03), var=.16)
    tr, dk = pbr(sill, .6), pbr(tone(tint, .30), .6)
    box_((0, d / 2, h / 2), (w, d, h), br, 0)
    gable = gable if gable is not None else r.integers(3)
    n = 5
    if gable == 0:  # steps
        for i in range(n):
            ww = w * (1 - (i + .6) / (n + .3)); zz = h + (i + .5) * .42
            box_((0, .14, zz), (ww, .28, .42), br, .01); box_((0, .12, zz + .235), (ww + .08, .38, .06), tr, .01)
        top = h + n * .42
    elif gable == 1:  # a bell
        for i in range(12):
            u = (i + .5) / 12
            box_((0, .14, h + u * 1.7), (w * (.42 + .52 * (1 - u) ** 2.6 if u < .75 else .40 * (1 - ((u - .75) / .25) ** 2) ** .5 + .03), .28, 1.7 / 12 + .004), br, 0)
        box_((0, .10, h + 1.72), (.5, .36, .10), tr, .02); top = h + 1.7
    else:  # a cornice
        box_((0, .02, h + .10), (w + .16, .5, .20), tr, .02); box_((0, .06, h - .10), (w + .06, .3, .10), tr, .02); top = h + .2
    for s in (-1, 1):  # the roof behind the front
        if gable < 2:
            hh = (top - h) * .86; L_ = math.hypot(w / 2, hh)
            box_((s * w / 4, d / 2 + .3, h + hh / 2), (L_, d - .3, .10), pbr(tone("#7a3a28", .6), .8, var=.25), 0, s * math.atan2(hh, w / 2))
    nx = 3 if w > 3.6 else 2
    door = int(r.integers(nx))
    for fl in range(int((h - .3) / 2.0) + (gable < 2)):
        attic = fl * 2.0 + 2.6 > h + .3
        cols = [0] if attic else [(i - (nx - 1) / 2) * w / nx * .92 for i in range(nx)]
        for i, x in enumerate(cols):
            z = 1.25 + fl * 2.0 if not attic else h + .45
            ww, hh = (.78, 1.15) if not attic else (.55, .65)
            if fl == 0 and i == door:
                box_((x, -.03, 1.0), (.98, .10, 2.02), tr, .02); box_((x, -.07, .92), (.76, .08, 1.80), pbr(("#1f4a3a", "#23354f", "#5a2018")[seed % 3], .4), .015)
                box_((x, -.10, 1.55), (.5, .04, .34), glow(win, ws * .8) if r.uniform() < lit_ else dk, .01); box_((x, -.25, .05), (1.15, .5, .12), tr, .02)
                continue
            on = r.uniform() < lit_
            box_((x, -.02, z), (ww + .16, .10, hh + .16), tr, .015)
            box_((x, -.055, z), (ww, .05, hh), glow(win, round(ws * r.uniform(.6, 1.1), 1)) if on else pbr("#0d1420", .15), .004)
            box_((x, -.085, z), (.045, .03, hh), tr, 0); box_((x, -.085, z + hh * .12), (ww, .03, .045), tr, 0)
            box_((x, -.10, z - hh / 2 - .11), (ww + .28, .20, .07), tr, .015)
            if r.uniform() < .55 and not attic:
                for s in (-1, 1):
                    box_((x + s * (ww / 2 + .24), -.03, z), (.30, .06, hh + .06), pbr(("#1f4a3a", "#23354f", "#6a2a1c")[seed % 3], .5), .012)
    return G.done("house")


def street(tint=("#8a5a48", "#7a4a3e", "#94705a"), win="#ffc46a", W=6.4, y0=1.0, n=4, lit_=.5, seed=0, ground="#4a4650", end=True, ws=3.2, z=0.0, spire=True, far=None, rough=.45):
    """two rows of houses running away from us, cobbles between them, the church at the end"""
    out = []
    r = np.random.default_rng(seed)
    for s in (-1, 1):
        y = y0
        for i in range(n):
            w = r.uniform(3.6, 4.8)
            out.append(house((s * W / 2, y + w / 2, z), w - .06, r.uniform(5.4, 7.4), -s * PI / 2, tint[(i + (s > 0)) % len(tint)], seed * 10 + i + 5 * (s > 0), win, lit_, int(r.integers(3)), ws=ws))
            y += w
    if end:
        yy = y0 + n * 4.2 + 4
        for k, x in enumerate((-4.6, -.2, 4.2)):
            out.append(house((x, yy, z), 4.2, 6 + k % 2, 0, tint[k % len(tint)], seed + 40 + k, win, lit_, k % 3, ws=ws))
        if spire:
            church((.9, yy + 9, z), 1.0, far or tone(tint[0], .35), win)
    cobbles(ground, rough, z, W + 1)
    return out


def cobbles(c="#4a4650", rough=.45, z=0.0, w=9, y0=-3.5, y1=26):
    g = N("cob")
    p = g.coord("Object")
    v = g.n("ShaderNodeTexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=g.mapv(p, (6.4, 5.2, 6)), Scale=1.0, Randomness=.55).outputs[0]
    e = g.math("MULTIPLY", v, 6.0, clamp=True); n = g.noise(1.1, 4); k = A(srgb(c))
    col = g.mix(e, tuple(k * .25), g.ramp(g.noise(5, 3), [(.3, tuple(k * .7)), (.7, tuple(np.minimum(1, k * 1.25)))]))
    g.pbr(Base_Color=col, Roughness=g.math("ADD", rough - .18, g.math("MULTIPLY", n, .5)), Specular_IOR_Level=.6, Normal=g.bump(g.math("POWER", e, .5), .8, .03))
    o = plane((0, (y0 + y1) / 2, z), w * 1.6, y1 - y0, g.m, name="cobbles")
    return o


def church(at, s=1.0, c="#2a2030", win="#ffc46a", lit_=True):
    """a square tower with a pear-shaped cap"""
    m = pbr(c, .9, var=.1) if not isinstance(c, bpy.types.Material) else c
    x, y, z = at
    P = [cube((x, y, z + 7 * s), (3.0 * s, 3.0 * s, 14 * s), m, 0), cube((x, y, z + 14.1 * s), (3.4 * s, 3.4 * s, .3 * s), m, 0), lathe([(1.15, 0), (1.15, 2.4), (1.4, 2.6), (1.55, 3.3), (1.2, 4.2), (.55, 4.9), (.35, 5.6), (.42, 6.2), (.10, 7.0), (.04, 9.0)], m, (x, y, z + 14.2 * s), 8)]
    P[-1].scale = (s,) * 3
    if lit_:
        for q in (-1, 1):
            P.append(cube((x + q * .55 * s, y - 1.52 * s, z + 12.3 * s), (.5 * s, .05, 1.8 * s), glow(win, 1.6), 0))
    return P


def skyline(y=30, c="#1a1422", w=44, z=0.0, seed=1, win=None, h=(4, 8), tower=6.0):
    """the city far away: roofs, chimneys and the tower, one flat dark shape"""
    r = np.random.default_rng(seed)
    G, m = Group(), pbr(c, 1.0, spec=0)
    x = -w / 2
    while x < w / 2:
        ww, hh = r.uniform(2.6, 5), r.uniform(*h)
        yy = y + r.uniform(-1.5, 1.5)
        G.box((x + ww / 2, yy, z + hh / 2), (ww, 2, hh), m, 0)
        G.add(pyobj("roof", [(x, yy - 1, z + hh), (x + ww, yy - 1, z + hh), (x + ww / 2, yy - 1, z + hh + ww * .55), (x, yy + 1, z + hh), (x + ww, yy + 1, z + hh), (x + ww / 2, yy + 1, z + hh + ww * .55)], [(0, 1, 2), (5, 4, 3), (0, 2, 5, 3), (1, 4, 5, 2)], m))
        if r.uniform() < .6:
            G.box((x + ww * .75, yy, z + hh + ww * .35), (.4, .4, ww * .5), m, 0)
        if win and r.uniform() < .7:
            for _ in range(2):
                G.box((x + ww * r.uniform(.25, .75), yy - 1.02, z + hh * r.uniform(.4, .8)), (.35, .05, .5), glow(win, 2.0), 0)
        x += ww * r.uniform(.8, 1.0)
    G.done("skyline")
    church((tower, y + 1, z), 1.0, c, win or "#ffc46a", bool(win))


class Mill:
    """a Dutch windmill; the sails turn"""

    def __init__(self, at, s=1.0, rot=0.0, body="#6a4a34", cap_="#4a3024", cloth_="#e6d8b8"):
        e = self.e = link(bpy.data.objects.new("mill", None))
        a = lathe([(1.6, 0), (1.55, .3), (1.25, 2.6), (1.0, 4.6)], pbr(body, .85, bump=(6, .4, .03), var=.18), seg=8)
        b = lathe([(1.18, 4.55), (1.18, 4.75), (1.0, 5.3), (.55, 5.8), (0, 5.95)], pbr(cap_, .8, var=.2), seg=24)
        r_ = lathe([(1.45, 2.2), (1.95, 2.25), (1.95, 2.33), (1.45, 2.33)], wood("#8a6a48", .6, 4), seg=8)
        P = [a, b, r_]
        for k in range(2):
            P.append(cube((.0, -1.02 - .33 * (1 - k), 1.0 + k * 2.4), (.5, .5, .9), pbr("#e8e0cc", .6), .02)); P.append(cube((0, -1.10 - .33 * (1 - k), 1.0 + k * 2.4), (.36, .5, .74), pbr("#20303a", .2), .01))
        for o in P:
            o.parent = e
        h = self.h = link(bpy.data.objects.new("hub", None)); h.parent = e; h.location = (0, -1.35, 5.1)
        w = wood("#5a3c26", .6, 5)
        q = cyl((0, .6, 0), (0, -.15, 0), .14, w, 14); q.parent = h
        for k in range(4):
            t = k * PI / 2
            G = Group(); G.box((0, 0, 1.9), (.10, .08, 3.8), w, 0)
            for i in range(9):
                G.box((.27, 0, .7 + i * .37), (.62, .03, .04), w, 0)
            for x in (.56,):
                G.box((x, 0, 2.2), (.04, .03, 3.1), w, 0)
            G.box((.30, .025, 2.2), (.50, .012, 3.0), pbr(cloth_, .9), 0)
            g = G.done("arm"); g.parent = h; g.rotation_euler = (0, t, 0)
        e.location, e.scale, e.rotation_euler = at, (s,) * 3, (0, 0, rot)

    def key(self, f, a):
        self.h.rotation_euler = (0, a, 0); self.h.keyframe_insert("rotation_euler", frame=f)


def sandbags(x0, x1, y, rows=3, c="#8a7550", seed=1, s=1.0):
    v, t, _ = mesh("sbag", lambda p: ell(p, (0, 0, 0), (.25, .15, .095)) * .7 + .3 * box(p, (0, 0, 0), (.20, .10, .05), .04) - .006 * fbm(p, 9, 2, 5), (-.3, -.2, -.13), (.3, .2, .13), .009)
    m = linen(c, dirt=.4); b = meshobj("sbag", v, t, m); r = np.random.default_rng(seed); first = True
    for j in range(rows):
        x = x0 + (j % 2) * .19 * s
        while x < x1:
            o = b if first else dup(b); first = False
            o.location = (x, y + r.normal(0, .015) + .03 * j, (.085 + j * .128) * s); o.rotation_euler = (r.normal(0, .05), r.normal(0, .05), r.normal(0, .10)); o.scale = (s,) * 3
            x += .375 * s


class Rain:
    def __init__(self, n=150, box_=((-1.6, -.6, 0), (1.6, 3.5, 3.6)), seed=0, c="#a9c4e8", L=.16, v=6.5):
        m = glow(c, 1.1); b = cyl((0, 0, 0), (.006, 0, L), .0016, m, 5); b.visible_shadow = False
        r = np.random.default_rng(seed)
        self.P = [(b if i == 0 else dup(b), r.uniform(size=3)) for i in range(n)]; self.b, self.v = box_, v

    def key(self, f, t):
        (x0, y0, z0), (x1, y1, z1) = self.b
        for o, u in self.P:
            z = (u[2] * (z1 - z0) - self.v * t) % (z1 - z0)
            o.location = (x0 + u[0] * (x1 - x0), y0 + u[1] * (y1 - y0), z0 + z); k = min(1, z / .2, (z1 - z0 - z) / .2)
            o.scale = (1, 1, max(1e-3, k)); o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)


class Confetti:
    def __init__(self, n=90, box_=((-1.3, -.4, .8), (1.3, 2.6, 3.4)), cols=("#f2700c", "#f4f0e6", "#d8402a", "#3f6fc8"), seed=0, s=.022):
        r = np.random.default_rng(seed); self.b = box_; self.P = []
        B_ = [cube((0, 0, -50), (s, s * .6, .0012), pbr(c, .6), 0) for c in cols]
        for i in range(n):
            self.P.append((B_[i] if i < len(B_) else dup(B_[i % len(B_)]), r.uniform(size=3), r.uniform(-5, 5, 3), r.uniform(.45, .9), r.uniform(0, 6)))

    def key(self, f, t):
        (x0, y0, z0), (x1, y1, z1) = self.b
        for o, u, w, v, ph in self.P:
            z = (u[2] * (z1 - z0) - v * t) % (z1 - z0); k = max(1e-3, min(1, z / .2, (z1 - z0 - z) / .2))
            o.location = (x0 + u[0] * (x1 - x0) + .09 * math.sin(2.2 * t + ph), y0 + u[1] * (y1 - y0), z0 + z); o.rotation_euler = tuple(ph + q * t for q in w); o.scale = (k,) * 3
            for c in ("location", "rotation_euler", "scale"):
                o.keyframe_insert(c, frame=f)


def banner(c, w=1.2, h=.8, cols=("#ff8a1e",), seed=0):
    """a flag of plain stripes on a pole: held at the origin, pole along +z. returns (all, wave(t))"""
    e = link(bpy.data.objects.new("banner", None))
    p = cyl((0, 0, -.45), (0, 0, 1.5), .013, wood("#8a6a48", .5, 6), 12); p.parent = e
    O = []
    for i, k in enumerate(cols):
        n = len(cols)
        o = grid(26, 6, lambda u, v: (u * w, .10 * w * u * np.sin(u * 7 + seed), 1.46 - h + (n - 1 - i + v) * h / n - .10 * u * u * h), pbr(k, .85), "flag", thick=.004); o.parent = e
        o.shape_key_add(name="Basis"); q = o.shape_key_add(name="w"); q.slider_min = -1
        co = np.zeros(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get("co", co); co = co.reshape(-1, 3); u = co[:, 0] / w
        co[:, 1] = .10 * w * u * np.cos(u * 7 + seed); q.data.foreach_set("co", co.ravel()); O.append(q)

    def wave(f, t):
        for q in O:
            q.value = math.sin(5 * t + seed); q.keyframe_insert("value", frame=f)
    e.location = c
    return e, wave
