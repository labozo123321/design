"""One take. He walks toward us rapping; the camera backs away; every layer of the song switches on more of the street. Beat 0 is half a bar before the first downbeat."""
import bisect
import script
from script import FB, BEAT, BEATS, MEL, DRU, BAS, HUSH, DROP, NEXT, LAST, SND, part, tint
import ball
from folk2 import *
LENS, KX = 30.0, 1800.0     # pixels per metre = KX / distance
sm = lambda u: smooth(max(0.0, min(1.0, u)))
ease = lambda bt, a, b: sm((bt - a) / (b - a))


def since(L, bt):
    """beats since the last of these"""
    i = bisect.bisect_right(L, bt + 1e-6) - 1; return (bt - L[i], i) if i >= 0 else (99.0, -1)


def punch(L, bt, d=.45): return math.exp(-since(L, bt)[0] / d)


# ---- where he is: metres walked at each beat
STAND = [(HUSH - .5, DROP + .5), (42, 50), (58, BEATS)]     # he stops for these
def speed(bt):
    v = .84 if bt < HUSH else 1.16
    for a, b in STAND: v *= 1 - ease(bt, a - .6, a + .4) * (1 - ease(bt, b - .4, b + .6))
    return v


_g = np.linspace(-2, BEATS + 2, 2000); _s = np.concatenate([[0], np.cumsum([speed(x) * BEAT for x in _g[:-1]] * np.diff(_g))]); _p = np.concatenate([[0], np.cumsum([speed(x) / (.84 if x < HUSH else 1.16) / 4 for x in _g[:-1]] * np.diff(_g))])
went = lambda bt: float(np.interp(bt, _g, _s)); phase = lambda bt: float(np.interp(bt, _g, _p))

# ---- what hands do. (right, left): chest space; x is his left, -y is forward
C = lambda x, y, z: ("c", x, y, z)
REST = (C(-.27, -.06, .92), C(.27, -.06, .92))
HAND = dict(
    rest=REST, chop=(C(-.15, -.43, 1.30), C(.27, -.10, .98)), chopL=(C(-.27, -.10, .98), C(.15, -.43, 1.30)), up=(C(-.17, -.38, 1.50), C(.27, -.10, .98)), upL=(C(-.27, -.10, .98), C(.17, -.38, 1.50)),
    open=(C(-.40, -.30, 1.20), C(.40, -.30, 1.20)), low=(C(-.30, -.34, 1.06), C(.30, -.34, 1.06)), heart=(C(.03, -.265, 1.27), C(.30, -.16, 1.02)), point=(C(-.06, -.56, 1.40), C(.28, -.12, 1.00)), pointL=(C(-.28, -.12, 1.00), C(.06, -.56, 1.40)),
    cross=(C(.08, -.36, 1.28), C(-.08, -.40, 1.18)), wide=(C(-.56, -.10, 1.46), C(.56, -.10, 1.46)), roof=(C(-.35, .03, 1.82), C(.30, -.18, 1.06)), both=(C(-.37, .03, 1.82), C(.37, .03, 1.82)), O=(C(-.29, .03, 1.88), C(.29, .03, 1.88)), roof_=(C(-.24, -.18, 1.84), C(.30, -.18, 1.06)), both_=(C(-.26, -.16, 1.86), C(.26, -.16, 1.86)), listen=(C(-.17, -.10, 1.60), C(.30, -.24, 1.08)), shrug=(C(-.36, -.30, 1.14), C(.36, -.30, 1.14)))
#         beat, hands
MOVES = [(0, "rest"), (1, "chop"), (2, "low"), (3, "up"), (4, "chop"), (5, "heart"), (6.5, "open"), (8, "point"), (9, "low"), (10, "wide"), (12, "chop"), (13, "up"), (14, "cross"), (15, "open"), (16.5, "point"), (18, "wide"), (19, "low"), (20, "roof"), (21, "chop"), (21.5, "chopL"), (22.5, "open"), (24, "pointL"), (25, "low"),
         (26, "both"), (27.5, "low"), (28, "roof"), (29, "chop"), (29.5, "chopL"), (30.5, "point"), (32, "heart"), (33.1, "low"), (33.6, "both"), (34.0, "low"), (35, "wide"), (36, "chop"), (37, "chopL"), (37.5, "chop"), (39.5, "point"), (40.5, "open"), (42, "both"), (43, "cross"), (44, "wide"), (45, "cross"), (46, "roof"), (47.5, "low"), (48, "open"), (49, "point"),
         (50, "chop"), (51, "chopL"), (52, "up"), (53, "upL"), (53.5, "open"), (55.5, "pointL"), (56.5, "low"), (58, "wide"), (59, "cross"), (60, "both"), (61, "chop"), (61.5, "chopL"), (62.5, "point"), (63.4, "low"), (64.1, "O")]
CREW = [(34, "both_"), (35, "low"), (36, "wide"), (37, "cross"), (38, "roof_"), (39.5, "low"), (40, "chop"), (41, "chopL"), (42, "both_"), (43, "cross"), (44, "wide"), (45, "cross"), (46, "roof_"), (47.5, "low"), (48, "open"), (49, "cross"), (50, "chop"), (51, "chopL"), (52, "up"), (53, "upL"), (54, "both_"), (55.5, "low"), (56, "roof_"), (57, "low"), (58, "wide"), (59, "cross"), (60, "both_"), (61, "low"), (62, "roof_"), (63.4, "low"), (64.1, "both_")]


def hands(bt, M, lag=0.0, amp=0.0, flip=False):
    """from one to the next in a third of a beat, a little past it and back, never quite still"""
    b = bt - lag + .18; i = max(0, bisect.bisect_right([m[0] for m in M], b) - 1); a, c = HAND[M[max(0, i - 1)][1]], HAND[M[i][1]]; u = (b - M[i][0]) * BEAT; gap_ = (M[i][0] - M[i - 1][0]) if i else 1; k = sm(u / (.13 if gap_ < .9 else .19)); over = .10 * math.exp(-u / .12) * math.sin(min(PI, u * 17)) if u > 0 else 0; o = []
    for s in (0, 1):
        p, q = A(a[s][1:]), A(c[s][1:]); v = p + (q - p) * (k + over * (k > .9)); v = v + A((.008 * math.sin(bt * 1.7 + s * 2), -.012 * math.sin(bt * PI), .016 * math.cos(bt * 2 * PI) + .05 * amp)); arc = math.sin(PI * k) * (.15 if abs(p[0]) < .12 or abs(q[0]) < .12 else .06) * min(1, np.linalg.norm(q - p) * 3); v[1] -= arc; o.append(v)
    if flip: o = [o[1] * A((-1, 1, 1)), o[0] * A((-1, 1, 1))]
    return dict(handR=C(*o[0]), handL=C(*o[1]), poleR=(-.7, .7, -.35), poleL=(.7, .7, -.35))


def legs(bt, lag=0.0, spd=1.0, hard=1.0):
    """a slow heavy walk, two beats to a step, that turns into a two-step on the spot when he stops. a dip on every beat"""
    b = bt - lag; q = b % 1; dip = (math.cos(2 * PI * q) * .5 + .5) ** 1.5; v = speed(b); top = .84 if b < HUSH else 1.16; w = v / top
    k = walk(phase(b) * 4 * BEAT, max(.05, v) / .98, 4 * BEAT, 0.0, 1.0); o = dict(hip=k["hip"], hipr=k["hipr"], bend=k["bend"], footR=k["footR"], footL=k["footL"], fpR=k["fpR"], fpL=k["fpL"])
    if w < .995:  # on the spot: weight from side to side, a tap with the free foot
        n = math.floor(b / 2); u = (b / 2) % 1; s = 1 if n % 2 else -1; x = s * (-1 + 2 * sm(u / .45)) ; tap = math.sin(PI * max(0, min(1, (u - .05) / .45))) ** 2; f = {}
        for nme, sd in (("R", -1), ("L", 1)):
            free = sd == -s; f["foot" + nme] = (sd * .125 + (.03 * s * tap if free else 0), .012 + (-.10 * tap if free else 0), .085 + (.075 * tap if free else 0)); f["fp" + nme] = .25 * tap if free else 0
        d = dict(hip=(.050 * x, 0, -.050), hipr=(.05, -.05 * x, .13 * x), bend=(.04, .05 * x, -.20 * x), **f); o = blendp(d, o, w)
    z = .058 * hard * dip; o["hip"] = (o["hip"][0], o["hip"][1], o["hip"][2] - z - .012); o["bend"] = (o["bend"][0] + .10 * hard * dip, o["bend"][1], o["bend"][2]); return o


TIGHT = dict(worry=-.45, brow=(-.28, -.28), squint=.28, sleepy=.16); EASY = dict(smile=.40, brow=(.05, .0), sleepy=.30); HYPE = dict(smile=.60, grin=.5, worry=-.20, brow=(.10, .10), squint=.15, sleepy=.08); MEAN = dict(worry=-.65, brow=(-.48, -.48), squint=.32, sleepy=.10, smile=.12); SLY = dict(smile=.50, worry=-.25, brow=(.40, -.25), squint=.20, sleepy=.24)
FACE = [(0, EASY), (2, TIGHT), (5, SLY), (8, TIGHT), (10, HYPE), (12, SLY), (14, TIGHT), (18, HYPE), (20, MEAN), (24, SLY), (26, MEAN), (30, HYPE), (32, dict(SLY, brow=(.3, .3))), (33.6, HYPE), (34.2, MEAN), (37, HYPE), (40, TIGHT), (42, HYPE), (46, SLY), (48, MEAN), (52, HYPE), (55, SLY), (58, MEAN), (61, HYPE), (63.5, SLY), (64.2, HYPE)]


def night(d, T0):
    c = camera(4.2); world("#2a3070", .55)
    E = link(bpy.data.objects.new("street", None)); W_ = [Lamp("win%d" % i, srgb(h), 0.0) for i, h in enumerate(("#ffd9a0", "#ffc46a", "#ffb0d8", "#9fd0ff", "#ff6ab8", "#ffcf5a"))]; NE = [Lamp("neon%d" % i, srgb(h), 0.0, True) for i, h in enumerate(("#ff2f86", "#22d3ff", "#ffae1a", "#9a5cff", "#35ff9a"))]
    street(E, W_, NE, -46, 30)
    was = set(bpy.data.objects); H = me(("relax", "relax")); H.beat = .6
    for o in set(bpy.data.objects) - was: o["hero"] = 1
    PAL = [friend(i) for i in range(4)]
    for q in PAL: q.beat = .7
    SPOT = [(-1.18, 1.75), (1.20, 1.60), (1.98, 3.05), (-1.95, 3.15)]
    cars = [Car("#141a3a", lamps=.02), Car("#4a0f1c", lamps=.02)]; hl = Lamp("head", srgb("#fff2d0"), 0.0); ug = [Lamp("under%d" % i, srgb(h), 0.0) for i, h in enumerate(("#22d3ff", "#ff2f86"))]; beams = []
    for i, k in enumerate(cars):
        for s in (-1, 1):
            q = cyl((s * .64, -2.165, .66), (s * .64, -2.185, .66), .105, hl.m, 24); q.parent = k.e; q = light("SPOT", (s * .64, -2.25, .66), (s * .60, -12, .55), 0, "#fff0d0", .10, angle=.75, blend=.8); q.parent = k.e; beams.append(q)
            q = cube((s * .80, 0, .20), (.03, 2.1, .03), ug[i].m, 0); q.parent = k.e
    # the ring, as the street sees it: no picture of it, only its light and its reflection
    rl = Lamp("ring", (1, 1, 1), 0.0); tv = [((1 + .055 * math.cos(b)) * math.cos(a), .055 * math.sin(b), (1 + .055 * math.cos(b)) * math.sin(a)) for a in np.linspace(.40, 2 * PI - .40, 72) for b in np.linspace(0, 2 * PI, 8, endpoint=False)]; tf = [(i * 8 + j, i * 8 + (j + 1) % 8, (i + 1) * 8 + (j + 1) % 8, (i + 1) * 8 + j) for i in range(71) for j in range(8)]
    ring = meshobj("ring", A(tv, float), A(tf), rl.m); ring.visible_camera = ring.visible_shadow = ring.visible_diffuse = False
    key = light("AREA", (-1.5, -3.1, 2.7), (0, 0, 1.35), 0, "#ffe9d2", 1.3); fill = light("AREA", (2.0, -2.8, 1.5), (0, 0, 1.2), 0, "#a8b8ff", 1.6); rimL = light("AREA", (-2.3, 1.9, 2.7), (0, 0, 1.35), 0, "#ffffff", .7); rimR = light("AREA", (2.3, 1.7, 2.5), (0, 0, 1.35), 0, "#ffffff", .7); halo = light("AREA", (0, 7.5, 5.2), (0, 0, .4), 0, "#ffffff", 2.6); wash = light("AREA", (0, -3.4, 4.4), (0, 2.6, .9), 0, "#ffffff", 2.0)
    topl = light("AREA", (0, 16, 8.6), (0, 16, 0), 0, "#ffffff", 6.5, 52)  # the light over the whole street
    sky = cached_sky(); skyl = sky[1]; sky[0].location = (0, 95, 14)
    drop_ = [ico_(.006 + .007 * ((i * 7) % 5) / 5) for i in range(70)]; rr = np.random.default_rng(5); dv = [(rr.uniform(0, 2 * PI), rr.uniform(1.0, 2.3), rr.uniform(1.6, 3.6)) for _ in drop_]

    def pow_(l, f, e, col=None):
        l.data.energy = e; l.data.keyframe_insert("energy", frame=f)
        if col is not None: l.data.color = col; l.data.keyframe_insert("color", frame=f)

    def fr(f, t_):
        bt = f / FB; k, u = part(bt); col = A([x ** 2.2 for x in tint(bt)]); hot = (.55 * col + .45)
        kick, low, mel, snr = punch(SND["kick"], bt, .40), punch(SND["bass"], bt, .55), punch(SND["mel"], bt, .55), punch(SND["snare"] or SND["kick"], bt, .35); beat = math.exp(-(bt % 1) / .35); hush = ease(bt, HUSH, HUSH + .25) * (1 - ease(bt, DROP - .06, DROP)); on = 1 - hush; full = bt >= DROP; vo = SND["a"][min(f, len(SND["a"]) - 1)] if f >= 0 else 0
        dark = ease(bt, LAST + .7, BEATS - .2)
        # ---- the street
        put(E, T(0, went(bt), 0), f); W_[0].key(f, (1.4 + .5 * ease(bt, MEL, MEL + 1)) * (1 - .93 * hush) * (1 - dark))
        nm = since(SND["mel"], bt)[1]
        for i in (1, 2, 3): W_[i].key(f, (0 if bt < MEL - .05 else (.35 + 3.4 * mel * (nm % 3 == i - 1) + (.9 if full else 0))) * on * (1 - dark))
        W_[4].key(f, (0 if bt < DRU - .05 else .15 + 3.2 * kick) * on * (1 - dark)); W_[5].key(f, (1.3 + 2.8 * beat) * full * (1 - dark))
        for i, n in enumerate(NE):
            a = bt - MEL - i * .8; flick = 0 if a < 0 else (1.0 if int(a * 11) % 3 else .15) if a < .8 else 1; n.key(f, (.03 + flick * (2.6 + 2.2 * (kick if i % 2 else mel))) * (1 - .97 * hush) * (1 - dark))
        # ---- two cars that like the bass
        for i, q in enumerate(cars):
            s = (-1, 1)[i]; y = K(bt, (MEL, 42.0), (DRU, 19.0), (BAS, 7.4 + i * .7), (BEATS, 7.0 + i * .7), e=lambda u: 1 - (1 - max(0, min(1, u))) ** 1.6); L = SND["bass"]; a, n = since(L, bt); a *= BEAT; hop = 0
            if bt >= BAS and n >= 0: h = (.20 if (n + i) % 2 else .11) * (1.35 if full else 1); hop = h * abs(math.sin(min(PI, a * 11))) * on + .03 * math.exp(-a * 9) * math.sin(a * 46)
            if 0 <= bt - DROP < 1.4: z = (bt - DROP) * BEAT; hop = max(hop, .42 * math.sin(min(PI, z * 8)))
            rear = (n + i) % 3 == 0 and not (0 <= bt - DROP < 1.4); piv = T(0, -1.32 if rear else 1.32, 0); roll = .05 * s * math.exp(-a * 5) * math.sin(a * 20) * (bt >= BAS) * on; q.key(f, T(s * 1.95, y, 0) @ piv @ R((-1 if not rear else 1) * hop, roll, 0) @ piv.inverted(), run=-went(bt) - 0)
            ug[i].key(f, 0 if bt < BAS else (1.5 + 6 * low) * on * (1 - dark))
        hb = ease(bt, MEL, MEL + .4) * on * (1 - dark) * (1 + .6 * kick * (bt >= DRU)) * (1.5 if full else 1); hl.key(f, 7 * hb)
        for q in beams: pow_(q, f, 260 * hb)
        # ---- light
        h = .80 + .20 * beat; pow_(key, f, (165 - 60 * hush) * (1 - dark)); pow_(fill, f, 62 * (1 - .8 * hush) * (1 - dark), tuple(.35 * col + .65 * A((.55, .62, 1.0))))
        g = (230, 300, 360, 430, 500, 500)[k] * (.55 + .75 * (beat if bt < DRU else max(kick, .6 * low))) * (1 - .9 * hush) * (1 - dark); pow_(rimL, f, g, tuple(hot)); pow_(rimR, f, g, tuple(.8 * A(srgb("#ff3d9a")) + .2 if full else hot)); pow_(halo, f, (.1 if bt < MEL else 1) * g * 3.2, tuple(hot)); pow_(wash, f, (230 + 170 * kick) * full * (1 - dark), tuple(.35 * col + .65))
        pow_(topl, f, (1500, 2600, 3300, 3900, 3500, 3500)[k] * (.72 + .5 * (beat if bt < DRU else max(kick, .7 * low))) * (1 - .93 * hush) * (1 - dark), tuple(.62 * col + .38)); skyl.key(f, (.35, .55, .75, .90, .74, .74)[k] * (.8 + .35 * (beat if bt < DRU else kick)) * (1 - .8 * hush) * (1 - dark), tuple(.92 * col + .01))
        # ---- him
        air = 0; cr = 0; z = bt - 33.0
        if 0 < z < 1: cr = math.sin(PI * min(1, z / .48)) if z < .48 else 0; air = .40 * math.sin(PI * max(0, (z - .42) / .58))
        if bt >= DROP: cr = math.exp(-(bt - DROP) / .55)
        p = legs(bt, hard=(.55, .75, 1.0, 1.15, 1.3, 1.3)[k] * (1 - .9 * hush)); p["hip"] = (p["hip"][0], p["hip"][1], p["hip"][2] - .19 * cr); p["bend"] = (p["bend"][0] + .10 * cr - .10 * (air > .05), p["bend"][1], p["bend"][2])
        if air > .02:
            w = sm(air / .18); p["footR"] = tuple(x + (y - x) * w for x, y in zip(p["footR"], (-.17, .20, .26))); p["footL"] = tuple(x + (y - x) * w for x, y in zip(p["footL"], (.17, .05, .22))); p["fpR"] = .6 * w; p["fpL"] = .5 * w
        fa = blend_face(FACE, bt); fa = talk(fa, "night", "me", f / 30)
        i = bisect.bisect_right([m[0] for m in MOVES], bt + .18) - 1; cam_h = K(bt, (0, 1.42), (MEL, 1.38), (DRU, 1.25), (BAS, 1.12), (HUSH, 1.12), (HUSH + .9, 1.42), (DROP - .3, 1.3), (DROP + .25, .62), (42, .70), (50, 1.10), (58, .85), (BEATS, .60))
        sw = K(bt, (0, 0), (MEL, -.10), (DRU, .12), (BAS, -.16), (HUSH, 0), (DROP, 0), (42, .42), (50, -.42), (58, .30), (LAST, 0), (BEATS, 0))
        nod = .11 * beat * (1 - hush); tl = .10 * math.sin(bt * PI / 2 + .4); cx = sw; H.swap("R", MOVES[i][1] in ("chop", "roof", "cross", "heart"), f); H.swap("L", MOVES[i][1] in ("chopL", "cross"), f)
        H.key(f, at=(0, 0, air), face=.10 * math.sin(bt * PI / 4), headr=((nod - .05) * (1 - cr) + .05 * cr, tl, .10 * math.sin(bt * PI / 4 + 1)), aim=(cx, -3.2, cam_h * .5 + .78), aimw=.72 * (1 - .75 * cr), gaze=(cx, -3.2, max(1.1, cam_h)), **p, **hands(bt, MOVES, amp=vo), **fa)
        # ---- the others: there when the lights come back
        for j, q in enumerate(PAL):
            vis = bt >= DROP - .07
            lag = (.05, .0, .10, .07)[j]; x, y = SPOT[j]; j_air = .30 * math.sin(PI * max(0, min(1, (bt - DROP + .55) / .55))) if bt < DROP else 0; cc = math.exp(-(bt - DROP) / .5) if bt >= DROP else 0; pp = legs(bt, lag, hard=1.35); pp["hip"] = (pp["hip"][0], pp["hip"][1], pp["hip"][2] - .16 * cc)
            if not vis: j_air = -12  # under the street, waiting
            b2 = bt - lag; q.key(f, at=(x, y, j_air), face=-.16 * x * .6 + .12 * math.sin(b2 * PI / 4 + j), headr=(.15 * math.exp(-(b2 % 1) / .35), .12 * math.sin(b2 * PI / 2 + j), 0), aim=(0, -3, 1.3), aimw=.45, gaze=(0, -3.2, 1.2), **pp, **hands(bt, CREW, lag, flip=j % 2 == 1), smile=(.55, .35, .2, .5)[j], grin=(.5, .2, .0, .45)[j], brow=((.2, .2), (.3, .0), (-.2, -.2), (.3, .3))[j], open=.25 * (bt % 4 < 1) * (j in (0, 3)))
        # ---- water off the ground when he lands
        a = (bt - DROP) * BEAT
        for o, (th, v, up) in zip(drop_, dv):
            zz = .03 + up * a - 4.9 * a * a; ok = 0 <= a < .8 and zz > 0; o.location = (math.cos(th) * (.18 + v * a), math.sin(th) * (.18 + v * a), zz) if ok else (0, 40, -3); o.keyframe_insert("location", frame=f)
        # ---- camera: he fills the picture, then there is more and more round him
        sc = K(bt, (0, 930), (MEL - .3, 900), (MEL + .5, 760), (DRU - .3, 735), (DRU + .5, 640), (BAS - .3, 620), (BAS + .5, 560), (HUSH, 560), (DROP - .2, 600), (DROP + .25, 470), (41.6, 490), (42.3, 540), (49.6, 560), (50.4, 680), (54, 660), (55.4, 500), (58, 480), (LAST, 480), (BEATS, 470)); sc *= 1 + (.016 * kick + .012 * beat) * (1 - hush) * (bt >= DRU) + .006 * beat
        head = 1.80 - .05; top = K(bt, (0, 815), (MEL, 815), (MEL + .6, 845), (DRU, 845), (DRU + .6, 875), (BAS, 875), (BAS + .6, 905), (HUSH, 905), (HUSH + .9, 985), (DROP - .2, 985), (DROP + .3, 950), (BEATS, 950)); D = KX / sc; sh = 26 * math.exp(-max(0, (bt - DROP) * BEAT) / .16) * (bt >= DROP); S = top - 960 + (head - cam_h) * sc + sh * math.sin(f * 2.4)
        c.location = (cx, -D, cam_h); c.rotation_mode = "QUATERNION"; yaw = math.atan2(cx, D); c.rotation_quaternion = Euler((PI / 2, .012 * math.sin(bt * PI / 4) * (bt >= DRU), yaw)).to_quaternion(); c.data.lens = LENS; c.data.shift_y = S / 1920; c.data.dof.focus_distance = D
        for q, pth in ((c, "location"), (c, "rotation_quaternion"), (c.data, "lens"), (c.data, "shift_y"), (c.data.dof, "focus_distance")): q.keyframe_insert(pth, frame=f)
        # ---- the ring's light
        dd = 15.0; m = dd / KX; rad = ball.radius(bt) * m; M = T(cx - math.sin(yaw) * (dd - D) * 0, dd - D, cam_h + (960 - 560 + S) * m) @ R(0, -ball.gap(bt), 0) @ Matrix.Diagonal((rad, rad, rad, 1)); put(ring, M, f); ring.keyframe_insert("scale", frame=f); rl.key(f, (9 + 10 * punch(script.HITS, bt, .3)) * (1 - .6 * hush) * (1 - dark), tuple(col))
    return fr


def cached_sky():
    """the glow of a city behind the last house"""
    L = Lamp("sky", (1, 1, 1), 0.0); n = L.t; c_ = n.nodes.new("ShaderNodeTexCoord"); m = n.nodes.new("ShaderNodeVectorMath"); m.operation = "LENGTH"; mp = n.nodes.new("ShaderNodeMapping"); mp.inputs["Location"].default_value = (0, 0, 0); mp.inputs["Scale"].default_value = (1 / 46, 1 / 34, 1)
    n.links.new(c_.outputs["Object"], mp.inputs["Vector"]); n.links.new(mp.outputs[0], m.inputs[0]); r = n.nodes.new("ShaderNodeMapRange"); r.interpolation_type = "SMOOTHERSTEP"; r.inputs["From Min"].default_value = 0; r.inputs["From Max"].default_value = 1; r.inputs["To Min"].default_value = 1; r.inputs["To Max"].default_value = 0; n.links.new(m.outputs["Value"], r.inputs["Value"])
    tr = n.nodes.new("ShaderNodeBsdfTransparent"); mx = n.nodes.new("ShaderNodeAddShader"); out = next(q for q in n.nodes if q.type == "OUTPUT_MATERIAL"); st = n.nodes.new("ShaderNodeMath"); st.operation = "MULTIPLY"; e2 = n.nodes.new("ShaderNodeEmission"); L.e2 = e2
    n.links.new(r.outputs[0], st.inputs[0]); n.links.new(st.outputs[0], e2.inputs[1]); n.links.new(e2.outputs[0], mx.inputs[0]); n.links.new(tr.outputs[0], mx.inputs[1]); n.links.new(mx.outputs[0], out.inputs["Surface"])
    def key(f, s, c): st.inputs[1].default_value = s; st.inputs[1].keyframe_insert("default_value", frame=f); e2.inputs[0].default_value = (*c, 1); e2.inputs[0].keyframe_insert("default_value", frame=f)
    L.key = key; o = plane((0, 0, 0), 120, 90, L.m, rot=(PI / 2, 0, 0), name="sky"); o.visible_shadow = o.visible_diffuse = False; return o, L


def ico_(r):
    o = link(bpy.data.objects.new("drop", _ico())); o.scale = (r, r, r); o.visible_shadow = False; return o


def _ico():
    m = bpy.data.meshes.get("icob")
    if m: return m
    o = ell_(1.0, glow("#ffe2a0", 1.6)); m = o.data; m.name = "icob"; bpy.data.objects.remove(o); return m


def blend_face(Ks, bt):
    i = max(0, bisect.bisect_right([a[0] for a in Ks], bt) - 1); b = Ks[i][1]
    if i == 0: return dict(b)
    u = sm((bt - Ks[i][0]) / .55); return mix(Ks[i - 1][1], b, u) if u < 1 else dict(b)
