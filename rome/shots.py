"""24 shots. Each builds a small set and returns fr(frame, seconds). T0 is where the shot sits in the track, so bodies can move on the beat."""
from places import *
from folk import *
from anim import *
import folk
from script import BEAT, OFF
import groove
from groove import NOW, env, between, jolt

LAUGH = dict(smile=1.0, open=.85, blink=.0, squint=1.0, brow=(.55, .55), worry=.15)
GRIN = dict(smile=1.0, grin=1.0, squint=.45, brow=(.25, .25))
SMIRK = dict(smile=.75, press=.15, squint=.55, brow=(-.05, .75), sleepy=.35)
DEAD = dict(frown=.35, press=.3, sleepy=.75, brow=(.0, .0))
MAD = dict(frown=.8, worry=-.9, brow=(-.6, -.6), squint=.5)
SHOCK = dict(wide=1.0, open=.75, round=.5, brow=(1, 1), worry=.5)


_blinks = blinks


def blinks(t, times, w=0.17):
    """blinks run on real time: the shot's own time stands still between beats"""
    return _blinks(NOW["t"], times, w)


def bob(g, k=1.0):
    """low on the beat, up after it"""
    return k * (1 - jolt(NOW["s"], .12))


def hit(g, d=5.0):
    """full on the beat, then it melts away"""
    return math.exp(-d * 1.4 * NOW["p"])


def flip():
    """one side on this beat, the other side on the next"""
    return between(lambda k: 1 if k % 2 else -1)


def shake(i=0):
    """a laugh: hard on the beat, softer on the half"""
    s = NOW["s"] + .02 * (i % 3)
    return math.exp(-s / .22) * math.cos(2 * PI * s / (BEAT / 2))


def mix(a, b, u):
    """from one expression to another"""
    z = lambda v: (0, 0) if isinstance(v, tuple) else 0.0
    out = {}
    for k in {*a, *b}:
        x, y = a.get(k, z(b.get(k))), b.get(k, z(a.get(k)))
        out[k] = tuple(p + (q - p) * u for p, q in zip(x, y)) if isinstance(x, tuple) else x + (y - x) * u
    return out


def lit(key="#ffe0b8", ke=95, kp=(-1.5, -2.0, 2.7), rim="#5f8dff", re=150, rp=(1.7, 1.5, 2.4), rim2=None, re2=90, rp2=(-1.8, 1.4, 2.3), amb="#0b1430", a=.45, tgt=(0, 0, 1.45), fill=0, fc="#8fa8ff", ks=.7, sun=None):
    world(amb, a)
    light("AREA", kp, tgt, ke, key, ks)
    light("AREA", rp, tgt, re, rim, .9)
    light("AREA", (.4, -3.6, 2.6), (0, 0, 1.3), 34, key, 3.6)  # something for metal to mirror
    if rim2:
        light("AREA", rp2, tgt, re2, rim2, .9)
    if sun:
        light("SUN", sun[2], (0, 0, 0), sun[0], sun[1], .05)
    if fill:
        light("AREA", (1.6, -2.4, 1.2), tgt, fill, fc, 1.6)


def push(c, d=1.15, x=0.0, z=1.50, lens=33, in_=.09, dx=0.0, dz=0.0, tx=None, tz=None, dur=2.135, hand=.12, roll=0.0, focus=None, T0=0, pump=0.0, y=0.0, step=.085, side=.045, tilt=.010):
    """the camera steps in on every beat; the top of the head stays put under the words"""
    end, zend = d * 1.07 * (1 - in_), z + dz * .5

    def k(f, t):
        n, J, s = NOW["n"], NOW["J"], NOW["s"]
        go = lambda fn: fn(NOW["j"] - 1) + (fn(NOW["j"]) - fn(NOW["j"] - 1)) * NOW["e"]
        dd = end * (1 + step) ** (go(lambda j: n - 1 - j) - .12 * NOW["p"])
        zz = zend + .22 * 36 / lens * (end - dd)
        xx = x + go(lambda j: side * (1 if (j + int(T0)) % 2 else -1) * (.7 if j < 1 else 1)) + dx * .5
        jit = math.exp(-s / .09) * math.cos(2 * PI * s / .125)
        sg = 1 if NOW["k"] % 2 else -1
        ro = roll + go(lambda j: tilt * (1 if (j + int(T0)) % 2 else -1)) + .007 * jit * sg
        cam_key(c, f, (xx, y - dd, zz), ((x if tx is None else tx) + .004 * jit * sg, y, (zz if tz is None else tz + zz - zend) + .006 * jit), lens, focus=(x if tx is None else tx, (y - .06) if focus is None else focus, zz), roll=ro, hand=hand, seed=int(T0 * 3) % 17)
    return k


def hand_m(side, fingers, palm):
    """world rotation of a hand from where its fingers and its palm point"""
    Z = -Vector(fingers).normalized()
    X = Vector(palm) * (1 if side == "R" else -1)
    X = (X - X.dot(Z) * Z).normalized()
    return Matrix((X, Z.cross(X), Z)).transposed()


def rod(P, side="R", s=1.0, depth=.080, slide=0.0):
    """wrist target and rotation for a hand closed round a rod: P is the rod's frame, rod along +z"""
    o = T((.030 if side == "R" else -.030) * s, slide, -depth * s) @ R(PI / 2, 0, 0)
    H = P @ o.inverted()
    return dict([("hand" + side, H.translation.copy()), ("rot" + side, H.to_3x3().normalized())])


def easy(P, side, tgt, fingers, palm, pole, most=.55, reach=0):
    """a hand gesture whose wrist never bends further than a wrist can. With reach, the fingertip (that far from the wrist) stays put and the arm gives way"""
    sd = -1 if side == "R" else 1

    def f(Hc, He):
        w0 = He @ Vector(tgt[1:]) if isinstance(tgt, tuple) and tgt[0] == "h" else Vector(tgt)
        b0 = Vector(fingers).normalized()
        if isinstance(tgt, tuple) and tgt[0] == "h":
            b0 = (He.to_3x3().normalized() @ b0).normalized()  # a finger on the face turns with the face
        w1, b = w0, b0
        for _ in range(12 if reach else 1):
            e, w = B.ik(Hc @ Vector(B.joint("sh", sd)), w1, B.UA * P.s, B.FA * P.s, Hc.to_3x3() @ Vector(pole))
            a = (w - e).normalized()
            g = a.angle(b0)
            b = (a * math.sin(g - most) + b0 * math.sin(most)).normalized() if g > most else b0
            if reach:
                w1 = w1.lerp(w0 + (b0 - b) * reach, .6)
        return w1, hand_m(side, b, palm)
    return {"hand" + side: f, "pole" + side: pole}


SPIN03, SPIN11 = -.25, .25  # how far the hands are turned round the rod of the scroll
TIED = dict(handR=("c", -.05, .185, 1.00), handL=("c", .05, .185, 1.03), poleR=(-.9, .25, 0), poleL=(.9, .25, 0))


def bind(P, z=(1.235, 1.195, 1.155, 1.115), rx=.236, ry=.146, r=.0165, grow=0.0):
    """rope round the arms and chest"""
    e = link(bpy.data.objects.new("coils", None))
    q = np.linspace(0, 2 * PI, 24, endpoint=False)
    for i, zz in enumerate(z):
        o = rope([(rx * P.fat ** .5 * math.cos(a), .012 + ry * (1 + grow * i) * P.fat * math.sin(a) * (1.10 if math.sin(a) > 0 else 1.0), zz + .010 * math.sin(a * 2 + i * 2) + .006 * math.sin(a * 3 + i)) for a in q], r)
        o.data.splines[0].use_cyclic_u = True
        o.parent = e
    return e


def follow(o, m, f):
    put(o, m, f)


def sway(t, i, a=1.0):
    return dict(bend=(.02 * wob(t, i, .9) * a, .04 * wob(t, i + 3, .8) * a, .05 * wob(t, i + 7, .7) * a))


def ha(g, i=0, k=1.0):
    """shaking with laughter: shoulders and head"""
    w = shake(i)
    return dict(hip=(0, 0, .010 * k * w), bend=(-.09 * k + .030 * k * w, .03 * math.sin(g * 2 + i), 0), headr=(-.075 * k + .040 * k * w, .06 * math.sin(g * 1.7 + i), 0), shrug=.5 + .4 * w)


def laugh(g, i=0, shut=0.0):
    w = .5 + .5 * shake(i)
    return {**LAUGH, "open": .62 + .30 * w, "blink": shut}


def night_sea(color, top, glow_, crest="#5fb9d0", deep="#04101c", y0=2.6, amp=.16, z=.25, **k):
    wall(color, top, y=16, w=60, h=30, z=4, glow=glow_, **k)
    return Sea(50, 13, y0, z, amp, mat=water_mat(deep, crest, "#cfe9f2"))


def merge(*d):
    o = {}
    for x in d:
        o.update(x)
    return o


def mast(c="#6a5a28", sailc="#c8bc84", stripe="#6a6a20"):
    """a ship behind them: mast, yard, a slack sail, shrouds"""
    cyl((-.75, 3.2, 0), (-.75, 3.2, 7), .11, wood(c, .55, 5), 20)
    cyl((-2.6, 3.05, 3.55), (1.6, 3.05, 3.35), .055, wood(c, .55, 5), 14)
    sail((-.5, 3.0, 2.75), 3.4, 1.45, .35, sailc, stripe)
    for x in (.9, 1.35, 1.8):
        rope([(-.75, 3.2, 5.2), ((x - .75) / 2 + .02, 3.15, 2.9), (x, 3.0, .8)], .014)
    for z in (1.2, 1.55, 1.9, 2.25):
        k = (5.2 - z) / 4.4
        rope([(-.75 + 1.65 * k, 3.1, z), (-.75 + 2.1 * k, 3.08, z - .02), (-.75 + 2.55 * k, 3.06, z)], .009)


def camp(c="#8a2418", lamp_="#ff8a40", kind=0):
    """tents, spears and jars: shapes behind them, all in the colour of the scene"""
    m = pbr(c, .85, var=.2)
    tent((-1.05, 3.7, 0), 1.25, c, .35)
    tent((1.25, 4.3, 0), 1.35, c, -.4)
    for x, y, h, a in ((.18, 2.9, 2.15, .10), (.34, 3.0, 2.3, -.08), (-.32, 3.1, 2.2, -.12)):
        q = spear(h * 1.0); q.location, q.rotation_euler = (x, y, h * .45), (0, a, 0)
    for x, y, k in ((.78, 2.6, 1.05), (1.02, 2.8, .85), (-.80, 2.5, .95)):
        amphora((x, y, 0), k * 1.35, c)
    crate((-.55, 2.75, 0), .75, .3)
    light("POINT", (.1, 2.6, 1.0), (0, 0, 0), 60, lamp_, .25)
    light("POINT", (-.9, 2.5, 1.7), (0, 0, 0), 30, lamp_, .2)


def hold(c="#2f7c78", lamp_="#ffc070", kind=0):
    """inside the ship: boards, ribs, a shelf of jars, a lamp"""
    for i in range(16):
        z = .12 + i * .24
        cube((0, 3.0, z), (6, .06, .225), wood(c, .7, 3), .01)
    for x in (-1.5, -.5, .5, 1.5):
        cube((x + .1 * kind, 2.9, 2), (.13, .16, 4), wood(c, .65, 4), .02)
    for z in (1.18, 1.72):
        cube((0, 2.72, z), (3.6, .32, .045), wood(c, .6, 4), .008)
    r = np.random.default_rng(kind + 3)
    for z in (1.20, 1.745):
        x = -1.3
        while x < 1.3:
            k = r.uniform(.42, .60)
            if r.uniform() < .72:
                amphora((x, 2.70, z), k, (c, "#a5603a", "#7a5a48")[r.integers(3)])
            else:
                crate((x, 2.70, z), .22, r.uniform(-.2, .2))
            x += r.uniform(.22, .34)
    pendant((-.52 + .5 * (kind == 2), 2.05, 1.93), 2.5, 34, lamp_, .13)
    light("POINT", (.75, 2.2, 1.55), (0, 0, 0), 26, lamp_, .2)


# ================================================================================================ shots
def s01(d, T0):
    c = camera(1.5)
    wall("#13306e", "#02040c", y=7, w=30, h=16, z=3, glow="#2f62c0", gx=.3, gz=1.9, gr=2.4, mid=.30)
    S = Sea(30, 9, 1.9, .55, .10, mat=water_mat("#05122c", "#3d74b8", "#bcd8f5"))
    rail(-3, 3, 1.75, .95)
    planks(7, 4, 0, -2)
    cone((.05, .55, 3.6), .05, .62, 3.6, "#ffd6a0", .55)
    lit(ke=120, kp=(-1.1, -1.7, 2.9), rim="#4f86ff", re=190, rim2="#ffb060", re2=110, amb="#0a1636", a=.55)
    H, B_, K_ = hero("captive"), boss(), skinny()
    e = bind(H)
    cam = push(c, 1.16, .02, 1.570, 34, .10, dx=.10, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t)
        S.key(f, g)
        H.key(f, at=(.02, 0, 0), face=.10, **TIED, hip=(0, 0, .012 * bob(g)), bend=(.06, .05 + .02 * wob(t, 2), .03), headr=(K(t, (0, .05), (.5, -.03), (d, .02)), K(t, (0, .16), (.55, .05), (d, .11)), 0), aim=c.location, aimw=.55, look=(.02, .02), blink=blinks(t, [1.25]), **mix(SMIRK, GRIN, K(t, (.15, 0), (.60, 1))))
        follow(e, H.Hc, f)
        B_.key(f, at=(-.37, .62, 0), face=.45, **merge(ha(g, 1, .9), laugh(g, 1, .25)))
        K_.key(f, at=(.40, .72, 0), face=-.50, **merge(ha(g, 2, 1), laugh(g, 2, .9)))
        cam(f, t)
    return fr


def s02(d, T0):
    c = camera(1.6)
    wall("#8f1408", "#0a0101", y=5.5, w=26, h=15, z=3, glow="#e8481a", gx=-.2, gz=1.5, gr=1.9, mid=.28)
    beach(0, "#5a2a18")
    camp("#a03018", "#ff7a30")
    F1 = Fire((.75, 2.3, .0), 1.3, True, 70)
    lit("#ffd9a8", 105, (-1.3, -1.8, 2.5), "#ff4a20", 190, (1.7, 1.3, 2.2), "#ff8a40", 100, amb="#2a0604", a=.55)
    H, B_ = hero("captive", ("relax", "relax")), boss()
    B_.count = H.count  # arm in arm: they sway together
    cam = push(c, 1.24, 0, 1.575, 34, .10, dx=-.10, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t)
        F1.key(f, g)
        u = K(t, (.5, 0), (1.1, 1))
        B_.key(f, at=(.185 + .012 * (f >= 40), .13 + .045 * (f >= 40), 0), face=-.30, hip=(0, 0, -.05 + .012 * bob(g)), bend=(.02, .08, 0), headr=(-.03, .10 - .05 * u, -.06), **mix(laugh(g, 1, 1), dict(GRIN, blink=0, look=(.0, 0)), u * .0))
        H.key(f, at=(-.185, .0, 0), face=.16, hip=(0, 0, .010 * bob(g)), bend=(.05, .13, .04), headr=(.02, .20 + .03 * wob(t, 3), .02 - .30 * (1 - u)), handL=Vector((.345, .02, 1.45)), rotL=hand_m("L", (.55, -.75, -.35), (.1, -.2, -1)), poleL=(.6, .9, -.6),
              look=(K(t, (.35, .45), (.75, .02)), .02), blink=blinks(t, [.52]), **mix(SMIRK, dict(SMIRK, smile=1.0, brow=(-.2, 1.0)), u))
        cam(f, t)
    return fr


def s03(d, T0):
    c = camera(2.0)
    wall("#7fa6c4", "#0d2038", y=16, w=60, h=30, z=5, glow="#d5e4ea", gx=1.5, gz=2.0, gr=5, mid=.38)
    S = Sea(46, 13, 2.4, .10, .20, mat=water_mat("#123a55", "#6fb0c8", "#e8f4f6"))
    deck(sailc="#c9bd9c", stripe="#3f6486", c="#75543a")
    lit("#fff0d6", 130, (-1.6, -1.9, 2.8), "#a9d0ff", 170, (1.8, 1.2, 2.5), "#ffd9a0", 80, amb="#5a7a98", a=.55, sun=(1.2, "#fff2dc", (-4, -3, 5)))
    H = hero("tunic", ("hold", "point"))
    q = scroll(.27, .26)
    cam = push(c, 1.30, .02, 1.515, 34, .09, dx=.12, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t)
        S.key(f, g)
        rl = .05 * math.sin(g * 1.3)
        P = T(-.10 + .01 * wob(t, 2), -.42, 1.37 + .012 * bob(g)) @ R(-.42, .10 + rl * .5, .38) @ R(0, PI / 2, 0)  # rod across: roller along x
        follow(q, P @ R(0, -PI / 2, 0), f)
        M = T(-.20 - .15, -.42, 1.36) 
        u = K(t, (.85, 0), (1.25, 1))
        Hd = P @ T(0, 0, -.115)
        H.key(f, at=(.06, 0, 0), face=.02, hip=(.012 * math.sin(g * 1.3), 0, 0), bend=(.03, rl, 0), headr=(K(t, (.8, .10), (1.25, -.04)), .06 + rl, K(t, (.8, -.26), (1.25, 0))), aim=c.location, aimw=.5 * u, look=(K(t, (.75, -.30), (1.0, .0)), K(t, (.75, -.34), (1.0, .02))),
              **rod(Hd @ R(0, 0, SPIN03), "R"), **easy(H, "L", Vector((.235, -.30, 1.31 + .03 * u)), (-.1, -.15, 1), (-.7, -.6, 0), (.35, .15, -1)),
              blink=blinks(t, [.80, 1.7]), **mix(dict(brow=(.5, .5), press=.3, sleepy=.3), dict(SMIRK, grin=.7, smile=.9, sleepy=.15), u))
        cam(f, t)
    return fr


def s04(d, T0):
    c = camera(1.8)
    wall("#5c6420", "#080a02", y=9, w=36, h=18, z=3.4, glow="#aeb24a", gx=.2, gz=1.8, gr=2.6, mid=.30)
    S = Sea(30, 6, 2.3, .30, .16, mat=water_mat("#1b2208", "#8a9438", "#e6e8b8"))
    planks(6, 5, 0, -2.6, "#5a4424"); rail(-3, 3, 1.35, .92, "#4a3418"); mast('#6a5a28', '#c8bc84', '#6a6a20')
    lit("#fff0c4", 110, (-1.4, -1.9, 2.6), "#c8d650", 150, (1.8, 1.2, 2.4), "#ffd27a", 100, amb="#23280c", a=.6)
    H, B_, K_, G_ = hero("tunic"), boss(("hold", "relax")), skinny(("hold", "relax")), big()
    w = sword(); w2 = sword()
    cam = push(c, 1.32, .0, 1.605, 33, .10, dx=-.08, dur=d, T0=T0, pump=.012)

    def fr(f, t):
        g = T0 + env(t)
        S.key(f, g)
        up = lambda t0: spring(t, t0, 2.2, 7)
        a, b, k = up(.10), up(.62), up(1.14)
        P = T(.12 + .01 * wob(t, 1), -.40, K(t, (0, .85), (.35, 1.255))) @ R(-.16, -1.18 + .03 * wob(t, 4), .25)
        follow(w, P @ R(0, 0, PI / 2.6), f)
        B_.key(f, at=(.245, .08, -.75 * (1 - a)), face=-.34, hip=(0, 0, .01 * bob(g)), bend=(.05, .05, 0), headr=(.02, .10, -.10), **rod(P, "R", 1.05), poleR=(-.5, .6, -.8), look=(-.45, 0), blink=blinks(t, [1.6]), **dict(GRIN, brow=(-.5, -.3), worry=-.6))
        K_.key(f, at=(.03, .66, -.9 * (1 - b)), face=.05, headr=(0, -.10, 0), look=(-.2, 0), **dict(GRIN, wide=.6))
        G_.key(f, at=(-.45, .60, -.9 * (1 - k)), face=.42, headr=(0, .12, 0), look=(.4, 0), **dict(GRIN, worry=-.5))
        P2 = T(.20, .48, 1.42 - .9 * (1 - b)) @ R(.1, .35, 0); follow(w2, P2, f)
        H.key(f, at=(-.165, .06, 0), face=.22, hip=(0, 0, .006 * bob(g)), bend=(-.03, .03, 0), headr=(-.02, K(t, (.2, 0), (.5, .07)), K(t, (.18, -.1), (.42, .32), (1.25, .32), (1.55, -.12))), look=(K(t, (.10, 0), (.30, .5), (1.2, .5), (1.4, -.05)), 0), blink=blinks(t, [.24, 1.35]), **mix(dict(wide=.5, brow=(.6, .6)), dict(DEAD, brow=(-.1, .8)), K(t, (.4, 0), (.8, 1))))
        cam(f, t)
    return fr


def s05(d, T0):
    c = camera(1.8)
    wall("#0e5a5e", "#010a0c", y=6, w=28, h=15, z=3, glow="#28a6a0", gx=0, gz=1.6, gr=2.1, mid=.28)
    lit("#ffe6bc", 115, (-1.2, -1.9, 2.8), "#3fe0d4", 170, (1.8, 1.3, 2.4), "#ffc070", 110, amb="#062a2e", a=.6)
    B_, K_, O_ = boss(("offer", "offer")), skinny(), oldie()
    heap((0, -.16, .98), .40, .17, 420, r=.021)
    hold('#2f7c78', '#ffc070')
    Q = Shower(((-.75, .95, .9), (.75, 1.7, 2.5)), 60, r=.021)
    cam = push(c, 1.25, 0, 1.555, 33, .12, dur=d, T0=T0, pump=.030)

    def fr(f, t):
        g = T0 + env(t)
        Q.key(f, env(t))
        u = hit(g, 3.5)
        B_.key(f, at=(0, .14, 0), hip=(0, 0, .02 * u), bend=(.10, .03 * wob(t, 2), 0), headr=(-.10 - .05 * u, .05 * flip(), 0), handR=Vector((-.27, -.18, 1.30 + .05 * u)), rotR=hand_m("R", (-.2, -.8, .25), (.25, 0, 1)), handL=Vector((.27, -.18, 1.30 + .05 * u)), rotL=hand_m("L", (.2, -.8, .25), (-.25, 0, 1)), poleR=(-.7, .5, -.7), poleL=(.7, .5, -.7),
               **dict(GRIN, open=.35, wide=.75, squint=0, brow=(.8, .8)))
        K_.key(f, at=(-.37, .66, 0), face=.35, look=(.2, -.35), headr=(.14, -.08, 0), hip=(0, 0, .02 * u), **dict(wide=1, open=.5, round=.4, brow=(1, 1)))
        O_.key(f, at=(.38, .68, 0), face=-.35, look=(-.2, -.3), headr=(.12, .08, 0), hip=(0, 0, .02 * u), **dict(GRIN, wide=.5))
        cam(f, t)
    return fr


def s06(d, T0):
    c = camera(1.7)
    wall("#7d1420", "#0a0103", y=6, w=28, h=15, z=3, glow="#d83a34", gx=0, gz=1.6, gr=2.0, mid=.28)
    hold('#a03a30', '#ff9a50', 1)
    lit("#ffe0b8", 112, (-1.2, -1.9, 2.7), "#ff4a48", 170, (1.8, 1.2, 2.4), "#ff9a50", 90, amb="#26050a", a=.6)
    H, B_, K_ = hero("captive", ("relax", "point")), boss(), skinny()
    cam = push(c, 1.17, 0, 1.49, 33, .11, dx=.08, dur=d, T0=T0, pump=.014)

    def fr(f, t):
        g = T0 + env(t)
        a = K(t, (0, .4), (.25, 1))
        h_ = ha(g, 0, 1.25)
        H.key(f, at=(-.09, 0, 0), face=.02, **merge(h_, dict(headr=(h_["headr"][0], h_["headr"][1] + .10, 0))), handL=Vector((.17, -.42, 1.33 + .02 * shake())), rotL=hand_m("L", (.55, -.75, .10), (-.6, 0, -.7)), poleL=(.8, .4, -.7), handR=("c", -.10, -.20, 1.10), rotR=hand_m("R", (.9, -.2, .1), (0, 1, 0)), poleR=(-.9, .3, -.3), **{**laugh(g, 0, K(t, (.2, 0), (.4, 1), (1.3, 1), (1.45, .1), (1.7, .1), (1.85, 1))), "open": .75 + .25 * shake()})
        B_.key(f, at=(.29, .44, 0), face=-.42, headr=(.05, .06, 0), look=(-.35, -.02), blink=blinks(t, [.7, 1.5]), **mix(dict(wide=.3), dict(frown=.8, brow=(-.3, .7), worry=-.3, squint=.2), K(t, (.2, 0), (.6, 1))))
        K_.key(f, at=(-.38, .66, 0), face=.45, headr=(.0, -.12, 0), look=(K(t, (.7, .4), (.9, .75)), 0), blink=blinks(t, [.82]), **dict(open=.15, brow=(.9, .2), wide=.3, worry=.5))
        cam(f, t)
    return fr


def s07(d, T0):
    c = camera(1.8)
    wall("#1c5a3c", "#010804", y=6.5, w=28, h=15, z=3, glow="#48b87c", gx=.1, gz=1.7, gr=2.1, mid=.28)
    lit("#ffe8c0", 118, (-1.2, -1.9, 2.8), "#54f0a8", 160, (1.8, 1.2, 2.4), "#ffc878", 110, amb="#08281a", a=.6)
    H, B_ = hero("captive", ("point", "offer")), boss()
    heap((.0, 2.1, .1), 1.75, 1.95, 1500, r=.050)
    cam = push(c, 1.20, 0, 1.530, 33, .11, dx=-.08, dur=d, T0=T0, pump=.016)

    def fr(f, t):
        g = T0 + env(t)
        u = spring(t, .12, 2.2, 6)
        H.key(f, at=(-.13, 0, 0), face=.10, hip=(0, 0, .012 * hit(g)), bend=(-.05 * u, .07, 0), headr=(-.10 * u, .12 + .03 * wob(t, 1), -.02), aim=c.location, aimw=.4,
              handR=("c", -.13, -.215 - .012 * hit(g), 1.235), rotR=hand_m("R", (.95, .30, .05), (.1, .9, -.2)), poleR=(-1, .1, -.2), handL=Vector((.11 + .05 * u, -.36, 1.17 + .10 * u)), rotL=hand_m("L", (.35, -.85, .25), (-.2, .1, 1)), poleL=(.9, .4, -.6),
              look=(.03, .02), blink=blinks(t, [1.0]), **mix(SMIRK, dict(GRIN, brow=(.2, .9), sleepy=.25), K(t, (.2, 0), (.6, 1))))
        s = K(t, (.35, 0), (.62, 1))
        B_.key(f, at=(.27, .28, 0), face=-.45, headr=(-.02 + .02 * s, .07, 0), look=(-.35, .0), blink=blinks(t, [.40, 1.55]), **mix(dict(frown=.5, brow=(-.2, -.2)), SHOCK, s))
        cam(f, t)
    return fr


def s08(d, T0):
    c = camera(3.0)
    wall("#c98a4a", "#1b2540", y=26, w=90, h=44, z=9, glow="#ffd28a", gx=-1.5, gz=3.0, gr=6, mid=.36)
    beach(0, "#a07a50")
    S = Sea(80, 22, 5.2, .10, .16, mat=water_mat("#1f4258", "#6f9fae", "#fff0d8"))
    G_ = galley((1.5, 9.5, .25), .55, PI * 1.10, "#e6d8b8", "#8f2a22")
    lit("#ffe2b4", 130, (-1.7, -1.9, 2.6), "#ffb25a", 190, (1.4, 1.6, 2.3), "#8fb0ff", 80, amb="#6a5a58", a=.55, sun=(2.2, "#ffc27a", (-4, -3, 3)))
    H = hero("captive", ("flat", "relax"))
    cam = push(c, 1.42, -.05, 1.45, 33, .08, dx=.10, dur=d, T0=T0, side=.012, step=.075)

    def fr(f, t):
        g = T0 + env(t)
        S.key(f, g)
        put(G_, T(1.42 + .12 * t, 9.0 + .8 * t, .25 + .05 * math.sin(g * 1.4)) @ R(.02 * math.sin(g * 1.2), .03 * math.sin(g * 1.5), PI * 1.10) @ Matrix.Scale(.55, 4), f)
        w = flip() 
        u = K(t, (1.0, 0), (1.5, 1))
        H.key(f, at=(-.02, .05, 0), face=.55, bend=(-.02, .03, 0), headr=(-.03, -.06 + .05 * w, K(t, (1.0, .45), (1.5, -.42))), look=(K(t, (.95, .3), (1.2, -.25)), .02), handR=Vector((-.255 + .040 * w, -.24, 1.46)), rotR=hand_m("R", (.30 * w, -.05, 1), (.2, -1, .1)), poleR=(-.35, .25, -1), blink=blinks(t, [1.08]), **mix(dict(GRIN), dict(SMIRK), u))
        cam(f, t)
    return fr


def s09(d, T0):
    c = camera(1.8)
    wall("#6e0e0e", "#070000", y=6, w=28, h=15, z=3, glow="#c4281c", gx=0, gz=1.5, gr=2.0, mid=.26)
    lit("#ffdcb0", 112, (-.9, -2.0, 2.9), "#ff3a28", 200, (1.9, 1.2, 2.4), "#ff5a30", 170, amb="#200404", a=.55)
    H, B_, K_, G_, O_ = hero("captive"), boss(("hold", "hold")), skinny(("hold", "hold")), big(("hold", "hold")), oldie(("hold", "hold"))
    camp('#8a2418', '#ff6a30')
    W = [sword() for _ in range(4)]
    cam = push(c, 1.36, 0, 1.47, 33, .13, dur=d, T0=T0, pump=.012)

    def fr(f, t):
        g = T0 + env(t)
        H.key(f, at=(0, -.10, -.08), hip=(0, 0, .004), bend=(.04, 0, 0), headr=(.06, .16, 0), look=(K(t, (.55, .0), (.75, -.55), (1.1, -.55), (1.3, .55), (1.6, .55), (1.75, 0)), .0), blink=blinks(t, [.60, 1.15, 1.66]), **dict(DEAD, brow=(.05, .55)))
        for i, (P, x, y, fa, hx, hy, tilt, sd) in enumerate(((B_, -.33, .34, .32, -.27, -.30, 1.16, "R"), (G_, .34, .36, -.32, .28, -.34, -1.16, "L"), (K_, -.14, .84, .1, -.31, .55, .20, "R"), (O_, .17, .86, -.1, .34, .58, -.20, "L"))):
            b = hit(g + .06 * i, 4)
            M = T(hx, hy, (1.09 if i < 2 else 1.62) + .03 * b) @ R(-.20 if i < 2 else -.10, tilt + .05 * b, 0)
            follow(W[i], M @ R(0, 0, (-PI / 2, PI / 2, PI / 2, -PI / 2)[i]), f)
            P.key(f, at=(x, y, 0 if i < 2 else .16), face=fa, hip=(0, 0, .012 * b), bend=(.10, 0, 0), headr=(.06, .07 * (1 if x < 0 else -1), 0), look=(.35 * (1 if x < 0 else -1), -.08), **rod(M, sd, P.s), **{("pole" + sd): ((-1 if sd == "R" else 1) * .8, .5, -.6)}, blink=blinks(t, [.4 + .33 * i, 1.7]), **dict(GRIN, brow=(-.6, -.6), worry=-.8, squint=.3))
        cam(f, t)
    return fr


def s10(d, T0):
    c = camera(1.7)
    wall("#122a66", "#01030a", y=9, w=36, h=18, z=3.6, glow="#2f5ab8", gx=.5, gz=2.0, gr=2.6, mid=.30)
    beach(0, "#2c3a5c")
    m = moon((1.05, 8, 3.05), .42, "#dfe8ff", 2.2)
    tent((-1.7, 3.0, 0), 1.2, "#2a3f78", .5)
    F1 = Fire((.35, 1.9, .0), 1.0, True, 45)
    lit("#e6ecff", 100, (-1.3, -1.9, 2.6), "#5f94ff", 190, (1.8, 1.3, 2.5), "#ffa050", 90, (-1.4, 1.5, 1.6), amb="#0b1a40", a=.65)
    H, K_, G_ = hero("captive", ("point", "relax")), skinny(("relax", "hold")), big(("hold", "relax"))
    q1, q2 = cup(), cup()
    cam = push(c, 1.18, 0, 1.555, 33, .10, dx=.08, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t)
        F1.key(f, g)
        s = K(t, (.42, 0), (.58, 1))  # everybody freezes
        H.key(f, at=(-.10, -.02, 0), face=K(t, (0, .7), (.35, .06)), bend=(.05, .04, 0), headr=(.06, .10, 0), aim=c.location, aimw=.35, **easy(H, "R", ("h", -.012, -.205, -.180), (.10, .05, 1), (.95, .15, 0), (-.55, -.05, -1), .45, .17), look=(.02, 0), blink=blinks(t, [.30, 1.5]), **dict(round=.75, brow=(-.35, .35), worry=-.4, sleepy=.45, squint=.2))
        w = (1 - s) * shake()
        for i, (P, x, fa, sd, q) in enumerate(((K_, .29, -.32, "L", q1), (G_, -.42, .40, "R", q2))):
            sg = 1 if sd == "L" else -1
            M = T(x + sg * .16, .30, 1.62 + .03 * w) @ R(0, .06 * w, 0)
            follow(q, M @ T(0, 0, -.045), f)
            e_ = mix(laugh(g, i, .8), dict(wide=.9, press=.4, frown=.3, brow=(.9, .9), worry=.4, look=(-.45 if x > 0 else .45, 0)), s)
            P.key(f, at=(x, .56, 0), face=fa, hip=(0, 0, .012 * w), headr=(-.18 * (1 - s), .1 * (1 - s) * sg, 0), **rod(M @ R(0, 0, sg * -.3), sd), **{"pole" + sd: (sg * .9, .3, -.6)}, **e_)
        cam(f, t)
    return fr


def s11(d, T0):
    c = camera(1.8)
    wall("#6a5a12", "#080601", y=7, w=30, h=16, z=3.2, glow="#d0a42e", gx=0, gz=1.6, gr=2.3, mid=.28)
    beach(0, "#6a5424")
    F1 = Fire((-.75, 1.5, .0), 1.3, True, 60, 3)
    lit("#ffeabc", 112, (-1.3, -1.9, 2.6), "#ffc22e", 170, (1.8, 1.3, 2.4), "#ff9040", 110, amb="#2a2206", a=.6)
    H, B_, G_ = hero("captive", ("offer", "hold")), boss(), big()
    q = scroll(.26, .30)
    cam = push(c, 1.32, 0, 1.500, 33, .10, dx=-.08, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t)
        F1.key(f, g)
        u = flip()
        P = T(.14, -.30, 1.37 + .012 * u) @ R(-.45, -.08, -.35)
        follow(q, P, f)
        H.key(f, at=(.04, .10, .06), face=0, hip=(.012 * u, 0, 0), bend=(-.07, .05 * u, .05 * u), headr=(-.13 - .03 * u, -.10 * u, .05 * u), **easy(H, "R", Vector((-.165, -.27 - .03 * u, 1.25 + .04 * u)), (-.20, -.75, .40), (.1, .1, 1), (-.6, .4, -1), .4),
              **rod(P @ T(.105, 0, 0) @ R(0, PI / 2, 0) @ R(0, 0, SPIN11), "L"), poleL=(.5, .4, -1), blink=K(t, (.3, 0), (.45, 1), (1.1, 1), (1.22, 0)), look=(0, 0), **dict(open=.38 + .28 * (2 * hit(g) - 1), brow=(.9, .9), worry=.55, smile=.25))
        B_.key(f, at=(-.33, .62, -.03), face=.30, headr=(.05, -.10, .14), look=(K(t, (.7, .25), (.95, -.25)), .02), blink=blinks(t, [.8, 1.6]), **dict(DEAD, frown=.8, brow=(.5, -.3)))
        G_.key(f, at=(.36, .66, .0), face=-.30, headr=(.10 + .10 * K(t, (.4, 0), (1.2, 1), (1.32, .2), (d, 1)), .22, -.05), look=(0, -.1), blink=K(t, (.3, 0), (1.0, 1), (1.24, 1), (1.36, 0), (1.55, 0), (d, .9)), **dict(DEAD, open=.12))
        cam(f, t)
    return fr


def s12(d, T0):
    c = camera(2.0)
    wall("#5a1a4a", "#080106", y=6.5, w=28, h=15, z=3, glow="#b0408a", gx=0, gz=1.6, gr=2.1, mid=.28)
    lit("#ffe2c0", 112, (-1.3, -1.9, 2.6), "#ff5ab4", 150, (1.8, 1.2, 2.4), "#ffa060", 110, amb="#22061a", a=.6)
    H, B_, K_, O_ = hero("captive", ("relax", "point")), boss(), skinny(), oldie()
    hold('#8a3a70', '#ffa060', 2)
    cam = push(c, 1.32, 0, 1.500, 33, .10, dx=.10, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t)
        j = K(t, (.9, 0), (1.08, 1))
        p = j * hit(g, 3)
        H.key(f, at=(-.175, -.06, 0), face=K(t, (.7, .25), (1.0, .62)), bend=(.05 + .06 * p, .04, 0), headr=(.02 + .06 * p, .05, .05), look=(K(t, (.5, .55), (.7, .55)), .02), **easy(H, "L", Vector(K(t, (.85, (.02, -.20, .98)), (1.08, (.055, -.27, 1.36)))) + Vector((.03 * p, 0, -.03 * p)), (.25, .10, 1), (-.8, .5, .1), (.35, .15, -1)), blink=blinks(t, [.4, .8]),
              **mix(dict(wide=.3, brow=(.7, .7), smile=.3), dict(MAD, open=.30 + .25 * shake(), frown=.4), j))
        for i, (P, x, y, fa) in enumerate(((B_, .20, .34, -.18), (K_, -.03, .86, .0), (O_, .45, .88, -.3))):
            P.key(f, at=(x, y, .0 if i == 0 else .10), face=fa, headr=(.04, (.05, -.06, .05)[i], 0), look=(-.28, -.02), blink=blinks(t, [.62 + .03 * i, 1.55 + .05 * i], .24), **dict(DEAD, brow=((.0, .0), (.3, -.1), (-.2, .2))[i]))
        cam(f, t)
    return fr


def s13(d, T0):
    c = camera(1.3)
    wall("#7a0a0a", "#050000", y=6, w=28, h=15, z=3, glow="#d4201a", gx=0, gz=1.55, gr=1.7, mid=.24)
    lit("#ffd2a4", 120, (-1.7, -1.2, 2.3), "#ff2a20", 230, (1.6, .9, 2.0), "#ff5030", 120, amb="#1c0202", a=.4)
    E1 = Embers((0, .5, 1.0), 24, 1.0, spread=.9, rise=.5)
    H = hero("captive", ("point", "relax"))
    cam = push(c, 1.16, 0, 1.620, 33, .22, dur=d, T0=T0, step=.115, tilt=.018, pump=.022)

    def fr(f, t):
        g = T0 + env(t)
        E1.key(f, env(t))
        u = K(t, (.4, 0), (1.0, 1))
        H.key(f, at=(.06, 0, 0), face=.02, bend=(.10, .02, 0), headr=(.12 * u, .07, 0), aim=c.location, aimw=.6, look=(0, .06 * u), blink=blinks(t, [.32]),
              **easy(H, "R", Vector(K(t, (0, (-.20, -.26, 1.16)), (.32, (-.130, -.24, 1.395)))) + Vector((0, -.02 * hit(g), 0)), (.05, -.28, 1), (.75, -.55, 0), (-.5, .1, -1)), **mix(dict(GRIN, brow=(.3, .6)), dict(smile=.9, grin=.75, squint=.75, brow=(-.75, -.75), worry=-.75), u))
        cam(f, t)
    return fr


def s14(d, T0):
    c = camera(1.8)
    wall("#7a4a0e", "#0a0501", y=6, w=28, h=15, z=3, glow="#e89a34", gx=0, gz=1.6, gr=2.1, mid=.28)
    camp('#a0662a', '#ffb050', 1)
    lit("#ffe4b8", 118, (-1.2, -1.9, 2.8), "#ffa436", 170, (1.8, 1.2, 2.4), "#ff7a3a", 120, amb="#2a1604", a=.6)
    H, B_, K_, G_ = hero("captive"), boss(), skinny(), big()
    cam = push(c, 1.36, 0, 1.530, 33, .14, dur=d, T0=T0, pump=.010)

    def fr(f, t):
        g = T0 + env(t)
        s = K(t, (.95, 0), (1.30, 1))
        h_ = ha(g, 0, 1 - s)
        H.key(f, at=(0, -.02, -.02), **merge(h_, dict(headr=(h_["headr"][0] + .10 * s, .03, 0))), aim=c.location, aimw=.4 * s, **mix(laugh(g, 0, K(t, (.85, 1), (1.0, 0))), dict(press=.35, sleepy=.25, brow=(-.45, -.45), worry=-.35, frown=.1, look=(0, .03)), s))
        for i, (P, x, y, fa) in enumerate(((B_, -.29, .20, .28), (G_, .30, .22, -.28), (K_, .14, .82, -.05))):
            P.key(f, at=(x, y, 0 if i < 2 else .12), face=fa, **merge(ha(g, i + 1, 1.15), laugh(g, i + 1, (.95, 1, .9)[i])), handR=("c", -.13, -.23, 1.03) if i < 2 else None, handL=("c", .13, -.23, 1.03) if i < 2 else None, rotR=hand_m("R", (1, -.1, 0), (0, 1, 0)) if i < 2 else None, rotL=hand_m("L", (-1, -.1, 0), (0, 1, 0)) if i < 2 else None, poleR=(-1, .2, -.2), poleL=(1, .2, -.2))
        cam(f, t)
    return fr


def s15(d, T0):
    c = camera(2.0)
    wall("#6f8aa0", "#0c1624", y=24, w=80, h=40, z=8, glow="#cfdde4", gx=2.5, gz=3, gr=6, mid=.36)
    beach(0, "#8c8272")
    S = Sea(70, 20, 3.6, .10, .14, mat=water_mat("#22384a", "#8fb0bf", "#eef6f8"))
    galley((2.6, 8.5, .2), .5, PI * .35, "#e6d8b8", "#8f2a22")
    lit("#fff0dc", 118, (-1.5, -1.9, 2.7), "#a8d4ff", 180, (1.7, 1.4, 2.4), "#dfe8f0", 90, amb="#50606c", a=.6, sun=(1.6, "#fff0dc", (-4, -3, 4)))
    H, B_, K_ = hero("captive"), boss(("offer", "offer")), skinny()
    chest((-.34, .85, .52), .60, .15); heap((-.34, .84, .82), .27, .16, 230, r=.021); crate((-.34, .85, 0), .55, .15)
    sack((-.72, 1.0, 0), 1.3); sack((.06, 1.2, 0), 1.2, rot=1)
    Q = Shower(((-.54, .70, .95), (-.14, .95, 1.62)), 16, r=.021, vz=(-1.1, -.7))
    cam = push(c, 1.30, .02, 1.46, 33, .06, dx=-.12, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t)
        S.key(f, g); Q.key(f, env(t))
        w = walk(t, .55, 4 * BEAT / 2, .1, .6)
        y = K(t, (0, .42), (d, .04), e=lin)
        s = K(t, (1.05, 0), (1.45, 1))
        H.key(f, at=(.15, y, 0), face=.02, hip=w["hip"], hipr=w["hipr"], bend=w["bend"], footR=w["footR"], footL=w["footL"], fpR=w["fpR"], fpL=w["fpL"], headr=(.05 * s, -.04, 0), aim=c.location, aimw=.35, blink=blinks(t, [1.12]), **mix(dict(GRIN, look=(0, .02)), dict(MAD, frown=.25, press=.35, squint=.35, brow=(-.7, -.7), look=(0, .02)), s))
        b = hit(g, 3.5)
        B_.key(f, at=(-.37, 1.46, 0), face=.05, hip=(0, 0, .03 * b), bend=(.14, 0, 0), headr=(-.12, .05, 0), handR=Vector((-.64, 1.16, 1.36 + .12 * b)), rotR=hand_m("R", (.2, -.6, .4), (.2, 0, 1)), handL=Vector((-.10, 1.16, 1.36 + .12 * b)), rotL=hand_m("L", (-.2, -.6, .4), (-.2, 0, 1)), **laugh(g, 1, 1))
        K_.key(f, at=(-.78, 1.75, 0), face=.25, headr=(-.1, -.1, 0), hip=(0, 0, .03 * b), **laugh(g, 2, 1))
        cam(f, t)
    return fr


def s16(d, T0):
    c = camera(1.6)
    wall("#0e2c5e", "#01030a", y=16, w=60, h=30, z=5, glow="#2f6ab0", gx=1.4, gz=3, gr=5, mid=.34)
    S = Sea(46, 13, 2.5, .15, .34, mat=water_mat("#04122a", "#3f80b8", "#cfe6f5"), chop=1.4)
    planks(6, 5, 0, -2.6, "#33425a"); rail(-3, 3, 1.7, .92, "#2a3850")
    rope([(-1.4, 1.6, 3.6), (-.9, 1.62, 2.2), (-.6, 1.7, .9)], .018)
    lit("#ffe0b4", 112, (-1.7, -1.4, 2.3), "#5fa0ff", 230, (1.7, 1.2, 2.4), "#7fb0ff", 110, amb="#0a1a3a", a=.55, sun=(.7, "#8fb8ff", (4, 3, 4)))
    H = hero("captive", ("hold", "hold"))
    cape(H, "#2a3658", .36, 1.0, wind=.55)
    oar = cyl((0, 0, -1.2), (0, 0, .27), .030, wood("#6b4a2c", .5, 6), 18)
    cam = push(c, 1.22, 0, 1.560, 33, .14, dx=.10, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t)
        S.key(f, g, 1.3)
        rl = .06 * math.sin(g * 1.5)
        P = T(-.10 + .02 * math.sin(g * 1.1), -.47, 1.115) @ R(.35, .42 + .05 * math.sin(g * 1.1), 0)
        put(oar, P @ T(0, 0, -1.2), f)
        u = K(t, (.35, 0), (.80, 1))
        H.key(f, at=(.05, 0, 0), face=-.12, hip=(0, 0, 0), bend=(.05, rl, 0), headr=(.05, -rl * .5 + .03, K(t, (.35, -.55), (.80, .10))), **rod(P @ T(0, 0, .16) @ R(0, 0, .35), "R"), **rod(P @ T(0, 0, -.06) @ R(0, 0, -.6), "L"), poleR=(-.7, .1, -1), poleL=(.9, .4, -.6), look=(K(t, (.28, -.4), (.55, .02)), .03), blink=blinks(t, [.42]), **dict(MAD, frown=.35, press=.3, squint=.45, brow=(-.75, -.75)))
        cam(f, t)
    return fr


def s17(d, T0):
    c = camera(2.2)
    wall("#a8481a", "#140604", y=24, w=80, h=40, z=8, glow="#ffb054", gx=0, gz=2.6, gr=5.5, mid=.36)
    S = Sea(80, 20, 3.0, .15, .16, mat=water_mat("#2c120c", "#d0702c", "#ffe0b0"))
    G_ = [galley(p, .55, r, "#8f1c1c") for p, r in (((-1.55, 9.0, .2), .35), ((1.65, 9.6, .2), -.25), ((.2, 14, .2), .1))]
    planks(6, 5, 0, -2.6, "#6b4024")
    lit("#ffe2b0", 125, (-1.3, -1.9, 2.8), "#ff8a34", 200, (1.8, 1.3, 2.4), "#ffb060", 140, amb="#4a1e10", a=.55, sun=(1.8, "#ff9a50", (-4, -3, 3)))
    H = hero("armour", ("fist", "relax")); cape(H, CRIMSON, .36, 1.0, wind=.35)
    A_, C_, D_ = soldier(0, ("hold", "relax")), soldier(1, ("relax", "hold")), soldier(2)
    s1, s2 = spear(), spear()
    cam = push(c, 1.38, 0, 1.500, 33, .10, dz=.06, dur=d, T0=T0, pump=.022)

    def fr(f, t):
        g = T0 + env(t)
        S.key(f, g)
        for i, (o, p, r) in enumerate(zip(G_, ((-1.55, 9.0, .5), (1.65, 9.6, .5), (.2, 14, .7)), (.35, -.25, .1))):
            put(o, T(p[0], p[1] - .5 * t, p[2] + .05 * math.sin(g * 1.4 + i)) @ R(.02 * math.sin(g + i), .03 * math.sin(g * 1.5 + i), r) @ Matrix.Scale(.55, 4), f)
        b = hit(g, 4)
        H.key(f, at=(0, -.08, 0), hip=(0, 0, .010 * b), bend=(-.04, 0, 0), headr=(-.02, .04, 0), aim=c.location, aimw=.3, handR=("c", -.235, -.03, 1.00), rotR=hand_m("R", (.6, -.3, -.6), (.3, .9, 0)), poleR=(-1, .3, 0), handL=("c", .235, -.03, 1.00), rotL=hand_m("L", (-.6, -.3, -.6), (-.3, .9, 0)), poleL=(1, .3, 0), look=(0, .02), blink=blinks(t, [.9]), **dict(SMIRK, sleepy=.2, brow=(-.4, .35)))
        for i, (P, x, sd, q) in enumerate(((A_, -.345, "R", s1), (C_, .345, "L", s2))):
            sg = -1 if sd == "R" else 1
            M = T(x + sg * .065, .12, 1.30 + .05 * b) @ R(0, 0, 0)
            follow(q, M, f)
            P.key(f, at=(x, .40, 0), face=-.16 * (1 if x > 0 else -1), **rod(M @ R(0, 0, -sg * .4), sd, P.s), **{"pole" + sd: (sg * .9, .4, -.6)}, headr=(0, 0, 0), blink=blinks(t, [.5 + .7 * i]), **dict(frown=.3, press=.4, brow=(-.4, -.4), worry=-.4))
        D_.key(f, at=(.08, 1.05, .10), **dict(frown=.3, brow=(-.3, -.3)))
        cam(f, t)
    return fr


def s18(d, T0):
    c = camera(2.4)
    wall("#2c6e5c", "#020b0a", y=24, w=80, h=40, z=8, glow="#7fd0a8", gx=.4, gz=2.8, gr=5, mid=.34)
    beach(0, "#5c7058")
    S = Sea(80, 20, 3.6, .10, .14, mat=water_mat("#0a2a26", "#4fa88c", "#d8f2e4"))
    G_ = [galley((x, 12, .2), .5, r, "#a01c1c") for x, r in ((-1.5, .15), (-.1, 0.0), (1.6, -.15))]
    crate((.02, -.15, 0), .92, .0)
    heap((.02, -.10, .92), .34, .20, 330, r=.021)
    lit("#ffe8c0", 118, (-1.4, -1.9, 2.7), "#5fe8b8", 170, (1.8, 1.3, 2.4), "#ffb868", 100, amb="#103a30", a=.6, sun=(1.3, "#c8ffe0", (-4, -3, 3)))
    B_, K_, G2 = boss(("hold", "relax")), skinny(), big(("relax", "hold"))
    q1, q2 = cup("#d9a33c"), cup()
    cam = push(c, 1.42, 0, 1.50, 33, .09, dx=.10, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t)
        S.key(f, g)
        for i, o in enumerate(G_):
            x, r = ((-1.6, .15), (-.15, 0.0), (1.75, -.15))[i]
            put(o, T(x, 12.5 - 1.9 * t, .55 + .05 * math.sin(g * 1.4 + i)) @ R(0, .03 * math.sin(g * 1.5 + i), r) @ Matrix.Scale(.5 + .02 * i, 4), f)
        b = hit(g, 3.5)
        M = T(-.31, -.16, 1.52 + .07 * b) @ R(.1, -.12, 0); follow(q1, M @ T(0, 0, -.045), f)
        B_.key(f, at=(-.175, .16, 0), face=.14, **merge(ha(g, 1, .9), laugh(g, 1, 1)), **rod(M @ R(0, 0, .4), "R", 1.05), poleR=(-.9, .4, -.6))
        M = T(.345, -.10, 1.50 + .07 * b) @ R(.1, .12, 0); follow(q2, M @ T(0, 0, -.045), f)
        G2.key(f, at=(.235, .22, 0), face=-.20, **merge(ha(g, 2, .9), laugh(g, 2, 1)), **rod(M @ R(0, 0, -.4), "L"), poleL=(.9, .4, -.6))
        s = K(t, (1.05, 0), (1.30, 1))
        h_ = ha(g, 3, 1 - s)
        K_.key(f, at=(.06, .80, .14), face=.05 + 0 * s, **merge(h_, dict(headr=(h_["headr"][0], .0, K(t, (.62, 0), (.85, 1.0), (1.08, 1.0), (1.28, 0))))), **mix(laugh(g, 3, K(t, (.55, .9), (.65, 0))), SHOCK, s))
        cam(f, t)
    return fr


def s19(d, T0):
    c = camera(1.8)
    wall("#0e4a66", "#01060a", y=7, w=30, h=16, z=3.2, glow="#2f94bc", gx=0, gz=1.7, gr=2.2, mid=.28)
    lit("#ffe4bc", 122, (-1.2, -1.9, 2.8), "#4fc8ff", 190, (1.8, 1.2, 2.4), "#ffc27a", 110, amb="#08222e", a=.6)
    H = hero("armour", ("fist", "relax")); cape(H, CRIMSON, .36, 1.0)
    B_, K_, G2 = boss(), skinny(), big()
    planks(8, 6, 0, -2, '#2c4450'); mast('#4a5a5c', '#a01c1c', '#1c4a5c')
    E_ = [bind(B_), bind(G2, grow=.05), bind(K_)]
    S_ = [soldier(0), soldier(3)]
    cam = push(c, 1.38, 0, 1.490, 33, .11, dx=-.08, dur=d, T0=T0, step=.10, pump=.022)

    def fr(f, t):
        g = T0 + env(t)
        b = hit(g, 4)
        H.key(f, at=(0, .10, .04), bend=(-.03, .0, 0), hip=(0, 0, .01 * b), headr=(-.03, .07, 0), aim=c.location, aimw=.3, handR=("c", -.235, -.03, 1.00), handL=("c", .235, -.03, 1.00), rotR=hand_m("R", (.6, -.3, -.6), (.3, .9, 0)), rotL=hand_m("L", (-.6, -.3, -.6), (-.3, .9, 0)), poleR=(-1, .3, 0), poleL=(1, .3, 0), look=(0, .02), blink=blinks(t, [1.3]), **dict(GRIN, brow=(-.2, .75), squint=.6))
        for i, (P, x, y, z, fa, e_) in enumerate(((B_, -.235, -.16, -.38, .16, dict(SHOCK, open=.25)), (G2, .245, -.14, -.41, -.16, dict(frown=1, worry=.9, brow=(.5, .5), wide=.5)), (K_, .43, .66, -.02, -.3, SHOCK))):
            P.key(f, at=(x, y, z), face=fa, **TIED, bend=(.05, .05 * math.sin(g * 5 + i) * (.4 + b), .06 * math.sin(g * 6 + i * 2)), headr=(-.06, .05 * (1 if x > 0 else -1), 0), look=(K(t, (.4, .0), (.6, .4 if x < 0 else -.4), (1.3, .4 if x < 0 else -.4), (1.5, 0)), .1), blink=blinks(t, [.45 + .2 * i, 1.4 + .1 * i]), **e_)
            follow(E_[i], P.Hc, f)
        S_[0].key(f, at=(-.42, .74, .05), face=.2, **dict(frown=.3, brow=(-.4, -.4)))
        S_[1].key(f, at=(.10, 1.25, .12), **dict(frown=.3, brow=(-.4, -.4)))
        cam(f, t)
    return fr


def s20(d, T0):
    c = camera(2.0)
    wall("#7a1426", "#0a0104", y=7.5, w=32, h=18, z=3.4, glow="#d4404a", gx=.1, gz=1.8, gr=2.4, mid=.30)
    for x in (-1.75, 1.75, -.72, .80):
        column((x, 3.4 + (abs(x) < 1) * 1.6, 0), 4.6, .24, "#b06a62")
    lit("#ffe4c0", 118, (-1.3, -1.9, 2.7), "#ff5a5a", 160, (1.8, 1.2, 2.4), "#ffb070", 110, amb="#2c080e", a=.6)
    V, H = governor(("flat", "offer")), hero("armour"); cape(H, CRIMSON, .36, 1.0)
    cube((.10, -.42, .98), (1.5, .55, .06), wood("#5a2418", .4, 4), .012)
    heap((.02, -.40, 1.01), .26, .13, 200, r=.021)
    k = coin_mesh(r=.026)
    cam = push(c, 1.36, 0, 1.46, 33, .10, dx=.08, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t)
        p = K(t, (.55, 0), (.85, 1))
        V.key(f, at=(.155, .06, 0), face=-.06, bend=(.05, -.03, 0), headr=(K(t, (.5, .14), (.8, -.03)), -.10, .02), look=(K(t, (.45, -.15), (.65, -.30)), K(t, (.45, -.38), (.65, 0))), **easy(V, "R", Vector(K(t, (.55, (-.05, -.26, 1.06)), (.88, (-.050, -.33, 1.25)))) + Vector((0, -.012 * hit(g) * p, 0)), (.0, -.15, 1), (-.25, -1, 0), (-.25, .1, -1), .6),
              handL=Vector((.29, -.40, 1.17)), rotL=hand_m("L", (-.2, -.8, .1), (-.1, 0, 1)), poleL=(.9, .4, -.6), blink=blinks(t, [.56, 1.6]), **mix(dict(GRIN, wide=.4, squint=0), dict(SMIRK, sleepy=.6, brow=(.7, .7)), p))
        u = (t % (2 * BEAT)) / (2 * BEAT)
        put(k, T(.255, -.48, 1.235 + .16 * 4 * u * (1 - u)) @ R(u * 4 * PI, 0, .3), f)
        H.key(f, at=(-.27, .26, 0), face=.36, headr=(.03, -.03, .1), look=(K(t, (.9, .4), (1.1, -.35)), K(t, (.9, -.1), (1.1, .02))), blink=blinks(t, [.95]), **mix(dict(MAD, squint=.2), dict(DEAD, brow=(-.3, .5)), K(t, (.9, 0), (1.2, 1))))
        cam(f, t)
    return fr


def s21(d, T0):
    c = camera(1.2)
    wall("#12181f", "#010203", y=7, w=30, h=16, z=3.2, glow="#3a4a5a", gx=.5, gz=1.7, gr=1.8, mid=.24)
    lit("#ffe6cc", 105, (-1.9, -.5, 2.1), "#ff3a28", 210, (1.6, .8, 2.1), None, amb="#05070a", a=.30, ks=.45)
    H = hero("armour"); cape(H, CRIMSON, .36, 1.0, wind=.3)
    E1 = Embers((0, .5, 1.0), 26, 1.0, spread=.9, rise=.5)
    cam = push(c, 1.16, 0, 1.610, 34, .24, dur=d, T0=T0, step=.115, tilt=.018)

    def fr(f, t):
        E1.key(f, env(t))
        H.key(f, at=(0, 0, 0), face=-.04, bend=(.04, 0, 0), headr=(K(t, (0, .22), (1.0, .08)), .02, 0), aim=c.location, aimw=.55, look=(0, K(t, (.15, -.36), (.75, .05))), blink=blinks(t, [.55], .26), **dict(MAD, frown=.15, press=.45, squint=.42, brow=(-.8, -.8), worry=-.7))
        cam(f, t)
    return fr


def cross(x, y, z, s=1.0, rot=0.0):
    m = pbr("#160a08", .9)
    e = link(bpy.data.objects.new("cross", None))
    for o in (cube((0, 0, 1.3), (.13, .11, 2.9), m, .02), cube((0, -.02, 2.25), (1.35, .10, .13), m, .02)):
        o.parent = e
    e.location, e.scale, e.rotation_euler = (x, y, z), (s,) * 3, (0, 0, rot)


def s22(d, T0):
    c = camera(4.0)
    wall("#e0601c", "#2a0608", y=30, w=90, h=50, z=9, glow="#ffd27a", gx=.7, gz=5.4, gr=4.2, mid=.40)
    ico((.9, 29, 5.6), 2.0, glow("#ffe6a8", 2.2), 4).visible_shadow = False
    m = pbr("#1a0b08", .95)
    grid(60, 40, lambda u, v: ((u - .5) * 40, 3 + v * 14, .2 + 2.0 * np.exp(-((u - .55) / .20) ** 2) * np.sin(np.clip(v * 1.6, 0, 1) * PI / 2) + .06 * np.sin(u * 90) * np.sin(v * 40)), m)
    grid(30, 20, lambda u, v: ((u - .5) * 14, -4 + v * 8, .0 * u + .03 * np.sin(u * 60) * np.sin(v * 30)), m)
    for x, y, z, s in ((-1.9, 10.5, 1.45, .80), (-.55, 12, 1.95, .85), (.85, 12.5, 2.10, .88), (2.15, 11.5, 1.85, .82), (-3.2, 11.0, 1.0, .75), (3.4, 12, 1.4, .78)):
        cross(x, y, z, s, .06 * math.sin(x * 7))
    lit("#ff8a48", 26, (-1.8, -1.2, 2.4), "#ffb45a", 330, (1.3, 2.2, 2.7), "#ff6a30", 190, (-1.6, 1.8, 2.4), amb="#3a1008", a=.45, fill=34, fc="#ff9a50")
    H = hero("armour"); cape(H, CRIMSON, .36, 1.0, wind=.45)
    E1 = Embers((0, 1.5, .6), 34, 1.4, spread=1.4, rise=.7)
    cam = push(c, 1.75, .0, 1.38, 32, .10, dz=.10, dur=d, T0=T0, tz=1.62)

    def fr(f, t):
        E1.key(f, env(t))
        H.key(f, at=(-.20, .10, 0), face=PI - .55, bend=(-.02, 0, 0), headr=(-.03, 0, K(t, (.6, .10), (1.5, -.95))), look=(K(t, (.8, 0), (1.3, -.45)), 0), blink=blinks(t, [.95]), **dict(MAD, press=.4, frown=.2, squint=.3, brow=(-.5, -.5)))
        cam(f, t)
    return fr


def s23(d, T0):
    c = camera(1.8)
    wall("#2c3f56", "#020406", y=5, w=24, h=14, z=3, glow="#6a8cae", gx=.2, gz=1.8, gr=1.8, mid=.28)
    m = metal("#30363e", .5)
    for x in np.arange(-1.3, 1.31, .26):
        cyl((x, 1.35, 0), (x, 1.35, 4), .022, m, 12)
    cube((0, 1.35, 1.02), (3, .05, .06), m, .01)
    lit("#fff0dc", 108, (-1.2, -1.9, 2.8), "#8fc0ff", 180, (1.8, 1.0, 2.5), "#a8c4e8", 90, amb="#141c28", a=.6)
    B_, K_, G2 = boss(), skinny(), big()
    E_ = [bind(P) for P in (B_, K_, G2)]
    cam = push(c, 1.36, 0, 1.540, 33, .10, dx=.08, dur=d, T0=T0)

    def fr(f, t):
        g = T0 + env(t)
        for i, (P, x, y, z, fa, e_) in enumerate(((B_, 0, -.04, -.02, 0, dict(frown=.5, brow=(-.6, .8), worry=.2, squint=.2)), (K_, -.36, .38, .04, .22, dict(open=.18, brow=(.9, .1), worry=.6, wide=.3)), (G2, .36, .38, .02, -.22, dict(frown=.6, brow=(.6, .6), worry=.8)))):
            lk = [K(t, (.5, .0), (.7, -.5), (1.1, -.5), (1.3, .5), (1.65, .5), (1.8, .0)), K(t, (.55, .5), (1.45, .5), (1.6, 0)), K(t, (.95, 0), (1.15, -.5))][i]
            P.key(f, at=(x, y, z), face=fa, **TIED, headr=(0, (.10, -.12, .10)[i] + .03 * wob(t, i), lk * .35), look=(lk, 0), shrug=K(t, (.9, 0), (1.15, 1.1), (1.7, 1.1), (d, .4)) if i == 0 else 0, blink=blinks(t, [.6 + .5 * i, 1.68]), **e_)
            follow(E_[i], P.Hc, f)
        cam(f, t)
    return fr


def aureus(r=.066):
    """a gold coin with a head on it: laurel, big nose, long neck"""
    e = link(bpy.data.objects.new("aureus", None))

    def f(p):
        x, y, z = p[:, 0] / r, p[:, 2] / r, p[:, 1]
        q = np.stack([x, y, 0 * x], -1)
        rr = np.hypot(x, y)
        d = np.maximum(rr - 1.0 - .012 * np.sin(np.arctan2(y, x) * 5), 0 * x - 1) * r
        d = np.maximum(d, np.abs(z) - .0052)
        rim = np.maximum(np.abs(rr - .93) * r - .0035, np.abs(z) - .0075)
        k = smin(ell(q, (.02, .20, 0), (.36, .40, 1)), ell(q, (-.10, -.06, 0), (.24, .26, 1)), .06)
        k = smin(k, polycap(q, [(.04, 0, 0), (.08, -.42, 0), (.10, -.62, 0)], [.17, .19, .27], .05), .05)
        k = smin(k, cap(q, (-.33, .16, 0), (-.43, .04, 0), .04, .05), .03)
        k = smin(k, cap(q, (-.28, -.12, 0), (-.34, -.13, 0), .05, .035), .03)
        for a in np.linspace(.35, 2.75, 9):
            u = np.array([.02 + .36 * math.cos(a), .24 + .36 * math.sin(a), 0])
            k = np.minimum(k, cap(q, u, u + np.array([-.13 * math.sin(a) * 1, .13 * math.cos(a) + .03, 0]), .045, .02))
        for a in np.concatenate([np.linspace(.45, 1.15, 5), np.linspace(2.0, 2.7, 5), np.linspace(3.6, 4.2, 4), np.linspace(5.3, 5.9, 4)]):  # worn letters
            k = np.minimum(k, box(q, (.78 * math.cos(a), .78 * math.sin(a), 0), (.030, .060, 1), .01))
        rel = np.maximum(k * r, np.abs(z) - .0052 - np.clip(-k * r * .55, 0, .0050))
        return np.minimum(np.minimum(d, rim), rel)
    v, t, _ = mesh("aureus3", f, (-r * 1.08, -.013, -r * 1.08), (r * 1.08, .013, r * 1.08), .0009)
    o = meshobj("au", v, t, gold("#e2ab3e", .26)); o.parent = e
    return e


def s24(d, T0):
    c = camera(1.5)
    wall("#13306e", "#02040c", y=9, w=34, h=18, z=3.4, glow="#2f62c0", gx=.3, gz=1.9, gr=2.6, mid=.30)
    planks(12, 9, 0, -2, "#2a3448")
    crowd(46, (2.0, 6.0), 5.2, color="#1c2c56")
    cone((.05, .55, 3.6), .05, .62, 3.6, "#ffd6a0", .55)
    lit(ke=120, kp=(-1.1, -1.7, 2.9), rim="#4f86ff", re=190, rim2="#ffb060", re2=120, amb="#0a1636", a=.50)
    H = hero("triumph", ("pinch", "relax")); cape(H, PURPLE, .36, 1.0)
    q = aureus()
    cam = push(c, 1.20, -.01, 1.570, 34, .10, dx=.10, dur=d, T0=T0, side=.015, step=.10)

    def fr(f, t):
        g = T0 + env(t)
        u = K(t, (.05, 0), (.50, 1))
        P = Vector(K(t, (0, (-.09, -.30, 1.08)), (.50, (-.066, -.48, 1.43)))) + Vector((.004 * wob(t, 3), 0, .004 * wob(t, 5)))
        put(q, T(*P) @ R(.10, 0, .15 + K(t, (.1, -1.3), (.75, 0)) + .10 * wob(t, 6)), f)
        H.key(f, at=(.09, 0, 0), face=.05, hip=(0, 0, .010 * bob(g)), bend=(.05, .04, .06), headr=(K(t, (0, .05), (.5, -.02)), .10 + .02 * wob(t, 2), 0), aim=c.location, aimw=.55, look=(.02, .02), handR=P + Vector((-.050, .105, -.105)), rotR=hand_m("R", (.45, -.75, .55), (.75, .1, -.5)), poleR=(-.9, .3, -.8), blink=blinks(t, [.95]), **mix(SMIRK, GRIN, K(t, (.45, 0), (.95, 1))))
        cam(f, t)
    return fr
