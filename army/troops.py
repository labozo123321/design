"""The cast of the second film: two Canadian soldiers, the Germans who hold the city, the people who live in it. No badges, no emblems."""
import math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import script  # ours, before the other film's folder joins the path
sys.path.append(os.path.join(HERE, "../rome"))
import folk
from anim import T, R
PI = math.pi
from folk import *
from places import *
import face

B.ARM = math.radians(56); B.AD = A((math.sin(B.ARM), 0, -math.cos(B.ARM))); B.ARM_X = .64  # sleeves sculpted well away from the body, so they lift cleanly
KHAKI, GREY = "#7d6a40", "#5f6b62"


def helm_mat(c, net=True):
    k = ("helmm", c, net)
    if k in MATS:
        return MATS[k]
    g = N("helmm")
    s = g.n("ShaderNodeSeparateXYZ", Vector=g.coord("Object"))
    a = g.math("ADD", s.outputs[0], g.math("MULTIPLY", s.outputs[2], .9)); b = g.math("SUBTRACT", s.outputs[0], g.math("MULTIPLY", s.outputs[2], .9))
    a, b = g.math("ADD", a, s.outputs[1]), g.math("SUBTRACT", b, s.outputs[1])
    w = g.math("MAXIMUM", *[g.math("GREATER_THAN", g.math("SINE", g.math("MULTIPLY", q, 420.0)), .72) for q in (a, b)])
    c_ = A(srgb(c)); n = g.noise(24, 4)
    col = g.ramp(n, [(.3, tuple(c_ * .7)), (.7, tuple(np.minimum(1, c_ * 1.2)))])
    if net:
        col = g.mix(g.math("MULTIPLY", w, .75), col, tuple(c_ * .35))
    g.pbr(Base_Color=col, Roughness=.62 if net else .48, Metallic=.0 if net else .25, Normal=g.bump(g.math("ADD", g.math("MULTIPLY", w, 1.0 if net else 0.0), g.math("MULTIPLY", n, .3)), .5, .003))
    MATS[k] = g.m
    return g.m


def helm_can(P, mat=None, crest=None, h=.0032):
    """a shallow dome with a small rim all the way round, under a net"""
    def f(p):
        zc = np.interp(p[:, 1], [-.12, -.02, .16], [.050, .034, .012])
        o = ell(p, (0, .018, .050), (.114, .134, .128))
        d = smax(np.abs(o + .004) - .0042, zc - p[:, 2], .004)
        k = (np.sqrt((p[:, 0] / .134) ** 2 + ((p[:, 1] - .016) / .158) ** 2) - 1) * .134
        b = smax(smax(k, np.abs(p[:, 2] - zc - .10 * k) - .0042, .003), -(o + .006), .003)
        return smin(d, b, .012)
    v, t, _ = mesh("hcan2", f, (-.15, -.16, -.02), (.15, .19, .20), h)
    on_head(P, meshobj("helm", v, t, mat or helm_mat("#5c5a34")))
    chin(P, "#6b5a34")


def helm_ger(P, mat=None, crest=None, h=.0032):
    """a deep dome that flares over the ears and the neck"""
    def f(p):
        zc = np.interp(p[:, 1], [-.12, -.070, -.030, .02, .16], [.050, .044, -.022, -.044, -.056])
        k = 1 + .20 * np.clip((.030 - p[:, 2]) / .075, 0, 1) ** 1.2
        q = p * A((1, 1, 1)); q[:, 0] = p[:, 0] / k; q[:, 1] = .018 + (p[:, 1] - .018) / k
        o = smin(ell(q, (0, .018, .052), (.113, .132, .126)), box(q, (0, .026, -.012), (.106, .112, .05), .06), .03)
        d = smax(np.abs(o + .004) - .0042, zc - p[:, 2], .004)
        vis = smax(ell(p, (0, -.050, .050), (.112, .105, .0075)), -(o + .006), .003)
        rim = smax(np.abs(o + .003) - .0068, np.abs(p[:, 2] - zc - .004) - .0050, .003)
        return smin(np.minimum(d, rim), smax(vis, p[:, 1] + .02, .01), .008)
    v, t, _ = mesh("hger2", f, (-.16, -.17, -.09), (.16, .20, .20), h)
    on_head(P, meshobj("helm", v, t, mat or helm_mat("#4a524c", False)))
    chin(P, "#2a201a")


def chin(P, c):
    """the strap from ear to ear under the jaw"""
    sk = F.head_f(P.S)
    def f(p):
        q = np.abs(p) * A((1, 0, 0)) + p * A((0, 1, 1))
        y = -.012 - .045 * np.clip((-.02 - p[:, 2]) / .15, 0, 1)
        d = np.abs(sk(p) - .0035) - .0022
        return smax(smax(d, np.abs(p[:, 1] - y) - .0062, .002), p[:, 2] - .05, .002)
    v, t, _ = mesh("chin2" + repr(sorted((k, str(x)) for k, x in P.S.items() if k in ("w", "jaw", "long", "fat", "chin"))), f, (-.14, -.12, -.20), (.14, .06, .06), .0026)
    o = meshobj("chin", v, t, leather(c)); o.parent = P.head.e
    return o


def capmesh(P, key, f, mat, lo=(-.18, -.21, -.02), hi=(.18, .19, .22)):
    v, t, _ = mesh(key, f, lo, hi, .0032)
    return on_head(P, meshobj(key, v, t, mat))


def cap_officer(P):
    m, b = linen("#4c5650"), pbr("#0c0d0f", .22, coat=.6)
    capmesh(P, "ocap", lambda p: smin(ell(p + A((0, 0, .18)) * p[:, 1:2] * A((0, 0, 1)), (0, .012, .150), (.140, .150, .030)), smax(ell(p, (0, .018, .06), (.106, .126, .125)), np.abs(p[:, 2] - .10) - .04, .01), .02), m)
    capmesh(P, "oband", lambda p: smax(np.abs(ell(p, (0, .018, .05), (.108, .128, .135))) - .004, np.abs(p[:, 2] - .070) - .016, .003), linen("#23292a"))
    capmesh(P, "ovis2", lambda p: smax(ell(p + (p[:, 1:2] + .10) * A((0, 0, -.30)), (0, -.088, .066), (.088, .072, .007)), p[:, 1] + .070, .006), b)


def cap_flat(P, c="#5a4a3a"):
    capmesh(P, "fcap", lambda p: smin(ell(p, (0, .008, .098), (.120, .138, .050)), ell(p, (0, -.105, .068), (.070, .052, .008)), .02) - .002 * fbm(p, 30, 2, 3), linen(c, dirt=.4))


def beret(P, c="#5a4a30"):
    capmesh(P, "beret", lambda p: smin(ell(p + p[:, 0:1] * A((0, 0, .38)), (.016, .016, .108), (.128, .132, .040)), smax(np.abs(ell(p, (0, .018, .05), (.106, .126, .13))) - .005, np.abs(p[:, 2] - .068) - .012, .003), .012), linen(c))


class Troop(Person):
    """long sleeves, collar, trousers: Person with a jacket in place of the tunic"""

    def sleeves(self, lo):
        """the side of the body stays with the body when an arm goes up, the sleeve goes with the arm: no bat wings"""
        o = self.top; n = len(o.data.vertices); v = np.zeros(n * 3, np.float32); o.data.vertices.foreach_get("co", v); v = v.reshape(-1, 3).astype(float)
        use = [g.name for g in o.vertex_groups]; sg = B.segs()
        D = np.stack([cap(v, sg[b][0], sg[b][1], sg[b][2]) for b in use], -1)
        q = v * A((0, 1, 1)) + np.abs(v) * A((1, 0, 0)) - B.joint("sh"); t = q @ B.AD; side = length(q - t[:, None] * B.AD)
        far = np.clip((side - .060 * lo) / .022, 0, 1) * np.clip((t + .01) / .05, 0, 1)
        arm = np.clip((.070 * lo - side) / .016, 0, 1) * np.clip((t - .055) / .05, 0, 1)
        for i, b in enumerate(use):
            D[:, i] += .20 * far if b[:2] in ("ua", "fa") else .20 * arm
        D -= D.min(1)[:, None]; W = np.exp(-D / .020); W[W < .03] = 0; W /= W.sum(1)[:, None]
        for i, b in enumerate(use):
            g = o.vertex_groups[b]; g.remove(range(n)); qw = np.round(W[:, i] * 40).astype(int)
            for k in np.unique(qw):
                if k:
                    g.add(np.nonzero(qw == k)[0].tolist(), k / 40, "REPLACE")

    def __init__(self, S, C, hair=None, hair_color="#2b1b12", s=1.0, hs=1.17, hands=("relax", "relax"), web=None, pockets=True, h=.0065, hh=.0018, legs=True):
        Person.made = getattr(Person, "made", -1) + 1; self.count = Person.made
        self.fat = C.get("fat", 1.0)
        C.setdefault("sleeve", "long"); C.setdefault("rib", False); C.setdefault("collar", True); C.setdefault("loose", 1.06); C.setdefault("seed", 56)
        B.Char.__init__(self, S, C, hair, hair_color, s=s, hs=hs, hands=hands, h=h, hh=hh, legs=legs)
        self.h_ = h
        self.sleeves(C["loose"])
        tk = {k: v for k, v in C.items() if k in ("loose", "fat", "hem", "collar", "seed")}
        tf = B.top_f(C); sig = repr(sorted(tk.items()))
        if pockets:
            def pk(p):
                q = p * A((0, 1, 1)) + np.abs(p) * A((1, 0, 0))
                b = tf(p)
                bx = np.maximum(np.abs(q[:, 0] - .078) - .040, np.abs(p[:, 2] - 1.215) - .044)
                fl = np.maximum(np.abs(q[:, 0] - .078) - .043, np.abs(p[:, 2] - 1.250 + .10 * np.abs(q[:, 0] - .078)) - .016)
                d = np.minimum(smax(np.abs(b - .003) - .004, bx, .005), smax(np.abs(b - .006) - .004, fl, .004))
                d = np.minimum(d, smax(np.abs(b - .010) - .0045, np.hypot(q[:, 0] - .078, p[:, 2] - 1.243) - .0075, .003))
                pl = smax(np.abs(b - .003) - .003, np.maximum(np.abs(p[:, 0] - .004) - .016, np.abs(p[:, 2] - 1.14) - .235), .003)  # the button band
                return smax(np.minimum(d, pl), p[:, 1] + .03, .004)
            self.on("pock" + sig, pk, (-.20, -.24, .88), (.20, .0, 1.42), C["mat"], ["hips", "chest"], h=.0034)
        if web:
            def wb(p):
                q = p * A((0, 1, 1)) + np.abs(p) * A((1, 0, 0))
                b, z = tf(p), p[:, 2]
                st = np.maximum(np.abs(q[:, 0] - np.interp(z, [.98, 1.30, 1.42], [.112, .100, .078])) - .018, np.maximum(.985 - z, z - 1.432))
                d = smax(np.abs(b - .008) - .0045, st, .004)
                be = np.maximum(np.abs(z - .985) - .024, q[:, 0] - .215)
                d = np.minimum(d, smax(np.abs(b - .007) - .006, be, .004))
                y = -.128 * C["loose"] * self.fat - .012
                for x, w in ((.058, .030), (.128, .032)):
                    yy = y + (.045 if x > .1 else 0)
                    pch = box(q, (x, yy, 1.000), (w, .022, .044), .010)
                    d = np.minimum(np.minimum(d, pch), box(q, (x, yy - .004, 1.026), (w + .002, .023, .016), .008))
                return np.minimum(d, box(p, (0, y - .004, .985), (.020, .006, .020), .004))
            self.on("webb2" + sig, wb, (-.26, -.24, .93), (.26, .22, 1.46), web, ["hips", "chest"], h=.0036)


# ---- the cool stuff: what they carry and how they wear it
def goggles(P, z=.092, c="#2a1d14", lens="#ff9a3a", up=True):
    """two round lenses in a leather mask, pushed up on the helmet, the strap running round it"""
    f = lambda p: smax(np.abs(np.sqrt((p[:, 0] / .114) ** 2 + ((p[:, 1] - .018) / .134) ** 2) - np.sqrt(np.clip(1 - ((p[:, 2] - .050) / .128) ** 2, .01, 1))) * .115 - .0055, np.abs(p[:, 2] - z - .16 * (p[:, 1] + .10) * -.35) - .0085, .003)
    v, t, _ = mesh("gstrap%.3f" % z, f, (-.15, -.16, .02), (.15, .19, .17), .0030)
    on_head(P, meshobj("gstrap", v, t, leather("#17110d")))
    dy = .018 - .134 * math.sqrt(max(0, 1 - ((z - .050) / .128) ** 2))
    tilt = math.asin(min(1, (z - .050) / .128)) * .85
    G = T(0, dy - .002, z) @ R(-tilt, 0, 0)
    ring = pbr("#8d8476", .30, 1.0, bump=(60, .1, .002), var=.15)
    gl = pbr(lens, .06, .55, coat=1.0)
    for s in (-1, 1):
        M = G @ T(s * .040, 0, 0) @ R(0, 0, s * .22)
        for prof_, m in (([(.0, -.004), (.036, -.004), (.038, .004), (.034, .014), (.029, .016), (.027, .012), (0, .012)], leather(c)), ([(.0295, .010), (.0325, .013), (.0315, .019), (.0265, .019), (.0255, .013)], ring), ([(.0, .0175), (.012, .017), (.022, .0150), (.0268, .0125), (0, .010)], gl)):
            o = lathe(prof_, m, seg=36); o.matrix_basis = M @ R(PI / 2, 0, 0); on_head(P, o)
    o = cube((0, 0, 0), (.022, .012, .013), leather(c), .004); o.matrix_basis = G @ T(0, -.006, 0); on_head(P, o)


def tf_of(P):
    return B.top_f(P.C)


def sig_of(P):
    return repr(sorted((k, v) for k, v in P.C.items() if k in ("loose", "fat", "hem", "collar", "seed")))


def ammo(P, side=1, rows=17):
    """a belt of cartridges from one shoulder to the other hip"""
    tf = tf_of(P)
    path = lambda q: (q[:, 2] - 1.215) * .62 - side * q[:, 0] * .78  # 0 on the middle line of the belt
    along = lambda q: side * q[:, 0] * .62 + (q[:, 2] - 1.215) * .78
    lim = lambda p: np.maximum(np.maximum(p[:, 2] - 1.425, .945 - p[:, 2]), np.abs(p[:, 0]) - .205)
    P.on("ammoL4%d" % side + sig_of(P), lambda p: smax(smax(np.abs(tf(p) - .013) - .0035, np.abs(path(p)) - .026, .003), lim(p), .003), (-.30, -.26, .90), (.30, .24, 1.46), leather("#3a2616"), ["hips", "chest"], h=.0036)
    def shells(p):
        u = along(p); c = np.round(u / .0215) * .0215
        r = np.hypot(u - c, tf(p) - .022)
        w = path(p)
        return np.maximum(np.maximum(np.maximum(r - np.interp(w, [-.045, -.018, .026, .034, .052], [.0082, .0082, .0082, .0050, .0012]), np.abs(w - .003) - .047), lim(p)), p[:, 1] + .005) * .8
    P.on("ammoB5%d" % side + sig_of(P), shells, (-.30, -.27, .92), (.30, .0, 1.44), pbr("#d9a040", .24, 1.0, var=.15), ["hips", "chest"], h=.0022)


def hang(P, spots=((-.088, 1.205), (.092, 1.150)), c="#4a5a34"):
    """grenades clipped to the straps"""
    tf = tf_of(P)
    def front(x, z):
        y = np.linspace(-.30, 0, 400); q = np.stack([np.full(400, x), y, np.full(400, z)], -1)
        return float(y[np.argmax(tf(q) < 0)])
    Q = [(x, front(x, z) - .036, z) for x, z in spots]
    def body(p):
        d = np.full(len(p), 9.0)
        for q in Q:
            r = p - A(q); a = np.arctan2(r[:, 1], r[:, 0])
            g = np.minimum(np.abs(np.sin(a * 4)) * .022, np.abs(np.sin(r[:, 2] * 200)) * .012)
            d = np.minimum(d, ell(r, (0, 0, 0), (.029, .029, .041)) + .004 * np.exp(-(g / .0035) ** 2))
        return d * .8
    def top(p):
        d = np.full(len(p), 9.0)
        for q in Q:
            d = np.minimum(np.minimum(np.minimum(d, cap(p, A(q) + A((0, 0, .036)), A(q) + A((0, 0, .060)), .011)), box(p, A(q) + A((.018, 0, .052)), (.018, .006, .004), .002)), box(p, A(q) + A((.034, 0, .024)), (.003, .006, .030), .002))
            r = p - A(q) - A((-.020, -.010, .048)); d = np.minimum(d, np.hypot(np.hypot(r[:, 0], r[:, 2]) - .013, r[:, 1]) - .0024)
        return d
    P.on("hangB" + repr(spots) + sig_of(P), body, (-.20, -.30, 1.0), (.20, -.02, 1.32), pbr(c, .5, .15, bump=(90, .2, .002), var=.2), ["chest"], h=.0020)
    P.on("hangT" + repr(spots) + sig_of(P), top, (-.20, -.30, 1.0), (.20, -.02, 1.34), pbr("#8d9198", .32, 1.0), ["chest"], h=.0020)


def neckcloth(P, c="#8f2a1e"):
    """a scarf wound round the neck, knotted a little to one side"""
    def f(p):
        a = np.arctan2(p[:, 0], -(p[:, 1] - .030))
        d = np.full(len(p), 9.0)
        for i, (z, r) in enumerate(((1.415, .086), (1.437, .080), (1.456, .071))):
            zz = z - .016 * np.cos(a) + .005 * np.sin(a * 2 + i * 2)
            d = smin(d, np.hypot(np.hypot(p[:, 0], (p[:, 1] - .030) / 1.02) - r, (p[:, 2] - zz) * .95) - .0165, .006)
        d = smin(d, ell(p, (.022, -.072, 1.404), (.026, .019, .021)), .008)
        for s, L in ((-1, .075), (1, .095)):
            d = smin(d, box(p, (.022 + s * .020 + (1.40 - p[:, 2]) * 0, -.090, 1.385 - L / 2), (.018, .005, L / 2), .005) if False else cap(p, (.022, -.078, 1.398), (.022 + s * .030, -.112 * P.fat ** .5, 1.398 - L), .010, .017), .008)
        return d - .0020 * np.sin(a * 22 + 3 * noise(p, 14, 2)) - .0022 * fbm(p, 26, 2, 5)
    P.on("ncloth3%.2f" % P.fat, f, (-.14, -.17, 1.26), (.14, .15, 1.50), linen(c, dirt=.25), ["chest"], h=.0032)


def gloves(P, c="#2a1c14", cut=-.088):
    """leather gloves; the fingertips are bare unless cut is None"""
    k = ("glove", c, cut, P.S["skin"])
    if k not in MATS:
        g = N("glove"); z = g.n("ShaderNodeSeparateXYZ", Vector=g.coord("Object")).outputs[2]
        w = g.math("LESS_THAN", z, cut if cut else -9.0); n = g.noise(120, 3); l_ = A(srgb(c))
        lea = g.ramp(g.noise(18, 3), [(.3, tuple(l_ * .7)), (.7, tuple(np.minimum(1, l_ * 1.4)))])
        g.pbr(Base_Color=g.mix(w, lea, tuple(A(srgb(P.S["skin"])) * .92)), Roughness=g.math("ADD", .42, g.math("MULTIPLY", w, .12)), Normal=g.bump(n, .3, .002))
        MATS[k] = g.m
    for e in P.hands:
        for o in e.children:
            o.data = o.data.copy(); o.data.materials.clear(); o.data.materials.append(MATS[k])


def lapels(P, c, fat=1.0):
    """a coat's wide collar, two rows of buttons"""
    tf = tf_of(P)
    def f(p):
        q = p * A((0, 1, 1)) + np.abs(p) * A((1, 0, 0)); b = tf(p); z = p[:, 2]
        w = np.interp(z, [1.16, 1.33, 1.345, 1.43], [.004, .100, .088, .070]); in_ = np.interp(z, [1.16, 1.43], [.0, .040])
        lp = smax(smax(np.abs(b - .007) - .0055, np.maximum(q[:, 0] - w, in_ - q[:, 0]), .004), np.maximum(np.maximum(1.155 - z, z - 1.43), p[:, 1] - .02), .004)
        a = np.arctan2(p[:, 0], -(p[:, 1] - .030))
        r = np.hypot(p[:, 0], p[:, 1] - .030) - (.082 + .20 * np.clip(z - 1.42, 0, 1))
        col = smax(smax(np.abs(r) - .0055, np.abs(z - 1.445 - .006 * np.cos(a)) - .040, .004), .50 - np.abs(a), .006)
        return np.minimum(lp, col)
    P.on("lapel2" + sig_of(P), f, (-.18, -.26, 1.12), (.18, .16, 1.52), c, ["chest"], h=.0034)
    def bt(p):
        q = p * A((0, 1, 1)) + np.abs(p) * A((1, 0, 0)); b = tf(p); d = np.full(len(p), 9.0)
        for z in (1.13, 1.06, .93, .86):
            d = np.minimum(d, smax(np.abs(b - .004) - .0055, np.hypot(q[:, 0] - .062, p[:, 2] - z) - .0125, .003))
        return smax(d, p[:, 1] + .02, .002)
    P.on("cbut2" + sig_of(P), bt, (-.10, -.26, .82), (.10, .0, 1.16), pbr("#c9ccd2", .25, 1.0), ["hips", "chest"], h=.0026)


def leo_spec(**k):
    return F.spec(**{**dict(name="leo", lips=.80, stub=.95, chin=1.34, jaw=1.17, w=1.0, nose=.98, nose_w=1.05, hook=.20, iris="#58a8dc", skin="#dfa47c", brow="#1f130c", brow_w=1.7, brow_h=-.004, scar=1, neck=1.22, cheek=1.12, eye_r=.0212, bags=.35, ear=.88), **k})


def leo(hands=("relax", "relax"), helmet_=True, under=False, **k):
    """one eye, one helmet, one very bad mood"""
    C = dict(top=KHAKI, mat=linen("#75643a", dirt=.55), pants="#5c4d30", shoe="#1d130d", sole="#110c09", loose=1.15, fat=1.02)
    P = Troop(leo_spec(), C, None if helmet_ and not under else press(F.roman(n=700, L=.060)) if under else F.roman(n=700, L=.060), "#1f130c", s=1.03, hs=1.10, hands=hands, web=linen("#9a8752"), pockets=False, **k)
    if helmet_:
        helm_can(P, helm_mat("#4f5030")); goggles(P, .088)
    patch(P, 1)
    for o in (P.head.eyes[1], *P.head.lids[1]):  # nothing pokes through the patch
        o.hide_render = True
    ammo(P, 1); hang(P, ((-.098, 1.255), (-.102, 1.130), (.112, 1.105))); neckcloth(P, "#8f2a1e"); gloves(P)
    return P


def willy(hands=("relax", "relax"), helmet_=True, under=False, **k):
    S = F.spec(name="willy", skin="#eab490", w=1.03, jaw=1.10, chin=1.1, fat=.30, nose=.95, nose_w=1.25, lips=1.0, iris="#5f9a4a", brow="#8a4a1e", brow_w=1.5, flush=.95, ear=1.05, neck=1.2, beard=dict(n=300, L=.036, full=1.0), beardc="#a8501c")
    C = dict(top=KHAKI, mat=linen("#7d6b40", dirt=.5), pants="#5c4d30", shoe="#1d130d", sole="#110c09", fat=1.10, loose=1.13)
    P = Troop(S, C, None if helmet_ and not under else F.roman(n=600, L=.055), "#8a4a1e", s=1.0, hs=1.11, hands=hands, web=linen("#9a8752"), pockets=False, **k)
    if helmet_:
        helm_can(P, helm_mat("#55542f")); goggles(P, .088, lens="#5fb0c8")
    ammo(P, -1); hang(P, ((.100, 1.250),)); neckcloth(P, "#3f5a34"); gloves(P)
    return P


GERS = [dict(skin="#dcae90", jaw=1.0, chin=1.15, w=.95, nose=1.25, hook=.8, iris="#8fc0dc", brow="#4a3220", brow_w=1.5, ear=1.05, neck=1.05, scar=1), dict(skin="#e2ab88", w=1.08, jaw=1.18, chin=1.2, fat=.55, nose_w=1.4, nose=.9, iris="#5a8a9a", brow="#8a5a26", brow_w=1.6, flush=.9, neck=1.35),
        dict(skin="#cf9670", w=1.0, jaw=1.12, chin=1.3, nose=1.1, old=.8, iris="#9a7a3a", brow="#1f1510", brow_w=1.8, stub=1.0, bags=.8, neck=1.2), dict(skin="#ecc2a4", w=.93, jaw=.88, long=1.05, nose=.95, iris="#5fa0c8", brow="#b07a34", ear=1.15, neck=.9)]


def german(i=0, hands=("relax", "relax"), helmet_=True, web=True, gog=None, **k):
    S = F.spec(name=f"ger{i}", seed=i + 5, **GERS[i % 4])
    C = dict(top=GREY, mat=linen(("#4c5852", "#465049", "#525a50", "#4a5654")[i % 4], dirt=.5), pants="#363d3a", shoe="#100d0b", sole="#080706", fat=(1.0, 1.16, 1.04, .97)[i % 4], loose=1.13)
    P = Troop(S, C, None if helmet_ else F.roman(n=500, L=.050, seed=i + 2), ("#5a3a1e", "#a5762e", "#2a1c12", "#c08a40")[i % 4], s=(1.02, 1.06, 1.03, .97)[i % 4], hs=1.11, hands=hands, web=leather("#15100d") if web else None, **k)
    if helmet_:
        helm_ger(P, helm_mat(("#3a423e", "#343b38")[i % 2], False))
        if (i % 2 == 0) if gog is None else gog:
            goggles(P, .094, lens="#c8402a" if i % 4 == 0 else "#8a9aa0")
    if i % 4 in (0, 2):
        ammo(P, 1 if i % 4 else -1)
    neckcloth(P, ("#2a2e30", "#4a4438", "#23282a", "#5a5a52")[i % 4]); gloves(P, "#120e0c", None)
    return P


def monocle(P, side=-1):
    ex, ey, ez = P.S["eye"]
    bpy.ops.mesh.primitive_torus_add(major_radius=.0275, minor_radius=.0024, major_segments=44, minor_segments=12)
    o = bpy.context.object; o.data.materials.append(gold("#e0b04a", .18)); o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
    o.matrix_basis = T(side * ex, ey - .028, ez - .001) @ R(PI / 2 - .05, 0, side * .20); on_head(P, o)


def officer(i=0, hands=("relax", "relax"), cap=True, **k):
    """long black leather, a hard cap, a cold eye"""
    S = F.spec(name=f"off{i}", seed=9 + i, **(dict(skin="#e2bca2", w=.96, jaw=.98, chin=1.15, cheek=1.2, nose=1.25, hook=.9, old=.7, iris="#a8d4e8", brow="#a8a298", brow_w=1.3, bags=.9, scar=1, neck=1.0) if i % 2 == 0 else dict(skin="#d99c7c", w=1.10, jaw=1.18, chin=1.15, fat=.9, nose_w=1.4, old=.7, iris="#8a9a5a", brow="#2a1c12", brow_w=1.7, flush=.95, neck=1.4)))
    lea = pbr(("#15161a", "#2a1c15")[i % 2], .30, bump=(26, .45, .006), var=.25, coat=.35)
    C = dict(top="#15161a", mat=lea, pants="#1c1f20", shoe="#0a0908", sole="#060505", fat=(1.02, 1.20)[i % 2], hem=.50, loose=1.12)
    P = Troop(S, C, press(F.roman(n=420, L=.045)) if cap else F.roman(n=420, L=.045), "#a8a298", s=1.05, hs=1.10, hands=hands, pockets=False, **k)
    lapels(P, lea)
    P.on("obelt3" + sig_of(P), lambda p: smax(np.abs(tf_of(P)(p) - .007) - .006, np.maximum(np.abs(p[:, 2] - .995) - .026, np.abs(p[:, 0]) - .222), .004), (-.30, -.26, .93), (.30, .24, 1.06), leather("#0c0a09"), ["hips", "chest"], h=.0034)
    P.on("obuck2" + sig_of(P), lambda p: smax(np.abs(tf_of(P)(p) - .014) - .004, np.maximum(np.abs(p[:, 0]) - .030, np.abs(p[:, 2] - .995) - .024), .004), (-.05, -.26, .95), (.05, -.02, 1.04), pbr("#c9ccd2", .22, 1.0), ["hips", "chest"], h=.0026)
    gloves(P, "#0c0b0c", None)
    if cap:
        cap_officer(P)
    if i % 2 == 0:
        monocle(P)
    return P


def general(hands=("relax", "relax"), **k):
    S = F.spec(name="gen", skin="#e6a88a", w=1.04, jaw=1.05, fat=.6, nose=1.25, nose_w=1.25, old=1.1, iris="#5a7a8a", brow="#d8d2c6", brow_w=1.7, flush=1.0, neck=1.2, beard=dict(n=300, L=.036, full=0.0), beardc="#e2dccf")
    C = dict(top=KHAKI, mat=linen("#7a6a44"), pants="#6d5c38", shoe="#2a1c14", fat=1.18)
    P = Troop(S, C, press(F.roman(n=420, L=.045)), "#d8d2c6", hands=hands, web=linen("#a3935e"), **k)
    beret(P)
    return P


def woman(hands=("relax", "relax"), c="#a3482f", **k):
    S = F.spec(name="mum", skin="#efc2a4", w=.95, jaw=.88, chin=.86, fat=.42, cheek=.92, nose=.72, nose_w=.85, lips=1.15, lipc="#b8483e", iris="#4f7a5a", brow="#6b4424", brow_w=.8, flush=.8, neck=.78, eye_r=.0232, bags=.1)
    C = dict(top=c, mat=linen(c), pants="#4a3a34", shoe="#3a2418", loose=.94, hem=.55)
    P = Troop(S, C, F.mane(n=560, L=.12, wild=.12), "#8a5a2c", s=.94, hs=1.13, hands=hands, pockets=False, **k)
    neckcloth(P, "#e8dcc4")
    return P


def granny(hands=("relax", "relax"), **k):
    S = F.spec(name="gran", skin="#e9b99c", w=1.0, jaw=.92, fat=.7, nose=1.2, nose_w=1.2, old=1.3, iris="#6b7a86", brow="#cfc8bc", lips=.8, flush=.9, neck=1.0)
    C = dict(top="#4a4e6b", mat=linen("#565b7e", dirt=.2), pants="#2e2c34", shoe="#2a1c14", loose=1.0, hem=.52, fat=1.15)
    P = Troop(S, C, F.mane(n=460, L=.070, r0=.0060, wild=.10), "#e6e0d6", s=.90, hs=1.15, hands=hands, pockets=False, **k)
    return P


def grandpa(hands=("relax", "relax"), **k):
    S = F.spec(name="opa", skin="#dfa584", w=.98, jaw=.98, nose=1.4, nose_w=1.3, old=1.3, iris="#5a7a8a", brow="#e0dad0", brow_w=1.8, ear=1.4, neck=.9, beard=dict(n=300, L=.045, full=0.0), beardc="#e2dccf")
    C = dict(top="#3f4a3a", mat=linen("#4f5c48", dirt=.3), pants="#3a332c", shoe="#2a1c14", loose=1.04)
    P = Troop(S, C, press(F.roman(n=420, L=.050)), "#e0dad0", s=.97, hs=1.14, hands=hands, pockets=False, **k)
    cap_flat(P)
    return P


def kid(hands=("relax", "relax"), i=0, **k):
    S = F.spec(name=f"kid{i}", skin="#f2c6a8", w=1.03, jaw=.86, chin=.62, long=.78, fat=.50, cheek=1.0, nose=.50, nose_w=.95, iris="#3f7fae", brow="#a5702e", brow_w=.8, eye_r=.0272, flush=1.0, ear=1.35, neck=.70, bags=0)
    C = dict(top="#c9712c", mat=linen(("#d9782c", "#3f7f9a")[i % 2]), pants="#3a3a44", shoe="#4a2a18", loose=.95)
    P = Troop(S, C, F.roman(n=620, L=.075, seed=4 + i), "#c98a3c", s=.68, hs=1.42, hands=hands, pockets=False, **k)
    neckcloth(P, "#3f6f9a")
    return P


def press(hair, z=.045):
    """hair under a hat: nothing grows above the band"""
    def h(S):
        P, r = hair(S)
        k = P[:, 0, 2] < z
        P = P[k].copy(); P[..., 2] = np.minimum(P[..., 2], z + .012)
        return P, r
    h.key = ("press", z, hair.key)
    return h


folk.helmet = lambda P, mat=None, crest=None, h=.0032: helm_can(P, mat, None, h)  # rows of soldiers wear ours
