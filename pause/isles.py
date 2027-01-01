"""Islands in the sky, a broken bridge, clouds like clay, water that falls off the edge. And the thing that lives under the bridge."""
from cast import *
from sdf import fbm, noise, ell, cap, box, smin, smax, mesh, length, polycap

ST, ST2, MOSS = "#b7a88e", "#9c8d78", "#5f8f3a"


MV = []  # the knobs that let moss grow


def stone(c="#7d7a80", scale=2.2, rough=.86, dark=.62, moss=None, bump=.5):
    def f():
        g = N("stone"); n = g.noise(scale, 6, rough=.62); col = A(srgb(c)); k = g.ramp(n, [(.28, tuple(col * dark)), (.5, tuple(col)), (.74, tuple(np.minimum(1, col * 1.3)))])
        if moss:
            v = g.t.nodes.new("ShaderNodeValue"); v.outputs[0].default_value = MV0[0]; MV.append(v); up = g.n("ShaderNodeSeparateXYZ", Vector=g.n("ShaderNodeNewGeometry").outputs["Normal"]).outputs[2]; m = g.math("MULTIPLY", g.math("SUBTRACT", up, .35, clamp=True), 2.2, clamp=True); n2 = g.noise(scale * 1.3, 4)
            m = g.math("MULTIPLY", m, g.math("MULTIPLY", g.math("SUBTRACT", g.math("ADD", n2, v.outputs[0]), .66), 16.0, clamp=True)); mc = A(srgb(moss)); k = g.mix(m, k, g.ramp(g.noise(scale * 5, 3), [(.35, tuple(mc * .55)), (.65, tuple(mc))]))
        g.pbr(Base_Color=k, Roughness=rough, Normal=g.bump(n, bump, .05 / scale)); return g.m
    return kit.cached(("pstone", c, scale, rough, dark, moss, bump), f)


MV0 = [.10]  # where it starts: 0 clean, .1 a little, .3 overgrown


def moss_key(f, v):
    for n in MV:
        n.outputs[0].default_value = v; n.outputs[0].keyframe_insert("default_value", frame=f)


def lerpc(a, b, u):
    return tuple(A(srgb(a)) * (1 - u) + A(srgb(b)) * u)


class Air:
    """a painted sky that can go from one day to another evening: key(f, k) with k 0..1, and a `bright` for nights rushing by"""
    DAY = dict(low="#ffe9c0", mid="#7fc4ee", top="#2f7fd0", c1="#ffffff", c2="#a9c8ea", amb="#a8c8f0", sun="#fff0cc")
    DUSK = dict(low="#ffb070", mid="#d07a9a", top="#4a4a9a", c1="#ffc49a", c2="#7a5a9a", amb="#9a86c8", sun="#ffb06a")
    LATE = dict(low="#ff9a5a", mid="#b0608f", top="#2c2f6e", c1="#ffa880", c2="#5a4684", amb="#7c6fb8", sun="#ff9a55")

    def __init__(self, a="DAY", b="DUSK", sun=(-.5, 1.0, .42), e=3.2, amb=.85, sun2=None, e2=None, cover=.50, seed=3.0, gz=.10):
        a, b = getattr(self, a), getattr(self, b); self.a, self.b, self.e, self.e2 = a, b, e, e2 or e; self.s1, self.s2 = Vector(sun).normalized(), Vector(sun2 or sun).normalized()
        w = self.w = bpy.data.worlds.new("sky"); bpy.context.scene.world = w; w.use_nodes = True; g = N.__new__(N); g.m, g.t = None, w.node_tree; g.t.nodes.clear(); out = g.t.nodes.new("ShaderNodeOutputWorld")
        K_ = self.K = g.t.nodes.new("ShaderNodeValue"); B_ = self.B_ = g.t.nodes.new("ShaderNodeValue"); W_ = self.W_ = g.t.nodes.new("ShaderNodeValue"); B_.outputs[0].default_value = 1.0; k = K_.outputs[0]
        v = g.coord("Generated"); z = g.n("ShaderNodeSeparateXYZ", Vector=v).outputs[2]; u = g.math("ADD", g.math("MULTIPLY", z, .9), .12)
        ramp = lambda c: g.ramp(u, [(.05, c["low"]), (.16, lerpc(c["low"], c["mid"], .7)), (.34, c["mid"]), (.80, c["top"])], "EASE"); base = g.mix(k, ramp(a), ramp(b))
        sun_ = g.mix(k, tuple(.5 + .5 * x for x in self.s1), tuple(.5 + .5 * x for x in self.s2)); sv = g.n("ShaderNodeVectorMath", {"operation": "MULTIPLY_ADD"}); g.t.links.new(sun_, sv.inputs[0]); sv.inputs[1].default_value = (2, 2, 2); sv.inputs[2].default_value = (-1, -1, -1)
        dt = g.n("ShaderNodeVectorMath", {"operation": "DOT_PRODUCT"}); g.t.links.new(v, dt.inputs[0]); nv = g.n("ShaderNodeVectorMath", {"operation": "NORMALIZE"}); g.t.links.new(sv.outputs[0], nv.inputs[0]); g.t.links.new(nv.outputs[0], dt.inputs[1]); d = dt.outputs["Value"]
        q = g.mapv(v, (1.5, 1.5, 4.6), loc=(seed, seed * 1.7, 0)); ad = g.n("ShaderNodeVectorMath", {"operation": "ADD"}); cx = g.n("ShaderNodeCombineXYZ"); g.t.links.new(W_.outputs[0], cx.inputs[0]); g.t.links.new(q, ad.inputs[0]); g.t.links.new(cx.outputs[0], ad.inputs[1]); q = ad.outputs[0]
        n = g.n("ShaderNodeTexNoise", Vector=q, Scale=1.5, Detail=5, Roughness=.50, Distortion=.35).outputs[0]; l2 = g.n("ShaderNodeTexNoise", Vector=g.mapv(q, loc=(0, 0, .13)), Scale=1.5, Detail=5, Roughness=.50, Distortion=.35).outputs[0]
        m = g.ramp(n, [(cover, "#000000"), (cover + .11, "#ffffff")], "EASE"); sh = g.math("ADD", .5, g.math("MULTIPLY", g.math("SUBTRACT", n, l2), 5.0), clamp=True); c = g.mix(sh, g.mix(k, a["c2"], b["c2"]), g.mix(k, a["c1"], b["c1"])); col = g.mix(m, base, c)
        gl = g.math("MULTIPLY", g.math("POWER", g.math("MAXIMUM", d, 0.0), 22.0), .55); col = g.mix(gl, col, g.mix(k, a["sun"], b["sun"])); di = g.math("MULTIPLY", g.math("SUBTRACT", d, .9972), 900.0, clamp=True); col = g.mix(di, col, "#fff6dc")
        bg = g.n("ShaderNodeBackground", Color=col, Strength=g.math("MULTIPLY", B_.outputs[0], g.math("ADD", 1.0, g.math("MULTIPLY", di, 3.0)))); b2 = g.n("ShaderNodeBackground", Color=g.mix(k, a["amb"], b["amb"]), Strength=g.math("MULTIPLY", B_.outputs[0], amb))
        mx = g.n("ShaderNodeMixShader"); g.set(mx, "0", g.n("ShaderNodeLightPath").outputs["Is Camera Ray"]); g.t.links.new(b2.outputs[0], mx.inputs[1]); g.t.links.new(bg.outputs[0], mx.inputs[2]); g.t.links.new(mx.outputs[0], out.inputs[0]); w.light_settings.distance = 5.0
        self.L = light("SUN", (0, 0, 10), (0, 0, 0), e, a["sun"], .035); self.key(0, 0.0)

    def key(self, f, k=0.0, bright=1.0, drift=0.0, spin=0.0):
        self.K.outputs[0].default_value = k; self.B_.outputs[0].default_value = max(.12, bright); self.W_.outputs[0].default_value = drift
        for n in (self.K, self.B_, self.W_):
            n.outputs[0].keyframe_insert("default_value", frame=f)
        d = self.s1.lerp(self.s2, k).normalized(); d = (Matrix.Rotation(spin, 3, "Y") @ d); o = self.L; o.rotation_mode = "QUATERNION"; q = d.to_track_quat("Z", "Y")
        if o.rotation_quaternion.dot(q) < 0: q.negate()
        o.rotation_quaternion = q; o.keyframe_insert("rotation_quaternion", frame=f); o.data.energy = (self.e + (self.e2 - self.e) * k) * bright * max(0, min(1, d.z * 6)); o.data.keyframe_insert("energy", frame=f); o.data.color = lerpc(self.a["sun"], self.b["sun"], k); o.data.keyframe_insert("color", frame=f)


# --------------------------------------------------------------------------------------------- clouds, land
def cloud_bases(c="#fff8f2", e="#ffd9c8", es=.10):
    k = pbr(c, .95, sheen=.3).copy(); b = k.node_tree.nodes.get("Principled BSDF") or next(n for n in k.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Emission Color"].default_value = (*srgb(e), 1); b.inputs["Emission Strength"].default_value = es; k.cycles.emission_sampling = "NONE"; B_ = []
    for s in range(4):
        r = np.random.default_rng(s + 20); S_ = [(A((r.normal(0, .62), r.normal(0, .40), r.uniform(0, .30))), r.uniform(.30, .52)) for _ in range(11)] + [(A((r.uniform(-1.3, 1.3), r.normal(0, .3), .05)), r.uniform(.20, .34)) for _ in range(8)]
        def f(p):
            d = np.full(len(p), 9.0)
            for c_, q in S_:
                d = smin(d, length(p - c_) - q, .05)
            return smax(d, -(p[:, 2] + .16), .10) - .022 * fbm(p, 5.5, 2, s)
        v, t, _ = mesh("pcloud%d" % s, f, (-2.0, -1.5, -.35), (2.0, 1.5, 1.05), .045); o = meshobj("cloud", v, t, k); o.location = (0, 0, -900); o.visible_shadow = False; B_.append(o)
    return B_


def cloudsea(z=-26, n=150, r0=12, r1=170, seed=1, arc=(-PI, PI), y=0.0, s=(7, 15), floor=True, c="#fff8f2", e="#ffd9c8", es=.10, hi=14):
    """a floor of clouds, and a few high ones"""
    r = np.random.default_rng(seed); B_ = cloud_bases(c, e, es); O_ = []
    for i in range(n):
        a = r.uniform(*arc); q = r0 + (r1 - r0) * r.uniform() ** .75; k = r.uniform(*s) * (.65 + .9 * q / r1); o = dup(B_[i % 4], (q * math.sin(a), y + q * math.cos(a), z + r.uniform(-2.5, 1.5)), (0, 0, r.uniform(0, 6.28)), (k, k, k * r.uniform(.55, .85))); O_.append(o)
    for i in range(hi):
        a = r.uniform(*arc); q = r.uniform(70, r1); k = r.uniform(5, 11); O_.append(dup(B_[i % 4], (q * math.sin(a), y + q * math.cos(a), r.uniform(4, 34)), (0, 0, r.uniform(-.4, .4)), (k * 1.5, k, k * .55)))
    if floor:
        o = plane((0, y, z - 3.0), 800, 800, pbr(e, .95)); o.visible_shadow = False
    return O_


def land_mat(grass="#6fae3c", rock=ST2):
    def f():
        g = N("land"); up = g.n("ShaderNodeSeparateXYZ", Vector=g.n("ShaderNodeNewGeometry").outputs["Normal"]).outputs[2]; n = g.noise(1.1, 5, rough=.6); n2 = g.noise(.35, 3)
        ro = A(srgb(rock)); col = g.ramp(n, [(.28, tuple(ro * .50)), (.5, tuple(ro)), (.75, tuple(np.minimum(1, ro * 1.35)))]); gr = A(srgb(grass)); gc = g.ramp(n2, [(.3, tuple(gr * .62)), (.55, tuple(gr)), (.75, tuple(np.minimum(1, gr * A((1.5, 1.25, .9)))))])
        m = g.math("MULTIPLY", g.math("SUBTRACT", g.math("ADD", up, g.math("MULTIPLY", g.math("SUBTRACT", n, .5), .7)), .55), 6.0, clamp=True); g.pbr(Base_Color=g.mix(m, col, gc), Roughness=.92, Normal=g.bump(n, .7, .25)); return g.m
    return kit.cached(("land", grass, rock), f)


def isle_base(s=0):
    """radius about 1, flat on top at z = 0, hanging down in steps"""
    def f(p):
        r = np.hypot(p[:, 0], p[:, 1]); a = np.arctan2(p[:, 1], p[:, 0]); z = p[:, 2]; w = 1.0 + .16 * np.sin(2 * a + s) + .10 * np.sin(3 * a + 2.3 * s) + .05 * np.sin(7 * a + s)
        u = np.clip(-z / (1.5 + .25 * s % .5), 0, 1); R_ = w * (1 - u) ** .62 * (1 + .10 * np.sin(z * 15 + 2 * np.sin(3 * a)) * (u > .03)); d = (r - R_) * .62; top = z - .035 * np.cos(r * 2.2) - .03 * noise(p * 3.0, 1.0, s)
        return smax(d - .07 * fbm(p, 3.2, 3, s + 4), top, .05)
    v, t, _ = mesh("pisle3_%d" % s, f, (-1.5, -1.5, -1.9), (1.5, 1.5, .25), .035); o = meshobj("isle", v, t, land_mat()); o.location = (0, 0, -900); return o


_B = {}


def base_(k, fn):
    try:
        _B[k].name; return _B[k]
    except Exception:
        _B[k] = fn(); _B[k].location = (0, 0, -900); return _B[k]


def puffy(s=0):
    """a tree: three green clouds on a stick"""
    def mk():
        r = np.random.default_rng(s); S_ = [(A((r.normal(0, .34), r.normal(0, .34), 1.35 + r.uniform(0, .75))), r.uniform(.32, .52)) for _ in range(9)]
        def f(p):
            d = np.full(len(p), 9.0)
            for c, q in S_:
                d = smin(d, length(p - c) - q, .05)
            return d - .035 * fbm(p, 7, 2, s)
        v, t, _ = mesh("ptree%d" % s, f, (-1.5, -1.5, .6), (1.5, 1.5, 2.9), .05); o = meshobj("crown", v, t, pbr(("#4f9a3a", "#6cab3e", "#3f8a48")[s % 3], .9, bump=(9, .6, .05), var=.25)); return join([o, cyl((0, 0, -.1), (.05, 0, 1.3), .10, wood("#6b4426", .8, 4), 10, r2=.06)], "puffy")
    return base_(("tree", s), mk)


def isle(at, r=8.0, seed=0, trees=6, ruin=False, fall_=None, rot=None):
    """an island; fall_: (angle, width, drop) of a waterfall"""
    q = np.random.default_rng(seed + 9); b = base_(("isle", seed % 3), lambda: isle_base(seed % 3)); rot = q.uniform(0, 6.28) if rot is None else rot; o = dup(b, at, (0, 0, rot), (r, r, r * q.uniform(.85, 1.15))); O_ = [o]
    for k in range(trees):
        a, d = q.uniform(0, 6.28), r * .78 * q.uniform(.15, 1) ** .5; t = q.uniform(.8, 1.5) * (1 + r / 30); O_.append(dup(puffy(k % 3), (at[0] + d * math.cos(a), at[1] + d * math.sin(a), at[2] - .02 * r), (0, 0, a), t))
    if ruin:
        m = stone(ST, 2.2, moss=MOSS)
        for k in range(5):
            a = 1.25 * k + seed; h = q.uniform(1.5, 4.5); O_.append(cyl((at[0] + r * .42 * math.cos(a), at[1] + r * .42 * math.sin(a), at[2] - .2), (at[0] + r * .42 * math.cos(a), at[1] + r * .42 * math.sin(a), at[2] + h), .34, m, 14, r2=.30)); O_.append(cube((at[0] + r * .42 * math.cos(a), at[1] + r * .42 * math.sin(a), at[2] + h + .12), (.95, .95, .28), m, .04, (0, 0, a)))
    W_ = None
    if fall_:
        a, w, L = fall_; W_ = Falls((at[0] + r * .99 * math.cos(a), at[1] + r * .99 * math.sin(a), at[2] + .02), a, w, L)
    return O_, W_


class Falls:
    """water going over an edge: a few round curtains with white running down them"""
    mats = {}

    def __init__(self, at, a, w=2.0, L=18.0, sp=.9, fade=True):
        g = N("falls"); v = g.coord("Object"); self.v = g.t.nodes.new("ShaderNodeValue"); cb = g.n("ShaderNodeCombineXYZ"); g.t.links.new(self.v.outputs[0], cb.inputs[2]); ad = g.n("ShaderNodeVectorMath", {"operation": "ADD"}); g.t.links.new(v, ad.inputs[0]); g.t.links.new(cb.outputs[0], ad.inputs[1]); self.sp = sp
        n = g.n("ShaderNodeTexNoise", Vector=g.mapv(ad.outputs[0], (2.6, 2.6, .28)), Scale=1.0, Detail=3).outputs[0]; z = g.n("ShaderNodeSeparateXYZ", Vector=v).outputs[2]; al = g.ramp(g.math("DIVIDE", g.math("MULTIPLY", z, -1.0), L), [(0, "#ffffff"), (.55, "#d8d8d8"), (1.0, "#000000" if fade else "#ffffff")])
        col = g.ramp(n, [(.36, "#7fc0e0"), (.50, "#cfeaf6"), (.60, "#ffffff")]); e = g.n("ShaderNodeBsdfDiffuse", Color=col); em = g.n("ShaderNodeEmission", Color=col, Strength=.35); s = g.n("ShaderNodeAddShader"); g.t.links.new(e.outputs[0], s.inputs[0]); g.t.links.new(em.outputs[0], s.inputs[1])
        m = g.n("ShaderNodeMixShader", Fac=g.math("MULTIPLY", al, g.math("ADD", .55, g.math("MULTIPLY", n, .8)), clamp=True)); g.t.links.new(g.n("ShaderNodeBsdfTransparent").outputs[0], m.inputs[1]); g.t.links.new(s.outputs[0], m.inputs[2]); g.t.links.new(m.outputs[0], g.out.inputs[0]); g.m.cycles.emission_sampling = "NONE"
        nx, nz = 40, 26; V = []; c, s_ = math.cos(a), math.sin(a)
        for j in range(nz):
            u = j / (nz - 1); z_ = -L * u ** 1.25; out = .55 * (1 - math.exp(-5 * u)) * (1 + .12 * w) + .05 * w
            for i in range(nx):
                x = (i / (nx - 1) - .5) * w * (1 - .12 * u); o = out - .45 + .16 * abs(math.sin(3.2 * x + 1.1)) + .10 * math.cos(6.1 * x); z1 = z_ if j else .12; V.append((o * c - x * s_, o * s_ + x * c, z1))
        I = [(j * nx + i, j * nx + i + 1, (j + 1) * nx + i + 1, (j + 1) * nx + i) for j in range(nz - 1) for i in range(nx - 1)]; self.o = meshobj("falls", A(V), A(I), g.m); self.o.location = at; self.o.visible_shadow = False

    def key(self, f, t):
        self.v.outputs[0].default_value = t * 9.0 * self.sp * .9; self.v.outputs[0].keyframe_insert("default_value", frame=f)


# --------------------------------------------------------------------------------------------------- bridge
def span(L=7.2, W=3.4, seed=0, broken=0.0):
    """one arch of the bridge, y from 0 to L, road at z = 0"""
    def mk():
        r = np.random.default_rng(seed); G = Group(); m = [stone(c, 1.6, moss=MOSS) for c in (ST, ST2, "#c6b699")]; rows = int(L / .9)
        for j in range(rows):
            xs = np.sort(r.uniform(-.5, .5, 2)) * W * .6; E_ = [-W / 2, *xs, W / 2]
            for a, b in zip(E_, E_[1:]):
                if b - a > .12:
                    G.box(((a + b) / 2, (j + .5) * L / rows, -.11 + r.uniform(-.018, .018)), (b - a - .035, L / rows - .035, .24), m[r.integers(3)], .035, (r.uniform(-.008, .008), r.uniform(-.008, .008), 0))
        for s in (-1, 1):
            G.box((s * (W / 2 + .22), L / 2, -.10), (.52, L, .50), m[1], .05); y = 0.0
            while y < L - .2:
                l = r.uniform(.7, 1.2); l = min(l, L - y); h = r.choice([.42, .52, .60, .30]) * (1 if r.uniform() > .12 else .3); G.box((s * (W / 2 + .24), y + l / 2, .14 + h / 2), (.40 + r.uniform(-.03, .03), l - .04, h), m[r.integers(3)], .05, (0, 0, r.uniform(-.03, .03))); y += l
            G.box((s * (W / 2 + .24), .30, .52), (.58, .58, 1.10), m[2], .05); G.box((s * (W / 2 + .24), .30, 1.12), (.74, .74, .16), m[0], .04)
        for j in range(13):  # the arch under it
            a = PI * (j + .5) / 13; G.box((0, L / 2 - (L / 2 - .5) * math.cos(a), -2.9 + 2.5 * math.sin(a)), (W + .7, .95, .55), m[j % 3], .05, (-(a - PI / 2) * .9, 0, 0))
        for y in (0, L):
            G.box((0, y, -3.6), (W + .5, 1.3, 6.6), m[1], .06)
        return G.done("span")
    return base_(("span", L, W, seed), mk)


def bridge(y0, n, L=7.2, seed=0, z=0.0, x=0.0):
    O_ = []
    for k in range(n):
        b = span(L, seed=(k + seed) % 3); o = dup(b, (x, y0 + k * L, z)); O_.append(o)
    for s in range(3):
        if ("span", L, 3.4, s) in _B:
            _B[("span", L, 3.4, s)].location.z = -900
    return O_


def rubble(n, at, R_=(1.5, 1.0), seed=0, s=(.10, .5), m=None):
    r = np.random.default_rng(seed); m = m or stone(ST2, 2, moss=MOSS)
    return [cube((at[0] + r.normal(0, R_[0]), at[1] + r.normal(0, R_[1]), at[2]), (k, k * r.uniform(.7, 1.3), k * r.uniform(.5, .9)), m, k * .12, tuple(r.uniform(-.5, .5, 3))) for k in r.uniform(*s, n)]


def sparkle(s=.16):
    """what you run for in this game: a little sun in a paper lantern"""
    g_ = glow("#ffc23a", 5.5); f = pbr("#b8641a", .5); P = [lathe([(0, -s), (s * .55, -s * .8), (s * .92, 0), (s * .55, s * .8), (0, s)], g_, seg=8), cyl((0, 0, s * .9), (0, 0, s * 1.15), s * .30, f, 10), cyl((0, 0, -s * .9), (0, 0, -s * 1.1), s * .30, f, 10)]
    return bundle(P, "spark")


# --------------------------------------------------------------------------------------------- what lives below
class Serpent:
    """as long as the bridge and older. carved rings, moss, amber light in the joints"""

    def __init__(self, n=34, r=1.5, ivy=0, seed=0, gap=1.30):
        self.n, self.r, self.gap = n, r, gap * r; m, m2, am = stone("#7f8a86", 1.6, moss="#4f8040", dark=.5), stone("#5f6b6a", 2.0, dark=.5), glow("#ff9a2a", 5.0); G = Group()
        G.add(lathe([(.2 * r, -.62 * r), (.80 * r, -.60 * r), (.97 * r, -.48 * r), (r, -.20 * r), (.95 * r, -.14 * r), (.95 * r, .14 * r), (r, .20 * r), (.95 * r, .48 * r), (.78 * r, .58 * r), (.2 * r, .60 * r)], m, seg=40))
        for k in range(16):
            a = 2 * PI * k / 16; G.add(cube((.985 * r * math.cos(a), .985 * r * math.sin(a), 0), (.13 * r, .24 * r, .20 * r), m2, .02 * r, (0, 0, a)))
        for k, h in ((-1, .30), (0, .52), (1, .30)):  # the crest on its back (+y)
            a = PI / 2 + .42 * k; c, s = math.cos(a), math.sin(a); v = [(-.10 * r, -.34 * r), (.10 * r, -.34 * r), (.10 * r, .20 * r), (-.10 * r, .20 * r)]; B_ = [(c * r * .93 - s * x, s * r * .93 + c * x, z) for x, z in v]; t = (c * r * (1 + h), s * r * (1 + h), .30 * r); q = pyobj("fin", B_ + [t], [(0, 1, 2, 3), (0, 4, 1), (1, 4, 2), (2, 4, 3), (3, 4, 0)], m); bevel(q, .03 * r, 2); G.append(q)
        G.add(lathe([(.68 * r, -.72 * r), (.74 * r, -.66 * r), (.68 * r, -.60 * r)], am, seg=36)); b = G.done("ring"); b.location = (0, 0, -900); self.S = [dup(b) for _ in range(n)]; self.iv = []
        if ivy:
            q = np.random.default_rng(seed + 3); lf = pbr("#4f9a34", .7, var=.3); l0 = lathe([(0, -.14), (.13, -.02), (.10, .09), (0, .20)], lf, seg=8); l0.scale = (1, .25, 1); fl = ell_(.07, pbr("#ffe9f4", .7)); fl.location = (0, 0, .18); lb = join([l0], "leaf"); lb.location = (0, 0, -900); bpy.data.objects.remove(fl)
            for k in range(ivy):
                i = int(q.integers(0, min(n, 9))); a = q.uniform(0, 6.28); e = dup(lb); e.parent = self.S[i]; z = q.uniform(-.5, .5) * r; w = a + .5 * math.sin(z * 2); M = T(1.04 * r * math.cos(w), 1.04 * r * math.sin(w), z) @ R(0, 0, w) @ R(0, PI / 2, 0) @ R(q.uniform(-.5, .5), q.uniform(-.4, .4), q.uniform(0, 6.28)); self.iv.append((e, M, q.uniform(.7, 1.6), q.uniform(0, .6)))
        self.head(m, m2, am)

    def head(self, m, m2, am):
        r = self.r; top = lambda p: self.skull(p / r) * r; v, t, _ = mesh("serp5_%.2f" % r, top, (-1.5 * r, -3.0 * r, -1.0 * r), (1.5 * r, 1.0 * r, 1.9 * r), .050 * r); P = [meshobj("skull", v, t, m)]
        for s in (-1, 1):
            e = ell_(1.0, glow("#ffb02a", 9)); e.scale = (.10 * r, .17 * r, .13 * r); e.location = (s * .70 * r, -1.10 * r, .52 * r); P.append(e); pu = ell_(1.0, pbr("#1a0a04", .3)); pu.scale = (.05 * r, .035 * r, .12 * r); pu.location = (s * .775 * r, -1.15 * r, .52 * r); P.append(pu)
            for y, h in ((-2.52, .34), (-2.20, .25), (-1.85, .30), (-1.5, .24), (-1.15, .20)):
                P.append(cyl((s * (.50 + .10 * (y + 2.5)) * r, y * r, .16 * r), (s * (.47 + .10 * (y + 2.5)) * r, (y - .05) * r, -h * r), .105 * r, pbr("#efe2c4", .5, var=.1), 12, r2=.008 * r))
            for k, (x, z, l) in enumerate(((.60, .95, 1.5), (.86, .55, 1.0))):
                a0 = Vector((s * x * r, -.30 * r, z * r)); a1 = a0 + Vector((s * .22 * r, .55 * l * r, .25 * l * r)); a2 = a1 + Vector((s * .02 * r, .45 * l * r, .45 * l * r)); P += [cyl(a0, a1, .19 * r, m2, 16, r2=.14 * r), cyl(a1, a2, .14 * r, m2, 16, r2=.015 * r), ]
                q = ell_(.14 * r, m2); q.location = a1; P.append(q)
        for s in (-.17, .17):
            P.append(cyl((s * r, -2.70 * r, .34 * r), (s * r * 1.3, -2.55 * r, .36 * r), .055 * r, pbr("#1a0a04", .8), 12))
        self.h = bundle(P, "skull"); v, t, _ = mesh("serpj5_%.2f" % r, lambda p: self.jawf(p / r) * r, (-1.3 * r, -2.9 * r, -.9 * r), (1.3 * r, .5 * r, .5 * r), .050 * r); J_ = [meshobj("jaw", v, t, m)]
        for s in (-1, 1):
            for y, h in ((-2.36, .30), (-2.02, .22), (-1.67, .26), (-1.32, .20)):
                J_.append(cyl((s * (.44 + .10 * (y + 2.4)) * r, y * r, -.08 * r), (s * (.42 + .10 * (y + 2.4)) * r, (y - .03) * r, h * r), .085 * r, pbr("#efe2c4", .5, var=.1), 12, r2=.008 * r))
        th = ell_(1.0, am); th.scale = (.52 * r, .25 * r, .36 * r); th.location = (0, -.42 * r, -.02 * r); P2 = [th]; th.parent = self.h; self.j = bundle(J_, "jaw"); self.j.parent = self.h
        self.l = light("POINT", (0, -1.5 * r, 0), (0, 0, 0), 0, "#ff9a3a", .5); self.l.parent = self.h

    @staticmethod
    def skull(p):
        q = np.abs(p[:, 0]); w = np.stack([q, p[:, 1], p[:, 2]], -1)
        d = ell(p, (0, -.35, .42), (1.02, .95, .78)); d = smin(d, box(p, (0, -1.55, .26), (.46, 1.08, .20), .18), .30); d = smin(d, ell(p, (0, -2.35, .30), (.56, .42, .30)), .18)
        d = smin(d, polycap(w, [A((.34, -1.95, .46)), A((.62, -1.25, .74)), A((.72, -.60, .92))], [.10, .17, .12], .05), .08); d = smin(d, cap(p, (0, -2.1, .52), (0, -.2, 1.16), .09, .14), .10)
        d = smax(d, -ell(w, (.74, -1.12, .50), (.17, .24, .18)), .05); d = smin(d, ell(w, (.78, -.55, .18), (.24, .36, .30)), .12); d = smax(d, -box(p, (0, -1.5, -.35), (.36, 1.1, .36), .12), .10); d = smax(d, -(p[:, 2] + .16 + .28 * np.clip(p[:, 1] + .6, 0, 1)), .06)
        g = np.abs(((p[:, 1] * 2.2 + 1.3 * q) % 1) - .5); return d - .012 * np.clip(.16 - g, 0, 1) / .16 * -1 - .018 * fbm(p, 5, 3, 3)

    @staticmethod
    def jawf(p):
        q = np.abs(p[:, 0]); w = np.stack([q, p[:, 1], p[:, 2]], -1); d = polycap(w, [A((.66, .05, -.10)), A((.56, -1.1, -.30)), A((.40, -2.2, -.26)), A((0, -2.5, -.24))], [.22, .20, .18, .18], .08)
        d = smin(d, box(p, (0, -1.25, -.38), (.42, 1.15, .05), .06), .12); d = smin(d, cap(p, (0, -2.4, -.34), (0, -2.52, -.66), .12, .05), .08); return d - .018 * fbm(p, 5, 3, 8)

    def key(self, f, path, s, jaw=0.0, roll=None, light_=1.0, look_=None, ivy=0.0, nod=0.0):
        """path(s) -> point; its nose end is at s, the body at s - k*gap. ivy 0..1 how grown over"""
        pt = lambda q: Vector(path(q)); prev = None; up0 = Vector((0, 0, 1))
        def frame_(q):
            p, a = pt(q), (pt(q + .25) - pt(q - .25)).normalized(); u = up0 - up0.dot(a) * a
            if u.length < .15: u = Vector((0, 1, 0)) - a.y * a
            u.normalize(); return p, a, u
        p, a, u = frame_(s)
        if look_ is not None: a = (a * .25 + (Vector(look_) - p).normalized()).normalized(); u = (up0 - up0.dot(a) * a).normalized()
        y = -a; x = y.cross(u); M = Matrix((x, y, u)).transposed().to_4x4(); M.translation = p; M = M @ R(nod, 0, 0); put(self.h, M, f); put(self.j, T(0, .05 * self.r, -.05 * self.r) @ R(.02 + jaw * .95, 0, 0) @ T(0, -.05 * self.r, .05 * self.r), f)
        for k, o in enumerate(self.S):
            p, a, u = frame_(s - (k + .62) * self.gap); z = a; x = u.cross(z).normalized(); M = Matrix((x, u, z)).transposed().to_4x4(); M.translation = p; tp = min(1.0, .25 + .75 * (self.n - k) / (self.n * .45)) * (.93 if k == 0 else 1); put(o, M @ Matrix.Scale(tp, 4), f); o.keyframe_insert("scale", frame=f)
        self.l.data.energy = 260 * light_ * (.3 + jaw) * self.r ** 2; self.l.data.keyframe_insert("energy", frame=f)
        for e, M, k, d in self.iv:
            q = max(1e-4, k * smooth((ivy * 1.6 - d))); e.matrix_basis = M @ Matrix.Scale(q, 4); e.keyframe_insert("scale", frame=f)
            if f <= 1: e.keyframe_insert("location", frame=f); e.keyframe_insert("rotation_euler", frame=f)


def spline(P, closed=False):
    """a smooth path through points, by length"""
    P = A(P); n = 24; S_ = []
    for i in range(len(P) - 1):
        a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]
        for k in range(n):
            t = k / n; S_.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    S_ = A([*S_, P[-1]]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(S_, axis=0), axis=1))]
    def f(s):
        if s < 0: v = (S_[1] - S_[0]) / np.linalg.norm(S_[1] - S_[0]); return S_[0] + v * s
        if s > L[-1]: v = (S_[-1] - S_[-2]) / np.linalg.norm(S_[-1] - S_[-2]); return S_[-1] + v * (s - L[-1])
        return A([np.interp(s, L, S_[:, k]) for k in range(3)])
    f.L = float(L[-1]); return f


class Kite:
    """a paper glider as wide as a room, two colours, a wooden bar to hang from. origin: the middle of the bar; it flies to +y"""

    def __init__(self, c="#f4e3c0", c2="#e8503a", w=3.4):
        a, b, wd = linen(c, dirt=.1), linen(c2, dirt=.1), wood("#8f5a30", .5, 6); P = []; z = .95
        for s in (-1, 1):
            V = [(0, 1.5, z + .10), (s * w * .5, .55, z + .42), (s * w, -.45, z + .30), (s * w * .52, -.30, z + .25), (0, -.75, z + .02), (s * w * .25, .1, z + .36)]
            for m, F_ in ((a, [(0, 1, 5), (0, 5, 4)]), (b, [(1, 2, 3), (1, 3, 5), (5, 3, 4)])):
                o = pyobj("sail", V, [f if s > 0 else f[::-1] for f in F_], m); q = o.modifiers.new("s", "SOLIDIFY"); q.thickness = .025; P.append(o)
            P += [cyl((0, 1.5, z + .10), (s * w * .5, .55, z + .42), .022, wd, 8), cyl((s * w * .5, .55, z + .42), (s * w, -.45, z + .30), .018, wd, 8), cyl((s * .42, 0, 0), (s * .30, .2, z + .25), .014, wd, 8), cyl((s * .42, 0, 0), (s * .05, 1.2, z + .1), .010, wd, 8)]
        P += [cyl((-.62, 0, 0), (.62, 0, 0), .018, wd, 14), cyl((0, 1.55, z + .1), (0, -.8, z + .02), .026, wd, 10)]
        self.t = [dup(x) for x in []]; self.e = bundle(P, "kite")

    def key(self, f, M):
        put(self.e, M, f)
