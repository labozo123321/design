"""A print with a white border, and Wes drawn on it in marker: real ink lines that can be drawn on, stroke by stroke."""
import math
import numpy as np
import bpy
from mathutils import Vector
from sdf import A
from bl import *
from sets import TEX

W, H_, B = 0.150, 0.130, 0.006  # picture size and border
GLOW = 0.55  # prints carry a little light of their own so they read at any exposure


def print_(img="p_group.png", w=W, h=H_, bend=0.0015, back=None):
    """lies in its own xy plane, up = +y, facing +z"""
    e = link(bpy.data.objects.new("print", None))
    g = grid(14, 12, lambda u, v: ((u - .5) * (w + 2 * B), (v - .5) * (h + 2 * B), bend * (2 * u - 1) ** 2), pbr("#f6f2ea", 0.35, coat=0.3), "paper")
    p = grid(14, 12, lambda u, v: ((u - .5) * w, (v - .5) * h, bend * ((2 * u - 1) * w / (w + 2 * B)) ** 2 + 0.00025), image_mat(TEX + "/" + img, GLOW, 0.28, 0.25), "pic")
    for o in (g, p):
        o.parent = e
    return e


def arc(cx, cy, rx, ry, a0, a1, n=18, wob=0.0, seed=0):
    r = np.random.default_rng(seed)
    a = np.linspace(a0, a1, n)
    k = 1 + wob * np.sin(a * 2 + r.uniform(0, 6)) + wob * 0.5 * np.sin(a * 5 + r.uniform(0, 6))
    return [(cx + rx * c * q, cy + ry * s * q) for c, s, q in zip(np.cos(a), np.sin(a), k)]


def strokes():
    """name -> list of polylines, in metres on the print, feet on the grass where the gap is"""
    x, y = 0.0470, -0.0010
    hx, hy, r = x, y + 0.0165, 0.0135
    S = {}
    S["head"] = [arc(hx, hy, r, r * 0.97, 1.9, 1.9 + 6.6, 34, 0.02, 1)]
    hair = []
    for i in range(8):
        a = 2.75 - i * 0.33
        q = (hx + r * math.cos(a), hy + r * math.sin(a))
        hair += [(q[0], q[1]), (q[0] + 0.0055 * math.cos(a + .5), q[1] + 0.0062 * math.sin(a) + 0.002)]
    S["hair"] = [hair, [(hx - 0.012, hy + 0.006), (hx - 0.0085, hy + 0.0095), (hx - 0.0065, hy + 0.001), (hx - 0.004, hy + 0.010), (hx - 0.0015, hy + 0.004)]]
    ny = hy - r
    S["body"] = [[(x - 0.002, ny), (x - 0.0095, ny - 0.004), (x - 0.0100, ny - 0.024), (x + 0.0100, ny - 0.0245), (x + 0.0095, ny - 0.004), (x - 0.001, ny + 0.0002)],
                 [(x - 0.005, ny - 0.0245), (x - 0.0060, ny - 0.041), (x - 0.0105, ny - 0.0412)], [(x + 0.005, ny - 0.0245), (x + 0.0062, ny - 0.0405), (x + 0.0108, ny - 0.041)]]
    S["arm"] = [[(x + 0.0095, ny - 0.007), (x + 0.0165, ny - 0.012), (x + 0.0185, ny - 0.002)], [(x - 0.0095, ny - 0.007), (x - 0.0155, ny - 0.015), (x - 0.0165, ny - 0.020)]]
    px, py = x + 0.0190, ny + 0.0040
    w, h = 0.0055, 0.0040
    sq = [(px - w, py - h), (px + w, py - h * 1.05), (px + w * 1.02, py + h), (px - w * 0.98, py + h * 0.96), (px - w, py - h)]
    fill = []
    for i in range(9):
        u = -w * 0.82 + i * w * 1.64 / 8
        fill += [(px + u, py + (h if i % 2 else -h) * 0.78), (px + u + 0.0004, py + (-h if i % 2 else h) * 0.78)]
    S["phone"] = [sq, fill]
    S["eyes"] = [arc(hx - 0.0040, hy + 0.0010, 0.0008, 0.0011, 0, 6.3, 8), arc(hx + 0.0048, hy + 0.0012, 0.0008, 0.0011, 0, 6.3, 8)]
    S["smile"] = [arc(hx + 0.0002, hy - 0.0005, 0.0092, 0.0090, math.pi + 0.10, 2 * math.pi - 0.08, 22, 0.01, 4)]
    return S


ORDER = ["head", "hair", "body", "arm", "phone", "eyes", "smile"]


def ink(parent, color="#1c2f9c", r=0.00072):
    """curve objects for every stroke, parented to the print. returns [(name, object, points)]"""
    def wet(c):  # the ink carries the same light as the print it is on
        g = N("ink")
        g.pbr(Base_Color=c, Roughness=0.62, Specular_IOR_Level=0.2, Emission_Color=c, Emission_Strength=GLOW * 0.8)
        return g.m

    m, blk, red = wet(color), wet("#0d0d12"), wet("#d8262c")
    out = []
    for n in ORDER:
        for pts in strokes()[n]:
            cu = bpy.data.curves.new("ink_" + n, "CURVE")
            cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", r * (1.45 if n == "smile" else 1.0), 2, True
            sp = cu.splines.new("POLY")
            sp.points.add(len(pts) - 1)
            for q, (a, b) in zip(sp.points, pts):
                q.co = (a, b, (0.0004 + 0.0015 * (a / 0.081) ** 2) / 0.12, 1)
            cu.materials.append(red if n == "smile" else blk if n == "phone" else m)
            o = link(bpy.data.objects.new("ink_" + n, cu))
            o.parent = parent
            o.scale = (1, 1, 0.12)
            out.append((n, o, np.array(pts)))
    return out


class Drawing:
    def __init__(self, parent):
        self.ink = ink(parent)

    def schedule(self, times):
        """times: {name: (start, end)} seconds; strokes inside a group share it by length, with pen lifts between"""
        self.seg = []
        for n in ORDER:
            g = [(o, p) for m, o, p in self.ink if m == n]
            L = [np.linalg.norm(np.diff(p, axis=0), axis=1).sum() + 0.004 for _, p in g]
            a, b = times[n]
            tot = sum(L)
            t = a
            for (o, p), l in zip(g, L):
                d = (b - a) * l / tot
                self.seg.append((t + d * 0.10, t + d * 0.97, o, p))
                t += d

    def key(self, t, f):
        """keys the ink, returns the pen tip (x, y, lift)"""
        tip = None
        for i, (a, b, o, p) in enumerate(self.seg):
            u = max(0.0, min(1.0, (t - a) / (b - a)))
            v = u * u * (3 - 2 * u) * 0.35 + u * 0.65
            o.data.bevel_factor_end = float(max(v, 1e-4))
            o.data.keyframe_insert("bevel_factor_end", frame=f)
            o.hide_render = bool(u <= 0)
            o.keyframe_insert("hide_render", frame=f)
            if a <= t <= b:
                L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))]
                s = v * L[-1]
                tip = (float(np.interp(s, L, p[:, 0])), float(np.interp(s, L, p[:, 1])), 0.0)
        if tip is None:
            pa = [s for s in self.seg if s[1] < t]
            nx = [s for s in self.seg if s[0] > t]
            if not pa:
                a = nx[0][3][0]
                k = min(1, (nx[0][0] - t) / 0.5)
                tip = (a[0] - 0.012 * k, a[1] - 0.02 * k, 0.012 * k)
            elif not nx:
                a = pa[-1][3][-1]
                k = min(1, (t - pa[-1][1]) / 0.38)
                k = k * k * (3 - 2 * k)
                tip = (a[0] + 0.075 * k, a[1] - 0.050 * k, 0.03 * k)
            else:
                p0, p1 = pa[-1], nx[0]
                u = (t - p0[1]) / (p1[0] - p0[1])
                u = u * u * (3 - 2 * u)
                q = p0[3][-1] * (1 - u) + p1[3][0] * u
                tip = (q[0], q[1], 0.004 * math.sin(math.pi * u))
        return tip


def finished(parent):
    ink(parent)


def marker(color="#1c2f9c"):
    """tip at the origin, body up +z"""
    e = link(bpy.data.objects.new("marker", None))
    P = [lathe([(0.0001, 0), (0.0012, 0.0012), (0.0018, 0.005), (0.0001, 0.006)], pbr(color, 0.6), seg=14),
         lathe([(0.0001, 0.004), (0.0032, 0.004), (0.0045, 0.014), (0.0060, 0.017), (0.0062, 0.095), (0.0055, 0.099), (0.0001, 0.099)], pbr("#f2efe6", 0.35, coat=0.4), seg=24),
         lathe([(0.0063, 0.080), (0.0066, 0.081), (0.0066, 0.100), (0.0001, 0.102)], pbr(color, 0.35, coat=0.4), seg=24)]
    for o in P:
        o.parent = e
    return e
