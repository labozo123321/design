"""Bodies: clothes sculpted on a skeleton, hands in poses, and a rig driven by world-space targets (IK), baked per frame."""
import math
import numpy as np
import bpy
from mathutils import Matrix, Vector, Euler
from sdf import A, box, cap, ell, fbm, length, mesh, noise, polycap, smax, smin, sphere
from bl import MATS, N, cube, link, meshobj, pbr, srgb
import head as H

ARM = math.radians(28)  # rest arms hang out by this much
J = dict(hips=(0, 0, 0.93), chest=(0, 0.012, 1.10), neck=(0, 0.032, 1.415), sh=(0.146, 0.022, 1.338), hip=(0.082, 0.008, 0.90), knee=(0.090, -0.004, 0.49), ank=(0.092, 0.016, 0.085))
UA, FA = 0.265, 0.235
ARM_X = 0.50  # how far out the sleeves reach at rest
AD = A((math.sin(ARM), 0, -math.cos(ARM)))


def joint(n, s=1):
    if n == "el":
        v = A(J["sh"]) + AD * UA
    elif n == "wr":
        v = A(J["sh"]) + AD * (UA + FA)
    else:
        v = A(J[n], float)
    return v * A((s, 1, 1))


def prof(p, zs, rx, ry, cy=0.0):
    a = np.interp(p[:, 2], zs, rx)
    b = np.interp(p[:, 2], zs, ry)
    c = np.interp(p[:, 2], zs, cy) if np.ndim(cy) else cy
    k = np.sqrt((p[:, 0] / a) ** 2 + ((p[:, 1] - c) / b) ** 2)
    return (k - 1) * np.minimum(a, b)


def top_f(C):
    """hoodie / tee / sweater / scrubs. C: fat, sleeve ('long'|'short'), hood, pocket, loose, dress"""
    lo = C.get("loose", 1.0)
    ft = C.get("fat", 1.0)
    long = C.get("sleeve", "long") == "long"
    zb = C.get("hem", 0.885)

    def f(p):
        q = p.copy()
        q[:, 0] = np.abs(q[:, 0])
        d = prof(p, [0.55, zb, zb + 0.05, 1.02, 1.18, 1.30, 1.39, 1.46], A([0.22 if zb < 0.8 else 0.146, 0.146 if zb > 0.8 else 0.215, 0.158, 0.154, 0.158, 0.148, 0.086, 0.060]) * lo * ft,
                 A([0.17 if zb < 0.8 else 0.108, 0.108 if zb > 0.8 else 0.165, 0.122, 0.121, 0.120, 0.104, 0.075, 0.058]) * lo * ft, [0.0, 0.0, 0.0, 0.002, 0.008, 0.016, 0.028, 0.034])
        d = smax(d, zb - p[:, 2], 0.012)
        d = smax(d, p[:, 2] - 1.432, 0.02)
        sh, el, wr = joint("sh"), joint("el"), joint("wr")
        d = smin(d, cap(q, (0.045, 0.032, 1.385), sh, 0.048 * lo, 0.050 * lo), 0.035)
        t = (q - sh) @ AD
        if long:
            s = smin(cap(q, sh, el, 0.054 * lo, 0.049 * lo), cap(q, el, wr - AD * 0.015, 0.050 * lo, 0.043 * lo), 0.015)
            # bunching above the cuff and in the elbow
            # (round folds with narrow valleys, never the other way about: sharp ridges read as torn cloth)
            ph = (t - UA) * 62 + 15 * q[:, 1] + 2.4 * noise(p, 7, 2) + 2.0 * np.sign(p[:, 0])
            ridge = 2 * np.sqrt(np.sin(ph) ** 2 + 0.02) - 1.2
            fold = 0.0040 * lo * ridge * (np.exp(-((t - UA) / 0.055) ** 2) + 0.9 * np.exp(-((t - 0.415) / 0.040) ** 2) + 0.25) * np.clip((0.462 - t) / 0.03, 0, 1)
            s = s - fold
            s = smax(s, t - 0.468, 0.006)
            s = np.minimum(s, smax(cap(q, wr - AD * 0.05, wr + AD * 0.012, 0.032, 0.0305), t - 0.508, 0.004))
        else:
            s = cap(q, sh, sh + AD * 0.17, 0.060 * lo, 0.062 * lo)
            s = smax(s, t - 0.165, 0.006)
        d = smin(d, s, 0.030)
        # cloth: broad folds, drag lines under the arms, a belly crease
        z = p[:, 2]
        w = 0.0055 * lo * fbm(p * A((1, 1, 0.45)), 13, 3, C.get("seed", 1))
        w += 0.0040 * np.sin(z * 95 + 5 * noise(p, 7, 5)) * np.exp(-((z - zb - 0.10) / 0.06) ** 2)
        w += 0.0035 * np.sin((z + 0.6 * q[:, 0]) * 80 + 4 * noise(p, 8, 7)) * np.exp(-((z - 1.24) / 0.06) ** 2 - ((q[:, 0] - 0.13) / 0.05) ** 2)
        d = d - w
        if zb > 0.8 and C.get("rib", True):
            band = smax(prof(p, [0, 2], A([0.146, 0.146]) * lo * ft, A([0.106, 0.106]) * lo * ft), np.abs(z - zb - 0.022) - 0.024, 0.006)
            d = np.minimum(d, band)
        if C.get("pocket"):
            pk = d - 0.0065
            trap = np.maximum(q[:, 0] - np.interp(z, [0.955, 1.03, 1.10], [0.118, 0.112, 0.070]), np.abs(z - 1.028) - 0.073)
            d = smin(d, smax(smax(pk, trap, 0.006), p[:, 1] + 0.02, 0.006), 0.002)
        if C.get("hood") == "down":
            hd = polycap(q, [(0.0, -0.066, 1.355), (0.052, -0.050, 1.385), (0.092, 0.010, 1.420), (0.088, 0.085, 1.425), (0.0, 0.128, 1.395)], [0.016, 0.021, 0.027, 0.034, 0.046], 0.02)
            hd = smin(hd, ell(p, (0, 0.128, 1.33), (0.085, 0.030, 0.085)), 0.035)
            hd = hd - 0.005 * fbm(p, 22, 2, 9)
            d = smin(d, hd, 0.012)
        elif C.get("collar"):
            d = smin(d, polycap(q, [(0, -0.052, 1.383), (0.045, -0.02, 1.402), (0.058, 0.035, 1.42), (0.0, 0.085, 1.425)], [0.007] * 4, 0.01), 0.006)
        # neck hole
        nk = cap(p, (0, 0.030, 1.36), (0, 0.030, 1.60), 0.053, 0.060)
        d = smax(d, -nk, 0.006)
        if C.get("vneck"):  # open at the throat, with a stitched band
            v = (q[:, 0] - np.clip(p[:, 2] - C["vneck"], 0, 1) * 0.52) * 0.88
            v = np.maximum(v, p[:, 1] - 0.02)
            d = np.minimum(smax(d, -v, 0.004), smax(d - 0.0028, np.abs(v - 0.007) - 0.008, 0.002))
        return d

    return f


def pants_f(C):
    lo = C.get("pl", 1.0)

    def f(p):
        q = p.copy()
        q[:, 0] = np.abs(q[:, 0])
        hp, kn, an = joint("hip"), joint("knee"), joint("ank")
        d = ell(p, (0, 0.006, 0.925), (0.140, 0.108, 0.095))
        leg = smin(cap(q, hp, kn, 0.079 * lo, 0.060 * lo), cap(q, kn, an + A((0, 0, 0.0)), 0.060 * lo, 0.056 * lo), 0.02)
        z = p[:, 2]
        leg -= 0.0050 * np.sin(z * 120 + 4 * noise(p, 9, 3)) * (np.exp(-((z - 0.49) / 0.05) ** 2) + 1.5 * np.exp(-((z - 0.12) / 0.055) ** 2))
        d = smin(d, leg, 0.022) - 0.004 * fbm(p * A((1, 1, 0.5)), 14, 2, 4)
        return smax(smax(d, 0.045 - z, 0.006), z - 0.985, 0.01)

    return f


def arms_f(p):
    q = p.copy()
    q[:, 0] = np.abs(q[:, 0])
    return smin(cap(q, joint("sh"), joint("el"), 0.040, 0.034), cap(q, joint("el"), joint("wr"), 0.035, 0.025), 0.01)


def shoe_f(p):
    """right or left alike, ankle at origin, toe toward -y, ground at z=-0.085"""
    up = smin(ell(p, (0, 0.012, -0.030), (0.040, 0.062, 0.052)), ell(p, (0, -0.110, -0.052), (0.046, 0.078, 0.034)), 0.045)
    up = smin(up, cap(p, (0, 0.012, -0.03), (0, 0.016, 0.035), 0.044, 0.047), 0.02)
    up = smax(up, p[:, 2] - 0.035, 0.008)
    up = smax(up, -(p[:, 2] + 0.076), 0.004)
    lace = np.minimum.reduce([cap(p, (-0.024, -0.042 - k * 0.020, -0.004 - k * 0.0085), (0.024, -0.042 - k * 0.020, -0.004 - k * 0.0085), 0.0035) for k in range(4)])
    return smin(up, lace, 0.002)


def sole_f(p):
    o = smin(ell(p * A((1, 1, 0)), (0, 0.022, 0), (0.046, 0.060, 1)), ell(p * A((1, 1, 0)), (0, -0.108, 0), (0.051, 0.086, 1)), 0.05)
    return smax(o, np.abs(p[:, 2] + 0.073) - 0.0125, 0.005)


HANDS = {
    # per finger (index..pinky) curl of the 3 joints, spread; thumb (out, down, curl)
    "relax": ([(0.25, 0.35, 0.25), (0.32, 0.42, 0.3), (0.40, 0.5, 0.35), (0.48, 0.55, 0.4)], (0.55, 0.45, 0.25)),
    "hold": ([(0.55, 0.75, 0.45), (0.60, 0.80, 0.5), (0.65, 0.80, 0.5), (0.70, 0.85, 0.5)], (0.95, 0.75, 0.45)),
    "fist": ([(1.35, 1.6, 0.9)] * 4, (0.9, 1.0, 0.9)),
    "pinch": ([(0.80, 0.85, 0.35), (0.95, 1.0, 0.5), (1.15, 1.3, 0.7), (1.25, 1.4, 0.8)], (1.0, 0.85, 0.35)),
    "offer": ([(0.10, 0.14, 0.10), (0.08, 0.14, 0.10), (0.10, 0.14, 0.12), (0.14, 0.18, 0.14)], (0.55, 0.45, 0.75)),
    "flat": ([(0.05, 0.08, 0.05), (0.03, 0.08, 0.05), (0.05, 0.08, 0.05), (0.10, 0.10, 0.08)], (0.45, 0.35, 0.1)),
    "point": ([(0.05, 0.08, 0.05), (1.3, 1.5, 0.9), (1.35, 1.6, 0.9), (1.35, 1.6, 0.9)], (0.9, 1.0, 0.8)),
}


def hand_f(pose):
    """his right hand: wrist at the origin, fingers down -z, thumb forward (-y), palm toward +x"""
    F, T = HANDS[pose]

    def f(p):
        d = box(p, (0.001, 0.000, -0.046), (0.0125, 0.0345, 0.040), 0.012)
        wr = ((-0.014, 0.002, 0.010), 0.019) if pose == "offer" else ((0, 0.002, 0.03), 0.0225)  # bent back: a short wrist stays inside the cuff
        d = smin(d, cap(p, wr[0], (0, 0.001, -0.02), wr[1], 0.024), 0.018)
        d = smin(d, ell(p, (0.008, -0.026, -0.034), (0.014, 0.014, 0.026)), 0.010)
        for i, (c, L, r) in enumerate(zip(F, (0.066, 0.073, 0.069, 0.054), (0.0092, 0.0096, 0.0092, 0.0082))):
            y = -0.0265 + i * 0.0178
            a = 0.0
            q = A((0.0, y, -0.080 + 0.004 * (i == 3) + 0.002 * (i == 0)))
            sp = (i - 1.4) * 0.05 * (1.2 - min(1, c[0]))
            pts = [q]
            for j, l in enumerate((0.46, 0.30, 0.24)):
                a += c[j]
                q = q + A((math.sin(a), sp * math.cos(a), -math.cos(a))) * L * l
                pts.append(q)
            fg = polycap(p, pts, [r * 1.05, r * 0.98, r * 0.94, r * 0.86], 0.007)
            d = smin(d, fg, 0.006)
        o, dn, c = T
        q = A((0.004, -0.028, -0.022))
        dirv = A((0.55 * o, -math.sin(0.9), -math.cos(0.9)))
        pts = [q]
        for j, l in enumerate((0.030, 0.026, 0.021)):
            v = dirv + j * c * A((0.55, 0.45, -0.35))
            q = q + v / np.linalg.norm(v) * l
            pts.append(q)
        d = smin(d, polycap(p, pts, [0.0125, 0.0108, 0.0100, 0.0088], 0.007), 0.008)
        return d

    return f


def cloth(color, scale=900, rough=0.92, sheen=0.35, var=0.10, bump=0.35, key=""):
    k = ("cloth", str(color), scale, key)
    if k in MATS:
        return MATS[k]
    g = N("cloth")
    c = A(srgb(color))
    nz = g.noise(5, 5)
    col = g.ramp(nz, [(0.3, tuple(c * (1 - var))), (0.72, tuple(np.minimum(1, c * (1 + var))))])
    fine = g.noise(scale, 1)
    col = g.mix(g.math("MULTIPLY", fine, 0.22), col, tuple(np.minimum(1, c * 1.7 + 0.02)))
    g.pbr(Base_Color=col, Roughness=rough, Sheen_Weight=sheen, Sheen_Roughness=0.5, Normal=g.bump(fine, bump, 0.0012), Specular_IOR_Level=0.2)
    MATS[k] = g.m
    return g.m


def garment(color, denim=False, var=0.10):
    """sewn cloth: a knit that sticks to the body (rest-pose coordinates), ribbed cuffs and hem, seams, wear"""
    k = ("garment", str(color), denim)
    if k in MATS:
        return MATS[k]
    g = N("garment")
    c = A(srgb(color))
    rest = g.vattr("rest")
    big, mid = g.noise(5, 4, vec=rest), g.noise(38, 5, vec=rest, rough=0.62)
    knit = g.noise(1.0, 2, vec=g.mapv(rest, (1500, 1500, 420) if not denim else (1700, 1700, 700)))
    pill = g.noise(260, 3, vec=rest, rough=0.7)
    col = g.ramp(big, [(0.3, tuple(c * (1 - var))), (0.72, tuple(np.minimum(1, c * (1 + var))))])
    col = g.mix(g.math("MULTIPLY", g.math("SUBTRACT", pill, 0.42, clamp=True), 1.5), col, tuple(np.minimum(1, c * 1.45 + 0.012)))
    col = g.mix(g.math("MULTIPLY", g.math("SUBTRACT", knit, 0.40, clamp=True), 1.0), col, tuple(c * 0.55))
    rib = g.math("SINE", g.math("MULTIPLY", g.attr("ribu"), 2 * math.pi / 0.0062))
    ribm = g.attr("ribm")
    col = g.mix(g.math("MULTIPLY", ribm, g.math("MULTIPLY", g.math("SUBTRACT", 0.0, rib), 0.55, clamp=True)), col, tuple(c * 0.45))
    st = g.attr("seam")
    line = g.math("MULTIPLY", g.math("SUBTRACT", 0.0022, g.math("ABSOLUTE", st)), 460.0, clamp=True)
    col = g.mix(g.math("MULTIPLY", line, 0.6), col, tuple(c * 0.5))
    h = g.math("ADD", g.math("MULTIPLY", mid, 0.9), g.math("ADD", g.math("MULTIPLY", knit, 0.22), g.math("MULTIPLY", pill, 0.30)))
    h = g.math("ADD", h, g.math("MULTIPLY", g.math("MULTIPLY", rib, ribm), 0.45))
    h = g.math("SUBTRACT", h, g.math("MULTIPLY", line, 0.9))
    g.pbr(Base_Color=col, Roughness=0.93, Sheen_Weight=(0.45 if not denim else 0.15) * min(1, 0.12 + float(c.max()) * 6), Sheen_Roughness=0.42, Specular_IOR_Level=0.15, Normal=g.bump(h, 0.75, 0.0032))
    MATS[k] = g.m
    return g.m


def sewn(v, C, kind):
    """vertex attributes for garment()"""
    x, y, z = v.T
    q = np.abs(v) * A((1, 0, 0)) + v * A((0, 1, 1))
    n = len(v)
    ribm, ribu, seam = np.zeros(n), np.zeros(n), np.full(n, 0.05)
    if kind == "top":
        zb = C.get("hem", 0.885)
        t = (q - joint("sh")) @ AD
        side = q - joint("sh") - t[:, None] * AD
        arm = (q[:, 0] > 0.175) | (t > 0.10) & (length(side) < 0.075)
        if zb > 0.8 and C.get("rib", True):
            ribm = np.clip((zb + 0.047 - z) / 0.004, 0, 1) * ~arm
        ribu = np.arctan2(x, -y) * 0.15
        if C.get("sleeve", "long") == "long":
            cu = np.clip((t - 0.460) / 0.004, 0, 1) * (q[:, 0] > 0.25)
            pr = side @ A((math.cos(ARM), 0, math.sin(ARM)))
            ribu = np.where(cu > 0, np.arctan2(pr, -y) * 0.034, ribu)
            ribm = np.maximum(ribm, cu)
        seam = np.where((z > 1.18) & (q[:, 0] > 0.11), t - 0.012, 0.05)
        if C.get("sleeve") == "short":
            seam = np.where(arm & (t > 0.10), t - 0.150, seam)
    elif kind == "pants":
        seam = np.where(z < 0.12, z - 0.075, np.where(z < 0.84, y - 0.004 + 0 * z, 0.05))
    return dict(rest=v, ribm=ribm, ribu=ribu, seam=np.clip(seam, -0.05, 0.05))


# ------------------------------------------------------------------------------------------------ rig
def frame_m(o, d, pole):
    """matrix at o with -z along d and y toward the pole"""
    z = -Vector(d).normalized()
    y = Vector(pole) - z * Vector(pole).dot(z)
    if y.length < 1e-5:
        y = Vector((0, 1, 0.01)) - z * Vector((0, 1, 0.01)).dot(z)
    y.normalize()
    x = y.cross(z)
    m = Matrix((x, y, z)).transposed().to_4x4()
    m.translation = Vector(o)
    return m


def ik(a, t, l1, l2, pole):
    a, t, pole = Vector(a), Vector(t), Vector(pole)
    d = t - a
    L = min(d.length, (l1 + l2) * 0.9995)
    L = max(L, abs(l1 - l2) + 0.01)
    u = d.normalized()
    c = (l1 * l1 + L * L - l2 * l2) / (2 * l1 * L)
    c = max(-1, min(1, c))
    pp = pole - u * pole.dot(u)
    if pp.length < 1e-5:
        pp = Vector((0, 1, 0))
    pp.normalize()
    e = a + u * (l1 * c) + pp * (l1 * math.sqrt(1 - c * c))
    return e, a + u * L


BONES = ["hips", "chest", "neck", "uaR", "faR", "uaL", "faL", "thR", "shR", "thL", "shL"]


def segs():
    o = {"hips": (A((0, 0, 0.86)), A((0, 0, 1.02)), 0.12), "chest": (A((0, 0.01, 1.12)), A((0, 0.03, 1.36)), 0.115), "neck": (A((0, 0.032, 1.43)), A((0, 0.03, 1.56)), 0.05)}
    for s, n in ((-1, "R"), (1, "L")):
        o["ua" + n] = (joint("sh", s) + AD * A((s, 1, 1)) * 0.03, joint("el", s), 0.045)
        o["fa" + n] = (joint("el", s), joint("wr", s), 0.040)
        o["th" + n] = (joint("hip", s) + A((0, 0, -0.03)), joint("knee", s), 0.065)
        o["sh" + n] = (joint("knee", s), joint("ank", s), 0.055)
    return o


def weights(v, use, short=0.0):
    sg = segs()
    D = np.stack([cap(v, sg[b][0], sg[b][1], sg[b][2]) for b in use], -1)
    if short:  # a loose tee: only the sleeve goes with the arm, never the side of the body
        q = v * A((0, 1, 1)) + np.abs(v) * A((1, 0, 0)) - joint("sh")
        t = q @ AD
        side = length(q - t[:, None] * AD)
        pen = np.clip((side - 0.064 * short) / 0.030, 0, 1) * np.clip((t + 0.01) / 0.05, 0, 1)
        for i, b in enumerate(use):
            if b[:2] in ("ua", "fa"):
                D[:, i] += 0.25 * pen + (1.0 if b[:2] == "fa" else 0)
    D = D - D.min(1)[:, None]
    W = np.exp(-D / 0.022)
    W[W < 0.03] = 0
    return W / W.sum(1)[:, None]


SIDE = {"R": -1, "L": 1}


def hash_(s):
    return sum((i + 3) * ord(c) for i, c in enumerate(s))


class Char:
    """S: head spec; C: clothes dict(top=color, pants=color, shoe=color, ...); s: body scale; hs: head scale"""

    def __init__(self, S, C, hair=None, hair_color="#2b1b12", s=1.0, hs=1.0, hands=("relax", "relax"), h=0.0065, hh=0.0019, legs=True, hood_up=False):
        self.s, self.hs, self.C, self.S = s, hs, C, S
        self.tuck = False
        self.name = S["name"]
        self.root = link(bpy.data.objects.new(self.name, None))
        self.head = H.Head(S, hair, hair_color, hh)
        skin = H.skin_mat(dict(S, acne=0), face=False)
        # armature: flat bones, each driven by its own world matrix
        ad = bpy.data.armatures.new(self.name)
        self.arm = link(bpy.data.objects.new(self.name + "_rig", ad))
        bpy.context.view_layer.objects.active = self.arm
        bpy.ops.object.mode_set(mode="EDIT")
        for b in BONES:
            e = ad.edit_bones.new(b)
            e.head, e.tail = (0, 0, 0), (0, 0.1, 0)
        bpy.ops.object.mode_set(mode="OBJECT")
        self.B = {b: ad.bones[b].matrix_local.copy() for b in BONES}
        for b in BONES:
            self.arm.pose.bones[b].rotation_mode = "QUATERNION"

        def skinned(key, f, lo, hi, hh_, mat, use, kind=None):
            v, t, _ = mesh(key, f, lo, hi, hh_, relax=4)
            o = meshobj(self.name + "_" + key[:6], v, t, mat, sewn(v, C, kind) if kind else None)
            W = weights(v, use, C.get("loose", 1.0) if kind == "top" and C.get("sleeve") == "short" else 0)
            for i, b in enumerate(use):
                g = o.vertex_groups.new(name=b)
                w = W[:, i]
                idx = np.nonzero(w)[0]
                # quantise so vertices can be added in batches
                qw = np.round(w[idx] * 40).astype(int)
                for k in np.unique(qw):
                    if k:
                        g.add(idx[qw == k].tolist(), k / 40, "REPLACE")
            m = o.modifiers.new("a", "ARMATURE")
            m.object = self.arm
            o.parent = self.arm
            return o

        tk = {k: v for k, v in C.items() if k in ("loose", "fat", "sleeve", "hem", "hood", "pocket", "collar", "vneck", "rib", "seed")}
        up = ["hips", "chest", "uaR", "faR", "uaL", "faL"]
        self.top = skinned("top7" + repr(sorted(tk.items())), top_f(C), (-ARM_X, C.get("ylo", -0.20), min(0.83, C.get("hem", 0.885) - 0.03)), (ARM_X, C.get("yhi", 0.22), 1.50), h, C.get("mat") or garment(C["top"]), up + (["thR", "thL"] if C.get("hem", 0.885) < 0.8 else []), "top")
        if C.get("sleeve") == "short":
            self.armskin = skinned("arms3", arms_f, (-0.48, -0.06, 0.80), (0.48, 0.10, 1.42), h, skin, up[2:])
        self.shoes = []
        if legs:
            self.pants = skinned("pants3" + str(C.get("pl", 1)), pants_f(C), (-0.20, -0.16, 0.03), (0.20, 0.16, 1.02), h, C.get("pmat") or garment(C["pants"], True, 0.16), ["hips", "thR", "shR", "thL", "shL"], "pants")
            for n in "RL":
                e = link(bpy.data.objects.new("foot" + n, None))
                v, t, _ = mesh("shoe2", shoe_f, (-0.06, -0.21, -0.10), (0.06, 0.09, 0.05), 0.0035)
                v2, t2, _ = mesh("sole2", sole_f, (-0.07, -0.21, -0.10), (0.07, 0.10, -0.04), 0.0035)
                for vv, tt, mt in ((v, t, cloth(C.get("shoe", "#d8d4cc"), 700)), (v2, t2, pbr(C.get("sole", "#e8e4da"), 0.6))):
                    o = meshobj("shoe", vv, tt, mt)
                    o.parent = e
                self.shoes.append(e)
        self.hands = []
        for n, ps in zip("RL", hands):
            e = link(bpy.data.objects.new("hand" + n, None))
            if ps:
                v, t, _ = mesh("hand5" + ps, hand_f(ps), (-0.03, -0.09, -0.17), (0.09, 0.055, 0.05), 0.0023)
                if n == "L":
                    v = v * A((-1, 1, 1))
                    t = t[:, ::-1]
                o = meshobj("hand", v, t, skin)
                o.parent = e
            self.hands.append(e)
        if C.get("hood") == "down" or hood_up:
            self.strings(C.get("string", "#cfcabd"))
        if hood_up:
            self.hood(C)
        self.hw = dict(R=Matrix(), L=Matrix())
        self.key(None)

    def strings(self, color):
        for s in (-1, 1):
            pts = [(s * 0.030, -0.088, 1.372), (s * 0.036, -0.112, 1.345), (s * 0.040, -0.122, 1.28), (s * 0.038, -0.126, 1.20 + 0.03 * (s > 0))]
            cu = bpy.data.curves.new("string", "CURVE")
            cu.dimensions, cu.bevel_depth, cu.bevel_resolution = "3D", 0.0030, 2
            sp = cu.splines.new("BEZIER")
            sp.bezier_points.add(len(pts) - 1)
            for b, q in zip(sp.bezier_points, pts):
                b.co = q
                b.handle_left_type = b.handle_right_type = "AUTO"
            cu.materials.append(cloth(color, 1500))
            o = link(bpy.data.objects.new("string", cu))
            o.parent, o.parent_type, o.parent_bone = self.arm, "BONE", "chest"
            o.matrix_parent_inverse = (self.arm.matrix_world @ self.B["chest"] @ Matrix.Translation((0, 0.1, 0))).inverted()

    def hood(self, C):
        def f(p):
            o = ell(p, (0, 0.034, 0.035), (0.142, 0.156, 0.152))
            o = smin(o, ell(p, (0, 0.060, -0.10), (0.125, 0.120, 0.085)), 0.05)
            o = o - 0.0032 * fbm(p, 16, 3, 5)
            i = ell(p, (0, 0.024, 0.030), (0.125, 0.143, 0.135))
            i = smin(i, ell(p, (0, 0.050, -0.11), (0.110, 0.105, 0.10)), 0.05)
            d = smax(o, -i, 0.006)
            cut = ell(p, (0, -0.150, -0.020), (0.103, 0.120, 0.152))
            return smax(smax(d, -cut, 0.012), -(p[:, 2] + 0.155), 0.01)

        v, t, _ = mesh("hood5", f, (-0.17, -0.17, -0.19), (0.17, 0.22, 0.21), 0.0045, relax=4)
        o = meshobj("hood", v, t, garment(C["top"]), sewn(v, C, "hood"))
        o.parent = self.head.e
        self.hoodo = o
        # tuck the hair in: whatever is behind the opening is pressed inside the lining
        hr = self.head.hair
        if hr is not None:
            P = A(self.head.hairP).reshape(-1, 3).copy()
            out = np.full(len(P), 9.0)
            best = P.copy()
            for c, r in (((0, 0.024, 0.030), (0.125, 0.143, 0.135)), ((0, 0.050, -0.11), (0.110, 0.105, 0.10))):
                q = P - A(c)
                e = length(q / A(r))
                m = e < out
                out[m] = e[m]
                best[m] = (A(c) + q * np.minimum(1, 0.93 / np.maximum(e, 1e-6))[:, None])[m]
            w = np.clip((P[:, 1] + 0.105) / 0.045, 0, 1)
            w = (w * w * (3 - 2 * w))[:, None]
            P = P * (1 - w) + best * w
            at = hr.data.attributes["position"].data
            at.foreach_set("vector", P.astype(np.float32).ravel())

    # ---------------------------------------------------------------------------------------- posing
    def key(self, frame, at=(0, 0, 0), face=0.0, hip=(0, 0, 0), hipr=(0, 0, 0), bend=(0, 0, 0), headr=(0, 0, 0), headt=(0, 0, 0), handR=None, handL=None, poleR=None, poleL=None, rotR=None, rotL=None, footR=None, footL=None,
            fyR=0.0, fyL=0.0, fpR=0.0, fpL=0.0, kneeR=None, kneeL=None, shrug=0.0, base=None, aim=None, aimw=0.7, gaze=None, **fx):
        """angles in radians. at: ground point; face: heading (0 looks down -y). hip: offset; hipr/bend/headr: (pitch fwd, roll to his left, yaw to his left).
        handR/L: wrist target ('c', x, y, z) in chest space of the rest pose, or a world Vector. rotR/L: world matrix 3x3 or euler in chest space.
        footR/L: ankle target in body space (x, y, z) relative to `at`/`face`, or ('w', x, y, z) world."""
        s = self.s
        if frame is not None:  # nobody is ever perfectly still: breath, weight, and eyes that jump
            tt = frame / 24 + 1.7 * (hash_(self.name) % 7)
            br = math.sin(tt * 1.75)
            bend = (bend[0] + 0.009 * br, bend[1] + 0.006 * math.sin(tt * 0.83 + 1), bend[2] + 0.006 * math.sin(tt * 0.61))
            shrug = shrug + 0.05 * br
            headr = (headr[0] - 0.007 * br + 0.010 * math.sin(tt * 1.13 + 2) * math.sin(tt * 0.47), headr[1] + 0.010 * math.sin(tt * 0.91 + 4), headr[2] + 0.012 * math.sin(tt * 0.77 + 5) * math.sin(tt * 0.39 + 1))
            k0 = int(tt / 0.58)
            rj = np.random.default_rng(hash_(self.name) + k0)
            lk = fx.get("look", (0, 0))
            fx["look"] = (lk[0] + rj.normal(0, 0.026), lk[1] + rj.normal(0, 0.014))
        G = (base if base is not None else Matrix.Translation(Vector(at)) @ Matrix.Rotation(face, 4, "Z")) @ Matrix.Scale(s, 4)
        self.G = G

        def R(e):
            return Euler((e[0], e[1], e[2]), "ZXY" if False else "XYZ").to_matrix().to_4x4()

        def about(pt, m):
            return Matrix.Translation(Vector(pt)) @ m @ Matrix.Translation(-Vector(pt))

        Hh = G @ Matrix.Translation(Vector(hip)) @ about(J["hips"], R(hipr))
        Hc = Hh @ about(J["chest"], R(bend))
        D = {"hips": Hh, "chest": Hc}
        self.Hc = Hc
        hr = Vector(headr)
        if aim is not None:
            v = (Hc @ Matrix.Translation(Vector((0, 0, 1.55)))).inverted() @ Vector(aim)
            hr = hr + Vector((-math.atan2(v.z, math.hypot(v.x, v.y)) * aimw, 0, math.atan2(v.x, -v.y) * aimw))
        Hn = Hc @ about(J["neck"], R(hr * 0.35))
        D["neck"] = Hn
        hs = self.hs / 1.0
        pv = Vector((0, 0.030, -0.105))
        He = Hn @ Matrix.Translation(Vector((0, 0.032 - 0.012, 1.400 + 0.052)) + Vector(headt)) @ R(hr * 0.65) @ Matrix.Scale(hs / 1.0, 4) @ Matrix.Translation(-pv)
        self.headM = He
        if self.tuck:  # head thrown back over a bent body: the bottom of the neck stays in the collar and the skin between bends
            def rel(h):
                return about(J["neck"], R(h * 0.35)) @ Matrix.Translation(Vector((0, 0.032 - 0.012, 1.400 + 0.052))) @ R(h * 0.65) @ Matrix.Scale(hs, 4) @ Matrix.Translation(-pv)

            back = Vector((-0.66, 0, 0))
            self.head.neck_key(np.array(rel(back).inverted() @ rel(back * 0)), hr.x / back.x, frame, min(1, 0.95 / hs))
        for n in "RL":
            sd = SIDE[n]
            sh = Vector(joint("sh", sd)) + Vector((0, 0, 0.03 * shrug))
            tgt = handR if n == "R" else handL
            rr = rotR if n == "R" else rotL
            if callable(tgt):
                tgt, rr = tgt(Hc, He)
            if tgt is None:
                tgt = ("c", *(joint("sh", sd) + A((sd * 0.055, -0.045, -0.485))))
            if isinstance(tgt, tuple) and tgt[0] == "c":
                tw = Hc @ Vector(tgt[1:])
            elif isinstance(tgt, tuple) and tgt[0] == "h":  # head space
                tw = He @ Vector(tgt[1:])
            else:
                tw = Vector(tgt)
            pole = (poleR if n == "R" else poleL) or (sd * 0.35, 1.0, -0.25)
            pw = Hc.to_3x3() @ Vector(pole)
            sw = Hc @ sh
            e, w = ik(sw, tw, UA * s, FA * s, pw)
            rest_u = frame_m(joint("sh", sd), AD * A((sd, 1, 1)), (0, 1, 0))
            rest_f = frame_m(joint("el", sd), AD * A((sd, 1, 1)), (0, 1, 0))
            S4 = Matrix.Scale(s, 4)
            Mu = frame_m(sw, e - sw, pw)
            Mf = frame_m(e, w - e, pw)
            D["ua" + n] = Mu @ S4 @ rest_u.inverted()
            D["fa" + n] = Mf @ S4 @ rest_f.inverted()
            hm = Mf.to_3x3().to_4x4()
            if rr is None:
                rr = (0, 0, 0)
            if isinstance(rr, Matrix):
                hm = rr.to_4x4()
            elif rr[0] == "ch":
                hm = Hc.to_3x3().normalized().to_4x4() @ R(rr[1:])
            else:
                hm = hm @ R(rr)
            hm.translation = w
            self.hw[n] = hm @ S4
            ft = footR if n == "R" else footL
            hj = Hh @ Vector(joint("hip", sd))
            if ft is None:
                ft = (sd * 0.098, 0.012, 0.085)
            if ft[0] == "w":
                fw = Vector(ft[1:])
            else:
                fw = G @ Vector(ft)
            kp = (kneeR if n == "R" else kneeL) or (sd * 0.10, -1.0, 0.0)
            kp = Hh.to_3x3() @ Vector(kp)
            th, sn = 0.41, 0.405
            k, an = ik(hj, fw, th * s, sn * s, kp)
            fwdv = -Vector(kp)
            D["th" + n] = frame_m(hj, k - hj, fwdv) @ S4 @ frame_m(joint("hip", sd), joint("knee", sd) - joint("hip", sd), (0, 1, 0)).inverted()
            D["sh" + n] = frame_m(k, an - k, fwdv) @ S4 @ frame_m(joint("knee", sd), joint("ank", sd) - joint("knee", sd), (0, 1, 0)).inverted()
            if self.shoes:
                fy, fp = (fyR, fpR) if n == "R" else (fyL, fpL)
                fm = Matrix.Rotation(face + sd * 0.12 + fy, 4, "Z") @ Matrix.Rotation(fp, 4, "X")
                if getattr(self, "tumble", False) and base is not None:  # off his feet: the shoes turn with the rest of him
                    fm = base.to_3x3().normalized().to_4x4() @ Matrix.Rotation(sd * 0.12 + fy, 4, "Z") @ Matrix.Rotation(fp, 4, "X")
                fm.translation = an
                self._set(self.shoes["RL".index(n)], fm @ S4, frame)
        for b in BONES:
            pb = self.arm.pose.bones[b]
            m = self.B[b].inverted() @ D[b] @ self.B[b]
            loc, q, sc = m.decompose()
            prev = getattr(pb, "rotation_quaternion").copy()
            if prev.dot(q) < 0:
                q.negate()
            pb.location, pb.rotation_quaternion, pb.scale = loc, q, sc
            if frame is not None:
                pb.keyframe_insert("location", frame=frame)
                pb.keyframe_insert("rotation_quaternion", frame=frame)
                if frame <= 1:
                    pb.keyframe_insert("scale", frame=frame)
        self._set(self.head.e, He, frame)
        self.hair_lag(He, frame)
        for n, o in zip("RL", self.hands):
            self._set(o, self.hw[n], frame)
        if gaze is not None:
            v = He.inverted() @ Vector(gaze)
            lk = fx.get("look", (0, 0))
            fx["look"] = (max(-0.6, min(0.6, math.atan2(v.x, -v.y))) + lk[0], max(-0.5, min(0.42, math.atan2(v.z, math.hypot(v.x, v.y)))) + lk[1])
        self.head.pose(frame, **fx)

    def hair_lag(self, He, frame):
        """hair trails the head on a loose spring: it swings a little late and settles after a stop"""
        o = self.head.hair
        if o is None or frame is None or getattr(self, "hoodo", None):
            return
        tip = He @ Vector((0, -0.02, -0.12))
        st = getattr(self, "_lag", None)
        if st is None or frame <= st[0] or frame - st[0] > 1:
            self._lag = [frame, tip.copy(), Vector((0, 0, 0))]
            o.rotation_euler = (0, 0, 0)
        else:
            _, p, v = st
            for _ in range(4):
                h = 1 / 96
                v = v + ((tip - p) * 170 - v * 15) * h
                p = p + v * h
            d = He.to_3x3().inverted() @ (p - tip)
            lim = lambda a: 0.075 * math.tanh(a / 0.075)
            o.rotation_euler = (lim(-d.y * 1.1), lim(-d.x * 1.1), 0)
            self._lag = [frame, p, v]
        o.keyframe_insert("rotation_euler", frame=frame)

    def _set(self, o, m, frame):
        o.rotation_mode = "QUATERNION"
        loc, q, sc = m.decompose()
        if o.rotation_quaternion.dot(q) < 0:
            q.negate()
        o.location, o.rotation_quaternion, o.scale = loc, q, sc
        if frame is not None:
            o.keyframe_insert("location", frame=frame)
            o.keyframe_insert("rotation_quaternion", frame=frame)
            o.keyframe_insert("scale", frame=frame)
