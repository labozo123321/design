"""Every shot: build the place, return fr(frame, seconds) that poses it."""
import json
from world import *

TL = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "timeline.json")))
DUSK = dict(top="#1d2a66", mid="#6a4f8c", low="#ff9a5c", cloud=("#ffb08c", "#4a3d74"))
NIGHT = dict(top="#0b1230", mid="#24306a", low="#5c5a94", cloud=("#5a6bb0", "#161d44"), stars=1)
DAY = dict(top="#3f78c8", mid="#8fb8e4", low="#ffe0b0", cloud=("#fff2e0", "#9fb2d4"))
STORM = dict(top="#26337a", mid="#6c5aa4", low="#ff9a78", cloud=("#d39ab4", "#343064"), cover=.46)
DAWN = dict(top="#35508f", mid="#a07aa6", low="#ffb878", cloud=("#ffc9a0", "#6a5a92"))


def key3(warm=(-1, -1, 1), e=2.4, wc="#ffc48a", cool=(1.2, .9, .8), ce=1.6, cc="#7aa2ff"):
    """a low warm sun and a cool rim from behind"""
    light("SUN", warm, (0, 0, 0), e, wc, .04)
    light("SUN", cool, (0, 0, 0), ce, cc, .04)


def said(ev, line):
    g = talk(TL, line, 0)
    return lambda f: g(f + ev["f0"])


PER, AMP = 2.4, .30


def swing(t, t0, per=PER, a=AMP):
    """a bell that is being rung: its angle, the clapper's lean (it falls across and rests on the wall), how low the rope is 0..1.
    The clapper lands a quarter and three quarters of the way through the swing."""
    ph = 2 * PI * (t - t0) / per
    return a * math.sin(ph), max(-1, min(1, 1.6 * math.sin(ph - .9))), .5 - .5 * math.sin(ph)


def hold(p, H, lo=-.30, hi=.06):
    """world points for both fists on a hammer shaft"""
    return dict(handR=H @ Vector((0, 0, hi)), handL=H @ Vector((0, 0, lo)))


def hammer_m(at, d, twist=0.0):
    """hammer at `at`, head toward d"""
    q = Vector(d).normalized().to_track_quat("Z", "Y").to_matrix().to_4x4()
    return Matrix.Translation(Vector(at)) @ q @ R(0, 0, twist)


# ------------------------------------------------------------------------------- 1. the bell
def plateau(n=46, lit=.95):
    """the city cut open like a cake: streets on top, him underneath"""
    soil = stone("#5b4636", .12, .95, .6)
    cube((0, 32, -.6), (150, 74, 1.2), ground_mat("#33482a", "#5a6636", .15), 0)
    cube((0, 32.3, -3.6), (150, 74, 5.0), soil, 0)
    r = np.random.default_rng(5)
    for k in range(70):
        s = r.uniform(.6, 2.6)
        cube((r.uniform(-60, 60), -4.9 + r.uniform(0, .4), r.uniform(-6.4, -1.4)), (s * 1.5, 1.2, s), stone(["#6d6560", "#7d6a55"][k % 2], .5, .9), s * .3, (0, r.uniform(-.3, .3), 0))
    H = [house(i, detail=False, lit=lit) for i in range(5)]
    for h in H:
        h.location = (0, 0, -900)
    k = 0
    for row in range(5):
        for x in np.arange(-44, 45, 7.2):
            y = 1.5 + row * 8.2
            if abs(x) < 14 and row < 3:
                continue
            if row == 3 and abs(x - 14) < 5:
                continue
            dup(H[k % 5], (x + r.uniform(-.8, .8), y + r.uniform(-1, 1), 0), (0, 0, r.uniform(-.12, .12)), r.uniform(.9, 1.15) + row * .10); k += 1
    for x in (-17, 17, -31, 33):
        t = tree(1.4); t.location = (x, -2, 0)


def below(lid_glow=5.0):
    """the city, the ground cut open, him under it, both hands on the floor"""
    fog("#1c2a5c", .0042, 40)
    sky(**DUSK, light=("#6276b8", .55), horizon=-.05)
    key3((-1.0, -.8, .55), 2.6, "#ffb27a")
    plateau()
    tower_far((19, 26, 0), 1.25)
    G = Giant(city=False, body=False)
    rk, r2 = stone("#77736e", .16, .92, .5, "#4f6b2c", .9), stone("#66625f", .22, .92, .5, None, .9)
    E = G.E["body"]
    for c, s in (((0, 0, -15), (40, 26, 34)), ((-22, 1, .2), (24, 25, 13)), ((22, 1, .2), (24, 25, 13)), ((0, -11, -9), (30, 8, 18)), ((-25, -8, -40), (17, 34, 17)), ((25, -8, -40), (17, 34, 17)), ((0, 4, -40), (34, 20, 20))):
        o = cube(c, s, rk if s[0] != 30 else r2, 0); bevel(o, 3.5, 4); o.parent = E
    L_, u = trapdoor(17, lid_glow)
    for e in L_:
        e.location = (e.location.x, -20, -78)
    for o in bpy.data.objects:
        if o.name.startswith("ring"):
            o.location = (0, -20, -78)
    u.location = (0, -20, -80)
    cube((0, 24, -60), (240, 4, 130), stone("#2a2c40", .08, .95), 0)
    cube((0, 0, -80.5), (240, 90, 3), stone("#2c2e40", .1, .95), 0)
    light("AREA", (-34, -56, -36), (0, 0, -24), 60000, "#8fb4ff", 24)
    light("AREA", (36, -20, -20), (0, 0, -30), 26000, "#4f78ff", 20)
    light("POINT", (0, -34, -66), (0, 0, 0), 14000, "#5fd0ff", 5)
    ch = metal("#5a5c66", .5)
    for s in (-1, 1):
        for k in range(24):
            o = cube((s * (34 + .2 * k), -16, -7 - 3.0 * k), (2.0, .7, 3.6) if k % 2 else (.7, 2.0, 3.6), ch, .3)
    return G, u


def s01(d, ev):
    G, u = below()
    M = Motes(60, ((-26, -50, -74), (26, -24, -8)), "#9fd8ff", (.05, .12), 6, 2, (0, 0, .5), .6)
    c = cam(30)

    def fr(f, t):
        b = .5 + .5 * math.sin(t * 1.3)
        G.key(f, T(0, -.5, -23.5 + .25 * b), head=(.10, 0, 0), lid=.0, jaw=.02, arms=dict(R=((-39, -14, -46), (-15, -22, -71)), L=((39, -14, -46), (15, -22, -71))), hands=dict(R=R(0, 0, -.25), L=R(0, 0, .25)), curl=(.10, .10))
        M.key(f)
        u_ = K(t, (.75, 0), (d - .15, 1))
        cam_key(c, f, (2 * (1 - u_), -74 - 32 * u_, 17 - 46 * u_), (3 * (1 - u_), 0, 27.5 - 67.5 * u_), 26 - 3 * u_, None, 0, 6)
    return fr


def ringing(p, rig, f, a, k, low, z0=1.10, off=(-.50, .03), face=1.48, sc=1.0, **x):
    """somebody on the rope: both fists stay on the same two hand-widths of it, and the body goes where they go"""
    h = rig.key(f, a, k, z0, sway=.12 * math.sin(f * .13))
    sg = -rig.side
    x_ = dict(hip=(0, 0, -.13 * low), bend=(.04 + .26 * low, 0, 0), legR=(.32 * low + .06, .52 * low), legL=(.32 * low - .14, .52 * low), head=(-.02 - .10 * low, 0, 0), aim=(1.0, -2.2, 2.3), aimw=.80, pole=(-.5, .5, -1), poleL=(.5, .5, -1))
    p.key(f, at=(h.x + off[0] * sg, h.y + off[1], x.pop("lift", 0)), face=face * sg, handR=h + Vector((0, 0, .02)), handL=h + Vector((0, 0, -.20 * sc)), **{**x_, **x})
    return h


def tower_room(lights, sk=NIGHT, city=True, side=-1):
    fog("#28305a", .012)
    sky(**sk, light=("#5667a8", .6))
    loft()
    if city:
        far_city(n=46)
    for a in lights:
        light(*a)
    return Rig(side), Motes(24, ((-3, -1, .3), (3, 3, 4.2)), "#ffcf8a", (.004, .008), 4, 4)


L3 = [("AREA", (4.2, 4.6, 5.0), (0, 0, 2), 620, "#7f9dff", 2.0), ("AREA", (.6, -2.5, 2.2), (-1.4, 1.4, 1.5), 210, "#ffb468", 1.0), ("AREA", (-2.0, -2.2, .7), (0, 0, 3.4), 90, "#ff9a50", .8)]


def s02(d, ev):
    """the bell, and the man under it"""
    rig, M = tower_room(L3)
    lantern((-2.30, 2.05, 2.2), 60, 2.2)
    p = bram()
    c = cam(5)
    t0 = ev["b"] - PER / 4

    def fr(f, t):
        a, k, low = swing(t, t0)
        ringing(p, rig, f, a, k, low, eyes="half", brows="angry" if low > .5 else "flat", mouth="grit" if low > .6 else "flat", blink=blinks(t, (1.1, 3.0)) > .5)
        M.key(f)
        u = K(t, (0, 0), (d, 1))
        cam_key(c, f, (.75 + .20 * u, -2.62 + .05 * u, .62 + .15 * u), (-.42 - .10 * u, .5, 2.75 - .45 * u), 19, (-.9, .8, 2.2), 0, 1)
    return fr


def s04(d, ev):
    """the last three; the boy watching from the steps of the loft"""
    rig, M = tower_room([("AREA", (4.2, 4.6, 5.0), (0, 0, 2), 620, "#7f9dff", 2.0), ("AREA", (.9, -2.5, 2.3), (-.8, 1.0, 1.2), 230, "#ffb468", 1.2)])
    lantern((.86, .80, .17), 46)
    fa, bo = father(), boy()
    scarf(fa, "#c58a1f")
    cube((.16, 1.22, .17), (.95, .6, .34), wood("#5a3a22"), .03)
    c = cam(4)
    t3 = ev["three"]

    def fr(f, t):
        # three short pulls: the bell only rocks, and the clapper falls from wall to wall
        q = t - (t3 - .31)
        am = K(t, (t3 - .75, .25), (t3 - .2, 1), (t3 + 1.55, 1), (t3 + 2.6, .15))
        ph = 2 * PI * q / 1.24
        a = .21 * am * math.sin(ph)
        k = max(-1, min(1, 1.6 * math.sin(ph - .9))) * (1 if t < t3 + 1.45 else math.exp(-(t - t3 - 1.45) * 2.2))
        low = .5 - .5 * am * math.sin(ph)
        w = K(t, (t3 + 1.35, 0), (t3 + 1.9, 1))
        ringing(fa, rig, f, a, k, .15 + .55 * low, z0=1.10, aim=Vector((.9, -2.2, 2.1)).lerp(Vector((.14, .7, 1.0)), w), aimw=.8, eyes="happy" if w > .8 else "soft", brows="up" if w > .5 else "flat", mouth="smile" if w > .5 else "flat")
        n = 0 if w < .5 else math.sin((t - t3 - 1.6) * 9) * .06
        bo.key(f, at=(.14, 1.20, -.13), face=-.45, legR=(1.45, 1.45), legL=(1.35, 1.30), rR=(.55, .05, 0), rL=(.55, .05, 0), eR=.5, eL=.5, aim=(-1.6, .7, 1.75), aimw=.62, head=(n, 0, 0), eyes="open" if t < t3 + 1.2 else "happy", brows="up", mouth="smile" if t > t3 - .6 else "o", blink=blinks(t, (1.0,)) > .5)
        M.key(f)
        u = K(t, (0, 0), (d, 1))
        cam_key(c, f, (.55 - .15 * u, -2.70 + .25 * u, 1.05), (-.72, 1.2, 1.60 - .15 * u), 25, (-1.1, 1.2, 1.2), 0, .8)
    return fr


def s05(d, ev):
    """the stair under the tower: he looks back once, and goes down"""
    fog("#0a0e20", .055, 4)
    world("#2a3466", .55)
    st, s2 = stone("#7b7884", .9), stone("#8f8b97", .9)
    wl = bricks("#77727e", "#34313c", 1.0, w=.62, h=.30)
    g = Group()
    n, dy, dz = 46, .44, .26
    for k in range(n):
        g.box((0, .35 + dy * k, -.13 - dz * (k + 1) - .6), (2.9, dy + .02, 1.46), [st, s2][k % 2], .035)
    sl = math.atan2(dz, dy)
    for s_ in (-1, 1):  # the walls and the vault go down with it
        g.box((s_ * 1.75, .1 + 10 * math.cos(sl), 1.0 - 10 * math.sin(sl) - .3), (.7, 21, 7.4), wl, 0, (-sl, 0, 0))
    vm = [stone(c, 3.0) for c in ("#8d8690", "#7f7884", "#969099")]
    for k in range(20):
        arch(g, 1.36, 1.25, 9, .42, vm[k % 3:] + vm[:k % 3], lambda x, y, z: (x, y, 1.56 + z - k * dz / dy), (.26 + k, 1.26 + k), .03)
        arch(g, 1.44, 1.33, 9, 1.2, [stone("#4a4650", 3.0)], lambda x, y, z: (x, y, 1.56 + z - k * dz / dy), (.27 + k, 1.27 + k), 0, 0)
    # the room at the top: a wall with an arch in it, a flagged floor
    for s_ in (-1, 1):
        g.box((s_ * 3.0, .15, 2.0), (3.0, .8, 4.6), wl, .04)
    arch(g, 1.33, 1.18, 11, .56, vm, lambda x, y, z: (x, y, 1.72 + z), (-.50, .46), .05)
    arch(g, 1.44, 1.29, 18, 2.4, [wl], lambda x, y, z: (x, y, 1.72 + z), (-.22, .40), 0, 0)
    for s_ in (-1, 1):
        for k in range(4):
            g.box((s_ * 1.62, -.02, .20 + .42 * k), (.58, .92, .41), stone("#a19aa6", 1.2), .05)
    g.box((0, .15, 4.4), (9, .76, 1.9), wl, .04)
    g.box((0, -3.0, -.12), (10, 6.7, .24), stone("#5f5b66", .8), 0)
    for i in range(-4, 5):
        for j in range(8):
            g.box((i * .9 + .45 * (j % 2), -.50 - .72 * j, .012), (.88, .70, .05), stone(["#7d7884", "#87828e", "#736f7a"][(i * 2 + j) % 3], .9), .018)
    g.done("stair")
    fa, bo = father(), boy()
    scarf(bo, "#c58a1f", z=.69)
    o, L_ = lantern((0, 0, 0), 130)
    light("AREA", (-2.6, -4.0, 3.6), (0, -.6, .9), 300, "#8fa9ff", 1.6)
    c = cam(5)

    def fr(f, t):
        tn = K(t, (.62, 0), (1.05, 1))
        go = max(0, t - .92)
        dist = 1.18 * (go - .22 * (1 - math.exp(-go / .22)))
        y = -.10 + dist
        z = -max(0, y - .10) * dz / dy
        w = walk(go, .62, .50 * min(1, go * 3), .02)
        w["rL"] = (.55, .22, 0)
        fa.key(f, at=(.18, y, z), face=.10 - (PI + .10) * tn, aim=(-.55, -1.75, .9) if tn < .9 else None, aimw=.9 * (1 - tn), **w, eL=.7, eyes="soft", brows="flat", mouth="flat")
        h = fa.fist("L")
        q = h + Vector((0, 0, -.27))
        o.location = q; L_.location = q
        o.keyframe_insert("location", frame=f); L_.keyframe_insert("location", frame=f)
        bo.key(f, at=(-.62, -1.75, .035), face=PI - .22, rR=(.05, .08, 0), rL=(.05, .08, 0), aim=(.18, y, z + 1.4), aimw=.9, eyes="open", brows="worry", mouth="flat")
        u = K(t, (0, 0), (d, 1))
        cam_key(c, f, (.42 - .20 * u, -4.35 + .55 * u, 1.62 + .20 * u), (-.05, .6, .98 - .42 * u), 27, fa.M["head"].translation if t < 1.5 else (0, .6, .6), 0, .7)
    return fr


def s06(d, ev):
    """the top step, the same boy, morning"""
    fog("#2a3358", .02, 3)
    sky(**DAWN, light=("#7f92c8", .55))
    bo = boy(); scarf(bo, "#c58a1f", z=.69)
    st = bricks("#857f88", "#3f3c46", 1.0, w=.62, h=.30)
    g = Group()
    for s in (-1, 1):
        g.box((s * 2.35, 1.0, 1.8), (2.4, .8, 3.6), st, .05)
    for k in range(11):
        a = PI * (k + .5) / 11
        g.box((1.38 * math.cos(a), 1.0, 2.2 + 1.38 * math.sin(a)), (.46, .95, .52), stone("#a19aa6", 1.2), .06, (0, PI / 2 - a, 0))
    g.box((0, 1.0, 4.4), (7, .8, 1.6), st, .05)
    for k in range(4):
        g.box((0, -.55 - .42 * k, .06 - .24 * k), (3.6, .46, .84), stone("#908b97", 1.0), .04)
    g.box((0, 1.0, .30), (4.2, 2.8, .36), stone("#847f8c", 1.0), .04)
    g.done("arch")
    cube((0, 7, 1.5), (30, .1, 40), pbr("#05070f", 1), 0) if False else None
    lt, _ = lantern((.78, -.55, .66), 0)
    for o in bpy.data.objects:
        if o.name == "lantern":
            pass
    sun = light("SUN", (-1.4, -1.8, .9), (0, 0, 0), .1, "#ffb27a", .05)
    cold = light("AREA", (2.5, -4, 4), (0, 0, .8), 260, "#7f9dff", 2.0)
    M = Motes(26, ((-2.2, -2.6, .3), (2.2, .6, 3.2)), "#ffe2b8", (.004, .009), 4, 4)
    c = cam(4)

    def fr(f, t):
        u = K(t, (.1, 0), (d - .2, 1), e=lin)
        key_light(sun, f, 4.2 * u ** 1.5); key_light(cold, f, 260 * (1 - .75 * u))
        bo.key(f, at=(-.05, -.48, .015), face=0, bend=(.36, 0, 0), legR=(1.30, 1.25), legL=(1.22, 1.32), handR=(.05, -.82, .70), handL=(-.10, -.80, .70), head=(.10 + .02 * math.sin(t * 2), 0, .05), eyes="sad", brows="sad", mouth="sad", look=(0, .5), blink=blinks(t, (1.35,)) > .5)
        M.key(f)
        cam_key(c, f, (.05, -4.0 + .22 * t, .98), (.03, 0, 1.12), 32, (0, -.6, .9), 0, .5)
    return fr


def onrope(who, small):
    """the same rope, the same place in the frame: first the boy, then the man"""
    def fn(d, ev):
        rig, M = tower_room(L3, DAWN if small else NIGHT)
        lantern((-2.30, 2.05, 2.2), 60, 2.2)
        p = who()
        if small:
            scarf(p, "#c58a1f", z=.69)
        c = cam(4)
        t0 = -.42

        def fr(f, t):
            a, k, low = swing(t, t0, 2.4 if not small else 2.1)
            if small:  # the rope is stronger than he is: at the top of it his heels leave the floor
                z0 = .92
                h = z0 + rig.W * a
                up = max(0, h - 1.10)
                ringing(p, rig, f, a, k, low * .9, z0=z0, off=(-.34, .02), sc=.72, lift=up, head=(-.30 + .15 * low, 0, 0), eyes="shut" if low > .75 else "sad", brows="sad", mouth="grit", **(dict(legR=(.10 + up, .9 * up + .1), legL=(-.05 + .5 * up, 1.4 * up + .1), hip=(0, 0, 0)) if up > 0 else {}))
            else:
                ringing(p, rig, f, a, k, low, eyes="half", brows="flat", mouth="flat", blink=blinks(t, (.8,)) > .5)
            M.key(f)
            u = K(t, (0, 0), (d, 1))
            cam_key(c, f, (.35, -2.55 + .12 * u, .95), (-1.10, 1.2, 1.62 if not small else 1.45), 29, (-1.4, 1.3, 1.3), 0, .8)
        return fr
    return fn


s07 = onrope(boy, True)
s07b = onrope(bram, False)


# ------------------------------------------------------------------------------- 2. what it cost
def street(n=6, w=6.2, lit=.9, tower=True, z0=0, parent=None, sd=0, L=6.4, ground=True):
    out = []
    if ground:
        out.append(cube((0, n * L / 2 - 6, -.15), (w * 2 + 1, n * L + 30, .3), cobble(), 0))
        for s in (-1, 1):
            out.append(cube((s * (w / 2 + .1), n * L / 2 - 6, .06), (.7, n * L + 30, .16), stone("#7a757f", 1.2), .04))
    for k in range(n):
        for s in (-1, 1):
            h = house((k + (3 if s > 0 else 0) + sd) % 9, lit=lit)
            h.location = (s * (w / 2 + 2.9), k * L, 0); h.rotation_euler = (0, 0, -s * PI / 2)
            out.append(h)
    if tower:
        out.append(tower_far((0, n * L + 8, 0), 1.15))
    if parent:
        for o in out:
            o.parent = parent
    return out


def s08(d, ev):
    """thanks"""
    fog("#2a2f5c", .016, 4)
    sky(**NIGHT, light=("#5a6db4", .75))
    street(6)
    light("AREA", (-3, -4.5, 5), (0, .5, 1.2), 430, "#b4b4ff", 2.0)
    light("AREA", (2.6, 3.2, 4.6), (0, 1, 1.4), 720, "#ffb468", 1.4)
    lantern((-2.45, .6, 2.8), 70, .4)
    p = bram()
    bt = Group(); m = leather("#5a3520")
    bt.box((0, 0, .20), (.20, .22, .36), m, .05); bt.box((0, -.10, .05), (.21, .44, .16), m, .06); bt.box((0, -.10, -.04), (.23, .47, .05), leather("#20140e"), .02); bt.box((0, 0, .38), (.23, .25, .06), leather("#7a5030"), .02)
    boot = bt.done("boot")
    hit = ev["hit"]
    pf = Puffs(7, dust("#cbb8a0"), 3)
    c = cam(4)

    def fr(f, t):
        sp = K(t, (hit, 1), (hit + .30, 0))
        y = 1.15 + 1.15 * (hit - min(t, hit))
        k = max(0, t - hit)
        j = math.exp(-k * 5) * math.sin(k * 26) * .16 if t > hit else 0
        jolt = math.exp(-k * 4) * min(1, k / .09) if t > hit else 0
        w = walk(min(t, hit), 1.05, .42 * sp)
        lk = K(t, (hit + .75, 0), (hit + 1.05, 1))
        x = dict(eyes="half", brows="flat", mouth="flat") if t < hit else dict(eyes="shut", brows="angry", mouth="grit") if k < .42 else dict(eyes="half", brows="flat", mouth="flat", look=(.0, -.5 * lk))
        p.key(f, at=(0, y, 0), face=.0, **{**w, "head": (.30 * jolt + j, 0, .06 * jolt)}, blink=blinks(t, (1.0, hit + 1.35)) > .5, **x)
        hd = p.M["head"] @ Vector((.03, .10, .36))
        if t < hit:
            u = 1 - (hit - t) / .55
            q = Vector((2.3, y + 2.6, 5.0)).lerp(hd, max(0, u)) + Vector((0, 0, .8 * math.sin(PI * max(0, u))))
            if u < 0:
                q = Vector((0, 0, -50))
        else:
            q = hd + Vector((-1.5 * k, -1.3 * k, 1.9 * k - 4.9 * k * k))
            if q.z < .12:
                kk = 1.0
                q = Vector((hd.x - 1.25, hd.y - 1.1, .12))
        spin = 11 * (min(t, hit + .75) - hit)
        put(boot, Matrix.Translation(q) @ R(spin, .5, .4), f)
        pf.key(f, t - hit, tuple(hd), (.7, .7, .5), (.05, .13), .7, .05, spread=(.1, .1, .05))
        cam_key(c, f, (-.35, -2.75 + .1 * t, 1.55), (.0, 1.4, 1.86 - .05 * lk), 27, p.M["head"].translation, 0, 1)
    return fr


HOMEFOG = ("#2a2440", .012, 5)


def home(tower=True, tower_at=(-12.5, 40, -10), bell_t=None, fire=130, chairs=True):
    pl, tm = stone("#c9a67c", .8, .92, .8, bump=.15), wood("#4a2e1c", scale=4)
    g = Group()
    for k in range(15):
        g.box((-2.8 + .40 * k, -.2, -.05), (.385, 6.4, .10), wood(["#6b4629", "#5d3c23", "#75502f"][k % 3], scale=3), .012)
    g.box((0, 0, -.20), (7, 7.4, .16), pbr("#140d0a", 1), 0)
    # back wall with a window
    wx, wz, ww, wh = -1.15, 1.72, 1.25, 1.15
    g.box((-2.4, 2.5, 1.5), (1.25, .2, 3.0), pl, 0); g.box((1.25, 2.5, 1.5), (3.55, .2, 3.0), pl, 0)
    g.box((wx, 2.5, (wz - wh / 2) / 2), (ww, .2, wz - wh / 2), pl, 0); g.box((wx, 2.5, 2.65), (ww, .2, .72), pl, 0)
    for s in (-1, 1):
        g.box((wx + s * ww / 2, 2.44, wz), (.12, .30, wh + .2), tm, .02); g.box((wx, 2.43, wz + s * wh / 2), (ww + .24, .34, .135), tm, .02)
    g.box((wx, 2.47, wz), (.05, .08, wh), tm, .01); g.box((wx, 2.47, wz), (ww, .08, .05), tm, .01)
    for x in (-2.75, .35, 2.75):
        g.box((x, 2.40, 1.5), (.20, .16, 3.0), tm, .02)
    g.box((1.55, 2.41, 1.45), (2.2, .10, .12), tm, .02)
    for s in (-1, 1):
        g.box((s * 2.95, 0, 1.5), (.2, 5.4, 3.0), pl, 0)
    for y in (-1.6, .2, 2.0):
        g.box((0, y, 2.98), (6, .24, .26), tm, .03)
    g.box((0, 0, 3.2), (6.2, 6, .2), wood("#3a2517"), 0)
    # shelf, pots, a drawing, a garland of dried flowers
    g.box((1.55, 2.28, 2.05), (1.7, .28, .07), tm, .015)
    for k, (x, c, r) in enumerate(((.95, "#8a4a3a", .10), (1.25, "#c9b48f", .08), (1.62, "#3c5a7a", .11), (2.05, "#b8792f", .09))):
        g.add(lathe([(r * .7, 0), (r, r * .8), (r * .8, r * 1.7), (r * .9, r * 1.9)], pbr(c, .4, coat=.4), (x, 2.27, 2.09), 18))
    g.box((1.0, 2.385, 1.72), (.30, .02, .36), pbr("#e8dcc0", .9), 0, (0, .06, 0))
    g.done("room")
    # the hearth on the right
    h = Group(); br = stone("#7a7078", 1.4)
    for k in range(5):
        for s in (-1, 1):
            h.box((2.62, 1.1 + s * .62, .16 + .26 * k), (.55, .30, .25), br, .05)
    h.box((2.60, 1.1, 1.45), (.68, 1.75, .22), br, .05); h.box((2.75, 1.1, 2.2), (.40, 1.2, 1.4), br, .06); h.box((2.8, 1.1, .6), (.10, 1.0, 1.2), pbr("#120c0a", 1), 0)
    for k in range(3):
        h.add(cyl((2.45, .82 + .16 * k, .14 + .07 * (k == 1)), (2.7, 1.35 - .14 * k, .14 + .07 * (k == 1)), .06, wood("#3a2214"), 8))
    h.done("hearth")
    fl = []
    for k in range(6):
        o = lathe([(.085 - .008 * k, 0), (.11 - .01 * k, .10), (.001, .42 - .04 * k)], glow(["#ff7a1c", "#ffb030", "#ffdf70"][k % 3], 9), (2.52, .80 + .12 * k, .20), 7); fl.append(o)
    L_ = light("POINT", (2.25, 1.1, .75), (0, 0, 0), fire, "#ff8a34", .30) if fire else None
    if tower:
        tw = tower_far(tower_at, .85)
        far_city(z=-12, n=22, r0=22, r1=60, front=PI, lit=.9)
    # table
    t = Group(); tw_ = wood("#7a5030", scale=3)
    t.box((0, .55, .74), (1.42, 1.0, .09), tw_, .03)
    for a in (-1, 1):
        for b in (-1, 1):
            t.box((a * .60, .55 + b * .38, .35), (.12, .12, .70), tw_, .02)
    if chairs:
        for s in (-1, 1):
            t.box((s * 1.12, .55, .46), (.52, .52, .08), tw_, .03)
            for a in (-1, 1):
                for b in (-1, 1):
                    t.box((s * 1.12 + a * .19, .55 + b * .19, .21), (.08, .08, .42), tw_, .015)
            for b in (-1, 1):
                t.box((s * 1.35, .55 + b * .20, .92), (.07, .07, .88), tw_, .015)
            for z in (.92, 1.22):
                t.box((s * 1.35, .55, z), (.05, .42, .13), tw_, .015)
    t.done("table")

    def flick(f, t_):
        for k, o in enumerate(fl):
            o.scale = (1, 1, 1 + .35 * math.sin(t_ * (9 + k) + k * 2)); o.keyframe_insert("scale", frame=f)
        if L_:
            key_light(L_, f, fire * (1 + .10 * math.sin(t_ * 11) + .07 * math.sin(t_ * 17.3)))
    return flick


SIT = dict(legR=(1.50, 1.50), legL=(1.50, 1.42))


def doorway():
    """the front door from inside: the night outside"""
    fog(*HOMEFOG)
    sky(**NIGHT, light=("#6a6fa0", .55))
    pl, tm = stone("#c9a67c", .8, .92, .8, bump=.15), wood("#4a2e1c", scale=4)
    g = Group()
    for k in range(17):
        g.box((-3.2 + .40 * k, -1.4, -.05), (.385, 5.0, .10), wood(["#6b4629", "#5d3c23", "#75502f"][k % 3], scale=3), .012)
    g.box((0, -1.4, -.20), (7.4, 5.4, .16), pbr("#140d0a", 1), 0)
    for s in (-1, 1):
        g.box((s * 2.15, 1.0, 1.5), (2.9, .22, 3.0), pl, 0)
        g.box((s * .74, .96, 1.18), (.16, .36, 2.36), tm, .03)
        g.box((s * 2.0, .88, 1.5), (.18, .14, 3.0), tm, .02)
    g.box((0, 1.0, 2.75), (1.6, .22, .70), pl, 0); g.box((0, .96, 2.42), (1.9, .36, .18), tm, .03)
    g.box((0, .86, 2.96), (7, .2, .2), tm, .02)
    g.done("wall")
    dr = Group()
    for k in range(4):
        dr.box((-.66 - .02, 1.25 + .33 * k, 1.17), (.09, .32, 2.3), wood("#6a4327", scale=5), .02)
    dr.done("door")
    cube((0, 20, -.1), (16, 38, .2), cobble(), 0)
    for k in range(4):
        for s in (-1, 1):
            h = house(k + 2 + (s > 0) * 2, lit=.9); h.location = (s * 6.4, 5 + 6.2 * k, 0); h.rotation_euler = (0, 0, -s * PI / 2)
    tower_far((.5, 34, 0), 1.1)
    light("AREA", (1.4, -3.4, 2.7), (0, -.2, 1.2), 230, "#ffab5a", 1.4)
    light("AREA", (-.2, 3.2, 3.4), (0, 0, 1.2), 240, "#7f9dff", 1.4)


def s10(d, ev):
    doorway()
    b, w = bram(), wren()
    sp = said(ev, "r1")
    M = Motes(24, ((-2, -2, .4), (2, 2, 2.6)), "#ffcf8a", (.003, .007), 4, 9)
    c = cam(3)

    def fr(f, t):
        m = sp(f)
        M.key(f)
        b.key(f, at=(.50, .35, 0), face=PI - .10, rR=(.25, .12, 0), rL=(-.05, .06, 0), bend=(0, 0, .05), aim=(-.4, 1.4, 1.2), aimw=.45, eyes="half", brows="flat", mouth="flat")
        tug = .03 * math.sin(max(0, t - .1) * 13) * math.exp(-max(0, t - .1) * 3)
        w.key(f, at=(-.30, -.02 + tug, 0), face=.42, handL=b.M["lL"] @ Vector((.10, -.05, -.36)), rR=(.1, .06, 0), bend=(-.06, 0, 0), head=(-.20, .03 * math.sin(t * 1.7), .12), eyes="open", brows="worry", mouth=m or "flat", look=(.5, -.5), blink=blinks(t, (.32, 1.9)) > .5)
        cam_key(c, f, (-.75 + .04 * t, -2.35 + .08 * t, .98), (-.04, .2, 1.05), 34, w.M["head"].translation, 0, .7)
    return fr


def s11(d, ev):
    doorway()
    b, w = bram(), wren()
    sp = said(ev, "b1")
    h = hammer()
    c = cam(3)

    def fr(f, t):
        m = sp(f)
        lo = K(t, (d - .9, 0), (d - .35, 1))
        b.key(f, at=(.12, .45, 0), face=-.18, rL=(.05, .08, 0), handR=(-.42, .28, 1.12), bend=(.12, 0, 0), aim=(-.45, -.85, .95), aimw=.75 * (1 - lo * .4), head=(0, 0, 0), eyes="soft" if t < d - .8 else "sad", brows="worry", mouth=m or "flat", look=(0, .5), blink=blinks(t, (.25, 1.5)) > .5)
        put(h, hammer_m((-.42, .28, 1.12), (-.25, .35, 1.0)), f)
        w.key(f, at=(-.50, -.72, 0), face=PI - .25, rR=(.1, .06, 0), rL=(.35, .06, 0), aim=(.1, .4, 1.8), aimw=1.0, eyes="open", brows="flat", mouth="flat")
        cam_key(c, f, (.42 + .03 * t, -2.65 + .07 * t, 1.40), (.0, .4, 1.48), 29, b.M["head"].translation, 0, .7)
    return fr


# ------------------------------------------------------------------------------- 3. the king
def throne_room():
    fog("#6a5480", .014, 6)
    sky(**DAY, light=("#a894c0", .60))
    g = Group()
    for i in range(-6, 7):
        for j in range(-8, 9):
            g.box((i * 1.2, j * 1.2 - 2, -.06), (1.19, 1.19, .12), pbr("#8f8494" if (i + j) % 2 else "#e2d8d4", .16, coat=.4), .008)
    mb = stone("#cdbfb8", .5, .5, .85, bump=.1)
    for k in range(4):
        g.box((0, 5.2 + .25 * k, .12 + .22 * k), (6.6 - .7 * k, 3.6 - .5 * k, .22), mb, .03)
    g.box((0, 8.4, 8.4), (15, .4, 17.2), bricks("#a596a4", "#6b6070", .8), 0)
    for s in (-1, 1):
        for j in range(4):
            y = -5 + 4.0 * j
            g.add(cyl((s * 5.0, y, 0), (s * 5.0, y, 8.6), .48, mb, 24)); g.box((s * 5.0, y, .25), (1.4, 1.4, .5), mb, .06)
            g.box((s * 5.0, y, .62), (1.15, 1.15, .25), bronze("#d9973a", None, .28), .05)
        for j in range(3):  # tall windows: light
            y = -3 + 4.0 * j
            g.box((s * 7.2, y, 4.2), (.12, 1.7, 5.6), glow("#ffe6b8", 3.2), .02)
        g.box((s * 7.3, 0, 8.4), (.2, 18, 17), bricks("#a596a4", "#6b6070", .8), 0)
    pur, gd = cloth("#5a2c70", 40, sheen=.5), bronze("#d9973a", None, .28)
    for x in (-3.4, 3.4):
        g.box((x, 8.1, 4.9), (1.5, .08, 5.2), pur, .02); g.box((x, 8.05, 2.35), (1.5, .10, .14), gd, .02)
        g.box((x, 8.04, 5.4), (.62, .06, .62), gd, .06, (0, PI / 4, 0))
    g.box((0, 1.2, .01), (1.9, 9.0, .03), cloth("#7a2a4a", 40), .008)
    # the throne: too big, too soft
    ty = 6.15
    g.box((0, ty + .75, 2.75), (2.3, .35, 3.7), gd, .10); g.box((0, ty + .60, 2.65), (1.9, .25, 3.2), pur, .10)
    g.box((0, ty, 1.25), (2.2, 1.5, .55), gd, .08); g.box((0, ty - .05, 1.58), (1.8, 1.4, .24), pur, .11)
    for s in (-1, 1):
        g.box((s * 1.05, ty - .1, 1.95), (.30, 1.4, .22), gd, .07); g.box((s * 1.05, ty - .1, 1.65), (.2, .2, .6), gd, .05)
        g.add(ico((s * 1.05, ty + .75, 4.75), .20, gd, 3))
    for k, (x, z, c, a) in enumerate(((-.62, 1.86, "#e8dcc8", .4), (.66, 1.88, "#c06a8a", -.5), (.45, 2.5, "#e8dcc8", .2))):
        g.box((x, ty + .32, z), (.62, .24, .42), cloth(c, 60, sheen=.5), .11, (.2, a, 0))
    g.done("hall")
    light("AREA", (-4.4, 1.5, 5.6), (0, 5, 1.8), 1100, "#ffe0b0", 2.4)
    light("AREA", (4.4, 7.6, 5.0), (0, 5, 2.0), 700, "#b48cff", 2.0)
    light("AREA", (1, -5.5, 5), (0, 1, 1.5), 700, "#ffd9b8", 3)
    return ty


def kpose(k, f, t, ty, **x):
    """sunk in the throne, his cheek on his fist"""
    k.key(f, at=(.10, ty - .22, 1.10), face=.10, legR=(1.50, 1.42), legL=(1.50, 1.30), pole=(-1, .2, -.6), poleL=(1, .1, -1), **{**dict(bend=(-.04, .14, 0), rR=(.62, .20, 0), eR=.75, handL=(.47, ty - .48, 2.55), head=(0, .10, 0)), **x})


def s12(d, ev):
    ty = throne_room()
    k, b = king(), bram()
    h = hammer()
    gs = [folk(9, True), folk(16, True)]
    M = Motes(50, ((-4, -3, .4), (4, 6, 6)), "#fff0cc", (.006, .014), 4, 9, (0, 0, -.05))
    c = cam(5)

    def fr(f, t):
        M.key(f)
        ya = K(t, (.9, 0), (1.5, 1), (2.5, 1), (3.0, 0))
        kpose(k, f, t, ty, head=(-.20 * ya, .10, 0), eyes="shut" if ya > .4 else "half", brows="flat", mouth="big" if ya > .5 else "smirk")
        b.key(f, at=(-.30, -.6, 0), face=PI, rL=(0, .10, 0), handR=(-1.02, -1.0, 1.25), aim=(.1, ty, 2.7), aimw=.8, eyes="half", brows="flat", mouth="flat")
        put(h, hammer_m((-1.02, -1.0, 1.25), (-.10, -.25, 1.0)), f)
        for s, g in zip((-1, 1), gs):
            g.key(f, at=(s * 2.6, 3.0, 0), face=.0 - s * .35, rR=(.1, .08, 0), rL=(.1, .08, 0), eyes="half", brows="flat", mouth="flat")
        u = K(t, (0, 0), (d, 1))
        cam_key(c, f, (.62 - .12 * u, -3.4 + .7 * u, 1.30), (-.12, 5.0, 2.45), 40, (0, ty, 2.4), 0, .8)
    return fr


def s13(d, ev):
    ty = throne_room()
    k = king()
    sp = said(ev, "k1")
    c = cam(3.5)

    def fr(f, t):
        k1 = ev["k1"][0]
        fl = K(t, (k1 - .10, 0), (k1 + .14, 1), (k1 + .55, .15))  # two fingers of one hand: that is all it takes him
        kpose(k, f, t, ty, rR=(.62 + .45 * fl, .20 + .10 * fl, 0), eR=.75 + .55 * fl, head=(-.02, .10 + .02 * math.sin(t * 1.6), -.06), eyes="half", brows="one" if t > 1.7 else "up", mouth=sp(f) or "smirk", look=(-.5, 0), blink=blinks(t, (.5, 2.7)) > .5)
        cam_key(c, f, (-.42 + .05 * t, ty - 3.35 + .10 * t, 2.42), (.10, ty, 2.44), 34, k.M["head"].translation, 0, .7)
    return fr


def s14(d, ev):
    ty = throne_room()
    b = bram(); gs = [folk(9, True), folk(16, True)]
    h = hammer()
    sp = said(ev, "b2")
    c = cam(3)

    def fr(f, t):
        H = hammer_m((.50, -1.05, 1.42), (.30, .85, .62))
        b.key(f, at=(0, -.8, 0), face=.0, rR=(.02, .10, 0), handL=(.50, -1.05, 1.42), pole=(.5, .3, -1), head=(-.06, 0, .03 * math.sin(t)), eyes="half" if t < 1.2 else "angry", brows="flat" if t < 1.2 else "angry", mouth=sp(f) or "flat", look=(0, -.5), blink=blinks(t, (.45, 2.6)) > .5)
        put(h, H, f)
        for s, g in zip((-1, 1), gs):
            g.key(f, at=(s * 1.75, 1.6, 0), face=-s * .15, aim=(0, -.8, 1.7), aimw=.6, eyes="half", brows="flat", mouth="flat")
        cam_key(c, f, (-.30 + .03 * t, -3.15 + .07 * t, 1.42), (.02, -.8, 1.60), 33, b.M["head"].translation, 0, .7)
    return fr


def s15(d, ev):
    ty = throne_room()
    k = king()
    sp = said(ev, "k2")
    c = cam(3)

    def fr(f, t):
        fl = K(t, (.35, 0), (.60, 1), (.95, .2))
        kpose(k, f, t, ty, rR=(.72 + .3 * fl, .85, 0), eR=1.15 - .75 * fl, head=(.05, .10, .22), eyes="shut" if t < .2 else "half", brows="flat", mouth=sp(f) or "flat", look=(-.5, 0) if t > .25 else (0, 0))
        cam_key(c, f, (-.42, ty - 2.3 + .12 * t, 2.42), (.10, ty, 2.62), 38, k.M["head"].translation, 0, .5)
    return fr


def s16(d, ev):
    """the bell goes into the fire, and stops being a bell"""
    fog("#2a1210", .022, 4)
    world("#4a2a2c", .5)
    cube((0, 5.6, 4), (16, .4, 12), bricks("#5f4a48", "#2a1c1c", 1.0), 0); cube((0, 0, -.1), (16, 14, .2), stone("#4a4042", .8), 0)
    LV = 1.62  # the level of the metal
    pot = lathe([(1.30, 0), (1.72, .5), (1.90, 1.35), (1.98, 1.80), (1.90, 1.86), (1.74, 1.80), (1.70, 1.35), (.001, 1.2)], metal("#3a3436", .6), (0, 1.9, 0), 64)
    for k in range(3):
        a = PI * (.5 + 2 * k / 3)
        cube((2.0 * math.cos(a), 1.9 + 2.0 * math.sin(a), .55), (.34, .34, 1.3), metal("#2c282a", .6), .05, (0, 0, a))
    g_ = N("molten")
    n = g_.n("ShaderNodeTexNoise", Vector=g_.coord("Object"), Scale=1.7, Detail=4, Distortion=1.4).outputs[0]
    g_.emit(g_.ramp(n, [(.36, "#ff3a02"), (.54, "#ff7410"), (.72, "#ffb040")]), 2.6)
    mo = lathe([(1.735, 0), (.001, .015)], g_.m, (0, 1.9, LV), 64)
    # the bell: bronze above, and hotter and hotter towards the metal; it loses its shape from the bottom up
    h = N("hot")
    z = h.n("ShaderNodeSeparateXYZ", Vector=h.n("ShaderNodeNewGeometry").outputs["Position"]).outputs[2]
    u = h.math("SUBTRACT", z, LV)
    noise = h.noise(2.4, 3)
    e_ = h.math("ADD", u, h.math("MULTIPLY", noise, .45))
    col = h.ramp(e_, [(.10, "#ffb040"), (.38, "#ff6a10"), (.70, "#d82c06"), (.98, "#2a0a04")])
    st_ = h.n("ShaderNodeMapRange", {"clamp": True}, Value=e_).outputs[0]
    st_.node.inputs["From Min"].default_value, st_.node.inputs["From Max"].default_value, st_.node.inputs["To Min"].default_value, st_.node.inputs["To Max"].default_value = .15, 1.05, 2.6, 0
    h.pbr(Base_Color="#a8642a", Metallic=1.0, Roughness=.34, Emission_Color=col, Emission_Strength=st_, Normal=h.bump(noise, .10, .03))
    e, cl = bell(1.12, h.m)
    for o in list(cl.children):
        bpy.data.objects.remove(o, do_unlink=True)
    parts = []
    for o in [*e.children]:
        if o.type != "MESH":
            continue
        me = o.data
        v = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get("co", v); v = v.reshape(-1, 3)
        M_ = np.array(o.matrix_basis)
        w = v @ M_[:3, :3].T + M_[:3, 3]
        hgt = np.clip(-w[:, 2] / (1.75 * 1.12), 0, 1)  # 0 crown .. 1 lip
        an = np.arctan2(w[:, 1], w[:, 0])
        q = w.copy()
        s_ = 1 + hgt ** 1.5 * (.30 + .10 * np.sin(an * 3 + 1) + .07 * np.sin(an * 5 + 2)) - .10 * np.sin(PI * hgt)
        q[:, 0] = w[:, 0] * s_ + .20 * (1 - hgt) ** 1.2; q[:, 1] = w[:, 1] * s_
        q[:, 2] = w[:, 2] * (1 - .20 * hgt) - .16 * (1 - hgt) + .07 * np.sin(an * 2 + .5) * hgt
        q = (q - M_[:3, 3]) @ np.linalg.inv(M_[:3, :3]).T
        o.shape_key_add(name="Basis"); sk = o.shape_key_add(name="melt")
        sk.data.foreach_set("co", q.astype(np.float32).ravel()); parts.append(sk)
    light("POINT", (0, 1.9, 2.6), (0, 0, 0), 420, "#ff7a24", 1.0)
    light("AREA", (-3.0, -2.6, 4.6), (0, 1.9, 2.6), 380, "#ffb070", 1.4)
    light("AREA", (3.4, 3.4, 5.4), (0, 1.9, 2.8), 520, "#7f7aff", 1.4)
    ch = metal("#4a4648", .5)
    lk = [cube((0, 0, 0), (.20, .06, .34) if k % 2 else (.06, .20, .34), ch, .03) for k in range(22)]
    M = Motes(46, ((-2.2, .2, 1.8), (2.2, 3.6, 5.4)), "#ff9a3c", (.006, .015), 10, 5, (0, 0, 1.2), .2)
    c = cam(4)

    def fr(f, t):
        z = 4.05 - .30 * t - .10 * t * t
        m = K(t, (0, .10), (d, 1), e=lambda q: q ** 1.3)
        e.location = (0, 1.9, z); e.rotation_euler = (0, .035 * math.sin(t * 1.6), 0)
        e.keyframe_insert("location", frame=f); e.keyframe_insert("rotation_euler", frame=f)
        for sk in parts:
            sk.value = m; sk.keyframe_insert("value", frame=f)
        for k, o in enumerate(lk):
            o.location = (.22 * m * max(0, 1 - k / 5), 1.9, z + .30 - .18 * m + .27 * k); o.keyframe_insert("location", frame=f)
        mo.rotation_euler = (0, 0, t * .25); mo.keyframe_insert("rotation_euler", frame=f)
        M.key(f)
        u = K(t, (0, 0), (d, 1))
        cam_key(c, f, (-1.5 + .5 * u, -4.4 + .35 * u, 3.5 - .15 * u), (0, 1.9, 2.75 - .30 * u), 27, (0, 1.2, 2.6), 0, .8)
    return fr


# ------------------------------------------------------------------------------- 4. three nights
def s17a(d, ev):
    """the lights go out"""
    fog("#141c44", .0085, 14)
    sky(**NIGHT, light=("#4658a0", .65))
    cube((0, 40, -.5), (240, 160, 1), cobble("#4a4a5c", .4), 0)
    r = np.random.default_rng(3)
    H = [house(i, detail=False, lit=[.95, .93, .91, .89, .87][i]) for i in range(5)]
    for h in H:
        h.location = (0, 0, -900)
    k = 0
    for row in range(8):
        for x in np.arange(-32, 33, 7.4):
            if row > 3 and abs(x - 9) < 5 and row in (4, 5):
                continue
            dup(H[(k * 7 + row) % 5], (x + (row % 2) * 3 + r.uniform(-.8, .8), row * 8.4 + r.uniform(-1, 1), row * .9), (0, 0, r.uniform(-.15, .15) + (r.integers(0, 2) * PI / 2)), r.uniform(.95, 1.2)); k += 1
    cube((0, 90, 0), (240, 60, 14), ground_mat("#1c2a30", "#2c3a40", .06), 0)
    D = dome(9.4); D.location = (-9, 66, 9)
    tower_far((9.5, 38, 4), 1.2, lit=False, bell_=False)
    light("SUN", (1.0, .7, .9), (0, 0, 0), 3.2, "#8fabff", .04)
    light("SUN", (-1, -1, 1), (0, 0, 0), 1.5, "#7f8fe0", .1)
    ms = [m for m in bpy.data.materials if m.name.startswith("e") and any(n.type == "EMISSION" and abs(n.inputs[1].default_value - 2.6 * l) < 1e-3 for n in m.node_tree.nodes for l in (.95, .93, .91, .89, .87))]
    em = []
    for m in ms:
        for n in m.node_tree.nodes:
            if n.type == "EMISSION" and .87 * 2.6 - .01 < n.inputs[1].default_value < .95 * 2.6 + .01:
                em.append(n)
    c = cam(16)

    def fr(f, t):
        for i, n in enumerate(em):
            v = 2.5 * (1 - K(t, (.45 + .72 * i, 0), (.62 + .72 * i, 1))) + (.0 if i else .0)
            n.inputs[1].default_value = v; n.inputs[1].keyframe_insert("default_value", frame=f)
        u = K(t, (0, 0), (d, 1))
        cam_key(c, f, (-1.5 + 2.5 * u, -24, 16 + 1.5 * u), (0, 40, 9.0), 27, (0, 20, 5), 0, 3)
    return fr


def s17b(d, ev):
    fog(*HOMEFOG)
    sky(**NIGHT, light=("#4a5690", .55))
    fl = home(tower=False, fire=0, chairs=False)
    for o in list(bpy.data.objects):
        if o.name.startswith(("table",)):
            o.location = (0, 0, -50)
        if o.name.startswith("lathe") and o.location.x > 2.4:
            o.location.z = -50
    bd = Group(); wd = wood("#5a3a22", scale=3)
    bd.box((.35, 1.45, .30), (2.9, 1.5, .22), wd, .04); bd.box((.35, 1.45, .50), (2.8, 1.42, .28), cloth("#d8cbb0", 50), .10)
    bd.box((1.30, 1.45, .72), (.62, 1.1, .24), cloth("#efe6d4", 50), .11); bd.box((-.30, 1.50, .60), (1.7, 1.46, .22), cloth("#3c5a7a", 40), .10)
    for x in (-1.12, 1.82):
        bd.box((x, 1.45, .62), (.14, 1.6, 1.2), wd, .05)
    bd.done("bed")
    light("AREA", (-1.15, 2.2, 2.0), (.0, .3, .9), 210, "#8fabff", 1.0)
    light("AREA", (-2.2, -2.4, 2.4), (.2, .8, 1.2), 95, "#7f95e8", 1.6)
    light("AREA", (2.5, -1.2, 1.2), (.2, .8, 1.2), 22, "#ffab5a", .8)
    b = bram(); h = hammer()
    M = Motes(26, ((-2.2, -1, .4), (2.2, 2, 2.6)), "#bcd0ff", (.003, .007), 3, 9)
    c = cam(3.5)

    def fr(f, t):
        M.key(f)
        tp = max(0, math.sin(t * 15)) * .05
        b.key(f, at=(.20, .82, -.10), face=0, legR=(1.42, 1.42), legL=(1.42, 1.42 - tp * 3), bend=(.16, 0, 0), handR=(.02, .33, .90), handL=(.40, .33, .90), head=(-.12, 0, .22 * math.sin(max(0, t - .7) * 1.6)), eyes="wide", brows="worry", mouth="flat", look=(math.copysign(.5, math.sin(max(0, t - .7) * 1.6)) if t > .9 else 0, 0), blink=blinks(t, (.62, 1.95)) > .5)
        put(h, hammer_m((1.02, .62, .52), (.05, .12, 1)), f)
        cam_key(c, f, (-.35, -2.5 + .10 * t, 1.12), (.18, .8, 1.15), 27, b.M["head"].translation, 0, .6)
    return fr


def dinner(tower=True):
    fog(*HOMEFOG)
    sky(**NIGHT, light=("#8a6a80", .50))
    fl = home(tower=tower, fire=190)
    light("AREA", (-1.6, -2.3, 2.6), (0, .5, 1.1), 90, "#ffc48a", 1.3)
    light("AREA", (-1.15, 2.1, 2.0), (.0, .3, 1.0), 60, "#7f9dff", 1.0)
    g = Group()
    for x in (-.42, .42):
        g.add(lathe([(.09, 0), (.17, .05), (.19, .11), (.175, .11), (.15, .06), (.001, .055)], pbr("#b86a3c", .4, coat=.4), (x, .42, .785), 24))
        g.add(lathe([(.165, 0), (.001, .003)], pbr("#d8872c", .25, coat=.5), (x, .42, .862), 24))
    g.box((0, .72, .85), (.40, .22, .15), pbr("#b8732c", .7, bump=(14, .4, .01), var=.2), .07); g.box((-.02, .72, .80), (.6, .34, .03), wood("#8a6238"), .01)
    g.add(cyl((.02, .42, .785), (.02, .42, .95), .035, pbr("#f2e6c8", .5), 12))
    g.done("supper")
    fm = lathe([(.012, 0), (.022, .02), (.001, .075)], glow("#ffd070", 18), (.02, .42, .955), 8)
    light("POINT", (.02, .36, 1.12), (0, 0, 0), 26, "#ffb050", .05)
    b, w = bram(), wren()
    return fl, b, w, fm


def sup(b, w, f, t, bx, wx, lean_b=0, lean_w=0, spoon=True):
    b.key(f, at=(-1.0, .55, -.22), face=PI / 2 - .30, **SIT, **{**dict(bend=(.10 + lean_b, 0, 0), handR=(-.58, .28, .87), handL=(-.62, .80, .86), aim=(.95, -.55, 1.25), aimw=.9), **bx})
    w.key(f, at=(.98, .55, .10), face=-PI / 2 + .30, **SIT, **{**dict(bend=(.08 + lean_w, 0, 0), handR=(.66, .78, .87), handL=(.62, .30, .88), aim=(-.95, -.45, 1.5), aimw=.9), **wx})


def s18(d, ev):
    fl, b, w, fm = dinner()
    M = Motes(9, ((-2.4, .2, .8), (2.4, 2.2, 2.4)), "#ffcf8a", (.003, .005), 3, 9)
    c = cam(4)

    def fr(f, t):
        fl(f, t); M.key(f)
        e = .5 + .5 * math.sin(t * 2.6 - .8)
        sup(b, w, f, t, dict(eyes="soft", brows="worry" if t < 1.6 else "up", mouth="flat" if t < 1.8 else "smile", blink=blinks(t, (1.0, 3.0)) > .5), dict(handL=(.56 + .10 * e, .24 + .06 * e, .90 + .22 * e), eyes="open" if t < 2.4 else "happy", brows="up", mouth="a" if e > .75 and t < 2.3 else "smile", blink=blinks(t, (.7, 2.0)) > .5))
        u = K(t, (0, 0), (d, 1))
        cam_key(c, f, (-.10 + .2 * u, -3.25 + .35 * u, 1.55 - .06 * u), (.0, .7, 1.20), 23.5, (0, .4, 1.2), 0, .7)
    return fr


def s19(d, ev):
    fl, b, w, fm = dinner(False)
    sp = said(ev, "r2")
    c = cam(2.6)

    def fr(f, t):
        fl(f, t)
        sup(b, w, f, t, dict(eyes="soft", brows="flat", mouth="flat"), dict(eyes="open", brows="up", mouth=sp(f) or "smile", look=(0, 0), head=(-.05, .05 * math.sin(t * 2), 0), blink=blinks(t, (.9,)) > .5))
        cam_key(c, f, (-.95 + .05 * t, -.45, 1.28), (.90, .5, 1.20), 36, w.M["head"].translation, 0, .6)
    return fr


def table_for_two(cake=False):
    """the same side of the same table: once with her alone at it, once with both of them"""
    fog(*HOMEFOG)
    sky(**NIGHT, light=("#8a6a80", .50))
    fl = home(tower=True, fire=150, chairs=False)
    light("AREA", (-1.7, -1.9, 2.5), (0, 1.2, 1.1), 105, "#ffc48a", 1.3)
    light("AREA", (2.3, -1.2, 2.4), (.2, 1.2, 1.2), 40, "#8f9dff", 1.0)
    g = Group()
    wd = wood("#6a4327", scale=3)
    g.box((0, 1.38, .46), (1.9, .46, .09), wd, .03)
    for x in (-.8, .8):
        g.box((x, 1.38, .21), (.10, .36, .42), wd, .02)
    if cake:
        x, y = -.02, .52
        g.add(lathe([(.20, 0), (.20, .13), (.18, .15), (.001, .15)], pbr("#f3e3cf", .6, bump=(20, .2, .005)), (x, y, .797), 40))
        g.add(lathe([(.205, .10), (.215, .125), (.19, .162), (.001, .164)], pbr("#d8637a", .35, coat=.5), (x, y, .797), 40))
        g.add(lathe([(.27, 0), (.28, .012), (.001, .014)], pbr("#e8e2d8", .3, coat=.5), (x, y, .786), 40))
        g.add(lathe([(.15, 0), (.19, .012), (.18, .016), (.001, .012)], pbr("#e8e2d8", .3, coat=.5), (-.52, .60, .786), 40))  # his plate
        fl_ = []
        for i in range(8):
            a = 2 * PI * i / 8
            p = (x + .13 * math.cos(a), y + .13 * math.sin(a), .957)
            g.add(cyl(p, (p[0], p[1], p[2] + .085), .011, pbr(["#f2e6c8", "#7fb4d8"][i % 2], .5), 10))
            fl_.append(lathe([(.008, 0), (.014, .012), (.001, .046)], glow("#ffd070", 14), (p[0], p[1], p[2] + .09), 10))
        light("POINT", (x, y - .16, 1.20), (0, 0, 0), 20, "#ffb050", .05)
    else:
        for x in (-.40, .40):
            g.add(lathe([(.09, 0), (.17, .05), (.19, .11), (.175, .11), (.15, .06), (.001, .055)], pbr("#b86a3c", .4, coat=.4), (x, .62, .785), 24))
            g.add(lathe([(.165, 0), (.001, .003)], pbr("#d8872c", .25, coat=.5), (x, .62, .862), 24))
        g.box((0, .84, .86), (.34, .20, .14), pbr("#b8732c", .7, bump=(14, .4, .01), var=.2), .065); g.box((0, .84, .80), (.52, .30, .03), wood("#8a6238"), .01)
        g.add(cyl((.02, .34, .785), (.02, .34, .93), .035, pbr("#f2e6c8", .5), 14))
        fl_ = [lathe([(.012, 0), (.022, .02), (.001, .075)], glow("#ffd070", 14), (.02, .34, .935), 10)]
        light("POINT", (.02, .40, 1.10), (0, 0, 0), 22, "#ffb050", .05)
    g.done("supper")
    M = Motes(9, ((-2.0, .4, 1.0), (2.0, 2.2, 2.4)), "#ffcf8a", (.003, .005), 3, 9)

    def live(f, t):
        fl(f, t); M.key(f)
        for i, o in enumerate(fl_):
            o.scale = (1, 1, 1 + .2 * math.sin(t * 12 + 2 * i)); o.keyframe_insert("scale", frame=f)
    return live


def s09(d, ev):
    """a birthday, and a place laid next to her"""
    live = table_for_two(True)
    w = wren()
    c = cam(3)

    def fr(f, t):
        live(f, t)
        lk = K(t, (.45, 0), (.95, 1), (d - 1.0, 1), (d - .5, .1))  # to the empty place, and back to the candles
        w.key(f, at=(.44, 1.34, .06), face=-.12, **SIT, bend=(.10, 0, .04 * lk), handR=(.16, .94, .89), handL=(.70, .94, .89), aim=(-.55, .95, 1.05), aimw=.72 * lk, head=(.20 * (1 - lk) + .02, 0, 0), eyes="sad", brows="sad", mouth="flat" if t < d - .8 else "sad", look=(0, .5) if lk < .5 else (-.5, 0), blink=blinks(t, (.45, d - .85)) > .5)
        cam_key(c, f, (.22 - .05 * t, -2.05 + .12 * t, 1.46), (.10, 1.2, 1.14), 31, (.4, 1.05, 1.2), 0, .6)
    return fr


def s20(d, ev):
    """and the same joke"""
    live = table_for_two()
    b, w = bram(), wren()
    c = cam(3)

    def fr(f, t):
        live(f, t)
        lg = K(t, (.55, 0), (.95, 1), (d - 1.9, 1), (d - 1.2, .12))  # he says something. they both go. then he just looks at her
        l = math.sin(t * 13) * .030 * lg
        b.key(f, at=(-.42, 1.36, -.20), face=.10, **SIT, hip=(0, 0, .012 * lg * math.sin(t * 13)), bend=(.04 + .06 * lg, 0, .06), handR=(-.66, .88, .89), handL=(-.16, .92, .89), aim=(.45, .80, 1.22), aimw=.62, head=(l - .10 * lg, 0, 0), eyes="happy" if lg > .3 else "soft", brows="up" if t < d - 1.4 else "worry", mouth="grin" if lg > .3 else "smile" if t > 1 else ("a" if math.sin(t * 17) > 0 else "e"), blink=blinks(t, (d - .7,)) > .5)
        w.key(f, at=(.44, 1.34, .06), face=-.12, **SIT, hip=(0, 0, .014 * lg * math.sin(t * 13 + 1)), bend=(.02 - .06 * lg, 0, -.05), handR=(.22, .92, .89), handL=(.62, .92, .89), aim=(-.42, .75, 1.75), aimw=.60, head=(-l - .12 * lg, 0, 0), eyes="happy" if lg > .3 else "open", brows="up", mouth="big" if lg > .3 else "smile")
        cam_key(c, f, (.10 - .04 * t, -2.05 + .10 * t, 1.46), (.0, 1.2, 1.22), 30, (0, 1.05, 1.4), 0, .6)
    return fr


def s21(d, ev):
    """the ground breathes in"""
    fog("#232a58", .012, 6)
    sky(**dict(NIGHT, low="#6a5a90"), light=("#5a6db4", .7))
    n, L = 6, 6.4
    st_ = street(0, tower=False, ground=False)
    H = []
    for k in range(n):
        for s in (-1, 1):
            h = house((k + (3 if s > 0 else 0)) % 9, lit=.0 if (k + s) % 3 else .9)
            h.location = (s * 6.0, k * L, 0); h.rotation_euler = (0, 0, -s * PI / 2); H.append((h, s, k * L))
    tw = tower_far((0, n * L + 8, 0), 1.15, lit=False, bell_=False)
    # paving as its own stones, so it can lift
    r = np.random.default_rng(2)
    P = []
    cb = [stone(c, 1.4, .75, .7) for c in ("#67636e", "#77727c", "#5a5762")]
    for i in range(-5, 6):
        for j in range(-7, 40):
            x, y = i * .60 + (j % 2) * .30, j * .52
            o = cube((x, y, -.14), (.56, .48, .34), cb[(i * 3 + j * 5) % 3], .07, (0, 0, r.uniform(-.05, .05)))
            P.append((o, x, y, r.uniform(.7, 1.3), r.uniform(-1, 1), r.uniform(-1, 1)))
    cube((0, 10, -.62), (9, 40, .3), pbr("#17141c", 1), 0)
    light("AREA", (-3, -4.5, 6), (0, 3, .5), 700, "#8fabff", 2.5)
    light("AREA", (2.6, 9, 6), (0, 4, 0), 800, "#a88cff", 2.0)
    br = ev["br"]
    dm = dust("#8f8aa8")
    pf = [Puffs(9, dm, k) for k in range(2)]
    ch = Chunks(16, cb[0], (.05, .14), 4)
    bird = []
    for k in range(14):
        a = [pyobj("w", [(0, .10, 0), (0, -.10, 0), (s * .36, 0, .04)], [(0, 1, 2)], pbr("#0c0d18", .9)) for s in (-1, 1)]
        bird.append((a, r.uniform(-2.5, 2.5), r.uniform(6, 22), r.uniform(4, 7.5), r.uniform(0, 6), r.uniform(.7, 1.4)))
    c = cam(8)

    def swell(y, t):
        u = K(t, (br, 0), (br + 1.6, 1), (br + 2.1, 1), (br + 3.4, .35))
        return u * 1.15 * math.exp(-((y - 9) / 7.0) ** 2), u

    def fr(f, t):
        for o, x, y, q, a, b in P:
            h, u = swell(y, t)
            sh = .03 * math.sin(t * 34 + x * 9 + y * 5) * (u if t < br + 3.4 else 0)
            o.location = (x, y, -.14 + h * (1 - .05 * x * x) + .10 * u * (q - .7) + sh * .5)
            o.rotation_euler = (a * .13 * u, b * .13 * u, 0)
            o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        for h, s, y in H:
            e, u = swell(y, t)
            h.location = (s * 6.0, y, e * .8); h.rotation_euler = (0, s * .06 * e, -s * PI / 2)
            h.rotation_mode = "XYZ"
            h.keyframe_insert("location", frame=f); h.keyframe_insert("rotation_euler", frame=f)
        tw.location.z = swell(20, t)[0] * 2; tw.rotation_euler = (0, .03 * swell(9, t)[0], 0)
        tw.keyframe_insert("location", frame=f); tw.keyframe_insert("rotation_euler", frame=f)
        pf[0].key(f, t - br - .3, (-1.4, 6, .3), (2, 4, 1.2), (.12, .38), 2.4, 1.0, spread=(1.5, 4, .2))
        pf[1].key(f, t - br - .5, (1.4, 9, .4), (2, 4, 1.4), (.12, .40), 2.4, 1.0, spread=(1.5, 4, .2))
        for a, x, y, z, ph, sp in bird:
            v = max(0, t - br - .25)
            on = v > 0
            p = Vector((x + math.sin(ph) * v * 1.4, y - v * 2.4 * sp, z + v * 2.2 * sp))
            fl = math.sin(t * 24 + ph) * .9
            for s, o in zip((-1, 1), a):
                o.location = p if on else (0, 0, -90); o.rotation_euler = (0, -s * fl, math.sin(ph) * .5)
                o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        sk = K(t, (br, 0), (br + 1.2, 1), (br + 3, .5))
        cam_key(c, f, (.35, -4.2 + .10 * t, .80), (0, 9, 2.7 + .25 * swell(9, t)[0]), 23, (0, 6, .8), .015 * sk * math.sin(t * 6), 1 + 5 * sk)
    return fr


# ------------------------------------------------------------------------------- 5. he gets up
GMIST = "#4a4678"


def giant_sky():
    fog(GMIST, .0030, 20)
    sky(**STORM, light=("#7a7ab8", .60))
    light("SUN", (-1.1, -1.0, .75), (0, 0, 0), 5.2, "#ffb48a", .04)
    light("SUN", (1.3, .8, .7), (0, 0, 0), 4.2, "#7f9dff", .04)


def s22(d, ev):
    fog("#3a3a70", .010, 8)
    sky(**STORM, light=("#6f7ab8", .65))
    cube((0, 60, -.5), (300, 200, 1), ground_mat("#2f4030", "#4a5238", .12), 0)
    cube((0, 16, .01), (3.4, 60, .05), ground_mat("#6a5844", "#8a7458", .8), 0)
    hl = ground_mat("#2f4a2c", "#50623a", .05)
    for x, y, s in ((-34, 96, 26), (32, 100, 28), (0, 120, 24)):
        ico((x, y, -8), s, hl, 4)
    for k in range(18):
        t_ = tree(1.0 + .5 * (k % 3) / 2); t_.location = ((-1 if k % 2 else 1) * (4.5 + (k * 37 % 9)), 4 + k * 3.1, 0)
    light("AREA", (-2.6, -3.4, 3.6), (0, .2, 1.0), 300, "#ffbf90", 1.4)
    light("AREA", (2.4, 3.6, 3.2), (0, .2, 1.0), 330, "#7f9dff", 1.2)
    b, w = bram(), wren()
    pf = Puffs(10, dust("#8f86a0"), 3)
    c = cam(3.5)

    def fr(f, t):
        run = t - 1.45
        sh = .012 * math.sin(t * 31)
        g = K(t, (1.15, 0), (1.45, 1))
        off = K(t, (1.10, 0), (1.55, 1))
        b.key(f, at=(-.42, 0, 0), face=.95 + .9 * g, hip=(0, 0, -.30 * (1 - .6 * g)), legR=(1.25 * (1 - g) + .2, 1.55 * (1 - g) + .3), legL=(.10, 1.25 * (1 - g) + .1), bend=(.22, 0, 0), handR=(.10, -.20, 1.02), handL=(.16, .14, 1.02), wR=1 - off, wL=1 - off, rR=(1.2 - 1.0 * K(t, (2.0, 0), (2.7, 1)), .1, 0), rL=(1.4 - 1.25 * K(t, (1.9, 0), (2.5, 1)), .1, 0), aim=(.42, -.30 + 2.6 * max(0, run), 1.05), aimw=.8, eyes="wide", brows="worry", mouth="a" if .2 < t < 1.1 and math.sin(t * 16) > 0 else "e", blink=False)
        tn, am, rn = K(t, (1.22, 0), (1.62, 1)), K(run, (-.05, 0), (.22, 1)), max(0, run)
        go = rn - .12 * (1 - math.exp(-rn / .12))
        w.key(f, at=(.42 + .1 * go, -.04 + 3.2 * go, 0), face=-.95 - (PI - .93) * tn, **walk(rn, .46, .85 * am, .05 * am), aim=(-.42, -.42, 1.5), aimw=.9 * (1 - tn), eyes="wide", brows="sad", mouth="flat", look=(0, 0))
        pf.key(f, t - 1.5, (.45, .6, .1), (.6, 1.4, .3), (.05, .12), .9, .7, spread=(.2, .8, .05))
        cam_key(c, f, (.15, -3.3 + .05 * t, 1.12 + sh), (.02, .6, 1.28 + sh), 27, (0, 0, 1.2), .01 * math.sin(t * 8), 2)
    return fr


def rise(G, f, t, up, z0=-20.5, z1=95.0, T_=3.6, arms=True):
    """from two hills and a dome to a man"""
    u = K(t, (up, 0), (up + T_, 1), e=lambda q: q * q * (3 - 2 * q))
    z = z0 + (z1 - z0) * u
    sh = .5 * math.sin(t * 27) * (1 - u) * (1 if t > up else 0)
    lid = K(t, (up + .30 * T_, 0), (up + .42 * T_, .85))
    G.key(f, T(sh * .4, 0, z), head=(.42 - .42 * K(t, (up + .2 * T_, 0), (up + .7 * T_, 1)) , 0, 0), lid=lid, arms=dict(R=((-40, -6, z - 28), (-34, -22, z - 52)), L=((40, -4, z - 29), (35, -20, z - 54))), hands=dict(R=R(-1.0, 0, .2), L=R(-1.0, 0, -.2)), curl=(.35, .35))
    return u


def s23(d, ev):
    """the hills stand up"""
    giant_sky()
    cube((0, 0, -2), (1200, 900, 4), ground_mat("#2f4030", "#4a5238", .05), 0)
    cube((0, -120, .06), (3.6, 110, .05), ground_mat("#6a5844", "#8a7458", .8), 0)
    G = Giant()
    r = np.random.default_rng(8)
    H = [house(i, detail=False, lit=.95) for i in range(3)]
    HS = []
    for k in range(30):
        a = r.uniform(0, 2 * PI); q = r.uniform(42, 70)
        HS.append((dup(H[k % 3], (q * math.cos(a), q * .6 * math.sin(a) - 4, 0), (0, 0, r.uniform(0, 6)), 1.0), r.uniform(-1, 1), r.uniform(-1, 1)))
    for h in H:
        h.location = (0, 0, -900)
    for k in range(16):
        t_ = tree(2.2); t_.location = ((-1 if k % 2 else 1) * r.uniform(9, 40), r.uniform(-120, -78), 0)
    mound = stone("#5b4a3a", .10, .95, .6, "#4f6b2c")
    MD = []
    for k in range(34):
        a = 2 * PI * k / 34
        o = cube((0, 0, 0), tuple(r.uniform(8, 19, 3)), mound, 0); bevel(o, 2.2, 3); MD.append((o, a, r.uniform(38, 52), r.uniform(-.6, .6, 3)))
    ch = Chunks(46, stone("#5b4a3a", .3, .95, .6), (1.0, 5.0), 3)
    pf = [Puffs(22, dust("#a08c98"), k) for k in (1, 2)]
    w = wren()
    light("AREA", (-3, -153, 4), (0, -147, 1), 240, "#ffbf90", 1.5)
    up = ev["up"] - .15
    c = cam(14)

    def fr(f, t):
        u = rise(G, f, t, up, T_=d - up + 1.4)
        g = K(t, (up, 0), (up + .9, 1))
        for o, a, q, e in MD:
            o.location = (q * math.cos(a), q * .72 * math.sin(a), -9 + 12 * g + 1.0 * math.sin(t * 25 + a * 5) * g * (1 - u)); o.rotation_euler = tuple(e * (1 + g))
            o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        for o, a, b in HS:
            o.rotation_euler = (a * .35 * g, b * .35 * g, o.rotation_euler[2]); o.keyframe_insert("rotation_euler", frame=f)
        ch.key(f, t - up - .15, (0, -26, 4), (0, -6, 26), 14, 34, 16, .9)
        for k, p in enumerate(pf):
            p.key(f, t - up + .05, ((-1) ** k * 22, -34, 2), (26, 18, 16), (4, 10), 3.6, 1.6, spread=(26, 8, 2))
        j = g * math.sin(t * 29) * .03
        w.key(f, at=(.05, -147.2, j), face=PI, bend=(-.10 * g, 0, 0), rR=(-.1, .25 * g + .05, 0), rL=(-.1, .25 * g + .05, 0), aim=(0, 0, 20 + 75 * u), aimw=1.0, eyes="wide", brows="up", mouth="o")
        cam_key(c, f, (-.55, -151.4, .78), (.0, -100, 9.5 + 23 * u), 25, (0, -60, 20) if t > .2 else None, 0, 1 + 7 * g)
    return fr


def s24(d, ev):
    """how big"""
    giant_sky()
    cube((0, 0, -2), (1200, 900, 4), ground_mat("#2f4030", "#4a5238", .05), 0)
    G = Giant()
    ch = Chunks(40, stone("#5b4a3a", .3, .95, .6), (.8, 3.4), 3)
    pf = [Puffs(20, dust("#a08c98"), k) for k in (1, 2)]
    c = cam(18)

    def fr(f, t):
        u = K(t, (0, 0), (d, 1))
        G.key(f, T(0, 0, 90 + 5 * u), head=(.18 - .12 * u, 0, .10), lid=.8, arms=dict(R=((-42, 2, 66 + 4 * u), (-46, -18, 46 + 8 * u)), L=((41, 0, 65), (38, -16, 42))), hands=dict(R=R(-1.0, 0, .2), L=R(-1.1, 0, -.2)), curl=(.5, .4))
        ch.key(f, t + .5, (0, -8, 95), (0, -4, 4), 11, 36, 7, 1.2)
        for k, p in enumerate(pf):
            p.key(f, t + 1.0, ((-1) ** k * 24, -24, 2), (22, 14, 12), (4, 11), 4.0, 1.0, spread=(22, 10, 2))
        cam_key(c, f, (-16 + 5 * u, -96, 7), (1, 0, 74), 20, (0, -8, 95), .04, 16)
    return fr


def s25(d, ev):
    """everyone, led from the front"""
    fog("#54486e", .014, 8)
    sky(**STORM, light=("#8a80b8", .70))
    street(7, w=7.0, tower=False)
    G = None
    light("AREA", (-3.2, -6, 6), (0, 0, 1.0), 900, "#ffbf90", 2.4)
    light("AREA", (3, 12, 9), (0, 3, 1), 1300, "#8f9dff", 3)
    k = king(crown=True)
    for o in k.E["head"].children:
        pass
    F = [folk(i, armor=i in (2, 7)) for i in range(9)]
    r = np.random.default_rng(6)
    X = [(-1.7, 3.2), (1.6, 3.6), (-.6, 4.6), (2.4, 5.4), (-2.5, 5.6), (.7, 6.2), (-1.5, 7.4), (1.9, 8.0), (-.2, 8.8)]
    ch = Chunks(26, stone("#7a6a70", .8), (.10, .5), 5)
    pf = Puffs(26, dust("#a596ac"), 2)
    c = cam(5)

    def fr(f, t):
        v = 3.4
        kw = walk(t, .40, .95, .07)
        kw["rR"], kw["rL"] = (2.75, .35, 0), (2.75, .35, 0)
        k.key(f, at=(.05 + .10 * math.sin(t * 5), 1.6 - 1.05 * t, 0), face=0, **{k_: v_ for k_, v_ in kw.items()}, eR=.7, eL=.7, head=(-.10, 0, .08 * math.sin(t * 16)), eyes="wide", brows="worry", mouth="big" if math.sin(t * 9) > -.5 else "o")
        for i, (p, (x, y)) in enumerate(zip(F, X)):
            q = walk(t + i * .17, .44 + .03 * (i % 3), .88, .06)
            if i % 3 == 1:
                q["rR"], q["rL"] = (2.6 + .3 * math.sin(t * 13 + i), .3, 0), (2.6 - .3 * math.sin(t * 13 + i), .3, 0)
            p.key(f, at=(x + .12 * math.sin(t * 3 + i), y - 1.0 * t, 0), face=.12 * math.sin(i * 3 + t * 2), **q, eyes="wide" if i % 2 else "sad", brows="worry", mouth=["big", "o", "grit"][i % 3])
        ch.key(f, (t + i * .0) % 1.6, (0, 9, 9), (0, -2, 0), 9.8, 7, 2, .6)
        pf.key(f, t + .6, (0, 13, 1.5), (5, 5, 5), (.8, 2.0), 4.5, 2.0, spread=(3, 3, 1))
        cam_key(c, f, (.25, -3.6 - .72 * t, .92), (.05, 3, 1.75), 24, k.M["head"].translation, .012 * math.sin(t * 7), 5)
    return fr


def s26(d, ev):
    """and one man the other way"""
    fog("#54486e", .014, 8)
    sky(**STORM, light=("#8a80b8", .62))
    street(7, w=7.0, tower=False)
    light("AREA", (-2.6, -4.2, 4.6), (0, 0, 1.4), 420, "#ffbf90", 1.6)
    light("AREA", (2.4, 5, 5), (0, .5, 1.4), 950, "#8f9dff", 2)
    b = bram(); h = hammer()
    F = [folk(i, armor=i == 2) for i in range(7)]
    X = [(-1.35, 5.0), (1.5, 7.0), (-2.1, 9.5), (2.3, 11.0), (-1.2, 14.0), (1.3, 15.5), (-2.4, 17.5)]
    pf = Puffs(18, dust("#a596ac"), 2)
    M = Motes(50, ((-3, -2.5, .2), (3, 5, 4)), "#ffb070", (.008, .02), 9, 3, (.5, -.8, .7), .3)
    c = cam(3.5)
    g0 = ev["up"]

    def fr(f, t):
        M.key(f)
        g = K(t, (g0 - .3, 0), (g0 + .35, 1))
        k2 = g * 2; i = min(1, int(k2)); v = k2 - i  # from his side, round the outside, on to his shoulder
        P = [Vector((-.64, -.10, .84)), Vector((-.74, -.40, 1.02)), Vector((-.52, -.36, 1.10))]
        D = [Vector((-.10, -.35, -.93)).normalized(), Vector((-.80, -.55, .15)).normalized(), Vector((-.24, .44, .86)).normalized()]
        hp, dr = P[i].lerp(P[i + 1], v), D[i].lerp(D[i + 1], v).normalized()
        put(h, hammer_m(hp + dr * .10, dr), f)
        hd = dict(handR=hp, pole=(-1, .5, -.6))
        b.key(f, at=(0, 0, 0), face=0, rL=(.05, .10, 0), bend=(.05 + .12 * math.sin(PI * g), 0, 0), aim=(0, -3, 1.5 + 5.0 * K(t, (g0 + .5, 0), (g0 + 1.0, 1))), aimw=.8, eyes="half" if t < g0 else "angry", brows="flat" if t < g0 else "angry", mouth="flat" if t < g0 + .5 else "grit", blink=blinks(t, (.5, g0 - .1)) > .5, **hd)
        for i, (p, (x, y)) in enumerate(zip(F, X)):
            yy = y - 4.4 * t
            p.key(f, at=(x, yy if yy > -4.2 else -40, 0), face=0, **walk(t + i * .17, .42, .9, .06), eyes="wide", brows="worry", mouth=["big", "o"][i % 2])
        pf.key(f, t + .6, (0, 20, .8), (4, 5, 2.2), (.8, 1.8), 5.5, 2.4, spread=(3, 3, .6))
        u = K(t, (0, 0), (d, 1))
        cam_key(c, f, (.22 - .1 * u, -3.9 + 1.25 * u, 1.12 + .14 * u), (0, .5, 1.52 + .06 * u), 27, b.M["head"].translation, 0, 2.5)
    return fr


SLOPE = R(.60, 0, 0)


def s27(d, ev):
    """up his own street"""
    fog("#4c4676", .0085, 14)
    sky(**STORM, light=("#8a86c0", .70), horizon=.10)
    root = empty("slope")
    put(root, SLOPE)
    street(7, w=6.6, tower=False, parent=root, lit=.9)
    D = dome(9.4); D.parent = root; D.location = (0, 62, 9); D.rotation_euler = (-.60, 0, 0); D.scale = (1.5, 1.5, 1.5)
    hd = cube((0, 58, 0), (24, 20, 22), stone("#66625f", .22, .92, .5, None, .9), 0); bevel(hd, 4, 4); hd.parent = root; hd.rotation_euler = (-.60, 0, 0)
    light("AREA", (-3, -5, 8), SLOPE @ Vector((0, 4, 1)), 2200, "#ffbf90", 2.5)
    light("SUN", (1.2, 1.0, .9), (0, 0, 0), 2.4, "#8f9dff", .04)
    light("SUN", (-.7, -1.0, .8), (0, 0, 0), 2.6, "#ffb48a", .06)
    b = bram(); h = hammer()
    br = []
    for k in range(7):
        g = Group(); q = .34
        g.add(lathe([(q * .8, -q), (q, -.1), (q, .1), (q * .8, q)], wood("#6a4327", scale=8), (0, 0, 0), 18))
        for z in (-.18, .18):
            g.add(lathe([(q * 1.0, z - .03), (q * 1.03, z - .03), (q * 1.03, z + .03), (q * 1.0, z + .03)], metal("#3a3b42"), (0, 0, 0), 18))
        br.append(g.done("barrel"))
    ch = Chunks(34, tiles("#a8452f"), (.12, .5), 9)
    pf = Puffs(22, dust("#a596ac"), 2)
    c = cam(6)
    V0 = [(1.1, 17, .1), (-1.3, 22, .5), (.35, 27, 1.0), (-1.9, 31, 1.3), (1.9, 34, 1.7), (.0, 42, 2.0), (-1.0, 47, 2.5)]

    def fr(f, t):
        y = 1.0 + 4.6 * t
        x = K(t, (0, 0), (.9, -.75), (1.7, .85), (2.6, -.45), (3.4, .4), (4.4, 0))
        hop = max(0, math.sin(PI * min(1, max(0, (t - 1.15) / .55)))) * .75 + max(0, math.sin(PI * min(1, max(0, (t - 2.65) / .55)))) * .75
        w = walk(t, .40, .98, .08)
        H = None
        b.key(f, root=SLOPE, at=(x, y, hop), face=PI + .25 * math.cos(t * 2.4), lean=(.38, 0, 0), **{**w, "rL": (-1.0 + .5 * math.sin(t * 15), .15, 0)}, eR=1.0, eL=.9, eyes="angry", brows="angry", mouth="grit")
        q = b.fist("R")
        put(h, Matrix.Translation(q) @ b.M["lR"].to_3x3().to_4x4() @ R(PI / 2 + .5, 0, 0), f)
        for k, (o, (bx, by, dl)) in enumerate(zip(br, V0)):
            yy = by - 7.5 * t - .8 * t * t
            z = .36 + abs(math.sin(t * 5 + k * 2)) * .55
            M_ = SLOPE @ T(bx + .2 * math.sin(t * 3 + k), yy, z) @ R((yy) / -.36, 0, 0) @ R(0, PI / 2, 0)
            put(o, M_, f)
        ch.key(f, (t) % 2.0, SLOPE @ Vector((0, 26, 7)), SLOPE.to_3x3() @ Vector((0, -11, 1)), 7, 5, 2.5, .7)
        pf.key(f, t + .5, SLOPE @ Vector((0, 34, 1)), (6, 6, 5), (.8, 2.2), 5.5, 2.4, spread=(3, 3, 1))
        p = SLOPE @ Vector((x * .45 + .5, y - 3.7, 1.75))
        cam_key(c, f, p, SLOPE @ Vector((x * .6, y + 5, 2.1)), 23, b.M["head"].translation, .05 * math.sin(t * 2.1), 7)
    return fr


def s28(d, ev):
    """off the end of it"""
    fog("#3c4078", .006, 14)
    sky(**dict(STORM, cover=.52), light=("#7f86c8", .65))
    mn = moon((22, 70, 30), 13)
    rk = stone("#77736e", .5, .92, .5, "#4f6b2c", .9)
    # the broken end of the street, left
    g = Group()
    for k in range(5):
        g.box((-9.5 + 1.0 * k + .3 * (k % 2), 1.2, -.4 - .22 * k), (1.9, 4.2, 1.1), stone("#6d6973", .8), .10, (.03 * k, .06 * k, .05 * k))
    g.done("edge")
    hh = house(2, lit=.9); hh.location = (-10.8, 5.4, .1); hh.rotation_euler = (0, .10, 0)
    h2 = house(4, lit=.9); h2.location = (-15.5, 4.6, 1.0); h2.rotation_euler = (0, .18, 0)
    cube((-14, 3, -8), (12, 12, 13), rk, 2.0)
    D = dome(9.4); D.location = (12.6, 4, -6.6)
    hd = cube((12.6, 4, -20), (20, 18, 25), rk, 0); bevel(hd, 3.5, 4)
    light("AREA", (-4, -13, 9), (0, 0, 1), 3800, "#ffbf90", 5)
    light("SUN", (.6, 1.0, .5), (0, 0, 0), 3.0, "#9fb0ff", .04)
    b = bram(); h = hammer()
    ch = Chunks(30, stone("#6d6973", .8), (.10, .6), 5)
    pf = Puffs(12, dust("#a596ac"), 2)
    c = cam(7)
    t0, t1 = .30, d - .28

    def fr(f, t):
        u = (t - t0) / (t1 - t0)
        if u < 0:
            p = Vector((-8.6 + 5.6 * t, .4, .72 - .25 * t)); w = walk(t, .40, .98, .08); ln = .30; air = 0
        elif u < 1:
            a, e = Vector((-6.9, .4, .5)), Vector((5.1, .6, .9))
            p = a.lerp(e, u) + Vector((0, 0, 3.5 * math.sin(PI * u))); air = math.sin(PI * u)
            w = dict(legR=(1.15 * air, .7), legL=(-.75 * air, 1.0), rR=(-2.4 * air, .3, 0), rL=(1.9 * air, .5, 0), bend=(-.12 + .35 * u, 0, 0)); ln = .35 - .3 * u
        else:
            v = min(1, (t - t1) / .15)
            p = Vector((5.1, .6, .9)); air = 0
            mx = lambda q0, q1: tuple(m + (n - m) * v for m, n in zip(q0, q1))
            w = dict(legR=mx((0, .7), (1.3, 1.7)), legL=mx((0, 1.0), (.2, 1.4)), hip=(0, 0, -.34 * v), rR=mx((0, .3, 0), (.5, .3, 0)), rL=mx((0, .5, 0), (1.4, .3, 0)), bend=(.23 + .27 * v, 0, 0)); ln = .05 + .05 * v
        b.key(f, at=tuple(p), face=PI / 2, lean=(ln, 0, 0), eR=.5, eL=.5, **w, eyes="angry", brows="angry", mouth="grit")
        put(h, Matrix.Translation(b.fist("R")) @ b.M["lR"].to_3x3().to_4x4() @ R(PI / 2 + .5, 0, 0), f)
        ch.key(f, t + .1, (-6.5, .6, .2), (1.2, 0, .6), 9.8, 1.6, 2.0, .8)
        pf.key(f, t - t0, (-6.9, .5, .4), (1.2, 1.0, .6), (.15, .4), 1.2, .1, spread=(.5, .8, .1))
        u2 = K(t, (0, 0), (d, 1))
        cam_key(c, f, (-3.6 + 4.6 * u2, -15.0, .6), (-4.3 + 6.6 * u2, 2, 2.3), 31, p, -.03, 4)
    return fr


def dome_top():
    """the crown of his helmet: bronze plates, ribs, rivets"""
    fog("#3c4078", .006, 14)
    sky(**dict(STORM, cover=.54), light=("#7f86c8", .60))
    m, r = bronze("#c98f45", None, .42), 9.4
    D = dome(r, m); D.location = (0, 0, -r * 1.02)
    for o in list(D.children):  # nobody stands on a finial; the ribs are built properly below
        if not o.name.startswith("dome"):
            bpy.data.objects.remove(o, do_unlink=True)
    pt = lambda th, a, k=1.0: Vector((k * r * math.sin(th) * math.cos(a), k * r * math.sin(th) * math.sin(a), k * r * 1.02 * math.cos(th)))
    g = Group(); dk = bronze("#8a5a28", None, .5)
    g.add(lathe([(1.02, r * 1.02 - .20), (1.02, r * 1.02 - .015), (.96, r * 1.02 + .012), (.001, r * 1.02 + .02)], dk, (0, 0, 0), 96))
    for th in (.30, .52):
        z = r * 1.02 * math.cos(th); R0 = r * math.sin(th)
        g.add(lathe([(R0 - .13, z + .045), (R0 - .12, z + .075), (R0 + .10, z + .01), (R0 + .13, z - .05)], dk, (0, 0, 0), 128))
    for k in range(12):
        a = 2 * PI * k / 12 + .13
        ps = [pt(th, a, 1.002) for th in np.linspace(.11, 1.0, 14)]
        for p, q in zip(ps, ps[1:]):
            o = cube((p + q) / 2, (.24, .07, (q - p).length + .03), dk, .02); o.rotation_mode = "QUATERNION"
            zax = (q - p).normalized(); n_ = ((p + q) / 2).normalized(); x_ = n_.cross(zax).normalized(); y_ = zax.cross(x_)
            o.rotation_quaternion = Matrix((x_, y_, zax)).transposed().to_quaternion(); g.add(o)
        for th in np.linspace(.14, .95, 15):
            for s_ in (-1, 1):
                g.add(ico(pt(th, a + s_ * .20 / (r * math.sin(th)), 1.003), .045, m, 2))
    o = g.done("plates"); o.parent = D
    return D


def swing_hammer(b, h, f, up, hit, at, lunge=0.0, **x):
    """one arm, the whole of it: up 0..1 is from hanging at his side to over his shoulder, hit 0..1 is the blow.
    The fist only ever goes where the arm reaches, and the head of the hammer goes round the outside of his own."""
    P = [Vector((-.66, -.10, .84)), Vector((-.95, -.16, 1.42)), Vector((-.60, .04, 1.98))]
    D = [Vector((-.10, -.35, -.93)), Vector((-.85, -.20, .30)), Vector((-.10, .62, .78))]
    if hit <= 0:
        k = up * 2; i = min(1, int(k)); w = k - i
        p, q = P[i].lerp(P[i + 1], w), D[i].normalized().lerp(D[i + 1].normalized(), w).normalized()
    else:
        an = .67 - hit * 2.98  # about his shoulder, back to front
        p = P[2].lerp(Vector((-.34, -.66, .80)), hit) + Vector((-.06, -.42, .10)) * math.sin(PI * hit)
        q = Vector((.10 * hit, math.sin(an), math.cos(an))) if hit < 1 else Vector((.10, math.sin(-2.31), math.cos(-2.31)))
        q = q.normalized()
    o = Vector(at)
    H = hammer_m(o + p + q * .16, q); put(h, H, f)
    b.key(f, at=tuple(at), handR=o + p, pole=(-1, .6, -.3), rL=(.5 + .9 * up - 1.6 * hit, .30 + .55 * up - .3 * hit, 0), eL=.35, **x)
    return H


def s29(d, ev):
    dome_top()
    moon((-9, 60, 34), 11)
    light("AREA", (-3.0, -4.0, 1.6), (0, 0, 1.6), 330, "#ffbf90", 1.6)
    light("AREA", (1.6, 5.0, 5.0), (0, 0, 1.6), 1000, "#9fb0ff", 1.6)
    b = bram(); h = hammer(1.12)
    M = Motes(40, ((-3, -1, 0), (3, 4, 5)), "#ffb070", (.006, .014), 7, 3, (1.6, 0, .5), .3)
    c = cam(4)

    def fr(f, t):
        M.key(f)
        u = K(t, (.10, 0), (d - .12, 1))
        swing_hammer(b, h, f, u, 0, (0, 0, 0), face=0, hip=(0, 0, -.05 - .05 * u), bend=(.12 - .30 * u, -.04 * u, .12 * u), legR=(-.15 - .15 * u, .30), legL=(.20 + .25 * u, .30), head=(.08 + .16 * u, 0, -.10 * u), eyes="angry", brows="angry", mouth="grit" if t > .25 else "flat")
        q = K(t, (0, 0), (d, 1))
        cam_key(c, f, (.62 - .15 * q, -3.2 - .25 * q, .50), (-.28, .1, 1.55 + .30 * q), 24.5, b.M["head"].translation, .04 - .03 * q, 2)
    return fr


def s30(d, ev):
    """the note"""
    D = dome_top()
    moon((-26, 90, 26), 12)
    light("AREA", (-6, -9, 5), (0, 0, 1), 1500, "#ffbf90", 3)
    light("SUN", (.6, 1.0, .5), (0, 0, 0), 2.8, "#9fb0ff", .04)
    fl = light("POINT", (0, -1.35, .5), (0, 0, 0), 0, "#ffd890", .3)
    b = bram(); h = hammer(1.12)
    RG = []
    for k in range(4):
        bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=.022 + .005 * k, major_segments=128, minor_segments=20)
        o = bpy.context.object; o.data.shade_smooth(); o.data.materials.append(halo(["#fff0c0", "#ffcf70", "#ffb84f", "#ff9a3c"][k], 1.9 - .2 * k)); RG.append(o)
    ch = Chunks(26, bronze("#d9973a", None, .28), (.03, .10), 5)
    pf = Puffs(26, dust("#b8a6b0"), 2)
    hit = ev["hit"]
    c = cam(6)

    def fr(f, t):
        s = K(t, (0, .0), (hit, 1), e=lambda q: q ** 1.7)
        k = max(0, t - hit)
        rb = .10 * math.exp(-k * 6) * abs(math.sin(k * 16)) if t > hit else 0
        q = .02 * math.exp(-k * 3) * math.sin(k * 60) if t > hit else 0
        D.location = (q, 0, -9.4 * 1.02); D.rotation_euler = (0, q * .3, 0); D.keyframe_insert("location", frame=f); D.keyframe_insert("rotation_euler", frame=f)
        swing_hammer(b, h, f, 1, max(1e-4, s - rb), (0, 0, 0), face=0, hip=(0, 0, -.08 - .20 * s), bend=(-.18 + .74 * s, 0, .12 - .22 * s), legR=(-.30 - .1 * s, .45 + .3 * s), legL=(.45 + .55 * s, .40 + .55 * s), head=(-.02 - .20 * s, 0, 0), eyes="angry" if t < hit else "shut", brows="angry", mouth="grit")
        for i, o in enumerate(RG):
            r = max(.001, (k - .05 * i)) * 26
            z = 9.4 * (math.sqrt(max(0, 1 - min(1, r / 9.4) ** 2)) - 1) if r < 9.4 else -9.4 + (r - 9.4) * .05
            o.location = (0, -1.0 * max(0, 1 - r / 5), z + .06); o.scale = (r, r, 1.6)
            vis(o, t > hit + .05 * i, f)
            o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
        key_light(fl, f, 800 * math.exp(-k * 7) if t >= hit else 0)
        ch.key(f, t - hit, (0, -1.25, .15), (0, -.6, 1.5), 7, .1, 3.0, 0)
        pf.key(f, t - hit - .02, (0, -.4, .05), (7, 7, .8), (.10, .5), 1.7, .10, spread=(.5, .5, .02))
        sk = math.exp(-k * 3.2) if t > hit else 0
        z = K(t, (hit, 0), (d, 1))
        cam_key(c, f, (1.1 + .4 * z, -5.4 - 3.2 * z, 1.35 + 1.4 * z), (0, 0, 1.25 - .35 * z), 24, (0, -.4, 1.0), .03 * sk * math.sin(k * 50), 1 + 34 * sk)
    return fr


def s31(d, ev):
    """and everything stops"""
    giant_sky()
    moon((-150, 420, 170), 34)
    cube((0, 0, -2), (1600, 1400, 4), ground_mat("#2f4030", "#4a5238", .05), 0)
    G = Giant()
    RG = []
    for k in range(3):
        bpy.ops.mesh.primitive_torus_add(major_radius=1, minor_radius=.013, major_segments=160, minor_segments=20)
        o = bpy.context.object; o.data.shade_smooth(); o.data.materials.append(halo(["#fff0c0", "#ffcf70", "#ffb84f"][k], 1.9)); RG.append(o)
    ch = Chunks(46, stone("#7a6a60", .3, .95, .6), (.8, 3.6), 3)
    c = cam(22)

    def fr(f, t):
        dn = K(t, (.4, 0), (d + .5, 1))
        G.key(f, T(0, 0, 95), head=(.05 + .24 * dn, 0, 0), lid=.95 - .15 * dn, arms=dict(R=((-46, -8, 74 - 3 * dn), (-52, -34, 78 - 16 * dn)), L=((46, -2, 70 - 3 * dn), (52, -26, 62 - 10 * dn))), hands=dict(R=R(.3 - .8 * dn, 0, .3), L=R(-.2 - .6 * dn, 0, -.3)), curl=(.15 + .3 * dn, .15 + .3 * dn))
        for i, o in enumerate(RG):
            r = 24 + 95 * max(0, t + .22 - .16 * i)
            o.location = (0, 0, 122); o.scale = (r, r, 40); o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
            vis(o, r < 132, f)
        ch.key(f, t + .7, (0, -14, 100), (0, -3, 0), 8, 44, 6, 1.0)
        cam_key(c, f, (26, -168 - 3 * t, 46), (0, 0, 92), 23, None, 0, 12 * math.exp(-t * 2) + 2)
    return fr


# ------------------------------------------------------------------------------- 6. what he says
def palm(G, f, at, rock=0.0):
    """his right hand, open, palm up, fingers toward -x; Bram stands at `at`"""
    pass


def audience(eyes=6.0, sk=DAWN, warm=2.6):
    """his face, Bram on his open hand"""
    fog("#6a6296", .0052, 10)
    sky(**sk, light=("#8f94cc", .60))
    light("SUN", (-1.2, -.9, .55), (0, 0, 0), warm * 1.7, "#ffb888", .05)
    light("SUN", (1.3, .6, .7), (0, 0, 0), 2.6, "#8fa4ff", .05)
    light("AREA", (10, -46, -4), (0, -8, 13), 9000, "#a8c4ff", 10)
    G = Giant(body=False, glow_eyes=eyes)
    # shoulders only
    rk = stone("#77736e", .16, .92, .5, "#4f6b2c", .9)
    for s in (-1, 1):
        o = cube((s * 24, 2, .4), (24, 25, 13), rk, 0); bevel(o, 4.6, 4); o.parent = G.E["body"]
    o = cube((0, 0, -14), (40, 26, 30), rk, 0); bevel(o, 5, 4); o.parent = G.E["body"]
    b = bram(); h = hammer()
    return G, b, h


HANDUP = R(0, PI, 0)


def g_pose(G, f, t, head=(.30, 0, 0), jaw=0, lid=.8, hz=0.0, cl=.22, turn=-.95):
    # the head's eyes sit near (0, -10, 14) above the shoulder line; the hand waits in front
    G.key(f, T(0, 0, 0), head=head, jaw=jaw, lid=lid, arms=dict(R=((-30, -26, -14), (-3.5, -33.5, 1.4 + hz)), L=((44, -4, -26), (40, -18, -50))), hands=dict(R=R(0, 0, turn) @ HANDUP, L=R(-1, 0, 0)), curl=(cl, .3))
    return G.E["hR"].matrix_basis @ Vector((-1.0, -5.0, -2.10))


def over(at, back, up, side, tz, tx=0.0):
    """behind him, his face above"""
    n = Vector((at.x, at.y + 10, 0)).normalized(); q = Vector((-n.y, n.x, 0))
    return at + n * back + q * side + Vector((0, 0, up)), Vector((tx, -9, tz))


def g_talk(sp, f, t):
    m = sp(f)
    return {None: 0.0, "flat": .02, "e": .10, "a": .22, "o": .17}[m]


def s32(d, ev):
    G, b, h = audience()
    sp = said(ev, "g1")
    c = cam(14)

    def fr(f, t):
        hz = K(t, (0, -2.2), (1.2, 0))
        at = g_pose(G, f, t, (.34, 0, .02 * math.sin(t)), g_talk(sp, f, t), K(t, (0, .95), (1.0, .78)), hz)
        b.key(f, at=tuple(at), face=PI - .1, rL=(.1, .25, 0), rR=(.05, .15, 0), bend=(-.08, 0, 0), aim=(0, -10, 16), aimw=1.0, eyes="wide", brows="up", mouth="flat")
        put(h, hammer_m(b.fist("R"), (-.25, -.9, .10)), f)
        u = K(t, (0, 0), (d, 1))
        cam_key(c, f, *over(at, 8.6 - .5 * u, .9, -.9, 11.6), 23, (0, -11, 15), 0, 3)
    return fr


def close_bram(line, x, foc=34, off=(-.32, -2.45, 1.50), eyes=3.0):
    """Bram on the hand, sky behind, his face lit by two blue eyes"""
    def fn(d, ev):
        fog("#6a6296", .0052, 10)
        sky(**DAWN, light=("#8f94cc", .60))
        light("SUN", (1.3, .9, .5), (0, 0, 0), 2.6, "#ffb888", .05)
        light("AREA", (-1.8, -4.0, 3.2), (0, 0, 1.6), 190, "#ffdcc0", 2.0)  # his own colours, with the blue of the eyes only on one side
        light("AREA", (2.6, -2.6, 2.6), (0, 0, 1.6), 70, "#8fc4ff", 1.6)
        G = Giant(body=False, city=False, detail=.1)
        b = bram(); h = hammer()
        sp = said(ev, line) if line else (lambda f: None)
        M = Motes(40, ((-2.5, -2, 0), (2.5, 4, 4)), "#ffd0a0", (.005, .012), 6, 3, (.2, 0, .15), .2)
        c = cam(3)
        M0 = None

        def fr(f, t):
            G.key(f, T(0, 200, -60), arms=dict(R=((-30, 12, -14), (3.2, 5.6, -2.05)), L=((44, 200, -26), (40, 200, -50))), hands=dict(R=R(0, 0, .35) @ HANDUP, L=R()), curl=(.30, .3))
            M.key(f)
            p = x(t, d, sp(f))
            b.key(f, at=(0, 0, 0), face=0, **p)
            put(h, hammer_m(b.fist("R"), (-.2, -.3, -.9)) @ T(0, 0, -.1), f)
            u = K(t, (0, 0), (d, 1))
            cam_key(c, f, (off[0], off[1] + .22 * u, off[2]), (0, 0, 1.63), foc, b.M["head"].translation, 0, .8)
        return fr
    return fn


s33 = close_bram("b1", lambda t, d, m: dict(rR=(.05, .12, 0), rL=(.05, .12, 0), hip=(0, 0, .012 * math.sin(t * 7)), head=(-.16, 0, 0), eyes="wide", brows="up", mouth=m or "o", look=(0, -.5)))
s36 = close_bram("b2", lambda t, d, m: dict(rR=(.05, .12, 0), rL=(.05, .12, 0), hip=(0, 0, .008 * math.sin(t * 5)), head=(-.14 + .34 * K(t, (d - .85, 0), (d - .3, 1)), 0, 0), eyes="wide", brows="worry", mouth=m or "flat", look=(0, -.5) if t < d - .7 else (0, .5), blink=blinks(t, (.35,)) > .5), 38)


def s34a(d, ev):
    G, b, h = audience(5.0)
    sp = said(ev, "g2")
    c = cam(16)

    def fr(f, t):
        at = g_pose(G, f, t, (.32 + .02 * math.sin(t * 1.2), .03, .06), g_talk(sp, f, t), .66 if not blinks(t, (1.5,), .4) > .5 else .1)
        b.key(f, at=tuple(at), face=PI - .1, rL=(.05, .12, 0), rR=(.05, .12, 0), aim=(0, -10, 16), aimw=1.0, eyes="wide", brows="up", mouth="flat")
        put(h, hammer_m(b.fist("R"), (-.25, -.9, .10)), f)
        cam_key(c, f, (9.5 - .4 * t, -45 + .5 * t, 9.5), (-.2, -8, 15.0), 27, (0, -12, 16), 0, 3)
    return fr


def s34c(d, ev):
    G, b, h = audience(4.5)
    sp = said(ev, "g2")
    c = cam(18)

    def fr(f, t):
        g_pose(G, f, t, (.36, -.04, -.05), g_talk(sp, f, t), K(t, (0, .62), (d, .48)) if not blinks(t, (1.7,), .4) > .5 else .08)
        b.key(f, at=(0, 0, -400), face=0, eyes="open")
        put(h, T(0, 0, -400), f)
        cam_key(c, f, (-8.5 + .4 * t, -45 + 1.0 * t, 8.5), (.2, -9, 13.6), 34, (0, -12, 16), 0, 3)
    return fr


def s35(d, ev):
    G, b, h = audience(4.0)
    sp = said(ev, "g3")
    c = cam(16)

    def fr(f, t):
        dn = K(t, (.9, 0), (d, 1))
        at = g_pose(G, f, t, (.36 + .22 * dn, 0, .0), g_talk(sp, f, t), .55 - .18 * dn)
        b.key(f, at=tuple(at), face=PI - .1, rL=(.05, .12, 0), rR=(.05, .12, 0), aim=(0, -10, 14 - 4 * dn), aimw=1.0, eyes="wide", brows="up", mouth="flat")
        put(h, hammer_m(b.fist("R"), (-.25, -.9, .10)), f)
        cam_key(c, f, *over(at, 6.6, 1.5, 1.0, 10.4 - .4 * dn), 23, (0, -12, 15), 0, 2.5)
    return fr


def crater(open_=.10, glow_=8.0, houses=True):
    """what was under him. The door is 34 m across, centre at the origin"""
    L_, u = trapdoor(17, glow_)
    r = np.random.default_rng(12)
    rk = stone("#5f5650", .18, .95, .55); r2 = stone("#4f4a50", .25, .95, .55)
    sheet([(400, 23), (150, 23.4), (92, 21.4), (64, 14.4), (44, 4.4), (30, -.2), (19.8, -.4)], ground_mat("#3a332e", "#6a5a4a", .12))
    for k in range(150):
        a, q = r.uniform(0, 2 * PI), r.uniform(23, 74)
        z = np.interp(q, [19, 30, 44, 64, 92], [-.4, 0, 4.4, 14.4, 21])
        s = r.uniform(1.0, 5.5) * (.5 if q < 28 else 1)
        cube((q * math.cos(a), q * math.sin(a), z), tuple(s * r.uniform(.6, 1.2, 3)), [rk, r2][k % 2], s * .16, tuple(r.uniform(-.5, .5, 3)))
    if houses:
        H = [house(i, detail=False, lit=.9 if i < 2 else 0) for i in range(4)]
        for h in H:
            h.location = (0, 0, -900)
        for k in range(34):
            a, q = 2 * PI * k / 34 + r.uniform(-.06, .06), r.uniform(80, 112)
            dup(H[k % 4], (q * math.cos(a), q * math.sin(a), 21.5), (r.uniform(-.12, .12), r.uniform(-.12, .12), a + PI / 2), 1.15)
    ch = metal("#5a5c66", .5)
    for s in (-1, 1):  # his chains, snapped
        for k in range(26):
            a = s * (.55 + .02 * k)
            q = 22 + 1.75 * k
            z = np.interp(q, [19, 30, 44, 64, 92], [.8, 1.0, 5.6, 15.6, 22])
            cube((s * q * math.cos(.5), -q * math.sin(.5) + 1.2 * math.sin(k * .6), z), (2.2, .6, 1.4) if k % 2 else (2.2, 1.4, .6), ch, .25, (0, -.25 * s, -.5 * s))
    return L_, u


def ajar(L_, a, f):
    for s, e in zip((-1, 1), L_):
        e.rotation_euler = (0, s * a, 0); e.keyframe_insert("rotation_euler", frame=f)


def s37(d, ev):
    """from his hand, down"""
    fog("#3a3f70", .0030, 40)
    sky(**DAWN, light=("#7f88c4", .55))
    light("SUN", (-1.1, -.5, .8), (0, 0, 0), 2.4, "#ffb888", .05)
    light("SUN", (1.2, .7, .8), (0, 0, 0), 1.2, "#8fa4ff", .05)
    L_, u = crater()
    bl_ = light("POINT", (0, 0, 9), (0, 0, 0), 26000, "#5fd0ff", 3)
    G = Giant(body=False, city=False, detail=.1)
    b = bram(); h = hammer()
    M = Motes(70, ((-16, -16, 0), (16, 16, 34)), "#8fe0ff", (.08, .2), 8, 3, (0, 0, 3.0), 1.0)
    c = cam(12)
    P0 = Vector((1.2, -31, 73.0))

    def fr(f, t):
        M.key(f)
        G.key(f, T(0, 400, -300), arms=dict(R=((-6, -100, 38), (1.6, -76.0, 45.0)), L=((44, 400, -326), (40, 400, -350))), hands=dict(R=R(0, 0, PI + .12) @ HANDUP, L=R()), curl=(-.02, 0))
        p = G.E["hR"].matrix_basis @ Vector((-1.4, -12.6, -1.42))
        b.key(f, at=tuple(p), face=PI + .12, hip=(0, 0, -.05), bend=(.42, 0, 0), rR=(.35, .2, 0), rL=(.3, .3, 0), legR=(.2, .3), legL=(.05, .2), head=(.30, 0, 0), eyes="wide", brows="worry", mouth="o")
        put(h, hammer_m(b.fist("R"), (-.25, -.9, .10)), f)
        ajar(L_, .055 + .012 * math.sin(t * 2.3), f)
        key_light(bl_, f, 26000 * (1 + .25 * math.sin(t * 2.3)))
        q = K(t, (.4, 0), (d - 1.6, 1))
        cam_key(c, f, p + Vector((1.0 - .6 * q, -5.2 + .4 * q, 3.0 + 4.0 * q)), Vector((1.0, 0, 34)).lerp(Vector((0, -6, 0)), q), 23, tuple(p + Vector((0, 0, 1.6))) if q < .35 else (0, 0, 10), 0, 3)
    return fr


def s38(d, ev):
    """the same place as the first picture. This time his eyes are open, and you look at what his hands are on"""
    G, u = below(7.0)
    em = [n for n in u.data.materials[0].node_tree.nodes if n.type == "EMISSION"][0]
    bl_ = light("POINT", (0, -30, -70), (0, 0, 0), 20000, "#5fd0ff", 5)
    fl = light("AREA", (0, -58, -52), (0, -8, -14), 16000, "#8fd8ff", 14)
    c = cam(22)
    hd = ev["hold"]

    def fr(f, t):
        p = .5 + .5 * math.sin(t * 5.2)
        sh = .16 * math.sin(t * 27) * (.4 + .6 * p)
        G.key(f, T(sh, -.5, -23.8 - .5 * p), head=(.24 - .10 * K(t, (0, 0), (d, 1)), 0, .012 * math.sin(t * 19)), lid=.62, jaw=.02, arms=dict(R=((-39, -14, -46), (-15, -22, -71 + .10 * sh)), L=((39, -14, -46), (15, -22, -71 - .10 * sh))), hands=dict(R=R(0, 0, -.25), L=R(0, 0, .25)), curl=(.10, .10))
        em.inputs[1].default_value = 3.5 + 4.5 * p; em.inputs[1].keyframe_insert("default_value", frame=f)
        key_light(bl_, f, 12000 + 26000 * p); key_light(fl, f, 9000 + 15000 * p)
        q = K(t, (hd - .55, 0), (hd + .35, 1))
        cam_key(c, f, Vector((5, -78 + 3 * t, -28)).lerp(Vector((0, -84 + 2 * t, -44)), q), Vector((0, 0, -9)).lerp(Vector((0, -14, -62)), q), 25, None, 0, 5)
    return fr


def s38b(d, ev):
    """a hand on a hand"""
    G, b, h = audience(4.5, DAWN, 3.4)
    c = cam(9)

    def fr(f, t):
        at = g_pose(G, f, t, (.42, 0, 0), 0, .62 if not blinks(t, (1.9,), .5) > .5 else .08, 0, .10, -1.38)
        for a_, r_ in zip(G.fing["R"][2], (1.15, .95)):
            a_.rotation_euler = (r_, 0, 0); a_.keyframe_insert("rotation_euler", frame=f)
        H = G.E["hR"].matrix_basis
        at = H @ Vector((1.4, -6.15, -2.10))
        d_ = (H.to_3x3() @ Vector((0, -1, 0))).normalized(); fc = math.atan2(d_.x, -d_.y)
        r = K(t, (.15, 0), (.9, 1))
        tip = at + d_ * .98 + Vector((0, 0, 1.36))
        rest = at + d_ * .30 + Vector((.25, 0, .85))
        b.key(f, at=tuple(at), face=fc, bend=(.10 * r, 0, 0), handL=tuple(rest.lerp(tip, r)), rR=(.05, .10, 0), aim=(0, -11, 15), aimw=.8, eyes="soft", brows="worry", mouth="flat")
        put(h, T(*(at + Vector((1.5, -.5, .08)))) @ R(0, PI / 2, .6), f)
        u = K(t, (0, 0), (d, 1))
        cam_key(c, f, at + Vector((1.2 - .2 * u, -7.2 + .3 * u, 1.0)), at + Vector((.05, 5.8, 4.1)), 20, at + Vector((0, 0, 1.4)), 0, 1.2)
    return fr


def s39(d, ev):
    """three knocks of a bell, from below"""
    fog("#2c3a72", .010, 12)
    sky(**dict(NIGHT, low="#54508c"), light=("#4a5a9c", .60))
    light("SUN", (-1.1, -.5, .6), (0, 0, 0), 1.6, "#d09aa8", .05)
    light("SUN", (1.2, .9, .7), (0, 0, 0), 3.0, "#7f9dff", .05)
    light("AREA", (7, -19, 9), (-1, -8, 1.4), 2600, "#ffc0a0", 3)
    light("AREA", (-10, 2, 10), (-1, -8, 1.4), 2600, "#8fa4ff", 3)
    L_, u = crater(glow_=6.0, houses=False)
    gl = u.data.materials[0]
    em = [n for n in gl.node_tree.nodes if n.type == "EMISSION"][0]
    b, w = bram(), wren()
    h = hammer()
    bl_ = light("POINT", (0, 0, 4), (0, 0, 0), 9000, "#5fd0ff", 1.5)
    pb = Chunks(1, stone("#6d6973", .8), (.1, .2), 1)
    r = np.random.default_rng(3)
    st = [(cube((0, 0, 0), (s_, s_ * .8, s_ * .6), stone("#5f5b66", 1.0), s_ * .2), x + math.copysign(.9, x), y, s_) for s_, x, y in zip(r.uniform(.10, .34, 60), r.uniform(-9, 9, 60), r.uniform(-15, -3, 60))]
    pf = Puffs(18, dust("#7f86a8"), 4)
    M = Motes(50, ((-8, -14, .5), (8, 6, 14)), "#8fe0ff", (.02, .05), 8, 3, (0, 0, .8), .4)
    D3 = [ev["d1"], ev["d2"], ev["d3"]]
    c = cam(8)

    def gap(t):
        """how far the leaves stand open: each knock throws them up over two frames, then they settle"""
        v = [t - x for x in D3 if t > x]
        return .045 + .035 * max([min(1, q / .07) * math.exp(-q * 5.5) for q in v] or [0]) + .004 * math.sin(t * 2)

    def top(x, t):
        return .55 + (16.9 - abs(x)) * math.sin(gap(t))

    def ride(x, t):
        """whoever stands on the door goes up with it, and comes down a moment later"""
        z = top(x, t)
        for q in D3:
            v = t - q - .07
            if v > 0:
                z = max(z, top(x, q + .07) + .9 * v - 4.9 * v * v)
        return z

    def fr(f, t):
        k = 0
        for x in D3:
            if t >= x:
                k = max(k, math.exp(-(t - x) * 5.5))
        ajar(L_, gap(t), f)
        e = 6.0 * (.35 + .9 * k)
        em.inputs[1].default_value = e; em.inputs[1].keyframe_insert("default_value", frame=f)
        key_light(bl_, f, 5000 + 30000 * k)
        for i, (o, x, y, s_) in enumerate(st):
            hop = 0
            for q in D3:
                v = t - q - .01 * (i % 5)
                hop += max(0, (1.5 + .8 * ((i * 7) % 5) / 5) * v - 5.2 * v * v) if v > 0 else 0
            o.location = (x, y, top(x, t) + s_ * .3 + hop); o.rotation_euler = (hop * 5, hop * 4, i)
            o.keyframe_insert("location", frame=f); o.keyframe_insert("rotation_euler", frame=f)
        q0 = [x for x in D3 if t >= x]
        pf.key(f, t - q0[-1] if q0 else -1, (0, -5, 1.4), (1.0, 5, 1.6), (.10, .45), 1.1, .1, spread=(.5, 8, .1))
        M.key(f)
        zb, zw = ride(-1.75, t), ride(-1.0, t)
        hb, hw = min(.3, zb - top(-1.75, t)), min(.3, zw - top(-1.0, t))
        b.key(f, at=(-1.75, -8.3, zb), face=PI - .45, rR=(.05, .12 + hb, 0), rL=(.25, .12 + hb, 0), bend=(.12, 0, 0), hip=(0, 0, .0), aim=(0, -4, .5), aimw=.9, eyes="wide", brows="worry", mouth="flat")
        put(h, hammer_m(b.fist("R"), (-.25, -.9, .10)), f)
        w.key(f, at=(-1.00, -8.75, zw), face=PI - .45, rR=(.1, .1 + 1.6 * hw, 0), handL=None, rL=(.3, .1 + 1.6 * hw, 0), aim=(0, -4, .5), aimw=.9, eyes="wide", brows="worry", mouth="flat")
        u_ = K(t, (0, 0), (d, 1))
        cam_key(c, f, (1.3 - 1.5 * u_, -16.6 + 2.6 * u_, 5.0 - .3 * u_), (-.5 - .4 * u_, -3.5, .9), 25, (0, -6, .8), 0, 1.5 + 22 * k)
    return fr


def s40(d, ev):
    """he knows"""
    fog("#1a2348", .02, 6)
    sky(**dict(NIGHT, low="#54508c"), light=("#4a5a9c", .55))
    b = bram()
    light("AREA", (-.9, -2.4, 2.4), (0, 0, 1.7), 46, "#ffcfae", 1.2)
    light("AREA", (.7, -2.0, .2), (0, 0, 1.7), 30, "#7fc8ff", 1.0)
    light("AREA", (-2.4, 2.2, 2.8), (0, 0, 1.7), 330, "#7f8cff", 1.0)
    light("AREA", (2.2, 1.6, 2.6), (0, 0, 1.7), 420, "#ffa07a", .8)
    M = Motes(30, ((-2, -1, .5), (2, 4, 3.4)), "#8fe0ff", (.006, .014), 6, 3, (0, 0, .25), .2)
    tr = [lathe([(.001, -.012), (.010, -.004), (.008, .006), (.001, .022)], pbr("#d8f0ff", .05, coat=1, spec=1), (0, 0, 0), 12) for _ in range(1)]
    tr[0].parent = b.E["head"]
    c = cam(2.6)

    def fr(f, t):
        M.key(f)
        e = K(t, (d - 1.7, 0), (d - .2, 1))
        b.key(f, at=(0, 0, 0), face=0, hip=(0, 0, .006 * math.sin(t * 4)), head=(.10 - .06 * e, 0, 0), eyes="wide" if t > .5 else "open", brows="sad" if t > 1.4 else "worry", mouth="flat" if t < 1.6 else "sad", look=(0, .5), blink=blinks(t, (.45, d - .75)) > .5)
        g = K(t, (d - 1.75, 0), (d - .35, 1), e=lambda q: q ** 1.6)
        tr[0].location = (.128 + .03 * g, -HY - .012, -.075 - .115 * g); vis(tr[0], t > d - 1.75, f)
        tr[0].keyframe_insert("location", frame=f)
        u = K(t, (0, 0), (d, 1))
        cam_key(c, f, (-.10, -1.95 + .42 * u, 1.62), (.01, 0, 1.72), 40, b.M["head"] @ Vector((0, -HY, 0)), 0, .6)
    return fr
