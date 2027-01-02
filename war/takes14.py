"""The shots. Something changes on every beat, and most of the time it is a face."""
from who14 import *


ZOOM = dict(sunrise=1.25, hiding=1.05, gaza=1.18, north1=1.22, north2=1.18, teahouse=1.14, rooftop=1.10, desks=1.30, tea=1.16, shelter=1.24, sweep=1.20, window_=1.20, carry=1.24, phones=1.20, father=1.10, porch=1.22, pump=1.12, deal=1.20, launch=1.22, lookup=1.16, count_f=1.14, count_m=1.14, dawn_=1.10)
_ride, _Z = ride, [1.0]


def ride(c, f, a, b, ta, tb, lens=35, **k):
    """closer. it is about the faces"""
    return _ride(c, f, a, b, ta, tb, lens * _Z[0], **k)


def stride(sp=1.1, ph=0.0, amp=1.0, cad=2 * BEAT, arms=True):
    w = walk(u_() * BEAT, sp, cad, ph, amp); d = dict(hip=w["hip"], hipr=w["hipr"], bend=(.02, 0, w["bend"][2]), footR=w["footR"], footL=w["footL"], fpR=w["fpR"], fpL=w["fpL"])
    if arms:
        d.update(handL=("c", .31, -.03 + .16 * w["swing"], .90), handR=("c", -.31, -.03 - .16 * w["swing"], .90))
    return d


def motes(seed=1, n=50, box_=((-1.4, -.5, .2), (1.4, 2.4, 2.8)), c=("#d8c8a8", "#c8b48c"), s=.007):
    from gear import Confetti
    return Confetti(1, box_, c, seed, .00002)  # dust reads as ink blots on a drawn page: none of it


HUG = dict(handR=("c", -.045, -.31, 1.16), handL=("c", .05, -.32, 1.10), poleR=(-.9, .2, -.6), poleL=(.9, .2, -.6))
LAP = dict(handR=("c", -.08, -.34, 1.02), handL=("c", .08, -.35, 1.00), poleR=(-.9, .3, -.5), poleL=(.9, .3, -.5))


# ================================================================================================ two strangers
def face_in_dark(who, c_, rimc, read_side, wallc):
    """a phone is the only light in the room"""
    c = camera(1.9); P = who(("hold", "relax") if read_side == "R" else ("relax", "hold")); ph = Phone(e=.5, lum=3); cube((0, 1.5, 1.6), (6, .1, 3.4), pbr(wallc, .9, bump=(5, .3, .01), var=.1), 0); pane(.62 if read_side == "R" else -.62, 1.44, 1.75, .7, 1.1, "#1c3468", 1.0)
    world("#0e1630", .75); light("AREA", (1.7, 1.2, 2.3), (0, .3, 1.5), 95, rimc, .8); light("AREA", (-1.7, 1.2, 2.2), (0, .3, 1.5), 85, "#3a68c8", .8); light("AREA", (-.9, -1.5, 2.1), (0, .2, 1.5), 16, "#8fb0e0", .8); gl = light("AREA", (0, -.50, 1.40), (0, .2, 1.60), 9, c_, .22); light("AREA", (.7 if read_side == "L" else -.7, -1.4, 1.9), (0, .2, 1.58), 26, "#ffdcc0", .7); W_ = Flash((1.0, .9, 2.0), (0, .2, 1.5), 210, "#ff9a50", .6)
    sd = 1 if read_side == "R" else -1
    def fr(f, t):
        at = (0, .30, 1.62 - 1.62 * P.s); k = go(0, 1); W_.key(f, k)
        h = read(P, at, 0, (-.06 * sd, -.36, 1.27), read_side, -.45, ph, f)
        P.key(f, at=at, face=0, **h, headr=(go(.16, -.02), go(.05 * sd, -.05 * sd), go(-.02, -.38 * sd)), look=(go(0, -.45 * sd), go(-.45, .25)), **mix(dict(NUMB), dict(SCARED), k)); key_(gl, "energy", go(10, 7), f)
        ride(c, f, (.10 * sd, -1.25, 1.58), (0, -.92, 1.60), (0, .2, 1.56), (0, .2, 1.57), 33, focus=(0, .16, 1.58), sh=.5)
    return fr


def her(d, T0):
    return face_in_dark(nika, "#bfe0ff", "#2fb0b8", "R", TEAL)


def him_(d, T0):
    return face_in_dark(adam, "#bfe0ff", "#9a6aff", "L", PLUM)


def descend(who, c_, kid_, rim):
    """down. everybody on every floor, every time"""
    c = camera(3.2); stairs(c_); P = who(("relax", "relax")); K = kid_(("fist", "relax")); world("#1a2440", .8); light("AREA", (-.3, -1.6, 2.6), (0, 1.8, 1.4), 120, "#ffe0b4", .8); light("AREA", (.3, 4.6, 4.4), (0, 2, 1.4), 300, rim, 1.0); o, bl = bulb((0, 1.9, 3.5), 70, L=3); D_ = motes(3, 50, ((-.7, .4, .5), (.7, 3.2, 3.6))); W_ = Flash((0, 4.3, 4.6), (0, 1.5, 1.2), 420, "#ffb070", .8)
    def fr(f, t):
        u = 3.3 - 1.30 * u_(); y, z = UPST(u); y2, z2 = UPST(u + 1.3); key_(bl, "energy", 70 * (1 - .7 * NOW["J"]), f); W_.key(f); D_.key(f, env(t) * .8)
        sg = 1 if NOW["k"] % 2 else -1; w = stride(1.1, 0, 1.2, arms=False); bb = .035 * NOW["J"]
        P.key(f, at=(-.20, y, z - bb), face=.05, **w, handR=("c", -.26, -.20 + .08 * sg, 1.10), handL=("c", .30, .10, 1.06), headr=(.10, .05 * sg, go(.0, -.45)), look=(go(0, -.3), go(-.2, .2)), **SCARED)
        K.key(f, at=(.33, y2 - .18, z2 - .05 - bb), face=-.06, **stride(1.0, .5, 1.2, arms=False), handR=("c", -.20, -.25, 1.30), handL=("c", .26, -.18, 1.12 + .04 * sg), headr=(.05, -.06 * sg, .1), **dict(SCARED, open=.3))
        ride(c, f, (.04, -1.45, 1.35), (0, -1.30, 1.25), (0, 1.6, 1.80), (0, 1.1, 1.45), 27, focus=(-.1, y - .1, z + 1.4), sh=1.0)
    return fr


def down_f(d, T0):
    return descend(nika, TEAL, lambda h: girl(h, "#e0628a"), "#3ac0c8")


def down_m(d, T0):
    return descend(adam, PLUM, lambda h: girl(h, "#f0b43a", "#dca884", "girlb"), "#a87aff")


def pair(sit=True, **k):
    return nika(("relax", "relax")), adam(("relax", "relax"))


def strangers(d, T0):
    """the same step, the same position, one wall"""
    c = camera(5); Split(); duo(); P, A_ = pair(); L_ = [bulb((s * .62, .5, 2.45), 24, L=1.2) for s in (-1, 1)]; st = pbr("#b8b0a4", .6); D_ = motes(5, 60, ((-1.2, -.6, .3), (1.2, 1.6, 2.6)))
    for s in (-1, 1):
        cube((s * .78, .95, .19), (1.34, .62, .38), st, .015); cube((s * .78, 1.35, .38), (1.34, .8, .76), st, .015)
    def fr(f, t):
        D_.key(f, env(t) * .3); k = go(0, 1, 2)
        for s, p in ((-1, P), (1, A_)):
            p.key(f, at=(s * .40, .72, 0), face=-s * .06, **dict(SIT, hip=(0, .12, -.50)), **LAP, bend=(go(.30, .22, .18), 0, 0), headr=(go(.25, .0, -.02), 0, go(0, -s * .05, s * .48)), look=(go(0, 0, s * .4), go(-.3, .3, 0)), **mix(NUMB, SCARED, go(0, 1, .35)))
        for _, l in L_:
            key_(l, "energy", 24 * (1 - .75 * NOW["J"]), f)
        ride(c, f, (0, -2.35, 1.22), (0, -1.90, 1.22), (0, .6, 1.10), (0, .6, 1.12), 30, focus=(0, .55, 1.0), sh=.7)
    return fr


def map_(d, T0):
    """who is where"""
    c = camera(9); O = atlas(); N_ = [("IRAN", "Iran", (.15, 4.1, .55), .95), ("ISRAEL", "Israel", (.80, -.40, .30), .37), ("GAZA", "Palestine", (-.02, -.74, .30), .32), ("LEBANON", "Lebanon", (-1.05, .06, .30), .33)]
    B_ = [sign_(s, p, z) for s, n, p, z in N_]
    def fr(f, t):
        for i, (s, n, p, z) in enumerate(N_):
            a = 1.0 if NOW["j"] > i else (NOW["e"] if NOW["j"] == i else 0.0); q = O[n]; q.scale = (1, 1, max(.35, a * (1.9 + .5 * NOW["J"] * (NOW["j"] == i)))); q.keyframe_insert("scale", frame=f); B_[i].scale = (max(1e-3, a),) * 3; B_[i].keyframe_insert("scale", frame=f)
        ride(c, f, (-.25, -3.05, 4.75), (.10, -2.85, 4.95), (-.10, 2.30, 0), (.05, 2.38, 0), 28, focus=(0, 1.5, 0), sh=.6)
    return fr


# ================================================================================================ 2023
def field(y=1.0):
    wall("#ff9a5a", "#3a5a9a", y=60, w=130, h=70, z=15, glow="#fff0b8", gx=-4, gz=3, gr=13, mid=.34); plane((0, 20, 0), 80, 60, pbr("#a8935a", .95, bump=(6, .8, .05), var=.25)); world("#a88a9a", .7)
    light("SUN", (4, 9, 3.0), (0, 0, 0), 3.4, "#ffc080", .04); light("AREA", (-2.2, y - 3, 2.8), (0, y, 1.3), 260, "#ffd8b0", 1.6); light("AREA", (3, y + 2.5, 2.6), (0, y, 1.3), 420, "#ff9a50", 1.2)
    for i, (x, yy, s, cc) in enumerate(((-5, 15, 1.2, "#5a7a4a"), (6, 18, 1.5, "#4a6a42"), (-9, 24, 1.8, "#5a7048"), (2, 27, 1.5, "#4a6a42"))):
        tree_((x, yy, 0), s, cc, i)


def sunrise(d, T0):
    """they were dancing. then somebody looked up"""
    c = camera(6); field(3.0); G = [one_of(0, ("relax", "relax")), one_of(5, ("relax", "point")), adam(("relax", "relax")) if False else one_of(1, ("relax", "relax"))]; M_ = [one_of(i, ("relax", "relax")) for i in (0, 5, 1)]
    tc = ("#e85a8a", "#3ab0c0", "#f0b43a")
    for i, x in enumerate((-2.6, 2.7, 1.4)):
        y = 9.5 + 1.5 * i; cyl((x, y, 0), (x, y, 2.9), .04, pbr("#e8e2d4", .5), 10); lathe([(1.7, 2.0), (1.0, 2.35), (.3, 2.8), (0, 3.0)], linen(tc[i]), (x, y, 0), 10)
    A_ = [Arc(parab((8 + .8 * i, 34 + i, 2), (-9 + 1.6 * i, 8 + 2 * i, 11 + i), 2.4), .055, "#fff0d8", 6, .75) for i in range(5)]
    def fr(f, t):
        for i, a in enumerate(A_):
            a.key(f, .22 + NOW["t"] * .62 - .05 * i)
        k = go(.35, 1)
        for i, p in enumerate(G):
            x, y = ((-.62, 2.6), (.52, 2.9), (.06, 4.0))[i]; p.key(f, at=(x, y, 0), face=PI + (.35, -.30, .1)[i] * k, handR=("c", *mix_((-.30, .0, .92), (-.30, -.06, .95), k)), handL=("c", *mix_((.30, .0, .92), (.20, -.52, 1.52) if i == 1 else (.28, -.16, 1.1), k)), headr=(-.38 * k, 0, 0), **SCARED)
        for i, p in enumerate(M_):
            x, y = ((-1.5, 5.8), (1.6, 6.2), (-.7, 7.2))[i]; p.key(f, at=(x, y, .03 * NOW["J"]), face=PI + .2 * (i - 1), handR=("c", -.30, -.10, .95), headr=(-.30 * k, 0, .1), **SCARED)
        ride(c, f, (.15, -1.0, 1.25), (0, -.5, 1.35), (0, 4, 1.95), (0, 4, 2.20), 26, focus=(0, 2.9, 1.6), sh=1.3)
    return fr


def hiding(d, T0):
    """behind a car, with a phone, without a sound"""
    c = camera(2.4); field(.6); P = one_of(0, ("flat", "hold")); ph = Phone(e=.5, lum=2); K = Car("#d8dce4", lamps=0); K.key(1, T(.15, 2.15, 0) @ R(0, 0, PI / 2)); K.key(200, T(.15, 2.15, 0) @ R(0, 0, PI / 2)); S1 = Puffs(12, "#4a4040", 4); W_ = Flash((2.4, 1.2, 2.4), (0, .5, 1.0), 360, "#ffb060", .8)
    def fr(f, t):
        W_.key(f); at = (-.05, .72, 0); S1.key(f, 1.4 + NOW["t"] * .5, (-3.0, 14, .5), reach=(1.5, .5, 6), size=(.6, 2.2), life=6, spread=(.4, .3, .2), a=.6)
        P.key(f, at=at, face=.10, **dict(FLOOR), **read(P, (at[0], at[1], at[2] - .66), .1, (.12, -.33, 1.18), "L", -.5, ph, f), handR=("h", -.018, -.150, -.060), rotR=("ch", .2, 0, 1.2), poleR=(-.9, .2, -.9), bend=(.16, 0, 0), headr=(go(.14, .02), go(.06, -.04), go(.05, -.42)), look=(go(.05, -.5), go(-.4, .1)), worry=1.0, brow=(.6, .6), wide=go(.5, 1.0), squint=0)
        ride(c, f, (.25, -1.45, 1.05), (.05, -1.08, 1.00), (0, .6, .88), (0, .6, .90), 30, focus=(0, .5, .9), sh=.9)
    return fr


def frame_(c="#c9a25a"):
    """a framed photograph"""
    return bundle([cube((0, .008, 0), (.26, .018, .33), wood("#6a4426", .4, 6), .006), cube((0, -.003, 0), (.21, .006, .28), pbr("#f2ead8", .6), .002)], "frame")


def dinner_room(c="#8a5a4a", win="#1c2c54"):
    plane((0, 1, 0), 9, 9, wood("#7a5434", .5, 6)); cube((0, 3.0, 1.7), (9, .1, 3.5), pbr(c, .85, bump=(5, .3, .01), var=.08), 0); cube((0, 2.94, .09), (9, .06, .18), pbr("#e8e0d0", .6), .01); pane(-.95, 2.94, 1.72, .8, 1.15, win, 1.0)


def chair_(c="#9a6a3a", M=None):
    w = wood(c, .5, 6); P = [cube((0, 0, .46), (.44, .42, .05), w, .012), cube((0, .19, .98), (.40, .04, .16), w, .012), cube((0, .19, .76), (.40, .03, .07), w, .01)] + [cube((sx * .19, sy * .18, .23), (.045, .045, .46), w, .006) for sx in (-1, 1) for sy in (-1, 1)] + [cube((sx * .19, .19, .76), (.045, .045, .60), w, .006) for sx in (-1, 1)]; e = bundle(P, "chair"); put(e, M or T(0, 0, 0)); return e


def chair(d, T0):
    """a place laid for somebody"""
    c = camera(3.4); dinner_room(); w = wood("#a8743e", .45, 5); cube((0, .95, .76), (2.1, 1.0, .05), w, .015); cube((0, .95, .775), (2.0, .60, .03), linen("#f2ead8"), .004)
    M_, D_, S_ = mother(("relax", "relax")), dad(("relax", "relax")), girl(("relax", "relax"), "#f0b43a", "#dca884", "girlb"); ch = chair_("#b8803e", T(0, .12, 0) @ R(0, 0, PI)); yl = pbr("#f6c820", .5)
    for x, y in ((0, .62), (-.66, .95), (.66, .95)):
        lathe([(0, 0), (.09, 0), (.125, .018), (.12, .022), (.085, .008), (0, .008)], pbr("#fbf7ee", .25, coat=.8), (x, y, .79), 30)
    hp = [cube((0, -.118, .98), (.055, .012, .18), yl, .004), cube((-.045, -.122, .84), (.045, .010, .17), yl, .004, (0, .30, 0)), cube((.045, -.122, .84), (.045, .010, .17), yl, .004, (0, -.30, 0))]
    for s in (-1, 1):
        o = lathe([(.030, -.022), (.046, -.022), (.046, .022), (.030, .022), (.030, -.022)], yl, seg=20, rot=(PI / 2, 0, 0)); o.scale = (1.0, 1, .62); o.location = (s * .050, -.13, .985); o.rotation_euler.y = s * .35
    C_ = [candle(.20, .028), candle(.20, .028)]
    for i, (e, fl) in enumerate(C_):
        e.location = (-.16 + .32 * i, 1.10, .79)
    lights("#ffe0b8", 250, "#ff9a5a", 330, "#5a8aff", 300, "#4a4460", .95, 1.2, 1.2); light("AREA", (0, .9, 2.5), (0, 1.8, 1.1), 42, "#ffd8a8", .7); cl = light("POINT", (0, 1.05, 1.16), (0, 0, 0), 12, "#ffa850", .06); light("SPOT", (0, -1.2, 2.9), (0, .1, .8), 90, "#ffeccc", .1, angle=.5, blend=.7)
    def fr(f, t):
        key_(cl, "energy", 12 + 3 * NOW["J"] + math.sin(9 * t), f); j = go(0, 1, 2, 3)
        M_.key(f, at=(-.58, 1.72, 0), face=.28, **dict(SIT), handR=("c", -.16, -.34, 1.16), handL=("c", *go((.10, -.36, 1.16), (.10, -.36, 1.16), (.04, -.17, 1.34), (.04, -.17, 1.34))), headr=(go(.10, .18, .22, .05), .05, go(.15, .20, .1, .20)), look=(.2, go(-.2, -.45, -.5, -.3)), blink=go(0, 0, 1, 0), **dict(PAIN))
        D_.key(f, at=(.60, 1.75, 0), face=-.28, **dict(SIT), handL=("c", .16, -.34, 1.16), handR=("c", *go((-.12, -.36, 1.16), (-.12, -.36, 1.16), (-.12, -.36, 1.16), (-.36, -.22, 1.24))), headr=(go(.20, .22, .12, .10), 0, go(-.2, -.2, -.1, .45)), look=(go(-.2, -.2, 0, .3), -.35), **dict(NUMB, frown=.5))
        S_.key(f, at=(.02, 2.05, .10), face=0, **dict(SIT), handR=("c", -.10, -.3, 1.15), handL=("c", .10, -.3, 1.15), headr=(go(.15, .1, .1, .02), 0, go(-.4, .0, -.35, 0)), look=(0, go(0, -.4, 0, -.4)), **dict(PAIN, frown=.3))
        ride(c, f, (.20, -3.0, 1.78), (0, -2.45, 1.66), (0, 1.0, 1.04), (0, 1.0, 1.08), 40, focus=(0, 1.3, 1.1), sh=.5)
    return fr


# ------------------------------------------------------------------------------------------------ gaza
def dusty(key=300):
    world("#a89c94", .85); light("SUN", (4, -3, 7), (0, 3, 0), 2.4, "#fff0d0", .12); light("AREA", (-1.8, -1.2, 2.8), (0, 1.8, 1.2), key, "#ffeed8", 1.6); light("AREA", (2.8, 4.6, 3.0), (0, 2, 1.2), 420, "#ffcf98", 1.4); light("AREA", (-3, 4.6, 2.8), (0, 2, 1.2), 300, "#9ac0e0", 1.4)


def sackcloth():
    return bundle([(lambda o: (setattr(o, "scale", (.24, .19, .22)), o)[1])(ell_(1, linen("#8a6a9a"))), cyl((0, 0, .17), (0, 0, .28), .05, linen("#8a6a9a"), 14, r2=.085)], "sack")


def gaza(d, T0):
    """everything they own, and his hand"""
    c = camera(4); gaza_(); dusty(); P, K = mum_g(("relax", "hold")), boy_g(("hold", "relax")); B_ = [one_of(2, ("relax", "relax")), one_of(3, ("relax", "relax")), one_of(1, ("relax", "relax"))]; sk = sackcloth(); ds = Puffs(14, "#cfc0a8", 3); D_ = motes(4, 90, ((-1.8, -.6, .2), (1.8, 4, 3.2)), ("#f0e4cc", "#c8b89c"), .010); SM = Puffs(12, "#6a625c", 8); W_ = Flash((-2, 9, 5), (0, 2, 1), 1500, "#ffb060", 2)
    def fr(f, t):
        u = u_(); y = 2.55 - .36 * u; W_.key(f, go(1, 0, 1, 0)); D_.key(f, env(t) * .5); ds.key(f, 1 + NOW["t"] * .5, (0, 9, .3), reach=(4, 2, .8), size=(1.0, 2.4), life=6, spread=(3, 1.5, .2), a=.4); SM.key(f, 1.5 + NOW["t"] * .5, (2.0, 17, 5), reach=(2.5, 0, 9), size=(1.2, 3.6), life=7, spread=(.6, .4, .3), a=.55)
        at = (-.22, y, 0); w = stride(1.0, 0, 1.0, arms=False); sh = P.key
        hx = Vector((.145, y - .10, .84))
        P.key(f, at=at, face=.03, **w, handL=hx + Vector((.0, 0, .06)), handR=("c", -.17, -.17, 1.34), poleR=(-.8, .2, -.9), poleL=(.6, .9, -.4), headr=(go(.05, -.08, .12, .02), .04, go(.0, -.30, .40, .05)), look=(go(0, -.3, .3, 0), go(0, .2, -.4, 0)), **mix(dict(TIRED), dict(SCARED), go(0, 1, .2, .3)))
        h = P.hw["R"].translation; put(sk, T(h.x - .10, h.y + .40, h.z - .06) @ R(-.9, .25, .2), f)
        K.key(f, at=(.44, y - .02, 0), face=-.03, **stride(1.0, .5, 1.1, arms=False), handR=hx + Vector((.05, 0, -.01)), handL=("c", .26, -.10, .98), poleR=(-.7, .6, -.4), headr=(go(-.02, .0, -.20, .0), -.04, go(.1, -.35, .35, .0)), look=(0, go(0, .1, .3, 0)), **mix(dict(NUMB, wide=.3), dict(SCARED), go(0, 1, .4, .2)))
        for i, b in enumerate(B_):
            b.key(f, at=((-1.25, 1.15, -.55)[i], y + (1.9, 2.5, 3.9)[i], 0), face=(.05, -.05, 0)[i], **stride(.95, .3 * i), headr=(.15, 0, 0), **TIRED)
        ride(c, f, (.20, -1.9, 1.05), (.02, -1.55, 1.15), (.06, 2, 1.18), (.06, 1.5, 1.15), 28, focus=(.05, y, 1.2), sh=.9)
    return fr


def kite_(c=("#e83a3a", "#f6c83a")):
    m = [linen(x) for x in c]; me = []
    P = [pyobj("k%d" % i, [(0, 0, 0), a, b], [(0, 1, 2)], m[i % 2]) for i, (a, b) in enumerate((((0, 0, .36), (.27, 0, .04)), ((.27, 0, .04), (0, 0, -.46)), ((0, 0, -.46), (-.27, 0, .04)), ((-.27, 0, .04), (0, 0, .36))))]; w = wood("#6a4426", .5, 6)
    P += [cyl((0, .006, -.46), (0, .006, .36), .007, w, 8), cyl((-.27, .006, .04), (.27, .006, .04), .007, w, 8)]; return bundle(P, "kite")


def kite(d, T0):
    """he made it out of a shopping bag"""
    c = camera(3.0); gaza_(11, 3.2); dusty(260); K = boy_g(("hold", "hold")); k_ = kite_(); cube((.0, 1.72, .17), (1.9, .9, .34), pbr("#b8ac9c", .95, bump=(5, .6, .03), var=.2), .03, (.04, .03, .1)); cube((.9, 2.4, .35), (1.0, .8, .14), pbr("#a89c90", .95, bump=(5, .6, .03), var=.2), .02, (.5, .3, .4)); D_ = motes(4, 70, ((-1.5, -.6, .2), (1.5, 3, 3.0)), ("#f0e4cc", "#c8b89c"), .008); ds = Puffs(12, "#cfc0a8", 6); tl = [cube((0, 0, 0), (.07, .004, .035), linen(("#f6c83a", "#e83a3a")[i % 2]), 0) for i in range(6)]
    def fr(f, t):
        D_.key(f, env(t) * .4); ds.key(f, 1 + NOW["t"] * .4, (0, 10, .3), reach=(4, 2, .8), size=(1.0, 2.4), life=6, spread=(3, 1.5, .2), a=.4); s = K.s; at = (0, 1.42, .02)
        KM = T(.0, 1.00, go(.42, .42, .44, .46)) @ R(-.45, go(.16, -.08, .06, 0), go(.15, -.1, .05, 0)) @ Matrix.Scale(.56, 4); put(k_, KM, f); k_.scale = (.56,) * 3; k_.keyframe_insert("scale", frame=f)
        for i, o in enumerate(tl):
            p = KM @ Vector((.05 * math.sin(i * 1.3 + 2 * t), -.02, -.50 - .10 * i)); put(o, Matrix.Translation(p) @ R(.4, .5 * math.sin(i + 3 * t), .3), f)
        K.key(f, at=at, face=0, hip=(0, .10, -.52), footR=(-.13, -.46, .05), footL=(.14, -.42, .05), handR=KM @ Vector((-.30, .03, .02)), handL=KM @ Vector((.30, .03, .02)), poleR=(-1, .3, -.5), poleL=(1, .3, -.5), bend=(go(.20, .16, .06, .02), 0, 0), headr=(go(.30, .24, -.08, -.04), go(.06, -.04, .04, 0), go(-.1, .1, 0, 0)), look=(0, go(-.5, -.4, .05, .05)), blink=go(0, 1, 0, 0), **mix(dict(NUMB), dict(worry=.75, brow=(.35, .35), wide=.35, press=.15), go(0, 0, 1, 1)))
        ride(c, f, (.25, -1.05, .95), (0, -.30, .86), (0, 1.3, .74), (0, 1.3, .80), 32, focus=(0, 1.28, .85), sh=.6)
    return fr


# ------------------------------------------------------------------------------------------------ north
def mattress(c="#8ab0d8"):
    m = linen(c, stripe="#f2ead8") if False else linen(c); return [cube((0, 0, 0), (1.25, 1.75, .17), m, .06), cube((.04, .03, .18), (1.2, 1.65, .16), linen("#d88a9a"), .06), cube((-.25, -.3, .40), (.55, .42, .28), leather("#7a4a2a"), .03), cube((.32, .25, .38), (.50, .60, .24), linen("#5a7a5a"), .06)]


def jam(mood="red"):
    wall("#ff8a50", "#2a2050", y=60, w=130, h=70, z=15, glow="#ffd090", gx=2, gz=4, gr=13, mid=.34); world("#8a6a80", .7); plane((0, 14, 0), 9, 50, road_mat()); plane((0, 14, -.02), 80, 60, pbr("#7a6a4a", .95, bump=(5, .8, .05), var=.25)); light("SUN", (4, 8, 3.2), (0, 0, 0), 2.6, "#ffb070", .05); light("AREA", (-1.9, -2, 2.8), (0, 1.6, 1.3), 260, "#ffe0c0", 1.5); light("AREA", (2.8, 4, 2.6), (0, 1.6, 1.3), 380, "#ff8a4a", 1.2)


def north1(d, T0):
    """southern Lebanon: a mattress on the roof and nobody left behind"""
    c = camera(4.5); jam(); C_ = [Car("#4a9a8a", lamps=9), Car("#e8e2d4", lamps=9), Car("#c84a3a", lamps=9), Car("#5a7ab0", lamps=9)]; B_ = [bundle(mattress(("#8ab0d8", "#d8b04a", "#b08ad0", "#8ad0a0")[i]), "roofbag") for i in range(4)]; F_ = [dad(("fist", "flat"), "#c87a3a", "dadl", "#d09870", "#2a1c14"), girl(("hold", "hold"), "#58b0d8", "#d8a078", "girll"), nana(("relax", "hold"))]; bear = teddy(); ds = Puffs(12, "#c8a080", 5)
    def fr(f, t):
        u = u_(); ds.key(f, 1 + NOW["t"] * .5, (0, 12, .2), reach=(5, 2, .6), size=(.8, 2.0), life=6, spread=(3, 1.5, .2), a=.35)
        for i, (k, b) in enumerate(zip(C_, B_)):
            x, y = ((.80, 4.5), (-1.6, 7.2), (.9, 10.4), (-1.5, 13.6))[i]; y -= .18 * u if i else 0; z = .02 * NOW["J"] * (i % 2); k.key(f, T(x, y, z), .18 * u if i else 0); put(b, T(x, y + .30, 1.66 + z + .01 * NOW["J"]) @ R(0, .02 * (1 if NOW["k"] % 2 else -1), 0), f)
        at = (-.42, 1.75, 0); F_[0].key(f, at=at, face=.20, handL=("c", *go((.20, -.42, 1.28), (.28, -.38, 1.24))), handR=("c", *go((-.32, -.20, 1.05), (-.30, -.38, 1.50))), poleR=(-1, .3, -.4), headr=(0, 0, go(-.25, .25)), look=(go(-.2, .3), 0), **mix(dict(SCARED, open=.4), dict(PAIN, open=.5), go(0, 1)))
        at = (.16, 1.50, 0); BM = T(.16, 1.19, .74) @ R(.1, 0, go(.1, -.1)); put(bear, BM, f); F_[1].key(f, at=at, face=-.08, handR=BM @ Vector((-.10, -.02, -.03)), handL=BM @ Vector((.10, -.02, -.07)), poleR=(-1, .3, -.5), poleL=(1, .3, -.5), headr=(go(.05, -.12), .05, go(.1, -.1)), look=(0, go(-.2, .2)), **dict(SCARED))
        F_[2].key(f, at=(.64, 1.95, 0), face=-.25, handL=("c", .05, -.22, 1.28), headr=(.08, 0, go(.1, .3)), **PAIN)
        ride(c, f, (.25, -1.65, 1.2), (.10, -1.3, 1.22), (.1, 2, 1.20), (.1, 2, 1.24), 28, focus=(0, 1.6, 1.2), sh=.9)
    return fr


def teddy(c="#b87a42"):
    m, l = pbr(c, .95, bump=(60, .7, .004), var=.12, sheen=.4), pbr("#e8c898", .95, bump=(60, .5, .003)); k = pbr("#14100e", .2, coat=1.0); P = []
    for r, p, mm in ((.070, (0, 0, 0), m), (.060, (0, -.006, .105), m), (.026, (-.046, 0, .155), m), (.026, (.046, 0, .155), m), (.026, (0, -.055, .092), l), (.030, (-.072, -.02, .02), m), (.030, (.072, -.02, .02), m), (.034, (-.045, -.045, -.062), m), (.034, (.045, -.045, -.062), m), (.008, (-.021, -.058, .122), k), (.008, (.021, -.058, .122), k), (.009, (0, -.082, .098), k)):
        o = ell_(r, mm); o.location = p; P.append(o)
    return bundle(P, "teddy")


def north2(d, T0):
    """northern Israel: a bus, and ten minutes to pack"""
    c = camera(4.5); jam(); B_ = Bus("#f0ece0"); B_.key(1, T(1.9, 7.2, 0) @ R(0, 0, .12)); B_.key(200, T(1.9, 7.2, 0) @ R(0, 0, .12)); F_ = [mother(("fist", "relax")), one_of(5, ("fist", "hold")), girl(("relax", "fist"), "#f0b43a", "#dca884", "girlb"), opa(("relax", "relax"))]; K = [suitcase("#c8503a"), suitcase("#3a6a9a")]; ds = Puffs(12, "#c8a080", 5)
    for x, y, h in ((-4.6, 10, 3.2), (-5, 15, 4), (-3.8, 19, 3.4)):
        flat_((x, y, 0), 3, h, 3, .5, "#e8dcc8", int(y), .2)
    def fr(f, t):
        u = u_(); y = 2.35 - .36 * u; ds.key(f, 1 + NOW["t"] * .5, (0, 12, .2), reach=(5, 2, .6), size=(.8, 2.0), life=6, spread=(3, 1.5, .2), a=.3)
        for i, p in enumerate(F_):
            x, dy = ((-.42, 0), (.55, .25), (.06, -.28), (-.95, 1.3))[i]; w = stride(1.1, (.0, .5, .25, .3)[i], 1.1, arms=False); a = dict(handR=("c", -.33, -.02, .80 if i < 2 else .95), handL=("c", .30, -.06, .95))
            p.key(f, at=(x, y + dy, 0), face=(.05, -.05, 0, .05)[i], **w, **a, headr=((.05, .0, -.06, .1)[i], 0, go((-.1, .3, .2, 0)[i], (.45, -.35, -.3, 0)[i])), **(SCARED if i != 3 else TIRED))
            if i < 2:
                h = p.hw["R"].translation; put(K[i], T(h.x, h.y, h.z - .05) @ R(.06 * math.sin(u * PI), 0, .05), f)
        ride(c, f, (.25, -1.65, 1.15), (.05, -1.45, 1.18), (.05, 2, 1.22), (.05, 1.7, 1.20), 27, focus=(0, y - .1, 1.2), sh=.9)
    return fr


# ================================================================================================ 2024
def teahouse(d, T0):
    """everybody stops stirring"""
    c = camera(3.4); plane((0, 1, 0), 9, 9, pbr("#7a4a3a", .5, bump=(5, .2, .01), var=.1)); cube((0, 3.3, 1.8), (9, .1, 3.8), pbr("#2f6a6a", .8, bump=(5, .3, .01), var=.1), 0)
    for i in range(22):
        cube((-4.4 + i * .42, 3.24, .62), (.38, .03, 1.2), pbr(("#3a8a8a", "#e0c070")[i % 2], .3, coat=.7), .006)
    for i in range(3):
        pendant((-1.3 + 1.3 * i, 2.5, 2.75), 1.0, 20, ("#ff9a50", "#ffd080", "#ff9a50")[i], .11)
    tv = quad(0, 0, 1.30, .81, image_mat(os.path.join(HERE14, "screens", "tv.png"), 1.3)); tv.location = (0, 3.10, 2.12); cube((0, 3.16, 2.12), (1.42, .08, .93), pbr("#0c0d12", .3, .3), .02)
    G = [opa(("relax", "hold")), nika(("relax", "relax")), one_of(1, ("flat", "relax")), one_of(2, ("relax", "relax"))]; lights("#ffe0b8", 160, "#ff9a5a", 300, "#4ab8c8", 300, "#2a2a38", .85, 1.4, 1.2); tl = light("AREA", (0, 2.7, 2.1), (0, 1.0, 1.3), 90, "#ffb890", .9); tb = cube((0, .78, .70), (1.5, .62, .05), pbr("#d8b25a", .3, .7), .02); gl = [teaglass() for _ in range(3)]
    for g, p in zip(gl, ((-.42, .62, .73), (.10, .70, .73), (.46, .60, .73))):
        g.location = p
    def fr(f, t):
        k = go(0, 1, 1, 1); q = go(0, 0, 0, 1); key_(tl, "energy", 90 + 60 * NOW["J"], f)
        for i, p in enumerate(G):
            at = ((-.60, 1.35, 0), (.06, 1.62, 0), (.68, 1.35, 0), (-.15, 2.35, 0))[i]; f0 = (.30, 0, -.32, .1)[i]; tw = ((2.0, 2.5, -2.1, 2.6)[i])
            p.key(f, at=at, face=f0 + tw * .55 * k * (1 - q), **(SIT if i < 3 else {}), handR=("c", -.16, -.30, 1.14), handL=("c", *go((.14, -.32, 1.14), (.18, -.28, 1.12), (.18, -.28, 1.12), (.03, -.19, 1.47) if i in (1,) else (.16, -.30, 1.14))), headr=(-.10 * k * (1 - q) + .08 * q, 0, tw * .32 * k * (1 - q)), look=(0, 0), **mix(dict(CALMF), dict((SCARED, SCARED, PAIN, PAIN)[i]), k))
        ride(c, f, (.15, -1.85, 1.45), (0, -1.35, 1.42), (0, 1.6, 1.36), (0, 1.6, 1.42), 27, focus=(0, 1.4, 1.3), sh=.8)
    return fr


CALMF = dict(smile=.25, sleepy=.1)


def teaglass():
    return bundle([lathe([(0, .0), (.030, .0), (.026, .035), (.034, .085), (0, .085)], pbr("#b8501c", .08, coat=1.0), seg=24), lathe([(.030, .083), (.0345, .085), (.036, .108), (.0335, .108)], pbr("#f0f4f8", .05, coat=1.0), seg=24), lathe([(0, -.008), (.055, -.006), (.062, .004), (0, .0)], pbr("#fbf7ee", .25, coat=.8), seg=26)], "tea")


def arcs(d, T0):
    """three hundred of them, all at once"""
    c = camera(9); O = atlas(); r = np.random.default_rng(7); A_ = []
    for n in ("Israel", "Iran"):
        O[n].scale = (1, 1, 1.9)
    for i in range(28):
        a = ll(r.uniform(46.0, 54.0), r.uniform(29.5, 37.5), .3); b = ll(34.9 + r.uniform(-.2, .3), 31.8 + r.uniform(-.9, 1.0), .25); A_.append((Arc(parab(a, b, r.uniform(.9, 1.7)), .012, ("#ffb45a", "#ff8a3a", "#ffd890")[i % 3], 7, .42, 2.4), r.uniform(0, .45), r.uniform(.85, 1.15)))
    sign_("ISRAEL", (.0, -.62, .34), .34); sign_("IRAN", (1.35, 3.75, .50), .58, lean=-.8)
    def fr(f, t):
        g = .55 * NOW["t"] + .45 * u_() * BEAT
        for a, dl, v in A_:
            a.key(f, (g - dl) * 1.22 * v)
        ride(c, f, (.3, -3.0, 3.6), (0, -2.5, 2.7), (.1, 2.3, .5), (.05, 1.6, .5), 28, focus=(0, 1.2, .2), sh=1.0)
    return fr


def roof_(mood="m"):
    """a flat roof at night: tanks, a railing, the city"""
    dusk_("#22305e", "#04060f", "#4a5a9a", gz=3); plane((0, 2, 0), 9, 9, pbr("#8a8278", .8, bump=(5, .4, .02), var=.15)); far_city(22, 46, 3, "#121a30", lit_=.6, z=-3.5, h=(3.5, 7))
    for k in range(13):
        cyl((-3 + k * .5, 4.6, 0), (-3 + k * .5, 4.6, 1.0), .018, pbr("#2a2e3a", .5), 8)
    cyl((-3.2, 4.6, 1.0), (3.2, 4.6, 1.0), .028, pbr("#2a2e3a", .5), 10)
    for x in (-1.9, 2.0):
        cyl((x, 3.9, .5), (x, 3.9, 1.6), .42, pbr("#e0dcd0", .5), 30); cube((x, 3.5, .45), (1.0, .06, .9), pbr("#1a2a4a", .15, .3, coat=1.0), .01, (-.7, 0, 0))


def rooftop(d, T0):
    """the sky over Tel Aviv"""
    c = camera(4); roof_(); P, K, D_ = adam(("relax", "point")), girl(("fist", "relax"), "#f0b43a", "#dca884", "girlb"), mother(("relax", "flat")); world("#1c2848", .85); light("AREA", (-1.8, -1.6, 2.8), (0, 2, 1.4), 150, "#bcd0ff", 1.2); light("AREA", (2.6, 4.5, 3.5), (0, 2, 1.4), 320, "#ff9a5a", 1.2); light("AREA", (-2.6, 4.5, 3.2), (0, 2, 1.4), 260, "#8a6aff", 1.2)
    A_ = [Arc(parab((8 - 2.4 * i, 30, 15 + i), (-5 + 2.4 * i, 20, 6 + .6 * i), 1.0), .075, "#ffb060", 8, .5) for i in range(3)]; U_ = [Arc(parab((-3 + 2.2 * i, 24, 0), (-1.6 + 1.8 * i, 22, 10.5 + 1.2 * (i % 2)), 1.2), .05, "#cfe4ff", 8, .6) for i in range(2)]; X_ = [Pop((-1.6, 22, 10.5), .55), Pop((2.0, 22, 11.7), .6), Pop((.2, 22, 8.8), .5)]; W_ = Flash((0, 6, 7), (0, 2, 1.4), 1500, "#ffd090", 2)
    def fr(f, t):
        for i, a in enumerate(A_):
            a.key(f, .25 + NOW["t"] * .5 - .05 * i)
        for i, a in enumerate(U_):
            a.key(f, .5 + NOW["t"] * .95 - .18 * i)
        X_[0].key(f, hitat(0)); X_[1].key(f, hitat(1)); X_[2].key(f, hitat(.5)); W_.key(f)
        P.key(f, at=(-.28, 2.2, 0), face=PI - .55, handL=("c", *go((.28, -.2, 1.1), (.22, -.50, 1.56))), handR=("c", -.30, -.1, .95), headr=(-.38, 0, go(-.05, .15)), **dict(SCARED, open=.4))
        K.key(f, at=(.34, 2.0, 0), face=PI + .6 + go(0, 2.35), handR=("c", *go((-.22, -.28, 1.20), (-.14, -.20, 1.36))), handL=("c", *go((.26, -.1, .95), (.14, -.20, 1.36))), headr=(go(-.42, .05), 0, go(0, .1)), **dict(SCARED, open=.5)); D_.key(f, at=(.95, 2.8, 0), face=PI + .7, handL=("c", .05, -.18, 1.36), headr=(-.28, 0, 0), **SCARED)
        ride(c, f, (.15, -1.5, 1.0), (0, -1.1, 1.05), (.1, 4, 2.15), (.1, 4, 2.35), 25, focus=(0, 2.2, 1.5), sh=1.3)
    return fr


def phone_old(c="#c42a20"):
    m, k = pbr(c, .25, coat=.8), pbr("#1a1a1e", .4); base = bundle([cube((0, 0, .03), (.20, .17, .06), m, .02), cube((0, .01, .075), (.13, .09, .04), m, .015)], "base"); h = bundle([cyl((-.085, 0, 0), (.085, 0, 0), .016, m, 16), cyl((-.085, 0, .01), (-.085, -.045, -.005), .030, m, 20), cyl((.085, 0, .01), (.085, -.045, -.005), .030, m, 20)], "hs"); return base, h


def desks(d, T0):
    """two offices, two phones, the same sentence"""
    c = camera(5); Split("#5a4632", "#3a4658", ("#5a3a22", "#6a6a72"), win=("#c8783a", "#3a5a9a"), we=.9, h=3.6, wz=2.25); duo("#ffe0b0", "#cfe0ff", 75, 120, "#1a1c28", .7, .8, 1.3); S_ = [suit(0, ("fist", "flat")), suit(1, ("flat", "fist"))]; H_ = [phone_old(), phone_old()]
    for s in (-1, 1):
        cube((s * .76, .42, .74), (1.30, .62, .07), wood(("#6a3f20", "#4a4a52")[s > 0], .4, 5), .015); cube((s * .76, .14, .38), (1.26, .05, .68), wood(("#5a3418", "#3e3e46")[s > 0], .4, 5), .01); cyl((s * 1.08, .5, .78), (s * 1.08, .5, 1.0), .012, BRASS(), 10); lathe([(.10, 0), (.07, .09), (.05, .09)], glow("#ffe0a0", 3), (s * 1.08, .5, .97), 20)
    def fr(f, t):
        for i, (s, p, (b, h)) in enumerate(zip((-1, 1), S_, H_)):
            on = NOW["k"] % 2 == i; q = NOW["e"] if on else 1 - NOW["e"]; at = (s * .55, 1.02, 0); put(b, T(s * .80, .34, .775) @ R(0, 0, -s * .2), f)
            sd = "R" if i == 0 else "L"; xs = -1 if i == 0 else 1
            p.key(f, at=at, face=-s * .08, hip=(0, .05, -.26), **{"hand" + sd: ("h", xs * .150, -.030, -.020), "pole" + sd: (xs * 1.0, .2, -.6), "hand" + ("L" if i == 0 else "R"): ("c", *mix_((-xs * .22, -.36, 1.02), (-xs * .18, -.40, 1.30), q))}, **{"pole" + ("L" if i == 0 else "R"): (-xs, .3, -.5)}, bend=(.06 + .10 * q, 0, 0), headr=(.06 * NOW["J"] + .05, .05 * s, -s * .05), **mix(dict(HARD), dict(open=.65, worry=-.9, brow=(-.6, -.6), squint=.45, frown=.4), q))
            HM = p.headM; hp = HM @ Vector((xs * .118, -.045, -.030)); dr = (HM.to_3x3() @ Vector((0, -.25, 1))).normalized(); X_ = dr; Y_ = (HM.to_3x3() @ Vector((xs, .15, 0))).normalized(); Z_ = X_.cross(Y_).normalized(); Y_ = Z_.cross(X_); put(h, Matrix.Translation(hp) @ Matrix((X_, Y_, Z_)).transposed().to_4x4(), f)
        ride(c, f, (0, -2.95, 1.45), (0, -2.45, 1.42), (0, .9, 1.32), (0, .9, 1.34), 29, focus=(0, .9, 1.35), sh=1.0)
    return fr


# ================================================================================================ 2025
def tea(d, T0):
    """the glass hears it first"""
    c = camera(2.6); cube((0, 2.1, 1.7), (7, .1, 3.5), pbr(TEAL, .85, bump=(5, .3, .01), var=.08), 0); w_ = glow("#ff9a4a", 1.0); window(.0, 2.02, 1.72, 1.25, 1.35, 0, "#2a3c70", 1.0); cube((0, .35, .88), (2.2, .6, .06), wood("#8a5a30", .45, 5), .012); cube((0, .07, .43), (2.2, .03, .86), linen("#e8dcc0"), .01); plane((0, 1, 0), 8, 6, wood("#6a4428", .5, 6)); g = teaglass(); g2 = teaglass(); P, O_ = nika(("relax", "relax")), opa(("relax", "relax")); world("#1a2440", .8); light("AREA", (-1.4, -1.6, 2.5), (0, .8, 1.3), 75, "#ffe0b4", .8); light("AREA", (-2.2, 1.7, 2.4), (0, .9, 1.3), 120, "#3ac0c8", .8); light("AREA", (2.2, 1.7, 2.4), (0, .9, 1.3), 120, "#ffb060", .8); W_ = Flash((.0, 1.90, 1.9), (0, .0, 1.1), 520, "#ffa850", 1.1); dr = [ell_(.007, pbr("#b8501c", .08, coat=1.0)) for _ in range(9)]; D_ = motes(5, 60, ((-1, -.4, 1), (1, 1.8, 2.8))); fl = quad(0, 1.72, 1.2, 1.3, glow("#ffb060", 5), 1.985)
    def fr(f, t):
        J = NOW["J"]; W_.key(f); D_.key(f, env(t)); z = .07 * math.sin(PI * min(1, NOW["s"] / .22)) if NOW["s"] < .22 else 0; fl.location.z = 1.72 if NOW["s"] < .09 else -30; fl.keyframe_insert("location", frame=f)
        put(g, T(-.06, .22, .92 + z) @ R(.25 * J * math.sin(40 * NOW["s"]), .25 * J, 0), f); put(g2, T(.40, .30, .92 + z * .7) @ R(.2 * J, -.3 * J, 0), f)
        for i, o in enumerate(dr):
            s = NOW["s"]; a = i * .7; v = Vector((.5 * math.cos(a), .35 * math.sin(a), 1.2 + .2 * (i % 3))); p = Vector((-.06, .22, 1.02)) + v * s + Vector((0, 0, -4.9 * s * s)); put(o, Matrix.Translation(p if p.z > .92 else Vector((p.x, p.y, -9))), f)
        k = go(.4, 1); P.key(f, at=(-.40, 1.05, 0), face=.15, hip=(0, 0, -.20), handR=("c", -.22, -.24, 1.16), handL=("c", .12, -.28, 1.20), headr=(-.02, 0, go(.1, 1.0)), look=(go(0, .5), 0), **dict(SCARED, open=.35)); O_.key(f, at=(.42, 1.12, 0), face=-.15, hip=(0, 0, -.20), handL=("c", .2, -.25, 1.12), handR=("c", *go((-.16, -.30, 1.15), (-.44, -.14, 1.28))), headr=(.02, 0, go(-.1, .28)), look=(go(0, .3), 0), **mix(dict(SCARED), dict(PAIN), k))
        ride(c, f, (.12, -1.45, 1.38), (0, -1.08, 1.32), (0, .8, 1.27), (0, .8, 1.28), 29, focus=(0, .9, 1.35), sh=1.9)
    return fr


def shelter(d, T0):
    """every family has a corner"""
    c = camera(3.2); cw = pbr("#a8a69c", .85, bump=(3, .4, .02), var=.12); plane((0, 1, 0), 7, 7, pbr("#6a6a70", .7, bump=(3, .3, .02))); cube((0, 2.5, 1.5), (6, .2, 3.2), cw, 0); cube((0, .8, 2.75), (6, 4, .2), cw, 0)
    for s in (-1, 1):
        cube((s * 1.9, .8, 1.5), (.2, 4, 3.2), cw, 0)
    cube((1.15, 2.37, 1.1), (.85, .08, 2.0), pbr("#3a5a7a", .4, .5), .03); cyl((1.42, 2.30, 1.1), (1.42, 2.22, 1.1), .10, pbr("#d8dce2", .3, 1.0), 20); cube((0, 1.75, .40), (2.8, .42, .07), wood("#8a6a44", .6, 5), .01); o, bl = bulb((0, .9, 2.45), 62, L=.2); world("#2a3040", .7); light("AREA", (-1.2, -1.7, 2.2), (0, 1.2, 1.0), 70, "#ffe6c8", .9); light("AREA", (.1, -1.0, .9), (0, 1.3, .9), 22, "#ffdcb8", .7); light("AREA", (1.6, .2, 2.4), (0, 1.4, 1), 60, "#7aa0ff", .8); DS = [Puffs(7, "#c8c0b0", 3 + i) for i in range(2)]; D_ = motes(5, 90, ((-1.2, -.5, .3), (1.2, 2.0, 2.6)), s=.009)
    G = [adam(("relax", "relax")), girl(("relax", "relax"), "#f0b43a", "#dca884", "girlb"), mother(("relax", "relax")), one_of(3, ("relax", "relax"))]
    def fr(f, t):
        J = NOW["J"]; key_(bl, "energy", 62 * (1 - .8 * J), f); D_.key(f, env(t) * 1.2); k = go(0, 1)
        for i, q in enumerate(DS):
            q.key(f, hitat(i), (-.3 + .7 * i, 1.0, 2.5), reach=(.3, .2, -1.3), size=(.08, .35), life=1.6, span=.1, spread=(.5, .3, .02), a=.35)
        A0 = (-.50, 1.52, 0); G[0].key(f, at=A0, face=.18, **SIT, handL=("c", .46, -.16, 1.12), handR=("c", .10, -.34, 1.08), poleL=(1, .3, -.3), headr=(go(.0, -.14), .05, go(.25, -.05)), look=(0, go(0, .45)), **SCARED)
        G[1].key(f, at=(-.02, 1.42, 0), face=.05, hip=(0, .06, -.40), footR=(-.12, -.42, .2), footL=(.12, -.42, .2), handR=("h", -.135, -.03, -.01), handL=("h", .135, -.03, -.01), poleR=(-1, .2, -.5), poleL=(1, .2, -.5), bend=(.25, 0, 0), headr=(go(.25, .32), .12, 0), blink=go(.2, 1), **dict(PAIN))
        G[2].key(f, at=(.52, 1.58, 0), face=-.20, **SIT, handR=("c", -.34, -.24, 1.14), handL=("c", .05, -.32, 1.08), headr=(go(.10, -.12), -.05, go(-.2, .05)), look=(0, go(-.2, .45)), **PAIN); G[3].key(f, at=(1.02, 2.0, 0), face=-.35, **SIT, **LAP, headr=(go(.2, -.1), 0, 0), **TIRED)
        ride(c, f, (.1, -1.75, 1.35), (0, -1.35, 1.25), (0, 1.4, 1.05), (0, 1.4, 1.05), 28, focus=(0, 1.4, 1.1), sh=1.9)
    return fr


def broom(c="#c8a060"):
    return bundle([cyl((0, 0, 0), (0, 0, 1.22), .014, wood(c, .5, 6), 12), cube((0, 0, -.02), (.30, .07, .07), wood("#8a5a30", .5, 6), .01), cube((0, 0, -.11), (.30, .06, .13), pbr("#d8b04a", .95, bump=(90, .8, .006)), .01)], "broom")


def sweep(d, T0):
    """the same glass, the same broom"""
    c = camera(5); Split(win=("#ffd0a0", "#ffdcb8"), we=2.4); duo("#ffe6c8", "#ffe6c8", 95, 170, "#6a6070", .8); P, A_ = nika(("hold", "hold")), adam(("hold", "hold")); B_ = [broom(), broom("#a87a4a")]; r = np.random.default_rng(4); gm = pbr("#cfe8f0", .05, coat=1.0, metal=.2)
    sh = [(cube((0, 0, 0), (r.uniform(.03, .10), r.uniform(.03, .09), .006), gm, 0), s, r.uniform(-.45, .45), r.uniform(-.25, .35), r.uniform(0, 6)) for s in (-1, 1) for _ in range(34)]
    for s in (-1, 1):
        for k in range(5):
            o = cube((s * .78 + r.uniform(-.28, .28), 2.05, 1.9 + r.uniform(-.42, .42)), (.02, .01, r.uniform(.3, .6)), pbr("#1a2030", .6), 0); o.rotation_euler.y = r.uniform(-1.4, 1.4)
    def fr(f, t):
        k = NOW["e"] if NOW["k"] % 2 else 1 - NOW["e"]; x = .22 - .44 * k
        for s, p, b in ((-1, P, B_[0]), (1, A_, B_[1])):
            bx = s * .56 + s * x * .8; M = Matrix.Translation((bx, .18, .18)) @ R(-.38, -s * .0 + .22 * (bx - s * .56) / .2 * -1, 0); put(b, M, f); q = go(0, 0, 0, 1)
            p.key(f, at=(s * .55, .92, 0), face=0, **rod(M @ T(0, 0, .98), "R"), **rod(M @ T(0, 0, .66) @ R(0, 0, PI), "L"), poleR=(-1, .3, -.4), poleL=(1, .3, -.5), bend=(.16, .05 * s * (k - .5), .12 * (k - .5)), headr=(go(.28, .28, .24, .0), .05 * (k - .5), go(0, 0, 0, -s * .05)), look=(0, go(-.4, -.4, -.4, .1)), **mix(dict(TIRED), dict(SOFT, smile=.15), q))
        for o, s, a, b, w in sh:
            u = u_(); put(o, T(s * .56 + a * (1 - .10 * u) + s * .10 * x * (1 if b < .15 else 0), .06 + b * (1 - .1 * u), .012) @ R(0, 0, w + .25 * x), f)
        ride(c, f, (0, -3.1, 1.35), (0, -2.7, 1.28), (0, .6, .98), (0, .6, 1.02), 30, focus=(0, .8, 1.1), sh=.7)
    return fr


# ================================================================================================ 2026
def window_(d, T0):
    """Tehran, from her window"""
    c = camera(4); dusk_("#2a3668", "#060814", "#c85a3a", gz=1, gr=14); far_city(20, 46, 9, "#26305a", lit_=.7, z=-4.0, h=(3.0, 7.5), hills="#1a2442"); P, K = nika(("flat", "relax")), girl(("relax", "relax")); fr_ = pbr("#e8e0d0", .6)
    for x in (-1.28, 1.28):
        cube((x, 1.9, 1.6), (.14, .16, 3.6), fr_, .01)
    cube((0, 1.9, .78), (2.7, .22, .10), fr_, .01); cube((0, 1.95, .35), (4, .1, .8), pbr(TEAL, .8), 0); cube((-2.1, 1.95, 1.7), (1.6, .1, 3.6), pbr(TEAL, .8), 0); cube((2.1, 1.95, 1.7), (1.6, .1, 3.6), pbr(TEAL, .8), 0); cube((0, 1.9, 3.35), (4, .2, .14), fr_, .01); plane((0, 0, 0), 6, 4, wood("#7a5434", .5, 6))
    world("#1a2444", .8); light("AREA", (-1.8, -1.2, 2.4), (0, 1, 1.4), 120, "#a8c0ff", 1.0); light("AREA", (1.7, .2, 1.8), (0, 1.2, 1.4), 45, "#ffb070", .7); X_ = [Pop((-3.2, 19, 1.0), 1.0, "#ffb060", 4000), Pop((2.6, 18, .6), 1.2, "#ffa040", 5000), Pop((.2, 21, 1.4), .9, "#ffc070", 4000)]; W_ = Flash((0, 3.2, 2.2), (0, .8, 1.3), 520, "#ffa050", 1.6, 30); S_ = [Puffs(8, "#3a3040", 3 + i) for i in range(2)]
    def fr(f, t):
        W_.key(f); [x.key(f, hitat(b)) for x, b in zip(X_, (0, 1, .5))]; [s.key(f, .6 + NOW["t"] * .6, ((-3.2, 2.6)[i], 19, .8), reach=(.6, 0, 3.4), size=(.5, 1.5), life=5, spread=(.3, .2, .1), a=.55) for i, s in enumerate(S_)]
        k = go(0, 1); P.key(f, at=(-.25, 1.25, 0), face=PI + go(.1, 1.15), handR=("c", *go((-.16, -.36, 1.32), (-.26, -.16, 1.12))), handL=("c", *go((.26, -.10, 1.02), (.42, -.12, 1.05))), headr=(go(-.05, .0), 0, go(0, .75)), look=(go(0, .4), 0), **SCARED); K.key(f, at=(.34, 1.10, 0), face=PI - go(.2, 2.3), handR=("c", *go((-.26, -.18, 1.24), (-.12, -.20, 1.38))), handL=("c", *go((.26, -.18, 1.24), (.12, -.20, 1.38))), headr=(go(-.10, .0), 0, go(0, -.4)), **dict(SCARED, open=.4))
        ride(c, f, (.1, -1.75, 1.45), (0, -1.35, 1.42), (0, 2, 1.55), (0, 2, 1.56), 27, focus=(0, 1.3, 1.4), sh=1.8)
    return fr


def carry(d, T0):
    """the whole street, with whoever they could pick up"""
    c = camera(4.5); dusk_("#5a2a2a", "#0a0810", "#ff8a3a", gz=3, gr=12); blocks_("night", 4, 6.6, 3, 2.0, lit_=.35); D0 = dad(("relax", "relax"), "#3a8a6a", "dadt", "#d09870", "#1c120c"); K = girl(("relax", "relax")); G = [one_of(0, ("relax", "relax")), one_of(4, ("relax", "relax")), one_of(5, ("relax", "relax"))]; world("#3a2a38", .85); light("AREA", (-1.8, -1.8, 2.8), (0, 2, 1.3), 260, "#ffd8b0", 1.3); light("AREA", (2.6, 5, 3), (0, 2, 1.3), 520, "#ff7a30", 1.3); light("AREA", (-2.8, 5, 3), (0, 2, 1.3), 340, "#4a8aff", 1.3); W_ = Flash((0, 9, 5), (0, 2, 1.2), 2600, "#ffa850", 2); SM = Puffs(14, "#5a4440", 5); E_ = Embers((0, 3, .3), 50, 3.0, spread=2.2)
    def fr(f, t):
        g = T0 + env(t); u = u_(); y = 2.45 - .42 * u; W_.key(f); E_.key(f, g); SM.key(f, 1 + NOW["t"] * .7, (0, 12, .8), reach=(3, 1, 4), size=(1.0, 2.8), life=6, spread=(2.5, 1, .3), a=.5); at = (-.10, y, 0)
        D0.key(f, at=at, face=.02, **stride(1.5, 0, 1.2, arms=False), handR=("c", .12, -.34, .96), handL=("c", -.04, -.34, 1.20), poleR=(-1, .2, -.6), poleL=(1, .2, -.5), headr=(.02, .10, go(-.35, -.10)), **dict(SCARED, open=.45))
        KM = D0.Hc @ T(.25, -.20, .62) ; K.key(f, base=Matrix.Translation(KM.translation) @ R(0, 0, PI - .25 + .02), at=(0, 0, 0), hip=(0, 0, -.18), bend=(.15, 0, 0), footR=(-.24, -.26, .34), footL=(.24, -.26, .34), handR=("c", -.20, -.32, 1.40), handL=("c", .20, -.32, 1.40), headr=(.06, -.10, go(1.0, 1.15)), look=(.3, 0), **dict(SCARED))
        for i, p in enumerate(G):
            runner(p, f, g, ((-.95, .92, .55)[i], y + (1.1, .9, 2.4)[i], 0), (.05, -.05, 0)[i], 2.2, .84, .3 * i, arms="low", **dict(SCARED, open=.35))
        ride(c, f, (.2, -1.6, 1.25), (0, -1.4, 1.28), (0, 2, 1.38), (0, 1.6, 1.35), 27, focus=(0, y - .1, 1.35), sh=1.6)
    return fr


def phones(d, T0):
    """the news arrives in every hand at once. not every face says the same thing"""
    c = camera(3.6); dusk_("#1c2a50", "#05060f", "#3a5a90", gz=3); blocks_("night", 8, 7.4, 3, 5.0, lit_=.25); G = [one_of(i, ("hold", "relax")) for i in (2, 1, 3, 0, 4, 5)]; N0 = nika(("hold", "relax")); G = [N0] + G; PH = [Phone(e=.5, lum=3) for _ in G]; gl = [light("AREA", (0, 0, -9), (0, 0, 0), 0, "#cfe4ff", .2) for _ in G]; world("#141c34", .8); light("AREA", (-2.4, 5, 3.4), (0, 2, 1.4), 300, "#3a8ac8", 1.4); light("AREA", (2.4, 5, 3.4), (0, 2, 1.4), 300, "#c86a8a", 1.4); light("AREA", (0, -2, 3.0), (0, 2, 1.4), 110, "#b8ccff", 1.4); EX = [dict(SCARED, open=.1), PAIN, dict(NUMB), dict(WAKE), dict(PAIN, blink=.9), dict(smile=.15, press=.3, brow=(.3, .3), worry=.3), dict(SCARED)]
    def fr(f, t):
        n = (1, 3, 5, 7)[NOW["j"]]
        for i, p in enumerate(G):
            x, y = ((0, 1.25), (-.62, 1.85), (.62, 1.90), (-.98, 2.75), (.10, 2.75), (1.05, 2.85), (-.38, 3.6))[i]; on = i < n - 2 or (i < n and NOW["s"] > .01) or i == 0; k = 1.0 if on else 0.0; k2 = (1.0 if i < n - 2 else NOW["e"]) if on else 0.0; f0 = -.10 * x; at = (x, y, 0)
            h = read(p, at, f0, mix_((-.20, -.20, .98), (-.07, -.33, 1.26), k2), "R", -.5, PH[i], f); M = PH[i].e.matrix_world if False else None; w = h["handR"]; gl[i].location = Vector(w) + Vector((.05, -.10, .22)); look(gl[i], tuple(Vector((x, y - .05, 1.62 * p.s)))); gl[i].keyframe_insert("location", frame=f); gl[i].keyframe_insert("rotation_quaternion", frame=f); key_(gl[i], "energy", 2.6 * k2, f)
            up = go(0, 0, 0, 1) if i == 0 else 0; p.key(f, at=at, face=f0, **h, headr=(.18 * k2 * (1 - up) - .02 * up, 0, 0), look=(0, -.42 * k2 * (1 - up)), **mix(dict(sleepy=.1), dict(EX[i]), k2))
        ride(c, f, (.1, -1.15, 1.58), (0, -1.9, 1.75), (0, 2, 1.48), (0, 2, 1.45), 28, focus=(0, 1.2, 1.5), sh=.6)
    return fr


def father(d, T0):
    """her room"""
    c = camera(2.6); cube((0, 2.2, 1.7), (7, .1, 3.5), pbr("#d88a9a", .85, bump=(5, .3, .01), var=.06), 0); plane((0, 1, 0), 7, 6, wood("#8a6a4a", .5, 6)); window(-.72, 2.12, 1.85, .75, 1.05, 0, "#7a90c8", 1.5); cube((0, 1.45, .30), (2.0, .95, .30), wood("#f2ead8", .5, 5), .02); cube((0, 1.40, .46), (1.96, .95, .18), linen("#8ac0d8"), .05); cube((.70, 1.55, .60), (.46, .34, .14), linen("#fbf4e4"), .05); r = np.random.default_rng(2)
    for i, (x, z, cc) in enumerate(((.35, 1.95, "#f6c83a"), (.78, 1.75, "#58b0d8"), (.62, 2.22, "#e85a6a"))):
        cube((x, 2.13 - .006 * i, z), (.30, .008, .38), pbr("#fbf7ee", .8), .002, (0, (-.06, .05, .03)[i], 0)); q = ell_(1, pbr(cc, .8)); q.scale = (.085, .006, .085); q.location = (x, 2.122 - .006 * i, z + .04); cube((x, 2.122 - .006 * i, z - .11), (.18, .006, .04), pbr("#4a8a5a", .8), 0)
    P = dad(("relax", "relax"), "#4a5a78", "dadt", "#d09870", "#1c120c"); B_ = teddy(); world("#3a3a54", .8); light("AREA", (-1.6, 1.0, 2.5), (0, 1.0, 1.0), 110, "#b8ccff", .8); light("AREA", (1.2, -1.6, 2.1), (0, 1.0, 1.1), 48, "#ffd8b8", .9); light("AREA", (1.9, 1.6, 2.2), (0, 1, 1.1), 90, "#ff9a90", .7); D_ = motes(5, 50, ((-1, -.3, .5), (1, 1.8, 2.5)))
    def fr(f, t):
        D_.key(f, env(t) * .25); BM = T(0, .56, .90 + .03 * go(0, 1)) @ R(-.45, 0, go(.12, -.05)); put(B_, BM, f); P.key(f, at=(0, 1.02, 0), face=0, **dict(SIT, hip=(0, .06, -.28)), handR=BM @ Vector((-.115, .02, .0)), handL=BM @ Vector((.115, .02, .0)), poleR=(-1, .2, -.5), poleL=(1, .2, -.5), bend=(.16, 0, 0), headr=(go(.12, .20), go(.06, -.03), 0), look=(0, -.45), blink=go(0, 1), **dict(PAIN, frown=.75, worry=1.1))
        ride(c, f, (.18, -1.35, 1.35), (.02, -.92, 1.28), (0, .9, 1.17), (0, .9, 1.18), 31, focus=(0, .82, 1.25), sh=.5)
    return fr


def porch(d, T0):
    """she knows before they say it"""
    c = camera(3.2); wd = pbr("#e8e4da", .7, var=.05)
    for k in range(18):
        cube((0, 3.0, .10 + k * .20), (8, .05 + .02 * (k % 2), .19), wd, .008)
    plane((0, 1, 0), 9, 9, wood("#9aa4ac", .6, 7)); cube((0, 2.94, 1.20), (1.12, .10, 2.44), pbr("#3a2a2a", .8), .01); cube((0, 2.90, 1.22), (1.00, .05, 2.3), glow("#ffc27a", .9), 0); cube((-.66, 2.86, 1.25), (.12, .10, 2.6), pbr("#fbf8f0", .5), .01); cube((.66, 2.86, 1.25), (.12, .10, 2.6), pbr("#fbf8f0", .5), .01); cube((0, 2.86, 2.58), (1.5, .12, .16), pbr("#fbf8f0", .5), .01); pane(1.55, 2.92, 1.6, .75, 1.1, "#ffd090", 1.0); pane(-1.55, 2.92, 1.6, .75, 1.1, "#ffd090", 1.0)
    M_ = mama(("relax", "relax")); G = [dress(0, ("relax", "relax")), dress(1, ("relax", "relax"))]; world("#5a688a", .75); light("AREA", (-1.6, -1.2, 2.8), (0, 2.2, 1.4), 150, "#d8e4ff", 1.2); light("AREA", (0, 2.75, 1.6), (0, 0, 1.3), 46, "#ffc080", .9); light("AREA", (2.4, .6, 2.4), (0, 1.8, 1.3), 90, "#ffb070", 1.0); LT = cube((1.02, 2.86, 1.95), (.10, .10, .18), glow("#ffe0a0", 6), .02)
    def fr(f, t):
        for i, g in enumerate(G):
            s = (-1, 1)[i]; g.key(f, at=(s * .55, .72, 0), face=PI + s * .10, handR=("c", *((-.22, -.1, .92) if not (i == 0) else go((-.24, -.1, .95), (-.12, -.22, 1.10)))), handL=("c", .24, -.05, .92), headr=(go(0, .10), 0, 0), **NUMB)
        k = go(0, 1); M_.key(f, at=(0, 2.32 + .05 * k, 0), face=0, handR=("c", *go((-.25, -.03, .92), (-.035, -.20, 1.47))), handL=("c", *go((.25, -.03, .92), (.045, -.22, 1.43))), poleR=go((-.2, 1, -.2), (-1, .1, -.8)), poleL=go((.2, 1, -.2), (1, .1, -.8)), headr=(go(.0, .06), go(0, .08), go(.15, 0)), **mix(dict(WAKE), dict(PAIN, open=.35, worry=1.1, frown=.7), k))
        ride(c, f, (.0, -1.25, 1.55), (0, -.62, 1.55), (0, 2.2, 1.42), (0, 2.2, 1.46), 30, focus=(0, 2.2, 1.45), sh=.5)
    return fr


def pump(d, T0):
    """a number that used to be smaller"""
    c = camera(3.2); wall("#3a4a7a", "#0a1024", y=40, w=100, h=50, z=10, glow="#ff9a5a", gx=-3, gz=2, gr=11, mid=.36); plane((0, 6, 0), 40, 30, pbr("#4a4c56", .35, bump=(3, .2, .01), var=.1)); cube((0, 4.5, 3.9), (9, 6, .35), pbr("#f2f0ea", .5), .04); cube((0, 1.48, 3.9), (9, .06, .30), pbr("#e8503a", .4), .01)
    for x in (-1.5, 0, 1.5):
        cube((x, 3.4, 3.71), (.9, 2.6, .03), glow("#f4f8ff", 5), 0)
    for x in (-2.6, 2.6):
        cyl((x, 4.8, 0), (x, 4.8, 3.8), .13, pbr("#e8e6e0", .5), 20)
    K = [Car("#3a8ac8", lamps=6), Car("#e0b030", lamps=6), Car("#c84a3a", lamps=6)]
    for i, k in enumerate(K):
        for q in (1, 200):
            k.key(q, T((1.15, -1.9, 1.6)[i], (4.2, 6.5, 9.0)[i], 0) @ R(0, 0, (0, .1, 0)[i]))
    bd = pbr("#f2f0ea", .35, coat=.5); cube((-.62, 1.95, .95), (.74, .44, 1.9), bd, .05); cube((-.62, 1.72, 1.42), (.60, .03, .52), pbr("#10141c", .2, coat=.8), .01); cube((-.62, 1.72, .72), (.60, .03, .62), pbr("#e8503a", .45), .01)
    NN = ["3.09", "3.68", "4.42", "5.27"]; TT = [text(s, .29, glow("#ffb02a", 4), T(-.62, 1.695, 1.43), .004) for s in NN]; P = one_of(5, ("fist", "flat")); M_ = mama(("relax", "relax")); nz = bundle([cube((0, 0, 0), (.05, .20, .06), pbr("#1a1c22", .4), .012), cyl((0, -.09, 0), (0, -.24, -.05), .012, pbr("#d8dce2", .2, 1.0), 12), cube((0, .03, -.08), (.03, .05, .14), pbr("#1a1c22", .4), .01)], "nozzle")
    world("#3a4260", .8); light("AREA", (-1.0, -1.7, 2.9), (0, 1.8, 1.3), 170, "#e8f0ff", 1.3); light("AREA", (2.2, 3.5, 3.2), (0, 2, 1.3), 260, "#ff9a5a", 1.0); light("AREA", (0, 3.0, 3.6), (0, 2, 1), 260, "#eef4ff", 2.0)
    def fr(f, t):
        for i, o in enumerate(TT):
            on = NOW["j"] == i; z = 1 + .22 * NOW["J"]; o.scale = (z,) * 3 if on else (1e-3,) * 3; o.keyframe_insert("scale", frame=f)
        k = go(0, .4, .7, 1); P.key(f, at=(.30, 1.92, 0), face=go(.30, .30, .30, .05), handR=("c", -.30, -.28, 1.10), handL=("c", *go((.30, -.05, .95), (.30, -.05, .95), (.20, -.10, 1.62), (.34, -.34, 1.20))), poleL=(1, .2, -.4), headr=(.05, 0, go(-.85, -.85, -.80, 0)), look=(go(-.35, -.35, -.3, 0), 0), **mix(dict(sleepy=.2), dict(wide=.8, brow=(.9, .9), open=.35, worry=.5, frown=.3), k))
        h = P.hw["R"].translation; put(nz, T(h.x - .01, h.y - .04, h.z + .02) @ R(0, 0, -.35), f); M_.key(f, at=(1.05, 2.85, 0), face=-.15, handL=("c", .30, -.1, .95), handR=("c", *go((-.28, -.1, .95), (-.28, -.1, .95), (-.05, -.16, 1.38), (-.05, -.16, 1.38))), headr=(0, 0, go(.0, -.5, -.5, -.3)), **WAKE)
        ride(c, f, (.10, -1.55, 1.50), (-.06, -1.15, 1.48), (-.05, 1.9, 1.40), (-.05, 1.9, 1.42), 28, focus=(0, 1.8, 1.4), sh=.8)
    return fr


def deal(d, T0):
    """a signature dries slower than this"""
    c = camera(3.2); plane((0, 2, 0), 10, 10, pbr("#6a2a30", .9, bump=(40, .4, .005))); cube((0, 3.6, 1.9), (10, .1, 4), pbr("#c8a878", .7, bump=(4, .2, .01), var=.06), 0); window(-1.0, 3.5, 2.0, .9, 1.9, 0, "#ffe8c0", 1.6); window(1.0, 3.5, 2.0, .9, 1.9, 0, "#ffe8c0", 1.6); cube((0, .62, .82), (2.1, .72, .08), wood("#6a3a1c", .25, 5), .02); S_ = [suit(0, ("hold", "flat")), suit(1, ("hold", "flat"))]; r = np.random.default_rng(5); pm = pbr("#f8f4e8", .8); L_ = [(cube((0, 0, 0), (.15, .21, .003), pm, 0), (-1 if i % 2 else 1) * .30 + r.uniform(-.03, .03), r.uniform(-1, 1, 3), r.uniform(0, 6, 3)) for i in range(14)]; pn = [cyl((0, 0, -.07), (0, 0, .07), .006, pbr("#1a1a20", .2, .6), 10) for _ in range(2)]
    K_ = lights("#ffe8c8", 200, "#ffc080", 260, "#8ab8ff", 220, "#5a5058", .8, 1.2, 1.3); W_ = Flash((0, 3.3, 2.3), (0, .6, 1.2), 1100, "#ffa040", 2)
    def fr(f, t):
        a = hitat(2); W_.key(f, 1.0 if NOW["j"] >= 2 else 0.0); k = go(0, 1, 0, 0); s = go(0, 0, 1, 1)
        for i, p in enumerate(S_):
            sd = (-1, 1)[i]; at = (sd * .37, 1.16, 0); pw = Vector((sd * .30 - .03, .56 + .03 * math.sin(18 * t), .96)); sh_ = Vector((0 - sd * -.045, .80, 1.12 + .03 * NOW["J"])); inner = "L" if i == 0 else "R"; outer = "R" if i == 0 else "L"
            if i == 0:
                hL, hR = ("c", .26, -.34, 1.04), pw.lerp(Vector((-.62, .80, 1.05 + .30 * s)), max(k, s))
                hL = Vector((-.20, .62, .93)).lerp(Vector((-.035, .80, 1.14)), k).lerp(Vector((-.14, .80, 1.20)), s)
            else:
                hR = pw.lerp(Vector((.035, .78, 1.14)), k).lerp(Vector((.14, .80, 1.20)), s); hL = Vector((.62, .66, .95)).lerp(Vector((.62, .80, 1.35)), s)
            p.key(f, at=at, face=-sd * (.05 + .30 * k), hip=(0, 0, -.12), handR=hR, handL=hL, poleR=(-1, .3, -.4), poleL=(1, .3, -.4), bend=(go(.25, .05, -.05, .02), 0, 0), headr=(go(.25, -.02, -.06, .0), 0, go(0, -sd * .45, 0, -sd * .30)), look=(0, go(-.4, 0, 0, 0)), **mix(mix(dict(press=.3, sleepy=.2), dict(smile=.45, squint=.2), k), mix(dict(wide=1.0, brow=(.8, .8), open=.4), dict(HARD), go(0, 0, 0, 1)), s))
            q = pw if s < .05 and k < .5 else Vector((sd * .5, .5, -9)); put(pn[i], Matrix.Translation(q + Vector((0, 0, .02))) @ R(-.5, .3, 0), f)
        for i, (o, x, v, w) in enumerate(L_):
            if a < 0:
                put(o, T(x, .48 + .004 * i, .865 + .0035 * (i // 2)) @ R(0, 0, .05 * v[2]), f)
            else:
                b = a; z = .87 + (1.5 + .7 * v[2]) * b - 1.6 * b * b; put(o, T(x + 1.25 * v[0] * b, .48 - (.16 + .14 * v[1]) * b, max(.02, z)) @ R(w[0] * b * 1.6, w[1] * b * 1.3, w[2] * b), f)
        ride(c, f, (.15, -1.75, 1.60), (0, -1.38, 1.50), (0, 1.1, 1.28), (0, 1.1, 1.34), 28, focus=(0, 1.1, 1.3), sh=1.3)
    return fr


# ================================================================================================ 2027
def launch(d, T0):
    """he was counting his goats"""
    c = camera(7); wall("#2a3a70", "#04060f", y=70, w=160, h=80, z=18, glow="#ff8a4a", gx=3, gz=2, gr=13, mid=.34); plane((0, 25, 0), 120, 90, pbr("#3a3640", .95, bump=(2, .8, .08), var=.25)); P = opa(("hold", "relax")); K = boy_g(("relax", "relax")) if False else girl(("fist", "relax"), "#c86a3a"); stf = cyl((0, 0, -.9), (0, 0, .6), .018, wood("#6a4426", .6, 5), 12); far_hill = [ell_(1, pbr("#1a2038", 1.0, spec=0)) for _ in range(5)]
    for i, o in enumerate(far_hill):
        o.scale = (14 + 3 * i, 6, 3.0 + .9 * (i % 3)); o.location = (-24 + 12 * i, 48, 0)
    A_ = [Arc([Vector((x0 + sx * (u / 26) ** 2 * 5, 34, .3 + 19 * (u / 26) ** 1.25)) for u in range(27)], .15, "#ffd090", 11, .6, 2.6) for x0, sx in ((-4.5, -.4), (.8, -.5), (5.2, -.7))]; S_ = [Puffs(12, "#8a7a80", 4 + i) for i in range(3)]; L_ = [light("POINT", (x, 33, 1.5), (0, 0, 0), 0, "#ffa050", 1.0) for x in (-4.5, .8, 5.2)]
    world("#1c2644", .8); light("AREA", (-2.0, -1.8, 2.8), (0, 2, 1.3), 260, "#a8c0ff", 1.2); light("AREA", (1.8, .6, 1.6), (0, 2.3, 1.3), 60, "#ffb070", .8); W_ = Flash((1.5, 6.5, 3.4), (0, 2.2, 1.3), 1700, "#ffa050", 2, 160)
    def fr(f, t):
        W_.key(f); g = NOW["t"]
        for i, a in enumerate(A_):
            h = g - (.0, .53, .27)[i] + .25; a.key(f, max(0, h) ** 1.5 * .95); S_[i].key(f, h if h > 0 else -1, ((-4.5, .8, 5.2)[i], 34, .4), reach=(3.2, .6, 1.0), size=(.6, 2.0), life=3.0, span=.3, spread=(.6, .3, .2), a=.6); key_(L_[i], "energy", 9000 * math.exp(-max(0, h) / .5) if h > 0 else 0, f)
        at = (-.34, 2.5, 0); SM_ = T(-.74, 2.72, .95); put(stf, T(0, 0, -9), f); P.key(f, at=at, face=PI - .35, **rod(SM_ @ T(0, 0, .15), "L") if False else {}, handR=("c", -.30, -.14, .98), handL=("c", .16, -.24, 1.16), headr=(go(-.10, -.30), 0, go(-.1, -.55)), **PAIN); K.key(f, at=(.28, 2.25, 0), face=PI + go(.1, 2.5), handL=("c", -.02, -.26, 1.22) if False else ("c", *go((.24, -.15, 1.05), (.10, -.22, 1.36))), headr=(go(-.2, .0), 0, go(0, .2)), look=(go(0, .4), 0), **SCARED)
        ride(c, f, (.1, -1.7, .95), (0, -1.35, 1.0), (.1, 6, 2.2), (.1, 6, 2.45), 25, focus=(0, 2.4, 1.3), sh=1.6)
    return fr


def lookup(d, T0):
    """the same lights, from the other end"""
    c = camera(4.5); dusk_("#22305e", "#04060f", "#5a5a9a", gz=6); blocks_("night", 2, 6.4, 3, 2.2, tint=("#e8e2d4", "#d8d0c0", "#e0dcd0", "#cfc8b8"), lit_=.16); G = [one_of(5, ("relax", "point")), mother(("relax", "relax")), girl(("fist", "relax"), "#f0b43a", "#dca884", "girlb"), one_of(0, ("relax", "relax"))]; world("#1c2848", .85); light("AREA", (-1.8, -1.6, 2.8), (0, 2, 1.4), 180, "#bcd0ff", 1.2); light("AREA", (.4, -1.0, 1.2), (0, 2.2, 1.0), 60, "#ffd8b8", .9); light("AREA", (2.4, 5, 3.5), (0, 2, 1.4), 360, "#ff9a5a", 1.2)
    A_ = [Arc(parab((7 - 1.9 * i, 36, 21 + i), (-5 + 1.5 * i, 26, 9 + .5 * i), 1.0), .10, "#ffb060", 9, .5) for i in range(4)]; X_ = [Pop((-1.8, 26, 13.5), .8), Pop((1.9, 26, 15.5), .9), Pop((.3, 26, 11.8), .7)]; W_ = Flash((0, 6, 8), (0, 2.4, 1.4), 2400, "#ffd090", 2)
    def fr(f, t):
        W_.key(f); [a.key(f, .22 + NOW["t"] * .55 - .05 * i) for i, a in enumerate(A_)]; [x.key(f, hitat(b)) for x, b in zip(X_, (0, 1, .5))]
        for i, p in enumerate(G):
            x, y = ((-.62, 2.5), (.50, 2.9), (.02, 2.2), (-.05, 4.3))[i]; p.key(f, at=(x, y, 0), face=PI + ((-.5, .55, .2, 0)[i]) * go(.6, 1) + (go(0, 2.7) if i == 2 else 0), handL=("c", *(go((.3, -.1, .95), (.22, -.48, 1.58)) if i == 0 else (.28, -.14, 1.05))), handR=("c", *(go((-.28, -.14, 1.0), (-.12, -.20, 1.36)) if i == 2 else (-.28, -.14, 1.0))), headr=(go(-.42, .0) if i == 2 else -.42, 0, 0), **dict(SCARED, open=.4))
        ride(c, f, (.1, -1.45, .85), (0, -1.1, .9), (0, 4, 2.3), (0, 4, 2.55), 24, focus=(0, 2.25, 1.3), sh=1.5)
    return fr


# ================================================================================================ the same night
def counting(who, c_, rim, s):
    """one. two"""
    c = camera(2.0); st = pbr("#b8b0a4", .6); cube((0, 1.9, 1.7), (6, .1, 3.5), pbr(c_, .85, bump=(5, .3, .01), var=.08), 0); cube((0, 1.0, .22), (3, .6, .44), st, .015); cube((0, 1.5, .44), (3, .6, .88), st, .015); P = who(("relax", "relax")); o, bl = bulb((s * .35, .9, 2.15), 24, L=1.0); world("#121a30", .75); light("AREA", (s * 1.5, 1.3, 1.9), (0, .8, 1.1), 90, rim, .7); light("AREA", (-s * 1.1, -1.3, 1.8), (0, .7, 1.1), 62, "#ffdcc0", .8); D_ = motes(5, 70, ((-.9, -.3, .4), (.9, 1.5, 2.3)), s=.007); DS = Puffs(7, "#c8c0b0", 4)
    def fr(f, t):
        J = NOW["J"]; key_(bl, "energy", 24 * (1 - .85 * J), f); D_.key(f, env(t) * .7); DS.key(f, hitat(0), (0, .8, 2.3), reach=(.2, .1, -1.0), size=(.06, .28), life=1.6, span=.1, spread=(.4, .2, .02), a=.3); k = go(0, 1)
        P.key(f, at=(0, .82, 0), face=0, **dict(SIT, hip=(0, .12, -.44)), **HUG, bend=(.16, 0, 0), headr=(go(-.14, .18), .05 * s, go(s * .15, 0)), look=(0, go(.5, -.2)), blink=go(0, 1), **mix(dict(SCARED, open=.05), dict(PAIN, press=.4), k))
        ride(c, f, (.10 * s, -1.05, 1.18), (0, -.72, 1.18), (0, .7, 1.12), (0, .7, 1.13), 32, focus=(0, .62, 1.15), sh=.8)
    return fr


def count_f(d, T0):
    return counting(nika, TEAL, "#3ac0c8", 1)


def count_m(d, T0):
    return counting(adam, PLUM, "#a87aff", -1)


def texts(d, T0):
    """two alphabets, one sentence"""
    c = camera(2.6); Split(); duo("#bfe6ff", "#ffd6b0", 34, 110); P, A_ = nika(("hold", "hold")), adam(("hold", "hold")); PH = [Phone([f"chat_{k}{n}.png" for n in range(4)], 2.3, 1.5, lum=0) for k in "fm"]; D_ = motes(5, 40, ((-1.0, -.6, .6), (1.0, 1.4, 2.4)))
    def fr(f, t):
        D_.key(f, env(t) * .25); j, k = NOW["j"], go(0, 1, 1, 1)
        for i, (s, p, ph) in enumerate(((-1, P, PH[0]), (1, A_, PH[1]))):
            n = (1, 1, 2, 3)[j] if NOW["s"] > -1 else 0; sd = "R" if i == 0 else "L"; at = (s * .33, .58, 1.60 - 1.62 * p.s); M = T(s * .255, .12, 1.15 + .012 * NOW["J"]) @ R(-.10, 0, s * .06); ph.key(f, M, n); e = go(0, 0, 0, 1)
            p.key(f, at=at, face=-s * .05, handR=M @ Vector((-.100, -.012, -.11)), handL=M @ Vector((.100, -.012, -.11)), poleR=(-1, .3, -.6), poleL=(1, .3, -.6), headr=(go(.10, .06, .12, .0), -s * .05, go(-s * .1, 0, s * .1, 0)), look=(0, go(-.3, -.1, -.4, 0)), blink=go(0, 0, 1, 0), **mix(dict(PAIN, frown=.2), dict(SOFT, worry=.7, smile=.5), e))
        ride(c, f, (0, -1.78, 1.40), (0, -1.42, 1.36), (0, .3, 1.38), (0, .3, 1.34), 31, focus=(0, .18, 1.3), sh=.4)
    return fr


def wall_(d, T0):
    """they lean on the same thing"""
    c = camera(4); Split(); duo("#bfe6ff", "#ffd6b0", 48, 130); P, A_ = pair(); L_ = [bulb((s * .62, .5, 2.45), 20, L=1.2) for s in (-1, 1)]; D_ = motes(5, 60, ((-1.2, -.6, .3), (1.2, 1.6, 2.6)))
    for s in (-1, 1):
        cube((s * .78, .95, .19), (1.34, .62, .38), pbr("#b8b0a4", .6), .015)
    def fr(f, t):
        D_.key(f, env(t) * .25); k = go(0, 1, 1, 1)
        for s, p in ((-1, P), (1, A_)):
            p.key(f, at=(s * .36, .78, 0), face=-s * .12, **dict(SIT, hip=(0, .12, -.50)), **LAP, bend=(.06, -s * .05 * -1, 0), headr=(go(.10, .0, -.04, .0), s * -.16 * k, go(0, -s * .10, -s * .25, -s * .06)), look=(go(0, 0, -s * .35, 0), go(-.3, 0, .1, 0)), blink=go(0, 0, 0, 0), **mix(dict(TIRED), dict(PAIN, frown=.35), go(0, .5, 1, .7)))
        for _, l in L_:
            key_(l, "energy", 20 * (1 - .3 * NOW["J"]), f)
        ride(c, f, (0, -2.35, 1.15), (0, -1.85, 1.16), (0, .6, 1.02), (0, .6, 1.08), 30, focus=(0, .6, 1.1), sh=.35)
    return fr


def dawn_(d, T0):
    """the same sun"""
    c = camera(5); wall("#ff9a5c", "#3f66c8", y=50, w=120, h=60, z=12, glow="#fff4cc", gx=0, gz=2.2, gr=11, mid=.34); far_city(26, 50, 12, "#7a6a90", "#ffd8a0", z=-5.5, h=(3.0, 7.5), lit_=.2, hills="#9a8ab0"); sn = ell_(1.5, glow("#fff2c8", 5)); sn.location = (0, 44, 2.5); P, A_ = nika(("relax", "relax")), adam(("relax", "relax")); world("#c8a8b8", .75); light("SUN", (0, 9, 2.4), (0, 0, .6), 3.0, "#ffc890", .05); light("AREA", (0, -2.6, 2.4), (0, .8, 1.3), 120, "#ffe0d0", 2.0); light("AREA", (2.4, 2.6, 2.2), (.5, .8, 1.3), 160, "#ffb070", .9); light("AREA", (-2.4, 2.6, 2.2), (-.5, .8, 1.3), 160, "#ffb070", .9)
    for s, cc, rr in ((-1, TEAL, "#d8b25a"), (1, PLUM, "#e8e2d4")):
        cube((s * .99, .9, .0), (1.75, 1.9, .14), pbr(SAND, .85, bump=(5, .3, .02)), .02); cube((s * 1.75, .9, 1.8), (.5, 2.0, 3.8), pbr(cc, .85, bump=(5, .3, .01), var=.06), .02); m = pbr(rr, .4, .5); cyl((s * .13, -.02, 1.0), (s * 1.6, -.02, 1.0), .024, m, 12); cyl((s * .13, -.02, 1.0), (s * .13, 1.8, 1.0), .024, m, 12)
        for k in range(8):
            cyl((s * (.13 + .18 * k), -.02, .05), (s * (.13 + .18 * k), -.02, 1.0), .010, m, 8)
    def fr(f, t):
        for s, p in ((-1, P), (1, A_)):
            p.key(f, at=(s * .47, .42, .07), face=-s * .12, handR=Vector((s * .47 - .20, .02, 1.09)), handL=Vector((s * .47 + .20, .02, 1.09)), poleR=(-1, .5, -.4), poleL=(1, .5, -.4), bend=(.05, 0, 0), headr=(go(.16, -.10, -.02, -.03), 0, go(0, -s * .10, -s * .30, 0)), look=(0, go(-.2, .2, 0, 0)), blink=go(0, 1, 0, 0), **mix(dict(TIRED), dict(SOFT, sleepy=.25, smile=.30), go(0, .5, .8, 1)))
        ride(c, f, (0, -2.15, 1.42), (0, -2.60, 1.52), (0, .6, 1.42), (0, .6, 1.46), 29, focus=(0, .4, 1.5), sh=.3)
    return fr


def _zoomed(fn, z):
    def g(d, T0):
        _Z[0] = z; return fn(d, T0)
    return g


for _n, _z in ZOOM.items():
    globals()[_n] = _zoomed(globals()[_n], _z)
