"""24 shots. One man, one night, on the beat."""
import importlib.util
from gear import *
_s = importlib.util.spec_from_file_location("romeshots", os.path.join(HERE, "../rome/shots.py")); _m = importlib.util.module_from_spec(_s); _s.loader.exec_module(_m)
for _k in ("LAUGH GRIN SMIRK DEAD MAD SHOCK blinks bob hit flip shake mix lit push hand_m rod easy follow sway ha laugh merge").split():
    globals()[_k] = getattr(_m, _k)
from anim import *
from groove import env, between, jolt

FORE = Matrix(((0, 1, 0, 0), (0, 0, -1, 0), (-1, 0, 0, 0), (0, 0, 0, 1)))
HH = ("hold", "hold")
TIGHT = dict(frown=.55, worry=-1.0, brow=(-.75, -.75), squint=.45, open=.35)  # shouting through his teeth
YELL = dict(open=.95, worry=-.8, brow=(-.7, -.7), squint=.6, frown=.3)
SAD = dict(frown=.55, worry=.9, brow=(.25, .25), sleepy=.45)


def go(*v):
    """one value per beat, snapping from the last to the next"""
    j, e = NOW["j"], NOW["e"]
    a, b = v[max(0, min(len(v) - 1, j - 1))], v[min(len(v) - 1, j)]
    if isinstance(a, (tuple, list)):
        return tuple(p + (q - p) * e for p, q in zip(a, b))
    return a + (b - a) * e


def kick(last=10, every=3):
    """a gun jumping in the hand"""
    n = NOW["s"] * FPS
    return math.exp(-(n % every) / 1.1) if n < last else 0.0


def two(gun, G, f, pr=(-.7, .6, -.6), pl=(.6, .5, -.8), s=1.0):
    """both hands on it"""
    follow(gun, G, f)
    return {**rod(G @ T(0, 0, -.02), "R", s), **rod(G @ T(0, STEN_FORE, .055) @ FORE, "L", s), "poleR": pr, "poleL": pl}


def one(gun, G, f, side="R", pole=None, s=1.0):
    follow(gun, G, f)
    return {**rod(G @ T(0, 0, -.02), side, s), "pole" + side: pole or ((-.8, .6, -.6) if side == "R" else (.8, .6, -.6))}


def upright(gun, p, f, side="R", lean=0.0, back=0.0, pole=None, out=1):
    """a gun carried barrel up, the fist round it just ahead of the grip, magazine turned outward"""
    sd = -1 if side == "R" else 1
    P = T(*p) @ R(back, lean, 0)
    X = Matrix(((sd * out, 0, 0, 0), (0, 0, sd * out, 0), (0, -1, 0, 0), (0, 0, 0, 1)))  # the gun's own axes, seen from the fist
    follow(gun, P @ X @ T(0, .085, -.045), f)
    return {**rod(P, side), "pole" + side: pole or (sd * .9, .5, -.6)}


def aim(p, yaw=0.0, pitch=0.0, roll=0.0):
    """a gun at p, muzzle to the camera; yaw to his left, pitch up"""
    return T(*p) @ R(0, 0, yaw) @ R(-pitch, 0, 0) @ R(0, roll, 0)


def night(color="#102a66", top="#02030a", glow_="#2c62c4", tint=("#5a5070", "#4a4464", "#6a5a74"), win="#ffae48", lit_=.35, seed=0, W=4.4, y0=1.9, **k):
    wall(color, top, y=44, w=90, h=50, z=12, glow=glow_, gx=.5, gz=6, gr=10, mid=.34)
    street(tint, win, W, y0, 4, lit_, seed, **k)


def fires(P, f, g):
    for x in P:
        x.key(f, g)


# ================================================================================================ shots
def s01(d, T0):
    c = camera(1.5)
    night("#7a2408", "#0a0302", "#ff7a20", ("#6a3a2a", "#5a3024", "#7a4a34"), seed=1, lit_=.3, ground="#5a4640")
    lit("#ffd9a8", 110, (-1.2, -1.8, 2.7), "#ff6a20", 230, (1.6, 1.5, 2.3), "#ff9a3a", 200, (-1.6, 1.4, 2.2), amb="#2a0e04", a=.55)
    H = leo(HH); g1, g2 = sten(), sten()
    B_ = [Blast(p, s, seed=i) for i, (p, s) in enumerate((((-.85, 3.0, 0), 1.45), ((.95, 2.9, 0), 1.35), ((-.75, 4.0, .2), 2.1), ((.70, 3.7, .2), 2.1)))]
    cam = push(c, 1.54, 0, 1.600, 33, .05, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t)
        w = walk(t, .45, 4 * BEAT / 2, .1, .8)
        y = .42 - .20 * t
        for i, b in enumerate(B_):
            b.key(f, since(i))
        a = upright(g1, (-.295, y - .16, 1.29 + .012 * hit(g)), f, "R", -.10, .10)
        b = one(g2, T(.31, y - .16, .98 + .01 * bob(g)) @ R(0, 0, .30) @ R(.35, 0, 0), f, "L", (.9, .6, .0))
        H.key(f, at=(0, y, 0), face=.05, hip=w["hip"], hipr=w["hipr"], bend=w["bend"], footR=w["footR"], footL=w["footL"], fpR=w["fpR"], fpL=w["fpL"], headr=(.02, .04, 0), aim=c.location, aimw=.4, look=(0, .02), **a, **b, **mix(DEAD, SMIRK, go(0, 0, 1, 1)))
        cam(f, t)
    return fr


def s02(d, T0):
    c = camera(1.7)
    wall("#a01a0c", "#0c0202", y=12, w=50, h=26, z=5, glow="#ff5a20", gx=-.2, gz=1.8, gr=3.6, mid=.28)
    cobbles("#4a2a24"); skyline(9.5, "#2a0a08", 24, seed=3, h=(2.0, 3.6), tower=3.4)
    lit("#ffd0a0", 105, (-1.3, -1.8, 2.7), "#ff4a20", 220, (1.7, 1.3, 2.2), "#ff8a40", 160, amb="#2a0604", a=.55)
    A_, B_, D_ = german(1, ("flat", "flat")), german(0, ("flat", "flat")), german(3, ("flat", "flat"))
    sandbags(-1.0, 1.1, -.30, 6, "#7a5a44")
    X = [Blast(p, s, seed=i + 3) for i, (p, s) in enumerate((((-.9, 3.0, .3), 1.0), ((.95, 3.2, .3), 1.0), ((-.15, 3.8, .4), 1.35), ((.7, 2.8, .3), 1.0)))]
    cam = push(c, 1.44, 0, 1.34, 33, .07, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t); J = NOW["J"]
        for i, b in enumerate(X):
            b.key(f, since(i))
        for i, (P, x, y, z, fa) in enumerate(((A_, -.285, .10, -.30, .22), (B_, .02, .44, -.14, 0), (D_, .285, .06, -.24, -.25))):
            dk = -.075 * hit(g, 3) * (1, .8, 1.2)[i]
            up = {**easy(P, "L", ("h", .185, -.03, .030), (-.25, -.05, 1), (-1, 0, -.2), (1, .1, -.5), 1.0)} if i == 2 else {}
            P.key(f, at=(x, y, z + dk), face=fa, bend=(.12, 0, 0), headr=(-.08 + .10 * J, .10 * flip() * (-1) ** i, .12 * flip()), look=(.45 * flip() * (-1) ** i, .1), blink=(0, 0, .0)[i], shrug=.8, **up, **mix(SHOCK, dict(SHOCK, open=.35, grin=.7, frown=.6, round=0), (.0, 1.0, .5)[i]))
        cam(f, t)
    return fr


def s03(d, T0):
    c = camera(1.8)
    night("#12306e", "#02040c", "#3a78d8", seed=2, lit_=.4)
    lit("#e8ecff", 85, (-1.3, -1.9, 2.8), "#4f86ff", 220, (1.7, 1.4, 2.4), "#ffb060", 120, amb="#0a1636", a=.6)
    H = leo(HH); q = sten(); smoke = Puffs(8, "#30405e", 2)
    cam = push(c, 1.42, 0, 1.600, 33, .12, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t)
        smoke.key(f, 1.2 + .5 * t, (.2, 2.4, .5), reach=(1.6, .6, .8), size=(.6, 1.2), life=5, a=.35)
        yaw = go(.55, -.55, 0)
        a = two(q, T(-.15, -.27, 1.17) @ R(0, 0, 1.15) @ R(-.45, 0, 0), f)
        H.key(f, at=(0, 0, 0), face=.05, headr=(.02, go(.05, -.05, .10), yaw * .8), look=(yaw * .8, .02), **a, blink=blinks(t, [1.15]), **mix(dict(DEAD, brow=(.1, .5)), dict(SMIRK, brow=(-.1, 1.0)), go(0, 0, 1)))
        cam(f, t)
    return fr


def tulips(y0=1.2, y1=16, cols=("#d8342a", "#f2b02a", "#e8628a", "#f0e8dc", "#d8342a", "#8a3ab0"), w=1.05):
    r = np.random.default_rng(1)
    v, t, _ = mesh("tulip2", lambda p: smin(ell(p, (0, 0, .10), (.030, .030, .040)), cap(p, (0, 0, .11), (0, 0, .135), .020, .012), .01), (-.04, -.04, .05), (.04, .04, .16), .005)
    for i in range(-5, 6):
        x = i * w
        b = meshobj("tulip", v, t, pbr(cols[i % len(cols)], .5))
        s0 = cyl((0, 0, 0), (0, 0, .08), .006, pbr("#4a7a2a", .6), 6); G = [b, s0]
        y = y0
        while y < y1:
            for k in range(3):
                o = dup(b); o.location = (x + r.normal(0, .15), y + r.uniform(-.1, .1), .18 * r.uniform(.6, 1.2)); o.scale = (1.7,) * 3
            y += .14 + .03 * (y - y0)
        cube((x, (y0 + y1) / 2, .06), (.72, y1 - y0, .22), pbr("#3a6a22", .9, bump=(14, .9, .05), var=.3), .06)


def s04(d, T0):
    c = camera(2.2)
    wall("#f2c878", "#2f6aa8", y=60, w=140, h=70, z=14, glow="#fff2c8", gx=2, gz=4, gr=11, mid=.36, s=1.15)
    plane((0, 26, 0), 90, 60, ground_mat("#4a6a24", "#7a8a34")); tulips()
    m = Mill((-1.75, 9.5, 0), .95, .15); skyline(40, "#7a8a9a", 60, seed=2, h=(2, 4), tower=8)
    lit("#fff0d0", 130, (-1.6, -1.9, 2.8), "#ffe0a0", 190, (1.8, 1.2, 2.5), "#9ac8ff", 110, amb="#7a98b0", a=.6, sun=(2.4, "#ffeac4", (-4, -3, 4)))
    H, W_ = leo(("relax", "relax")), willy(("relax", "relax"))
    W_.count = H.count
    cam = push(c, 1.46, 0, 1.610, 33, .10, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t)
        m.key(f, .35 + .55 * t)
        W_.key(f, at=(.235, .06, 0), face=-.24, **merge(ha(g, 1, .8), laugh(g, 1, .0), dict(headr=(-.05, .08, -.10))), handR=Vector((-.36, .10, 1.49)), rotR=hand_m("R", (-.5, -.75, -.45), (.1, -.2, -1)), poleR=(-.4, 1, -.4))
        H.key(f, at=(-.225, .0, 0), face=.16, bend=(.03, .05, 0), headr=(.0, .05, .06), look=(go(.35, .1, 0, .35), 0), **mix(SMIRK, GRIN, go(0, 1, 1, .4)))
        cam(f, t)
    return fr


def s05(d, T0):
    c = camera(1.8)
    wall("#c8603a", "#1a1030", y=40, w=100, h=50, z=10, glow="#ffc070", gx=-2, gz=3, gr=7, mid=.33)
    plane((0, 16, 0), 60, 44, ground_mat("#3a2a20", "#5a4028")); skyline(30, "#3a1c28", 60, seed=5, h=(2, 4), tower=-6)
    lit("#ffe0b8", 110, (-1.3, -1.9, 2.8), "#ff8a4a", 200, (1.7, 1.4, 2.4), "#8a7aff", 130, amb="#2a1828", a=.6)
    G_ = general(("fist", "fist"))
    K = [cannon() for _ in range(3)]
    for (e, k), (x, y, r) in zip(K, ((1.08, 1.9, -.50), (1.55, 3.6, -.50), (-1.25, 3.0, .55))):
        e.location, e.rotation_euler = (x, y, 0), (0, 0, r)
    F_ = [Blast((0, 0, -9), s, 9, seed=i + 31, e=700, rocks=0, sparks=12, up=.4, life=.62, smoke=False) for i, s in enumerate((.46, .62, .60))]
    sm = [Puffs(7, "#8a7068", i) for i in range(3)]
    cam = push(c, 1.42, 0, 1.565, 33, .10, dur=d, T0=T0)
    ON = ((0, 2), (0, 1, 3), (0, 1, 2, 3))

    def fr(f, t):
        g = T0 + env(t)
        bpy.context.view_layer.update()
        for i, (e, k) in enumerate(K):
            last = max([since(j) for j in ON[i] if since(j) >= 0] or [9])
            r = .34 * math.exp(-last / .20)
            k.location = (0, r, 1.02 + .3 * r); k.keyframe_insert("location", frame=f)
            M = T(*e.location) @ R(0, 0, e.rotation_euler.z) @ T(0, r, 1.02) @ R(-.30, 0, 0) @ T(0, 0, -.055)
            p = (M @ T(0, -2.3, .05)).translation
            F_[i].c = p.copy(); F_[i].key(f, last)
            sm[i].key(f, last, p, reach=(.6, .6, .5), size=(.30, .60), life=1.1, span=.08, spread=(.12, .12, .1), a=.6)
        up = go(0, 1, 0, 1)
        G_.key(f, at=(-.13, .02, 0), face=.22, headr=(-.04, .04, go(.25, -.05, .25, -.05)), look=(go(.4, 0, .4, 0), .02), **easy(G_, "R", Vector((-.335, -.20, 1.42 + .16 * up)), (-.25, -.5, .8), (1, -.3, 0), (-.8, .5, -.5)), **mix(dict(YELL, open=.35), YELL, up))
        cam(f, t)
    return fr


def cellar(c="#6a4428", lamp_="#ffb050"):
    wall("#4a2408", "#080301", y=3.4, w=16, h=10, z=2.5, glow="#c86a20", gx=0, gz=1.5, gr=1.4, mid=.3)
    for x in (-1.0, .0, 1.0):
        cube((x, 2.2, 2.62), (.16, 3.4, .18), wood(c, .7, 4), .02)
    cube((0, 1.4, 2.45), (4, .20, .20), wood(c, .7, 4), .02)
    for x in (-1.15, 1.15):
        cube((x, 2.5, 1.3), (.18, .18, 2.6), wood(c, .7, 4), .02)
    r = np.random.default_rng(4)
    for z in (.95, 1.55, 2.1):
        cube((0, 2.95, z), (2.6, .3, .045), wood(c, .7, 4), .01)
        x = -1.15
        while x < 1.15:
            k = r.uniform(.05, .075)
            lathe([(0, 0), (k, 0), (k, .16), (k * .7, .20), (k * .7, .24), (0, .24)], pbr(("#7a8a3a", "#a5502a", "#c89a4a")[r.integers(3)], .15, coat=.6), (x, 2.88, z + .022), 20)
            x += r.uniform(.16, .28)


def s06(d, T0):
    c = camera(1.6)
    cellar()
    lit("#ffc880", 120, (.1, -1.9, 2.5), "#ff8a30", 120, (1.7, 1.2, 2.3), "#6a8aff", 90, amb="#1e0e04", a=.55)
    M_, K_, O_ = woman(("flat", "flat")), kid(("fist", "fist")), granny()
    lp = pendant((0, .72, 2.02), 3.0, 40, "#ffb050", .10)
    D_ = Confetti(60, ((-.8, -.35, .9), (.8, 1.6, 2.4)), ("#8a7050", "#6a5440"), 2, .010); pf = Puffs(8, "#7a5a3a", 3)
    cam = push(c, 1.32, 0, 1.490, 33, .10, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t); J = NOW["J"]
        D_.key(f, g * 1.6)
        pf.key(f, NOW["s"] + .06, (0, .9, 2.35), reach=(.6, .5, -.9), size=(.18, .34), life=1.0, span=.1, spread=(.7, .3, .02), up=1, a=.35)
        up = go(.0, 1, .4, 1)
        O_.key(f, at=(-.31, .36, .04), face=.28, headr=(-.10 * up + .08 * J, .08, .05), look=(.1, .35 * up), shrug=.7, **mix(SAD, dict(SHOCK, open=.3, worry=1), .5 * up))
        M_.key(f, at=(.12, .20, 0), face=-.10, bend=(.10, 0, 0), headr=(-.12 * up + .10 * J, -.08, 0), look=(-.05, .40 * up), shrug=.8, **mix(dict(SAD, wide=.4), dict(SHOCK, open=.45, worry=1.0), up), handR=Vector((-.150, -.085, 1.005)), rotR=hand_m("R", (.15, -.75, -.60), (.35, .3, -.9)), poleR=(-.9, .3, -.4), handL=Vector((.165, -.085, 1.005)), rotL=hand_m("L", (-.15, -.75, -.60), (-.35, .3, -.9)), poleL=(.9, .3, -.4))
        K_.key(f, at=(.005, -.13, 0), face=.02, headr=(-.06 * up + .08 * J, .05 * flip(), 0), look=(.0, go(0, .4, 0, .02)), shrug=.9, **mix(dict(SAD, wide=.6, sleepy=0), dict(SHOCK, worry=1), up))
        cam(f, t)
    return fr


def s07(d, T0):
    c = camera(1.8)
    wall("#0e2a62", "#02040c", y=50, w=120, h=60, z=12, glow="#2f6ad0", gx=1, gz=3, gr=9, mid=.32)
    plane((0, 20, 0), 80, 54, ground_mat("#0f1e30", "#1a2e3c")); skyline(24, "#070c1c", 60, seed=4, h=(2.4, 4.6), tower=3.0, win="#ffae48")
    lit("#c8d8ff", 70, (-1.4, -1.9, 2.7), "#4f8aff", 230, (1.7, 1.3, 2.4), "#7aa0ff", 150, amb="#0a1636", a=.6)
    r = np.random.default_rng(2)
    for i in range(170):  # reeds, out of focus at the sides
        s = r.choice((-1, 1)); x = s * r.uniform(.42, 1.6); y = r.uniform(.5, 3.4)
        o = cyl((x, y, 0), (x + r.normal(0, .10), y + r.normal(0, .08), r.uniform(.9, 1.75)), .008, pbr("#1c3240", .8), 6, r2=.002)
    H, W_ = leo(("point", "hold")), willy(("hold", "point")); q = sten()
    B1 = cone((-7, 21, 1.6), .1, 1.5, 24, "#dfe9ff", .9); sp = light("SPOT", (0, 6, 3.4), (0, 0, .9), 0, "#dfe9ff", .15, angle=.5, blend=.6)
    cam = push(c, 1.56, .02, 1.340, 33, .05, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t)
        a = go(-1.05, -.15, .55, 1.25)
        put(B1, T(.4, 21, 2.6) @ R(PI / 2 + PI, 0, 0) @ R(0, a, 0), f) if False else None
        B1.rotation_mode = "XYZ"; B1.location = (.8, 20, 2.4); B1.rotation_euler = (0, -PI / 2 - .35 + .9 * a, PI); B1.keyframe_insert("rotation_euler", frame=f)
        sp.data.energy = 900 * max(0, 1 - abs(a) * 1.7); sp.data.keyframe_insert("energy", frame=f)
        dk = go(0, .13, .15, 0)
        H.key(f, at=(-.215, 0, -.27 - dk), face=.15, bend=(.22, 0, 0), headr=(-.10, .06, go(.2, .3, 0, 0)), look=(go(.1, .5, .1, 0), .04), **easy(H, "R", ("h", -.012, -.205, -.180), (.10, .05, 1), (.95, .15, 0), (-.55, -.05, -1), .45, .17), **mix(dict(SMIRK, round=.4), dict(DEAD, wide=.4, sleepy=0, brow=(.3, .7)), go(0, 1, .5, 0)))
        b = one(q, T(.41, -.22, .80 - dk) @ R(0, 0, .25) @ R(-1.1, 0, 0), f, "R", (-.4, .8, -.5))
        W_.key(f, at=(.285, .18, -.25 - dk * 1.1), face=-.22, bend=(.22, 0, 0), headr=(-.10, -.05, go(-.1, -.3, -.2, .1)), look=(go(-.3, -.5, .2, -.2), .06), **b, **mix(dict(GRIN, brow=(.4, .4)), dict(SHOCK, open=.1, round=0, grin=.6, frown=.3), go(0, 1, .6, 0)))
        cam(f, t)
    return fr


def s08(d, T0):
    c = camera(1.9)
    night("#8a1408", "#0a0101", "#ff4a1c", ("#5a2420", "#4a1c1a", "#6a2c24"), seed=5, lit_=.18, ground="#4a2a28", W=4.6)
    lit("#ffd0a8", 90, (-1.3, -1.8, 2.6), "#ff3a1a", 260, (1.6, 1.4, 2.3), "#ff6a30", 180, amb="#2a0604", a=.55)
    W_ = willy(("relax", "relax"), under=True); E_ = german(2, HH); q = mg(); hp = helmet_prop()
    sandbags(-1.0, 1.0, 2.42, 6, "#4a3a30", seed=3); light("AREA", (.9, 1.7, 2.3), (.3, 3.0, 1.3), 45, "#ffb070", .5)
    m = Muzzle(q, 1.45, 9, 12, 160, 2, 11, seed=2, color="#ff8a4a")
    cam = push(c, 1.36, 0, 1.585, 33, .10, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t); s2 = since(2)
        k = .035 * kick(11, 2) * (NOW["j"] >= 1)
        G = aim((.30, 2.55 + k, 1.23), .11 - .03 * NOW["p"], .02)
        follow(q, G, f); m.key(f, G, (1, 2, 3), speed=17)
        E_.key(f, at=(.34, 3.10, 0), face=.05, bend=(.22, 0, 0), headr=(.05, .10, 0), **rod(G @ T(0, 0, -.02), "R"), **rod(G @ T(.02, .16, .06) @ FORE, "L"), poleR=(-1, .3, -.2), poleL=(1, .3, -.2), **YELL)
        fall = 0 if s2 < 0 else 1 - math.exp(-(s2 + .03) / .10)
        W_.key(f, at=(-.06 - .30 * fall, -.02 + .10 * fall, -1.25 * fall), face=.10 + .5 * fall, bend=(-.25 * fall, .35 * fall, 0), headr=(go(0, -.12, -.35, -.35), .06, go(.1, -.35, 0, 0)), look=(go(0, -.5, 0, 0), .02), blink=1 if NOW["j"] >= 2 else 0, **mix(GRIN, SHOCK, go(0, 1, .6, .6)))
        if s2 < 0:
            put(hp, T(0, 0, -30), f)
        else:
            a = s2 * (.55 if s2 > .12 else 1)
            put(hp, T(-.10 + .28 * a, -.12, 1.62 + 1.55 * a - 2.1 * a * a) @ R(3.0 * a, 1.6 * a, .8 * a) @ Matrix.Scale(1.10, 4), f)
            hp.keyframe_insert("scale", frame=f)
        for o in W_.head.e.children_recursive:
            if o.name.startswith(("helm", "gstrap", "lathe", "box", "chin")):
                o.hide_render = s2 >= 0; o.keyframe_insert("hide_render", frame=f)
        W_.head.hair.hide_render = s2 < 0; W_.head.hair.keyframe_insert("hide_render", frame=f)
        cam(f, t)
    return fr


def s09(d, T0):
    c = camera(1.6)
    wall("#1a3458", "#03060e", y=40, w=90, h=50, z=12, glow="#4a78a8", gx=0, gz=4, gr=8, mid=.33)
    cobbles("#2a3444", .30); skyline(20, "#0a1220", 44, seed=6, h=(2.4, 4.4), tower=-2.6)
    lit("#d0dcf0", 95, (-1.4, -1.8, 2.6), "#5a90d8", 210, (1.7, 1.3, 2.4), "#90b0d8", 110, amb="#101c30", a=.65)
    H = leo(("open", "open")) if "open" in B.HANDS else leo(("offer", "offer")); hp = helmet_prop()
    Rn = Rain(190)
    cam = push(c, 1.42, 0, 1.560, 34, .10, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t); Rn.key(f, NOW["t"])
        u = go(0, 0, .15, 1)
        z = 1.13 - .02 * u
        put(hp, T(0, -.335, z) @ R(-.45, 0, .06) @ Matrix.Scale(1.02, 4), f)
        H.key(f, at=(0, .06, 0), face=.0, bend=(.12 - .08 * u, 0, 0), headr=(K(u, (0, .34), (1, -.05)), .07 - .05 * u, .05 * (1 - u)), aim=None, look=(0, -.32 + .34 * u), blink=go(0, .9, .0, 0) * (1 if NOW["j"] < 2 else 0), shrug=.3,
              handR=Vector((-.165, -.27, z - .055)), rotR=hand_m("R", (.55, -.8, .1), (.45, .1, .9)), poleR=(-.9, .4, -.6), handL=Vector((.165, -.27, z - .055)), rotL=hand_m("L", (-.55, -.8, .1), (-.45, .1, .9)), poleL=(.9, .4, -.6), **mix(SAD, dict(MAD, frown=.45, press=.4), u))
        cam(f, t)
    return fr


def s10(d, T0):
    c = camera(1.7)
    wall("#9a1408", "#080101", y=5.5, w=26, h=15, z=3, glow="#ff4a1c", gx=0, gz=1.55, gr=1.9, mid=.28)
    lit("#ffd8b0", 120, (-1.2, -1.9, 2.8), "#ff4a20", 240, (1.7, 1.3, 2.3), "#ff7a3a", 200, amb="#2a0604", a=.55)
    H = leo(HH); g1, g2 = sten(), sten(); e_ = Embers((0, .9, .4), 40, 1.5, spread=.8)
    cam = push(c, 1.58, 0, 1.600, 33, .10, dur=d, T0=T0, pump=.02)

    def fr(f, t):
        g = T0 + env(t); e_.key(f, g)
        u, v = go(0, 1, 1, 1), go(0, 0, 1, 1)
        def G(s, k):
            return T(s * (.235 + .05 * k), -.20 - .03 * k, .92 + .36 * k) @ R(0, 0, -s * .25) @ R(-(.05 + (PI / 2 + .0) * k), 0, 0) @ R(0, 0, 0)
        def tilt(s, k):
            return T(s * (.235 + .015 * k), -.21 - .03 * k, .92 + .36 * k) @ R(0, s * .07 * k, 0) @ R(-(.05 + (PI / 2) * k), 0, 0) @ R(0, s * -.5 * k, 0)
        H.key(f, at=(0, 0, 0), headr=(go(.16, .10, .06, -.08), go(.02, .10, -.10, 0), 0), aim=None, look=(0, go(-.05, .0, .02, .06)), **(upright(g1, (-.262, -.24, 1.02 + .24 * u), f, "R", -.10 - 1.0 * (1 - u), .05 + .9 * (1 - u))), **(upright(g2, (.262, -.24, 1.02 + .24 * v), f, "L", .10 + 1.0 * (1 - v), .05 + .9 * (1 - v))), **mix(MAD, dict(MAD, smile=.6, grin=.8, frown=0, brow=(-.55, -.2)), go(0, 0, .2, 1)))
        cam(f, t)
    return fr


def tavern(c="#2a5a40"):
    wall("#0c3a28", "#020a06", y=3.6, w=16, h=10, z=2.5, glow="#2a9a64", gx=.1, gz=1.6, gr=1.5, mid=.3)
    for i in range(9):
        cube((-2 + i * .5, 3.2, 1.0), (.46, .08, 2.0), wood("#2a4a34", .6, 4), .02)
    r = np.random.default_rng(8)
    for z in (1.50, 2.0):
        cube((0, 2.95, z), (3.2, .32, .045), wood("#4a3a24", .5, 4), .01); x = -1.4
        while x < 1.4:
            k = r.uniform(.035, .050); lathe([(0, 0), (k, 0), (k, .17), (k * .35, .23), (k * .35, .32), (0, .32)], pbr(("#2a6a34", "#7a3a14", "#c8a04a", "#8a1c1c")[r.integers(4)], .10, coat=.8), (x, 2.88, z + .022), 20); x += r.uniform(.12, .2)


def s11(d, T0):
    c = camera(1.7)
    tavern(); pendant((.05, 1.1, 2.12), 3.0, 46, "#ffc070", .13)
    lit("#ffe0b0", 115, (-1.2, -1.9, 2.7), "#3fd890", 180, (1.7, 1.3, 2.3), "#ffb060", 120, amb="#06201a", a=.6)
    O_, H = officer(1, ("hold", "relax")), leo(("hold", "relax")); q = sten()
    cube((0, -.42, .93), (1.7, .62, .06), wood("#5a3a20", .45, 4), .015)
    gls = lathe([(.022, 0), (.026, .003), (.030, .085), (.028, .085), (.022, .006), (0, .006)], pbr("#e8c878", .05, coat=1.0), seg=28)
    lathe([(0, 0), (.042, 0), (.042, .18), (.015, .25), (.015, .33), (0, .33)], pbr("#2a5a2a", .08, coat=1.0), (.36, -.40, .96), 28)
    cam = push(c, 1.52, 0, 1.585, 33, .06, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t); J = NOW["J"]
        follow(q, T(.13, -.50, 1.00) @ R(0, 0, -1.25) @ R(0, PI / 2, 0), f)
        P = T(-.30, -.40, 1.17 + .012 * math.sin(NOW["t"] * 40) * (NOW["j"] >= 1)) @ R(.05, .05, 0); follow(gls, P @ T(0, 0, -.035), f)
        w = go(0, .3, 1, 1)
        O_.key(f, at=(-.19, .06, 0), face=.14, headr=(go(0, -.04, .12, -.10) + .05 * J, -.05, go(.1, -.05, 0, 0)), look=(go(0, .55, .55, .0), .02), shrug=go(0, .6, .9, .9), blink=blinks(t, [1.2]), **rod(P, "R"), poleR=(-.9, .4, -.6), **mix(dict(DEAD, brow=(-.2, -.2)), dict(SHOCK, open=.12, round=0, frown=.7, press=.3), w))
        H.key(f, at=(.215, .12, 0), face=-.28, bend=(.10, .05, 0), headr=(.04, .10, go(-.30, -.55, -.55, -.10)), look=(go(-.3, -.4, -.4, 0), .0), handR=Vector((-.40, .16, 1.50)), rotR=hand_m("R", (-.6, -.65, -.45), (.1, -.2, -1)), poleR=(-.4, 1, -.3), **mix(dict(SMIRK, open=.25 + .2 * shake(1), press=0), dict(SMIRK, brow=(-.1, 1.0)), go(0, 0, 0, 1)))
        cam(f, t)
    return fr


def s12(d, T0):
    c = camera(1.8)
    night("#6a3408", "#080301", "#ff9a30", ("#6a4430", "#5a3828", "#7a5038"), seed=7, lit_=.3, ground="#4a3a30")
    lit("#ffe0b4", 118, (-1.2, -1.9, 2.7), "#ff9a30", 210, (1.7, 1.3, 2.3), "#6a8aff", 140, amb="#221004", a=.6)
    H = leo(("hold", "pinch")); gr, ring = grenade(1.75)
    cam = push(c, 1.34, 0, 1.600, 33, .08, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t); s3 = since(3)
        th = 0 if s3 < 0 else 1 - math.exp(-s3 / .09)
        pull = go(0, 1, 1, 1)
        p0 = Vector((go(-.10, -.17, -.27, -.27), go(-.33, -.31, -.10, -.10), go(1.33, 1.34, 1.54, 1.54)))
        hand = p0.lerp(Vector((-.16, -.46, 1.36)), th)
        P = Matrix.Translation(hand) @ R(-.10, .12, 0)
        if s3 < 0:
            put(gr, P @ T(0, 0, .012) @ Matrix.Scale(1.75, 4), f)
        else:
            a = min(1.0, s3 / .52)
            q = hand.lerp(Vector((.10, -1.16, 1.42)), 1 - (1 - a) ** 1.6)
            put(gr, Matrix.Translation(q + Vector((0, 0, .10 * math.sin(PI * a)))) @ R(1.0 * a, 2.4 * a, .6) @ Matrix.Scale(1.75, 4), f)
        gr.keyframe_insert("scale", frame=f)
        r0 = P @ T(-.030, -.010, .095)
        rp = r0.translation.lerp(Vector((.22, -.34, 1.33 + .02 * bob(g))), pull)
        put(ring, Matrix.Translation(rp) @ R(PI / 2 - .3, 0, .3 * pull) @ Matrix.Scale(1.75, 4), f)
        H.key(f, at=(0, .05 * (1 - th), 0), face=go(.05, 0, .30, -.25), bend=(.04 + .10 * th, 0, 0), headr=(.02, .06, go(-.05, 0, -.25, .20)), look=(go(-.15, .1, 0, 0), go(-.25, -.1, 0, .02)), **rod(P, "R"), poleR=(-.9, .4, -.5), **easy(H, "L", rp + Vector((.055, .055, -.075)), (-.55, -.35, .75), (-.5, .2, -.6), (.8, .4, -.6)), **mix(mix(DEAD, dict(SMIRK, brow=(-.1, 1)), go(0, 1, 1, 1)), YELL, go(0, 0, 0, 1)))
        cam(f, t)
    return fr


def s13(d, T0):
    c = camera(1.7)
    night("#8a3008", "#0a0301", "#ff8a24", ("#7a4430", "#6a3828", "#8a5038"), seed=1, lit_=.35, ground="#5a4438")
    lit("#ffd8a8", 105, (-1.2, -1.8, 2.7), "#ff7a24", 240, (1.7, 1.4, 2.3), "#ffa040", 210, amb="#2a1004", a=.55)
    H = leo(HH); g1, g2 = sten(), sten()
    m1, m2 = Muzzle(g1, 1.05, 5, 14, 40, 3, 11, seed=1), Muzzle(g2, 1.05, 5, 14, 40, 3, 11, seed=5, eject=(1.6, .2, 1.6))
    X = [Blast(p, s, seed=i + 7) for i, (p, s) in enumerate((((1.0, 2.6, 0), 1.05), ((-1.0, 2.5, 0), 1.0), ((.85, 3.3, 0), 1.3), ((-.8, 3.0, 0), 1.3)))]
    cam = push(c, 1.55, 0, 1.560, 32, .10, dur=d, T0=T0, pump=.02)

    def fr(f, t):
        g = T0 + env(t)
        for i, b in enumerate(X):
            b.key(f, since(i))
        k = .035 * kick(11)
        yw = go(.0, .28, -.28, 0)
        G1, G2 = aim((-.265, -.30 + k, 1.17 + .3 * k), -.16 + yw, .04 + .8 * k), aim((.265, -.30 + k, 1.17 + .3 * k), .16 + yw, .04 + .8 * k)
        m1.key(f, G1); m2.key(f, G2, off=1)
        H.key(f, at=(0, .04 + .3 * k, 0), face=yw * .5, bend=(.08 - .5 * k, 0, 0), headr=(.03, .06 * flip(), yw * .5), look=(yw * .5, 0), shrug=.4 + 5 * k, **one(g1, G1, f, "R", (-1, .5, -.1)), **one(g2, G2, f, "L", (1, .5, -.1)), **mix(YELL, dict(GRIN, worry=-.7, brow=(-.6, -.6), open=.4), go(0, 0, 1, 1)))
        cam(f, t)
    return fr


def s14(d, T0):
    c = camera(2.2)
    wall("#3a1a5a", "#06020e", y=30, w=90, h=44, z=11, glow="#b04aa0", gx=0, gz=3, gr=8, mid=.33)
    town = link(bpy.data.objects.new("town", None))
    r = np.random.default_rng(3); x = -6.5; i = 0
    while x < 16:
        w = r.uniform(3.2, 4.2); o = house((x + w / 2, 2.3, 0), w - .05, r.uniform(5, 6.6), 0, ("#6a4a6a", "#5a4060", "#7a5464")[i % 3], 60 + i, "#ffae48", .4, i % 3, ws=2.0); o.parent = town; x += w; i += 1
    cobbles("#4a3e58", w=26, y0=-5, y1=3)
    lit("#ffdcb8", 150, (-.6, -2.6, 2.7), "#d85aff", 230, (-1.8, 1.4, 2.2), "#ff8a3a", 200, (1.8, 1.2, 2.0), amb="#1a0c28", a=.65, tgt=(0, 0, 1.1))
    H = leo(HH); q = sten(); m = Muzzle(q, 1.1, 5, 10, 90, 3, 9, seed=3)
    X = [Blast((0, 1.5, 0), s, seed=i + 11, life=1.1) for i, s in enumerate((.85, .95, .9, 1.0))]
    X0 = (-.95, .20, 1.4, 2.7)
    cam = push(c, 2.30, .05, 1.42, 33, .12, dur=d, T0=T0, side=.08, tz=1.18)

    def fr(f, t):
        g = .35 * t + .65 * NOW["t"]
        s = 1.75 * g
        town.location = (-s, 0, 0); town.keyframe_insert("location", frame=f)
        for b, x0, j in zip(X, X0, range(4)):
            b.c = Vector((x0 - s, 1.45, 0)); b.key(f, since(j))
        w = walk(g, 1.75, BEAT * 4 / 3, .32, 1.7)
        up = .035 * abs(math.sin(2 * PI * g / (BEAT * 4 / 3)))
        k = .03 * kick(9)
        G = T(.42 - k, -.17, 1.13 + up) @ R(0, 0, PI / 2 - .10) @ R(-.05 - k, 0, 0)
        m.key(f, G, (0, 1, 2, 3))
        a = go(-.65, -1.05, -.60, -1.05)
        H.key(f, at=(-.05, 0, up), face=PI / 2, hip=w["hip"], hipr=(.18, 0, w["hipr"][2] * .8), bend=(.22, 0, w["bend"][2] * .7), footR=w["footR"], footL=w["footL"], fpR=w["fpR"], fpL=w["fpL"], headr=(-.22, 0, a), look=(a * .4, 0), **one(q, G, f, "R", (-.7, .7, -.5)), handL=("c", .27, -.13 - .085 * w["swing"], .98 + .05 * abs(w["swing"])), poleL=(.4, 1, -.3), **mix(MAD, dict(GRIN, worry=-.5, brow=(-.4, -.4)), go(0, 1, 0, 1)))
        cam(f, t)
    return fr


def s15(d, T0):
    c = camera(1.8)
    night("#9a1a0c", "#0a0202", "#ff5a24", ("#6a2a24", "#5a221e", "#7a342a"), seed=8, lit_=.25, ground="#4a2c28")
    lit("#ffd4a8", 112, (-1.2, -1.9, 2.7), "#ff4a20", 220, (1.7, 1.3, 2.3), "#ff8a40", 170, amb="#2a0804", a=.58)
    A_, D_, O_ = german(0, ("offer", "offer")), german(3, ("flat", "flat")), officer(0, ("point", "point"))
    X = [Blast(p, s, seed=i + 15) for i, (p, s) in enumerate((((.95, 3.4, 0), 1.0), ((-1.0, 3.2, 0), 1.0), ((.2, 4.4, 0), 1.3), ((-.9, 3.6, 0), 1.1)))]
    cam = push(c, 1.58, 0, 1.560, 33, .05, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t); J = NOW["J"]
        for i, b in enumerate(X):
            b.key(f, since(i))
        s = go(1, -1, 1, -1)
        O_.key(f, at=(.0, .46, .06), face=.35 * s, headr=(-.04, .04, .35 * s), look=(.3 * s, 0), **easy(O_, "R", Vector((-.50, .18, 1.36 + .10 * (s < 0))), (-.85, -.35, .25), (.2, -.6, -.6), (-.5, .7, -.6)), **easy(O_, "L", Vector((.50, .18, 1.36 + .10 * (s > 0))), (.85, -.35, .25), (-.2, -.6, -.6), (.5, .7, -.6)), **YELL)
        wv = .06 * s
        A_.key(f, at=(-.27, .0, -.04 + .03 * bob(g)), face=.28 - .5 * (s > 0), headr=(-.10, .10 * s, .2 * s), handR=Vector((-.50, -.10, 1.52 + wv)), rotR=hand_m("R", (-.25, -.2, 1), (.4, -.9, 0)), poleR=(-1, .3, -.3), **dict(SHOCK, open=1.0))
        D_.key(f, at=(.27, -.04, -.13 - .05 * hit(g)), face=-.2, headr=(.10 + .08 * J, -.10 * s, .10 * s), **easy(D_, "L", ("h", .185, -.03, .030), (-.25, -.05, 1), (-1, 0, -.2), (1, .1, -.5), 1.0), look=(-.5 * s, .1), shrug=1.0, **dict(SHOCK, open=.35, grin=.8, round=0, frown=.7))
        cam(f, t)
    return fr


def s16(d, T0):
    c = camera(1.9)
    folk.helmet = lambda P, mat=None, crest=None, h=.0032: helm_ger(P, mat, None, h)
    wall("#0e5058", "#010a0e", y=16, w=50, h=28, z=6, glow="#38b0a8", gx=0, gz=3, gr=4.6, mid=.30)
    cobbles("#2a4448")
    crowd(34, (2.0, 7.0), 3.6, color="#12282e", seed=4, step=.50)
    lit("#ffe6c0", 118, (-1.2, -1.9, 2.8), "#3fe0d4", 220, (1.7, 1.3, 2.4), "#ffb860", 130, amb="#062a2e", a=.6)
    P_ = [german(1, ("open", "open") if "open" in B.HANDS else ("flat", "flat")), german(2, ("flat", "flat")), german(3, ("flat", "flat"))]
    H = leo(("hold", "fist")); q = sten(); b, wv = banner((0, 0, 0), .55, .40, ("#f4f0e6",), 2)
    cam = push(c, 1.46, 0, 1.590, 33, .10, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t); wv(f, g)
        for i, (P, x, y, fa) in enumerate(zip(P_, (-.44, .54, .06), (.62, .80, 1.05), (.15, -.15, 0))):
            u = 1 if i != 2 else go(0, 1, 1, 1)
            z = (1.68 + .035 * bob(g) * (1 if i % 2 else .6) + .02 * i) * u + 1.0 * (1 - u)
            P.key(f, at=(x, y, .05 * i), face=fa, headr=(-.02, .05 * (-1) ** i, 0), look=(go(-.4, .3, -.2, .3) * (-1) ** i, .02), handR=Vector((x - .28, y - .12, z)), rotR=hand_m("R", (-.12, 0, 1), (.2, -1, 0)), handL=Vector((x + .28, y - .12, z)), rotL=hand_m("L", (.12, 0, 1), (-.2, -1, 0)), poleR=(-1, .4, -.3), poleL=(1, .4, -.3), shrug=.6, **(dict(SAD, wide=.3), dict(DEAD, frown=.8), dict(SHOCK, open=.1, round=0, frown=.6))[i])
        put(b, T(.86, .74, 1.55) @ R(0, .10 * flip(), .2), f)
        H.key(f, at=(-.03, -.02, 0), face=.05, headr=(.0, go(.04, .10, -.04, .10), go(0, .3, 0, 0)), look=(go(0, .4, 0, 0), 0), **upright(q, (-.285, -.22, 1.28), f, "R", -.12, -.10), **mix(SMIRK, dict(GRIN, brow=(-.1, .9)), go(0, 0, 1, 1)))
        cam(f, t)
    return fr


def s17(d, T0):
    c = camera(2.0)
    wall("#3a7ab8", "#0a1c38", y=12, w=40, h=24, z=5, glow="#e8f4ff", gx=0, gz=2, gr=2.6, mid=.4, s=1.3)
    cobbles("#30405a")
    m = pbr("#3a2a26", .8, bump=(6, .4, .02), var=.2); tr = wood("#4a2e1c", .5, 4)
    for s in (-1, 1):
        cube((s * 2.05, .62, 1.6), (2.9, .24, 3.4), m, .01); cube((s * .62, .50, 1.15), (.14, .30, 2.42), tr, .015)
    cube((0, .62, 2.95), (1.4, .24, 1.2), m, .01); cube((0, .50, 2.40), (1.40, .30, .16), tr, .015)
    planks(5, 3, 0, -2.6, "#4a3424")
    lit("#ffe2c0", 90, (-1.2, -1.9, 2.7), "#a8d0ff", 330, (.9, 2.2, 2.6), "#a8d0ff", 330, (-.9, 2.2, 2.6), amb="#141c30", a=.55, ks=.6)
    H = leo(HH); g1, g2 = sten(), sten()
    r = np.random.default_rng(6); W_ = []
    for i in range(5):
        for k in range(3):
            o = cube((0, 0, 0), (.205, .05, r.uniform(.55, .78)), wood(("#8a5430", "#7a4828", "#96603a")[i % 3], .5, 5), .006)
            W_.append((o, Vector((-.42 + i * .21, .42, .42 + k * .76)), Vector(((-.42 + i * .21) * r.uniform(2.0, 3.4) + (.55 if i == 2 else 0) * r.choice((-1, 1)), -r.uniform(.55, 1.0), (k - .9) * r.uniform(.5, 1.0) + .1)), r.normal(0, 2.2, 3)))
    sp = [Chunks(17, wood("#a87048", .6, 6), (.012, .055), 3 + i) for i in range(2)]; pf = Puffs(9, "#8aa4c8", 3); B0 = Blast((0, .75, .9), .5, n=0 + 4, seed=3, rocks=0, sparks=24, smoke=False)
    cam = push(c, 1.55, 0, 1.560, 33, .08, dur=d, T0=T0, pump=.02)

    def fr(f, t):
        g = T0 + env(t)
        tt = .10 + .20 * NOW["t"] + .10 * t
        u = 1 - math.exp(-tt / .42)
        for o, p, v, w in W_:
            put(o, Matrix.Translation(p + v * u * 1.05 + Vector((0, 0, -.9 * tt * tt))) @ R(*(w * u)), f)
        [q.key(f, .05 + .55 * tt, Vector((s * .46, .25, 1.25)), (s * .75, -.7, .9), g=3.0, spread=.16, vs=.9) for q, s in zip(sp, (-1, 1))]
        pf.key(f, .10 + .8 * tt, (0, .9, .5), reach=(1.4, .3, 1.0), size=(.4, .8), life=2.4, spread=(.5, .1, .3), a=.40); B0.key(f, -1)
        s = 1 - go(0, .55, 1, 1); st = go(0, .4, 1, 1)
        y = .55 - .42 * st
        ft = dict(footR=(-.02, -.62, .80), fpR=-.95, kneeR=(-.1, -.6, .8)) if NOW["j"] == 0 else {}
        G1, G2 = aim((-.27, y - .24, 1.13), -.10, .05), aim((.27, y - .24, 1.13), .10, .05)
        H.key(f, at=(0, y, .02), bend=(-.10 * s + .04, 0, 0), headr=(.05, .05 * flip(), 0), aim=c.location, aimw=.3, **ft, **one(g1, G1, f, "R", (-1, .5, -.2)), **one(g2, G2, f, "L", (1, .5, -.2)), **mix(YELL, dict(SMIRK, brow=(-.5, .4)), go(0, 0, .5, 1)))
        cam(f, t)
    return fr


def s18(d, T0):
    c = camera(1.8)
    wall("#6a0e0a", "#080101", y=6, w=26, h=14, z=3, glow="#c8301c", gx=0, gz=1.6, gr=2.0, mid=.3)
    pw = pbr("#7a2018", .8, bump=(4, .3, .02), var=.15)
    cube((0, 1.9, 1.7), (6, .12, 3.6), pw, .0)
    for z, h in ((.95, .07), (.12, .24)):
        cube((0, 1.81, z), (6, .06, h), wood("#4a1e14", .5, 4), .01)
    cube((-.62, 1.80, 1.80), (.78, .04, .56), wood("#7a4a24", .4, 5), .01); cube((-.62, 1.775, 1.80), (.68, .02, .46), pbr("#8a7a58", .8, bump=(5, .4, .01), var=.45), .002)
    cube((.68, 1.80, 1.72), (.50, .04, .66), wood("#7a4a24", .4, 5), .01); cube((.68, 1.775, 1.72), (.40, .02, .56), pbr("#4a5a6a", .8, bump=(3, .4, .01), var=.35), .002)
    pendant((.1, 1.0, 2.15), 3.0, 40, "#ffb060", .13)
    lit("#ffe0b8", 118, (-1.2, -1.9, 2.7), "#ff4a28", 210, (1.7, 1.2, 2.3), "#ff9a50", 150, amb="#260604", a=.6)
    H = leo(HH); g1, g2 = sten(), sten(); m1, m2 = Muzzle(g1, .74, 5, 14, 40, 3, 11, seed=1), Muzzle(g2, .74, 5, 14, 40, 3, 11, seed=5, eject=(1.6, .2, 1.6))
    r = np.random.default_rng(12); HL = []
    for i in range(12):
        s = -1 if i % 2 else 1; o = lathe([(0, .004), (.018, .004), (.030, .010), (.040, 0)], pbr("#0c0504", 1.0), seg=16); o.rotation_euler = (PI / 2, 0, 0)
        x, z = s * r.uniform(.30, .95), r.uniform(1.15, 2.15); o.location = (x, 1.835 - (.06 if (abs(x + .62) < .39 and abs(z - 1.8) < .28) or (abs(x - .68) < .25 and abs(z - 1.72) < .33) else 0), z); HL.append((o, i // 6, (i % 6) * 2 + 1))
    TR = [(cyl((0, 0, 0), (0, -.7, 0), .006, glow("#ffd890", 16), 8), o, b, k) for o, b, k in HL]
    dst = [Chunks(5, pbr("#c8a890", .9), (.010, .035), i) for i in range(12)]
    cam = push(c, 1.44, 0, 1.590, 33, .10, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t)
        for i, ((o, b, k), (q, _, _, _)) in enumerate(zip(HL, TR)):
            a = since(b) - k / FPS
            o.scale = (1,) * 3 if a >= 0 else (1e-4,) * 3; o.keyframe_insert("scale", frame=f)
            e = Vector(o.location); s0 = Vector((e.x * .75, -2.2, 1.45)); u = 1 + a * FPS / 4
            v = (e - s0).normalized()
            put(q, Matrix.Translation(s0.lerp(e, max(0, min(1, u)))) @ v.to_track_quat("Z", "Y").to_matrix().to_4x4() @ Matrix.Scale(1 if 0 < u < 1 else 1e-4, 4), f); q.keyframe_insert("scale", frame=f)
            dst[i].key(f, a if 0 <= a < 1.0 else -1, e, (0, -1.2, .6), spread=.01, vs=.7)
        on = go(0, 0, 1, 1); k = .035 * kick(11) * (NOW["j"] >= 2)
        G1, G2 = aim((-.27 + .075 * on, -.10 - .16 * on + k, .92 + .33 * on), -.05 + .07 * on, -.7 * (1 - on) + .05 + .8 * k), aim((.27 - .075 * on, -.10 - .16 * on + k, .92 + .33 * on), .05 - .07 * on, -.7 * (1 - on) + .05 + .8 * k)
        m1.key(f, G1, (2, 3)); m2.key(f, G2, (2, 3), off=1)
        H.key(f, at=(go(-.05, .06, 0, 0), .0, 0), bend=(.05, go(.10, -.10, 0, 0), 0), headr=(.02, go(.20, -.20, .04, -.04), 0), look=(go(.45, -.45, 0, 0), .02), shrug=.2 + 5 * k, **one(g1, G1, f, "R", (-1, .5, -.1)), **one(g2, G2, f, "L", (1, .5, -.1)), **mix(dict(DEAD, brow=(.0, .8)), dict(GRIN, worry=-.8, brow=(-.65, -.65), open=.35), on))
        cam(f, t)
    return fr


def s19(d, T0):
    c = camera(1.7)
    wall("#7a2c08", "#080301", y=40, w=90, h=50, z=12, glow="#ff8020", gx=0, gz=4, gr=8, mid=.33)
    cobbles("#4a342a")
    house((.0, 4.6, 0), 5.6, 6.2, 0, "#5a2c20", 90, "#ff6a10", 1.0, 0, ws=1.1); house((-5.3, 5.4, 0), 4.6, 5.4, 0, "#4a281e", 91, "#ffae48", .1, 1); house((5.4, 5.4, 0), 4.6, 5.8, 0, "#4a281e", 92, "#ffae48", .1, 2)
    lit("#ffd8a8", 100, (-1.2, -1.8, 2.7), "#ff7a20", 260, (1.6, 1.6, 2.2), "#ff8a30", 240, (-1.6, 1.5, 2.2), amb="#2a0e04", a=.55)
    Q = [Fire((x, 4.35, z), s, False, 0, i, "#ff8a3a") for i, (x, z, s) in enumerate(((-1.72, .75, 1.7), (0, 2.75, 1.9), (1.72, 2.75, 1.7), (1.7, .75, 1.6), (-1.72, 2.75, 1.5), (-.7, 5.4, 2.2), (.8, 5.4, 2.4)))]
    for w in Q:
        for (o, _, _), (col, st) in zip(w.F, [("#e83a06", 1.1)] * 4 + [("#ff8a12", 1.5)] * 3 + [("#ffc23a", 2.0)] * 3):
            o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(glow(col, st))
    X = [Blast(p, s, seed=i + 19) for i, (p, s) in enumerate((((-.9, 4.0, 1.0), 1.2), ((1.0, 4.0, 2.4), 1.25), ((-.3, 4.0, 2.9), 1.7), ((.9, 3.9, 1.0), 1.5)))]
    H = leo(("hold", "relax")); q = sten(); e_ = Embers((0, 1.8, .3), 46, 2.0, spread=.9)
    cam = push(c, 1.42, 0, 1.600, 33, .05, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t); fires(Q, f, g); e_.key(f, g)
        for i, b in enumerate(X):
            b.key(f, since(i))
        w = walk(t, .45, 4 * BEAT / 2, .1, .8); y = .42 - .20 * t
        H.key(f, at=(0, y, 0), face=.03, hip=w["hip"], hipr=w["hipr"], bend=w["bend"], footR=w["footR"], footL=w["footL"], fpR=w["fpR"], fpL=w["fpL"], headr=(.02, .03, go(0, 0, .28, 0)), look=(go(0, 0, .5, 0), .02), **upright(q, (-.30, y - .18, 1.28), f, "R", -.12, -.10), handL=("c", .25, -.06 - .10 * w["swing"], .93), **mix(DEAD, SMIRK, go(0, 0, 0, 1)))
        cam(f, t)
    return fr


def s20(d, T0):
    c = camera(2.4)
    wall("#c8a8a0", "#5a7a9a", y=44, w=90, h=50, z=12, glow="#ffe4c0", gx=.5, gz=5, gr=9, mid=.36, s=1.1)
    street(("#8a6a5a", "#7a5e54", "#947464"), "#4a5a68", 4.4, 2.2, 4, .0, 9, "#6a6468", far="#6a6a7a")
    lit("#fff0e0", 120, (-1.4, -1.9, 2.8), "#ffd8b0", 170, (1.7, 1.4, 2.5), "#a8c8f0", 120, amb="#6a7888", a=.65)
    H = leo(("offer", "offer")); pf = Puffs(9, "#b8b4b8", 4); r = np.random.default_rng(5); S_ = []
    for i, (x, y) in enumerate(((-.62, .55), (.66, .8), (-.95, 1.7), (.55, 1.9), (.1, 2.7), (-.42, 3.3), (1.05, 3.0))):
        h = helmet_prop(True); h.location = (x, y, .06); S_.append((h, r.uniform(0, 6), i, (x, y, .14)))
    f1 = rifle(); f1.location, f1.rotation_euler = (-.35, 1.1, .05), (0, PI / 2, .9); f2 = rifle(); f2.location, f2.rotation_euler = (.85, 1.4, .05), (0, PI / 2, -.7)
    cam = push(c, 2.10, 0, 1.52, 33, .10, dur=d, T0=T0, tz=1.24)

    def fr(f, t):
        g = T0 + env(t)
        pf.key(f, 1.0 + .5 * NOW["t"], (0, 3.0, .2), reach=(2.0, .8, .4), size=(.7, 1.3), life=5, spread=(1.4, .6, .1), a=.30)
        for h, a, i, p0 in S_:  # one of them is still spinning
            sp_ = 5.5 * (1 - math.exp(-NOW["t"] / 1.2)) if i == 1 else 0
            wb = .22 * math.exp(-NOW["t"] / 1.2) if i == 1 else .06
            put(h, T(*p0) @ R(0, 0, a + sp_ * 2) @ R(PI + wb, .1, 0) @ T(0, 0, -.04), f)
        yaw = go(.7, -.7, 0, 0); s = go(0, 0, 1, 1)
        H.key(f, at=(0, 0, 0), headr=(0, go(.05, -.05, .14, .10), yaw * .8), look=(yaw * .6, .02), shrug=1.3 * s, handR=("c", -.27 - .09 * s, -.05 - .20 * s, .92 + .24 * s), rotR=hand_m("R", (-.75, -.6, .15), (.1, -.1, 1)) if NOW["j"] >= 2 else None, handL=("c", .27 + .09 * s, -.05 - .20 * s, .92 + .24 * s), rotL=hand_m("L", (.75, -.6, .15), (-.1, -.1, 1)) if NOW["j"] >= 2 else None, poleR=(-.6, .9, -.3), poleL=(.6, .9, -.3), **mix(dict(DEAD, brow=(.2, .6)), dict(DEAD, frown=.75, press=.2, brow=(.9, .9), sleepy=.2), s))
        cam(f, t)
    return fr


def s21(d, T0):
    c = camera(2.0)
    wall("#bfe0f4", "#2a78c8", y=44, w=90, h=50, z=12, glow="#fff6dc", gx=.5, gz=5, gr=9, mid=.36, s=1.25)
    street(("#c87a50", "#b8683e", "#d89a68"), "#fff0c8", 4.4, 2.2, 4, .2, 11, "#a89c90", far="#8aa0b8", ws=1.2)
    lit("#ffeacc", 112, (-1.4, -1.9, 2.8), "#ffe0a8", 190, (1.7, 1.4, 2.5), "#bfe0ff", 130, amb="#8ab0d0", a=.7, sun=(1.3, "#ffe8c0", (-3, -4, 6)))
    M_, K_, O_, G_ = woman(("open" if "open" in B.HANDS else "flat", "hold")), kid(("hold", "fist")), grandpa(("fist", "fist")), granny(("hold", "fist"))
    b1, w1 = banner((0, 0, 0), .62, .42, ("#f2700c",), 1); b2, w2 = banner((0, 0, 0), .42, .30, ("#d8402a", "#f4f0e6", "#3f6fc8"), 2)
    for i, x in enumerate((-1.5, 1.5)):
        for y in (3.4, 6.5):
            e, w = banner((x, y, 3.4), 1.0, .7, (("#f2700c",), ("#d8402a", "#f4f0e6", "#3f6fc8"))[(i + int(y)) % 2], i); w(0, i); e.rotation_euler = (0, (.9 if x < 0 else -.9), 0)
    cf = Confetti(130)
    cam = push(c, 1.44, 0, 1.480, 33, .10, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t); cf.key(f, g); w1(f, g); w2(f, g + 1)
        up = 1 - math.exp(-NOW["s"] / .05) if NOW["s"] < .22 else math.exp(-(NOW["s"] - .22) / .07)
        J = lambda i: .075 * up * (1.0, .8, 1.35, .7)[i]
        Pb = T(-.32, .38, 1.66 + J(0)) @ R(.1, -.18 - .16 * flip(), 0); put(b1, Pb, f)
        Pk = T(-.17, -.24, 1.12 + J(2)) @ R(.15, -.20 - .22 * flip(), 0); put(b2, Pk @ Matrix.Scale(.62, 4), f); b2.keyframe_insert("scale", frame=f)
        O_.key(f, at=(-.36, .42, J(3)), face=.18, headr=(-.10, .06 * flip(), 0), **rod(Pb @ T(0, 0, -.1), "R"), poleR=(-.9, .4, -.3), **laugh(g, 3, .7))
        M_.key(f, at=(.06, .50, .04 + J(0)), face=0, headr=(-.10, -.06 * flip(), 0), handR=Vector((-.12, .30, 1.80 + 1.5 * J(0))), rotR=hand_m("R", (-.1, -.1, 1), (.3, -1, 0)), handL=Vector((.34, .30, 1.78 + 1.5 * J(0))), rotL=hand_m("L", (.1, -.1, 1), (-.3, -1, 0)), poleR=(-1, .5, -.2), poleL=(1, .5, -.2), **laugh(g, 1, 0))
        G_.key(f, at=(.43, .30, J(3)), face=-.22, headr=(-.05, .08 * flip(), 0), handL=("c", .10, -.21, 1.12), rotL=hand_m("L", (-.6, -.2, .7), (-.2, 1, 0)), handR=("c", -.08, -.22, 1.10), rotR=hand_m("R", (.6, -.2, .7), (.2, 1, 0)), poleL=(1, .2, -.4), poleR=(-1, .2, -.4), **mix(SAD, laugh(g, 2, .6), go(.3, 1, 1, 1)))
        K_.key(f, at=(-.02, -.10, J(2)), headr=(-.08, .08 * flip(), 0), **rod(Pk, "R", .68), handL=("c", .30, -.10, 1.62), poleR=(-.9, .4, -.4), poleL=(1, .4, -.3), **dict(smile=1.0, open=.50 + .3 * (.5 + .5 * shake(0)), wide=.15, brow=(.7, .7), blink=0))
        cam(f, t)
    return fr


def s22(d, T0):
    c = camera(1.8)
    wall("#f0a070", "#4a3a6a", y=60, w=140, h=70, z=14, glow="#ffe8b0", gx=1.5, gz=2.4, gr=7, mid=.34, s=1.1)
    plane((0, 26, 0), 90, 60, ground_mat("#4a4a24", "#7a6a30")); m = Mill((-2.1, 13, 0), .95, .15, "#4a3034", "#3a2428", "#c8a898"); skyline(38, "#6a4a5a", 60, seed=2, h=(2, 4), tower=7)
    lit("#ffe4c4", 110, (-1.4, -1.9, 2.7), "#ffb060", 260, (1.7, 1.5, 2.2), "#c8a0ff", 100, amb="#5a4a5a", a=.75); light("AREA", (2.5, 1.5, 3), (0, 3, 0), 160, "#ffb070", 2)
    H = leo(("flat", "relax"), helmet_=False); hp = helmet_prop(); hl = helmet_prop()
    f_ = rifle(); f_.location, f_.rotation_euler = (.26, -.10, .72), (PI / 2, 0, PI / 2 - .1)
    hp.location, hp.rotation_euler, hp.scale = (.26, -.10, 1.03), (-.10, .10, -.15), (1.06,) * 3
    s_ = rope([(.21, -.12, .99), (.26, -.165, .975), (.315, -.12, .99), (.30, -.04, 1.0), (.23, -.04, 1.0)], .017); s_.data.splines[0].use_cyclic_u = True; s_.data.materials.clear(); s_.data.materials.append(linen("#3f6a3a"))
    s2 = rope([(.27, -.165, .975), (.31, -.19, .90), (.335, -.18, .82)], .015); s2.data.materials.clear(); s2.data.materials.append(linen("#3f6a3a"))
    r = np.random.default_rng(3); v, t_, _ = mesh("tulip2", None, None, None, None) if False else (None, None, None)
    for i in range(9):
        a = i / 9 * 2 * PI; x, y = .30 + .13 * math.cos(a), -.10 + .08 * math.sin(a); z = .80 + .06 * r.uniform()
        cyl((.28 + .04 * math.cos(a), -.10, .45), (x, y, z), .006, pbr("#4a7a2a", .6), 8); o = lathe([(0, 0), (.022, .012), (.030, .035), (.024, .060), (.010, .078), (0, .070)], pbr(("#f2700c", "#ff9a2e", "#f27a14")[i % 3], .45), (x, y, z), 18)
    em = Embers((0, .8, .5), 24, 1.4, "#ffd890", (.002, .004), .3, .9, 4)
    cam = push(c, 1.54, .02, 1.520, 33, .08, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t); em.key(f, g * .5); m.key(f, .2 + .2 * t)
        u = go(0, 0, 0, 1)
        P = T(-.32, -.10, .98) @ R(.2, .15, .1); put(hl, P, f)
        H.key(f, at=(-.17, .06, -.06), face=.28, bend=(.10, 0, .10), headr=(.24 - .34 * u, .10, .20 - .25 * u), look=(.12 * (1 - u), -.25 + .45 * u), blink=go(.0, .95, .95, 0), **easy(H, "L", Vector((.20, -.13, 1.235)), (.75, -.5, -.25), (.0, -.1, -1), (.8, .5, -.5)), handR=Vector((-.44, .02, 1.00)), rotR=hand_m("R", (.3, -.8, -.2), (.9, .1, 0)), poleR=(-.8, .7, -.3), **mix(SAD, dict(SAD, smile=.45, frown=0, worry=.7), u))
        cam(f, t)
    return fr


def s23(d, T0):
    c = camera(1.5)
    wall("#a01808", "#080101", y=4.5, w=22, h=13, z=2.6, glow="#ff5a20", gx=0, gz=1.6, gr=1.5, mid=.28)
    lit("#ffd8b0", 95, (-.7, -1.9, 2.5), "#ff4a20", 230, (1.6, 1.2, 2.2), "#ff8a3a", 200, amb="#260604", a=.6)
    light("AREA", (.9, -1.5, 1.7), (.05, 0, 1.6), 26, "#ffc890", .5)
    H = leo(("relax", "point")); e_ = Embers((0, .7, .5), 40, 1.4, spread=.7)
    cam = push(c, 1.02, .01, 1.615, 40, .12, dur=d, T0=T0, step=.095, side=.025)

    def fr(f, t):
        g = T0 + env(t); e_.key(f, g)
        kw = easy(H, "L", ("h", .096 + .02 * (1 - hit(g)), -.160, -.158), (-.30, .22, .93), (-.35, .85, -.15), (.9, .3, -.5), .8, .17) if NOW["j"] == 2 else {}
        H.key(f, at=(0, 0, 0), face=go(.12, -.10, -.12, -.06), headr=(go(.06, .04, .0, -.02), go(.05, -.06, -.10, .06), 0), look=(go(-.10, .10, .20, .08), .03), **kw, **mix(DEAD, dict(SMIRK, smile=.95, brow=(-.1, 1.0)), go(0, .3, .7, 1)))
        cam(f, t)
    return fr


def s24(d, T0):
    c = camera(2.0)
    wall("#ffb040", "#5a2a08", y=44, w=90, h=50, z=12, glow="#fff4c0", gx=.2, gz=3, gr=10, mid=.38, s=1.25)
    street(("#a8683a", "#98582e", "#b87a48"), "#ffe8a8", 4.6, 2.6, 4, .4, 12, "#8a6a4a", far="#a86a30", ws=1.4)
    lit("#fff0d0", 125, (-1.2, -1.9, 2.8), "#ffc050", 260, (1.7, 1.4, 2.4), "#ffd890", 220, amb="#5a3a14", a=.65)
    H, M_, K_ = leo(("hold", "flat")), woman(("open" if "open" in B.HANDS else "flat", "open" if "open" in B.HANDS else "flat")), grandpa(("fist", "fist")); q = sten()
    b1, w1 = banner((0, 0, 0), .8, .55, ("#f2700c",), 1); b2, w2 = banner((0, 0, 0), .8, .55, ("#d8402a", "#f4f0e6", "#3f6fc8"), 2)
    cf = Confetti(140)
    cam = push(c, 1.44, 0, 1.600, 33, .12, dur=d, T0=T0, pump=.02)

    def fr(f, t):
        g = T0 + env(t); cf.key(f, g); w1(f, g); w2(f, g + 1)
        u = .05 * bob(g)
        put(b1, T(-.95, 1.5, 1.45) @ R(0, .10 * flip(), 0), f); put(b2, T(.55, 1.6, 1.45) @ R(0, -.10 * flip(), 0), f)
        M_.key(f, at=(.50, .85, .05 + u), face=-.2, headr=(-.08, .06 * flip(), 0), handR=("c", -.30, -.10, 1.62), handL=("c", .30, -.10, 1.62), rotR=hand_m("R", (-.1, 0, 1), (.3, -1, 0)), rotL=hand_m("L", (.1, 0, 1), (-.3, -1, 0)), poleR=(-1, .5, -.2), poleL=(1, .5, -.2), **laugh(g, 1, 0))
        K_.key(f, at=(-.52, .90, u), face=.2, headr=(-.08, -.06 * flip(), 0), handR=("c", -.28, -.12, 1.58), handL=("c", .28, -.12, 1.58), poleR=(-1, .5, -.2), poleL=(1, .5, -.2), **laugh(g, 2, .8))
        sal = go(0, 0, 1, 1)
        kw = easy(H, "L", ("h", .175, -.10, .02), (-.75, -.1, .55), (-.1, -.55, -.8), (.9, .3, -.4)) if NOW["j"] >= 2 else {}
        H.key(f, at=(0, 0, 0), face=.04, headr=(go(.10, .02, -.02, -.02), go(0, .05, .10, .08), 0), look=(0, go(-.1, .02, .02, .02)), **upright(q, (-.285, -.22, 1.28), f, "R", -.12, -.10), **kw, **mix(DEAD, dict(SMIRK, smile=1.0, grin=.55, brow=(-.05, .95)), go(0, .6, 1, 1)))
        cam(f, t)
    return fr
