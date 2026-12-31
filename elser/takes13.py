"""The shots. Something lands on every beat."""
from cast13 import *

RAGE_ = dict(open=.75, worry=-1.1, brow=(-.9, -.9), squint=.5, frown=.4)
FEAR_ = dict(open=.45, worry=1.0, brow=(.8, .8), wide=.9)


def stride(sp=1.1, ph=0.0, amp=1.0, cad=2 * BEAT, arms=True):
    w = walk(u_() * BEAT, sp, cad, ph, amp); d = dict(hip=w["hip"], hipr=w["hipr"], bend=(.02, 0, w["bend"][2]), footR=w["footR"], footL=w["footL"], fpR=w["fpR"], fpL=w["fpL"])
    if arms:
        d.update(handL=("c", .31, -.03 + .16 * w["swing"], .90), handR=("c", -.31, -.03 - .16 * w["swing"], .90))
    return d


def tool(o, M, f, side="R", s=1.0):
    put(o, M, f); return {**rod(M, side, s), "pole" + side: (-.9, .5, -.7) if side == "R" else (.9, .5, -.7)}


def strike(top, w):
    """a hammer whose head lands on `top` when w is 0"""
    top = Vector(top) + Vector((-.06, -.09, .02)); a = Vector((-.62, -.70, -.35)).normalized(); b = Vector((-.20, -.18, -.96)).normalized(); h = a.lerp(b, w).normalized(); p = top + Vector((-.10, -.30, .36)) * w
    return Matrix.Translation(p) @ (-h).to_track_quat("Z", "Y").to_matrix().to_4x4()


GRIP = T(0, 0, -.27)


def swing():
    """a hammer: down exactly on the beat, up again before the next"""
    p = NOW["p"]; return 1.0 - math.exp(-p / .10) if p < .55 else 1.0 if p < .82 else 1 - ((p - .82) / .18) ** 2


class Dust(Puffs):
    pass


def snow(seed=1, n=60, box_=((-1.6, -.5, .2), (1.6, 3.0, 3.0)), c=("#d8c8a8", "#c8b48c"), s=.010):
    from gear import Confetti
    return Confetti(n, box_, c, seed, s)


# ================================================================================================ nights
def close_(d, T0):
    """the lights go out one after the other, the door shuts"""
    c = camera(6); L1 = hall(we=1.1, lamp_e=300, clock=90); lights("#ffcf90", 120, "#ff9a4a", 260, "#5a9aff", 420, "#22304e", .75, 2.5, 1.5)
    P = waiter(("fist", "relax")); dr = [cube((-1.7, 8.88, 1.2), (1.2, .06, 2.4), wood("#4a2c18", .5, 5), .02), cube((-1.7, 8.84, 1.2), (1.0, .05, 2.2), glow("#ffd890", 2.4), 0)]
    def fr(f, t):
        k = (1.0, .0)[NOW["j"]] if NOW["s"] > .03 else (1.0, 1.0)[NOW["j"]]; L1.key(f, k); y = go(5.0, 6.2) + .6 * NOW["p"]
        P.key(f, at=(-1.2 - .3 * go(0, 1), y, .25), face=PI + .15, **stride(1.2)); q = 1 if NOW["j"] == 0 else max(.02, 1 - 1.3 * NOW["p"]); dr[1].scale = (q, 1, 1); dr[1].location.x = -1.7 - .5 * (1 - q); dr[1].keyframe_insert("scale", frame=f); dr[1].keyframe_insert("location", frame=f)
        ride(c, f, (.6, -4.4, 1.6), (.4, -3.9, 1.7), (-.1, 4, 1.9), (-.1, 4, 2.0), 24, focus=(0, 4, 1.5), sh=1.2)
    return fr


def hide(d, T0):
    """somebody did not go home"""
    c = camera(2.2); P = elser(("flat", "hold")); TO = torch(); wd = wood("#8a5a30", .6, 5)
    plane((0, 1, 0), 8, 8, wood("#4a3020", .6, 6)); cube((0, 2.3, 1.6), (6, .1, 3.2), wood("#3a2a34", .7, 4), 0)
    for x, y, z, s in ((-.72, .35, .32, .62), (-.78, .45, .90, .52), (.86, 1.4, .4, .8), (.80, 1.5, 1.15, .7), (-.55, 1.7, .5, .9)):
        cube((x, y, z), (s, s * .9, s), wd, .02, (0, 0, .1 * x)); cube((x, y - s * .455, z), (s * .9, .02, s * .14), wood("#5a3a1e", .6, 5), .004, (0, 0, .1 * x))
    lights("#3f6ab0", 40, "#5a8aff", 150, "#ff8a4a", 110, "#141c36", .8, .8, 1.1); tl = light("AREA", (.25, -.35, .75), (0, .8, 1.2), 0, "#6ab0ff", .3); D_ = snow(2)
    def fr(f, t):
        k = go(0, 1); at = (.02, .85, 0); D_.key(f, env(t) * .25); tl.data.energy = 36 * k + 3; tl.data.keyframe_insert("energy", frame=f)
        M = T(.20, .42, .98) @ R(-.9 + .1 * k, 0, .25)
        P.key(f, at=at, face=.04, **KNEEL, **tool(TO, M @ T(0, -.08, 0) @ R(PI / 2, 0, 0) @ R(-PI / 2, 0, 0), f, "L"), handR=("c", -.26, -.24, 1.02), headr=(go(.22, -.02), go(.1, -.05), go(-.25, .05)), look=(go(-.5, .1), .1), **mix(dict(worry=.5, wide=.7, brow=(.4, .4)), dict(CALM, wide=.25, smile=.10), k))
        ride(c, f, (.15, -1.35, 1.10), (.05, -.95, 1.14), (.02, .8, 1.24), (.02, .8, 1.26), 32, focus=(0, .72, 1.2), sh=.7)
    return fr


def nook(torch_=True):
    """the foot of the pillar, open. he is on the floor beside it"""
    plane((0, 1, 0), 9, 9, wood("#5a3a22", .5, 7)); cr = pbr(CREAM, .85, bump=(7, .4, .02), var=.08); wd = wood("#7a4a26", .45, 5); y0 = 1.25; br = pbr("#a85a3a", .9, bump=(8, .8, .04), var=.3)
    cube((.78, y0 + .45, 2.85), (1.05, .95, 3.1), cr, .02); cube((.78, y0 + .45, 1.27), (1.18, 1.05, .08), wood("#5a3418", .45, 5), .02)
    cube((.32, y0 + .40, .62), (.20, 1.0, 1.24), wd, .015); cube((1.24, y0 + .40, .62), (.20, 1.0, 1.24), wd, .015); cube((.78, y0 + .40, .17), (.80, 1.0, .34), wd, .015); cube((.78, y0 + .40, 1.14), (.80, 1.0, .18), wd, .015); cube((.78, y0 + .85, .7), (.80, .1, .9), br, 0)
    r = np.random.default_rng(4)
    for k in range(26):  # broken brick round the hole
        a = r.uniform(0, 2 * PI); s = r.uniform(.05, .11); cube((.78 + .40 * math.cos(a), y0 + .02 + r.uniform(0, .2), .70 + .36 * math.sin(a)), (s, s * 1.4, s), br, .01, tuple(r.uniform(-1, 1, 3)))
    for k in range(34):
        s = r.uniform(.015, .06); cube((.70 + r.normal(0, .28), y0 - .28 + r.normal(0, .16), s * .4), (s, s, s * .8), br if k % 2 else cr, .005, tuple(r.uniform(-1, 1, 3)))
    o = cube((1.50, y0 - .02, .68), (.05, .70, .86), wood("#8f5a30", .45, 6), .01); o.rotation_euler.z = .75  # the little door he made
    cube((0, 6.2, 2.4), (14, .1, 5), pbr("#3a4a6a", .9), 0)
    for x in (-2.7, -.9, 2.9):
        window(x, 6.1, 2.2, 1.0, 2.3, c="#8fb8e8", e=1.8)
    for k in range(18):
        cube((-4.4 + k * .5, 3.8, .55), (.05, .05, .9), wood("#4a2c18", .5, 5), 0)
    cube((0, 3.8, 1.04), (9, .10, .08), wood("#4a2c18", .5, 5), .01)
    il = light("POINT", (.78, y0 + .35, .75), (0, 0, 0), 14, "#ffb060", .1)
    return y0


def dig(d, T0):
    """one hit, one beat. he waits for the building to make a noise, then he hits"""
    c = camera(3); y0 = nook(); P = elser(("hold", "hold")); H, C = hammer(), chisel(); TO = torch(); put(TO, T(.10, .55, .04) @ R(0, 0, 2.3), 1); S1 = Puffs(8, "#d8c4a4", 3); B_ = Bits(12, 3, .8); case = suitcase(); case.location = (-.95, 1.35, .44); case.rotation_euler = (0, 0, .7)
    lights("#6aa8ff", 85, "#7ab0ff", 330, "#ff9a50", 190, "#1a2648", .9, .9, .9); light("AREA", (.25, .35, .35), (.2, 1.0, 1.1), 30, "#6ab4ff", .25)
    def fr(f, t):
        w = swing(); J = NOW["J"]; tip = Vector((.70, y0 + .04, .74 + .06 * go(0, 1, -1, .5))); M = T(*(tip + Vector((-.16, -.20, .05)))) @ R(-.95, -.72, 0)
        CM = Matrix.Translation(tip) @ (tip - (tip + Vector((-.17, -.22, .06)))).to_track_quat("-Z", "Y").to_matrix().to_4x4() @ T(0, 0, .22 - .012 * J)
        top = CM @ Vector((0, 0, .09)); HM = strike(top, w); put(H, HM, f)
        P.key(f, at=(.02, .74, 0), face=1.25, **{**KNEEL, "hip": (0, 0, -.46)}, bend=(.20 - .06 * w, 0, .10 * w), **tool(C, CM, f, "L"), **rod(HM @ GRIP, "R"), poleR=(-.9, .2, -.7), headr=(.18 + .05 * J, go(.05, -.05, .08, 0), go(-.45, -.45, -1.25, -.45)), **mix(WORK, dict(wide=.6, worry=.5, brow=(.4, .4)), go(0, 0, 1, 0)))
        S1.key(f, NOW["s"], tuple(tip), reach=(-.4, -.5, .25), size=(.05, .20), life=.5, span=.04, spread=(.05, .05, .05), a=.4); B_.key(f, NOW["j"], tuple(tip), (-.5, -1.2, 1.2))
        ride(c, f, (-.85, -1.65, 1.15), (-.45, -1.35, 1.10), (.28, 1.0, .92), (.34, 1.0, .95), 29, focus=(.15, .8, 1.0), sh=1.1)
    return fr


def pillar(d, T0):
    """what the pillar is behind"""
    c = camera(5); hall(lamps=False, we=1.9, win="#8fbcf0"); lights("#8fb8ff", 260, "#7ab0ff", 700, "#ffb070", 260, "#2a3a66", .9, 3.5, 1.6); sp = light("SPOT", (0, .6, 5.2), (0, 3.0, 1.0), 1500, "#cfe4ff", .2, angle=.55, blend=.5)
    P = elser(("flat", "relax")); D_ = snow(4, 70, ((-2, .5, .3), (2, 4, 4.5)))
    def fr(f, t):
        k = go(0, 1, 1, 1); D_.key(f, env(t) * .3); P.key(f, at=(.66 + .22 * k, 4.05, .25), face=-.05 - .25 * k, bend=(.05, -.10 * k, 0), headr=(0, -.12 * k, go(.3, .1, .45, .0)), look=(go(0, 0, .5, 0), 0), handR=("c", -.26, -.16, 1.32), poleR=(-.8, .3, -.8), **mix(CALM, dict(COLD), go(0, 0, 0, 1)))
        ride(c, f, (1.5, -2.6, 1.9), (-.10, -.55, 1.45), (.1, 3.5, 1.55), (.12, 3.5, 1.62), 25, focus=(.4, 3.4, 1.4), sh=1.0)
    return fr


def out_(d, T0):
    """good morning. nothing to see"""
    c = camera(4); eurostreet("dawn", 5); lights("#ffe0b0", 520, "#ffb070", 700, "#8ab8ff", 480, "#a890a8", .8, 1.4, 1.2); P = elser(("fist", "relax"), cap=True); K = suitcase(); G = [german(1, ("relax", "relax")), officer(1, ("relax", "relax"))]; tr = Puffs(14, "#d8c4a4", 5); W_ = woman(("relax", "relax")); fg = Puffs(12, "#f0dcc8", 9)
    def fr(f, t):
        u = u_(); y = 2.9 - .42 * u; w = stride(1.0, 0, 1.0, arms=False); at = (-.12, y, 0)
        P.key(f, at=at, face=.05, **w, handR=("c", -.33, -.02, .80), handL=("c", .31, .05 * math.sin(u * PI), .90), headr=(go(.12, .05, .05, .02), 0, go(0, .5, -.05, 0)), look=(go(0, .6, 0, 0), 0), **mix(dict(TIRED, press=.3), dict(CALM, smile=.35), go(0, 0, 0, 1)))
        h = P.hw["R"].translation; put(K, T(h.x, h.y, h.z - .05) @ R(.05 * math.sin(u * PI), 0, .05), f); tr.key(f, .4 + NOW["t"] * .8, (h.x, h.y + .5, .22), reach=(.3, .9, .12), size=(.05, .22), life=1.6, spread=(.08, .4, .05), a=.45)
        for i, g in enumerate(G):
            g.key(f, at=((.95, 1.75)[i], 5.0 - .62 * u - .5 * i, 0), face=-.1, **stride(1.3, .25 * i), headr=(0, 0, go(0, -.6, -.9, -.2)), **COLD)
        W_.key(f, at=(-1.75, 5.2 - .3 * u, 0), face=.1, **stride(1.0, .4), **CALM); fg.key(f, 1 + NOW["t"] * .4, (0, 9, .4), reach=(4, 2, .5), size=(1.0, 2.2), life=6, spread=(2.5, 1.5, .2), a=.35)
        ride(c, f, (.25, -1.75, 1.05), (0, -1.35, 1.30), (.12, 2, 1.38), (.05, 1.6, 1.42), 28, focus=at[:2] + (1.4,), sh=.8)
    return fr


def beer(d, T0):
    """something falls into the general's beer"""
    c = camera(3.2); hall(we=.8, lamp_e=420, tables=False, col_=False, pod=False); lights("#ffd9a0", 330, "#ff9a4a", 560, "#ffcf80", 420, "#5a3a28", .8, 1.0, 1.3); O_ = [officer(0, ("hold", "relax")), officer(1, ("hold", "fist"))]; P = elser(("relax", "fist"), cap=True); m = [mug(1.15), mug(1.15)]; B_ = Bits(5, 3, .4); S1 = Puffs(5, "#e8d8b8", 4)
    cube((0, .52, .86), (2.0, .62, .07), wood("#a06a38", .45, 5), .02); cube((0, .24, .43), (1.94, .04, .82), linen("#4a6a9a"), .004); bd = cube((0, 0, 0), (.26, 2.6, .05), wood("#d9a860", .6, 6), .008); m3 = mug(1.15); m3.location = (.02, .50, .99); L2 = officer
    def fr(f, t):
        u = u_(); x = 1.9 - .95 * u
        P.key(f, at=(x, 2.7, 0), face=-PI / 2 + .12, **{**stride(1.6, 0, 1.0, arms=False)}, handL=("c", .20, -.10, 1.52), poleL=(1, .3, -.2), handR=("c", -.3, -.1, .9), headr=(0, 0, go(0, .6, .9, 0)), look=(go(0, .5, .5, 0), 0), **CALM); h = P.hw["L"].translation; put(bd, T(h.x + .1, h.y, h.z + .10) @ R(0, 0, PI / 2) @ R(.03 * math.sin(u * PI), 0, 0), f)
        s = go(0, 0, 1, 1)
        for i, o in enumerate(O_):
            q = s if i == 0 else go(1, 0, 0, 0); sd = (-1, 1)[i]; at = (sd * .46, 1.0, 0); p = mix_((-.20 if i == 0 else -.24, -.38, 1.20), (-.04, -.27, 1.40), q)
            o.key(f, at=at, face=-.16 * sd, **SITC, **hold_p(at, -.16 * sd, p, -.55 * q, m[i], f), handL=("c", .26, -.34, 1.04), headr=(go(0, .25, -.12, .06) if i == 0 else go(-.1, 0, .05, 0), 0, go(.35, .0, 0, .05) * (1 if i == 0 else -1.2)), look=(0, go(0, -.6, 0, 0) if i == 0 else 0), **(mix(dict(LAUGH), dict(brow=(.5, -.2), press=.4), go(0, 1, 1, 0)) if i == 0 else mix(dict(LAUGH), dict(wide=.7, brow=(.5, .5), press=.3), go(0, 0, 0, 1))))
        g = O_[0].hw["R"].translation; q = NOW["j"] == 1; B_.key(f, 1, (g.x, g.y - .05, g.z + .12), (0, -.2, 1.0)); S1.key(f, hitat(0) if NOW["j"] < 2 else -1, (g.x, g.y, 1.9), reach=(.05, .05, -.6), size=(.02, .07), life=1.0, spread=(.05, .03, .1), a=.7)
        ride(c, f, (.35, -1.65, 1.40), (-.05, -1.15, 1.40), (0, 1, 1.30), (-.12, 1, 1.30), 28, focus=(0, .9, 1.25), sh=.9)
    return fr


def hold_p(at, face, p, tilt, o, f, side="R"):
    """a mug held at p in front of a sitting body (its hips are lower), and drunk from"""
    M = T(at[0], at[1], at[2] - .42) @ R(0, 0, face) @ T(*p) @ R(tilt, 0, 0); put(o, M @ T(.0, 0, 0) @ R(0, 0, PI if side == "R" else 0), f)
    return {**rod(M @ T(-.10 if side == "R" else .10, 0, .02), side), "pole" + side: (-.7, .5, -.8) if side == "R" else (.7, .5, -.8)}


def eyes_(d, T0):
    """the fire is only in his eyes, so far"""
    c = camera(1.8); wall("#5a1c0c", "#120406", y=9, w=40, h=26, z=3, glow="#ff7a20", gx=0, gz=1.2, gr=3.4, mid=.35); P = elser(("relax", "relax")); lights("#ffe8d0", 130, "#ff5a18", 260, "#5a8aff", 240, "#2a2030", .7, .5, 1.6); E_ = Embers((0, 1.4, .8), 60, 2.0, spread=1.4); e2 = Embers((0, -.1, .9), 24, 1.6, spread=.7, seed=4); fl = light("AREA", (0, -1.6, 1.0), (0, .3, 1.6), 0, "#ff6a20", .8)
    def fr(f, t):
        g = T0 + env(t); E_.key(f, g); e2.key(f, g); fl.data.energy = 10 + 60 * NOW["J"]; fl.data.keyframe_insert("energy", frame=f)
        P.key(f, at=(0, .4, 0), face=.02, headr=(go(.22, .10, .02, -.03), go(.06, -.05, .04, 0), go(-.22, .14, -.06, 0)), look=(go(-.4, .4, 0, 0), go(-.3, 0, .1, .1)), blink=go(1, 0, 0, 0), **mix(dict(SAD), dict(COLD, wide=.35), go(0, .3, .7, 1)))
        ride(c, f, (.10, -1.35, 1.56), (0, -.72, 1.60), (0, .4, 1.60), (0, .4, 1.62), 38, focus=(0, .26, 1.62), sh=1.0)
    return fr


def him(d, T0):
    """from behind. the pillar is behind us"""
    c = camera(4); cube((0, 8.5, 2.6), (13, .1, 5.4), pbr("#4a1a16", .9), 0); plane((0, 3, 0), 13, 14, wood("#4a2c1c", .5, 6)); L1 = Lamps(((0, 4.2, 3.9), (-2.8, 6.2, 3.9), (2.8, 6.2, 3.9)), 200, .7)
    for x in (-3.6, -1.2, 1.2, 3.6):
        cube((x, 8.40, 3.1), (.9, .05, 3.2), linen("#a81f1c"), .01)
    M_ = Mass((-3.3, 3.3), (2.7, 7.2), 9, 6, 3, face=0.0); H = dictator(); podium((0, .22, .62)); cube((0, -.2, .31), (3.4, 2.6, .62), wood("#5a3418", .45, 6), .02); lights("#ff9a50", 50, "#ffb060", 900, "#ff5a28", 800, "#3a1410", .7, .2, 2.0); O_ = [officer(0, ("relax", "relax")), officer(1, ("relax", "relax"))]
    def fr(f, t):
        L1.key(f, 1.0); M_.key(f, 1.2); arm = go(0, 1, 0, 1)
        H.key(f, at=(0, -.28, .62), face=PI, bend=(go(-.05, .12, -.05, .14), 0, go(0, .2, -.2, .1)), handR=("c", *mix_((-.30, -.36, 1.06), (-.32, -.34, 1.42), arm)), handL=("c", *mix_((.32, -.34, 1.40), (.28, -.38, 1.08), arm)), poleR=(-1, .4, -.4), poleL=(1, .4, -.4), headr=(.06 * NOW["J"], go(.05, -.08, .08, -.05), go(.0, .35, -.35, .10)), **RAGE_)
        for i, o in enumerate(O_):
            o.key(f, at=((-1.25, 1.25)[i], .0, .62), face=PI + (.15, -.15)[i], handR=("c", -.1, .22, .95), handL=("c", .1, .22, .95), headr=(0, 0, go(0, .3, 0, -.3)), **COLD)
        ride(c, f, (.75, -3.1, 1.15), (.25, -2.45, 1.45), (0, 1.5, 2.05), (0, 1.5, 2.15), 26, focus=(0, -.3, 2.1), sh=1.2)
    return fr


def cheer(d, T0):
    c = camera(5); cube((0, 8.5, 2.6), (13, .1, 5.4), pbr("#6a2218", .9), 0); plane((0, 3, 0), 13, 14, wood("#4a2c1c", .5, 6)); L1 = Lamps(((0, 3.6, 3.7), (-2.6, 6, 3.7), (2.6, 6, 3.7)), 260, .7); M_ = Mass((-2.9, 2.9), (3.4, 7.0), 8, 5, 5); lights("#ffd090", 420, "#ff8a3a", 700, "#ffb050", 600, "#4a2018", .8, 1.6, 1.4)
    G = [waiter(("fist", "hold")), german(1, ("hold", "fist"), helmet_=False), german(3, ("fist", "hold"), helmet_=False)]; mm = [mug(1.1) for _ in G]
    def fr(f, t):
        L1.key(f, 1.0); M_.key(f, 1.6)
        for i, p in enumerate(G):
            at = ((-.78, .72, .0)[i], (1.5, 1.6, 2.4)[i], .05 * NOW["J"]); q = (NOW["k"] + i) % 2; k = NOW["e"] if q else 1 - NOW["e"]; M = T(*at) @ R(0, 0, (.15, -.15, 0)[i]) @ T(-.34, -.16, 1.62 + .20 * k) @ R(0, -.25 + .2 * k, 0); put(mm[i], M @ T(0, 0, 0) @ R(0, 0, PI), f)
            p.key(f, at=at, face=(.15, -.15, 0)[i], **rod(M @ T(-.10, 0, .02), "R"), poleR=(-1, .4, -.4), handL=("c", .34, -.12, 1.52 + .16 * (1 - k)), poleL=(1, .4, -.4), headr=(-.10 - .1 * k, .10 * (1 if q else -1), 0), bend=(-.05, .06 * (1 if q else -1), 0), **LAUGH)
        ride(c, f, (.2, -1.7, 1.25), (0, -1.35, 1.35), (0, 1.6, 1.55), (0, 1.6, 1.62), 26, focus=(0, 1.4, 1.5), sh=1.4)
    return fr


def bench(night_=True):
    """his room: a table, tools on the wall, a window"""
    plane((0, 1, 0), 9, 9, wood("#5a3a22", .6, 6)); cube((0, 2.6, 1.7), (7, .1, 3.4), pbr("#3a5a72" if night_ else "#c8a878", .9, bump=(5, .3, .01), var=.1), 0); window(-1.05, 2.52, 1.85, .9, 1.25, c="#5a86c8" if night_ else "#ffe0b0", e=1.4 if night_ else 3.0); wd = wood("#a06a38", .5, 5)
    cube((0, .42, .84), (2.1, .85, .08), wd, .015); cube((.75, 2.50, 1.75), (1.3, .05, 1.0), wood("#7a4a26", .6, 5), .01)
    for i, x in enumerate((.30, .52, .76, .98, 1.20)):
        cyl((x, 2.42, 1.45), (x, 2.42, 1.80), .014, wood("#d9a441", .5, 6), 10); cube((x, 2.42, 1.86 + .03 * (i % 2)), ((.13, .05, .16, .05, .12)[i], .03, (.05, .22, .04, .18, .06)[i]), STEEL(), .005)


def build(d, T0):
    c = camera(2.8); bench(); P = elser(("hold", "point")); K = Machine(.66); G_ = cog(.075, 12); lights("#ffd090", 170, "#ff9a4a", 330, "#5a9aff", 300, "#1c2a44", .8, .8, 1.2); pendant((.1, .5, 2.15), 1.4, 46, "#ffc070", .20)
    def fr(f, t):
        K.key(f, T(.06, .22, 1.085) @ R(-.18, 0, -.10), 7 + 3 * u_(), .9 * u_(), 15 * u_()); k = go(0, 1); M = T(-.30 + .26 * k, .02 - .02 * k, 1.38 - .08 * k); put(G_, M @ R(0, 1.2 * u_(), 0), f)
        P.key(f, at=(0, .98, 0), face=0, bend=(.22, 0, 0), **rod(M @ T(-.06, .02, 0) @ R(0, PI / 2, 0), "R"), poleR=(-1, .3, -.6), handL=Vector((.42, .30, 1.10)), poleL=(1, .3, -.6), headr=(.22, go(.06, -.05), go(.1, -.05)), look=(0, -.3), **WORK)
        ride(c, f, (.35, -1.55, 1.52), (.10, -1.20, 1.50), (0, .6, 1.42), (0, .6, 1.42), 31, focus=(0, .55, 1.4), sh=1.2)
    return fr


# ================================================================================================ the drop
def warsky(seed=2):
    eurostreet("war", seed); lights("#ffcf98", 620, "#ff6a20", 950, "#ff9a3a", 760, "#4a2018", .85, 2.6, 1.2)


def tanks_(d, T0):
    c = camera(6); warsky(2); K = [Tank("#5a625e", True, seed=2, load=False), Tank("#4e564e", True, seed=3, load=False)]; X_ = [Blast((-2.2, 7.5, 1.2), 1.7, 13, 3, e=1100), Blast((2.0, 5.0, .4), 1.4, 13, 4, e=900)]; G = [german(0, ("flat", "flat")), german(2, ("flat", "flat"))]
    def fr(f, t):
        u = u_(); y = 5.6 - .62 * u; K[0].key(f, T(-.35, y, 0) @ R(0, 0, .10), 1.0 * u, go(-.45, .35, .35, -.30), -.06, hitat((0, 1, 1, 3)[NOW["j"]]), .05 * NOW["J"], dusty=.8, now=.8 + t); K[1].key(f, T(1.5, y + 5.6, 0), 1.0 * u, .1, -.05, hitat(2) if NOW["j"] >= 2 else 99, .04 * NOW["J"])
        X_[0].key(f, at_(0 if NOW["j"] < 2 else 2)); X_[1].key(f, at_(1 if NOW["j"] < 3 else 3))
        for i, g in enumerate(G):
            runner(g, f, T0 + env(t), ((-1.75, 1.75)[i], 4.6 - 1.2 * u + .5 * i, 0), 0, 2.4, .8, .4 * i, **YELL)
        ride(c, f, (.4, -2.4, .75), (.1, -2.0, .85), (0, 3, 1.55), (0, 3, 1.70), 25, focus=(0, 2.5, 1.2), sh=1.6)
    return fr


def planes(d, T0):
    c = camera(8); wall("#c0421a", "#1c0a14", y=70, w=170, h=100, z=22, glow="#ffb040", gx=0, gz=10, gr=18, mid=.4); world("#5a2a20", .9); light("SUN", (-3, -4, 6), (0, 0, 0), 3.0, "#ffd0a0", .05); light("AREA", (0, 4, .5), (0, 10, 8), 3800, "#ff7a30", 6)
    A_ = [bomber(("#5a626a", "#4e565c", "#666c70")[i % 3]) for i in range(5)]; B_ = [bundle([lathe([(0, -.5), (.14, -.4), (.16, .1), (.05, .45), (0, .5)], pbr("#2a2c30", .4, .4), seg=18), cube((0, 0, .45), (.34, .02, .2), pbr("#2a2c30", .4), 0), cube((0, 0, .45), (.02, .34, .2), pbr("#2a2c30", .4), 0)], "bmb") for _ in range(9)]; X_ = Blast((0, 13, .5), 3.4, 15, 3, e=4000)
    plane((0, 20, -1), 80, 60, pbr("#2a1612", .9, bump=(2, .5, .05)))
    for k in range(9):
        house((-12 + k * 3, 20, -1), 2.9, 5 + (k * 7 % 3), 0, "#4a2820", k, "#ff9a3a", .3, k % 3, ws=2.0)
    def fr(f, t):
        u = NOW["j"] + NOW["p"] * .8 + .2 * NOW["e"]
        for i, (e, pr) in enumerate(A_):
            x, y, z = ((0, 15, 9.2), (-6.2, 19, 10.6), (6.2, 19, 10.6), (-11, 24, 12), (11, 24, 12))[i]; put(e, T(x, y - 5.5 * u, z + .10 * NOW["J"]) @ R(.06, .05 * math.sin(3 * t + i), 0), f)
            for p in pr:
                put(p, T(*p.location) @ R(0, 2.4 * f, 0), f)
        for i, b in enumerate(B_):
            a = max(0, hitat(.0) + BEAT * u * 0 + (NOW["f"] / 24) - .09 * (i % 3)); x = (0, -6.2, 6.2)[i // 3]; put(b, T(x + .3 * (i % 3 - 1), (13, 17, 17)[i // 3] - 2 * a - .8 * (i % 3), (8.6, 10, 10)[i // 3] - 7.5 * a * a - 1.0 * a) @ R(-.3 - .5 * a, 0, 0) @ R(PI, 0, 0), f)
        X_.key(f, at_(1)); ride(c, f, (.6, -2, .9), (0, -1.6, 1.0), (0, 13, 6.4), (0, 13, 6.0), 26, focus=(0, 13, 7), sh=2.2)
    return fr


def fall1(d, T0):
    c = camera(6); warsky(6); h = house((0, 8.2, 0), 5.0, 7.0, 0, "#8a4a34", 3, "#ff8a2a", 1.0, 0, ws=1.6); X_ = [Blast((-1.2, 7.4, 2.2), 1.9, 14, 1, e=1400, rocks=26), Blast((1.4, 7.2, 4.0), 2.3, 15, 2, e=1700, rocks=30), Blast((0, 6.8, .8), 1.6, 13, 5, e=1100)]
    F_ = [woman(("flat", "flat")), kid(("flat", "flat")), grandpa(("flat", "flat"))]
    def fr(f, t):
        X_[0].key(f, at_(0)); X_[1].key(f, at_(1)); X_[2].key(f, at_(.5))
        for i, p in enumerate(F_):
            runner(p, f, T0 + env(t), ((-.55, .15, .95)[i], (3.6, 3.3, 4.2)[i] - 1.0 * u_(), 0), (.05, 0, -.1)[i], 2.6, .8, .3 * i, **FEAR_)
        ride(c, f, (0, -2.0, 1.05), (0, -1.7, 1.0), (0, 4, 1.75), (0, 4, 1.80), 26, focus=(0, 2.4, 1.2), sh=1.9)
    return fr


def fall2(d, T0):
    c = camera(6); warsky(9); K = [Truck("#4a524a"), Truck("#4a524a", seed=2)]; G = [german(i, ("relax", "relax")) for i in range(4)]; X_ = Blast((2.4, 8.5, 2.5), 2.2, 14, 4, e=1500); E_ = Embers((0, 3, .3), 60, 3.0, spread=2.4)
    def fr(f, t):
        u = u_(); E_.key(f, T0 + env(t)); X_.key(f, at_(1)); K[0].key(f, T(1.25, 7.0 - 1.1 * u, .03 * NOW["J"]), 1.1 * u); K[1].key(f, T(1.35, 13.5 - 1.1 * u, 0), 1.1 * u)
        for i, g in enumerate(G):
            g.key(f, at=((-1.35, -.55)[i % 2], 3.3 + 1.2 * (i // 2) - .7 * u, .03 * NOW["J"]), face=0, **stride(1.7, 0, 1.25), **dict(COLD))
        ride(c, f, (.35, -1.9, .65), (.1, -1.5, .75), (-.1, 3, 1.55), (-.1, 3, 1.62), 25, focus=(-.6, 2.2, 1.3), sh=1.7)
    return fr


def fast(d, T0):
    """four nights in four beats"""
    c = camera(3); y0 = nook(); P = elser(("hold", "hold")); H, C = hammer(), chisel(); K = Machine(.74); G_ = cog(.10, 14); saw = bundle([cube((0, -.28, 0), (.006, .56, .11), STEEL(), .002), cube((0, .06, 0), (.03, .14, .12), wood("#b07a44", .5, 6), .01)], "saw"); bd = cube((.42, .55, .52), (.9, .16, .05), wood("#d9a860", .6, 6), .006); tr_ = cube((.42, .55, .25), (.10, .3, .5), wood("#5a3a1e", .6, 5), .01)
    S1 = Puffs(8, "#d8c4a4", 3); B_ = Bits(14, 6, .9); kl = lights("#ffb860", 150, "#5a9aff", 420, "#ff7a3a", 340, "#1a2648", .9, .9, .9); FAR = T(0, 0, -9)
    def fr(f, t):
        j = NOW["j"]; J = NOW["J"]; w = swing(); side = (0, -1, .8, 0)[j]; tip = Vector((.72, y0 + .05, .74)); q = math.sin(NOW["t"] * 26)
        put(bd, T(.42, .55, .52) if j == 1 else FAR, f); put(tr_, T(.42, .55, .25) if j == 1 else FAR, f); base = dict(at=(.0, .80, 0), face=1.0, **{**KNEEL, "hip": (0, 0, -.46)})
        if j in (0, 3):
            CM = Matrix.Translation(tip) @ (Vector((.17, .22, -.06))).to_track_quat("-Z", "Y").to_matrix().to_4x4() @ T(0, 0, .22 - .012 * J); top = CM @ Vector((0, 0, .09)); n = (NOW["f"] % 5) / 5; w = min(1, n * 1.8) if n < .7 else 1 - (n - .7) / .3
            HM = strike(top, w); put(H, HM, f); P.key(f, **base, bend=(.24, 0, .1 * w), **tool(C, CM, f, "L"), **rod(HM @ GRIP, "R"), poleR=(-.9, .2, -.7), headr=(.18, 0, -.5), **dict(WORK, open=.15 if j == 3 else 0)); put(K, FAR, f) if False else K.key(f, FAR); put(G_, FAR, f); put(saw, FAR, f)
        elif j == 1:
            M = T(.38, .48 + .10 * q, .66) @ R(.35, 0, 0); put(H, FAR, f); put(C, FAR, f); K.key(f, FAR); put(G_, FAR, f); put(saw, M, f)
            P.key(f, at=(.38, 1.12, 0), face=0, **{**KNEEL, "hip": (0, 0, -.40)}, bend=(.30, 0, 0), handR=M @ Vector((-.02, .10, .06)), poleR=(-1, .4, -.4), handL=Vector((.66, .62, .62)), poleL=(1, .3, -.4), headr=(.20, .1, 0), **WORK)
        else:
            put(H, FAR, f); put(C, FAR, f); put(saw, FAR, f); K.key(f, T(.70, y0 - .16, .74) @ R(0, 0, .0), 8, 3 * NOW["t"] * 4, f); M = T(.42, y0 - .36, 1.02); put(G_, M @ R(0, 9 * NOW["t"], 0), f); P.key(f, **base, bend=(.18, 0, 0), **rod(M @ T(-.10, 0, 0) @ R(0, PI / 2, 0), "R"), poleR=(-1, .3, -.6), handL=Vector((.40, .86, .60)), headr=(.10, .05, -.5), **dict(WORK, squint=.6))
        S1.key(f, NOW["s"], tuple(tip) if j != 1 else (.42, .5, .5), reach=(-.4, -.5, .25), size=(.05, .22), life=.5, span=.04, spread=(.05, .05, .05), a=.45); B_.key(f, j, tuple(tip) if j != 1 else (.42, .45, .5), (-.4, -1.2, 1.4))
        A = ((-.8, -1.5, 1.1), (.55, -1.55, 1.25), (-.35, -1.25, 1.35), (-.6, -1.2, .85))[j]; tg = ((.3, 1, .95), (.40, 1, .98), (.42, 1, 1.0), (.32, 1, .98))[j]; z = .22 * NOW["p"]; p = Vector(A).lerp(Vector(tg), .06 + z * .4)
        cam_key(c, f, tuple(p + Vector((0, 0, .03 * J))), tuple(Vector(tg) + Vector((0, 0, .06 * J * math.cos(50 * NOW["s"])))), 29, focus=(.2, .85, 1.0), roll=(.03, -.03, .04, -.04)[j], hand=.3, seed=j)
    return fr


def clocks(d, T0):
    """the machine, very close. the wheels move on the beat"""
    c = camera(2.4); wall("#6a2a14", "#0e0608", y=6, w=30, h=20, z=1.2, glow="#ff8a30", gx=0, gz=1.2, gr=2.2, mid=.35); K = Machine(1.36); lights("#ffe0b0", 150, "#ff7a2a", 230, "#4a9aff", 230, "#3a2a30", .9, .3, 1.2); cube((0, .4, .62), (5, 3, .1), wood("#7a4a26", .4, 5), .01); D_ = snow(5, 50, ((-1, -.6, .6), (1, 1, 2.4)), ("#ffd890", "#d9a441"), .005)
    def fr(f, t):
        u = u_(); D_.key(f, env(t) * .3); K.key(f, T(0, .2, 1.155 + .012 * NOW["J"]) @ R(0, 0, go(.25, -.12, .10, 0)), go(5, 10, 15, 20), .9 * u, 15 * u)
        ride(c, f, (-.55, -1.55, 1.40), (.05, -1.25, 1.18), (-.12, .2, 1.30), (0, .2, 1.36), 33, focus=(0, .02, 1.2), sh=1.0)
    return fr


def shut(d, T0):
    """the last night. he closes the little door"""
    c = camera(3); y0 = nook(); K = Machine(.78); K.key(1, T(.78, y0 + .16, .70), 0); K.key(20, T(.78, y0 + .16, .70), 0); dr = cube((0, 0, 0), (.80, .045, .84), wood("#8f5a30", .45, 6), .012); P = elser(("flat", "relax"), cap=True); lights("#ffc070", 110, "#7ab0ff", 330, "#ff9a50", 190, "#1a2648", .9, .9, .9); S1 = Puffs(8, "#d8c4a4", 6)
    def fr(f, t):
        a = 1.5 * (1 - go(.25, 1)); K.key(f, T(.78, y0 + .16, .70), 0, u_(), 15 * u_()); H = T(1.19, y0 - .07, .72) @ R(0, 0, a) @ T(-.41, 0, 0); put(dr, H, f); S1.key(f, hitat(1), (.8, y0 - .15, .35), reach=(.8, -.3, .2), size=(.04, .12), life=.6, spread=(.3, .02, .3), a=.22)
        h = H @ Vector((-.28, -.06, .10)); P.key(f, at=(.0, .72, 0), face=.95, **{**KNEEL, "hip": (0, 0, -.46)}, handR=h, rotR=hand_m("R", (.75, .65, .1), (.6, -.7, 0)) if False else None, poleR=(-1, .3, -.6), handL=("c", .26, -.2, 1.0), headr=(.12, 0, go(-.4, -.75)), **mix(WORK, CALM, go(0, 1)))
        ride(c, f, (-.75, -1.45, 1.15), (-.55, -1.25, 1.12), (.36, 1, .95), (.36, 1, .97), 29, focus=(.3, .9, .9), sh=1.4)
    return fr


def cars(d, T0):
    """he arrives. fog comes with him"""
    c = camera(5); eurostreet("night", 7); lights("#ffd8a0", 420, "#ff9a4a", 640, "#5a9aff", 700, "#22304e", .85, 2.0, 1.2); K = [Limo(), Limo()]; G = [german(1, ("relax", "relax")), german(2, ("relax", "relax")), german(3, ("relax", "relax")), german(0, ("relax", "relax"))]; fg = Puffs(16, "#a8c0dc", 9)
    def fr(f, t):
        u = u_(); K[0].key(f, T(-.1, 5.6 - 1.5 * u, .02 * NOW["J"]), 1.5 * u); K[1].key(f, T(.1, 11.5 - 1.5 * u, 0), 1.5 * u)
        for i, g in enumerate(G):
            sd = -1 if i % 2 == 0 else 1; g.key(f, at=(sd * 1.65, 2.6 + 2.0 * (i // 2), 0), face=-sd * (.9 - .5 * go(0, 1)), handR=("c", -.20, -.02, .92), handL=("c", .20, -.02, .92), shrug=.4 * NOW["J"], **COLD)
        fg.key(f, 1.2 + NOW["t"] * .5, (0, 6.5, .35), reach=(3.5, 2.0, .7), size=(.8, 1.9), life=5, spread=(2.4, 2.4, .2), a=.42)
        ride(c, f, (.45, -1.9, .85), (.2, -1.6, .95), (0, 3, 1.35), (0, 3, 1.42), 26, focus=(0, 3.0, 1.0), sh=1.3)
    return fr


def talk(d, T0):
    """he looks at his watch. there is fog in every window"""
    c = camera(4.5); L1 = hall(lamp_e=330, win="#b8c8d8", we=1.5, clock=2, tables=False); lights("#ffd9a0", 520, "#ffb060", 760, "#ff7a3a", 520, "#4a2a20", .8, 3.0, 1.6); H = dictator(); O_ = [officer(0, ("relax", "hold")), officer(1, ("relax", "relax"))]; V_ = [german(1, ("relax", "relax"), helmet_=False), waiter(), german(3, ("relax", "relax"), helmet_=False)]
    for x in (-1.9, 1.9):
        cube((x, 8.9, 3.6), (.8, .05, 3.2), linen("#a81f1c"), .01)
    def fr(f, t):
        L1.key(f, 1.0); a = go(0, 1)
        for i, v in enumerate(V_):
            v.key(f, at=((-.62, .16, .78)[i], (.75, .55, .85)[i], -.42), face=PI, headr=(.05 * NOW["J"], .05 * (1 if (i + NOW["k"]) % 2 else -1), 0), **CALM)
        H.key(f, at=(0, 3.06, .43), face=0, bend=(go(.05, .16), 0, go(-.15, .1)), handR=("c", *mix_((-.34, -.32, 1.46), (-.22, -.44, 1.22), a)), handL=("c", .28, -.40, 1.12), poleR=(-1, .4, -.4), poleL=(1, .4, -.4), headr=(.10 * NOW["J"], go(.06, -.08), go(-.25, .2)), **RAGE_)
        for i, o in enumerate(O_):
            o.key(f, at=((-1.15, 1.2)[i], 3.5, .25), face=(.15, -.2)[i], handR=("c", -.16, -.05, .95), handL=("c", *((.10, -.34, 1.26) if i == 0 else (.16, -.05, .95))), poleL=(1, .2, -.5), headr=((.30, 0, .1) if i == 0 else (0, 0, go(.0, .5))), look=((0, -.4) if i == 0 else (0, 0)), **(dict(worry=.6, brow=(.4, .4), press=.3) if i == 0 else COLD))
        ride(c, f, (.45, -1.5, 1.60), (.12, -1.0, 1.62), (0, 3, 1.86), (0, 3, 1.92), 31, focus=(0, 3, 1.8), sh=1.1)
    return fr


def ticking(d, T0):
    """inside the pillar, one hand's breadth behind his back"""
    c = camera(2.2); K = Machine(1.35); br = pbr("#8a4a30", .9, bump=(8, .8, .04), var=.3); cube((0, .75, 1.2), (3, .1, 3), br, 0); r = np.random.default_rng(2)
    for k in range(70):
        a = r.uniform(0, 2 * PI); q = r.uniform(.74, 1.15); s = r.uniform(.10, .24); cube((q * 1.05 * math.cos(a), -.05 + r.uniform(-.2, .3), 1.2 + q * 1.15 * math.sin(a)), (s * 1.6, s, s), br, .02, tuple(r.uniform(-.5, .5, 3)))
    lights("#ffd0a0", 80, "#ff5a28", 90, "#5a8aff", 90, "#2a1a20", .8, .2, 1.2); fl = light("AREA", (0, -1.2, 1.7), (0, .2, 1.2), 0, "#ff4a20", .5); D_ = snow(5, 60, ((-1, -.7, .6), (1, .6, 2.2)), ("#d8c4a4", "#a88a68"), .006)
    def fr(f, t):
        u = u_(); fl.data.energy = 8 + 46 * NOW["J"]; fl.data.keyframe_insert("energy", frame=f); D_.key(f, env(t) * .6); K.key(f, T(0, .22, 1.18 + .02 * NOW["J"]) @ R(0, .015 * (1 if NOW["k"] % 2 else -1), 0), go(18, 19.5), .9 * u, 30 + 15 * u); ride(c, f, (.12, -1.5, 1.24), (0, -1.05, 1.20), (0, .2, 1.30), (0, .2, 1.32), 32, focus=(0, .0, 1.2), sh=1.7)
    return fr


def boom(d, T0):
    c = camera(6); L1 = hall(lamp_e=120, tables=False, col_=False, pod=False, we=1.2); lights("#ffcf98", 380, "#ff5a18", 1100, "#ff8a30", 900, "#4a1c10", .9, 3.0, 1.6); column(0, 4.6, drape=False); X_ = [Blast((0, 3.7, 1.7), 2.3, 17, 3, e=2400, rocks=40, up=1.0), Blast((-1.6, 4.0, 3.4), 2.0, 14, 5, e=1500, rocks=26), Blast((1.6, 4.0, 3.6), 2.0, 14, 6, e=1500, rocks=26), Blast((0, 3.4, 4.2), 2.6, 16, 7, e=1900, rocks=34)]
    wd = [Chunks(22, wood(("#7a4a26", "#a06a38")[i], .6, 5), (.06, .30), 11 + i) for i in range(2)]; ch = Chunks(30, pbr(CREAM, .9), (.05, .26), 21)
    def fr(f, t):
        L1.key(f, 1 if NOW["f"] < 2 else 0)
        for x, b in zip(X_, (0, .5, .75, 1)):
            x.key(f, at_(b))
        a = at_(0); wd[0].key(f, a, (0, 3.2, 1.2), (0, -5.5, 3.0), spread=.4, vs=3.4); wd[1].key(f, at_(1), (0, 3.4, 3.6), (0, -4.0, 1.0), spread=1.2, vs=3.0); ch.key(f, a, (0, 3.4, 2.2), (0, -5.0, 2.4), spread=.5, vs=3.6)
        ride(c, f, (.2, -2.9, 1.35), (0, -3.3, 1.30), (0, 3, 2.15), (0, 3, 2.25), 25, focus=(0, 3, 2), sh=3.2)
    return fr


class Beams:
    """the ceiling, coming down in pieces"""

    def __init__(self, n=14, seed=1, box_=((-2.4, 1.6), (2.4, 6.0)), z=5.4):
        r = np.random.default_rng(seed); (x0, y0), (x1, y1) = box_; self.P = []
        for i in range(n):
            big = i % 3 != 0; o = cube((0, 0, 0), (r.uniform(1.4, 3.0), .20, .26) if big else (r.uniform(.6, 1.2), r.uniform(.5, .9), .08), wood("#5a3418", .6, 5) if big else pbr(CREAM, .9, bump=(6, .4, .02)), .015)
            self.P.append((o, Vector((r.uniform(x0, x1), r.uniform(y0, y1), z)), r.uniform(-.7, .7, 3), r.uniform(0, .35), r.uniform(.10, .75), r.uniform(-1.2, 1.2)))

    def key(self, f, a):
        for o, p, rt, dl, zz, yaw in self.P:
            q = max(0, a - dl); z = max(zz, p.z - 9.0 * q * q); k = min(1, (p.z - z) / (p.z - zz)); put(o, T(p.x, p.y, z) @ R(rt[0] * k * 1.1, rt[1] * k * .8, yaw * (.3 + .7 * k)), f)


def roof(d, T0):
    c = camera(6); L1 = hall(lamp_e=1, tables=False, col_=False, we=1.0); lights("#ffc890", 460, "#ff5a18", 900, "#5a9aff", 520, "#3a1c18", .9, 3.0, 1.4); B1, B2 = Beams(13, 2), Beams(12, 5); S1 = [Puffs(16, "#a88a70", 3 + i) for i in range(2)]; X_ = Blast((0, 4.6, 1.0), 1.6, 13, 8, e=900, rocks=20); ch = Chunks(34, pbr(CREAM, .9), (.05, .24), 5)
    def fr(f, t):
        L1.key(f, 0); a = NOW["f"] / 24; B1.key(f, a * 1.3 + .22); B2.key(f, a * 1.3 - .16); X_.key(f, a + .25); ch.key(f, a, (0, 3.6, 4.6), (0, -.6, -2.0), spread=1.6, vs=1.6)
        for i, s in enumerate(S1):
            s.key(f, a - .22 - .36 * i, (0, 3.0 - .5 * i, .3), reach=(3.2, -2.2, 1.2), size=(.5, 1.5), life=2.2, span=.12, spread=(1.8, 1.0, .2), a=.55)
        ride(c, f, (.1, -2.7, 1.25), (0, -3.0, 1.25), (0, 3, 1.95), (0, 3, 1.85), 25, focus=(0, 3, 1.5), sh=3.0)
    return fr


# ================================================================================================ except
def ruins(blue=True):
    hall(lamps=False, tables=False, col_=False, pod=False, win="#c0ccd8", we=1.6); B_ = Beams(20, 2, ((-2.6, 2.6), (2.6, 6.2))); B_.key(1, 9); B_.key(200, 9); r = np.random.default_rng(7); m = [pbr(CREAM, .9, bump=(6, .5, .02), var=.15), pbr("#a85a3a", .9, bump=(6, .5, .03), var=.2), wood("#5a3418", .6, 5)]
    for i in range(90):
        s = r.uniform(.08, .42); x, y = r.normal(0, 1.7), 3.9 + r.normal(0, .9); h = max(0, .55 - .16 * x * x - .15 * (y - 4) ** 2); cube((x, y, .25 + h * r.uniform(.3, 1) + s * .2), (s * r.uniform(.6, 1.6), s, s * .7), m[i % 3], s * .06, tuple(r.uniform(-.8, .8, 3)))
    lights("#ffd0a0", 300, "#ff8a4a", 620, "#6aa8ff", 720, "#38425e", .95, 2.8, 1.3); sp = light("SPOT", (1.0, 5.5, 8.0), (0, 3.2, .4), 2600, "#dcecff", .3, angle=.7, blend=.6)


def ruin(d, T0):
    """the podium, in two pieces"""
    c = camera(4.5); ruins(); p = podium((0, 0, 0)); put(p, T(-.25, 2.35, .42) @ R(-1.1, .25, .35), 1); D_ = snow(3, 110, ((-2.4, -.5, .2), (2.4, 5, 4.6)), ("#e8dcc4", "#b8a488"), .016); S1 = Puffs(16, "#a8988c", 5); dn = cube((.35, 2.6, 2.9), (.24, 3.4, .28), wood("#5a3418", .6, 5), .02); mk = mug(1.2)
    def fr(f, t):
        D_.key(f, env(t) * .9); S1.key(f, 1.2 + NOW["t"] * .5, (0, 4.0, .5), reach=(3.0, 1.0, 1.4), size=(.8, 1.9), life=6, spread=(2.2, 1.0, .3), a=.30); a = max(0, hitat(2)); z = max(.78, 5.2 - 9 * a * a) if hitat(2) >= 0 else 5.2; put(dn, T(.35, 2.9, z) @ R(.38 * (z < .8), .30, 1.2), f); put(mk, T(.75, 1.05, .10) @ R(0, PI / 2 + .1, go(0, .5, .9, 1.2)), f)
        ride(c, f, (.5, -1.9, 1.35), (.05, -1.15, 1.20), (0, 3, 1.15), (0, 3, 1.10), 26, focus=(0, 2.4, .8), sh=1.2)
    return fr


def gone(d, T0):
    """they lift the beam. there is nobody under it"""
    c = camera(4); ruins(); O_ = [officer(0, ("hold", "hold")), officer(1, ("hold", "hold")), german(1, ("fist", "relax"))]; bm = cube((0, 0, 0), (2.3, .24, .30), wood("#6a4020", .6, 5), .02); hd = light("SPOT", (0, -.6, 2.6), (0, 2.3, .4), 500, "#ffe8c0", .1, angle=.5, blend=.5); D_ = snow(3, 70, ((-2.4, -.5, .2), (2.4, 5, 4.6)), ("#e8dcc4", "#b8a488"), .014); hat = None
    def fr(f, t):
        D_.key(f, env(t) * .8); k = go(0, 1, 1, 1); z = .75 + .42 * k; M = T(0, 2.15, z); put(bm, M @ R(0, .03 * (1 if NOW["k"] % 2 else -1), 0), f)
        for i in (0, 1):
            sd = (-1, 1)[i]; O_[i].key(f, at=(sd * .92, 2.55, .2), face=-sd * .30, hip=(0, 0, -.22 * (1 - k)), bend=(.42 - .30 * k, 0, 0), handR=M @ Vector((sd * .92 - .20, .06, -.10)), handL=M @ Vector((sd * .92 + .20, .06, -.10)), poleR=(-1, .5, -.4), poleL=(1, .5, -.4), headr=(go(.1, .25, .20, -.02 if i == 0 else .05), 0, go(0, 0, 0, -sd * .55 if i else 0)), look=(0, go(0, -.6, -.6, 0)), **(mix(dict(TIGHT_), dict(wide=1.0, brow=(.9, .9), open=.35, worry=.7), go(0, 0, 1, 1))))
        O_[2].key(f, at=(.15, 3.5, .55), face=0, handR=("c", *go((-.3, -.1, .9), (-.3, -.1, .9), (-.03, -.24, 1.36), (-.03, -.24, 1.36))), poleR=(-1, .1, -1.2), headr=(go(.2, .3, .1, 0), 0, go(0, .3, -.3, 0)), **mix(dict(COLD), dict(FEAR_, open=.2), go(0, 0, 1, 1)))
        ride(c, f, (.30, -1.35, 1.55), (0, -.95, 1.52), (0, 2.4, 1.28), (0, 2.4, 1.34), 27, focus=(0, 2.3, 1.4), sh=1.0)
    return fr


TIGHT_ = dict(frown=.55, worry=-1.0, brow=(-.75, -.75), squint=.6, open=.25, grin=.6)


def fogged(d, T0):
    """a plane that isn't going anywhere"""
    c = camera(6); wall("#a8c0d4", "#5a7a9a", y=36, w=90, h=50, z=10, glow="#e8f0f4", gx=0, gz=4, gr=9, mid=.4); world("#90a8c0", .9); plane((0, 14, 0), 60, 60, pbr("#7a8a94", .5, bump=(2, .2, .02), var=.1)); light("SUN", (-3, -4, 6), (0, 3, 0), 1.4, "#fff0d8", .2); light("AREA", (3, 9, 4), (0, 5, 1), 900, "#ffe0b0", 3); light("AREA", (-3, -2, 3.5), (0, 3, 1), 260, "#e8f0ff", 2)
    e, pr = bomber("#7a8892"); e.location = (.3, 8.2, 1.95); e.rotation_euler = (.05, 0, .28); F_ = [Puffs(9, "#dce6ee", 3 + i) for i in range(3)]; G = [german(2, ("relax", "relax")), officer(1, ("point", "fist"))]
    for s in (-1, 1):
        for y in (1.5, 4.5, 7.5, 11):
            cyl((s * 2.6, y, 0), (s * 2.6, y, .22), .05, pbr("#23262c", .4), 12); o = ell_(.09, glow("#ffb040", 10)); o.location = (s * 2.6, y, .26)
        cyl((s * 1.75 * 0 + .3 + s * 1.2, 7.2, 0), (.3 + s * 1.2, 7.2, 1.5), .07, pbr("#23262c", .4), 12); lathe([(0, -.12), (.42, -.10), (.46, 0), (.42, .10), (0, .12)], pbr("#1a1a1e", .7), (.3 + s * 1.2, 7.2, .45), 28, (0, PI / 2, 0))
    def fr(f, t):
        for p in pr:
            put(p, T(*p.location) @ R(0, .25 * u_() * 0 + .5, 0), f)
        for i, q in enumerate(F_):
            q.key(f, 1.5 + NOW["t"] * .55, ((-2, 2.4, 0)[i], (6.0, 7.5, 3.6)[i], (.6, .9, .1)[i]), reach=((3.6, -3.6, 4.5)[i], -.8, .8), size=(.9, 2.3 if i < 2 else 1.2), life=7, spread=(2.6, 1.6, .4), a=(.55, .55, .35)[i])
        k = go(0, 1, 0, 1); s = go(0, 1); G[1].key(f, at=(.62, 2.6, 0), face=-.55, bend=(.10 * k, 0, 0), handR=("c", *mix_((-.30, -.20, 1.05), (-.16, -.40, 1.24), k)), handL=("c", *mix_((.32, -.12, 1.0), (.30, -.26, 1.14), k)), poleR=(-1, .3, -.5), poleL=(1, .3, -.5), headr=(.06 * NOW["J"], 0, go(.2, .5, .4, .2)), **RAGE_); G[0].key(f, at=(-.58, 2.7, 0), face=.40, handR=("c", *mix_((-.28, -.1, .95), (-.44, -.18, 1.22), s)), handL=("c", *mix_((.28, -.1, .95), (.44, -.18, 1.22), s)), poleR=(-1, .5, -.3), poleL=(1, .5, -.3), shrug=.6 * s, headr=(go(-.15, 0, 0, .1), .14 * s, go(-.4, .1, .2, .1)), **mix(dict(worry=.5, brow=(.3, .3), squint=.3, press=.3), dict(worry=.7, brow=(.8, .8), frown=.4), s))
        ride(c, f, (.2, -1.7, 1.2), (0, -1.3, 1.35), (0, 4, 1.45), (0, 4, 1.50), 27, focus=(0, 2.8, 1.5), sh=.6)
    return fr


def train(d, T0):
    """nine-oh-seven. he walks out of the only room that mattered"""
    c = camera(5); wall("#2a4a74", "#08101e", y=44, w=100, h=50, z=12, glow="#7aa8d0", gx=0, gz=4, gr=10, mid=.36); world("#2a3a58", .9); plane((0, 10, 0), 40, 50, pbr("#4a4e5c", .7, bump=(3, .3, .02))); cube((-2.1, 8, .28), (3.2, 40, .56), pbr("#a89c90", .8, bump=(5, .3, .02), var=.1), .03); cube((-.62, 8, .58), (.22, 40, .04), pbr("#f2e8cf", .6), 0)
    e, W_ = loco(); C2 = [coach(0, "#23354f") for _ in range(2)]; st = [Puffs(12, "#e8eef4", 4), Puffs(12, "#dce6ee", 7), Puffs(10, "#e8eef4", 9)]; D_ = Dial(.42, lum=1.6); cyl((-1.5, 3.4, .5), (-1.5, 3.4, 3.1), .06, pbr("#23262c", .4), 16); D_.key(1, T(-1.5, 3.3, 2.75), 20); D_.key(200, T(-1.5, 3.3, 2.75), 20)
    for s in (-1, 1):
        cube((1.35 + s * .75, 10, .06), (.09, 50, .12), STEEL(), .01)
    H, O_ = dictator(("fist", "relax")), officer(0, ("relax", "relax")); light("AREA", (-2.4, -1.6, 3.2), (-1.2, 3, 1.2), 420, "#ffd8a0", 1.2); light("AREA", (3, 6, 4), (-1, 3, 1.4), 700, "#ffb060", 1.6); light("AREA", (-4, 7, 3.6), (-1, 3, 1.4), 620, "#6aa8ff", 1.6); light("AREA", (1.4, -2.4, 2.2), (1.4, 3, 1.8), 260, "#ffe0b0", 1.0)
    def fr(f, t):
        u = u_(); put(e, T(1.35, 7.4 - .35 * go(0, 1), 0), f)
        for w, r in W_:
            put(w, T(*w.location) @ R(.35 * go(0, 1) / r, 0, 0), f)
        for i, q in enumerate(C2):
            put(q, T(1.35, 14.6 + 7.4 * i - .35 * go(0, 1), 0), f)
        st[0].key(f, hitat(0) + .2, (1.35, 4.3, 3.6), reach=(-.8, -.6, 2.4), size=(.4, 1.3), life=2.6, span=.5, spread=(.2, .2, .1), a=.55); st[1].key(f, hitat(1), (.6, 4.0, .4), reach=(-2.4, -1.6, .5), size=(.3, 1.0), life=1.7, span=.15, spread=(.2, .4, .1), a=.45); st[2].key(f, 1 + NOW["t"] * .6, (0, 10, 1.0), reach=(4, 1, 1), size=(1, 2.2), life=6, spread=(3, 2, .5), a=.35)
        H.key(f, at=(-.98, 3.0 + .42 * u, .56), face=PI - .1, **stride(1.4), headr=(.05, 0, go(0, .7)), **RAGE_ if False else dict(COLD)); O_.key(f, at=(-1.75, 3.6 + .42 * u, .56), face=PI - .05, **stride(1.4, .3), headr=(0, 0, go(0, -.6, 0, -.3)), **COLD)
        ride(c, f, (-.35, -1.6, 1.55), (-.15, -1.1, 1.65), (0, 4, 1.85), (.0, 4, 1.92), 25, focus=(-.7, 3.4, 1.8), sh=.8)
    return fr


def mins(d, T0):
    """nine oh seven. nine twenty"""
    c = camera(3); wall("#3a1a34", "#0a0410", y=8, w=40, h=26, z=2, glow="#c8502a", gx=0, gz=1.6, gr=3.4, mid=.35); D_ = Dial(.60, sec=True); world("#2a1c30", .8); lights("#ffe8c8", 260, "#ff7a2a", 380, "#5a8aff", 380, "#3a2c40", .9, .5, 1.5); G_ = [(cog(.55, 18, .05), (-.85, 1.1, .75), 1), (cog(.40, 14, .05), (.85, 1.2, 2.25), -1.4), (cog(.30, 12, .05), (.80, 1.0, .70), 1.8)]; S1 = snow(5, 50, ((-1.2, -.6, .4), (1.2, 1.2, 2.6)), ("#ffd890", "#c8b48c"), .006)
    def fr(f, t):
        u = u_(); S1.key(f, env(t) * .3); D_.key(f, T(0, .5, 1.42 + .02 * NOW["J"]) @ R(0, 0, go(.15, -.10, .08, 0)), go(7, 11, 15, 20), 60 * (NOW["e"] if NOW["j"] else 0))
        for o, p, k in G_:
            put(o, T(*p) @ R(0, .5 * k * u, 0), f)
        ride(c, f, (.12, -2.0, 1.42), (0, -1.55, 1.42), (0, .5, 1.62), (0, .5, 1.62), 30, focus=(0, .4, 1.4), sh=1.0)
    return fr


def eight(d, T0):
    """eight candles. one of them was a waitress"""
    c = camera(2.6); wall("#1c2a4a", "#04060e", y=8, w=40, h=26, z=2, glow="#4a6aa0", gx=0, gz=1.4, gr=3, mid=.35); world("#141c30", .8); cube((0, .9, .80), (3.4, 1.4, .10), wood("#4a2c1c", .45, 6), .02); C_ = []; P = elser(("relax", "relax")); K = [light("POINT", (0, 0, -9), (0, 0, 0), 0, "#ffa04a", .05) for _ in range(8)]
    for i in range(8):
        x, y = -.46 + .118 * i, .52 + .26 * (i % 2); e, fl = candle((.26, .32, .22, .30, .27, .34, .24, .29)[i], .042); e.location = (x, y, .85); C_.append((e, fl)); K[i].location = (x, y - .03, .85 + .40)
    light("AREA", (-2, 2.8, 2.6), (0, 1.6, 1.4), 170, "#5a8aff", 1.0); light("AREA", (2, 2.8, 2.6), (0, 1.6, 1.4), 120, "#8a7aff", 1.0)
    def fr(f, t):
        n = (2, 4, 6, 8)[NOW["j"]]
        for i, (e, fl) in enumerate(C_):
            lit_ = i < n - 2 or (i < n and NOW["s"] > .02); k = 0 if not lit_ else 1 + .08 * math.sin(9 * t + i * 2) + .12 * NOW["J"]; fl.scale = (max(1e-3, k * .95),) * 2 + (max(1e-3, k),); fl.rotation_euler = (0, .10 * math.sin(3 * t + i), 0); fl.keyframe_insert("scale", frame=f); fl.keyframe_insert("rotation_euler", frame=f); K[i].data.energy = 7.5 * k; K[i].data.keyframe_insert("energy", frame=f)
        P.key(f, at=(0, 1.45, 0), face=0, headr=(go(.24, .20, .14, .08), 0, go(-.1, .05, -.05, 0)), look=(0, go(-.4, -.4, -.3, 0)), **SAD)
        ride(c, f, (.15, -1.35, 1.42), (0, -.90, 1.36), (0, 1.2, 1.30), (0, 1.2, 1.32), 31, focus=(0, 1.2, 1.25), sh=.5)
    return fr


def fence(d, T0):
    """twenty-five metres"""
    c = camera(3.6); wall("#1c3a5a", "#050a16", y=44, w=100, h=50, z=12, glow="#5a8ab0", gx=2, gz=4, gr=10, mid=.36); world("#1c2c48", .9); plane((0, 12, 0), 60, 40, pbr("#2f4a3a", .95, bump=(6, .8, .06), var=.25)); wd = wood("#5a4632", .8, 5); st = STEEL()
    for k in range(9):
        x = -5.2 + k * 1.3; cyl((x, 4.4, 0), (x, 4.4, 2.0), .055, wd, 12)
    for z in (.45, .85, 1.25, 1.65, 1.95):
        cyl((-6, 4.4, z), (6, 4.4, z), .009, st, 6)
        for k in range(60):
            cyl((-5.9 + k * .2, 4.37, z - .03), (-5.88 + k * .2, 4.43, z + .03), .005, st, 5)
    for k in range(8):
        cyl((1.55, 3.9, .28 * k), (1.55, 3.9, .28 * k + .28), .085, pbr("#d42a22" if k % 2 else "#f4efe2", .5), 20)
    cube((1.10, 3.84, 2.02), (1.75, .07, .42), pbr("#f4efe2", .6), .02); text("SWITZERLAND", .215, pbr("#1c1a1c", .5), T(1.10, 3.79, 2.02), .004)
    for x, y, s in ((-3.6, 9, 1.5), (3.8, 10, 1.7), (-1.4, 13, 1.9), (1.6, 15, 1.6)):
        tree_((x, y, 0), s, "#2a4a3e", int(x * 3) % 7)
    P = elser(("flat", "flat"), cap=True); G = [german(1, ("hold", "relax")), german(3, ("hold", "relax"))]; TT = [torch(), torch()]; ls = [light("SPOT", (0, 0, 2), (0, 3, 1), 0, "#fff0c8", .08, angle=.7, blend=.5) for _ in G]; light("AREA", (-2.6, 5.8, 3), (0, 2.4, 1.3), 420, "#6aa8ff", 1.2); light("AREA", (3.2, 5.4, 3), (0, 2.4, 1.3), 260, "#ffb060", 1.2); kl = light("AREA", (0, -1.6, 2.2), (0, 2.4, 1.3), 30, "#ffe8c0", .8); fg = Puffs(14, "#a8c0dc", 9)
    def fr(f, t):
        k = go(0, 1, 1, 1); u = u_(); kl.data.energy = 30 + 190 * k; kl.data.keyframe_insert("energy", frame=f); y = go(2.5, 2.9, 2.9, 2.9); up_ = go(0, 0, 1, 1)
        P.key(f, at=(-.05, y, 0), face=PI * (1 - go(0, .45, 1, 1)), handR=("c", *mix_((-.30, -.08, .95), (-.34, -.12, 1.62), up_)), handL=("c", *mix_((.30, -.08, .95), (.34, -.12, 1.62), up_)), poleR=(-1, .4, -.4), poleL=(1, .4, -.4), headr=(0, 0, go(0, .3, 0, .35)), look=(go(0, .4, 0, .5), 0), **mix(dict(FEAR_, open=.15), dict(SAD, squint=.4), go(0, 0, .4, 1)))
        for i, g in enumerate(G):
            sd = (-1, 1)[i]; at = (sd * go(1.9, .98, .84, .80), 1.95, 0); fc = PI - sd * -.55 if False else PI + sd * .55; M = T(at[0] - sd * .16, at[1] + .42, 1.32) @ R(0, 0, PI + sd * .35); g.key(f, at=at, face=fc, **tool(TT[i], M, f, "R"), handL=("c", .3, -.1, .95), headr=(0, 0, 0), **YELL)
            ls[i].location = M @ Vector((0, -.1, 0)); look(ls[i], (-.05, y, 1.35)); ls[i].keyframe_insert("location", frame=f); ls[i].keyframe_insert("rotation_euler" if ls[i].rotation_mode != "QUATERNION" else "rotation_quaternion", frame=f); ls[i].data.energy = 160 * k; ls[i].data.keyframe_insert("energy", frame=f)
        fg.key(f, 1.2 + NOW["t"] * .5, (0, 7.0, .3), reach=(3.5, 1.0, .7), size=(.8, 1.9), life=5, spread=(2.6, 1.6, .2), a=.35)
        ride(c, f, (.3, -1.5, 1.35), (0, -1.05, 1.42), (0, 3, 1.42), (0, 3, 1.46), 27, focus=(0, 2.7, 1.4), sh=.9)
    return fr


# ================================================================================================ nobody sent him
def cell(c="#3a5a5a"):
    plane((0, 1, 0), 9, 9, pbr("#4a4a50", .7, bump=(3, .3, .02))); cube((0, 3.4, 1.8), (8, .1, 3.8), pbr(c, .85, bump=(4, .5, .02), var=.2), 0); cube((0, 3.34, .55), (8, .06, 1.1), pbr(tone(c, .55), .7), .0)


def ask(d, T0):
    """a lamp, a chair, four people shouting at one"""
    c = camera(3.2); cell(); P = elser(("relax", "relax")); O_ = [officer(0, ("point", "fist")), officer(1, ("fist", "flat")), german(1, ("relax", "relax"), helmet_=False)]; pendant((0, .75, 2.32), 1.6, 120, "#ffe0a0", .30); lights("#ffe0b0", 130, "#ff8a3a", 420, "#4ac0c8", 420, "#1c2a30", .8, 1.0, 1.3); cube((0, .30, .78), (1.3, .62, .07), wood("#6a4428", .5, 5), .012); B_ = Bits(6, 3, .4)
    def fr(f, t):
        J = NOW["J"]; j = NOW["j"]; P.key(f, at=(0, 1.0, 0), face=0, **SITC, handR=("c", -.18, -.34, 1.02), handL=("c", .18, -.34, 1.02), headr=(go(.20, .15, .12, -.03) + .04 * J, 0, go(-.15, .2, -.1, 0)), look=(go(-.3, .3, 0, 0), 0), **mix(dict(TIRED), dict(CALM, wide=.1), go(0, 0, .4, 1)))
        for i, o in enumerate(O_[:2]):
            sd = (-1, 1)[i]; k = go(1, 0, 1, .4) if i == 0 else go(0, 1, 0, 1); at = (sd * (.86 - .10 * k), 1.12, 0); o.key(f, at=at, face=-sd * .95, bend=(.12 + .22 * k, 0, 0), handR=("c", *mix_((-.32, -.12, 1.0), (-.14, -.42, 1.22), k)), handL=("c", *mix_((.32, -.12, 1.0), (.26, -.40, 1.12), k if i else 0)), poleR=(-1, .3, -.5), poleL=(1, .3, -.5), headr=(.06 * J, 0, .15 * sd), **mix(dict(COLD), dict(RAGE_), k))
        O_[2].key(f, at=(.05, 2.4, 0), face=0, handR=("c", -.1, .2, .95), handL=("c", .1, .2, .95), **COLD); B_.key(f, j, (.0, .3, .84), (0, -.3, 1.2))
        ride(c, f, (.2, -1.75, 1.42), (0, -1.25, 1.34), (0, 1, 1.26), (0, 1, 1.24), 27, focus=(0, .95, 1.2), sh=1.2)
    return fr


def papers(d, T0):
    """a wall of photographs and string, all of it wrong"""
    c = camera(3.6); cell("#5a4a3a"); bd = cube((0, 3.28, 1.75), (4.2, .05, 2.3), pbr("#b08a5a", .9, bump=(12, .4, .01), var=.1), .01); r = np.random.default_rng(3); pts = []; sg = pbr("#d42a22", .5)
    for i in range(18):
        x, z = -1.85 + .62 * (i % 7) + r.uniform(-.1, .1), 1.0 + .66 * (i // 7) + r.uniform(-.08, .08); a = r.uniform(-.12, .12); o = cube((x, 3.24, z), (.36, .015, .46), pbr("#f4efe2", .7), .003, (0, a, 0)); h = ell_(1, pbr(("#5a5a60", "#4a4a50", "#6a6058")[i % 3], .8)); h.scale = (.075, .008, .10); h.location = (x, 3.228, z + .06); b = ell_(1, pbr("#3a3a42", .8)); b.scale = (.13, .008, .09); b.location = (x, 3.228, z - .12); pts.append((x, 3.21, z + .2))
        cyl((x, 3.22, z + .2), (x, 3.18, z + .2), .016, sg, 10)
    for a, b in zip(r.permutation(18)[:16], r.permutation(18)[:16]):
        cyl(pts[a], pts[b], .006, sg, 6)
    O_ = [officer(1, ("fist", "fist")), german(2, ("flat", "hold"), helmet_=False), officer(0, ("point", "relax"))]; from action13 import Papers13; L_ = Papers13(26, 3); lights("#ffe0b0", 380, "#ff8a3a", 520, "#5ac0d8", 460, "#3a3434", .85, 1.6, 1.4)
    def fr(f, t):
        J = NOW["J"]; L_.key(f, at_(0) if NOW["j"] < 2 else at_(2), (0, 1.5, 1.2)); k = go(1, 0, 1, 0)
        O_[0].key(f, at=(-.62, 1.65, 0), face=.25, bend=(-.05, 0, .1), handR=("c", *mix_((-.30, -.34, 1.20), (-.20, -.14, 1.62), k)), handL=("c", *mix_((.30, -.34, 1.20), (.20, -.14, 1.62), k)), poleR=(-1, .4, -.4), poleL=(1, .4, -.4), headr=(-.12 * k, .1 * (2 * k - 1), 0), **RAGE_)
        O_[1].key(f, at=(.66, 1.85, 0), face=-.2, handR=("c", *go((-.17, -.12, 1.62), (-.3, -.3, 1.2), (-.17, -.12, 1.62), (-.17, -.12, 1.66))), handL=("c", *go((.17, -.12, 1.62), (.3, -.3, 1.2), (.17, -.12, 1.62), (.17, -.12, 1.66))), poleR=(-1, .3, -.2), poleL=(1, .3, -.2), headr=(.1, go(.1, -.1, .1, -.1), 0), **dict(FEAR_, open=.3)); O_[2].key(f, at=(.05, 2.55, 0), face=PI - .3, handR=("c", -.20, -.45, go(1.3, 1.55, 1.2, 1.6)), poleR=(-1, .3, -.4), headr=(0, 0, go(.2, -.3, .3, -.2)), **COLD)
        ride(c, f, (.25, -1.45, 1.35), (0, -1.05, 1.42), (0, 2, 1.45), (0, 2, 1.50), 26, focus=(0, 1.7, 1.45), sh=1.3)
    return fr


def workshop13():
    cell("#4a5a6a"); cube((0, .42, .84), (2.1, .85, .08), wood("#a06a38", .5, 5), .015)


def again_(d, T0):
    """they give him a table. his hands remember everything"""
    c = camera(3); workshop13(); P = elser(("hold", "hold")); K = Machine(.72); O_ = [officer(0, ("relax", "relax")), officer(1, ("relax", "relax"))]; H = hammer(); G_ = [cog(.07, 12), cog(.05, 10), cog(.06, 11), cog(.04, 9)]; lights("#ffe0b0", 220, "#ff8a3a", 480, "#5a9aff", 460, "#26303e", .85, 1.0, 1.3); pendant((0, .5, 2.2), 1.4, 60, "#ffd090", .24); B_ = Bits(8, 3, .5)
    def fr(f, t):
        j, J = NOW["j"], NOW["J"]; u = u_(); K.key(f, T(0, .20, 1.11 + .01 * J) @ R(-.15, 0, go(-.15, .12, -.08, 0)), 4 + 4 * u, 1.4 * u, 20 * u)
        for i, g in enumerate(G_):
            s = hitat(i); a = min(1, max(0, .45 + s / BEAT * .55)) if s < 0 else 1.0; p0, p1 = Vector(((-1.0, -.9, .9, 1.0)[i], .1, 1.8)), Vector(((-.02, .06, -.05, .02)[i], .06, (1.24, 1.16, 1.12, 1.04)[i])); p = p0.lerp(p1, a) + Vector((0, 0, .5 * math.sin(PI * a))); vis_ = s > -BEAT and s < .12; put(g, Matrix.Translation(p if vis_ else Vector((0, 0, -9))) @ R(0, 9 * a, 0), f)
        sg = 1 if NOW["k"] % 2 else -1; HM = T(-.26, .02, 1.42 + .24 * swing()) @ R(0, 1.25 - .8 * swing(), 0); put(H, HM, f); P.key(f, at=(0, .98, 0), face=0, bend=(.20, .04 * sg, 0), **rod(HM @ GRIP, "R"), poleR=(-.9, .3, -.7), handL=Vector((.40, .22 + .04 * sg, 1.14 + .05 * J)), poleL=(1, .3, -.5), headr=(.20, .05 * sg, go(.1, -.1, .05, 0)), look=(0, -.3), **mix(WORK, dict(WORK, smile=.25), go(0, 0, 0, 1)))
        for i, o in enumerate(O_):
            sd = (-1, 1)[i]; o.key(f, at=(sd * .78, 1.95, 0), face=-sd * .25, handR=("c", -.12, -.24, 1.12), handL=("c", .12, -.24, 1.14), poleR=(-1, .2, -.5), poleL=(1, .2, -.5), headr=(go(-.05, .05, .15, .22), 0, -sd * .2), look=(0, -.3), **mix(dict(COLD), dict(wide=.7, brow=(.7, .7), press=.2), go(0, .2, .6, 1))); B_.key(f, j, (-.30, .06, 1.24), (0, -.4, 1.2))
        ride(c, f, (.30, -1.55, 1.55), (.0, -1.12, 1.48), (0, .8, 1.36), (0, .8, 1.38), 29, focus=(0, .75, 1.35), sh=1.3)
    return fr


def stare(d, T0):
    """it ticks. nobody breathes"""
    c = camera(2.6); workshop13(); K = Machine(.72); O_ = [officer(0, ("relax", "relax")), officer(1, ("relax", "relax"))]; P = elser(("relax", "relax")); lights("#ffd8a0", 190, "#ff8a3a", 380, "#5a9aff", 460, "#2a3244", .9, 1.0, 1.3); sw = ell_(.011, pbr("#cfeaff", .05, coat=1.0))
    def fr(f, t):
        u = u_(); K.key(f, T(0, .16, 1.10 + .006 * NOW["J"]), 16 + u, .9 * u, 15 * u); lk = dict(wide=1.0, brow=(.8, .8), press=.5, worry=.7)
        for i, o in enumerate(O_):
            x, y = ((-.50, 1.10), (.50, 1.12))[i]; o.key(f, at=(x, y, 0), face=(.35, -.35, 0)[i], bend=(go(.06, .16, .22, .26), 0, 0), headr=(.16, (.05, -.05, 0)[i], 0), look=(go(-.2, .2, -.2, .0), -.45), **lk)
        h = O_[1].head.e.matrix_world if False else None; a = max(0, hitat(1)); hd = O_[1].headM @ Vector((-.085, -.075, .055 - min(.11, .055 * a * 1.6))); sw.location = hd; sw.keyframe_insert("location", frame=f)
        P.key(f, at=(0, 1.72, 0), face=0, handR=("c", .06, -.24, 1.16), handL=("c", -.06, -.26, 1.10), headr=(go(.08, .04, 0, -.03), go(0, 0, .06, .08), 0), **mix(dict(CALM), dict(CALM, smile=.4, brow=(.3, -.05)), go(0, 1)))
        ride(c, f, (.0, -1.5, 1.46), (.02, -1.05, 1.52), (0, .9, 1.46), (0, .9, 1.48), 30, focus=(0, 1.1, 1.5), sh=.45)
    return fr


def walk_(d, T0):
    """april, 1945. we stop at the door"""
    c = camera(4.5); wd = pbr("#4a4e58", .85, bump=(4, .4, .02), var=.15); plane((0, 3, 0), 12, 16, pbr("#5a5c64", .6, bump=(3, .3, .02)))
    for s in (-1, 1):
        cube((s * 1.75, 2.0, 1.8), (.3, 9, 3.6), wd, 0); cube((s * 1.55, 6.4, 1.8), (1.3, .3, 3.6), wd, 0)
        for y in (0, 1.6, 3.2, 4.8):
            cube((s * 1.58, y, 1.15), (.06, .85, 2.1), pbr("#2f3a44", .5, .4), .02)
    cube((0, 6.4, 3.05), (2.0, .3, 1.1), wd, 0); cube((0, 2, 3.65), (4, 9, .1), wd, 0); wall("#ffd8a8", "#8ab0d8", y=24, w=50, h=30, z=6, glow="#fff4d8", gx=0, gz=2.0, gr=5, mid=.4); world("#4a4a5a", .6); dl = light("AREA", (0, 8.6, 2.4), (0, 2, 1.0), 900, "#ffe0b0", 1.6); light("AREA", (0, -2.2, 3.0), (0, 2, 1.2), 70, "#8ab0e0", 1.2); D_ = [cube((s * .45, 6.3, 1.25), (.90, .08, 2.5), pbr("#2f3a44", .5, .4), .02) for s in (-1, 1)]
    P = elser(("relax", "relax")); G = [german(1, ("relax", "relax")), german(2, ("relax", "relax"))]; bd = [bundle([cube((0, 0, 0), (.05, .16, .03), pbr("#23232a", .7), .01), cube((.13, 0, 0), (.24, .09, .012), pbr("#23232a", .7), .004), cube((-.13, 0, 0), (.24, .09, .012), pbr("#23232a", .7), .004)], "bird") for _ in range(7)]
    def fr(f, t):
        u = u_(); y = 2.1 + .62 * u; q = go(0, 0, 1, 1) if NOW["j"] < 3 else 1 - .0
        for i, g in enumerate(G):
            sd = (-1, 1)[i]; g.key(f, at=(sd * .78, y - .15, 0), face=PI, **stride(1.5, .5 * i), **COLD)
        P.key(f, at=(0, y, 0), face=PI, **stride(1.5, .2), headr=(go(.10, .05, -.10, -.18), 0, go(0, 0, 0, 0)), **CALM)
        for i, o in enumerate(D_):
            sd = (-1, 1)[i]; a = go(1, 1, 1, .10) * 1.45; put(o, T(sd * .90, 6.3, 1.25) @ R(0, 0, -sd * a) @ T(-sd * .45, 0, 0), f)
        dl.data.energy = 900 * go(1, 1, 1, .5); dl.data.keyframe_insert("energy", frame=f)
        for i, b in enumerate(bd):
            a = max(0, hitat(2)); v = Vector(((i - 3) * .5, 2.5, 1.6 + .3 * (i % 3))); p = Vector(((i - 3) * .16, 13, .4 + .1 * (i % 2))) + v * a * 1.8; put(b, Matrix.Translation(p) @ R(.3, .7 * math.sin(f * 1.6 + i), 0) @ Matrix.Scale(1.6, 4), f)
        ride(c, f, (.0, -1.55, 1.25), (0, -.65, 1.40), (0, 4, 1.50), (0, 4, 1.55), 26, focus=(0, 3.2, 1.4), sh=.9)
    return fr


# ================================================================================================ remember him
def candles(d, T0):
    """a floor of candles that does not end"""
    c = camera(3.5); wall("#4a2a5a", "#0a0a24", y=50, w=120, h=60, z=14, glow="#ff9a5a", gx=0, gz=3, gr=12, mid=.36); world("#2a2444", .9); plane((0, 25, 0), 80, 60, pbr("#1c1c34", .25, coat=.3)); r = np.random.default_rng(1); b0, f0 = candle(.30, .05); L_ = []; gl = []
    body = [o for o in b0.children if o != f0]
    for o in body + [f0]:
        o.parent = None
    for j in range(26):
        for i in range(-9 - j // 2, 10 + j // 2):
            y = .9 + j * .55 + .02 * j * j; x = i * (.36 + .012 * j) + .16 * (j % 2) + r.uniform(-.05, .05); s = r.uniform(.8, 1.35)
            for o in body:
                q = dup(o); q.location = Vector((x, y, 0)) + o.location * s; q.scale = tuple(v * s for v in o.scale)
            q = dup(f0); q.location = (x, y, .312 * s); gl.append((q, s, j, r.uniform(0, 6)))
    for o in body + [f0]:
        o.location = (0, 0, -20)
    for x, y in ((0, 1.6), (-1.6, 2.6), (1.6, 2.6), (0, 5), (-3, 6), (3, 6)):
        light("POINT", (x, y, .75), (0, 0, 0), 26, "#ffa04a", .3)
    P = elser(("relax", "relax"), cap=True); light("AREA", (-2, 5.5, 2.5), (0, 3.3, 1.2), 230, "#ff9a5a", 1.0); light("AREA", (2, 5.5, 2.5), (0, 3.3, 1.2), 230, "#8a7aff", 1.0); light("AREA", (.4, .6, .5), (0, 3.3, 1.4), 45, "#ffb060", .8)
    def fr(f, t):
        for q, s, j, ph in gl:
            k = s * (1 + .20 * NOW["J"] * (1 if (j + NOW["k"]) % 2 else .2)) * (1 if j <= 4 + 7 * u_() + 2 else 1e-3); q.scale = (k, k, k); q.keyframe_insert("scale", frame=f)
        P.key(f, at=(0, 3.3, 0), face=go(0, 0, .0, 0), handR=("c", -.12, -.22, 1.02), handL=("c", .12, -.22, 1.02), headr=(go(.25, .2, .05, -.05), 0, go(-.3, .3, 0, 0)), **mix(dict(SAD), dict(CALM, worry=.4), go(0, 0, .5, 1)))
        ride(c, f, (.0, -1.0, .75), (0, -1.6, 1.75), (0, 3.4, 1.15), (0, 3.4, 1.12), 26, focus=(0, 3.1, 1.2), sh=.8)
    return fr


def shop(d, T0):
    """before all of it: a man who makes clocks and tables"""
    c = camera(2.8); bench(False); P = elser(("hold", "hold")); lights("#ffe0b0", 260, "#ffb060", 560, "#8ab8ff", 330, "#8a7060", .85, .9, 1.3); light("AREA", (-2.2, 2.2, 2.6), (0, .6, 1.0), 420, "#ffe2a8", .8); bd = cube((.05, .36, .92), (1.5, .24, .07), wood("#e0b070", .55, 6), .008); pl = bundle([cube((0, 0, 0), (.30, .075, .075), wood("#7a4a26", .4, 6), .012), cube((-.06, 0, .06), (.05, .03, .09), wood("#7a4a26", .4, 6), .01), cyl((.10, 0, .03), (.10, 0, .09), .022, wood("#7a4a26", .4, 6), 14)], "plane"); r = np.random.default_rng(3); cur = [lathe([(.020, -.02), (.024, -.02), (.024, .02), (.020, .02)], wood("#f0c888", .6, 6), seg=18) for _ in range(12)]; D_ = snow(6, 80, ((-1.4, -.6, .6), (1.4, 2.0, 2.6)), ("#ffe0a0", "#f0c888"), .007); Dl = Dial(.26); Dl.key(1, T(-.05, 2.48, 2.02), 7); Dl.key(200, T(-.05, 2.48, 2.02), 7)
    def fr(f, t):
        D_.key(f, env(t) * .35); k = NOW["e"] if NOW["k"] % 2 else 1 - NOW["e"]; x = -.40 + .55 * k; M = T(x, .36, 1.00); put(pl, M, f)
        for i, o in enumerate(cur):
            b = i // 3; a = hitat(b); q = max(0, a); put(o, T(-.1 + .2 * (i % 3), .30 - (.3 + .1 * (i % 3)) * q, max(.90 if q < .25 else .06, 1.02 + 1.5 * q - 4.2 * q * q)) @ R(5 * q, 7 * q, i) @ Matrix.Scale(1 if a >= 0 else 1e-3, 4), f); o.keyframe_insert("scale", frame=f)
        P.key(f, at=(.02 + .10 * (k - .5), .98, 0), face=0, bend=(.26, .10 * (k - .5), 0), handR=Vector((x - .10, .40, 1.12)), handL=Vector((x + .12, .40, 1.13)), poleR=(-1, .3, -.4), poleL=(1, .3, -.4), headr=(go(.24, .24, .10, -.10), .05 * (k - .5), go(.1, -.1, 0, 0)), look=(0, go(-.4, -.4, -.2, 0)), **mix(dict(CALM, smile=.25), dict(smile=.55, brow=(.2, .2), press=.1), go(0, 0, 0, 1)))
        ride(c, f, (.35, -1.6, 1.50), (.0, -1.18, 1.48), (0, .8, 1.36), (0, .8, 1.40), 30, focus=(0, .75, 1.4), sh=.8)
    return fr


def last_(d, T0):
    """he holds a clock, and he looks at us"""
    c = camera(2.4); bench(False); P = elser(("hold", "hold"), cap=True); lights("#ffe0b0", 190, "#ffb060", 480, "#8ab8ff", 300, "#6a5a58", .8, .9, 1.4); K = Dial(.17); lp = pendant((.42, .55, 1.92), 1.6, 40, "#ffc070", .20); D_ = snow(6, 70, ((-1.4, -.6, .6), (1.4, 2.0, 2.6)), ("#ffe0a0", "#f0c888"), .007)
    def fr(f, t):
        D_.key(f, env(t) * .35); q = go(0, 1, 1, 1); CM = T(0, .56, 1.08 + .05 * q + .008 * NOW["J"]) @ R(-.12, 0, go(.12, 0, 0, 0)); K.key(f, CM, go(5, 6, 7, 7))
        P.key(f, at=(.02, .92, 0), face=0, handR=CM @ Vector((-.232, .035, -.03)), poleR=(-1, .3, -.6), handL=CM @ Vector((.232, .035, -.03)), poleL=(1, .3, -.6), headr=(go(.16, .05, -.04, -.03), go(.06, -.04, .05, .03), go(-.3, .0, 0, 0)), look=(go(-.4, 0, 0, 0), 0), **mix(dict(CALM), dict(smile=.45, brow=(.15, .15), press=.15), go(0, .5, 1, 1)))
        ride(c, f, (.12, -1.55, 1.50), (0, -.95, 1.54), (0, .8, 1.46), (0, .8, 1.54), 31, focus=(0, .72, 1.5), sh=.6)
    return fr
