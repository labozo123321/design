"""The beer hall and its pillar, a workshop, streets, a railway platform, a border. Clocks, mostly."""
import os, sys
HERE13 = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE13)
import script, groove
sys.path += [os.path.join(HERE13, "../extra")]
import importlib.util
_s = importlib.util.spec_from_file_location("town", os.path.join(HERE13, "../extra/town.py")); _m = importlib.util.module_from_spec(_s); sys.modules["town"] = _m; _s.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_m).items() if not k.startswith("__")})
from machines import Tank, Truck
import troops

BRASS = lambda: pbr("#d9a441", .25, 1.0, bump=(60, .1, .002), var=.08)
STEEL = lambda: pbr("#9aa0a8", .3, 1.0)
CREAM = "#f2e8cf"


def u_():
    return NOW["j"] + NOW["e"]


def lights(key="#ffd9a0", ke=300, rim="#ff8a3a", re=520, rim2="#5a9aff", re2=420, amb="#1c2036", a=.7, y=1.0, z=1.2):
    world(amb, a)
    k = light("AREA", (-1.9, y - 3.2, 2.9), (0, y, z), ke, key, 1.3); light("AREA", (3.0, y + 2.4, 3.0), (0, y, z), re, rim, 1.2); light("AREA", (-3.0, y + 2.4, 2.8), (0, y, z), re2, rim2, 1.2)
    return k


# ------------------------------------------------------------------------------------------------ the hall
def window(x, y, z, w=1.1, h=2.4, rot=0.0, c="#8fb8d8", e=1.6):
    M = T(x, y, z) @ R(0, 0, rot); fr = pbr("#e8dcc0", .6)
    def bx(c_, s_, m, b=.01):
        o = cube((0, 0, 0), s_, m, b); o.matrix_world = M @ T(*c_)
    bx((0, .02, 0), (w, .04, h), glow(c, e), 0); bx((0, 0, h / 2 + .06), (w + .24, .16, .12), fr); bx((0, 0, -h / 2 - .06), (w + .30, .24, .12), fr)
    for s in (-1, 1):
        bx((s * (w / 2 + .05), 0, 0), (.10, .14, h + .1), fr)
    bx((0, -.01, 0), (.05, .06, h), fr, 0)
    for q in (-.25, .15):
        bx((0, -.01, q * h), (w, .06, .05), fr, 0)


class Lamps:
    """wheels of bulbs on chains; they can go out"""

    def __init__(self, at=((0, 1.0, 4.3), (0, 6.0, 4.3)), e=260, r=.75):
        self.e = e; self.L = []
        for x, y, z in at:
            hoop(r, .035, wood("#4a2c18", .5, 6), T(x, y, z)); cyl((x, y, z), (x, y, z + 3), .012, pbr("#1a1512", .5), 8)
            for k in range(8):
                a = k * PI / 4; q = (x + r * math.cos(a), y + r * math.sin(a), z + .09); cyl((x, y, z + .6), (q[0], q[1], z), .006, pbr("#1a1512", .5), 6); o = ell_(.055, glow("#ffd890", 9)); o.location = q; self.L.append(o)
            l = light("POINT", (x, y, z - .1), (0, 0, 0), e, "#ffcf8a", .5); self.L.append(l)

    def key(self, f, k):
        for i, o in enumerate(self.L):
            if o.type == "LIGHT":
                o.data.energy = self.e * k; o.data.keyframe_insert("energy", frame=f)
            else:
                o.scale = (max(1e-3, .35 + .65 * k if k > .02 else 1e-3),) * 3; o.keyframe_insert("scale", frame=f)


def column(x=0.0, y=4.2, w=.95, h=5.6, drape=True):
    """the pillar. plaster above, timber panels below"""
    cube((x, y, h / 2), (w, w, h), pbr(CREAM, .85, bump=(7, .3, .01), var=.06), .02); wd = wood("#7a4a26", .45, 5)
    cube((x, y, 1.15), (w + .10, w + .10, 2.3), wd, .02); cube((x, y, 2.34), (w + .22, w + .22, .10), wood("#5a3418", .45, 5), .02); cube((x, y, .10), (w + .20, w + .20, .22), wood("#5a3418", .45, 5), .02); cube((x, y, h - .5), (w + .26, w + .26, .16), pbr("#d9a441", .4, .6), .03)
    for s in (-1, 1):
        cube((x + s * .24, y - w / 2 - .055, 1.25), (.36, .03, 1.7), wood("#8f5a30", .45, 6), .012)
    if drape:
        cube((x, y - w / 2 - .02, 3.75), (.72, .05, 2.5), linen("#a81f1c"), .01); cube((x, y - w / 2 - .055, 2.50), (.80, .05, .06), pbr("#d9a441", .3, 1.0), .01)


def podium(at=(0, 2.5, .25)):
    x, y, z = at; a, b = wood("#5a3418", .4, 5), wood("#8f5a30", .4, 5)
    return bundle([cube((x, y, z + .52), (.86, .50, 1.04), a, .02), cube((x, y - .02, z + 1.08), (1.02, .62, .07), b, .02), cube((x, y - .262, z + .55), (.62, .02, .72), b, .02), cyl((x - .16, y - .1, z + 1.1), (x - .16, y - .1, z + 1.40), .008, STEEL(), 8), cyl((x - .16, y - .13, z + 1.40), (x - .16, y - .06, z + 1.44), .035, pbr("#23262c", .3, .8), 16)], "podium")


def mug(s=1.0):
    g = pbr("#e8a63a", .08, coat=1.0); w = pbr("#c8ccd0", .2, .3, coat=1.0); P = [lathe([(0, -.08), (.055, -.08), (.060, -.06), (.055, .07), (0, .07)], g, seg=22), lathe([(0, .065), (.058, .065), (.066, .088), (.045, .112), (0, .118)], pbr("#fbf5e6", .9, bump=(30, .5, .006)), seg=22)]
    for z in (-.075, .02):
        P.append(lathe([(.056, z - .006), (.064, z), (.056, z + .006)], w, seg=22))
    h = [cyl((.056, 0, .045), (.105, 0, .035), .009, w, 10), cyl((.105, 0, .038), (.105, 0, -.030), .009, w, 10), cyl((.105, 0, -.028), (.056, 0, -.040), .009, w, 10)]
    e = bundle(P + h, "mug"); e.scale = (s,) * 3; return e


def table(x, y, L=2.6, n=5, seed=0, rot=0.0, mugs=True):
    r = np.random.default_rng(seed); wd = wood("#a06a38", .5, 5); P = [cube((0, 0, .76), (.74, L, .06), wd, .015)] + [cube((sx * .28, sy * (L / 2 - .3), .37), (.07, .07, .74), wd, .01) for sx in (-1, 1) for sy in (-1, 1)] + [cube((sx * .62, 0, .44), (.26, L, .05), wd, .012) for sx in (-1, 1)]
    if mugs:
        for k in range(n):
            m = mug(); m.location = (r.uniform(-.22, .22), -L / 2 + (k + .5) * L / n, .87); P.append(m)
    e = bundle(P, "table"); e.location = (x, y, 0); e.rotation_euler.z = rot; return e


def hall(win="#7fa8d0", we=1.4, lamps=True, lamp_e=240, tables=True, col_=True, pod=True, wall_="#e8d6a8", clock=None, front_=False):
    """the big room. the stage and the pillar at y = 4, the camera's end at y = -5"""
    plane((0, 2, 0), 13, 18, wood("#6a4428", .45, 7)); up = pbr(wall_, .85, bump=(5, .3, .01), var=.06); wd = wood("#6a3f20", .5, 5); dk = wood("#4a2c18", .5, 5)
    cube((0, 9.05, 2.9), (13, .1, 5.8), up, 0); cube((0, 8.96, .85), (13, .1, 1.7), wd, .01); cube((0, 8.92, 1.74), (13, .16, .10), dk, .02)
    for x in (-4.4, -2.6, 2.6, 4.4):
        window(x, 8.95, 3.35, c=win, e=we)
    for s in (-1, 1):
        cube((s * 6.2, 2, 2.9), (.1, 18, 5.8), up, 0); cube((s * 5.1, 2.5, 3.05), (2.2, 15, .16), wd, .02); cube((s * 4.05, 2.5, 3.85), (.08, 15, .08), dk, .01); cube((s * 4.05, 2.5, 3.2), (.08, 15, .22), dk, .01)
        for k in range(26):
            cube((s * 4.05, -4.6 + k * .56, 3.52), (.05, .05, .62), dk, 0)
        for y in (-1.4, 3.0, 7.0):
            cube((s * 4.10, y, 2.75), (.20, .20, 5.5), wd, .02)
    cube((0, 2, 5.75), (13, 18, .1), wood("#7a5230", .7, 4), 0)
    for k in range(6):
        cube((0, -4 + k * 2.4, 5.55), (13, .22, .30), dk, .02)
    cube((0, 6.0, .125), (5.4, 7.8, .25), wood("#7a4a26", .45, 6), .02)
    if tables:
        for s in (-1, 1):
            for k, y in enumerate((-2.2, .9)):
                table(s * 2.55, y, 2.7, 5, 3 + k + s)
    if col_:
        column()
    if pod:
        podium()
    if clock is not None:
        D_ = Dial(.42); D_.key(1, T(1.62, 8.85, 2.62), clock); D_.key(200, T(1.62, 8.85, 2.62), clock)
    return Lamps(e=lamp_e) if lamps else None


# ------------------------------------------------------------------------------------------------ clocks and the machine
class Dial:
    """a clock face looking at -y. key(f, M, minutes after nine)"""

    def __init__(self, r=.4, rim=None, face=CREAM, sec=False, lum=0.0):
        self.r = r; k = pbr("#1c1a1c", .4); rm = rim or BRASS(); fc = glow(face, lum) if lum else pbr(face, .5, coat=.5)
        P = [lathe([(0, -.02 * r), (r * .96, -.02 * r), (r * .96, .10 * r), (0, .10 * r)], fc, seg=56, rot=(PI / 2, 0, 0)), lathe([(r * .93, -.05 * r), (r * .93, .13 * r), (r * 1.00, .19 * r), (r * 1.10, .12 * r), (r * 1.10, -.05 * r), (r * .93, -.05 * r)], rm, seg=56, rot=(PI / 2, 0, 0))]
        for h in range(12):
            a = h * PI / 6; L = .20 if h % 3 == 0 else .11
            o = cube((0, 0, 0), ((.052 if h % 3 == 0 else .030) * r, .015 * r, L * r), k, 0); o.matrix_world = R(0, a, 0) @ T(0, -.108 * r, (.86 - L / 2) * r); P.append(o)
        self.hh = bundle([cube((0, 0, .22 * r), (.070 * r, .018 * r, .56 * r), k, 0)], "hh"); self.mh = bundle([cube((0, 0, .34 * r), (.046 * r, .018 * r, .80 * r), k, 0)], "mh"); c = cyl((0, -.10 * r, 0), (0, -.17 * r, 0), .05 * r, rm, 18)
        self.sh = bundle([cube((0, 0, .30 * r), (.018 * r, .012 * r, .90 * r), pbr("#d42a22", .4), 0)], "sh") if sec else None
        self.e = bundle(P + [self.hh, self.mh, c] + ([self.sh] if sec else []), "dial")

    def key(self, f, M, m=0.0, s=0.0):
        put(self.e, M, f); put(self.hh, T(0, -.125 * self.r, 0) @ R(0, 2 * PI * (9 + m / 60) / 12, 0), f); put(self.mh, T(0, -.145 * self.r, 0) @ R(0, 2 * PI * m / 60, 0), f)
        if self.sh:
            put(self.sh, T(0, -.160 * self.r, 0) @ R(0, 2 * PI * s / 60, 0), f)


def cog(r=.10, n=14, th=.018, m=None):
    """a brass wheel lying in the xz plane, facing -y"""
    m = m or BRASS(); P = [lathe([(r * .74, -th / 2), (r * .92, -th / 2), (r * .92, th / 2), (r * .74, th / 2), (r * .74, -th / 2)], m, seg=44, rot=(PI / 2, 0, 0)), cyl((0, th, 0), (0, -th, 0), r * .16, m, 18)]
    for k in range(n):
        o = cube((0, 0, 0), (r * .16, th, r * .16), m, .001); o.matrix_world = R(0, 2 * PI * k / n, 0) @ T(0, 0, r * .97); P.append(o)
    for k in range(4):
        o = cube((0, 0, 0), (r * .10, th * .8, r * 1.6), m, 0); o.matrix_world = R(0, PI * k / 4, 0); P.append(o)
    return bundle(P, "cog")


class Machine:
    """a wooden box with two clocks in it, brass wheels and red wire. it is a clock that ends"""

    def __init__(self, s=1.0, lum=.42):
        self.s = s; wd = wood("#8f5a30", .45, 5); dk = wood("#3a2412", .6, 5)
        P = [cube((0, .13, 0), (.92, .03, .60), dk, .004)] + [cube((sx * .46, 0, 0), (.035, .29, .64), wd, .006) for sx in (-1, 1)] + [cube((0, 0, sz * .31), (.95, .29, .035), wd, .006) for sz in (-1, 1)]
        self.D = [Dial(.150, sec=True, lum=lum), Dial(.150, sec=True, lum=lum)]; self.C = [(cog(.095, 14), (.0, .04, .13), 1), (cog(.060, 10), (.095, .04, .012), -1.6), (cog(.075, 12), (-.07, .04, -.04), -1.25), (cog(.045, 9), (.02, .02, -.145), 2.0)]
        rd = pbr("#d42a22", .35, coat=.6); q = [(-.36, -.03, -.18), (-.24, -.09, -.25), (-.05, -.06, -.22), (.10, -.10, -.26), (.28, -.07, -.22), (.36, -.03, -.16)]
        P += [cyl(a, b, .008, rd, 8) for a, b in zip(q, q[1:])] + [cyl((-.36, -.03, -.18), (-.30, .02, -.02), .008, rd, 8), cyl((.36, -.03, -.16), (.30, .02, -.02), .008, rd, 8)]
        for x in (-.12, 0, .12):
            P.append(cyl((x, .06, -.262), (x, .06, .262), .012, BRASS(), 10))
        self.lamp = ell_(.022, glow("#ff3a22", 6)); self.lamp.location = (0, -.10, .245); P.append(self.lamp)
        self.e = bundle(P, "machine")
        for d in self.D:
            d.e.parent = self.e
        for c, _, _ in self.C:
            c.parent = self.e

    def key(self, f, M, m=0.0, turn=0.0, sec=0.0):
        put(self.e, M @ Matrix.Scale(self.s, 4), f)
        for i, d in enumerate(self.D):
            d.key(f, T((-.27, .27)[i], -.02, .03), m, sec)
        for c, p, k in self.C:
            put(c, T(*p) @ R(0, k * turn, 0), f)
        q = 1.0 + .9 * NOW.get("J", 0); self.lamp.scale = (q,) * 3; self.lamp.keyframe_insert("scale", frame=f)


def hammer():
    """head at the origin, handle down -z"""
    return bundle([cyl((0, 0, -.36), (0, 0, .02), .017, wood("#e0b070", .5, 6), 14), cube((0, 0, 0), (.058, .17, .058), pbr("#c8ccd4", .25, 1.0), .008)], "hammer")


def chisel():
    return bundle([cyl((0, 0, -.05), (0, 0, .07), .021, wood("#e8b23a", .4, 6), 14), cube((0, 0, -.12), (.032, .010, .16), pbr("#c8ccd4", .25, 1.0), .002)], "chisel")


def torch():
    """a torch with a blue handkerchief over it"""
    return bundle([cyl((0, 0, 0), (0, .16, 0), .020, pbr("#2a2c30", .3, .8), 18), lathe([(.020, 0), (.036, .05), (.034, .07), (0, .075)], glow("#5aa8ff", 2.6), seg=22, rot=(PI / 2, 0, 0))], "torch")


def suitcase(c="#8a5228"):
    m, b = leather(c), pbr("#d9a441", .3, 1.0)
    return bundle([cube((0, 0, -.24), (.20, .56, .38), m, .03), cube((0, 0, -.24), (.205, .565, .012), leather("#3a2010"), 0), cyl((0, -.08, -.03), (0, .08, -.03), .012, leather("#3a2010"), 10)] + [cube((s_ * .0, y, -.09), (.215, .05, .06), b, .006) for s_ in (0,) for y in (-.17, .17)] + [cyl((0, s * .08, -.05), (0, s * .08, -.03), .010, b, 8) for s in (-1, 1)], "case")


def candle(h=.30, r=.045, seed=0):
    P = [lathe([(0, 0), (r, 0), (r, h - .01), (r * .8, h), (0, h - .012)], pbr("#fff4dc", .5, coat=.3), seg=20), cyl((0, 0, h - .015), (0, 0, h + .02), .004, pbr("#2a1a10", .8), 6)]
    fl = lathe([(0, 0), (.013, .012), (.017, .030), (.010, .060), (0, .090)], glow("#ffb84a", 12), seg=14); fl.location = (0, 0, h + .012); e = bundle(P + [fl], "candle"); return e, fl


def loco(c="#1f4a3a"):
    """a steam engine, nose toward -y"""
    m, b, rd, br = pbr(c, .3, .2, coat=.6), pbr("#1a1a1e", .5), pbr("#c42a20", .4), BRASS(); P = [cyl((0, -3.6, 1.95), (0, 1.2, 1.95), .82, m, 40), cyl((0, -3.75, 1.95), (0, -3.58, 1.95), .86, b, 40), cyl((0, -3.82, 1.95), (0, -3.74, 1.95), .62, b, 34), cyl((0, -3.0, 2.6), (0, -3.0, 3.5), .20, b, 24, r2=.30), cyl((0, -1.4, 2.6), (0, -1.4, 3.05), .28, br, 24), cube((0, 2.1, 2.3), (2.2, 1.9, 2.4), m, .06), cube((0, 2.0, 3.56), (2.5, 2.3, .14), b, .05), cube((0, -.6, .95), (1.9, 6.0, .22), b, .03), cube((0, -3.95, .95), (2.3, .22, .42), rd, .03)]
    for y in (-2.9, -1.0, .6):
        P.append(cyl((0, y - .05, 1.95), (0, y + .05, 1.95), .845, br, 40))
    for s in (-1, 1):
        P += [cyl((s * .72, -4.05, .95), (s * .72, -4.25, .95), .19, b, 22), cyl((s * .70, -3.95, 1.42), (s * .70, -4.05, 1.42), .15, glow("#fff0c0", 9), 24), cube((s * .72, 1.13, 2.75), (.5, .04, .6), glow("#ffcf80", 2.5), .02)]
    P.append(cyl((0, -3.84, 2.78), (0, -3.98, 2.78), .17, glow("#fff0c0", 9), 24)); e = bundle(P, "loco"); W_ = []
    for y, r in ((-2.8, .45), (-1.3, .72), (.35, .72), (1.95, .5)):
        for s in (-1, 1):
            w = bundle([lathe([(0, -.05), (r * .8, -.05), (r, -.08), (r, .06), (0, .06)], rd, seg=36, rot=(0, PI / 2, 0))] + [cube((s * .07, 0, 0), (.02, .06, r * 1.5), pbr("#f2e8cf", .5), 0, (a, 0, 0)) for a in (0, PI / 3, -PI / 3)], "lw"); w.parent = e; w.location = (s * .98, y, r); W_.append((w, r))
    return e, W_


def coach(y=0.0, c="#23354f", lit_=(1, 1, 1)):
    P = [cube((0, y, 2.15), (2.3, 7.0, 2.3), pbr(c, .3, .1, coat=.6), .08), cube((0, y, 3.36), (2.4, 7.1, .22), pbr("#3a3a40", .6), .10), cube((0, y, .92), (2.0, 6.8, .20), pbr("#1a1a1e", .5), .02)]
    for k in range(4):
        for s in (-1, 1):
            P.append(cube((s * 1.15, y - 2.5 + k * 1.65, 2.45), (.05, 1.15, .85), glow("#ffd890", 2.6), .02)); P.append(cube((s * 1.16, y - 2.5 + k * 1.65, 1.62), (.05, 1.3, .06), BRASS(), .01))
    return bundle(P, "coach")


def fogbank(n=9, seed=1, box_=((-3, 2, .2), (3, 9, 1.6)), c="#c8d8e8"):
    return Puffs(n, c, seed), box_


def bomber(c="#4a5058"):
    """twin engines, no markings"""
    m, b = pbr(c, .5, .2), pbr("#17191c", .4); P = [lathe([(0, -3.0), (.35, -2.8), (.55, -1.9), (.52, .4), (.28, 3.2), (0, 3.5)], m, seg=26, rot=(-PI / 2, 0, 0)), cube((0, -.3, -.05), (9.0, 1.35, .16), m, .06), cube((0, 3.0, .15), (3.2, .7, .08), m, .03), cube((0, 3.05, .65), (.09, .8, 1.1), m, .03), lathe([(0, -3.05), (.30, -2.85), (.46, -2.3), (.44, -2.2), (0, -2.2)], pbr("#8fb8d0", .08, coat=1.0), seg=22, rot=(-PI / 2, 0, 0))]; pr = []
    for s in (-1, 1):
        P.append(lathe([(0, -1.5), (.30, -1.4), (.34, -.8), (.20, .8), (0, 1.0)], m, (s * 1.75, 0, -.10), 22, (-PI / 2, 0, 0))); q = bundle([cube((0, 0, 0), (1.7, .04, .14), b, .02), cube((0, 0, 0), (.14, .04, 1.7), b, .02)], "pr"); q.location = (s * 1.75, -1.55, -.10); pr.append(q)
    return bundle(P + pr, "bomber"), pr


def eurostreet(mood="dawn", seed=5, fog=True):
    """a morning in Munich"""
    sky = dict(dawn=("#ffd0a0", "#5a86c8", "#fff0c8"), war=("#c0421a", "#1c0a14", "#ffb040"), night=("#1c3a6a", "#060c1c", "#4a7ab0"))[mood]
    wall(sky[0], sky[1], y=60, w=130, h=70, z=16, glow=sky[2], gx=.5, gz=6, gr=12, mid=.36)
    tint = dict(dawn=("#d99a5a", "#c86a50", "#e8c88a", "#7a9ab0"), war=("#7a4030", "#6a382c", "#86503a"), night=("#4a5a7a", "#5a5a80", "#6a6a8a"))[mood]
    street(tint, "#ffc46a", 7.6, 1.2, 4, .15 if mood == "dawn" else .4, seed, dict(dawn="#a89c90", war="#5a4640", night="#4a4e60")[mood], far=dict(dawn="#c8a890", war="#2a1014", night="#1a2440")[mood])


class Limo(Wheels):
    """a long black car of the thirties, nose toward -y. no badges"""

    def __init__(self, c="#1c1e26", lamps=9):
        self.e = link(bpy.data.objects.new("limo", None)); m, k, ch = pbr(c, .18, .2, coat=1.0), pbr("#121216", .6), pbr("#d8dce2", .18, 1.0); P = []
        P += [cube((0, -1.15, .92), (.86, 2.0, .56), m, .16), cube((0, .85, .95), (1.42, 2.3, .62), m, .16), cube((0, .85, 1.48), (1.30, 1.95, .62), m, .20), cube((0, -.14, 1.50), (1.10, .05, .40), GLASS("#8aa8c8"), .02), cube((0, 0, .52), (1.70, 4.3, .10), k, .02)]
        for s in (-1, 1):
            P += [cube((s * .655, .85, 1.50), (.03, 1.5, .36), GLASS("#16242e"), .02), cube((s * .80, .15, .56), (.32, 1.9, .07), k, .02)]
            for y in (-1.62, 1.45):
                a = [cube((s * .76, y + .47 * math.cos(q), .40 + .47 * math.sin(q)), (.36, .20, .07), m, .025, (q + PI / 2, 0, 0)) for q in np.linspace(.15, PI - .15, 11)]; P += a
            P += [lathe([(0, .10), (.10, .08), (.15, -.02), (.16, -.08), (0, -.08)], ch, (s * .52, -2.08, 1.04), 26, (-PI / 2, 0, 0)), cyl((s * .52, -2.17, 1.04), (s * .52, -2.18, 1.04), .135, glow("#fff0c0", lamps), 26), cyl((s * .52, -2.05, .92), (s * .40, -2.05, .70), .02, ch, 10)]
        P += [cube((0, -2.17, .94), (.60, .08, .80), ch, .05), cube((0, -2.215, .94), (.48, .02, .66), k, .01), cube((0, -2.42, .48), (1.80, .06, .11), ch, .03)] + [cube((-.20 + .08 * i, -2.23, .94), (.018, .015, .64), ch, 0) for i in range(6)]
        for o in P:
            o.parent = self.e
        self.W = [wheel(self.e, s * .76, y, .40, .12) for y in (-1.62, 1.45) for s in (-1, 1)]
