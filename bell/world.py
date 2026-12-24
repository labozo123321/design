"""The places: the city and its houses, the bell loft, the stair, the home, the throne room, the forge, the street, and the giant."""
from cast import *

LIT = "#ffb24d"


def tiles(c, scale=1.0):
    def f():
        g = N("tiles")
        s = g.n("ShaderNodeSeparateXYZ", Vector=g.coord("UV"))
        cu = g.n("ShaderNodeCombineXYZ"); g.set(cu, "0", s.outputs[0]); g.set(cu, "1", s.outputs[1])
        col = A(srgb(c))
        b = g.n("ShaderNodeTexBrick", Vector=cu.outputs[0], Color1=tuple(col * .70), Color2=tuple(np.minimum(1, col * 1.25)), Mortar=tuple(col * .25), Scale=scale, Mortar_Size=.03, Mortar_Smooth=.5)
        b.inputs["Brick Width"].default_value, b.inputs["Row Height"].default_value = .34, .26
        g.pbr(Base_Color=b.outputs[0], Roughness=.8, Normal=g.bump(b.outputs[1], -.9, .05))
        return g.m
    return cached(("tiles", c, scale), f)


def roof(w, d, h, mat, z=0, over=.28, thick=.14):
    """a gable roof, ridge along y; uv in metres so the tiles are the same size everywhere"""
    a = math.atan2(h, w / 2)
    L = math.hypot(w / 2, h) + over
    out = []
    for s in (-1, 1):
        o = cube((0, 0, 0), (L, d + over * 2, thick), mat, 0)
        uv = o.data.uv_layers.new(name="uv")
        for p in o.data.polygons:
            for li in p.loop_indices:
                v = o.data.vertices[o.data.loops[li].vertex_index].co
                uv.data[li].uv = (v.y, v.x + 20)
        bevel(o, .03, 2)
        c = Vector((s * (L / 2) * math.cos(a), 0, z + h - (L / 2) * math.sin(a) + thick * .4))
        o.location, o.rotation_euler = c, (0, s * a, 0)
        out.append(o)
    return out


def gable(w, d, h, z, mat):
    v = [(-w / 2, -d / 2, z), (w / 2, -d / 2, z), (0, -d / 2, z + h), (-w / 2, d / 2, z), (w / 2, d / 2, z), (0, d / 2, z + h)]
    return pyobj("gable", v, [(0, 1, 2), (5, 4, 3), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)], mat)


def window(g, c, w, h, lit=1.0, n=(0, -1), shut=True, cols=("#4b3220", "#5c6f4a")):
    """on a wall whose outward normal is n (x or y)"""
    r = 0 if n[1] else PI / 2
    o = Vector((n[0], n[1], 0))
    si = Vector((1, 0, 0)) if n[1] else Vector((0, 1, 0))
    c = Vector(c)
    fr = wood(cols[0], scale=9)
    g.box(c + o * .01, (w, .06, h), glow(LIT, 2.6 * lit) if lit else pbr("#1b2336", .15, coat=.6), 0, (0, 0, r))
    for s in (-1, 1):
        g.box(c + si * s * w / 2 + o * .05, (.09, .13, h + .16), fr, .02, (0, 0, r))
        g.box(c + Vector((0, 0, s * h / 2)) + o * .05, (w + .16, .15, .09), fr, .02, (0, 0, r))
    g.box(c + o * .055, (.05, .06, h), fr, .01, (0, 0, r))
    g.box(c + o * .055, (w, .06, .05), fr, .01, (0, 0, r))
    if shut:
        for s in (-1, 1):
            g.box(c + si * s * (w * .75 + .06) + o * .05, (w * .46, .06, h + .06), wood(cols[1], scale=9), .02, (0, 0, r))


def house(i, w=4.4, d=5.0, fl=2, lit=.7, detail=True):
    """a timbered house; its door faces -y; base at z=0"""
    r = np.random.default_rng(900 + i)
    g = Group()
    pl = stone(["#d9c39c", "#cdb596", "#c9a98a", "#dccfb2"][i % 4], 1.1, .9, .82, bump=.15)
    tm = wood(["#4a2e1c", "#3b2619", "#5a3a22"][i % 3], scale=5)
    h0, h1 = 2.6, 2.3
    g.box((0, 0, h0 / 2), (w, d, h0), bricks("#867f82", "#454048", 1.0, w=.62, h=.30), .04)
    z = h0
    for k in range(fl - 1):
        W_, D = w + .5, d + .4
        g.box((0, 0, z + h1 / 2), (W_, D, h1), pl, .02)
        for s in (-1, 1):
            for zz in (z + .10, z + h1 - .10):
                g.box((0, s * D / 2, zz), (W_ + .10, .12, .20), tm, .02)
                g.box((s * W_ / 2, 0, zz), (.12, D + .10, .20), tm, .02)
            for x in np.linspace(-W_ / 2, W_ / 2, 4):
                g.box((x, s * D / 2, z + h1 / 2), (.17, .12, h1), tm, .02)
            for y in np.linspace(-D / 2, D / 2, 4):
                g.box((s * W_ / 2, y, z + h1 / 2), (.12, .17, h1), tm, .02)
            g.box((-W_ / 3, s * D / 2, z + h1 / 2), (.13, .10, math.hypot(W_ / 3, h1 - .3)), tm, .02, (0, math.atan2(W_ / 3, h1 - .3), 0))
            g.box((W_ / 3, s * D / 2, z + h1 / 2), (.13, .10, math.hypot(W_ / 3, h1 - .3)), tm, .02, (0, -math.atan2(W_ / 3, h1 - .3), 0))
        for y in (-D / 6, D / 6):
            for s in (-1, 1):
                if r.uniform() < .8:
                    window(g, (s * W_ / 2, y, z + h1 * .52), .62, .95, lit if r.uniform() < .75 else 0, (s, 0), False)
        window(g, (0, -D / 2, z + h1 * .54), .85, 1.05, lit if r.uniform() < .85 else 0, (0, -1), False)
        z += h1
    W_, D = (w + .5, d + .4) if fl > 1 else (w, d)
    rh = W_ * r.uniform(.62, .85)
    g.add(gable(W_, D - .05, rh, z - .01, pl))
    for s in (-1, 1):
        g.box((0, s * (D / 2 - .01), z + rh / 2), (.16, .10, rh * .98), tm, .02)
        if detail:
            window(g, (0, s * (D / 2 - .02), z + rh * .30), .5, .62, lit if s < 0 else 0, (0, s), False)
    for q in roof(W_, D, rh, tiles(["#a8452f", "#7c4a3a", "#4b5a78", "#8a3d3a", "#5d6b50"][i % 5]), z):
        g.add(q)
    if r.uniform() < .8:
        x = r.choice((-1, 1)) * W_ * .24
        g.box((x, D * .2, z + rh * .75), (.55, .55, rh * .95), bricks("#7a6a66", w=.4, h=.2), .03)
    g.box((-w * .18, -d / 2 - .03, 1.02), (1.0, .12, 2.04), wood("#5c3a22", scale=7), .03)
    g.box((-w * .18, -d / 2 - .03, 2.13), (1.3, .20, .20), tm, .03)
    g.box((-w * .18 + .34, -d / 2 - .12, 1.0), (.07, .07, .07), bronze(), .02)
    window(g, (w * .26, -d / 2, 1.45), .85, .95, lit, (0, -1), True, ("#4b3220", ["#5c6f4a", "#7a3b34", "#3c5a7a"][i % 3]))
    if detail:
        g.box((w * .26, -d / 2 - .20, .86), (1.05, .28, .22), wood("#6a4327"), .03)
        for k in range(9):
            g.box((w * .26 - .42 + .105 * k, -d / 2 - .20 + r.uniform(-.06, .06), 1.02), (.13, .13, .13), pbr(["#4a7a3a", "#c04a5a", "#e0b040"][k % 3], .7), .05, tuple(r.uniform(0, 1, 3)))
    return g.done(f"house{i}")


def lantern(c, e=26, chain=0):
    g = Group()
    m = metal("#33343a", .45)
    x, y, z = c
    g.box((x, y, z - .15), (.20, .20, .035), m, .01)
    g.box((x, y, z + .13), (.22, .22, .04), m, .01)
    g.box((x, y, z + .19), (.13, .13, .08), m, .03)
    for a in (-1, 1):
        for b in (-1, 1):
            g.box((x + a * .085, y + b * .085, z), (.022, .022, .28), m, 0)
    g.box((x, y, z - .02), (.10, .10, .20), glow("#ffb84f", 14), .04)
    if chain:
        g.add(cyl((x, y, z + .2), (x, y, z + .2 + chain), .014, m, 6))
    o = g.done("lantern")
    o.visible_shadow = False
    return o, light("POINT", (x, y, z), (x, y, z - 1), e, "#ff9d3c", .10) if e else None


# ------------------------------------------------------------------------------------------ the bell
def bell(r=1.0, mat=None):
    """hangs from its crown at the origin"""
    m = mat or bronze("#b8772c", "#4f8a78", .34)
    h = r * 1.75
    P = [(0, 0), (.30, -.01), (.46, -.07), (.545, -.20), (.57, -.42), (.60, -.72), (.66, -1.02), (.76, -1.28), (.90, -1.52), (1.0, -1.70), (1.02, -1.745), (.99, -1.77), (.93, -1.75), (.80, -1.50), (.66, -1.24), (.55, -.95), (.49, -.5), (.44, -.2), (0, -.14)]
    b = lathe([(max(a, .001) * r, z * r) for a, z in P], m, seg=64, name="bell")
    e = empty("bellE")
    b.parent = e
    for z, w in ((-.30, .012), (-.36, .02), (-1.15, .016), (-1.22, .022), (-1.60, .02)):
        rr = np.interp(-z, [-q[1] for q in P[:11]], [q[0] for q in P[:11]]) * r
        bpy.ops.mesh.primitive_torus_add(major_radius=rr, minor_radius=w * r, location=(0, 0, z * r), major_segments=64, minor_segments=10)
        o = bpy.context.object; o.data.materials.append(m); o.parent = e
        o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
    for s in (-1, 1):
        o = cube((s * .14 * r, 0, .10 * r), (.10 * r, .16 * r, .26 * r), m, .03 * r); o.parent = e
    c = empty("clap", e); c.location = (0, 0, -.2 * r)
    o = cyl((0, 0, 0), (0, 0, -1.35 * r), .05 * r, metal("#3b3d44"), 12); o.parent = c
    o = ico((0, 0, -1.42 * r), .15 * r, metal("#3b3d44"), 3); o.parent = c
    return e, c


def loft(night=True, city=True):
    """the bell loft: four corner piers, open arches, a plank floor; the bell hangs at z 4.6 and the rope comes down in the middle"""
    g = Group()
    st = bricks("#857f88", "#3f3c46", 1.0, w=.62, h=.30)
    H = 5.4
    for i in range(18):
        g.box((-3.15 + .37 * i, 0, -.06), (.355, 6.6, .12), wood(["#6b4a30", "#5d3f28", "#755236"][i % 3], scale=4), .015)
    for a in (-1, 1):
        for b in (-1, 1):
            g.box((a * 3.15, b * 3.15, H / 2), (1.0, 1.0, H), st, .05)
            g.box((a * 3.15, b * 3.15, 2.75), (1.2, 1.2, .22), stone("#a19aa2"), .05)
    for s in (-1, 1):
        for ax in (0, 1):
            for k in range(9):  # an arch of stones
                an = PI * (k + .5) / 9
                x, z = 2.25 * math.cos(an), 2.86 + 1.55 * math.sin(an)
                c = (x, s * 3.15, z) if ax == 0 else (s * 3.15, x, z)
                rt = (0, PI / 2 - an, 0) if ax == 0 else (-(PI / 2 - an), 0, 0)
                g.box(c, (.86, .78, .50) if ax == 0 else (.78, .86, .50), stone("#8d8690", 3.0), .05, rt)
            c, sz = ((0, s * 3.15, 5.05), (5.5, .8, 1.1)) if ax == 0 else ((s * 3.15, 0, 5.05), (.8, 5.5, 1.1))
            g.box(c, sz, st, .03)
            c, sz = ((0, s * 3.2, .42), (5.4, .5, .84)) if ax == 0 else ((s * 3.2, 0, .42), (.5, 5.4, .84))
            g.box(c, sz, st, .04)
            c, sz = ((0, s * 3.2, .89), (5.5, .66, .14)) if ax == 0 else ((s * 3.2, 0, .89), (.66, 5.5, .14))
            g.box(c, sz, stone("#a19aa2"), .04)
    bm = wood("#4a2f1d", scale=3)
    g.box((0, 0, 4.86), (7, .42, .42), bm, .04)
    for s in (-1, 1):
        g.box((s * 1.7, 0, 5.3), (.30, 6.6, .34), bm, .04)
        g.box((s * 1.15, 0, 4.55), (.16, .34, .55), metal("#3a3b42", .5), .03)
    g.box((0, 0, 5.9), (7.4, 7.4, .3), bm, .02)
    g.done("loft")
    e, c = bell(1.02)
    e.location = (0, 0, 4.55)
    rope = cyl((0, 0, 0), (0, 0, -4.0), .034, cloth("#c9a76a", 160), 10)
    rn = [cyl((0, 0, -3.9 - .02), (0, 0, -3.9 + .10), .062, cloth("#c9a76a", 160), 10)]
    tuft = cyl((0, 0, -4.14), (0, 0, -3.95), .050, cloth("#8c2f2a", 90), 10)
    for q in rn + [tuft]:
        q.parent = rope
    return e, c, rope


def far_city(z=-26, n=70, seed=3, r0=14, r1=70, lit=.9, front=None):
    """roofs below, linked copies"""
    r = np.random.default_rng(seed)
    H = [house(i, detail=False, lit=lit, fl=2 + (i % 2)) for i in range(5)]
    for h in H:
        h.location = (0, 0, -900)
    for k in range(n):
        a = r.uniform(0, 2 * PI) if front is None else front + r.uniform(-1.1, 1.1)
        q = r0 + (r1 - r0) * math.sqrt(r.uniform())
        dup(H[k % 5], (q * math.sin(a), -q * math.cos(a), z + r.uniform(-1.5, 1.5)), (0, 0, r.integers(0, 4) * PI / 2 + r.uniform(-.2, .2)), r.uniform(.85, 1.2))
    return H


def tower_far(at, s=1.0, lit=True, bell_=True):
    """the bell tower from outside; the loft floor is at 17 m"""
    g = Group()
    st = bricks("#8a8390", "#454250", .7)
    g.box((0, 0, 8.4), (5.2, 5.2, 16.8), st, .08)
    for z in (5.5, 11, 16.6):
        g.box((0, 0, z), (5.8, 5.8, .45), stone("#a49ca6"), .08)
    for a in (-1, 1):
        for b in (-1, 1):
            g.box((a * 2.25, b * 2.25, 19), (.95, .95, 4.6), st, .06)
    g.box((0, 0, 21.4), (6.0, 6.0, .55), stone("#a49ca6"), .08)
    v = [(-3.2, -3.2, 21.6), (3.2, -3.2, 21.6), (3.2, 3.2, 21.6), (-3.2, 3.2, 21.6), (0, 0, 29.5)]
    o = pyobj("spire", v, [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4), (3, 2, 1, 0)], tiles("#3f5878"))
    uv = o.data.uv_layers.new(name="uv")
    for p in o.data.polygons:
        for li in p.loop_indices:
            q = o.data.vertices[o.data.loops[li].vertex_index].co
            uv.data[li].uv = (q.x + q.y, q.z)
    g.add(o)
    for z in (4, 8.5, 13.5):
        window(g, (0, -2.62, z), .7, 1.3, .9 if lit else 0, (0, -1), False)
    g.box((0, -2.65, 1.2), (1.5, .16, 2.4), wood("#4a2e1c"), .04)
    t = g.done("tower")
    if bell_:
        e, c = bell(1.25)
        e.parent = t
        e.location = (0, 0, 21.0)
    t.location, t.scale = at, (s, s, s)
    if lit:
        light("POINT", Vector(at) + Vector((0, 0, 19)) * s, (0, 0, 0), 600 * s * s, "#ff9a3a", .8)
    return t


def dome(r=9.0, mat=None):
    """the cathedral's bronze dome. It was never the cathedral's."""
    m = mat or bronze("#a87432", "#4c8877", .38)
    P = [(r * math.cos(a), r * 1.02 * math.sin(a)) for a in np.linspace(0, PI / 2 - .10, 22)] + [(.001, r * 1.02)]
    o = lathe(P, m, seg=96, name="dome")
    e = empty("domeE"); o.parent = e
    for k in range(12):  # ribs
        a = 2 * PI * k / 12
        pts = [(1.012 * r * math.cos(b) * math.cos(a), 1.012 * r * math.cos(b) * math.sin(a), 1.03 * r * math.sin(b)) for b in np.linspace(0, PI / 2 - .12, 14)]
        for p, q in zip(pts, pts[1:]):
            c = cyl(p, q, .028 * r, m, 8); c.parent = e
    for z, w, h in ((0, 1.05, .10), (.13, 1.025, .035)):
        b = lathe([(r * w * .92, z * r - h * r), (r * w, z * r - h * r), (r * w, z * r + h * r), (r * w * .92, z * r + h * r)], m, seg=96); b.parent = e
    b = lathe([(.13 * r, 0), (.13 * r, .05 * r), (.09 * r, .07 * r), (.09 * r, .20 * r), (.12 * r, .22 * r), (.001, .36 * r)], m, (0, 0, 1.0 * r), 24); b.parent = e
    return e


# ------------------------------------------------------------------------------------------ the giant
class Giant:
    """a hill that is a man. Metres; the soles would be 0, the eyes about 98; the head is a 17 m block under the dome"""

    def __init__(self, city=True, arms=True, body=True, glow_eyes=7.0, detail=1.0):
        self.E = {k: empty("g_" + k) for k in ("body", "head", "jaw", "lidR", "lidL", "uR", "lR", "hR", "uL", "lL", "hL")}
        E = self.E
        rk = stone("#77736e", .16, .92, .5, "#4f6b2c", .9)
        r2 = stone("#66625f", .22, .92, .5, None, .9)
        rng_ = np.random.default_rng(4)

        def bx(part, c, size, mat=rk, bev=1.2, rot=(0, 0, 0)):
            o = cube(c, size, mat, 0, rot); bevel(o, min(bev, min(size) * .4), 4); o.parent = E[part]; return o
        # head
        bx("head", (0, 0, 7.5), (16.5, 14.5, 15), rk, 2.4)
        bx("head", (0, -7.0, 10.9), (15.6, 3.2, 3.0), r2, 1.1, (.10, 0, 0))  # brow
        for s in (-1, 1):
            bx("head", (s * 3.9, -7.25, 12.1), (6.8, 2.6, 1.5), r2, .6, (0, s * .10, 0))
            bx("head", (s * 7.7, -4.4, 6.6), (2.4, 5.6, 6.2), r2, 1.0)  # cheek
            bx("head", (s * 8.8, 1.0, 7.8), (1.8, 4.0, 5.2), r2, .8)  # ear
        bx("head", (0, -8.5, 7.0), (3.4, 3.0, 5.6), r2, 1.2, (-.10, 0, 0))  # nose
        dk = pbr("#0d1016", .9)
        for s in (-1, 1):
            bx("head", (s * 3.95, -7.05, 8.35), (3.5, .9, 2.5), dk, .3)
        self.eyes = []
        for s, q in ((-1, "R"), (1, "L")):
            m = glow("#58b8ff", glow_eyes * .38)
            o = bx("head", (s * 3.95, -7.42, 8.25), (3.0, .5, 2.1), m, .7); self.eyes.append(o)
            o2 = bx("head", (s * 3.95, -7.70, 7.95), (.92, .25, 1.15), pbr("#16324a", .3), .3); self.eyes.append(o2)
            E["lid" + q].parent = E["head"]
            E["lid" + q].location = (s * 3.95, -7.35, 9.75)
            bx("lid" + q, (0, -.25, -1.45), (4.5, 1.1, 2.95), r2, .45)
        E["jaw"].parent = E["head"]
        E["jaw"].location = (0, 0, 3.6)
        bx("jaw", (0, -4.6, -2.1), (13.6, 7.6, 4.2), rk, 1.6)
        bx("jaw", (0, -8.0, -.7), (7.0, 1.4, 1.1), r2, .45)
        bx("head", (0, -8.0, 4.25), (7.4, 1.5, 1.1), r2, .45)
        bx("head", (0, -7.7, 3.55), (6.2, .6, 1.2), dk, .1)
        # a beard of roots and hanging moss
        P, R_ = [], []
        for i in range(int(230 * detail)):
            x = rng_.uniform(-1, 1)
            root = np.array((x * 6.6, -8.4 + abs(x) * 1.3 + rng_.uniform(-.2, 1.6), rng_.uniform(-3.6, -1.6)))
            ln = rng_.uniform(4, 9.5) * (1 - .35 * abs(x))
            P.append([root + np.array((x * .6 * u + .35 * math.sin(u * 5 + i), -.8 * math.sin(u * 2.4), -ln * u)) for u in np.linspace(0, 1, 7)])
            R_.append(rng_.uniform(.14, .34))
        o = strands(P, R_, hair_mat("#33402a", "#7d8a55", .9), 7); o.parent = E["jaw"]
        self.dome = dome(9.4)
        self.dome.parent = E["head"]
        self.dome.location = (0, .2, 14.2)
        if body:
            bx("body", (0, 0, -15), (40, 26, 34), rk, 5)
            bx("body", (0, -11, -9), (30, 8, 18), r2, 3)
            bx("body", (0, 0, -42), (32, 23, 26), rk, 4)
            for s in (-1, 1):
                bx("body", (s * 11, 0, -68), (15, 19, 34), rk, 3.5)
                bx("body", (s * 11, -2, -90), (17, 26, 14), r2, 3)
                bx("body", (s * 22, 1, 1.2), (24, 25, 13), stone("#77736e", .16, .92, .5, "#4f6b2c", .9), 4.6, (0, s * .14, 0))  # shoulder: a hill
            for k in range(26):
                a = rng_.uniform(-1, 1)
                bx("body", (a * 18, -13 + rng_.uniform(-1, 1), rng_.uniform(-50, -8)), tuple(rng_.uniform(2.5, 7, 3)), [rk, r2][k % 2], .9, tuple(rng_.uniform(-.3, .3, 3)))
        if arms:
            for s, q in ((-1, "R"), (1, "L")):
                bx("u" + q, (0, 0, -13), (12, 13, 28), rk, 3.2)
                bx("l" + q, (0, 0, -12), (11, 12, 25), rk, 2.8)
                bx("l" + q, (0, 0, -21), (12.6, 13.6, 4.2), bronze("#8a5e2c", "#4c8877", .45), 1.0)  # the shackle
                self.hand(q, bx, r2, rk)
        self.city = []
        if city:
            H = [house(i, detail=False, lit=.95) for i in range(5)]
            for h in H:
                h.location = (0, 0, -900)
            for s in (-1, 1):
                for k in range(15):
                    x, y = s * rng_.uniform(12, 32), rng_.uniform(-9.5, 11)
                    z = 7.3 - (abs(x) - 22) * .14
                    self.city.append(dup(H[k % 5], (x, y, z), (0, 0, rng_.integers(0, 4) * PI / 2 + rng_.uniform(-.2, .2)), .72, E["body"]))
                for k in range(16):
                    x, y = s * rng_.uniform(12, 33), rng_.uniform(-11.5, 12)
                    t = tree(.9 * rng_.uniform(.8, 1.3)); t.parent = E["body"]; t.location = (x, y, 7.2 - (abs(x) - 22) * .14)
        self.chains = []

    def hand(self, q, bx, r2, rk):
        """palm facing down (-z) when the arm is level; fingers toward -y"""
        E = self.E
        bx("h" + q, (0, -4.2, 0), (11.4, 9.5, 4.2), rk, 1.5)
        self.fing = getattr(self, "fing", {})
        self.fing[q] = []
        for k in range(4):
            x = -4.2 + 2.8 * k
            a = empty(f"f{q}{k}a", E["h" + q]); a.location = (x, -8.8, .1)
            o = cube((0, -2.0, 0), (2.55, 4.6, 2.9), r2, 0); bevel(o, .8, 4); o.parent = a
            b = empty(f"f{q}{k}b", a); b.location = (0, -4.2, 0)
            o = cube((0, -1.7, 0), (2.4, 4.0, 2.6), rk, 0); bevel(o, .8, 4); o.parent = b
            self.fing[q].append((a, b))
        s = 1 if q == "R" else -1
        a = empty(f"f{q}ta", E["h" + q]); a.location = (s * 5.2, -2.4, -.3); a.rotation_euler = (0, 0, s * .9)
        o = cube((0, -2.0, 0), (2.8, 5.2, 3.0), r2, 0); bevel(o, .9, 4); o.parent = a

    def key(self, f, body, head=(0, 0, 0), neck=(0, -1.0, 4.5), jaw=0.0, lid=1.0, arms=None, hands=None, curl=(0, 0)):
        """body: world matrix of the shoulder line; lid 0 shut .. 1 open; arms: {q: (shoulder->elbow target, wrist target)} in world space;
        hands: {q: rotation matrix}"""
        E = self.E
        put(E["body"], body, f)
        Hd = body @ T(*neck) @ R(*head) @ Matrix.Scale(1.28, 4)
        put(E["head"], Hd, f)
        E["head"].keyframe_insert("scale", frame=f)
        self.H = Hd
        E["jaw"].rotation_euler = (jaw, 0, 0); E["jaw"].keyframe_insert("rotation_euler", frame=f)
        for q in "RL":
            E["lid" + q].rotation_euler = (0, 0, 0)
            E["lid" + q].location.z = 9.75 + 1.9 * lid
            E["lid" + q].keyframe_insert("location", frame=f)
            if arms and q in arms:
                el, wr = map(Vector, arms[q])
                sh = body @ Vector(((-1 if q == "R" else 1) * 26, 0, -1.5))
                for n, a, b in (("u", sh, el), ("l", el, wr)):
                    put(E[n + q], seg(a, b), f)
                put(E["h" + q], Matrix.Translation(wr) @ (hands or {}).get(q, Matrix()), f)
            for k, (a, b) in enumerate(self.fing[q]) if hasattr(self, "fing") else []:
                c = curl["RL".index(q)]
                a.rotation_euler = (c, 0, 0); b.rotation_euler = (c * 1.2, 0, 0)
                a.keyframe_insert("rotation_euler", frame=f); b.keyframe_insert("rotation_euler", frame=f)


def seg(a, b):
    """a frame at a whose -z runs to b"""
    z = (a - b).normalized()
    x = Vector((1, 0, 0)); x = (x - z * x.dot(z)).normalized()
    y = z.cross(x)
    return Matrix.Translation(a) @ Matrix((x, y, z)).transposed().to_4x4()


_TREE = {}


def tree(s=1.0):
    k = FOG["color"] if FOG["on"] else None
    try:
        base = _TREE.get(k); base and base.name
    except ReferenceError:
        base = None
    if base is None:
        g = Group()
        g.add(cyl((0, 0, 0), (0, 0, 1.2), .16, wood("#4a2f1d"), 8))
        for i in range(3):
            g.add(lathe([(1.15 - .28 * i, 0), (.001, 1.75)], pbr(["#2f5130", "#38602f", "#457034"][i], .9, bump=(9, .5, .05)), (0, 0, .7 + .9 * i), 9))
        base = g.done("tree"); base.location = (0, 0, -900); _TREE[k] = base
    return dup(base, s=s)


def sheet(profile, mat, seg=90):
    """an open surface of revolution: ground with a hole in it"""
    v, f = [], []
    n = len(profile)
    for k in range(seg):
        a = 2 * PI * k / seg
        v += [(r * math.cos(a), r * math.sin(a), z) for r, z in profile]
    for k in range(seg):
        q = (k + 1) % seg
        f += [(k * n + i, k * n + i + 1, q * n + i + 1, q * n + i) for i in range(n - 1)]
    o = pyobj("sheet", v, f, mat)
    o.data.polygons.foreach_set("use_smooth", np.ones(len(f), bool))
    return o


def trapdoor(r=17.0, light_=0.0):
    """the thing he was holding shut: two iron leaves in a ring of stone, two worn hand prints; centre at the origin, facing up"""
    g = Group()
    ir = metal("#4a4d58", .48, .3)
    br = bronze("#8a5e2c", "#4c8877", .45)
    n = 40
    for k in range(n):
        a = 2 * PI * k / n
        g.box(((r + 1.7) * math.cos(a), (r + 1.7) * math.sin(a), .1), (3.2, 2 * PI * (r + 1.7) / n * .97, 2.4), stone("#6d6973", .35, .9, .55), .3, (0, 0, a))
    g.done("ring")
    L_ = []
    for s in (-1, 1):
        e = empty("leaf"); e.location = (s * r, 0, 0)
        v = [(0, 0)] + [(r * .985 * math.cos(a), r * .985 * math.sin(a)) for a in np.linspace(-PI / 2, PI / 2, 40)]
        m = len(v)
        V = [(s * (x + .10) - s * r, y, z) for z in (-.8, .55) for x, y in v]
        F = [tuple(range(m)) if s < 0 else tuple(range(m))[::-1], tuple(range(m, 2 * m))[::-1] if s < 0 else tuple(range(m, 2 * m))] + [((i, i + m, (i + 1) % m + m, (i + 1) % m) if s < 0 else (i, (i + 1) % m, (i + 1) % m + m, i + m)) for i in range(m)]
        o = pyobj("leaf", V, F, ir); bevel(o, .12, 2); o.parent = e
        for y in (-.62, 0, .62):
            w = math.sqrt(1 - y * y) * r * .95
            o = cube((-s * r + s * (w / 2 + .25), y * r, .62), (w - .4, 1.5, .45), br, .12); o.parent = e
            for q in np.linspace(1.2, w - 1.2, 6):
                o = ico((-s * r + s * q, y * r, .9), .30, br, 2); o.parent = e
        # a hand's worth of centuries
        dk = metal("#8f94a2", .22, .1)
        cx = -s * r + s * r * .46
        o = cube((cx, -.35, .57), (5.6, 5.4, .12), dk, .05); o.parent = e
        for k in range(4):
            o = cube((cx - 2.1 + 1.4 * k, 4.6, .57), (1.15, 4.0, .12), dk, .05); o.parent = e
        L_.append(e)
    under = cube((0, 0, -2.2), (r * 1.9, r * 1.9, .1), glow("#5fd0ff", max(.01, light_)), 0) if light_ else None
    return L_, under
