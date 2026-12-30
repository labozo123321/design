"""The Foreman and what he builds: iron workers with a slit of red light for a face. They come apart, bolt by bolt."""
from beasts import *

SHD, HIPJ = A((.205, .0, 1.315)), A((.105, 0, .88))
L1, L2, T1, T2 = .285, .270, .405, .400


def iron(c="#4b4a4a", rust=.5):
    k = ("iron", c, rust)
    if k in MATS:
        return MATS[k]
    g = N("iron"); q = A(srgb(c)); n = g.noise(7, 6, rough=.68)
    r = g.math("MULTIPLY", g.math("SUBTRACT", n, .62 - .20 * rust), 7.0, clamp=True)
    col = g.mix(r, g.ramp(g.noise(30, 3), [(.3, tuple(q * .8)), (.7, tuple(np.minimum(1, q * 1.25)))]), g.ramp(g.noise(40, 4), [(.3, "#4a1c0c"), (.7, "#9a4418")]))
    g.pbr(Base_Color=col, Metallic=g.math("SUBTRACT", .75, g.math("MULTIPLY", r, .7)), Roughness=g.math("ADD", .36, g.math("MULTIPLY", r, .42)), Normal=g.bump(g.math("ADD", n, g.math("MULTIPLY", g.noise(80, 3), .4)), .4, .006))
    MATS[k] = g.m
    return g.m


def fire_mat(s=5.0):
    def f():
        g = N("firebox"); n = g.noise(5, 4)
        g.emit(g.ramp(n, [(.30, "#ff3a04"), (.50, "#ff8a14"), (.72, "#ffd870")]), s)
        return g.m
    return kit.cached(("firebox", s), f)


def rivets(P, pts, m, r=.011):
    for a, n in pts:
        a, n = Vector(a), Vector(n).normalized(); P.append(cyl(a, a + n * .010, r, m, 8))


def ring(n, r, z, out=1.0):
    return [((r * math.cos(k * 2 * PI / n), r * math.sin(k * 2 * PI / n) * out, z), (math.cos(k * 2 * PI / n), math.sin(k * 2 * PI / n), 0)) for k in range(n)]


def build(c="#54524f", lamp="#ff2410", rust=.5, small=True):
    """every part modelled round its own joint. chest at the hips' height, limbs hanging down -z"""
    m, d, b = iron(c, rust), iron("#2a2a2c", rust * .6), pbr("#0c0b0b", .6)
    out = {}
    P = [lathe([(.0, 0), (.135, 0), (.175, .05), (.205, .20), (.205, .36), (.165, .44), (.09, .47), (0, .47)], m, seg=30), lathe([(.207, .185), (.216, .19), (.216, .215), (.207, .22)], d, seg=30), lathe([(.19, .375), (.202, .38), (.197, .40), (.18, .405)], d, seg=30)]
    P.append(cube((0, -.176, .105 + .02), (.19, .06, .115), d, .012))  # the firebox door and its bars
    P.append(cube((0, -.190, .125), (.158, .045, .085), fire_mat(1.7), .004))
    for k in range(5):
        P.append(cube((-.064 + k * .032, -.213, .125), (.009, .012, .095), d, .003))
    rivets(P, ring(14, .212, .285), d); P += [cyl((-.09, .16, .20), (-.09, .20, .56), .034, d, 16), cyl((.09, .16, .20), (.09, .20, .50), .034, d, 16), cyl((-.09, .20, .56), (-.09, .20, .565), .027, b, 16)]
    out["chest"] = P
    out["hips"] = [lathe([(0, -.09), (.10, -.09), (.145, -.02), (.135, .05), (0, .05)], d, seg=24), cyl((-.14, 0, -.035), (.14, 0, -.035), .045, m, 18)]
    H = [lathe([(.0, -.10), (.105, -.10), (.128, -.06), (.132, .06), (.112, .135), (.06, .175), (0, .185)], m, seg=30), lathe([(.133, .035), (.146, .040), (.146, .058), (.133, .064)], d, seg=30), cyl((0, 0, -.16), (0, 0, -.09), .055, d, 18)]
    rivets(H, ring(12, .128, .090), d, .009); H.append(cyl((0, .0, .18), (0, 0, .205), .03, d, 14))
    out["head"] = H
    out["mask"] = [lathe([(.133, -.080), (.144, -.075), (.147, .032), (.134, .036)], m, seg=30)]  # cut to a front plate below
    out["slit"] = [cube((0, -.1445, -.012), (.150, .012, .024), glow(lamp, 2.6), .004)]
    out["ua"] = [ell_(.062, m), cyl((0, 0, -.02), (0, 0, -L1 + .02), .038, d, 16), cyl((0, 0, -.09), (0, 0, -.20), .050, m, 18)]
    out["fa"] = [ell_(.046, d), lathe([(.034, -.02), (.046, -.05), (.060, -.20), (.056, -.235), (0, -.235)], m, seg=20), cyl((.0, .05, -.02), (0, .058, -.20), .012, d, 10)]
    F_ = [cyl((0, 0, 0), (0, 0, -.045), .036, d, 16)]
    for x, y in ((-.022, -.030), (.022, -.030), (0, .034)):
        F_ += [cyl((x, y, -.03), (x * 1.5, y * 1.5, -.085), .013, m, 10), cyl((x * 1.5, y * 1.5, -.085), (x * .9, y * .9, -.135), .012, m, 10, r2=.006)]
    out["hand"] = F_
    out["th"] = [ell_(.072, d), lathe([(.05, -.03), (.064, -.06), (.070, -.16), (.052, -.32), (.04, -T1 + .02)], m, seg=20)]
    out["sh"] = [ell_(.056, d), lathe([(.040, -.02), (.058, -.07), (.070, -.24), (.060, -.36), (.045, -.38)], m, seg=20), cyl((0, .068, -.05), (0, .075, -.30), .014, d, 10)]
    out["foot"] = [cube((0, -.055, -.045), (.135, .27, .075), m, .022), cube((0, -.150, -.060), (.145, .09, .050), d, .012), cyl((-.05, 0, 0), (.05, 0, 0), .040, d, 14)]
    R_ = {}
    for k, v in out.items():
        o = join(v, "bot_" + k)
        o.location = (0, 0, 0); R_[k] = o
    # the face plate is only the front of its ring
    me = R_["mask"].data
    import bmesh
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.y > -.045], context="VERTS")
    bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.006); bm.to_mesh(me); bm.free()
    return R_


def ell_(r, m):
    return lathe([(r * math.sin(a), -r * math.cos(a)) for a in np.linspace(.02, PI - .02, 12)], m, seg=18)


SIDES = (("R", -1), ("L", 1))


class Bot:
    """same words as a person: at, face, bend, headr, handR ('c', x, y, z), footR (x, y, z), base"""
    base, made = {}, 0

    def __init__(self, c="#54524f", lamp="#ff2410", rust=.5, s=1.10, face_=True, rag=None):
        k = (c, lamp, rust)
        try:
            Bot.base[k]["chest"].name
        except Exception:
            Bot.base = {q: v for q, v in Bot.base.items() if q[0] == "never"}; Bot.base[k] = build(c, lamp, rust)
            for o in Bot.base[k].values():
                o.location = (0, 0, -90)
        b = Bot.base[k]; self.s = s; Bot.made += 1; self.n = Bot.made; self.tumble = False; self.beat = 1.0; self.face = None
        self.P = {}
        for q in ("hips", "chest", "head"):
            self.P[q] = dup(b[q])
        if face_:
            self.P["mask"], self.P["slit"] = dup(b["mask"]), dup(b["slit"])
        for q in ("ua", "fa", "hand", "th", "sh", "foot"):
            for n, _ in SIDES:
                self.P[q + n] = dup(b[q])
        if rag:
            v, t, _ = mesh("rag2", lambda p: smin(np.hypot(np.hypot(p[:, 0], p[:, 1]) - .108, p[:, 2]) - .024 - .004 * np.sin(np.arctan2(p[:, 0], p[:, 1]) * 11), np.minimum(polycap(p, [(.045, -.118, .004), (.075, -.200, -.075), (.092, -.250, -.200)], [.022, .018, .026], .02), polycap(p, [(.045, -.118, .004), (.030, -.205, -.075), (.022, -.250, -.150)], [.022, .016, .022], .02)), .012), (-.15, -.29, -.24), (.15, .15, .04), .0045)
            o = meshobj("rag", v, t, linen(rag, dirt=.5)); self.P["rag"] = o
        r = np.random.default_rng(self.n * 7 + 3); self.u = r.normal(size=(20, 6))

    def pose_(self, at, face, hip, hipr, bend, headr, handR, handL, footR, footL, base, poleR, poleL, fpR, fpL, kneeR, kneeL):
        s = self.s
        G = (base if base is not None else T(*at) @ R(0, 0, face)) @ Matrix.Scale(s, 4)
        about = lambda p, m: T(*p) @ m @ T(-p[0], -p[1], -p[2])
        Hh = G @ T(*hip) @ about((0, 0, .90), R(*hipr)); Hc = Hh @ about((0, 0, .98), R(*bend)); self.Hc, self.G = Hc, G
        D = dict(hips=Hh @ T(0, 0, .90), chest=Hc @ T(0, 0, .97))
        Hd = Hc @ T(0, 0, 1.50) @ R(*headr) @ T(0, -.01, .085); D["head"] = Hd; D["mask"] = Hd; D["slit"] = Hd; D["rag"] = Hc @ T(0, 0, 1.445); self.Hd = Hd
        S4 = Matrix.Scale(s, 4)
        for n, sd in SIDES:
            sh = Hc @ Vector(SHD * A((sd, 1, 1))); h = handR if n == "R" else handL
            h = h or ("c", sd * .30, -.05, .80)
            t = Hc @ Vector(h[1:]) if isinstance(h, tuple) and h[0] == "c" else Vector(h)
            pw = Hc.to_3x3() @ Vector((poleR if n == "R" else poleL) or (sd * .5, 1.0, -.2))
            e, w = B.ik(sh, t, L1 * s, L2 * s, pw)
            D["ua" + n] = B.frame_m(sh, e - sh, pw) @ S4; M = B.frame_m(e, w - e, pw); D["fa" + n] = M @ S4
            D["hand" + n] = T(*w) @ M.to_3x3().to_4x4() @ S4
            hj = Hh @ Vector(HIPJ * A((sd, 1, 1))); ft = (footR if n == "R" else footL) or (sd * .115, .012, .085)
            kp = Hh.to_3x3() @ Vector((kneeR if n == "R" else kneeL) or (sd * .1, -1, 0))
            k, an = B.ik(hj, G @ Vector(ft), T1 * s, T2 * s, kp); fw = -Vector(kp)
            D["th" + n] = B.frame_m(hj, k - hj, fw) @ S4; D["sh" + n] = B.frame_m(k, an - k, fw) @ S4
            D["foot" + n] = T(*an) @ G.to_3x3().normalized().to_4x4() @ R((fpR if n == "R" else fpL), 0, sd * .10) @ S4
        return D

    def key(self, f, at=(0, 0, 0), face=0.0, hip=(0, 0, 0), hipr=(0, 0, 0), bend=(0, 0, 0), headr=(0, 0, 0), handR=None, handL=None, footR=None, footL=None, base=None, poleR=None, poleL=None, fpR=0.0, fpL=0.0, kneeR=None, kneeL=None, brk=-1, push=(0, 2.0, 2.4), burst=1.0, floor=0.0, keep=(), off=(), **_):
        """brk: seconds since it was hit (use leap()); then every part flies on its own. keep: parts that stay. off: parts not there"""
        if self.beat and not self.tumble and brk < 0:
            a = groove.accent(self.n, .8 * self.beat); headr = tuple(p + q for p, q in zip(headr, a["headr"])); bend = tuple(p + q for p, q in zip(bend, a["bend"])); hip = (hip[0], hip[1], hip[2] + a["hip"][2])
        D = self.pose_(at, face, hip, hipr, bend, headr, handR, handL, footR, footL, base, poleR, poleL, fpR, fpL, kneeR, kneeL)
        for i, (k, o) in enumerate(self.P.items()):
            M = D[k]
            if k in off:
                M = T(0, 0, -90)
            elif brk >= 0 and k not in keep:
                u = self.u[i]; a = brk; c = Vector(self.Hc @ Vector((0, 0, 1.1))); d = (M.translation - c)
                d = (d.normalized() if d.length > .05 else Vector((0, 0, 1))) * burst * 1.6 + Vector((u[0], u[1], abs(u[2]) + .4)) * .8 * burst + Vector(push)
                p = M.translation + d * a + Vector((0, 0, -4.4 * a * a)); r_ = .09 * self.s; stop = p.z < floor + r_
                p.z = max(p.z, floor + r_)
                w = Vector((u[3], u[4], u[5] + .01)).normalized(); M = Matrix.Translation(p) @ Matrix.Rotation((5 + 4 * abs(u[2])) * a, 4, w) @ M.to_3x3().to_4x4()
            put(o, M, f); o.keyframe_insert("scale", frame=f)
            if k == "head":
                self.now = M
        if getattr(self, "face", None):
            put(self.face.e, self.now @ T(0, .010, .010) @ Matrix.Scale(self.fs, 4), f); self.face.e.keyframe_insert("scale", frame=f); self.face.pose(f, **_)

    def wear(self, S, helm=True, ears=None):
        """there was somebody in there: a real face, in an open helmet or bare"""
        for k in ("mask", "slit"):
            if k in self.P:
                bpy.data.objects.remove(self.P.pop(k))
        self.face = F.Head(S); self.fs = .90 if helm else 1.22; h = self.P["head"]
        me = h.data.copy(); h.data = me
        import bmesh
        bm = bmesh.new(); bm.from_mesh(me)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if (v.co.y < -.030 and -.105 < v.co.z < .088) or not helm], context="VERTS")
        if helm:
            bmesh.ops.solidify(bm, geom=bm.faces[:], thickness=.007)
        bm.to_mesh(me); bm.free()
        for s in ((-1, 1) if ears else ()):
            v, tr, at = mesh("ear50%.2f" % ears, ear_f(ears, False), (-.06, -.05, -.03), (.06, .05, ears + .01), .0026, ear_paint(ears))
            o = meshobj("ear", v, tr, fur_mat(dict(S, cream=S.get("inner", "#d98a72"))), at); o.parent = self.face.e; o.matrix_basis = T(s * .036, .030, .118) @ R(-.55, s * (.42 if s > 0 else .30), s * .25)
        return self


def rook_spec():
    return bspec("hare", name="rook", skin="#c98f4e", eye=(.0425, -.0770, .0130), eye_r=.0305, iris="#5f9ed0", brow="#3a1c10", brow_w=1.5, brow_h=.014, mark="#4a2c18", cream="#f2e2c6")


def someone(i):
    """who is in the others"""
    if i % 3 == 1:
        return bspec("tort", name=f"in{i}", skin=("#7f8f4a", "#8a7a4a")[i % 2], cream="#cdbf86", mark="#48562a", eye=(.0430, -.0800, .0080), eye_r=.0235, iris="#8a5a24", brow="#5f5a2c", brow_w=1.6, brow_h=.006)
    c = ("#8a6a52", "#a8a29a", "#5e4636", "#d8cdb8")[i % 4]
    return bspec("hare", name=f"in{i}", skin=c, eye=(.0425, -.0770, .0130), eye_r=.0305, iris=("#7a5a2a", "#6a9a5a", "#b0702a")[i % 3], brow="#2a1a10", brow_w=1.3, brow_h=.014)


def bot(rag=None, **k):
    return Bot(rag=rag, **k)


def lost():
    """the one that does not fight: the same iron, and a yellow rag nobody noticed"""
    return Bot(c="#5e5a50", rag="#f2b21c", s=1.12, rust=.75)


# ------------------------------------------------------------------------------------------ the Foreman
class Foreman:
    """three metres of chimney, a furnace where his heart should be, two lamps for eyes, fingers like cranes"""

    def __init__(self, s=1.0):
        m, d, br = iron("#3a3940", .25), iron("#18181b", .15), pbr("#b8863a", .30, 1.0, bump=(40, .12, .003), var=.2)
        E = self.E = {}; self.s = s
        def part(k, P):
            E[k] = join(P, "fm_" + k)
        P = [lathe([(0, 0), (.16, 0), (.20, .08), (.34, .42), (.38, .74), (.30, .90), (.13, .98), (0, .98)], m, seg=40)]
        for z, r in ((.34, .318), (.80, .372)):
            P.append(lathe([(r, z), (r + .016, z + .006), (r + .016, z + .036), (r, z + .042)], br, seg=40)); rivets(P, ring(20, r + .012, z + .021), d, .012)
        P += [cyl((0, -.29, .56), (0, -.385, .575), .215, br, 40), cyl((0, -.36, .57), (0, -.392, .574), .185, fire_mat(1.9), 40)]
        for k in range(6):
            P.append(cube((-.14 + k * .056, -.402, .574), (.016, .022, 2 * math.sqrt(max(.001, .19 ** 2 - (-.14 + k * .056) ** 2))), d, .004, (.10, 0, 0)))
        for sd in (-1, 1):
            P += [cyl((sd * .20, .20, .60), (sd * .26, .34, 1.42), .060, d, 20), cyl((sd * .26, .34, 1.42), (sd * .264, .35, 1.47), .078, br, 20), cyl((sd * .38, 0, .84), (sd * .20, 0, .80), .085, d, 20)]
        for k in range(7):  # an iron coat, hanging in plates
            a = -.2 + PI * (k + .5) / 7 * 1.13
            P.append(cube((.25 * math.cos(a), .02 + .23 * math.sin(a), -.22), (.13, .018, .62), m if k % 2 else d, .006, (0, 0, a - PI / 2)))
        part("chest", P)
        H = [lathe([(0, -.13), (.085, -.13), (.115, -.09), (.122, .10), (.105, .20), (.16, .205), (.165, .225), (.100, .235), (.094, .56), (.112, .565), (.112, .60), (.085, .60), (.080, .40)], m, seg=32), lathe([(.1015, .245), (.108, .25), (.108, .285), (.100, .29)], br, seg=32)]
        for sd in (-1, 1):
            H += [cyl((sd * .050, -.095, .080), (sd * .053, -.150, .080), .043, br, 26)]
        H.append(cube((0, -.112, -.045), (.150, .040, .085), d, .010))
        for k in range(6):
            H.append(cube((-.055 + k * .022, -.136, -.045), (.010, .014, .080), br, .003))
        part("head", H)
        part("glow", [cyl((sd * .053, -.146, .080), (sd * .0535, -.156, .080), .034, glow("#ffe7a8", 3.2), 24) for sd in (-1, 1)] + [cube((0, -.126, -.045), (.132, .020, .062), fire_mat(1.7), .003)])
        for sd, n in ((-1, "R"), (1, "L")):
            part("lid" + n, [cube((0, -.158, .034), (.098, .014, .050), d, .006)])
            part("ua" + n, [ell_(.10, br), cyl((0, 0, -.03), (0, 0, -.62), .046, d, 18), cyl((.0, .07, -.10), (0, .06, -.50), .022, br, 12)])
            part("fa" + n, [ell_(.066, br), lathe([(.045, -.02), (.056, -.08), (.078, -.42), (.088, -.52), (.060, -.56), (0, -.56)], m, seg=22)])
            G = [cyl((0, 0, 0), (0, 0, -.09), .062, d, 20)]
            for i, y in enumerate((-.055, -.018, .020, .056)):
                G += [cyl((0, y, -.07), (.015, y * 1.25, -.20), .016, br, 12), cyl((.015, y * 1.25, -.20), (.070, y * 1.3, -.33), .015, br, 12, r2=.005)]
            G += [cyl((.03, -.06, -.05), (.09, -.10, -.14), .016, br, 12), cyl((.09, -.10, -.14), (.11, -.10, -.24), .015, br, 12, r2=.005)]
            o = join(G, "claw"); 
            if sd > 0:
                o.data.transform(Matrix.Diagonal((-1, 1, 1, 1))); o.data.flip_normals()
            E["hand" + n] = o
            part("th" + n, [ell_(.09, d), lathe([(.055, -.02), (.072, -.20), (.050, -.62), (.04, -.68)], m, seg=20)])
            part("sh" + n, [ell_(.062, br), lathe([(.045, -.02), (.066, -.16), (.052, -.60), (.050, -.66)], d, seg=20)])
            part("foot" + n, [cube((0, -.10, -.05), (.17, .42, .08), m, .02), cube((0, -.27, -.045), (.18, .10, .09), br, .02)])
        self.l = light("POINT", (0, 0, -50), (0, 0, 0), 0, "#ff7a24", .15)

    def key(self, f, at=(0, 0, 0), face=0.0, bend=(0, 0, 0), headr=(0, 0, 0), handR=None, handL=None, hip=(0, 0, 0), eye=(.0, .0), tilt=0.0, fire=1.0, clawR=0.0, clawL=0.0, footR=None, footL=None, **_):
        """eye: how far each lid is down (0..1); tilt: angry (+) or pleased (-)"""
        a = groove.accent(3, .7); s = self.s; J = groove.NOW["J"]
        G = T(*at) @ R(0, 0, face) @ Matrix.Scale(s, 4); Hh = G @ T(hip[0], hip[1], hip[2] + a["hip"][2] * 2)
        Hc = Hh @ T(0, 0, 1.40) @ R(*(p + .6 * q for p, q in zip(bend, a["bend"]))); D = dict(chest=Hc)
        self.Hd = Hd = Hc @ T(0, -.02, 1.02) @ R(*(p + q for p, q in zip(headr, a["headr"]))) @ T(0, 0, .15); self.Hc = Hc
        D["head"] = Hd; D["glow"] = Hd
        for n, sd, e in (("R", -1, eye[0]), ("L", 1, eye[1])):
            D["lid" + n] = Hd @ T(sd * .053, 0, .090 - .048 * e + .026) @ R(0, sd * tilt, 0)
            sh = Hc @ Vector((sd * .42, 0, .84)); h = (handR if n == "R" else handL) or (sd * .62, -.12, -.20); t = Hc @ Vector(h)
            pw = Hc.to_3x3() @ Vector((sd * .8, .9, -.1)); e_, w = B.ik(sh, t, .62 * s, .56 * s, pw); S4 = Matrix.Scale(s, 4)
            D["ua" + n] = B.frame_m(sh, e_ - sh, pw) @ S4; M = B.frame_m(e_, w - e_, pw); D["fa" + n] = M @ S4
            D["hand" + n] = T(*w) @ M.to_3x3().to_4x4() @ R(clawR if n == "R" else clawL, 0, 0) @ S4
            hj = Hh @ Vector((sd * .13, 0, 1.40)); ft = (footR if n == "R" else footL) or (sd * .20, .0, .09); kp = G.to_3x3() @ Vector((sd * .15, -1, 0))
            k, an = B.ik(hj, G @ Vector(ft), .68 * s, .66 * s, kp)
            D["th" + n] = B.frame_m(hj, k - hj, -kp) @ S4; D["sh" + n] = B.frame_m(k, an - k, -kp) @ S4; D["foot" + n] = T(*an) @ G.to_3x3().normalized().to_4x4() @ R(0, 0, sd * .15) @ S4
        for k, o in self.E.items():
            put(o, D[k], f); o.keyframe_insert("scale", frame=f)
        self.l.location = (Hc @ Vector((0, -.75, .55))); self.l.data.energy = fire * (45 + 60 * J) * s * s
        self.l.keyframe_insert("location", frame=f); self.l.data.keyframe_insert("energy", frame=f)


def foreman():
    return Foreman()
