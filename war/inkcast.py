"""Our own people: cut in planes like folded paper, wide glowing eyes under one hard lash line, hair in solid blades, two-tone streetwear.
Drop-in for the head module that body.Char uses (Head, skin_mat, spec)."""
import math
import numpy as np
import bpy
import face as F
import head as H0
from sdf import A, box, cap, ell, fbm, length, mesh, noise, polycap, smax, smin, sphere
from bl import MATS, N, link, meshobj, srgb

PI = math.pi
F.MZ, F.MW = MZ, MW = -.0895, .0345  # a smaller mouth, closer to the nose
INKC = "#0d0a14"


def spec(**k):
    d = dict(name="x", skin="#e2a884", w=1.0, jaw=1.0, chin=1.0, long=1.0, cheek=1.0, nose=1.0, nose_w=1.0, eye=(.0405, -.0595, .002), eye_r=.0290, slant=.16, lash=1.0, ear=1.0, lips=.55, iris="#39c6b4", flush=.5,
             brow=INKC, brow_w=1.0, brow_h=.004, lipc="#b25a50", old=0.0, stub=0.0, neck=1.0, bags=0.0, seed=1, beard=None, beardc=None, tone=1.0)
    d.update(k); return d


def skull(S, grow=0.0):
    w, L, jw, ch = S["w"], S["long"], S["jaw"], S["chin"]

    def f(p):
        q = np.abs(p[:, 0]); y, z = p[:, 1], p[:, 2]
        d = ell(p, (0, .020, .054), (.095 * w, .112, .104))
        zs = [-.158 * L, -.140 * L, -.100 * L, -.050, .010, .060]
        hw = np.interp(z, zs, [.016 * ch, .027 * ch, .056 * jw, .075 * jw * .5 + .0375, .087 * w, .088 * w])
        fr = np.interp(z, zs, [.086, .096, .0905, .088, .087, .084])
        side = (q - hw) * .90
        front = -y - fr
        cheek_ = (q * .80 - y * .60 - (hw * .80 + fr * .60) * np.interp(z, zs, [.83, .84, .82, .835, .88, .90]))  # the long cut from cheekbone to chin
        low = (-z - .156 * L) * .93 + np.clip(y + .075, 0, 1) * .60  # the jaw climbs to the ear
        back = y - .050
        j = smax(smax(smax(side, front, .016), cheek_, .007), smax(low, smax(back, z - .060, .02), .012), .010)
        return smin(d, j, .030) - grow
    return f


def head_f(S):
    w, L = S["w"], S["long"]; ex, ey, ez = S["eye"]; er = S["eye_r"]; sk = skull(S)

    def f(p):
        q = p.copy(); q[:, 0] = np.abs(q[:, 0]); d = sk(p)
        # a straight brow, a carved socket
        d = smin(d, cap(q, (.012, -.079, .040), (.062 * w, -.064, .047), .0125), .016)
        d = smax(d, -ell(q, (ex, ey - .016, ez), (er * 1.10, er * 1.05, er * .98)), .010)
        e = q - A((ex, ey, ez))
        fill = smax(length(e) - er * 1.13, e[:, 2] + er * .46 + .10 * e[:, 0], .005); d = smin(d, fill, .012)  # under the eye
        sl_ = e[:, 2] - S["slant"] * .8 * e[:, 0]; hood = smax(length(e * A((.98, 1, 1))) - er * 1.20, er * .70 - sl_, .004); d = smin(d, hood, .010)
        if S["bags"]:
            arc = e[:, 2] + er * (1.16 - .25 * (e[:, 0] / er) ** 2); d = d + .0024 * S["bags"] * np.exp(-(arc / .0022) ** 2) * np.exp(-(e[:, 0] / (er * .8)) ** 4) * (e[:, 1] < 0)
        # the nose is a wedge: two flat sides, one flat floor
        ns, nw = S["nose"], S["nose_w"]; z = p[:, 2]; zt, zb = .030, -.0455 - .004 * ns
        u = np.clip((zt - z) / (zt - zb), 0, 1); ridge = -.083 - (.006 + .036 * ns) * u ** 1.25; half = (.0050 + .0125 * nw * u ** 1.3)
        sd = (q[:, 0] - half - np.clip(p[:, 1] - ridge, 0, 1) * .36) * .93
        fl = (zb - z + np.clip(p[:, 1] - ridge, 0, 1) * -.30) * .95
        n_ = smax(smax(sd, ridge - p[:, 1], .0045), smax(fl, np.maximum(z - zt, p[:, 1] + .060), .003), .004); d = smin(d, n_, .006)
        # mouth: one clean cut, a hint of a lip
        li = S["lips"]; d = smin(d, ell(p, (0, -.070, MZ + .001), (.046, .0262, .030)), .022)
        zc = MZ + .0012 * np.cos(np.clip(p[:, 0] / MW, -1, 1) * PI)
        up = polycap(q, [(0, -.0965, MZ + .0046), (.012, -.0958, MZ + .0054), (MW - .003, -.0850, MZ + .0010)], [.0046 * li, .0046 * li, .0012], .003)
        lo = polycap(q, [(0, -.0960, MZ - .0058), (.013, -.0948, MZ - .0052), (MW - .005, -.0850, MZ - .0008)], [.0072 * li, .0062 * li, .0012], .003)
        d = smin(smin(d, up, .005), lo, .005)
        sl = np.maximum(np.maximum(np.abs(z - zc) - .0022 * np.clip(1.15 - q[:, 0] / MW, .35, 1), q[:, 0] - MW), np.maximum(-.135 - p[:, 1], p[:, 1] + .070))
        d = smax(d, -sl, .0008); d = np.maximum(d, -ell(p, (0, -.063, MZ), (.0385, .0330, .0170)))
        if S["old"]:  # a few cuts, no more: brow, cheek
            o = S["old"]; fr = np.clip((-p[:, 1] - .05) / .03, 0, 1)
            for zz in (.074, .090):
                d = d + .0026 * o * fr * np.exp(-((z - zz - .005 * np.cos(q[:, 0] * 55)) / .0018) ** 2) * np.clip((.046 - q[:, 0]) / .010, 0, 1)
            d = smax(d, -polycap(q, [(.026, -.106, -.040), (.040, -.094, -.064), (.045, -.086, -.086)], [.0010, .0022 * min(1, o), .0008]), .003)
            for a in (-.2, .3):
                t = q[:, 0] - ex - er * 1.05; d = d + .0022 * o * np.exp(-((z - ez - a * t) / .0015) ** 2) * np.clip(t / .004, 0, 1) * np.clip((.020 - t) / .006, 0, 1) * (p[:, 1] < 0)
        if S["ear"] > 0:
            s = S["ear"]; o = q - A((.090 * w, .020, -.006)); c, n = math.cos(.5), math.sin(.5); o = np.stack([o[:, 0] * c - o[:, 1] * n, o[:, 0] * n + o[:, 1] * c, o[:, 2]], -1)
            e = smax(ell(o, (.004, .002, .004), (.0095 * s, .0225 * s, .0345 * s)), (o[:, 1] * .5 - o[:, 2] * .85 - .026 * s), .004)
            e = smax(e, -ell(o, (.0140, -.003, .006), (.0085 * s, .0125 * s, .0215 * s)), .002); d = smin(d, e, .006)
        nk = S["neck"]; d = smin(d, cap(p, (0, .026, -.095), (0, .044, -.37), .043 * nk, .050 * nk), .010)
        return d
    return f


def paint(S):
    ex, ey, ez = S["eye"]
    hard = lambda x, k=.0022: np.clip(x / k + .5, 0, 1)

    def red(p):  # one hard-edged band of colour over the nose and cheeks
        q = np.abs(p[:, 0]); mid = -.030 + .010 * np.cos(q * 50); o = hard(.0135 * (1 - (q / .090) ** 4) - np.abs(p[:, 2] - mid - .006)) * (p[:, 1] < -.01) * hard(.078 - q, .004)
        return np.clip(o * S["flush"] + 1.0 * hard(q - .098 * S["w"], .004) * (np.abs(p[:, 2]) < .05) * .5, 0, 1)

    def dark(p):
        q = np.abs(p[:, 0]); r = np.hypot((q - ex) / 1.05, (p[:, 2] - ez - .003) / .95); return hard(.0335 - r, .004) * (p[:, 1] < -.02)

    def stub(p):
        q = np.abs(p[:, 0]); z = p[:, 2]; top = np.interp(q, [0, .020, .036, .050, .07, .09], [MZ + .020, MZ + .018, MZ + .004, -.078, -.050, -.010]); return hard(top - z, .003) * hard(z + .172, .004) * hard(.045 - p[:, 1], .01) * S["stub"]

    def lip(p):
        q = np.abs(p[:, 0]); k = np.clip(q / (MW + .001), 0, 1); top = MZ + .0098 * (.5 + S["lips"] * .6) - .0090 * k ** 2 + .0012 * np.exp(-((q - .010) / .006) ** 2); bot = MZ - .0125 * (.5 + S["lips"] * .6) + .0112 * k ** 2
        return hard(np.minimum(top - p[:, 2], p[:, 2] - bot), .0016) * (q < MW) * (p[:, 1] < -.078)

    def inside(p):
        return ((p[:, 1] > -.0925 + 8.0 * p[:, 0] ** 2) & (p[:, 1] < -.030) & (np.abs(p[:, 0]) < MW) & (np.abs(p[:, 2] - MZ) < .0145)).astype(float)

    def line(p):  # three pen strokes: under the nose, down one side of it, under the lip
        q = np.abs(p[:, 0]); z = p[:, 2]; zb = -.0455 - .004 * S["nose"]; w = .0050 + .0125 * S["nose_w"]
        o = hard(.0021 - np.abs(z - zb + .0016 - .002 * (q / w) ** 2), .0010) * (q < w * 1.16) * (p[:, 1] < -.088)
        u = np.clip((.022 - z) / (.022 - zb), 0, 1); o = np.maximum(o, hard(.0010 - np.abs(p[:, 0] - (.0062 + (w - .006) * u ** 1.4)), .0008) * (z < -.006) * (z > zb) * (p[:, 1] < -.080))
        return o
    return dict(red=red, dark=dark, stub=stub, lip=lip, inside=inside, line=line)


def skin_mat(S, face=True):
    k = ("ours2", S["skin"], S["lipc"], face, S["stub"] > 0)
    if k in MATS:
        return MATS[k]
    g = N("ours"); c = A(srgb(S["skin"])); col = tuple(c)
    if face:
        mx = lambda a, am, t: g.mix(g.math("MULTIPLY", g.attr(a), am), col, t)
        col = mx("red", .50, tuple(np.minimum(1, c * A((1.05, .52, .46))))); col = mx("dark", .34, tuple(c * A((.60, .36, .42)))); col = mx("stub", .36, tuple(c * A((.40, .38, .46)))); col = mx("lip", .75, S["lipc"]); col = g.mix(g.attr("inside"), col, "#2a0a12"); col = g.mix(g.math("MULTIPLY", g.attr("line"), .88), col, INKC)
    g.pbr(Base_Color=col, Roughness=.55, Subsurface_Weight=.15, Subsurface_Radius=(.010, .004, .002), Subsurface_Scale=1.0, Specular_IOR_Level=.30)
    MATS[k] = g.m; return g.m


def flat(c, rough=.6, spec_=.3, glow_=0.0):
    k = ("flat", str(c), rough, spec_, glow_)
    if k not in MATS:
        g = N("flat"); g.pbr(Base_Color=c, Roughness=rough, Specular_IOR_Level=spec_, **(dict(Emission_Color=c, Emission_Strength=glow_) if glow_ else {})); MATS[k] = g.m
    return MATS[k]


def hair_mat(c):
    """two flat tones in long strokes and one clean band of shine"""
    k = ("blade", str(c))
    if k not in MATS:
        g = N("blade"); v = A(srgb(c)); s = g.n("ShaderNodeSeparateXYZ", Vector=g.coord("Object")); nz = g.noise(1.0, 2, vec=g.mapv(g.coord("Object"), (26, 26, 7)))
        col = g.ramp(nz, [(.50, tuple(v)), (.515, tuple(np.minimum(1, v * 1.9 + .006)))]); g.pbr(Base_Color=col, Roughness=.42, Specular_IOR_Level=.50); MATS[k] = g.m
    return MATS[k]


def eye_mat(iris):
    """white, one dark ring, a lit iris, a slit of light under the pupil"""
    k = ("oeye", iris)
    if k in MATS:
        return MATS[k]
    g = N("oeye"); s = g.n("ShaderNodeSeparateXYZ", Vector=g.coord("Object"))
    r = g.math("SQRT", g.math("ADD", g.math("POWER", s.outputs[0], 2.0), g.math("POWER", s.outputs[2], 2.0))); r = g.math("ADD", r, g.math("MULTIPLY", g.math("GREATER_THAN", s.outputs[1], 0.0), 2.0))
    c = A(srgb(iris)); lo = g.ramp(g.math("ADD", g.math("MULTIPLY", s.outputs[2], .8), .5), [(.30, tuple(np.minimum(1, c * 1.55 + .05))), (.62, tuple(c * .50))])
    col = g.ramp(r, [(.0, "#07050c"), (.262, "#07050c"), (.275, "#ffffff"), (.548, "#ffffff"), (.560, "#0a0812"), (.630, "#0a0812"), (.645, "#f4efe6"), (1.0, "#f4efe6")])
    ir = g.math("MULTIPLY", g.math("GREATER_THAN", r, .268), g.math("LESS_THAN", r, .554)); col = g.mix(ir, col, lo)
    g.pbr(Base_Color=col, Roughness=.4, Specular_IOR_Level=.2, Emission_Color=lo, Emission_Strength=g.math("MULTIPLY", ir, .22)); MATS[k] = g.m; return g.m


class Head(getattr(F, "Head_", F.Head)):
    def __init__(self, S, hair=None, hair_color=INKC, h=.0018):
        self.S = S; h = .0016
        sig = "ours8" + repr(sorted((k, v) for k, v in S.items() if k in ("w", "jaw", "chin", "long", "nose", "nose_w", "eye", "eye_r", "ear", "lips", "old", "neck", "bags")))
        v, t, at = mesh(sig, head_f(S), (-.135, -.150, -.40), (.135, .155, .175), h, paint(S))
        self.e = link(bpy.data.objects.new(S["name"] + "_head", None)); self.jaw = link(bpy.data.objects.new("jaw", None)); self.jaw.parent = self.e
        self.o = meshobj("head", v, t, skin_mat(S), at); self.o.parent = self.e; self.shapes(v); self.teeth()
        ex, ey, ez = S["eye"]; er = S["eye_r"]
        import bmesh
        me = bpy.data.meshes.new("eye"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=48, v_segments=32, radius=1.0); bm.to_mesh(me); bm.free(); me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool)); me.materials.append(eye_mat(S["iris"]))
        self.eyes, self.lids, self.brows, self.ink = [], [], [], []
        for s in (-1, 1):
            o = link(bpy.data.objects.new("eye", me)); o.parent, o.location, o.scale = self.e, (s * ex, ey, ez), (er,) * 3; self.eyes.append(o)
            for (gx, gz, gr) in ((-.24, .30, .135), (.20, -.26, .060)):  # the light in the eye rides on it
                b = self.ball(gr); b.parent = o; b.location = (gx, -math.sqrt(1 - gx * gx - gz * gz), gz); b.scale = (1, .25, 1); self.ink.append(b)
            pr = []
            for up in (True, False):
                x = self.lid(er, up); x.parent, x.location, x.rotation_mode = self.e, (s * ex, ey, ez), "XYZ"; pr.append(x)
                k = self.lash(er, s, up); k.parent = x; self.ink.append(k)
            self.lids.append(tuple(pr))
        self.browline(); self.hair, self.beard, self.parts = None, [], []
        if hair is not None:
            for i, (f, c, lo, hi, hh) in enumerate(hair(S)):
                v, t, _ = mesh("hairA" + sig + repr(hair.key) + str(i), f, lo, hi, hh, relax=2); o = meshobj("hair", v, t, hair_mat(c or hair_color)); o.pass_index = 3; self.parts.append(o)
                if i == 0:
                    self.hair = o; o.parent = self.e
                else:
                    o.parent = self.hair
        if S["beard"]:
            kw = S["beard"]; c = S.get("beardc") or hair_color
            for i, f in enumerate(beard_f(S, **kw)):
                v, t, _ = mesh("beard7" + sig + repr(sorted(kw.items())) + str(i), f, (-.12, -.16, -.30), (.12, .08, .02), .0020, relax=2); o = meshobj("beard", v, t, hair_mat(c)); o.parent = self.jaw if i == 0 else self.e; o.pass_index = 3; self.beard.append(o)
        self.o.pass_index = 1
        for o in self.eyes + self.ink:
            o.pass_index = 4
        for o, _s in self.brows:
            o.pass_index = 5
        for a in self.lids:
            for o in a:
                o.pass_index = 1
        self.pose()

    def teeth(self):
        super().teeth()
        for par in (self.e, self.jaw):  # further back: this face is flatter than clay
            for o in par.children:
                if o.name.startswith(("teeth", "tongue")):
                    o.location, o.scale = (0, .0135, 0), (.86, 1, 1)

    def ball(self, r):
        import bmesh
        me = bpy.data.meshes.new("gl"); bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=14, v_segments=10, radius=r); bm.to_mesh(me); bm.free(); me.materials.append(flat("#ffffff", .5, .2, .9)); return link(bpy.data.objects.new("gl", me))

    def lash(self, er, s, up):
        """the hard line: thin at the nose, heavy at the temple, flicked out past the corner"""
        L = self.S["lash"]; n = 40; a = np.linspace(-1.42, 1.55 if up else 1.30, n); u = (a * 1.0 + 1.42) / 2.97; sg = 1 if up else -1
        th = (.15 + .36 * np.clip(u, 0, 1) ** 1.2) * L if up else .055 * np.clip((u - .25) / .3, 0, 1) * np.clip((.92 - u) / .2, 0, 1) * L + .004
        if up:
            th = th * np.clip((1.02 - u) / .10, .02, 1)
        P = []
        for r, k in ((er * 1.085, 0), (er * 1.085, 1), (er * 1.17, 1), (er * 1.17, 0)):
            b = -.05 + k * (th + .05); lift = .34 * np.clip((u - .86) / .14, 0, 1) ** 1.2 if up else 0
            P.append(np.stack([s * np.sin(a) * r, -np.cos(a) * np.cos(b) * r, sg * (np.cos(a) * np.sin(b) * r) + lift * er * .95], -1))
        P = np.stack(P, 1).reshape(-1, 3); q = []
        for i in range(n - 1):
            for j in range(4):
                j2 = (j + 1) % 4; q.append((i * 4 + j, i * 4 + 4 + j, i * 4 + 4 + j2, i * 4 + j2))
        q += [(0, 1, 2, 3), ((n - 1) * 4 + 3, (n - 1) * 4 + 2, (n - 1) * 4 + 1, (n - 1) * 4)]
        return meshobj("lash", P, np.array(q), flat(INKC, .7, .1))

    def browline(self):
        """two hard wedges"""
        S = self.S; f = head_f(S); W = S["brow_w"]; n = 22
        for s in (-1, 1):
            a = np.linspace(0, 1, n); x = .0125 + a * .0560; zc = .0410 + .0105 * np.minimum(a / .62, 1) - .0125 * np.clip((a - .62) / .38, 0, 1); hh = .0064 * W * np.interp(a, [0, .06, .62, 1], [.75, 1.0, .78, .06])
            y = np.full(n, -.15)
            for _ in range(60):
                y = y + np.clip(f(np.stack([x, y, zc], -1)), -.002, .008)
            V = []
            for dy, sz in ((-.0055, 1), (-.0055, -1), (.004, -1), (.004, 1)):
                V.append(np.stack([x + (.004 if sz > 0 else 0) * (1 - a), y + dy, zc + sz * hh], -1))
            V = np.stack(V, 1).reshape(-1, 3) - A((.034, -.095, .040)); V[:, 0] *= s; q = []
            for i in range(n - 1):
                for j in range(4):
                    j2 = (j + 1) % 4; q.append((i * 4 + j, i * 4 + 4 + j, i * 4 + 4 + j2, i * 4 + j2))
            q += [(0, 1, 2, 3), ((n - 1) * 4 + 3, (n - 1) * 4 + 2, (n - 1) * 4 + 1, (n - 1) * 4)]
            o = meshobj("brow", V, np.array(q), flat(S["brow"], .7, .1), smooth=False); o.parent, o.location = self.e, (s * .034, -.095, .040); self.brows.append((o, s))

    def pose(self, frame=None, **k):
        k = dict(k); w = k.get("worry", 0.0)
        super().pose(None, **k)
        for (u, l), s in zip(self.lids, (-1, 1)):  # the eye itself is cut on a slant, and the slant acts
            t = -s * (self.S["slant"] - .16 * max(0, w) + .14 * max(0, -w)); u.rotation_euler.x -= .07; u.rotation_euler.y = t; l.rotation_euler.y = t * .7
        if frame is not None:
            eu = [(tuple(u.rotation_euler), tuple(l.rotation_euler)) for u, l in self.lids]
            super().pose(frame, **k)
            for (u, l), (a, b) in zip(self.lids, eu):
                u.rotation_euler, l.rotation_euler = a, b; u.keyframe_insert("rotation_euler", frame=frame); l.keyframe_insert("rotation_euler", frame=frame)


# ------------------------------------------------------------------------------------------- hair: solid blades
def at_(a, el, k=1.0, S=None):
    """a point on the hair: azimuth from the face (+ = his left), elevation, distance from the skull"""
    return A((math.sin(a) * math.cos(el) * .099 * k, .020 - math.cos(a) * math.cos(el) * .117 * k, .052 + math.sin(el) * .108 * k))


def line_(front=.088, nape=-.070, temple=.040, side=.004):
    return lambda p: np.interp(p[:, 1], [-.10, -.060, -.034, .0, .03, .09], [front, front - .004, temple, side, -.030, nape])


def capf(S, t=.010, ln=None, k=.005):
    sk = skull(S); ln = ln or line_()
    return lambda p: smax(sk(p) - t * np.clip((p[:, 2] - ln(p)) / .028, .22, 1), ln(p) - p[:, 2], k)  # thin at the hairline


def blades(L, k=.005, flat_=1.0):
    """each: (points, radius at the widest, where it is widest). tapered to a point"""
    def f(p):
        d = None
        for pts, r, wide in L:
            pts = [A(x, float) for x in pts]; n = len(pts); u = np.linspace(0, 1, n); rs = r * np.where(u < wide, .55 + .45 * u / max(wide, 1e-3), np.maximum((1 - u) / (1 - wide), .04) ** .75)
            e = polycap(p, pts, rs, 0.0); d = e if d is None else smin(d, e, k)
        return d
    return f


def union(*fs, k=.004):
    def f(p):
        d = fs[0](p)
        for g in fs[1:]:
            d = smin(d, g(p), k)
        return d
    return f


BOX = ((-.19, -.19, -.26), (.19, .22, .24))


def hair(name, key, *parts):
    def h(S):
        return [(f(S), c, *BOX, .0030) for f, c in parts]
    h.key = (name, key); return h


def arc_(pts, n=7):
    """smooth path through a few points"""
    P = np.array(pts, float); m = len(P); t = np.linspace(0, m - 1, n); i = np.clip(t.astype(int), 0, m - 2); u = (t - i)[:, None]; g = lambda j: P[np.clip(j, 0, m - 1)]
    a, b, c, d = g(i - 1), g(i), g(i + 1), g(i + 2)
    return .5 * (2 * b + (c - a) * u + (2 * a - 5 * b + 4 * c - d) * u ** 2 + (3 * b - a - 3 * c + d) * u ** 3)


def long_(part=.018, L=-.19, streak=None, seed=1, flick=.020, cuts=9, full=1.0, open_=1.0):
    """one heavy mass, cut into blades: parted, open at the face like a curtain, a ragged pointed hem"""
    R_ = np.random.default_rng(seed); ph = R_.uniform(0, 6); saw = lambda u: np.abs((u % 1) - .5) * 2

    def base(p):
        x, y, z = p.T; a = np.arctan2(x - part * np.clip((z - .02) / .10, 0, 1) * (y < .06), -(y - .020)); lo = np.clip((.050 - z) / (.050 - L), 0, 1)
        rx = (.110 + .010 * np.sin(lo * PI) + flick * lo ** 3) * full; ry = (.128 + .004 * lo + flick * lo ** 3) * full
        zz = np.maximum(z - .050, 0); k = np.sqrt((x / rx) ** 2 + ((y - .020) / ry) ** 2 + (zz / .122) ** 2); d = (k - 1) * .105
        u = a * cuts / (2 * PI) + ph + .05 * np.sin(z * 26); g = saw(u); d = d + .0085 * (1 - g) ** 3 * np.clip((.165 - z) / .05, .15, 1) + .0035 * (1 - saw(u * 2 + .3)) ** 4
        d = smax(d, -d - .017, .004)
        hem = L + .050 * (1 - saw(u + .5)) ** 1.2 * 1.0 + .012 * np.sin(a * 3 + ph); d = smax(d, (hem - z) * .7, .004)
        xo = np.interp(z, [-.14, -.06, .0, .045, .080, .104, .126], [.074, .080, .083, .078, .056, .030, .0]) * open_; op = np.minimum(xo - np.abs(x - part * np.clip((z - .04) / .08, 0, 1)), .02 - y)  # > 0 inside the opening
        return smax(d, op, .004), a, op

    def mass(S):
        cp = capf(S, .010, line_(.094, -.10, .056, .0))
        return lambda p: smin(base(p)[0], cp(p), .003)

    def lock(S):
        def f(p):
            d, a, op = base(p); return smax(d - .0022, np.maximum(-op - .024, part - p[:, 0]), .003)
        return f
    ps = [(mass, None)] + ([(lock, streak)] if streak else [])
    return hair("long2", (part, L, streak, seed, flick, cuts, full, open_), *ps)


def bob(part=-.02, L=-.105, streak=None, seed=2, cuts=8):
    return long_(part, L, streak, seed, flick=-.016, cuts=cuts, full=1.02)


def curls(n=70, r=.024, seed=5, front=.088, side=.010, nape=-.060, out=1.10, top=1.0):
    """a crown of round coils with a hard short side"""
    R_ = np.random.default_rng(seed); i = np.arange(n * 3) + .5; ph, th = np.arccos(1 - 2 * i / (n * 3)), PI * (1 + 5 ** .5) * i; d = np.stack([np.cos(th) * np.sin(ph), np.sin(th) * np.sin(ph), np.cos(ph)], -1); ln = line_(front, nape, .060, side + .045)
    C = A((0, .020, .052)) + d * A((.099, .117, .108)) * out; C = C[C[:, 2] > ln(C) + .006]; rad = r * R_.uniform(.80, 1.20, len(C)); C = C + d[:len(C)] * 0; C[:, 2] += (C[:, 2] > .08) * .016 * top

    def coils(p):
        D = np.full(len(p), 9.0)
        for c, q in zip(C, rad):
            D = smin(D, length(p - c) - q, .0025)
        return D
    return hair("curls", (n, r, seed, front, side, nape, out, top), (lambda S: union(capf(S, .006, line_(front, nape, .052, side)), coils, k=.003), None))


def crop(t=.011, front=.086, spikes=9, lean=.25, seed=3, up=.045, r=.020, fade=.004, back=0.0):
    """tight sides, a block of blades on top pushed one way"""
    R_ = np.random.default_rng(seed); B = []
    for row, el in enumerate((.72, .98, 1.25)):
        for i in range(spikes - row * 2):
            a = (i / max(1, spikes - row * 2 - 1) - .5) * (1.9 + row * .5); p0 = at_(a, el, 1.0); p1 = at_(a + .1, el + .10, 1.15); tip = p0 + A((lean * .06 * (1 + .5 * R_.random()), (-.040 + .075 * back * 2 if row < 2 else .01) + .050 * back, up * R_.uniform(.8, 1.25))); B.append((arc_([p0, p1, tip], 6), r, .35))
    return hair("crop", (t, front, spikes, lean, seed, up, r, fade, back), (lambda S: union(capf(S, fade, line_(front - .004, -.055, .046, -.012), .003), lambda p: smax(skull(S)(p) - t, .098 - .18 * np.clip(p[:, 1] + .03, 0, 1) - p[:, 2], .010), blades(B), k=.005), None))


def slick(t=.013, front=.092, seed=4, part=.030, nape=-.060, grooves=34):
    """combed back hard from the forehead, lines cut into it"""
    def f(S):
        sk = skull(S); L0 = line_(front, nape, .046, -.006)
        def g(p):
            x, y, z = p.T; q = np.abs(x); peak = -.012 * np.exp(-(x / .016) ** 2) + .010 * np.exp(-((q - .046) / .016) ** 2)  # a small point in the middle, bare temples
            edge = z - L0(p) - peak * (y < -.03); top = np.clip((z - .070) / .05, 0, 1); body = t * (.45 + 1.05 * top)
            d = sk(p) - body * np.clip(edge / .016, .10, 1)
            u = (x + .10 * np.sign(x - part) * np.clip(y + .09, 0, .2) * 0 + .006 * np.sin(y * 34 + seed)) * grooves * 1.6; s_ = np.abs((u % 1) - .5) * 2
            d = d + .0065 * np.clip(1 - s_, 0, 1) ** 3 * top + .0035 * np.clip(1 - np.abs((u * .5 % 1) - .5) * 2, 0, 1) ** 4 * (1 - top) * 0
            return smax(d, -edge, .003)
        return g
    return hair("slick", (t, front, seed, part, nape, grooves), (f, None))


def buns(streak=None, front=.084, tails=True, seed=6):
    """two high tails, a straight fringe"""
    B = []
    for s in (-1, 1):
        c = at_(s * 1.9, .55, 1.16)
        for i in range(5):
            o = A((s * (.018 + .012 * i), .010 * (i - 2), .030 - .014 * i)); B.append((arc_([c, c + o * 1.2, c + o * 1.6 + A((s * .012, 0, -.045)), c + o * 1.7 + A((s * .006, .004, -.120 - .012 * (i % 3)))], 7), .019, .45))
        for i in range(3):
            a = s * (.16 + .30 * i); B.append((arc_([at_(a * .5, 1.05, 1.05), at_(a, .62, 1.13), at_(a * 1.10, .36 - .10 * (i == 2), 1.13)], 6), .0185, .45))
    bands = lambda p: np.minimum(*[sphere(p, at_(s * 1.9, .55, 1.14), .0175) for s in (-1, 1)])
    return hair("buns", (streak, front, seed), (lambda S: union(capf(S, .011, line_(front, -.065, .046, .0)), blades(B), k=.005), None), (lambda S: bands, streak or "#ffd23a"))


def topknot(streak=None, seed=7, r=.050):
    """swept up into a knot, a loose blade each side"""
    c = A((0, .060, .185)); B = [(arc_([at_(s * .35, .85, 1.1), at_(s * .75, .40, 1.14), A((s * .104, -.050, -.020)), A((s * .100, -.056, -.085))], 7), .0100, .3) for s in (-1, 1)]; K = [(arc_([at_(a, .45, 1.03), at_(a, .95, 1.10), c], 6), .024, .6) for a in np.linspace(-PI, PI, 13)[:-1]]
    return hair("knot", (seed, r), (lambda S: union(capf(S, .010, line_(.088, -.060, .050, .0)), blades(K), blades(B), lambda p: ell(p, c, (r, r, r * .82)) - .004 * np.sin(p[:, 0] * 90 + p[:, 2] * 70), k=.006), None))


def beard_f(S, length_=.030, full=1.0, stache=True, **_):
    sk = skull(S)
    def jawf(p):
        q = np.abs(p[:, 0]); z = p[:, 2]; top = np.interp(q, [0, .020, .034, .046, .070, .095], [MZ - .017, MZ - .017, MZ - .006, -.082, -.050, .0]); dn = length_ * np.exp(-(q / .042) ** 2) * np.clip((-z - .12) / .05, 0, 1)
        d = sk(p + A((0, 0, 1)) * dn[:, None] * .8) - .0085 - .0016 * np.sin(p[:, 0] * 240 + z * 30)
        return smax(smax(d, z - top, .004), p[:, 1] - .022, .006)
    out = [jawf]
    if stache:
        out.append(lambda p: smin(*[polycap(p, arc_([(s * .002, -.113, MZ + .0155), (s * .018, -.109, MZ + .0135), (s * .036, -.097, MZ - .004), (s * .040, -.092, MZ - .020)], 7), [.0072, .0088, .0085, .0075, .0062, .0045, .0015], .002) for s in (-1, 1)], .002))
    return out


# ------------------------------------------------------------------------------------------- clothes: two flat colours and clean seams
def wear(c, trim="#f4efe4", stripe=True, yoke=None, hem=.885, zip_=False, key=""):
    """reads the resting body: band at hem and cuff, a stripe down the sleeve, another colour over the shoulders"""
    k = ("wear", str(c), str(trim), stripe, str(yoke), hem, zip_, key)
    if k in MATS:
        return MATS[k]
    g = N("wear"); s = g.n("ShaderNodeSeparateXYZ", Vector=g.vattr("rest")); x, y, z = s.outputs; ax = g.math("ABSOLUTE", x); gt = lambda a, b: g.math("GREATER_THAN", a, b); lt = lambda a, b: g.math("LESS_THAN", a, b); mul = lambda a, b: g.math("MULTIPLY", a, b)
    col = c
    t = g.math("SUBTRACT", mul(g.math("SUBTRACT", ax, .146), .469), mul(g.math("SUBTRACT", z, 1.338), .883))  # along the sleeve
    sd = g.math("ADD", mul(g.math("SUBTRACT", ax, .146), .883), mul(g.math("SUBTRACT", z, 1.338), .469))  # across it
    arm = gt(ax, .205)
    if yoke:
        col = g.mix(mul(gt(g.math("ADD", z, mul(ax, .25)), 1.345), g.math("SUBTRACT", 1.0, mul(arm, 0.0))), col, yoke)
    if stripe:
        col = g.mix(mul(mul(arm, gt(sd, .012)), lt(g.math("ABSOLUTE", g.math("SUBTRACT", y, .020)), .0125)), col, trim)
    if zip_:
        col = g.mix(mul(lt(ax, .0065), lt(y, 0.0)), col, trim)
    col = g.mix(mul(arm, gt(t, .440)), col, trim if stripe else c)
    g.pbr(Base_Color=col, Roughness=.8, Specular_IOR_Level=.15); MATS[k] = g.m; return g.m
