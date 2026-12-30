"""34 shots. Something lands on every beat."""
from people import *

SOFT = dict(worry=.8, brow=(.4, .4), wide=.2)
BORED = dict(sleepy=.35, press=.2, brow=(-.05, .1))
WHITE = "#f4f2ea"


def cof(P, f, at, face=0.0, p=(-.15, -.33, 1.18), tilt=0.0, held=True, **k):
    """the man, cup in his right hand"""
    P.key(f, **{**dict(at=at, face=face), **(hold_(at, face, p, "R", tilt) if held else {}), **k}); sip(P, f)


def stride(g, sp=1.1, ph=0.0, amp=1.0, cad=2 * BEAT):
    w = walk(g, sp, cad, ph, amp); return dict(hip=w["hip"], hipr=w["hipr"], bend=(.02, 0, w["bend"][2]), footR=w["footR"], footL=w["footL"], fpR=w["fpR"], fpL=w["fpL"], handL=("c", .31, -.03 + .16 * w["swing"], .90))


def flop(P, f, b, at, v, turn, i=0, alive=None, face=0.0, cup=True, **k):
    """he goes flying, the coffee goes with him"""
    a = fling(P, f, b, at, v, turn, face, alive, i=i, **k)
    if cup:
        sip(P, f)
    return a


def u_():
    return NOW["j"] + NOW["e"]


def brake(car, f, M, on_=True, run=0.0, sm=None, b=0):
    car.key(f, M, run)
    if sm:
        sm.key(f, hitat(b), M.translation + Vector((0, 0, .2)), reach=(1.6, .8, .7), size=(.35, .9), life=1.1, span=.08, spread=(.9, .6, .1), a=.4)


# ================================================================================================ every single day
def stroll(d, T0):
    c = camera(5); avenue("day", 1, sig="green"); P = man(); T_ = Truck_(); G = [passer(0), passer(2)]

    def fr(f, t):
        x = go(-.95, -.35) + .10 * NOW["p"]; at = (x, .75, 0); w = stride(u_() * BEAT, 1.2)
        cof(P, f, at, .55, (-.13, -.30, go(1.20, 1.34)), go(0, -.25), **{**w, "headr": (go(.05, -.06), 0, 0)}, **mix(BORED, dict(smile=.35, press=.2, blink=1.0), go(0, 1)))
        T_.key(f, T(-.35, go(17, 10.5) - 2 * NOW["p"], 0), 3 * u_())
        for i, q in enumerate(G):
            q.key(f, at=((-3.0, 2.9)[i], (3.2, 4.2)[i] - .4 * u_(), .13), face=(.2, -.2)[i], **stride(u_() * BEAT, 1.0, .3 * i), **BORED)
        ride(c, f, (.15, -2.35, 1.25), (0, -2.0, 1.40), (-.25, 1, 1.50), (-.12, 1, 1.52), 28, focus=(x, .7, 1.5), sh=.8)
    return fr


def bump(d, T0):
    c = camera(6); avenue("day", 1, sig="green"); P = man(); T_ = Truck_(); C = Car("#b8ff2a", "#17181d"); S1 = Puffs(12, "#d8d2c8", 3); B_ = Bits(10, 3)

    def fr(f, t):
        y = 4.3 - 1.4 * (NOW["j"] + NOW["p"]) * .5 if NOW["j"] else 4.4 - .7 * NOW["p"]
        T_.key(f, T(-.2, y, 0), 3 * u_())
        flop(P, f, 0, (-.1, 1.1, 0), (.35, -1.15, 3.9), (-2.2, .5, 1.2), 1, dict(SHOCK), .3)
        q = go(0, 1); C.key(f, T(2.1 - .5 * q, go(9.5, 5.2), 0) @ R(0, 0, .75 * q), 3 * u_(), .4); S1.key(f, hitat(1), (1.9, 5.6, .2), reach=(2.4, 1.4, .8), size=(.4, 1.0), life=1.1, span=.06, spread=(.8, .6, .1), a=.45); B_.key(f, 0, (-.1, 1.5, 1.2), (0, -2, 2))
        ride(c, f, (.1, -3.0, .75), (0, -2.7, .70), (0, 1.5, 1.75), (0, 1.5, 1.95), 25, focus=(0, .6, 1.8), sh=1.5)
    return fr


def crowd(d, T0):
    """everyone does the same thing, on the same beat, for ever"""
    c = camera(5); avenue("day", 3, coffee=False, sig="green"); P = man(); G = [(passer(i), x, y) for i, x, y in ((0, -.95, 3.0), (1, .95, 2.7), (2, -1.65, 4.4), (3, 1.7, 4.2), (4, .15, 4.0), (5, -.6, 5.6), (7, .9, 5.8))]; R_ = Ring(); Q = player(); B_ = cart(); put(B_, T(2.55, 2.2, .1) @ R(0, 0, -.5))

    def fr(f, t):
        u = u_(); turn = go(0, .45, -.45, 0)
        for i, (q, x, y) in enumerate(G):
            q.key(f, at=(x, y - .50 * u, 0), **{**stride(u * BEAT, 1.2), "headr": (0, 0, turn)}, **BORED)
        cof(P, f, (.0, 2.35 - .50 * u, 0), 0, (-.15, -.32, 1.18 + .14 * go(0, 0, 1, 0)), -.2 * go(0, 0, 1, 0), **{**stride(u * BEAT, 1.2), "headr": (0, 0, turn)}, **BORED)
        y = go(12, 9.5, 8, 7.4); Q.key(f, at=(-2.35, y, 0), face=.2, **stride(u * BEAT, 1.8, 0, 1.2)); R_.key(f, (-2.35, y, 0))
        ride(c, f, (.3, -2.4, 1.05), (-.05, -2.05, 1.42), (0, 1.5, 1.45), (0, 1, 1.50), 27, focus=(0, 1.2, 1.5))
    return fr


def name(d, T0):
    """the label the game gives him"""
    c = camera(2.6); front("day", word=" "); P = man(); m = glow("#fff4d0", 2.0); L = [text(s, .150 if i else .105, m if i else glow("#58e0ff", 2.0), T(0, -1.3, 0), .008) for i, s in enumerate(("BACKGROUND No. 4471", "MAN WITH COFFEE"))]; pl = cube((0, 0, 0), (1.30, .012, .37), pbr("#101a3a", .6), .02); br = [cube((0, 0, 0), (.42, .012, .016), glow("#58e0ff", 2.0), 0) for _ in range(2)] + [cube((0, 0, 0), (.016, .012, .16), glow("#58e0ff", 2.0), 0) for _ in range(4)]

    def fr(f, t):
        at = (0, -1.2, 0); s = go(0, 0, 1, 0)
        cof(P, f, at, 0, mix_((-.15, -.32, 1.20), (-.05, -.27, 1.475), s), -.55 * s, headr=(go(0, .05, -.10, 0), go(0, .10, 0, -.10), go(0, .25, 0, 0)), **mix(BORED, dict(blink=1.0, press=.2), s), handL=("c", .31, -.03, .90))
        k = go(0, 1, 1, 1) * (1 + .10 * NOW["J"]) if NOW["j"] else 0
        for o, z in zip(L, (2.10, 1.955)):
            put(o, T(0, -1.40, z) @ R(PI / 2, 0, 0) @ Matrix.Scale(max(1e-4, k), 4), f); o.keyframe_insert("scale", frame=f)
        put(pl, T(0, -1.375, 2.035) @ Matrix.Scale(max(1e-4, k), 4), f); pl.keyframe_insert("scale", frame=f)
        for i, o in enumerate(br):
            x, z = ((0, 2.235), (0, 1.835), (-.67, 2.14), (.67, 2.14), (-.67, 1.93), (.67, 1.93))[i]; put(o, T(x * (2 - k), -1.40, z) @ Matrix.Scale(max(1e-4, k), 4), f); o.keyframe_insert("scale", frame=f)
        ride(c, f, (.1, -3.7, 1.86), (0, -3.25, 1.92), (0, -1.2, 1.76), (0, -1.2, 1.83), 34, focus=(0, -1.32, 1.65), sh=.7)
    return fr


# ================================================================================================ four ways to go
def car(d, T0):
    c = camera(6); avenue("day", 5, coffee=False); P = man(); K = Car("#f2992e"); C = Car("#b8ff2a", "#17181d"); S1 = Puffs(12, "#d8d2c8", 3); B_ = Bits(12, 3)

    def fr(f, t):
        K.key(f, T(-.1, (4.6 if NOW["j"] == 0 else 2.6) - 1.7 * NOW["p"], 0) @ R(-.06 * NOW["J"], 0, .05), 3 * u_())
        flop(P, f, 0, (0, 1.2, 0), (.15, .10, 4.6), (-5.2, .4, .4), 1, dict(SHOCK), .2, lie=.9)
        B_.key(f, 0, (0, 1.4, .9), (0, -2, 2)); C.key(f, T(2.0, go(13, 8.5), 0) @ R(0, 0, .6 * go(0, 1)), 3 * u_()); S1.key(f, hitat(1), (2.1, 8.8, .2), reach=(2.4, 1.4, .8), size=(.4, 1.0), life=1.1, span=.06, spread=(.8, .6, .1), a=.45)
        ride(c, f, (.9, -3.1, .8), (.6, -2.8, .7), (0, 1.5, 1.7), (0, 1.5, 2.0), 25, focus=(0, .9, 1.8), sh=1.5)
    return fr


def bus(d, T0):
    c = camera(6); avenue("day", 2, sig="green"); P = man(); K = Bus("#e8432e"); C = Car("#b8ff2a", "#17181d")

    def fr(f, t):
        s = go(0, 1); y = 5.4 - 2.6 * (.5 * NOW["j"] + .5 * NOW["p"]); K.key(f, T(0, y + 4.0 - 4.0 + 1.6, 0) @ R(-.03 * NOW["J"], 0, 0), 3 * u_())
        yy = y + 1.6 - 4.18
        P.key(f, at=(0, yy, .55), face=0, handR=("c", -.62, .10, 1.52), handL=("c", .62, .10, 1.42), poleR=(-.4, .8, -.5), poleL=(.4, .8, -.5), footR=(-.36, .05, .30), footL=(.34, .05, .24), headr=(0, go(.10, -.16), 0), **SHOCK); sip(P, f)
        C.key(f, T(2.4, go(15, 10), 0) @ R(0, 0, -.6 * s), 3 * u_())
        ride(c, f, (.35, -3.4, 1.0), (.1, -3.2, 1.1), (0, 1.5, 1.75), (0, 1, 1.80), 26, focus=(0, yy, 1.7), sh=1.5)
    return fr


def piano1(d, T0):
    c = camera(5); front("day", 2); P = man(); K = piano(); S1 = Puffs(12, "#d8d2c8", 3); Q = Chunks(20, pbr("#16131a", .2, coat=1.0), (.05, .22), 4); keys = Chunks(16, pbr("#f6f2e8", .3), (.03, .10), 7); C = Car("#b8ff2a", "#17181d")

    def fr(f, t):
        fall = hitat(1) >= 0; z = 5.0 - 3.2 * NOW["p"] ** 1.5 if not fall else .32
        put(K, T(0, -1.75, z) @ R(.12 if fall else .1, .10 if fall else .25, .15), f); Q.key(f, at_(1), (0, -1.8, .8), (0, -1, 2.6), spread=.6, vs=2.2); keys.key(f, at_(1), (0, -1.9, .9), (0, -1.4, 3), spread=.5, vs=2.2); S1.key(f, hitat(1), (0, -1.9, .15), reach=(3, 1, .8), size=(.4, 1.0), life=1.2, span=.05, spread=(.8, .3, .1), a=.45)
        if not fall:
            cof(P, f, (0, -1.7, 0), 0, (-.15, -.32, 1.20), 0, headr=(-.45, 0, .1), **SHOCK, handL=("c", .31, -.03, .90))
        else:  # one arm out of the keys, still holding it
            P.key(f, at=(-.15, -1.30, -.05), face=0, handR=("c", -.22, -.10, 2.04 + .03 * NOW["J"]), poleR=(-1, .2, 0), headr=(.2, .3, 0), blink=1.0); sip(P, f)
        C.key(f, T(go(-9, -3.1), -3.0, 0) @ R(0, 0, PI / 2 + .1), 3 * u_())
        ride(c, f, (.2, -5.4, 1.1), (0, -5.0, 1.15), (0, -1.5, 1.9), (0, -1.5, 1.45), 28, focus=(0, -1.7, 1.3), sh=1.7)
    return fr


def swoop(d, T0):
    c = camera(7); avenue("day", 4, coffee=False); P = man(); K, pr = aeroplane(); C = Car("#b8ff2a", "#17181d"); X_ = Blast((0, 3.2, .6), 1.8, 14, 5, e=900); S1 = Puffs(10, "#5a5460", 3)

    def fr(f, t):
        hit_ = hitat(1) >= 0; q = NOW["p"] if not hit_ else 1
        put(K, T(-.6 * (1 - q), 13 - 9.4 * q ** 1.2, 7.4 - 6.2 * q ** 1.1) @ R(.62 - .1 * hit_, .35 * (1 - q), 0) if not hit_ else T(0, 3.6, 1.2) @ R(.95, .12, 0), f); put(pr, R(0, 9 * u_(), 0), f)
        flop(P, f, 1, (0, 1.2, 0), (-.25, -1.0, 4.0), (-2.4, .5, -.8), 1, dict(SHOCK, headr=(-.05, 0, .15), handL=("c", .30, -.1, .95)), 0)
        X_.key(f, at_(1)); C.key(f, T(2.2, go(14, 9.5), 0) @ R(0, 0, .5 * go(0, 1)), 3 * u_())
        ride(c, f, (.2, -2.9, .95), (0, -2.7, .85), (0, 2, 2.4), (0, 2, 1.95), 25, focus=(0, 1.1, 1.7), sh=1.7)
    return fr


def spawn(d, T0):
    c = camera(4); front("day", word=" "); P = man(); Q = Cubes(80, 2); Rg = lathe([(.0, .0), (.75, .0), (.75, .02), (0, .02)], glow("#58e0ff", 1.6), seg=48); C = Car("#b8ff2a", "#17181d")

    def fr(f, t):
        a = hitat(0); here = a > .30; Q.key(f, (0, -1.3, 0), a, True); s = max(1e-4, (1 - math.exp(-a / .06)) * math.exp(-a / .35)); put(Rg, T(0, -1.3, .015) @ Matrix.Scale(s, 4), f); Rg.keyframe_insert("scale", frame=f)
        at = (0, -1.3, 0 if here else -40)
        cof(P, f, at, go(0, 0, .0, .5), (-.15, -.32, go(1.20, 1.20, 1.24, 1.20)), 0, headr=(go(.2, .0, .30, 0), 0, go(0, 0, .12, .1)), blink=go(1, 0, 0, 0), handL=("c", .31, -.03, .90), **mix(BORED, dict(brow=(.6, -.2), press=.4), go(0, 0, 1, 1)))
        C.key(f, T(go(-9, -9, -5.6, -4.4), -3.2, 0) @ R(0, 0, PI / 2), 3 * u_())
        ride(c, f, (.15, -4.4, 1.25), (0, -3.75, 1.50), (0, -1.2, 1.45), (0, -1.2, 1.58), 31, focus=(0, -1.4, 1.5))
    return fr


def driver(d, T0):
    """he is standing in the road next to his car, as always. the hand is half out"""
    c = camera(4); avenue("gold", 1, sig="amber"); C = Car("#b8ff2a", "#17181d"); P = player(("flat", "fist")); G = Ring(); S1 = Puffs(10, "#c8b8a8", 4)

    def fr(f, t):
        S1.key(f, t + .1, (1.0, 3.2, .3), reach=(2.4, 1, 1.0), size=(.5, 1.2), life=1.9, spread=(1.2, .6, .2), a=.35)
        C.key(f, T(1.15, 3.3, 0) @ R(0, 0, .95), 0, .4); h = go(0, 0, 1, .3); at = (-.12, go(1.5, 1.1, .7, .7), 0)
        P.key(f, at=at, face=0, footR=(-.17, .05, .085), footL=(.16, -.10, .085), handR=("c", *mix_((-.34, -.04, .92), (-.22, -.52, 1.26), h)), poleR=(-1, .3, -.6), handL=("c", .35, -.02, .92), headr=(go(.05, .16, .02, .24), go(0, -.08, 0, .10), go(.3, 0, 0, 0)), bend=(.05 + .08 * h, 0, 0)); G.key(f, at)
        ride(c, f, (.25, -1.9, .55), (0, -1.45, .95), (-.05, 1, 1.45), (-.08, 1, 1.62), 28, focus=(-.1, .7, 1.6))
    return fr


# ================================================================================================ he remembers
def mem(d, T0):
    c = camera(2.0); avenue("red", 2, sig="red", key_=False); air("red", .4, 1.6, .8); P = man(); Q = Cubes(40, 6)

    def fr(f, t):
        k = go(0, .3, .7, 1); cof(P, f, (0, .2, 0), 0, (-.17, -.30, 1.30), 0, headr=(go(.10, 0, .02, .14), go(0, .10, -.10, 0), go(0, .15, -.15, 0)), look=(go(0, .35, -.35, 0), 0), handL=("c", .31, -.03, .95), wide=go(0, 1, 1, 0), worry=go(0, .8, .6, -1.0), brow=go((0, 0), (.8, .8), (.7, .7), (-.9, -.9)), open=go(0, .2, .35, 0), squint=go(0, 0, 0, .5), frown=go(0, .2, .3, .5), press=go(.2, 0, 0, .5), sleepy=go(.35, 0, 0, 0))
        Q.key(f, (0, .9, .4), hitat(1) if NOW["j"] < 3 else hitat(3))
        ride(c, f, (.12, -1.85, 1.62), (0, -.98, 1.66), (0, .2, 1.66), (0, .2, 1.695), 34, focus=(0, .06, 1.68), sh=1.0, roll=go(0, .05, -.06, 0))
    return fr


def jump(d, T0):
    c = camera(6); avenue("red", 1, sig="green"); P = man(("hold", "flat")); K = Car("#b8ff2a", "#17181d"); D = Car("#f2992e"); X_ = Blast((1.6, 1.0, .4), 1.7, 14, 6, e=900); S1 = Puffs(8, "#d8c8b8", 3)

    def fr(f, t):
        j = NOW["j"]; y = (7.2, 3.7, .5, -12)[j] - (1.8, 1.7, .5, 1)[j] * NOW["p"]
        K.key(f, T(0, y, 0) @ R(0, 0, .06), 4 * u_()); up_ = go(0, 1, 1, 0); z = max(0, go(0, 1.25, 1.55, 0) + .10 * NOW["p"] * (j in (1, 2)))
        at = (0, .9, z); sp = go(0, 0, 1, 1)
        kw = dict(footR=mix_((-.13, -.10, .085), (-.20, -.42, .52), up_), footL=mix_((.13, .12, .085), (.16, .30, .40), up_), fpL=.8 * up_, hip=(0, 0, -.18 * go(1, 0, 0, 1)), hipr=(.25 * up_, 0, 0), bend=(.10, 0, .2 * up_), handL=("c", .34 + .22 * up_, -.12, 1.0 + .42 * up_))
        cof(P, f, at, go(0, .15, -.12, .25), (-.25, -.30, 1.25 + .15 * up_), 0, **kw, headr=(go(.15, .1, .25, 0), 0, 0), **(COLD if j == 0 else RAGE if j < 3 else dict(SMIRK)))
        D.key(f, T(1.9, go(12, 8.5, 5.0, 3.6), 0) @ R(0, 0, go(0, 0, .3, .9)), 3 * u_()); X_.c = Vector((1.9, 3.8, .6)); X_.key(f, at_(3)); S1.key(f, hitat(3), (0, .8, .1), reach=(1.6, .6, .4), size=(.25, .6), life=.9, span=.05, spread=(.3, .2, .05), a=.45)
        ride(c, f, (.35, -2.9, .8), (.0, -2.5, .85), (0, 1, 1.75), (0, 1, 1.95), 24, focus=(0, .8, 1.7), sh=1.3)
    return fr


def ride_(d, T0):
    """he takes the bus"""
    c = camera(7); avenue("red", 6, coffee=False, sig="green"); K = Bus(); P = man(("hold", "fist")); D = [Car(("#f2f0ea", "#23262e", "#e8a0b0", "#5a8ae0")[i], bar=i < 2) for i in range(4)]; X_ = [Blast(((-2.2, 2.4, -2.0, 2.2)[i], (4.6, 3.8, 3.0, 2.4)[i], .5), 1.35, 13, i, e=900) for i in range(4)]

    def fr(f, t):
        y = 9.0 - 1.45 * (u_() - .5); M = T(0, y, 0) @ R(-.03 * NOW["J"], .03 * (1 if NOW["k"] % 2 else -1) * NOW["J"], go(0, .06, -.06, 0)); K.key(f, M, 4 * u_()); at = M @ Vector((0, -3.05, .78)); s = go(0, 0, 1, 0)
        P.key(f, at=tuple(at), face=0, **hold_(tuple(at), 0, mix_((-.26, -.24, 1.20), (-.05, -.26, 1.475), s), "R", -.5 * s), handL=("c", .10, -.42, 1.12), poleL=(1, .3, -.6), headr=(0, go(.1, -.12, 0, .12), go(.2, -.2, 0, 0)), **(dict(YELL, grin=.5) if NOW["j"] in (0, 1) else mix(dict(RAGE), dict(blink=1.0, press=.1), s))); sip(P, f)
        for i, k in enumerate(D):
            a = at_(i); sd = -1 if i % 2 == 0 else 1; x0, y0 = (-.75, .8, -.7, .75)[i], y - 4.6 - .1 * i
            if a < 0:
                k.key(f, T(x0 * 1.6, min(5.5, 5.0 - .5 * i), 0) @ R(0, 0, (1.2, -1.0, .8, -1.3)[i]), 0)
            else:
                k.key(f, T(x0 * 1.6 + sd * 4.2 * a, 4.9 - .5 * i - 1.0 * a, .1 + max(-.1, 3.4 * a - 4.4 * a * a)) @ R(1.2 * a, sd * 2.6 * a, (1.2, -1.0, .8, -1.3)[i] + a), 3)
            X_[i].key(f, at_(i))
        ride(c, f, (.3, -2.9, 1.15), (-.1, -2.5, 1.30), (0, 3, 2.0), (0, 3, 2.15), 29, focus=(0, 4.5, 1.9), sh=1.6)
    return fr


def tank(d, T0):
    c = camera(6); avenue("red", 7, coffee=False, lit_=.0); K = Tank("#7a8a4a", False, True, seed=2, load=False); P = man(("hold", "point")); D = [Car("#f2f0ea", bar=True), Car("#e8a0b0")]; X_ = [Blast((-2.1, 1.3, .3), 1.2, 13, 3, e=800), Blast((2.1, 1.8, .4), 1.3, 13, 4, e=800), Blast((-2.6, 6.5, 2.6), 1.6, 13, 5, e=900)]

    def fr(f, t):
        y = 4.7 - .55 * u_(); s = next((hitat(b) for b in (3, 2, 0) if hitat(b) >= 0), 99); yaw = go(-.50, .4, .62, -.62); M = T(0, y, 0)
        K.key(f, M, .55 * u_(), yaw, -.05, s, .05 * NOW["J"], dusty=.6, now=t + .5)
        Tt = M @ T(0, -.10, 1.16) @ R(0, 0, yaw); at = Tt @ Vector((.10, .22, -.35)); s2 = go(0, 1, 0, 0)
        P.key(f, at=tuple(at), face=yaw * .6, **hold_(tuple(at), yaw * .6, mix_((-.24, -.26, 1.34), (-.05, -.26, 1.475), s2), "R", -.5 * s2), handL=("c", *go((.18, -.50, 1.42), (.36, -.15, 1.1), (.14, -.52, 1.45), (.10, -.52, 1.40))), poleL=(1, .2, -.4), headr=(go(0, -.1, 0, 0), 0, go(.2, 0, 0, 0)), **(YELL if NOW["j"] in (0, 2, 3) else dict(blink=1.0, press=.2))); sip(P, f)
        for i, k in enumerate(D):
            b = (0, 2)[i]; a = at_(b); sd = (-1, 1)[i]
            k.key(f, T(sd * 2.1, (1.6, 2.2)[i], 0) @ R(0, 0, sd * .7) if a < 0 else T(sd * (2.1 + .7 * a), (1.6, 2.2)[i] - .3 * a, max(0, 4.4 * a - 4.6 * a * a)) @ R(1.5 * a, sd * 2.2 * a, sd * .7), 0)
        X_[0].key(f, at_(0)); X_[1].key(f, at_(2)); X_[2].key(f, at_(1))
        ride(c, f, (.35, -2.4, 1.25), (0, -1.9, 1.45), (0, 3, 1.85), (0, 3, 2.05), 31, focus=(0, 3.5, 2.0), sh=1.5)
    return fr


# ================================================================================================ everyone else
def wake(d, T0):
    """one face a beat. they stop, and they look at us"""
    c = camera(3.4); avenue("red", 3, coffee=False, sig="red"); G = [(passer(0), -.80, 1.2), (passer(1), .02, .9), (passer(2), .82, 1.25), (passer(3), -.42, 2.2), (passer(4), .50, 2.3), (hotdog(), 1.35, 2.7)]

    def fr(f, t):
        for i, (p, x, y) in enumerate(G):
            b = (0, 1, 2, 2, 3, 3)[i]; k = on(b, 0, 1, .04); g = 1 if hitat(b) >= 0 else 0
            p.key(f, at=(x, y, 0), face=.8 * (1 - k) * (1 if i % 2 else -1), headr=(.35 * (1 - k) + .10 * k, 0, 0), handR=("c", -.32, -.04 - .1 * k, .92 + .06 * k), handL=("c", .32, -.04 - .1 * k, .92 + .06 * k), **mix(dict(sleepy=.5, press=.2), dict(worry=-1.0, brow=(-.9, -.9), squint=.35, frown=.5, open=.12), k))
        ride(c, f, (.35, -2.0, 1.45), (0, -1.75, 1.58), (0, 1.4, 1.60), (0, 1.4, 1.64), 30, focus=(0, 1.2, 1.6), sh=1.0)
    return fr


def dog(d, T0):
    c = camera(4.5); avenue("red", 5, coffee=False); P = hotdog(("hold", "hold")); K = cart(); W_ = [wiener(1.5) for _ in range(12)]; hands_ = [wiener(1.1), wiener(1.1)]

    def fr(f, t):
        put(K, T(.05, .55, 0), f); thr = go(0, 1, 0, 1) if NOW["j"] else 0; at = (0, 1.25, .28)
        a, b = (.22, -.30, 1.50), (-.42, .10, 1.72)
        P.key(f, at=at, face=.0, bend=(.05, 0, go(.45, -.45, .45, -.45)), handR=("c", *go((-.40, .05, 1.72), (-.12, -.55, 1.45), (-.40, .05, 1.72), (-.10, -.55, 1.45))), handL=("c", *go((.12, -.55, 1.45), (.40, .05, 1.72), (.12, -.55, 1.45), (.40, .05, 1.72))), poleR=(-1, .2, -.2), poleL=(1, .2, -.2), headr=(0, 0, go(-.15, .15, -.15, .1)), **(YELL if NOW["j"] != 2 else RAGE))
        for s, w in zip("RL", hands_):
            put(w, P.hw[s] @ T(0, -.02, -.10) @ R(0, 0, PI / 2), f)
        for i, w in enumerate(W_):
            b_ = i // 3; q = hitat(b_) - .03 * (i % 3); x0 = (-.25, .0, .25)[i % 3]
            put(w, T(x0 + (x0 * 2.2 + (-.3, .3)[b_ % 2]) * q * 3, .6 - 7.5 * q, 1.75 + 1.3 * q - 2.2 * q * q) @ R(9 * q, 0, .4 * i) if 0 <= q < .55 else T(0, 0, -60), f)
        ride(c, f, (.3, -2.2, 1.15), (0, -1.9, 1.35), (0, 1, 1.62), (0, 1, 1.74), 28, focus=(0, 1.1, 1.75), sh=1.3)
    return fr


def riot(d, T0):
    c = camera(5); avenue("red", 3, coffee=False, sig="green"); P = man(("hold", "fist")); G = [(passer(0, HF), -.95, 1.4), (passer(1, HF), .95, 1.2), (passer(2, HF), -1.7, 2.6), (passer(3, HF), 1.75, 2.5), (hotdog(), .45, 2.5), (passer(4, HF), -.45, 3.0)]; X_ = [Blast(((-2.6, 2.7, -2.4, 2.4)[i], (6, 7, 8, 5.4)[i], .8), 1.6, 13, i, e=900) for i in range(4)]; D = [Car("#f2f0ea", bar=True), Car("#5a8ae0")]

    def fr(f, t):
        g = env(t)
        for i, (p, x, y) in enumerate(G):
            w = walk(g + .13 * i, 2.8, 4 * BEAT / 3, .3 * i, 1.4); up_ = .5 + .5 * math.sin(2.6 * NOW["k"] + i)
            p.key(f, at=(x, y - .30 * u_(), .05 * abs(math.sin(7 * g + i))), hip=w["hip"], hipr=(.22, 0, 0), bend=(.08, 0, w["bend"][2]), footR=w["footR"], footL=w["footL"], fpR=w["fpR"], fpL=w["fpL"], headr=(-.22, .1 * math.sin(i), 0), handR=("c", -.36, -.12, 1.70 - .4 * up_), handL=("c", .30, -.30, 1.18 + .5 * up_), **(YELL if i % 2 else RAGE))
        w = walk(g, 2.8, 4 * BEAT / 3, .2, 1.4); at = (0, .55 - .15 * u_(), 0)
        cof(P, f, at, 0, (-.20, -.36, 1.30), 0, hip=w["hip"], hipr=(.20, 0, 0), bend=(.08, 0, w["bend"][2]), footR=w["footR"], footL=w["footL"], fpR=w["fpR"], fpL=w["fpL"], headr=(-.2, 0, 0), handL=("c", .30, -.40, 1.50 + .1 * NOW["J"]), **YELL)
        for i, x in enumerate(X_):
            x.key(f, at_(i))
        for i, k in enumerate(D):
            a = at_(i); sd = (-1, 1)[i]; k.key(f, T(sd * 2.5, 6.5 + i, 0) @ R(0, 0, sd) if a < 0 else T(sd * 2.5, 6.5 + i - .4 * a, max(0, 5.6 * a - 4.6 * a * a)) @ R(2.2 * a, sd * 2 * a, sd), 0)
        ride(c, f, (.3, -2.6, .80), (0, -2.35, 1.0), (0, 1, 1.45), (0, 1, 1.52), 26, focus=(0, .5, 1.5), sh=1.4)
    return fr


def chase(d, T0):
    c = camera(7); avenue("dusk", 6, coffee=False, sig="green"); C = Car("#b8ff2a", "#17181d"); K = Bus(); P = man(("hold", "fist")); X_ = [Blast((-2.6, 5.5, .4), 1.3, 13, 2, e=900), Blast((2.7, 4.6, .4), 1.3, 13, 3, e=900)]; S1 = Puffs(12, "#d8c8b8", 4)

    def fr(f, t):
        y = 4.3 - .75 * u_(); C.key(f, T(go(-.35, .45), y, 0) @ R(-.02 * NOW["J"], .05 * go(1, -1), go(.16, -.18)), 5 * u_(), go(-.3, .3)); S1.key(f, t + .3, (0, y + 2.4, .2), reach=(1.6, 1.4, .8), size=(.3, .8), life=.8, spread=(.8, .3, .1), a=.4)
        M = T(0, y + 7.6, 0) @ R(-.03 * NOW["J"], 0, 0); K.key(f, M, 5 * u_()); at = tuple(M @ Vector((0, -3.05, .78)))
        P.key(f, at=at, **hold_(at, 0, (-.26, -.24, 1.24)), handL=("c", .10, -.42, 1.12), poleL=(1, .3, -.6), **YELL); sip(P, f)
        X_[0].key(f, at_(0)); X_[1].key(f, at_(1))
        ride(c, f, (.2, -3.2, .60), (-.1, -3.0, .65), (0, 2, 1.35), (0, 2, 1.45), 26, focus=(0, 1.5, 1.0), sh=1.6)
    return fr


def edge(d, T0):
    c = camera(8); L = edge_set("dusk"); C = Car("#b8ff2a", "#17181d"); S1 = Puffs(12, "#d8c8b8", 4); r = np.random.default_rng(3); V = [(Vector((r.normal(0, .5), -r.uniform(.3, 1.3), 0)), r.uniform(-2, 2, 3), Vector(o.location)) for o in L]

    def fr(f, t):
        C.key(f, T(0, go(3.6, 2.35), 0) @ R(.06 * NOW["J"], 0, go(.05, .30)), 3 * u_(), .4); S1.key(f, hitat(0), (0, 3.6, .2), reach=(2.4, 1.2, .8), size=(.4, .9), life=1.1, span=.08, spread=(.9, .5, .1), a=.45)
        for i, (o, (v, w, p0)) in enumerate(zip(L, V)):
            a = max(0, hitat((i % 4) * .4)); put(o, Matrix.Translation(p0 + v * a + Vector((0, 0, -.15 - 3.2 * a * a))) @ R(*(w * a)), f)
        ride(c, f, (1.1, -3.5, 1.0), (.8, -3.1, 1.35), (0, 2, .75), (0, 2, .85), 26, focus=(0, 1, .7), sh=1.6)
    return fr


def kneel(d, T0):
    c = camera(4.5); edge_set("dusk"); P = player(("relax", "relax")); G_ = Ring(); H = man(("hold", "fist")); C = Car("#b8ff2a", "#17181d"); W_ = [(passer(0, HF), -1.7, 4.2), (passer(1, HF), 1.75, 4.0), (hotdog(), 1.25, 5.0), (passer(3, HF), -1.1, 5.2), (passer(2, HF), .3, 5.4)]

    def fr(f, t):
        C.key(f, T(2.35, 2.6, 0) @ R(0, 0, .8), 0); k = go(0, 1, 1, 1); at = (-.25, 1.35, 0)
        P.key(f, at=at, face=.10, hip=(0, 0, -.44 * k), hipr=(.05 * k, 0, 0), footR=(-.14, .36 * k, .085 + .03 * k), footL=(.16, -.22 * k, .085), fpR=.9 * k, handR=("c", *go((-.40, -.12, 1.55), (-.36, -.05, .86), (-.36, -.05, .86), (-.30, -.10, .86))), handL=("c", *go((.40, -.12, 1.55), (.34, -.16, .90), (.34, -.16, .90), (.30, -.18, .90))), headr=(go(0, .1, .30, .34), go(0, 0, .1, 0), go(0, .2, 0, 0))); G_.key(f, at)
        cof(H, f, (.45, go(4.4, 3.8, 3.2, 2.85), 0), -.12, (-.17, -.32, 1.22), 0, **{**stride(u_() * BEAT, 1.3), "handL": ("c", .34, -.20, 1.12)}, **RAGE)
        for i, (p, x, y) in enumerate(W_):
            p.key(f, at=(x, y - .22 * u_(), 0), face=-.1 * x, **{**stride(u_() * BEAT, .9, .2 * i), "handR": ("c", -.34, -.12, 1.0), "handL": ("c", .34, -.12, 1.0)}, **COLD)
        ride(c, f, (.0, -2.0, 1.25), (0, -1.55, 1.30), (0, 1.5, 1.35), (.05, 1.5, 1.42), 28, focus=(-.1, 1.3, 1.3), sh=.9)
    return fr


def hand(d, T0):
    """he could hit him. the other one only wants to hold on to something"""
    c = camera(3); edge_set("dusk"); P = player(("relax", "flat")); G_ = Ring(); H = man(("hold", "fist"))

    def fr(f, t):
        k = go(0, 1, 1, 1); at = (.55, 1.0, 0); q = go(0, 0, 1, 1)
        P.key(f, at=at, face=-PI / 2 + .55, hip=(0, 0, -.44), footR=(-.14, .36, .115), footL=(.16, -.22, .085), fpR=.9, handR=("c", *mix_((-.28, -.12, .90), (-.10, -.56, 1.36 + .02 * NOW["J"]), k)), poleR=(-1, .1, -.6), handL=("c", .30, -.16, .90), headr=(go(.25, -.12, -.16, -.16), go(0, .05, .05, .12), 0)); G_.key(f, at)
        cof(H, f, (-.50, 1.05, 0), PI / 2 - .45, (-.24, -.22, 1.20), 0, handL=("c", *mix_((.42, .02, 1.62), (.32, -.12, 1.02), q)), poleL=(1, .4, -.3), headr=(go(.10, .12, .22, .20), go(0, 0, .12, .05), 0), hipr=(.05, 0, 0), **mix(dict(RAGE), dict(worry=.6, brow=(.5, .1), wide=.3, open=.15), q))
        ride(c, f, (.05, -1.75, 1.25), (.0, -1.40, 1.35), (.0, 1, 1.42), (.0, 1, 1.45), 30, focus=(0, .9, 1.4), sh=.7)
    return fr


# ================================================================================================ the other side
def up(d, T0):
    c = camera(2.6); edge_set("blue"); H = man(("hold", "relax")); l_ = light("AREA", (0, -1.6, 4.4), (0, 1, 1.6), 0, "#a8e4ff", 1.2)

    def fr(f, t):
        k = go(0, .4, 1, 1); l_.data.energy = 260 * k * (1 + .4 * NOW["J"]); l_.data.keyframe_insert("energy", frame=f)
        cof(H, f, (0, 1.0, 0), 0, (-.20, -.28, go(1.24, 1.24, 1.14, 1.06)), 0, headr=(go(.1, -.08, -.20, -.24), go(0, .05, 0, .06), 0), bend=(-.10 * k, 0, 0), handL=("c", .32, -.06, .92), wide=k, worry=.9 * k, brow=go((-.4, -.4), (.4, .4), (.9, .9), (.8, .8)), open=go(0, .1, .35, .45), look=(0, .55 * k))
        ride(c, f, (.1, -1.1, 1.05), (0, -.65, 1.10), (0, 1, 1.62), (0, 1, 1.68), 32, focus=(0, .85, 1.65), sh=.6)
    return fr


def den(e=1.0, wall_=True):
    """the boy's room at night, lit by a screen"""
    if wall_:
        cube((0, 3.4, 1.6), (9, .1, 4.4), pbr("#2f3f6a", .9, bump=(20, .2, .01)), 0)
    cube((0, 1.0, -.05), (9, 8, .1), wood("#4a3428", .7, 6), 0); world("#3a4478", .75)
    cube((0, 1.05, .26), (2.6, 1.5, .42), pbr("#4a3a6a", .9, bump=(6, .6, .05)), .10); cube((0, .95, .50), (2.5, 1.45, .12), pbr("#5a78c0", .95, bump=(7, .8, .05), var=.2), .06); cube((-.8, 1.55, .66), (.72, .42, .22), pbr("#e8e2d4", .9, bump=(6, .6, .04)), .10)
    cube((1.75, 1.6, .35), (.6, .5, .7), wood("#7a5438", .8, 5), .02); lathe([(.05, 0), (.06, .02), (.015, .04), (.015, .26), (0, .26)], pbr("#c8a050", .3, .8), (1.85, 1.65, .70), 20); lathe([(.10, .22), (.15, .22), (.09, .42), (.08, .42)], glow("#ffc47a", 1.7), (1.85, 1.65, .70), 26)
    for k in range(16):
        x = -2.4 + k * .32; o = ell_(.022, glow(("#ffd27a", "#ff8a6a", "#7ad8ff")[k % 3], 3)); o.location = (x, 3.28, 2.75 - .16 * math.sin(k * PI / 4) ** 2)
    cube((-1.7, 3.33, 1.85), (1.1, .04, 1.3), pbr("#ece6d8", .6), .02); cube((-1.7, 3.30, 1.85), (.94, .04, 1.14), glow("#3a5aa8", .8), .01); cube((-1.7, 3.27, 1.85), (.05, .03, 1.14), pbr("#ece6d8", .6), 0)
    scr = light("AREA", (0, -1.7, 1.15), (0, .4, .95), 95 * e, "#c4eeff", .9); light("AREA", (2.2, 1.9, 1.7), (0, .5, .9), 130, "#ffb060", .5); light("AREA", (-2.2, 2.4, 2.2), (0, .5, .9), 60, "#6a7aff", .8)
    return scr


SITB = dict(hip=(0, .06, -.30), footR=(-.13, -.42, .085), footL=(.13, -.44, .085))


def play(P, K, f, at, p=(0, -.33, 1.02), **k):
    """thumbs on it"""
    P.key(f, at=at, **{**SITB, **dict(handR=("c", p[0] - .085, p[1] + .02, p[2]), handL=("c", p[0] + .085, p[1] + .02, p[2]), poleR=(-1, .3, -.8), poleL=(1, .3, -.8)), **k}); m = (P.hw["R"].translation + P.hw["L"].translation) / 2; put(K, T(m.x, m.y - .075, m.z + .012) @ R(-.45 + .1 * NOW["J"], 0, 0), f)


def screen(d, T0):
    """a hole in the sky, and somebody on the other side of it"""
    c = camera(5); scr = den(1.7); B1 = boy(); K = pad_(); H = man(("hold", "relax")); g = glow("#a8f0ff", 2.6)
    # the frame of the screen, and the street in front of it
    y = -.42
    for x in (-.66, .66):
        cube((x, y, 1.30), (.045, .06, 1.62), g, .02); cube((x + (1.03 if x > 0 else -1.03), y, 1.3), (2.0, .04, 6), glow("#1c2c5a", .5), 0)
    for z in (.50, 2.10):
        cube((0, y, z), (1.36, .06, .045), g, .02); cube((0, y, z + (1.52 if z > 1 else -1.52)), (6, .04, 3.0), glow("#1c2c5a", .5), 0)
    r = np.random.default_rng(2)
    for i in range(46):
        a = r.uniform(0, 6.28); q = r.uniform(1.05, 2.0); s = r.uniform(.02, .07); cube((q * .85 * math.cos(a), y - .08, 1.3 + q * math.sin(a)), (s, s, s), glow(("#58e0ff", "#a8f0ff", "#4a7aff")[i % 3], 1.8), .004)
    light("AREA", (-1.5, -4.2, 1.8), (0, -2.4, .7), 14, "#a8d8ff", .8)

    def fr(f, t):
        play(B1, K, f, (0, .40, .30), headr=(go(.02, .10, .06, .12), go(0, .06, -.04, 0), 0), worry=.9, brow=(.5, .5), wide=.3, frown=go(.2, .3, .5, .6), sleepy=.15)
        at = (-.02, -1.95, -1.02); cof(H, f, at, PI, (-.24, -.22, 1.10), 0, headr=(-.22, 0, 0), handL=("c", .32, -.06, .92))
        ride(c, f, (.1, -4.3, .95), (0, -3.6, 1.0), (0, -.4, 1.22), (0, -.4, 1.26), 33, focus=(0, .2, 1.3), sh=.7)
    return fr


def kid(d, T0):
    c = camera(2.2); scr = den(1.0); P = boy(); K = pad_(); tear = ell_(.0055, pbr("#cfe8ff", .04, coat=1))

    def fr(f, t):
        scr.data.energy = 62 * (1 + .5 * NOW["J"]); scr.data.color = tuple(srgb(("#dcf0ff", "#ffe0c0", "#dcf0ff", "#e8ffdc")[NOW["j"]]))[:3]; scr.data.keyframe_insert("energy", frame=f); scr.data.keyframe_insert("color", frame=f)
        play(P, K, f, (0, .40, .30), headr=(go(.04, .08, .02, .22), go(0, .10, -.08, .05), 0), look=(go(0, .2, -.2, 0), go(0, 0, 0, -.2)), worry=1.0, brow=(.5, .5), frown=go(.3, .4, .5, .9), wide=.2, press=go(.3, 0, .2, .4), blink=go(0, 0, 0, 0), shrug=.3 * NOW["J"])
        u = hitat(2); q = min(1, max(0, u) / .8); H_ = P.headM; put(tear, H_ @ T(.043, -.110 + .012 * q, -.026 - .075 * q) @ Matrix.Scale(1 if 0 <= u < .85 else 1e-4, 4), f); tear.keyframe_insert("scale", frame=f)
        ride(c, f, (.15, -1.75, 1.25), (0, -1.12, 1.24), (0, .3, 1.18), (0, .3, 1.24), 35, focus=(0, .22, 1.25), sh=.5, hand=.1)
    return fr


def photo(d, T0):
    """the picture by his bed. the cardigan, the tie, the cup"""
    c = camera(3.2); wall("#7fd4f2", "#2f80d8", y=12, w=40, h=22, z=4, glow="#fff4d0", gx=1, gz=3, gr=4); air("day", .6, 1.4, .8, wall_=False); plane((0, 5, 0), 20, 14, pbr("#6ab04a", .95, bump=(30, .6, .03), var=.2)); tree_((-1.7, 5, 0), 1.3); tree_((2.1, 6, 0), 1.5, "#6ab04a", 4)
    D = man(("hold", "relax")); B1 = boy(("relax", "relax")); fr_ = wood("#6a4028", 1.2, .4, 3) if False else pbr("#6a3a20", .4, bump=(10, .4, .01), var=.2); m = pbr("#f6f0e2", .8); dk = pbr("#141a30", .9); y = -.55
    for x in (-.585, .585):
        cube((x, y, 1.42), (.09, .07, 1.66), fr_, .02); cube((x * .90, y + .02, 1.42), (.05, .03, 1.5), m, .004); cube((x + (1.04 if x > 0 else -1.04), y, 1.42), (2.0, .03, 6), dk, 0)
    for z in (.63, 2.21):
        cube((0, y, z), (1.26, .07, .09), fr_, .02); cube((0, y + .02, z + (.055 if z < 1 else -.055)), (1.1, .03, .05), m, .004); cube((0, y, z + (1.54 if z > 1 else -1.54)), (6, .03, 3), dk, 0)
    for o in list(bpy.data.objects):
        if o.type == "MESH" and -.60 < o.location.y < -.50:
            o.visible_shadow = False
    light("AREA", (-1.2, -2.6, 2.4), (0, -.5, 1.4), 60, "#fff0d8", .8); l2 = light("AREA", (.9, -2.2, 1.0), (0, -.5, 1.4), 8, "#8adfff", .5)

    def fr(f, t):
        at = (-.14, .30, 0); D.key(f, at=at, face=.10, **hold_(at, .10, (-.20, -.26, 1.34)), handL=("c", .34, -.10, 1.10), poleL=(1, .4, -.3), headr=(.02, .14, -.05), smile=1.0, open=.3, squint=.45, brow=(.3, .3)); sip(D, f)
        B1.key(f, at=(.30, .10, 0), face=-.12, handR=("c", -.30, -.05, .90), handL=("c", .20, -.32, 1.62), headr=(-.04, -.16, .05), smile=1.0, open=.25, squint=.35, brow=(.4, .4))
        ride(c, f, (.10, -3.0, 1.38), (-.02, -2.25, 1.46), (.02, -.5, 1.42), (-.01, -.4, 1.50), 33, focus=(0, .1, 1.5), sh=.5, hand=.1, roll=.03)
    return fr


def same(d, T0):
    c = camera(1.9); edge_set("blue"); H = man(("hold", "relax")); l_ = light("AREA", (.3, -1.4, 3.2), (0, 1, 1.6), 110, "#a8e4ff", 1.0)

    def fr(f, t):
        cof(H, f, (0, 1.0, 0), 0, go((-.22, -.26, 1.10), (-.20, -.28, 1.28), (-.20, -.28, 1.28), (-.20, -.28, 1.20)), 0, headr=(go(-.25, .20, .12, .02), go(0, .06, 0, .06), go(0, .18, 0, 0)), look=(go(0, -.4, 0, 0), go(.2, -.6, 0, 0)), handL=("c", *go((.32, -.06, .92), (.32, -.06, .92), (.12, -.24, 1.42), (.12, -.24, 1.42))), poleL=(1, .1, -.6), wide=go(.8, .3, 1.0, .2), worry=1.0, brow=go((.8, .8), (.3, .3), (.8, .8), (.4, .4)), open=go(.4, .1, .35, .1), frown=go(.2, .3, .4, .8), blink=go(0, 0, 0, 0))
        ride(c, f, (.1, -.75, 1.60), (0, -.18, 1.67), (0, 1, 1.62), (0, 1, 1.68), 35, focus=(0, .86, 1.68), sh=.5, hand=.1)
    return fr


# ================================================================================================ what really happened
def truck(d, T0):
    """the same second, seen from the other side: the green car is trying to get in between"""
    c = camera(6); avenue("blue", 1, sig="green"); P = man(); K = Truck_(); C = Car("#b8ff2a", "#17181d", lamps=6); S1 = Puffs(14, "#c8d0e0", 3); sp = Bits(14, 2)

    def fr(f, t):
        y = go(12.5, 9.6, 7.2, 5.6) - .5 * NOW["p"]; K.key(f, T(-.75, y, 0) @ R(-.02 * NOW["J"], 0, 0), 4 * u_())
        x, yy, a = go(3.0, 2.6, 1.6, .35), go(11, 7.0, 4.0, 2.7), go(0, -.25, -.9, -1.45); C.key(f, T(x, yy, 0) @ R(0, .04, a), 4 * u_(), .4); S1.key(f, hitat(1), (2.4, 5.2, .2), reach=(2.6, 2, .9), size=(.4, 1.1), life=1.5, span=.4, spread=(1, 1.5, .1), a=.45); sp.key(f, 2, (1.6, 4.2, .2), (-1, -1, 1))
        cof(P, f, (go(-.75, -.55, -.38, -.30), .85, 0), .5, (-.15, -.32, 1.20), 0, **{**stride(u_() * BEAT, 1.0), "headr": (0, 0, go(0, 0, .5, 1.0))}, **(BORED if NOW["j"] < 2 else SHOCK))
        ride(c, f, (.5, -2.7, 1.05), (.1, -2.35, 1.2), (0, 2, 1.45), (0, 1.5, 1.45), 26, focus=(-.3, .9, 1.4), sh=1.1)
    return fr


def race(d, T0):
    c = camera(4); avenue("blue", 5, coffee=False, sig="green"); P = player(("flat", "fist")); G_ = Ring(); C = Car("#b8ff2a", "#17181d"); D = [Car("#5a8ae0"), Car("#e8a0b0")]; S1 = Puffs(8, "#c8d0e0", 5)

    def fr(f, t):
        g = env(t); w = walk(g, 3.4, 2 * BEAT / 3 * 1.5, .1, 1.4); at = (go(-.25, .20, -.12, 0), go(3.4, 2.4, 1.5, .8), 0); h = go(0, .4, .8, 1)
        P.key(f, at=at, face=0, hip=w["hip"], hipr=(.34, 0, 0), bend=(.12, 0, w["bend"][2]), footR=w["footR"], footL=w["footL"], fpR=w["fpR"], fpL=w["fpL"], headr=(-.42, 0, 0), handR=("c", *mix_((-.34, .1, 1.10), (-.14, -.62, 1.46), h)), poleR=(-1, .1, -.3), handL=("c", .36, .16 - .12 * w["swing"], 1.08)); G_.key(f, at)
        C.key(f, T(1.5, 6.0, 0) @ R(0, 0, .9), 0); S1.key(f, t + .2, (1.4, 6.4, .3), reach=(2, 1, 1), size=(.5, 1.1), life=1.8, spread=(1, .6, .1), a=.35)
        for i, k in enumerate(D):
            k.key(f, T((-2.3, 2.4)[i], (9, 5)[i] - 2.6 * u_() * (1, .9)[i], 0), 4 * u_())
        ride(c, f, (.25, -1.9, .95), (0, -1.7, 1.15), (0, 1.5, 1.35), (0, 1, 1.45), 26, focus=(0, at[1] - .2, 1.4), sh=1.3)
    return fr


def late(d, T0):
    """again, and again, and again"""
    c = camera(4); avenue("blue", 1, sig="green", key_=True); P = player(("flat", "relax")); G_ = Ring(); H = man(); Q = [Cubes(44, i) for i in range(2)]; cu = cup_(1.0); L = light("AREA", (-.5, -2.4, 3.2), (0, 1.2, 1.0), 700, "#ffffff", 1.6)

    def fr(f, t):
        j = NOW["j"]; s = NOW["s"]; col = ("#ffd9a0", "#ff6a4a", "#7a8aff", "#dfe8ff")[j]; L.data.color = tuple(srgb(col))[:3]; L.data.energy = 500 * (1 + NOW["J"]); L.data.keyframe_insert("color", frame=f); L.data.keyframe_insert("energy", frame=f)
        x = (-.45, .45, -.40, .0)[j]; sd = 1 if x < 0 else -1; e = 1 - math.exp(-(s + .03) / .05); gone = s > .09 or j == 3
        if gone:
            H.key(f, at=(0, 0, -40)); 
        else:
            H.key(f, at=(x, 1.15, 0), face=.4 * sd, **SHOCK)
        put(cu, T(x + .10, 1.0, max(.075, 1.2 + 1.6 * s - 7.5 * s * s) if gone else -40) @ R(0, 5 * s if gone and j < 3 else (0 if j < 3 else PI / 2 * .98), 0) if j < 3 else T(.18, .62, .045) @ R(PI / 2, 0, .8), f)
        for i in (0, 1):
            a = (s - .08) if j % 2 == i and j < 3 else -1; Q[i].key(f, (x, 1.15, 0), a)
        at = (x + sd * (.95 + 1.3 * (1 - e)), 1.35, 0) if j < 3 else (0, 1.25, 0); k = e if j < 3 else 1
        P.key(f, at=at, face=-sd * (PI / 2 - .5) if j < 3 else 0, hip=(0, 0, -.44), footR=(-.14, .36, .115), footL=(.16, -.22, .085), fpR=.9, bend=(.12, 0, 0), handR=("c", *(mix_((-.3, -.1, 1.0), (-.10, -.60, 1.30), k) if j < 3 else (-.20, -.30, .86))), poleR=(-1, .1, -.5), handL=("c", *((.32, -.10, .95) if j < 3 else (.20, -.30, .86))), headr=(-.05 if j < 3 else .50, 0, 0)); G_.key(f, at, .8 if j < 3 else .6)
        ride(c, f, (.0, -2.0, 1.25), (0, -1.75, 1.15), (0, 1.2, 1.20), (0, 1.2, 1.05), 27, focus=(0, 1.1, 1.1), sh=1.5)
    return fr


# ================================================================================================ today
def wait(d, T0):
    c = camera(3.6); front("dawn", sig="red", word=" "); P = man(("hold", "relax")); G = [passer(0), passer(2)]

    def fr(f, t):
        k = go(0, 1, 0, 0); s = go(0, 0, 0, 1)  # one foot out over the kerb, and back
        cof(P, f, (0, -.70, .13), 0, mix_((-.16, -.32, 1.22), (-.05, -.27, 1.475), s), -.5 * s, footR=mix_((-.12, .02, .085), (-.12, -.42, .20), k), footL=(.12, .04, .085), hipr=(.08 * k, 0, 0), handL=("c", .32, -.05, .92), headr=(go(.05, .30, .0, -.05), 0, go(0, 0, .45, 0)), look=(go(0, 0, .3, 0), 0), **mix(dict(worry=.4, brow=(.2, .2)), dict(smile=.4, blink=1.0, press=.2), s))
        for i, q in enumerate(G):
            q.key(f, at=((-1.5, 1.5)[i] + (.35, -.35)[i] * u_() * .5, .9, .13), face=(1.3, -1.3)[i], **stride(u_() * BEAT, .9, .3 * i), **BORED)
        ride(c, f, (.2, -3.4, .95), (0, -2.95, 1.35), (0, -.7, 1.35), (0, -.7, 1.58), 30, focus=(0, -.85, 1.5), sh=.7)
    return fr


def pass_(d, T0):
    """the truck goes by"""
    c = camera(5); front("dawn", sig="red", word=" "); P = man(("hold", "flat")); K = Truck_(); Q = player(("relax", "relax")); G_ = Ring(); S1 = Puffs(10, "#e8d8c8", 4)

    def fr(f, t):
        x = (-13 + 9 * NOW["p"], -3.2 + 7.5 * NOW["p"], 5 + 9 * NOW["p"], 20)[NOW["j"]]; K.key(f, T(x, -2.6, 0) @ R(0, 0, PI / 2), 8 * u_()); S1.key(f, hitat(2), (0, -2.0, .2), reach=(3, .8, .8), size=(.4, .9), life=1.2, span=.06, spread=(1.6, .3, .1), a=.35)
        h = go(0, 0, 0, 1); wnd = math.exp(-max(0, hitat(2)) / .3) if hitat(1) >= 0 else 0
        cof(P, f, (.35, -.72, .13), go(0, 0, 0, .35), (-.16, -.32, 1.22), 0, bend=(-.08 * wnd, .10 * wnd, 0), headr=(go(0, 0, -.05, 0), 0, go(-.4, -.4, .2, .3)), handL=("c", *mix_((.32, -.05, .92), (.42, -.10, 1.62), h)), poleL=(1, .3, -.3), **mix(dict(worry=.3, brow=(.2, .2), press=.2), dict(smile=.9, open=.2, brow=(.4, .4)), go(0, 0, .3, 1)))
        q = go(0, 0, 1, 1); at = (go(-3.4, -3.4, -.85, -.70), -1.75, 0); Q.key(f, at=at, face=PI - .75, hip=(0, 0, -.44 * go(0, 0, 0, 1)), hipr=(.2, 0, 0), footR=(-.14, .34, .10), footL=(.16, -.20, .085), fpR=.8, handR=("c", *mix_((-.24, -.46, 1.36), (-.30, -.10, .90), h)), handL=("c", .32, .0, 1.0), headr=(-.10, 0, 0)); G_.key(f, at)
        ride(c, f, (.1, -5.6, 1.15), (0, -4.6, 1.30), (0, -.7, 1.40), (-.05, -.7, 1.42), 30, focus=(.2, -1.0, 1.4), sh=1.2)
    return fr


def down(d, T0):
    c = camera(2.4); scr = den(1.0); P = boy(); K = pad_(); fr_ = pbr("#6a3a20", .4)
    cube((1.42, 1.38, .92), (.30, .03, .38), fr_, .01, (-.12, 0, -.25)); cube((1.415, 1.36, .92), (.24, .03, .32), glow("#8fd8f0", .8), .004, (-.12, 0, -.25)); o = ell_(.05, pbr("#e6b08c", .6)); o.location = (1.41, 1.34, .95); cube((1.41, 1.34, .84), (.13, .02, .12), pbr("#e0a02c", .8), .02, (-.12, 0, -.25))

    def fr(f, t):
        scr.data.color = tuple(srgb("#ffe0b0"))[:3]; scr.data.energy = 75; k = go(0, 1, 1, 1); w = go(0, 0, 1, 0)
        z = go(1.02, .84, .84, .84); at = (0, .40, .30)
        play(P, K, f, at, (0, -.33, z), headr=(go(.05, .20, .12, -.02), go(0, 0, .10, -.10), go(0, 0, .1, 0)), worry=.8, brow=(.5, .5), smile=go(.1, .2, .35, .9), frown=go(.4, .1, 0, 0), squint=go(0, .2, .3, .35), blink=go(0, 1, .5, 0), open=0, **(dict(handR=("c", *mix_((-.085, -.31, .84), (-.03, -.17, 1.60), w)), poleR=(-1, .1, -.6)) if NOW["j"] >= 2 else {}), **(dict(handL=("c", *(mix_((.085, -.31, .84), (.38, -.05, .42), on(1, 0, 1, .10)) if NOW["j"] == 1 else mix_((.38, -.05, .42), (.15, -.34, .84), on(2, 0, 1, .10)))), poleL=(1, .3, -.3)) if NOW["j"] >= 1 else {}))
        if NOW["j"] >= 1:  # he sets it down on the bed next to him
            m = P.hw["L"].translation; a_ = on(1, 0, 1, .10); put(K, T(m.x - .02, m.y - .075, m.z + .012) @ R(-.45 - .9 * a_, 0, .3 * a_), f) if NOW["j"] == 1 else put(K, T(.36, .27, .60) @ R(-1.40, 0, .3), f)
        ride(c, f, (.1, -1.55, 1.25), (.05, -1.25, 1.24), (0, .3, 1.15), (.0, .3, 1.20), 33, focus=(0, .22, 1.25), sh=.5, hand=.1)
    return fr


def two_(d, T0):
    c = camera(4); front("gold", sig="green", word=" "); P = man(("hold", "hold")); cu = cup_(); C = Car("#b8ff2a", "#17181d"); G = [hotdog(("relax", "relax")), passer(0)]; K = cart(); put(K, T(1.45, 1.0, .13) @ R(0, 0, -.2))

    def fr(f, t):
        at = (-.15, -.72, .13); g = go(0, 0, 0, 1)
        P.key(f, at=at, face=go(0, .3, .3, -.1), **hold_(at, go(0, .3, .3, -.1), (-.18, -.32, 1.22 + .05 * NOW["J"])), **hold_(at, go(0, .3, .3, -.1), mix_((.18, -.32, 1.22), (.26, -.46, 1.34), g), "L"), headr=(go(.08, 0, 0, -.02), go(0, -.10, .10, .05), go(0, .4, .2, 0)), **mix(dict(smile=.4, brow=(.2, .2)), dict(smile=1.0, open=.3, brow=(.6, .6)), g)); sip(P, f); sip(P, f, "L", cu)
        C.key(f, T(go(-9, -5.2, -3.7, -3.2), -2.0, 0) @ R(0, 0, PI / 2), 3 * u_())
        G[0].key(f, at=(1.30, 1.65, .13), face=-.1, handR=("c", -.34, -.10, 1.55 + .1 * NOW["J"]), handL=("c", .33, -.1, .95), smile=.9, brow=(.3, .3)); G[1].key(f, at=(-1.3 - .15 * u_(), .8, .13), face=-1.2, **stride(u_() * BEAT, .9), smile=.6)
        ride(c, f, (.15, -4.3, 1.15), (-.05, -3.6, 1.38), (0, -.7, 1.45), (-.05, -.7, 1.52), 30, focus=(-.1, -.95, 1.5), sh=.6)
    return fr


def end(d, T0):
    """two men on a kerb"""
    c = camera(4); front("gold", sig="green", word=" "); P = man(("hold", "relax")); Q = player(("hold", "relax")); cu = cup_(); G_ = Ring(); C = Car("#b8ff2a", "#17181d"); C.key(1, T(-3.4, -2.6, 0) @ R(0, 0, PI / 2), 0); sit_ = dict(hip=(0, .10, -.62), footR=(-.15, -.50, .0), footL=(.16, -.46, .0), kneeR=None)
    sit_.pop("kneeR")

    def fr(f, t):
        a, b = (-.36, -.62, .10), (.38, -.62, .10); k = go(0, 1, 0, 0); s = go(0, 0, 1, 0)
        P.key(f, at=a, face=.18, **sit_, **hold_((a[0], a[1], a[2] - .62), .18, mix_(mix_((-.18, -.36, 1.12), (.215, -.44, 1.26), k), (-.05, -.27, 1.475), s), "R", -.5 * s), handL=("c", .26, -.30, .82), headr=(go(0, .05, -.08, -.04), go(0, .08, 0, .12), go(.2, .3, 0, .25)), **mix(dict(smile=.7, brow=(.3, .3)), dict(blink=1.0, press=.2, smile=.3), s)); sip(P, f)
        Q.key(f, at=b, face=-.18, **sit_, **hold_((b[0], b[1], b[2] - .62), -.18, mix_(mix_((-.12, -.36, 1.12), (-.315, -.44, 1.26), k), (-.03, -.30, 1.50), max(s, go(0, 0, 1, 1))), "R", -.35 * go(0, 0, 1, 1)), handL=("c", .28, -.30, .82), headr=(go(.05, .05, -.04, .10), go(0, -.08, 0, -.10), go(-.2, -.3, 0, 0))); sip(Q, f, "R", cu); G_.key(f, (b[0], -1.15, 0), go(1, .8, .5, .0))
        ride(c, f, (.0, -2.75, 1.0), (0, -3.6, 1.15), (0, -.7, .98), (0, -.7, 1.25), 31, focus=(0, -.8, 1.0), sh=.6)
    return fr
