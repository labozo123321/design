"""The city: sunny blocks, one corner, a coffee shop. Cars, a bus, a truck, a piano, a small plane, and the edge of the map."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
import script, groove  # ours, before the other films' folders join the path
sys.path += [os.path.join(HERE, "../skid"), os.path.join(HERE, "../army"), os.path.join(HERE, "../rome")]
import importlib.util
_s = importlib.util.spec_from_file_location("skidshots", os.path.join(HERE, "../skid/shots.py")); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_m).items() if not k.startswith("__") and k != "HERE"})

GLASS = lambda c="#1d3448": pbr(c, .07, coat=1.0)
TINTS = ("#e8805e", "#f0bc58", "#5fbcae", "#e893a8", "#7f9fe0", "#f0e2c8")


def text(s, size, mat, M, ext=.03):
    c = bpy.data.curves.new("txt", "FONT"); c.body = s; c.size = size; c.extrude = ext; c.align_x = c.align_y = "CENTER"
    p = os.path.join(HERE, "fonts", "Anton.ttf"); c.font = bpy.data.fonts.load(p, check_existing=True); c.materials.append(mat)
    o = link(bpy.data.objects.new("txt", c)); o.matrix_world = M @ R(PI / 2, 0, 0)
    return o


def block(at, w=4.2, h=6.0, rot=0.0, tint="#e8805e", seed=0, sign=None, lit_=.0):
    """a cheerful town building: a shop below, rows of windows above. front to local -y"""
    r = np.random.default_rng(seed); G = Group(); M = T(*at) @ R(0, 0, rot); d = 3.2
    m, tr, gl, dk = pbr(tint, .85, bump=(9, .3, .02), var=.08), pbr("#f4ecdc", .7), GLASS("#2f5f80"), pbr("#2a2630", .6)
    bx = lambda c, s, mat, bev=.02, e=(0, 0, 0): G.box(M @ Vector(c), s, mat, bev, (M @ R(*e)).to_euler())
    bx((0, d / 2, h / 2), (w, d, h), m, .06); bx((0, d / 2 - .06, h + .10), (w + .22, d + .2, .24), tr, .04); bx((0, -.05, 2.95), (w + .06, .2, .16), tr, .03)
    c1 = ("#d8432e", "#2a8a7a", "#e8a020", "#3a5fc0")[seed % 4]
    bx((0, -.02, 1.35), (w * .86, .10, 2.3), tr, .02); bx((-w * .13, -.06, 1.40), (w * .50, .08, 1.75), glow("#ffdf9a", 1.3) if lit_ else GLASS("#3f7a94"), .01); bx((w * .29, -.06, 1.15), (w * .20, .08, 2.1), pbr(c1, .5), .02); bx((w * .29, -.10, 1.55), (w * .13, .04, .9), GLASS("#3f7a94"), .01)
    n = int(w * .9 / .34)
    for q in range(n):
        bx((-w * .45 + (q + .5) * .9 * w / n, -.55, 2.62), (.9 * w / n, 1.15, .04), pbr(c1 if q % 2 else "#fbf3e2", .85), .008, (.32, 0, 0))
    nx = 3 if w > 3.6 else 2
    for fl in range(int((h - 3.0) / 1.7)):
        z = 4.0 + fl * 1.7 + (.62 if sign else 0)
        for i in range(nx):
            x = (i - (nx - 1) / 2) * w / nx * .92
            bx((x, -.03, z), (.92, .12, 1.16), tr, .02); bx((x, -.07, z), (.74, .08, .98), glow("#ffd98a", 1.3) if r.uniform() < lit_ else gl, .006); bx((x, -.12, z), (.74, .03, .05), tr, 0); bx((x, -.16, z - .64), (1.04, .26, .08), tr, .02)
            if r.uniform() < (.3 if fl or not sign else 0):
                bx((x, -.30, z - .48), (.62, .40, .38), pbr("#d6d8d4", .5), .04)
    if seed % 3 == 0:
        G.append(cyl(M @ Vector((w * .2, d / 2, h + .8)), M @ Vector((w * .2, d / 2, h + 2.1)), .62, wood("#7a4a2c", .7, 5), 22)); G.append(cyl(M @ Vector((w * .2, d / 2, h + 2.1)), M @ Vector((w * .2, d / 2, h + 2.6)), .72, dk, 22, r2=.05))
        for a in (-.4, .4):
            bx((w * .2 + a, d / 2, h + .5), (.08, .5, .8), dk, .01)
    if sign:
        bx((0, -.16, 3.42), (w * .84, .16, .86), pbr("#7a3218", .6), .06); sign.strip() and text(sign, .66, glow("#fff0c4", 1.7), M @ T(0, -.27, 3.42))
    return G.done("block")


def road_mat():
    g = N("road"); n = g.noise(1.4, 4)
    g.pbr(Base_Color=g.ramp(n, [(.3, "#46444e"), (.7, "#5c5963")]), Roughness=.8, Normal=g.bump(g.noise(70, 3), .4, .008))
    return g.m


def tree_(at, s=1.0, c="#4fa04a", seed=0):
    r = np.random.default_rng(seed); x, y, z = at; m = pbr(c, .85, bump=(9, .9, .06), var=.25)
    cyl((x, y, z), (x, y, z + 1.7 * s), .09 * s, wood("#6a4428", .7, 4), 14)
    for i in range(6):
        o = ell_(.55 * s * r.uniform(.8, 1.2), m); o.location = (x + r.normal(0, .3) * s, y + r.normal(0, .3) * s, z + (2.1 + r.uniform(-.2, .6)) * s)


def lamp(at, side=1, go_="red"):
    """a traffic light on a pole"""
    x, y, z = at; d = pbr("#23262c", .4, .4)
    cyl((x, y, z), (x, y, z + 3.3), .06, d, 16); cube((x, y - .10, z + 3.0), (.34, .26, .92), d, .05)
    for k, (c, n) in enumerate((("#ff3020", "red"), ("#ffb020", "amber"), ("#30e070", "green"))):
        cyl((x, y - .22, z + 3.28 - k * .28), (x, y - .26, z + 3.28 - k * .28), .105, glow(c, 3.0) if n == go_ else pbr(tone(c, .22), .3), 22)


def zebra(y0, y1, w=6.0, n=7):
    m = pbr("#efe9dc", .8, var=.1)
    for i in range(n):
        cube((-w / 2 + (i + .5) * w / n, (y0 + y1) / 2, .006), (w / n * .52, y1 - y0, .012), m, 0)


MOODS = dict(  # sky low, sky high, glow, world colour, world, sun colour, sun, rim, rim2
    day=("#7fd4f2", "#1f6cc8", "#fff4cc", "#a8c8f0", .85, "#fff0d2", 3.4, "#ffd08a", "#7ad8ff"),
    gold=("#ffb45e", "#5a3f9a", "#fff0b0", "#b89ab8", .70, "#ffd49a", 3.2, "#ff9a3a", "#9a8aff"),
    dusk=("#ff7a52", "#3a2070", "#ffc070", "#8a6a9a", .60, "#ffbe8a", 2.2, "#ff6a2a", "#5a9aff"),
    red=("#ff6a3a", "#4a1040", "#ffc04a", "#9a5a5a", .60, "#ffcfa0", 2.8, "#ff5a1a", "#ffb040"),
    blue=("#3a6aa8", "#0c1a3c", "#a8d4f0", "#4a6a9a", .60, "#cfe0ff", 1.8, "#7ab8ff", "#ff9a6a"),
    dawn=("#ffc6a0", "#6a9ae0", "#fff2d0", "#d0b8c8", .80, "#ffe2b8", 3.0, "#ffb070", "#a0c8ff"))


def air(mood="day", y=1.0, z=1.2, k=1.0, wall_=True, sx=-3.0):
    a, b, g, wc, ws, sc, se, r1, r2 = MOODS[mood]
    if wall_:
        wall(a, b, y=48, w=110, h=56, z=13, glow=g, gx=1.0, gz=6, gr=11, mid=.36)
    world(wc, ws)
    light("SUN", (sx, -4.5, 6.0), (0, y, 0), se, sc, .05)
    light("AREA", (-1.8, y - 3.4, 2.6), (0, y, z), 190 * k, sc, 1.8); light("AREA", (3.2, y + 2.8, 3.4), (0, y, z), 800 * k, r1, 1.4); light("AREA", (-3.2, y + 2.8, 3.0), (0, y, z), 520 * k, r2, 1.4)


def avenue(mood="day", seed=0, n=3, zy=(.2, 2.6), coffee=True, y0=.4, W=9.2, sig="red", lit_=0.0, key_=True, y=1.0):
    """the street running away from us, with the crossing in front"""
    r = np.random.default_rng(seed)
    plane((0, 14, 0), 6.4, 44, road_mat(), name="road")
    for s in (-1, 1):
        cube((s * 5.2, 14, .05), (4.0, 44, .16), pbr("#c9bfae", .85, bump=(6, .3, .02), var=.1), .03); cube((s * 3.24, 14, .05), (.16, 44, .20), pbr("#e6dfd0", .8), .03); yy = y0
        for i in range(n):
            w = r.uniform(3.8, 4.8); block((s * W / 2, yy + w / 2, .1), w - .08, r.uniform(5.6, 8.4), -s * PI / 2, TINTS[(i * 2 + (s > 0) + seed) % 6], seed * 7 + i + 4 * (s > 0), "COFFEE" if coffee and s < 0 and i == 0 else None, lit_); yy += w
        tree_((s * 3.75, 5.6 + s, .1), .9, seed=seed + s + 1); tree_((s * 3.75, 11 + s, .1), 1.0, "#6ab04a", seed + s + 5)
    for k, x in enumerate((-4.6, 0, 4.6)):
        block((x, y0 + n * 4.6 + 6, 0), 4.5, 7.5 + 1.7 * (k % 2), 0, TINTS[(k + seed) % 6], seed + 40 + k, None, lit_)
    for k in range(9):
        cube((0, 4.6 + k * 2.2, .006), (.14, 1.1, .012), pbr("#f2c94a", .8), 0)
    zebra(*zy); lamp((3.55, zy[1] + .3, .1), go_=sig); air(mood, y) if key_ else None


def front(mood="day", seed=0, sig="red", y=0.0, lit_=0.0, sx=-3.0, word="COFFEE"):
    """the corner itself, seen from across the street: he always starts here. the kerb is at y = -.6"""
    plane((0, -7.6, 0), 40, 14, road_mat(), name="road"); cube((0, 1.6, .0), (40, 4.4, .24), pbr("#c9bfae", .85, bump=(6, .3, .02), var=.1), .03); cube((0, -.66, .0), (40, .18, .27), pbr("#e6dfd0", .8), .03)
    for i, (x, h) in enumerate(((-4.7, 7.6), (0, 6.6), (4.7, 8.6))):
        block((x, 3.0, .1), 4.6, h, 0, TINTS[(i * 2 + 1 + seed) % 6] if i != 1 else "#f0bc58", i + 1, word if i == 1 else None, lit_)
    lamp((1.75, -.2, .1), go_=sig); tree_((-1.95, .5, .1), .85, seed=3); air(mood, y, sx=sx)


# ------------------------------------------------------------------------------------------------ vehicles
def car_cab(p, g=0.0):
    z = p[:, 2]; k = 1 + .55 * np.clip(z - .80, 0, 1); q = p * 1.0; q[:, 0] = p[:, 0] * k; q[:, 1] = .32 + (p[:, 1] - .32) * k
    return box(q, (0, .32, 1.02), (.76, 1.02, .36), .16) - g


def car_f(p):
    q = np.abs(p) * A((1, 0, 0)) + p * A((0, 1, 1))
    b = box(q, (0, 0, .58), (.90, 2.12, .25), .13); b = smin(b, box(q, (0, -1.15, .72), (.74, .85, .16), .10), .05)
    b = smax(b, (p[:, 2] - .92) + .10 * np.clip(-p[:, 1] - .9, 0, 2), .05)
    d = smin(b, car_cab(p), .05); d = smin(d, box(q, (0, 2.0, .98), (.80, .14, .025), .02), .03)
    for y in (-1.32, 1.32):
        d = smax(d, -np.maximum(np.hypot(p[:, 1] - y, p[:, 2] - .36) - .43, .58 - q[:, 0]), .03)
    return d


def wheel(e, x, y, r=.36, w=.13):
    o_ = link(bpy.data.objects.new("w", None)); o_.location = (x, y, r); o_.parent = e; dk = pbr("#15141a", .8)
    for prof, m in (([(0, -w * .7), (r * .60, -w * .7), (r * .66, -w), (r * .93, -w), (r, -w * .7), (r, w * .7), (r * .93, w), (r * .66, w), (r * .60, w * .7), (0, w * .7)], dk), ([(0, -w * .95), (r * .22, -w * .95), (r * .56, -w * .75), (r * .56, w * .75), (r * .22, w * .95), (0, w * .95)], pbr("#d8dce2", .25, .9))):
        o = lathe(prof, m, seg=30, rot=(0, PI / 2, 0)); o.parent = o_
    for k in range(5):
        a = k * 2 * PI / 5; q = cube((0, r * .36 * math.cos(a), r * .36 * math.sin(a)), (w * 2.0, r * .12, r * .16), dk, .01, (a, 0, 0)); q.parent = o_
    return o_, r


class Wheels:
    def key(self, f, M, run=0.0, steer=0.0, **_):
        put(self.e, M, f)
        for i, (w, r) in enumerate(self.W):
            put(w, T(*w.location) @ R(0, 0, steer if i < 2 else 0) @ R(run / r, 0, 0), f)


class Car(Wheels):
    """our own little car. nose toward -y"""

    def __init__(self, c="#f2c22e", stripe=None, bar=False, lamps=4.0):
        self.e = link(bpy.data.objects.new("car", None)); P = []; m = pbr(c, .28, .1, coat=1.0); b = pbr("#1c1c22", .5)
        v, t, _ = mesh("carb4", car_f, (-1.0, -2.3, .2), (1.0, 2.3, 1.5), .028); P.append(meshobj("carb", v, t, m))
        def gf(p):
            q = np.abs(p) * A((1, 0, 0)) + p * A((0, 1, 1)); d = smax(np.abs(car_cab(p, .006)) - .012, np.abs(p[:, 2] - 1.10) - .155, .01)
            post = np.minimum(np.abs(p[:, 1] - .42) - .035, np.abs(q[:, 0] - .60) + np.minimum(np.abs(p[:, 1] + .36), np.abs(p[:, 1] - 1.0)) - .10)
            return smax(d, -post, .008)
        v, t, _ = mesh("carg4", gf, (-1.0, -.9, .85), (1.0, 1.6, 1.36), .020); P.append(meshobj("glass", v, t, GLASS("#16242e")))
        if stripe:
            f2 = lambda p: smax(np.abs(car_f(p) - .003) - .008, np.abs(np.abs(p[:, 0]) - .17) - .085, .004)
            v, t, _ = mesh("cars4", lambda p: smax(f2(p), .5 - p[:, 2], .01), (-.4, -2.3, .4), (.4, 2.3, 1.5), .024); P.append(meshobj("stripe", v, t, pbr(stripe, .3, coat=1.0)))
        for s in (-1, 1):
            P += [cyl((s * .64, -2.06, .66), (s * .64, -2.15, .66), .125, b, 24), cyl((s * .64, -2.14, .66), (s * .64, -2.17, .66), .10, glow("#fff0c0", lamps), 24), cube((s * .62, 2.12, .70), (.36, .06, .11), glow("#ff2a1a", 2.2), .02)]
        P += [cube((0, -2.12, .52), (.78, .08, .16), b, .03), cube((0, -2.13, .36), (1.66, .12, .10), pbr("#c8ccd2", .25, .9), .03), cube((0, 2.13, .38), (1.66, .12, .10), pbr("#c8ccd2", .25, .9), .03)]
        if bar:
            P += [cube((0, .32, 1.38), (.26, .2, .05), b, .01), cube((-.26, .32, 1.41), (.36, .18, .12), glow("#ff2a2a", 3.0), .04), cube((.26, .32, 1.41), (.36, .18, .12), glow("#2a6aff", 3.0), .04)]
        for o in P:
            o.parent = self.e
        self.W = [wheel(self.e, s * .80, y) for y in (-1.32, 1.32) for s in (-1, 1)]


class Truck_(Wheels):
    """the white truck with one red stripe. remember it"""

    def __init__(self):
        self.e = link(bpy.data.objects.new("truck", None)); w, b, rd = pbr("#f2f0ea", .45, var=.04), pbr("#23232a", .5), pbr("#d42a22", .4)
        P = [cube((0, 1.5, 2.0), (2.3, 4.6, 2.7), w, .06), cube((0, 1.5, 1.75), (2.33, 4.62, .34), rd, .02), cube((0, -1.75, 1.45), (2.1, 1.6, 1.7), w, .18), cube((0, -2.57, 1.78), (1.75, .06, .72), GLASS("#14202a"), .04), cube((0, -2.56, 1.22), (2.0, .08, .16), rd, .02), cube((0, -2.60, .90), (1.25, .08, .34), b, .04), cube((0, -2.66, .58), (2.2, .16, .26), pbr("#b8bcc2", .3, .9), .05), cube((0, 1.0, .60), (.9, 6.4, .2), b, .02)]
        for s in (-1, 1):
            P += [cyl((s * .84, -2.58, .92), (s * .84, -2.68, .92), .17, b, 26), cyl((s * .84, -2.67, .92), (s * .84, -2.70, .92), .14, glow("#fff2c8", 6), 26), cube((s * 1.07, -1.8, 1.78), (.05, .8, .62), GLASS("#14202a"), .02), cube((s * 1.25, -2.4, 1.8), (.10, .10, .46), b, .02)]
        for o in P:
            o.parent = self.e
        self.W = [wheel(self.e, s * .95, y, .50, .19) for y in (-1.8, 1.4, 2.7) for s in (-1, 1)]


class Bus(Wheels):
    """a round city bus with an open windscreen, so we can see who took it"""

    def __init__(self, c="#22b0a0"):
        self.e = link(bpy.data.objects.new("bus", None)); m, b, w = pbr(c, .35, coat=.8), pbr("#1c1c22", .5), pbr("#f6efdf", .5)
        def f(p):
            q = np.abs(p) * A((1, 0, 0)) + p * A((0, 1, 1)); d = box(q, (0, 0, 1.72), (1.22, 4.0, 1.34), .20); d = smax(d, -box(q, (0, .1, 1.85), (1.10, 3.9, 1.12), .10), .02)
            d = smax(d, -box(q, (0, -4.0, 2.05), (1.02, .5, .62), .10), .02)
            for k in range(6):
                d = smax(d, -box(q, (1.2, -2.6 + k * 1.15, 2.10), (.3, .48, .42), .06), .02)
            return d
        v, t, _ = mesh("busb3", f, (-1.35, -4.15, .3), (1.35, 4.15, 3.2), .040); P = [meshobj("busb", v, t, m)]
        P += [cube((0, -4.02, 1.10), (2.30, .06, .16), w, .02), cube((0, -4.05, .55), (2.2, .16, .22), b, .05), cube((0, -4.0, 2.88), (1.5, .08, .24), b, .03), cube((0, .1, .80), (2.1, 7.6, .1), b, 0)] + [cube((s * 1.225, 0, 1.30), (.03, 7.4, .20), w, .01) for s in (-1, 1)]
        for s in (-1, 1):
            P += [cyl((s * .86, -4.0, .92), (s * .86, -4.06, .92), .16, b, 26), cyl((s * .86, -4.05, .92), (s * .86, -4.09, .92), .13, glow("#fff2c8", 5), 26)]
        P.append(hoop(.28, .022, b, T(0, -3.55, 1.72) @ R(-.9 + PI / 2 * 0, 0, 0)))
        for o in P:
            o.parent = self.e
        text("NOPE", .30, glow("#ffb020", 1.8), T(0, -4.05, 2.88), .004).parent = self.e
        self.W = [wheel(self.e, s * 1.02, y, .46, .16) for y in (-2.7, 2.6) for s in (-1, 1)]


def piano():
    b, w = pbr("#16131a", .15, coat=1.0), pbr("#f6f2e8", .3)
    P = [cube((0, .15, .70), (1.5, .55, 1.30), b, .03), cube((0, -.22, .62), (1.5, .36, .12), b, .03), cube((0, .12, 1.38), (1.58, .64, .06), b, .02), cube((0, -.24, .69), (1.36, .24, .03), w, .004)] + [cube((-.62 + k * .135 + (k % 3 == 0) * .02, -.20, .715), (.05, .15, .03), b, .003) for k in range(10)] + [cube((s * .68, -.30, .28), (.08, .10, .56), b, .02) for s in (-1, 1)]
    return bundle(P, "piano")


def aeroplane(c="#e8442e"):
    m, w, b = pbr(c, .3, coat=.8), pbr("#f8f2e4", .4), pbr("#1c1c22", .5)
    P = [lathe([(0, -2.0), (.28, -1.95), (.48, -1.6), (.55, -.6), (.46, .8), (.20, 2.3), (0, 2.4)], m, seg=30, rot=(-PI / 2, 0, 0)), cube((0, -.5, .42), (7.0, 1.0, .10), w, .04), cube((0, 2.1, .10), (2.2, .55, .07), w, .03), cube((0, 2.15, .55), (.07, .6, .9), m, .03), cube((0, .15, .62), (.55, .8, .34), GLASS(), .12)]
    pr = bundle([cube((0, -2.08, 0), (2.0, .04, .16), b, .02), lathe([(0, -2.28), (.10, -2.18), (.14, -2.0), (0, -2.0)], pbr("#f2c22e", .3), seg=20, rot=(-PI / 2, 0, 0))], "prop"); e = bundle(P + [pr], "plane"); e["_"] = 1
    return e, pr


def hoop(R0, r, m, M=None):
    bpy.ops.mesh.primitive_torus_add(major_radius=R0, minor_radius=r, major_segments=56, minor_segments=10); o = bpy.context.object; o.data.materials.append(m); o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
    if M is not None:
        o.matrix_world = M
    return o


# ------------------------------------------------------------------------------------------------ game things
class Ring:
    """what the player has under his feet: somebody is holding this one's controls"""

    def __init__(self, c="#b8ff2a"):
        m = glow(c, 3.0); self.e = bundle([hoop(.55, .022, m)] + [cyl((.66 * math.cos(a), .66 * math.sin(a), .01), (.80 * math.cos(a), .80 * math.sin(a), .01), .06, m, 3, r2=.005) for a in (0, PI / 2, PI, 3 * PI / 2)], "ring")

    def key(self, f, at, k=1.0):
        s = max(1e-4, k * (1 + .16 * NOW["J"])); put(self.e, T(at[0], at[1], .03 + at[2]) @ R(0, 0, 1.4 * (NOW["k"] + NOW["e"])) @ Matrix.Diagonal((s, s, 1, 1)), f); self.e.keyframe_insert("scale", frame=f)


class Cubes:
    """what people here are made of: on the way in they fall together, on the way out they fly apart"""

    def __init__(self, n=70, seed=0, c=("#fff2c0", "#ffb52e", "#58e0ff")):
        r = np.random.default_rng(seed); self.L = []; base = [cube((0, 0, 0), (1, 1, 1), glow(k, 1.9), .05) for k in c]
        for i in range(n):
            o = base[i] if i < len(c) else dup(base[i % len(c)]); o.visible_shadow = False
            z = r.uniform(.05, 1.75); a = r.uniform(0, 6.28); self.L.append((o, Vector((.20 * math.cos(a), .14 * math.sin(a), z)), Vector((math.cos(a), math.sin(a), r.normal(.4, .5))).normalized() * r.uniform(.8, 2.6), r.uniform(.03, .075), r.uniform(0, 6, 3), r.uniform()))
        self.l = light("POINT", (0, 0, -50), (0, 0, 0), 0, "#8fe0ff", .3)

    def key(self, f, at, a, into=False):
        """a: seconds since they began. into: they gather; else they burst"""
        at = Vector(at); live = 0 <= a < (.75 if into else 1.1)
        for o, p, v, s, rot, u in self.L:
            if not live:
                M = T(0, 0, -70) @ Matrix.Scale(1e-4, 4)
            elif into:
                q = max(0, 1 - a / (.35 + .35 * u)); M = Matrix.Translation(at + p + v * q * 1.1 + Vector((0, 0, 1.6 * q * q))) @ R(*(x * q for x in rot)) @ Matrix.Scale(max(1e-4, s * min(1, 3 * q)), 4)
            else:
                g = 1 - math.exp(-a / .16); M = Matrix.Translation(at + p + v * g * (1 + .3 * a) + Vector((0, 0, 1.3 * a))) @ R(*(x + 4 * a for x in rot)) @ Matrix.Scale(max(1e-4, s * (1 - a / 1.1)), 4)
            put(o, M, f); o.keyframe_insert("scale", frame=f)
        self.l.location = at + Vector((0, -.4, 1.1)); self.l.data.energy = 160 * math.exp(-a / .2) if live else 0; self.l.keyframe_insert("location", frame=f); self.l.data.keyframe_insert("energy", frame=f)


def edge_set(mood="dusk"):
    """where the map stops: the road simply ends, and under it there is nothing but grid"""
    air(mood, 1.5); r = np.random.default_rng(4); m = road_mat(); d = pbr("#2a2440", .8); g = glow("#4a7aff", 1.6)
    cube((0, 13, -.5), (9, 25, 1.0), m, .02); cube((0, .52, -.55), (9.02, .06, .9), d, 0)
    for x in np.linspace(-4.4, 4.4, 9):
        cube((x, .47, -.55), (.03, .03, .9), g, 0); cube((x, -6, -3.0), (.02, 60, .02), g, 0)
    for z in (-.15, -.55, -.95):
        cube((0, .47, z), (9, .03, .03), g, 0)
    for y in np.linspace(-5, 12, 14):
        cube((0, y, -3.0), (40, .02, .02), g, 0)
    for k in range(6):
        cube((0, 2.6 + k * 2.2, .006), (.14, 1.1, .012), pbr("#f2c94a", .8), 0)
    for s in (-1, 1):
        for i in range(3):
            block((s * 5.0, 5.0 + i * 4.6, 0), 4.4, 6 + 1.7 * ((i + (s > 0)) % 2), -s * PI / 2, TINTS[(2 * i + (s > 0)) % 6], i + 11 + 4 * (s > 0))
    return [cube((r.uniform(-3.5, 3.5), r.uniform(-1.4, .1), 0), (r.uniform(.4, .9), r.uniform(.4, .8), .3), m, .03) for _ in range(9)]
