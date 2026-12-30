"""The cast: Skid the desert hare and his brother, Moss the tortoise, Vesper the magpie. Clay animals on the same skeleton as people."""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import script, groove  # ours, before the older films' folders join the path
sys.path.append(os.path.join(HERE, "../army")); sys.path.append(os.path.join(HERE, "../rome"))
from machines import *
import troops as X
MZ, MW = F.MZ, F.MW


# ------------------------------------------------------------------------------------------------- heads
def _eyes(d, q, S, hood=.62):
    """sockets, the lower lid's bed and the heavy skin over the eye"""
    ex, ey, ez = S["eye"]; er = S["eye_r"]
    d = smax(d, -ell(q, (ex, ey - .012, ez), (er * 1.06, er * 1.20, er * 1.03)), .007)
    e = q - A((ex, ey, ez))
    d = smin(d, smax(length(e) - er * 1.155, (e[:, 2] * math.cos(.30) + e[:, 1] * math.sin(.30) * .35 + er * 1.15 * math.sin(.55)), .006), .010)
    return smin(d, smax(length(e) - er * 1.19, er * hood - e[:, 2] - .18 * e[:, 0], .006), .008)


def _mouth(d, p, q, li=.8):
    """the same lip line as everybody else, so the same expressions work"""
    zc = MZ + .0016 * np.cos(np.clip(p[:, 0] / MW, -1, 1) * PI)
    up = polycap(q, [(0, -.1075, MZ + .0055), (.013, -.1068, MZ + .0070), (MW, -.0850, MZ + .0010)], [.0052 * li, .0056 * li, .002], .004)
    lo = polycap(q, [(0, -.1065, MZ - .0070), (.018, -.1040, MZ - .0062), (MW - .002, -.0850, MZ - .0008)], [.0075 * li, .0066 * li, .002], .004)
    d = smin(smin(d, up, .007), lo, .007)
    sl = np.maximum(np.maximum(np.abs(p[:, 2] - zc) - .0024 * np.clip(1.15 - q[:, 0] / MW, .35, 1), q[:, 0] - MW), np.maximum(-.135 - p[:, 1], p[:, 1] + .070))
    d = smax(d, -sl, .0012)
    return np.maximum(d, -ell(p, (0, -.066, MZ), (.0385, .0350, .0170)))


def _neck(d, p, r0=.044, r1=.052):
    return smin(d, cap(p, F.NECK0, F.NECK1, r0, r1), .020)


def hare_f(S):
    def f(p):
        q = np.abs(p) * A((1, 0, 0)) + p * A((0, 1, 1))
        d = ell(p, (0, .020, .050), (.086, .108, .094))
        d = smin(d, ell(p, (0, -.022, -.070), (.058, .082, .064)), .050)
        d = smin(d, ell(p, (0, -.062, -.128), (.026, .030, .019)), .030)
        d = smin(d, ell(q, (.058, .004, -.062), (.036, .050, .050)), .030)  # full cheeks
        for a, b, r in (((.070, .010, -.050), (.128, .040, -.092), .021), ((.066, .000, -.078), (.112, .028, -.136), .020), ((.050, -.006, -.105), (.078, .012, -.172), .018)):
            d = smin(d, cap(q, a, b, r, .0025), .014)  # and the fur that sticks out of them
        for a, b, r in (((0, -.045, .125), (.012, -.085, .196), .019), ((.020, -.030, .130), (.046, -.058, .192), .016), ((-.020, -.030, .130), (-.030, -.070, .180), .015)):
            d = smin(d, cap(p, a, b, r, .002), .014)  # a tuft between the ears
        d = smin(d, cap(q, (.012, -.086, .046), (.062, -.066, .050), .0135), .020)
        d = smin(d, polycap(p, [(0, -.084, .030), (0, -.110, -.012), (0, -.124, -.042)], [.013, .019, .021]), .024)
        d = smin(d, ell(q, (.020, -.101, -.074), (.027, .027, .022)), .012)  # the two pads the whiskers grow from
        d = smin(d, ell(p, (0, -.074, MZ + .002), (.048, .034, .032)), .020)
        d = _eyes(d, q, S)
        d = smin(d, ell(p + np.abs(p[:, 0:1]) * A((0, 0, -.55)), (0, -.143, -.044), (.0200, .0110, .0110)), .003)
        d = smax(d, -ell(q, (.0095, -.152, -.046), (.0035, .006, .0030)), .003)
        d = smax(d, -cap(p, (0, -.137, -.058), (0, -.116, MZ + .004), .0024), .006)
        d = _mouth(d, p, q, .45)
        return _neck(d, p, .040, .046) - .0008 * noise(p * A((1, 1, .5)), 60, S["seed"])
    return f


def hare_paint(S):
    ex, ey, ez = S["eye"]
    def light(p):
        q = np.abs(p[:, 0]); z = p[:, 2]; fr = np.clip((-p[:, 1] - .02) / .03, 0, 1)
        o = np.exp(-((q / .046) ** 4 + ((z + .098) / .050) ** 4)) * fr + .8 * np.exp(-(np.hypot((q - ex + .003) / .036, (z - ez - .006) / .034)) ** 8) * fr
        o += np.clip((-.135 - z) / .02, 0, 1) * np.clip((.03 - p[:, 1]) / .03, 0, 1)
        return np.clip(o, 0, 1)
    def dark(p):  # a stripe down from each eye, and the tips of the fur
        q = np.abs(p[:, 0]); z = p[:, 2]; fr = np.clip((-p[:, 1]) / .03, 0, 1)
        x = np.interp(z, [-.115, -.06, -.025], [.066, .057, .050])
        o = np.exp(-((q - x) / .0065) ** 4) * np.clip((z + .108) / .012, 0, 1) * np.clip((-.026 - z) / .006, 0, 1) * fr
        return np.clip(o + np.clip((q - .098) / .02, 0, 1) + np.clip((z - .165) / .02, 0, 1), 0, 1)
    def nose(p):
        return (ell(p + np.abs(p[:, 0:1]) * A((0, 0, -.55)), (0, -.143, -.044), (.0200, .0110, .0110)) < .0035).astype(float)
    return dict(light=light, dark=dark, nose=nose, inside=F.paint_(S)["inside"])


def tort_f(S):
    def f(p):
        q = np.abs(p) * A((1, 0, 0)) + p * A((0, 1, 1)); z = p[:, 2]
        d = ell(p, (0, .022, .036), (.094, .112, .082))
        d = smin(d, box(p, (0, -.014, -.062), (.086, .086, .072), .060), .050)
        d = smin(d, ell(q, (.062, -.030, -.090), (.044, .052, .040)), .035)
        d = smin(d, cap(q, (.010, -.094, .040), (.068, -.068, .036), .0175), .018)
        d = smin(d, ell(p, (0, -.092, -.045), (.040, .034, .034)), .030)
        d = smin(d, ell(p, (0, -.078, MZ + .004), (.056, .036, .036)), .020)
        d = smin(d, polycap(q, [(0, -.120, MZ + .012), (.022, -.112, MZ + .012), (.052, -.080, MZ + .004)], [.0085, .0075, .004]), .006)  # the hard edge of his mouth
        d = _eyes(d, q, S, .52)
        d = smax(d, -ell(q, (.011, -.126, -.040), (.004, .008, .0042)), .004)
        d = _mouth(d, p, q, .7)
        n = cap(p, F.NECK0, F.NECK1, .062, .070) + .0040 * np.sin(z * 170 + 9 * p[:, 1]) * np.clip((-.14 - z) / .03, 0, 1)
        d = smin(d, n, .024)
        s = np.clip((z - .02) / .04, 0, 1) + np.clip((q[:, 0] - .070) / .02, 0, 1) * (z > -.08)
        c = np.abs(np.sin(p[:, 0] * 95 + 2 * noise(p, 14, 4))) + np.abs(np.sin(p[:, 1] * 80 + z * 60 + 2 * noise(p, 13, 8)))
        return d + .0022 * np.exp(-(c / .28) ** 2) * np.clip(s, 0, 1) - .0012 * noise(p, 30, 2)
    return f


def tort_paint(S):
    ex, ey, ez = S["eye"]
    def light(p):
        q = np.abs(p[:, 0]); z = p[:, 2]
        return np.clip(np.exp(-((q / .062) ** 4 + ((z + .108) / .045) ** 4)) * (p[:, 1] < -.02) + np.clip((-.16 - z) / .03, 0, 1) * (p[:, 1] < .03), 0, 1)
    def dark(p):
        q = np.abs(p[:, 0]); z = p[:, 2]
        return np.clip(np.clip(noise(p, 34, 11) * 1.6 - .5, 0, 1) * np.clip((z - .02) / .03, 0, 1) + .5 * np.exp(-(np.hypot((q - ex) / .034, (z - ez) / .030)) ** 4) * (p[:, 1] < -.03), 0, 1)
    return dict(light=light, dark=dark, nose=lambda p: np.zeros(len(p)), inside=F.paint_(S)["inside"])


def bird_f(S):
    def f(p):
        q = np.abs(p) * A((1, 0, 0)) + p * A((0, 1, 1))
        d = ell(p, (0, .016, .020), (.087, .108, .100))
        d = smin(d, ell(p, (0, -.036, -.030), (.060, .066, .052)), .040)
        d = smin(d, cap(q, (.010, -.098, .046), (.074, -.060, .062), .0125), .016)
        for i in range(5):  # feathers swept straight back off the skull
            x = (i - 2) * .024
            d = smin(d, cap(p, (x, .030, .095 - abs(x) * .4), (x * 1.6, .175 - abs(x), .150 - abs(x) * 1.2), .022, .002), .012)
        for a, b in (((.066, .030, -.010), (.092, .135, -.018)), ((.060, .030, -.040), (.076, .125, -.070))):
            d = smin(d, cap(q, a, b, .022, .002), .012)
        d = _eyes(d, q, S, .50)
        return _neck(d, p, .040, .050) - .0012 * noise(p * A((1, .4, 1)), 70, 5)
    return f


def bird_paint(S):
    z0 = lambda p: np.zeros(len(p))
    ex, ey, ez = S["eye"]
    ring = lambda p: np.exp(-(np.hypot((np.abs(p[:, 0]) - ex - .004) / .042, (p[:, 2] - ez - .10 * (np.abs(p[:, 0]) - ex)) / .031)) ** 8) * (p[:, 1] < -.02)
    return dict(light=lambda p: np.clip(ring(p) + np.clip((-.175 - p[:, 2]) / .02, 0, 1), 0, 1), dark=z0, nose=z0, inside=z0)


class BeastHead(getattr(F, "Head_", F.Head)):
    """bigger eyes, and awake"""
    def pose(self, frame=None, wide=0.0, squint=0.0, worry=0.0, sleepy=0.0, **k):
        super().pose(frame, wide=wide + self.S.get("awake", .75) - .45 * squint, squint=squint * .7, worry=worry, sleepy=sleepy, **k)


F.Head_ = getattr(F, "Head_", F.Head)
F.Head = lambda S, *a, **k: (BeastHead if S.get("beast") else F.Head_)(S, *a, **k)


BEAST = dict(hare=(hare_f, hare_paint), tort=(tort_f, tort_paint), bird=(bird_f, bird_paint))
if not hasattr(F, "paint_"):
    F.paint_, F.head_f_, F.skin_mat_ = F.paint, F.head_f, F.skin_mat


def fur_mat(S):
    k = ("fur", S["skin"], S["cream"], S["mark"], S["beast"])
    if k in MATS:
        return MATS[k]
    g = N("fur"); c = A(srgb(S["skin"])); v = g.coord("Object")
    st = g.noise(1.0, 3, vec=g.mapv(v, (210, 150, 46)), rough=.6)  # short coat, combed downward
    col = g.ramp(g.noise(9, 3), [(.3, tuple(c * .84)), (.7, tuple(np.minimum(1, c * 1.10)))])
    col = g.mix(g.math("MULTIPLY", g.attr("light"), .94), col, S["cream"])
    col = g.mix(g.math("MULTIPLY", g.attr("dark"), .85), col, S["mark"])
    col = g.mix(g.math("MULTIPLY", g.math("SUBTRACT", st, .46, clamp=True), 1.5 if S["beast"] != "tort" else .4, clamp=True), col, tuple(c * .42))
    col = g.mix(g.attr("nose"), col, "#2a1614"); col = g.mix(g.attr("inside"), col, "#3a0f10")
    h = g.math("ADD", g.math("MULTIPLY", st, 1.0), g.math("MULTIPLY", g.noise(60, 3), .3))
    g.pbr(Base_Color=col, Roughness=g.math("SUBTRACT", .70 if S["beast"] != "bird" else .36, g.math("MULTIPLY", g.attr("nose"), .42)), Sheen_Weight=.35 if S["beast"] == "hare" else .1, Sheen_Roughness=.4, Subsurface_Weight=.12, Subsurface_Radius=(.012, .005, .003), Subsurface_Scale=1.0, Normal=g.bump(h, .55, .0026), Specular_IOR_Level=.35, Coat_Weight=.35 if S["beast"] == "bird" else 0, Coat_Roughness=.25)
    MATS[k] = g.m
    return g.m


F.head_f = lambda S: BEAST[S["beast"]][0](S) if S.get("beast") else F.head_f_(S)
F.paint = lambda S: BEAST[S["beast"]][1](S) if S.get("beast") else F.paint_(S)
F.skin_mat = lambda S, face=True: fur_mat(S) if S.get("beast") else F.skin_mat_(S, face)
B.H = F


def bspec(beast, **k):
    d = dict(beast=beast, cream="#ead2ae", mark="#2a1a14", ear=0.0, bags=0.0, flush=0.0)
    d.update(k)
    return F.spec(**d)


# -------------------------------------------------------------------------------------------------- hares
def ear_f(L, torn):
    """a long leaf of an ear, hollow in front, its root at the origin"""
    def f(p):
        u = np.clip(p[:, 2] / L, 0, 1)
        w = np.interp(u, [0, .12, .45, .75, .93, 1], [.020, .026, .043, .036, .017, .003])
        d = (np.sqrt((p[:, 0] / w) ** 2 + ((p[:, 1] + .010 * np.sin(u * PI)) / (w * .46 + .004)) ** 2) - 1) * w * .5
        d = smax(d, np.maximum(-p[:, 2] - .02, p[:, 2] - L), .008)
        d = smax(d, -ell(p, (0, -.030, L * .50), (.030, .032, L * .40)), .006)
        if torn:
            for x, z, r in ((.046, L * .70, .022), (.050, L * .57, .013), (-.012, L * 1.01, .024)):
                d = smax(d, -np.maximum(np.hypot(p[:, 0] - x, p[:, 2] - z) - r - .003 * noise(p, 120, 2), np.abs(p[:, 1]) - .1), .002)
        return d * .8 - .0012 * noise(p, 60, 6)
    return f


def ear_paint(L):
    def light(p):
        return (np.clip(-(p[:, 1] + .008) / .004, 0, 1) * (np.abs(p[:, 0]) < np.interp(p[:, 2] / L, [0, .12, .45, .75, .95], [.010, .016, .030, .024, .004]))).astype(float)
    return dict(light=light, dark=lambda p: np.clip((p[:, 2] / L - .82) / .08, 0, 1), nose=lambda p: np.zeros(len(p)), inside=lambda p: np.zeros(len(p)))


class Hare(X.Troop):
    """ears on springs: they lag behind the head and jump on the beat"""
    torn, L = True, .30
    vis_ = None

    def ears(self):
        self.er = []
        for s in (-1, 1):
            t = self.torn and s > 0
            v, tr, at = mesh("ear5%d%.2f" % (t, self.L), ear_f(self.L, t), (-.06, -.05, -.03), (.06, .05, self.L + .01), .0026, ear_paint(self.L))
            o = meshobj("ear", v, tr, fur_mat(dict(self.S, cream=self.S.get("inner", "#d98a72"))), at); o.parent = self.head.e; self.er.append((o, s))

    def key(self, f, ear=(0, 0), visor=0.0, **k):
        super().key(f, **k)
        if not hasattr(self, "er"):
            return
        J, b = groove.NOW["J"], groove.between(lambda i: 1 if (i + self.count) % 2 else -1)
        back, out = ear
        for o, s in self.er:
            put(o, T(s * .036, .030, .118) @ R(-.20 - back - .20 * J + (.10 if s > 0 else 0) * b, s * (.20 + out + .06 * b * s + .10 * J), s * .25), f)
        if self.vis_:
            put(self.vis_, T(0, .018, .050) @ R(.70 * visor, 0, 0), f)


def visor(P, c="#1fb8a0"):
    """one wide pane of cracked racing glass on a strap; it swings down over the eyes"""
    e = link(bpy.data.objects.new("visor", None)); e.parent = P.head.e; P.vis_ = e
    def sh(p, r):
        return (np.sqrt((p[:, 0] / .108) ** 2 + (p[:, 1] / .137) ** 2 + (p[:, 2] / .124) ** 2) - r) * .115
    def cut(p):
        az = np.arctan2(p[:, 0], -p[:, 1]); el = np.arctan2(p[:, 2], np.hypot(p[:, 0], p[:, 1]))
        return np.maximum(np.abs(az) - 1.12, np.abs(el - .56) - np.interp(np.abs(az), [0, .10, .5, 1.12], [.21, .25, .25, .13])) * .12
    v, t, _ = mesh("vglass4", lambda p: smax(np.abs(sh(p, 1.05)) - .0022, cut(p), .003), (-.13, -.16, -.03), (.13, .05, .15), .0024)
    g = N("vglass"); s = g.n("ShaderNodeSeparateXYZ", Vector=g.coord("Object")); k = A(srgb(c))
    vz = g.n("ShaderNodeTexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=g.coord("Object"), Scale=24.0).outputs[0]
    near = g.math("SUBTRACT", .052, g.n("ShaderNodeVectorMath", {"operation": "DISTANCE"}, **{"0": g.coord("Object"), "1": g.n("ShaderNodeCombineXYZ", X=.052, Y=-.104, Z=.080)}).outputs["Value"])
    cr = g.math("MULTIPLY", g.math("MULTIPLY", g.math("SUBTRACT", .0011, vz), 3000.0, clamp=True), g.math("MULTIPLY", near, 60.0, clamp=True), clamp=True)
    col = g.mix(cr, g.ramp(g.math("MULTIPLY", s.outputs[2], 9.0), [(.2, tuple(np.minimum(1, k * 1.5 + .05))), (1, tuple(k * .35))]), "#eafff8")
    g.pbr(Base_Color=col, Roughness=.06, Metallic=.55, Coat_Weight=1.0, Coat_Roughness=.03)
    o = meshobj("vglass", v, t, g.m); o.parent = e
    v, t, _ = mesh("vframe4", lambda p: smax(np.abs(sh(p, 1.05)) - .0052, np.abs(cut(p)) - .0052, .003), (-.14, -.17, -.05), (.14, .06, .16), .0030)
    o = meshobj("vframe", v, t, pbr("#191512", .5, bump=(80, .2, .002))); o.parent = e
    v, t, _ = mesh("vstrap4", lambda p: smax(smax(np.abs(sh(p, 1.045)) - .0035, np.abs(np.arctan2(p[:, 2], np.hypot(p[:, 0], p[:, 1])) - .56 - .10 * np.clip(p[:, 1] / .1, -1, 1)) * .12 - .0085, .003), -(np.arctan2(np.abs(p[:, 0]), -p[:, 1]) - 1.05) * .1, .003), (-.14, -.17, -.05), (.14, .17, .16), .0030)
    o = meshobj("vstrap", v, t, leather("#241a14")); o.parent = e


def fleece(P, c="#cdb68e"):
    """the woolly collar of a flying jacket, standing up round the neck"""
    path = [(0.0, -.105, 1.318), (.050, -.088, 1.372), (.092, -.020, 1.420), (.088, .060, 1.436), (0, .112, 1.440)]
    f = lambda p: polycap(np.abs(p) * A((1, 0, 0)) + p * A((0, 1, 1)), path, [.016, .026, .031, .034, .036], .02) - .009 * np.abs(noise(p, 70, 4)) - .004 * noise(p, 26, 7)
    P.on("fleece3", f, (-.16, -.17, 1.27), (.16, .18, 1.50), pbr(c, 1.0, bump=(240, .6, .004), var=.18, sheen=.5), ["chest"], h=.0036)


def courier(P, side=-1):
    """the strap across his chest and the bag it holds"""
    tf = X.tf_of(P); sg = X.sig_of(P)
    path = lambda q: (q[:, 2] - 1.215) * .62 - side * q[:, 0] * .78
    P.on("cstrap2%d" % side + sg, lambda p: smax(smax(np.abs(tf(p) - .009) - .0042, np.abs(path(p)) - .017, .003), np.maximum(p[:, 2] - 1.425, .90 - p[:, 2]), .003), (-.30, -.26, .86), (.30, .24, 1.46), leather("#7a4a24"), ["hips", "chest"], h=.0036)
    b = lambda p: np.minimum(box(p, (-side * .175, .010, .900), (.040, .088, .070), .016), box(p, (-side * .182, .010, .930), (.042, .092, .040), .012))
    P.on("cbag2%d" % side, b, (-.27, -.13, .80), (.27, .13, 1.0), leather("#8a5a2e"), ["hips"], h=.0045)


def jacket_mat(c):
    return pbr(c, .46, bump=(26, .45, .010), var=.32, coat=.12)


def buck(P):
    """two front teeth"""
    for s in (-1, 1):
        o = cube((s * .0062, -.1005, MZ - .0035), (.0110, .0050, .0200), MATS[("ctooth",)], .003); o.parent = P.head.e


def _hare(name, skin, C, s, hands, torn, L, **k):
    S = bspec("hare", name=name, skin=skin, eye=(.0425, -.0770, .0130), eye_r=.0305, iris=k.pop("iris", "#e0a21c"), brow=k.pop("brow", "#3a1c10"), brow_w=1.5, brow_h=.014, **k)
    H_ = type("H_", (Hare,), dict(torn=torn, L=L))
    P = H_(S, C, None, "#3a1c10", s=s, hs=1.30, hands=hands)
    P.ears(); buck(P)
    return P


def skid(hands=("relax", "relax"), bag=True):
    """fast, thin, tired of being asked"""
    P = _hare("skid", "#b4501c", dict(top="#3a2c26", mat=jacket_mat("#33413f"), pants="#6b6152", shoe="#3a2a20", sole="#c9b48a", fat=.94, loose=1.10), 1.0, hands, True, .31)
    visor(P); fleece(P); X.neckcloth(P, "#f2b21c"); X.gloves(P)
    if bag:
        courier(P)
    return P


def brother(hands=("relax", "relax"), clothes=True):
    """older, broader, paler; the other half of the same yellow cloth"""
    P = _hare("rook", "#c98f4e", dict(top="#6a4a30", mat=linen("#7d5a3c", dirt=.3), pants="#4e5358", shoe="#2a1e18", sole="#8a7a5a", fat=1.08, loose=1.06), 1.05, hands, False, .34, iris="#5f9ed0", mark="#4a2c18", cream="#f2e2c6")
    X.neckcloth(P, "#f2b21c")
    return P


# ------------------------------------------------------------------------------------------------ Moss
class Carry(X.Troop):
    """somebody with a thing on their back"""
    back = None

    def key(self, f, **k):
        super().key(f, **k)
        if self.back:
            put(self.back, self.Hc, f)


def shell_f(p):
    q = p - A((0, .118, 1.150))
    d = smax(ell(q, (0, 0, 0), (.330, .230, .390)), -(q[:, 1] + .002), .020)
    u = np.stack([q[:, 0], q[:, 2]], -1); best = np.full(len(p), 9.0); sec = best.copy()
    for j in range(-3, 4):
        for i in range(-2, 3):
            c = A(((i + .5 * (j % 2)) * .150, j * .128)); r = np.hypot(*(u - c).T)
            sec = np.where(r < best, best, np.minimum(sec, r)); best = np.minimum(best, r)
    e = sec - best
    d = d + .014 * np.exp(-(e / .012) ** 2) - .020 * np.clip(1 - best / .085, 0, 1) + .0020 * np.sin(best * 330)
    rim = np.hypot((np.hypot(q[:, 0] / .335, q[:, 2] / .392) - 1) * .34, q[:, 1] - .012) - .024
    return smin(d, rim, .012) * .8 - .003 * noise(p, 20, 3)


def shell_mat():
    g = N("shell"); m = g.noise(7, 5, rough=.7)
    col = g.ramp(g.noise(12, 4), [(.3, "#3a2c18"), (.7, "#6e5430")])
    up = g.n("ShaderNodeSeparateXYZ", Vector=g.coord("Object")).outputs[2]
    k = g.math("MULTIPLY", g.math("SUBTRACT", g.math("ADD", m, g.math("MULTIPLY", g.math("SUBTRACT", up, 1.15), .7)), .54), 9.0, clamp=True)
    col = g.mix(k, col, g.ramp(g.noise(60, 3), [(.3, "#2c4a16"), (.7, "#6f9a30")]))
    g.pbr(Base_Color=col, Roughness=.78, Normal=g.bump(g.math("ADD", g.noise(90, 3), g.math("MULTIPLY", g.math("MULTIPLY", g.noise(260, 3), k), 2.0)), .6, .008))
    return g.m


def harness(P):
    """two straps over the shoulders and a belt as wide as a hand"""
    tf = X.tf_of(P)
    def f(p):
        q = np.abs(p) * A((1, 0, 0)) + p * A((0, 1, 1)); b, z = tf(p), p[:, 2]
        d = smax(np.abs(b - .010) - .0065, np.maximum(np.abs(q[:, 0] - np.interp(z, [.98, 1.25, 1.40], [.190, .165, .110])) - .026, np.maximum(.97 - z, z - 1.43)), .004)
        d = np.minimum(d, smax(np.abs(b - .012) - .0085, np.maximum(np.abs(z - .955) - .034, q[:, 0] - .33), .004))
        return np.minimum(d, box(p, (0, -.262, .955), (.050, .016, .042), .008))
    P.on("harn2", f, (-.36, -.34, .88), (.36, .36, 1.47), leather("#4a3018"), ["hips", "chest"], h=.0055)


def moss(hands=("fist", "fist")):
    """old, slow, enormous; a garden grows on him"""
    S = bspec("tort", name="moss", skin="#7f8f4a", cream="#cdbf86", mark="#48562a", eye=(.0430, -.0800, .0080), eye_r=.0235, iris="#8a5a24", brow="#5f8a2c", brow_w=2.3, brow_h=.006, beard=dict(n=260, L=.105, r0=.0056, seed=4, stache=False), beardc="#6b8f34")
    P = Carry(S, dict(top="#6a5a3c", mat=linen("#8a6a44", dirt=.6), pants="#4a4230", shoe="#3a3020", sole="#1a1610", fat=1.62, loose=1.16, pl=1.35, ylo=-.33, yhi=.36), None, "#6b8f34", s=1.16, hs=1.34, hands=hands, pockets=False)
    harness(P)
    v, t, _ = mesh("shell4", shell_f, (-.40, .06, .72), (.40, .40, 1.60), .0075)
    P.back = link(bpy.data.objects.new("shell", None)); o = meshobj("shell", v, t, shell_mat()); o.parent = P.back
    o.location = (0, .045, -.12); o.scale = (1.22, 1.05, 1.14)
    return P


def hammer():
    """an engine block on a girder. the hand at the origin, the head up +z"""
    m, r = pbr("#4a4d52", .42, .8, bump=(20, .25, .006), var=.35), pbr("#a8451a", .62, .3, bump=(30, .3, .006), var=.35)
    P = [cyl((0, 0, -.42), (0, 0, .98), .026, m, 20), cube((0, 0, 1.06), (.70, .36, .36), r, .03), cube((-.37, 0, 1.06), (.08, .42, .42), m, .02), cube((.37, 0, 1.06), (.08, .42, .42), m, .02), cyl((0, 0, -.44), (0, 0, -.38), .042, m, 20)]
    for k in range(4):
        P.append(cyl((-.21 + k * .14, 0, 1.23), (-.21 + k * .14, 0, 1.30), .045, m, 20))
        for s in (-1, 1):
            P.append(cyl((-.21 + k * .14, s * .175, 1.06), (-.21 + k * .14, s * .200, 1.06), .034, m, 6))
    for k in range(7):
        P.append(cyl((0, 0, -.14 + k * .034), (0, 0, -.118 + k * .034), .0325, leather("#2a1a10"), 18))
    e = link(bpy.data.objects.new("hammer", None)); o = join(P, "hammer"); o.parent = e
    return e


# ---------------------------------------------------------------------------------------------- Vesper
def beak(P):
    m = pbr("#8f8a80", .30, .15, coat=.5, var=.2)
    def f(lo):
        def g(p):
            u = np.clip((-p[:, 1] - .075) / .190, 0, 1)
            w, h = np.interp(u, [0, .35, 1], [.043, .032, .003]), np.interp(u, [0, .35, 1], [.040, .029, .003])
            zc = -.036 - .030 * u ** 2.2
            d = (np.hypot(p[:, 0] / w, (p[:, 2] - zc) / h) - 1) * h * .7
            d = smax(d, np.maximum(-p[:, 1] - .265, p[:, 1] + .070), .004)
            z = p[:, 2] - zc + .006
            return smax(d, z + .0008, .002) if lo else smax(d, -z + .0008, .002)
        return g
    for lo in (0, 1):
        v, t, _ = mesh("beak4%d" % lo, f(lo), (-.055, -.275, -.100), (.055, -.060, .015), .0022)
        o = meshobj("beak", v, t, m); o.parent = P.head.jaw if lo else P.head.e


class Wings:
    """nine steel feathers a side, on a hinge between the shoulders"""

    def __init__(self, n=9):
        m = pbr("#c4ccd8", .38, .75, bump=(40, .08, .002), var=.10); k = pbr("#1a1c22", .35, .7)
        self.e = link(bpy.data.objects.new("wings", None)); self.B = []; base = None
        def bl(p):
            u = np.clip(p[:, 2], 0, 1)
            w = np.interp(u, [0, .10, .70, 1], [.018, .046, .040, .001])
            return np.maximum((np.abs(p[:, 0] - .02 * u) / w + np.abs(p[:, 1]) / .0075 - 1) * .0060, np.maximum(-p[:, 2], p[:, 2] - 1.0))
        v, t, _ = mesh("blade2", bl, (-.06, -.012, -.01), (.08, .012, 1.01), .0040)
        for s in (-1, 1):
            h = link(bpy.data.objects.new("hinge", None)); h.parent = self.e; q = cyl((0, -.02, 0), (0, .05, 0), .038, k, 20); q.parent = h; h.location = (s * .085, .175, 1.31)
            for i in range(n):
                o = meshobj("blade", v, t, m) if base is None else dup(base); base = base or o; o.parent = self.e; self.B.append((o, s, i / (n - 1), h))

    def key(self, f, M, spread=0.0, flap=0.0):
        """spread 0: folded down her back; 1: open like a fan"""
        put(self.e, M, f)
        for o, s, u, h in self.B:
            a = s * ((2.62 + .10 * u) * (1 - spread) + (.42 + 1.75 * u + flap) * spread)
            L = (.78 - .16 * u) * (.80 + .45 * spread) + .16 * math.sin(u * PI) * spread
            put(o, T(*h.location) @ R(0, a, 0) @ R(-.10 - .16 * spread, 0, 0) @ T(0, .010 * u * 9 * .8, .03) @ Matrix.Diagonal((1.25 * (1 if s > 0 else -1), 1, L, 1)), f)
            o.keyframe_insert("scale", frame=f)


class Bird(Carry):
    def key(self, f, spread=0.0, flap=0.0, **k):
        super().key(f, **k)
        if hasattr(self, "w"):
            self.w.key(f, self.Hc, spread, flap)


def vesper(hands=("relax", "relax")):
    """cold, exact, and right"""
    S = bspec("bird", name="vesper", skin="#1c2130", cream="#c9ccd2", mark="#14161c", eye=(.0440, -.0730, .0130), eye_r=.0255, iris="#e8d24a", brow="#0a0b0e", brow_w=1.7, brow_h=.012)
    P = Bird(S, dict(top="#16181e", mat=pbr("#191c24", .40, bump=(30, .3, .006), var=.25, coat=.25), pants="#15161b", shoe="#0e0e12", sole="#2a2c34", fat=.93, loose=1.04), None, "#111", s=1.04, hs=1.22, hands=hands, pockets=False)
    for o in list(P.head.e.children) + list(P.head.jaw.children):
        if o.name.startswith(("teeth", "tongue")):
            bpy.data.objects.remove(o)
    beak(P); P.w = Wings(); X.neckcloth(P, "#f0eee8"); X.gloves(P)
    tf = X.tf_of(P)  # the white front of a magpie
    P.on("bib2", lambda p: smax(smax(np.abs(tf(p) - .003) - .0045, np.abs(p[:, 0]) - np.interp(p[:, 2], [.90, 1.05, 1.25, 1.40], [.050, .095, .085, .05]), .006), np.maximum(p[:, 1] + .02, np.maximum(p[:, 2] - 1.42, .90 - p[:, 2])), .004), (-.2, -.2, .86), (.2, .02, 1.46), linen("#e8e6e0"), ["hips", "chest"], h=.0045)
    return P
