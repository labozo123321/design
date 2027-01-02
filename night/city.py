"""A street at two in the morning: brick, fire escapes, wet tarmac, windows that listen to the music, and an alley that goes nowhere."""
import os, sys
HEREN = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HEREN)
import script, groove
sys.path += [os.path.join(HEREN, "../pause"), os.path.join(HEREN, "../extra")]
from acts import *          # the people, the faces, the running
import importlib.util
_s = importlib.util.spec_from_file_location("town", os.path.join(HEREN, "../extra/town.py")); _t = importlib.util.module_from_spec(_s); sys.modules["town"] = _t; _s.loader.exec_module(_t)
Car, text, wheel, walk = _t.Car, _t.text, _t.wheel, _t.walk
from troops import cap_flat, capmesh, neckcloth, gloves, tf_of, sig_of


class Box:
    """many boxes, one mesh"""
    F = A([(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)])
    V = A([(-1, -1, -1), (1, -1, -1), (1, 1, -1), (-1, 1, -1), (-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)]) / 2

    def __init__(self): self.v, self.f = [], []

    def add(self, c, s, rot=None):
        q = self.V * A(s); q = q @ A(R(*rot).to_3x3()).T if rot else q; self.f.append(self.F + 8 * len(self.v)); self.v.append(q + A(c)); return self

    def bar(self, a, b, w):
        """a square bar from a to b"""
        a, b = A(a, float), A(b, float); d = b - a; L = np.linalg.norm(d); z = d / L; x = np.cross(z, (0, 0, 1) if abs(z[2]) < .9 else (1, 0, 0)); x /= np.linalg.norm(x); y = np.cross(z, x)
        q = self.V * A((w, w, L)); self.f.append(self.F + 8 * len(self.v)); self.v.append(q @ np.stack([x, y, z]) + (a + b) / 2); return self

    def done(self, name, mat, bev=0):
        if not self.v: return None
        o = meshobj(name, np.concatenate(self.v), np.concatenate(self.f), mat, smooth=False)
        if bev: bevel(o, bev, 2)
        return o


class Lamp:
    """a colour that can be turned up and down while the film runs"""

    def __init__(self, name, c="#ffffff", s=0.0, sample=False):
        g = N(name); self.e = g.n("ShaderNodeEmission", Color=c, Strength=s); g.t.links.new(self.e.outputs[0], g.out.inputs[0]); self.m = g.m; self.m.cycles.emission_sampling = "AUTO" if sample else "NONE"; self.t = g.t

    def key(self, f, s, c=None):
        self.e.inputs[1].default_value = s; self.e.inputs[1].keyframe_insert("default_value", frame=f)
        if c is not None: self.e.inputs[0].default_value = (*c, 1); self.e.inputs[0].keyframe_insert("default_value", frame=f)


NWIN = 6  # 0 always lit, 1-3 a note each, 4 drums, 5 only in the full song


def wet():
    """tarmac after rain: mostly rough, in places a mirror"""
    def f():
        g = N("wet"); n = g.noise(.55, 3); q = g.ramp(n, [(.44, "#000000"), (.56, "#ffffff")], "EASE"); fine = g.noise(38, 3)
        ro = g.math("SUBTRACT", .46, g.math("MULTIPLY", q, .40)); bumpy = g.n("ShaderNodeBump", Height=fine, Strength=g.math("SUBTRACT", .45, g.math("MULTIPLY", q, .42)), Distance=.010).outputs[0]
        g.pbr(Base_Color=g.mix(q, "#1b1c22", "#08090c"), Roughness=ro, Normal=bumpy, Specular_IOR_Level=.75); return g.m
    return cached(("wet",), f)


def house(kind, W_):
    """one front, five metres wide, facing +x at x = 0. returns its parts, to be copied"""
    r = np.random.default_rng(kind * 7 + 3); w = 4.9; h = (9.4, 11.8, 8.2, 13.2, 10.4)[kind]; c = ("#8a4a3a", "#5d5668", "#96604a", "#6e564c", "#4f6074")[kind]
    P = [cube((-2.5, 0, h / 2), (5.0, w, h), bricks(c, "#2b272c", 1.0, .9, .42, .14, axis="x"), 0)]
    tr, dk, ir, gl = Box(), Box(), Box(), Box(); L = [Box() for _ in range(NWIN)]
    tr.add((.08, 0, h - .1), (.36, w + .05, .34)); tr.add((.05, 0, h - .55), (.18, w, .12)); tr.add((.06, 0, 3.12), (.20, w, .16))
    for k in range(11): tr.add((.14, -w / 2 + .25 + k * (w - .5) / 10, h - .36), (.16, .12, .16))
    shop = kind in (0, 2, 4)
    if shop:
        tr.add((.03, 0, 1.5), (.10, w * .92, 2.9)); dk.add((.07, -.75, 1.55), (.06, 2.5, 2.0)); dk.add((.07, 1.45, 1.25), (.06, .95, 2.35)); ir.add((.55, 0, 2.72), (1.1, w * .9, .05), (0, .35, 0))
        for k in range(14): ir.add((.11, -.75, .62 + k * .145), (.03, 2.5, .03))  # the shutter is down
    else:
        for k in range(4): tr.add((.9 - k * .28, 1.2, .15 + k * .22), (.30 + 0, 1.3, .22))
        dk.add((.03, 1.2, 2.0), (.10, 1.0, 2.2)); tr.add((.06, 1.2, 3.0), (.3, 1.3, .12)); gl.add((.04, -.9, 1.7), (.08, 1.5, 1.4)); tr.add((.08, -.9, .95), (.24, 1.7, .10))
    nf = int((h - 3.9) / 1.75)
    for fl in range(nf):
        for i in range(3):
            y, z = (i - 1) * 1.5, 4.25 + fl * 1.75; u = r.uniform(); g = 0 if u < .07 else 1 + int(r.integers(3)) if u < .52 else 4 if u < .78 else 5
            L[g].add((.02, y, z), (.08, .78, 1.10)); tr.add((.07, y, z - .62), (.22, 1.0, .10)); tr.add((.05, y, z + .66), (.16, 1.0, .14)); dk.add((.075, y, z), (.03, .05, 1.1)); dk.add((.075, y, z + .02), (.03, .78, .05))
            if r.uniform() < .18: ir.add((.28, y, z - .42), (.44, .58, .36))
    if kind in (1, 3):  # fire escape
        for fl in range(nf):
            z = 3.45 + fl * 1.75; ir.add((.55, -.75, z), (1.0, 2.5, .05))
            for s in (-2.0, .5): ir.bar((1.03, s, z), (1.03, s, z + .9), .035)
            for q in (.45, .9): ir.bar((1.03, -2.0, z + q), (1.03, .5, z + q), .030)
            for q in range(9): ir.bar((1.03, -1.9 + q * .29, z), (1.03, -1.9 + q * .29, z + .9), .016)
            if fl + 1 < nf:
                for x in (.55, .9): ir.bar((x, -1.8, z), (x, .2, z + 1.75), .04)
    P += [o for o in (tr.done("trim", pbr("#8d8478" if kind % 2 == 0 else "#5d5a62", .8)), dk.done("dark", pbr("#0c0e14", .12, coat=1.0)), ir.done("iron", pbr("#14161b", .5, .6)), gl.done("gl", pbr("#10151e", .08, coat=1.0))) if o]
    P += [b.done("w%d" % i, W_[i].m) for i, b in enumerate(L) if b.v]
    return P


def put_all(P, at, rz, parent):
    for o in P:
        q = o.copy(); link(q); q.matrix_world = Matrix.Identity(4); q.parent = parent; q.matrix_local = T(*at) @ R(0, 0, rz) @ o.matrix_basis
    return q


def sign(s, size, lamp, at, rz, parent, frame=True):
    """neon on the wall"""
    o = text(s, size, lamp.m, Matrix.Identity(4), .012); o.parent = parent; o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_local = T(*at) @ R(0, 0, rz) @ R(PI / 2, 0, 0)
    if frame:
        n = len(s) * size * .46; b = Box(); b.add((0, .06, 0), (n + .3, .06, size * 1.5)); q = b.done("plate", pbr("#0d0e13", .5), .02); q.parent = parent; q.matrix_local = T(*at) @ R(0, 0, rz)
    return o


def blade(s, lamp, side, y, z, parent):
    """a sign that sticks out over the pavement, letters one under the other, so you can read it from down the road"""
    s = s.replace(" ", ""); n = len(s); h = .46; x = side * 3.98
    for i, ch in enumerate(s):
        o = text(ch, .50, lamp.m, Matrix.Identity(4), .014); o.parent = parent; o.matrix_parent_inverse = Matrix.Identity(4); o.matrix_local = T(x, y - .09, z + (n - .5 - i) * h) @ R(PI / 2, 0, 0)
    b = Box(); b.add((x, y, z + n * h / 2), (.62, .10, n * h + .22)); b.bar((x + side * .3, y, z + .3), (x + side * .75, y, z + .3), .05); b.bar((x + side * .3, y, z + n * h - .3), (x + side * .75, y, z + n * h - .3), .05); q = b.done("plate", pbr("#0d0e13", .45), .02); q.parent = parent
    g = Box(); w, t = .33, z - .08
    for sx in (-1, 1): g.add((x + sx * w, y - .055, z + n * h / 2), (.022, .03, n * h + .26))
    for zz in (t - .05, z + n * h + .13): g.add((x, y - .055, zz), (2 * w + .022, .03, .022))
    q = g.done("tube", lamp.m); q.parent = parent


def street(E, W_, NE, u0, u1, seed=4):
    """houses on both sides from u0 (far behind) to u1. local y = -u"""
    r = np.random.default_rng(seed); K = [house(k, W_) for k in range(5)]; w = 4.95
    for o in [o for k in K for o in k]: o.location.z -= 0; o.hide_render = False
    n = int((u1 - u0) / w)
    for s in (-1, 1):
        last = -1
        for i in range(n):
            k = int(r.integers(5)); k = (k + 1) % 5 if k == last else k; last = k; y = -(u1 - (i + .5) * w); put_all(K[k], (s * 4.7, y, .12), 0 if s < 0 else PI, E)
    for k in K:
        for o in k: o.hide_render = True
    L = u1 - u0; yc = -(u0 + u1) / 2
    q = plane((0, yc, 0), 6.5, L + 30, wet(), name="road"); q.parent = E
    for s in (-1, 1):
        q = cube((s * 4.0, yc, .05), (1.5, L + 30, .15), pbr("#3b3b43", .42, bump=(5, .3, .02), var=.2), .02); q.parent = E; q = cube((s * 3.27, yc, .05), (.14, L + 30, .17), pbr("#55555c", .6), .02); q.parent = E
    # street lamps, signs, cars asleep at the kerb
    b, g = Box(), Box()
    for i in range(int(L / 9)):
        y = -(u1 - 5 - i * 9); s = 1 if i % 2 else -1; x = s * 3.55; b.bar((x, y, .1), (x, y, 5.0), .09); b.bar((x, y, 5.0), (x - s * 1.3, y, 5.35), .07); b.add((x - s * 1.5, y, 5.33), (.6, .24, .12)); g.add((x - s * 1.5, y, 5.25), (.5, .18, .05))
    q = b.done("posts", pbr("#1a1c22", .45, .5)); q.parent = E; q = g.done("bulbs", W_[0].m); q.parent = E
    names = ("PIZZA", "OPEN", "24 HRS", "LAUNDRY", "BAR", "HOTEL", "NOODLES", "RECORDS", "DINER", "LOANS")
    for i in range(int(L / 7)):
        y = -(u1 - 4.5 - i * 7); s = -1 if i % 2 else 1; blade(names[i % 10], NE[i % len(NE)], s, y, 3.15 + .5 * (i % 3), E)
    return q


def parked(E, u, side, c):
    k = Car(c, lamps=.02); k.key(0, T(side * 2.62, -u, 0) @ R(0, 0, 0)); k.e.parent = E; k.e.animation_data_clear(); k.e.matrix_local = T(side * 2.55, -u, 0); return k


def alley(E, u0, u1, W_, NE):
    """two walls that come too close, and the end of it"""
    w = 2.05; L = u1 - u0; yc = -(u0 + u1) / 2; br = bricks("#6b4036", "#241f24", 1.0, .9, .42, .14, axis="x"); H = 8.5
    for s in (-1, 1):
        q = cube((s * (w + 2.2), yc, H / 2), (4.4, L, H), br, 0); q.parent = E
        q = cube((s * (w + 2.2), -u0 + .02, H / 2), (4.4, .05, H), bricks("#6b4036", "#241f24", 1.0, .9, .42, .14, axis="y"), 0); q.parent = E
    p, ir, tr, dk = Box(), Box(), Box(), Box(); G = [Box() for _ in range(NWIN)]; r = np.random.default_rng(9)
    for s in (-1, 1):
        x = s * (w - .07)
        for y in (-u0 - 2.1, -u0 - 6.3): p.bar((x, y, 0), (x, y, H), .11)
        p.bar((x, -u0 - .6, 3.1 + .3 * s), (x, -u1, 3.1 + .3 * s), .08)
        for i, y in enumerate(np.arange(-u0 - 1.2, -u1 + .5, -1.9)):
            for z in (4.3, 6.2):
                g = int(r.integers(1, 6)); G[g].add((s * (w - .005), y, z), (.05, .74, 1.0)); tr.add((s * (w - .05), y, z - .56), (.18, .95, .09)); tr.add((s * (w - .03), y, z + .58), (.12, .95, .12)); dk.add((s * (w - .035), y, z), (.03, .05, 1.0))
    for z in (3.35, 5.25): ir.add((-w + .48, -u0 - 4.0, z), (.92, 2.6, .05)); ir.bar((-w + .94, -u0 - 2.7, z + .9), (-w + .94, -u0 - 5.3, z + .9), .03); [ir.bar((-w + .94, -u0 - 2.7 - q * .26, z), (-w + .94, -u0 - 2.7 - q * .26, z + .9), .016) for q in range(11)]
    for b, n, m in ((p, "pipe", pbr("#3a4048", .4, .5)), (ir, "iron", pbr("#14161b", .5, .6)), (tr, "trim", pbr("#7d746a", .8)), (dk, "dark", pbr("#0c0e14", .2))): q = b.done(n, m); q.parent = E
    for i, b in enumerate(G):
        q = b.done("aw%d" % i, W_[i].m)
        if q: q.parent = E
    gr = pbr("#1f4a3a", .45, .3, var=.2); q = cube((w - .52, -u0 - 3.9, .62), (.92, 1.7, 1.1), gr, .03); q.parent = E; q = cube((w - .50, -u0 - 3.9, 1.22), (1.0, 1.78, .08), pbr("#14181c", .5), .02, (0, .12, 0)); q.parent = E
    for k, (x, y) in enumerate(((-1.55, -u0 - 6.9), (-1.35, -u0 - 7.45), (1.6, -u0 - 6.6))):
        q = ell_(.30, pbr("#0e0f13", .25, coat=.6)); q.scale = (1, .9, .85); q.location = (x, y, .24); q.parent = E
    sign("DEAD END", .30, NE[1], (-w + .09, -u1 + 1.35, 2.35), PI / 2, E); sign("NO EXIT", .24, NE[0], (w - .09, -u1 + 1.5, 2.15), -PI / 2, E); return w


class Gate:
    """iron, locked. or so he thinks"""
    STEP = .172

    def __init__(self, w=2.05, h=2.9, x0=0.0):
        self.L = []; m = pbr("#23262e", .38, .7, var=.2); self.x0 = x0
        for s in (-1, 1):
            e = link(bpy.data.objects.new("leaf", None)); self.L.append(e); b = Box(); xs = [x for x in A([(k + .5) * self.STEP + x0 for k in range(-14, 14)]) if (x - x0) * s > 0 and abs(x) < w]
            lo, hi = min(xs, key=abs), s * w; o = Vector((hi, 0, 0)); e.location = o
            for z in (.16, 1.12, h - .25): b.add(((lo + hi) / 2 - hi, 0, z), (abs(hi - lo) + .03, .045, .055))
            q = b.done("rail", m, .006); q.parent = e
            for x in xs:
                q = cyl((x - hi, 0, .05), (x - hi, 0, h), .0155, m, 14); q.parent = e; q = cyl((x - hi, 0, h), (x - hi, 0, h + .17), .024, m, 10, r2=.001); q.parent = e
        g = pbr("#b88a3a", .3, .9); self.lock = bundle([cube((0, 0, 0), (.085, .04, .075), g, .012), cyl((-.026, 0, .03), (-.026, 0, .085), .008, pbr("#c8ccd2", .25, .9), 12), cyl((.026, 0, .03), (.026, 0, .085), .008, pbr("#c8ccd2", .25, .9), 12), cube((0, 0, .088), (.064, .016, .016), pbr("#c8ccd2", .25, .9), .007)], "lock"); self.w = w

    def key(self, f, y, open_=0.0, rattle=0.0, drop=0.0):
        """y: where it stands. open_: 0..1, both leaves swing toward us"""
        for s, e in zip((-1, 1), self.L): put(e, T(s * self.w, y + .012 * rattle * math.sin(f * 2.6 + s), 0) @ R(0, 0, s * (1.45 * open_ + .012 * rattle * math.sin(f * 2.1))), f)
        put(self.lock, T(self.x0, y - .05 - .25 * drop, max(.05, 1.02 - 4.9 * .5 * (drop * .6) ** 2)) @ R(1.4 * min(1, drop * 2), .25 * rattle * math.sin(f * 2.3), 0), f)
