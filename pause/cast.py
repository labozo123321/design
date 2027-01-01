"""The hero who waited, and the hands of the boy who left: once small, once not."""
import os, sys
HEREP = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HEREP)
import script, groove
sys.path.insert(1, os.path.join(HEREP, "../elser"))
import importlib.util
_s = importlib.util.spec_from_file_location("cast13", os.path.join(HEREP, "../elser/cast13.py")); _m = importlib.util.module_from_spec(_s); sys.modules["cast13"] = _m; _s.loader.exec_module(_m)
globals().update({k: v for k, v in vars(_m).items() if not k.startswith("__")})
import kit
from kit import sky, stone, ico, dup, Motes, join, Group, vis
from troops import goggles


class Ace_(X.Troop):
    beat = 0

    def other(self, side, pose):
        """another hand for the same wrist; show it with swap()"""
        e = self.hands["RL".index(side)]; v, t, _ = mesh("hand5" + pose, B.hand_f(pose), (-.03, -.09, -.17), (.09, .055, .05), .0023)
        if side == "L": v, t = v * A((-1, 1, 1)), t[:, ::-1]
        q = meshobj("hand", v, t, e.children[0].data.materials[0]); q.parent = e; self.alt = getattr(self, "alt", {}); self.alt[side] = (e, q)

    def swap(self, side, alt, f):
        e, q = self.alt[side]
        for o in e.children:
            if o == q or o.get("keep"): continue
            o.scale = ((1e-4 if alt else 1),) * 3; o.keyframe_insert("scale", frame=f)
        q.scale = ((1 if alt else 1e-4),) * 3; q.keyframe_insert("scale", frame=f)


def nest():
    """nineteen years of a bird"""
    r = np.random.default_rng(5); m = [wood(c, .8, 5) for c in ("#8a6a3e", "#6b4e2c", "#a98850")]; P = []
    for k in range(70):
        a = r.uniform(0, 2 * PI); R0 = r.uniform(.060, .088); z = r.uniform(-.012, .034); da = r.uniform(.5, 1.1); z2 = z + r.uniform(-.014, .014)
        P.append(cyl((R0 * math.cos(a), R0 * math.sin(a), z), (R0 * math.cos(a + da) * 1.05, R0 * math.sin(a + da) * 1.05, z2), .0042, m[k % 3], 5))
    P.append(lathe([(0, -.012), (.05, -.014), (.078, .004), (.080, .016), (.055, .006), (0, -.002)], m[1], seg=24))
    return bundle(P, "nest")


def susan():
    """a small round bird with opinions"""
    b, w, k, o = pbr("#3f8fd0", .7), pbr("#fff3dc", .7), pbr("#15100e", .15, coat=1.0), pbr("#f2962a", .5); P = []
    for (c, s, m) in (((0, 0, .045), (.040, .046, .042), b), ((0, -.018, .088), (.030, .030, .029), b), ((0, -.022, .040), (.030, .032, .034), w), ((-.040, .008, .048), (.010, .034, .024), pbr("#2a5f98", .7)), ((.040, .008, .048), (.010, .034, .024), pbr("#2a5f98", .7)), ((-.017, -.038, .096), (.0085, .0085, .0095), k), ((.017, -.038, .096), (.0085, .0085, .0095), k)):
        q = ell_(1.0, m); q.scale = s; q.location = c; P.append(q)
    P += [cyl((0, -.044, .088), (0, -.068, .084), .009, o, 10, r2=.001), cube((0, .060, .055), (.030, .050, .008), pbr("#2a5f98", .7), .003, (.5, 0, 0))]
    for s in (-1, 1):  # brows: she means it
        P.append(cube((s * .017, -.043, .110), (.016, .005, .004), k, .001, (0, -s * .45, 0)))
    return bundle(P, "susan")


def ace(hands=("relax", "fist"), nested=True):
    """thirty, fearless, orange jacket, a long turquoise scarf, flying goggles in his curls. one fist is always shut"""
    S = F.spec(name="ace", skin="#a8693f", w=.99, jaw=1.10, chin=1.12, cheek=1.12, nose=.98, nose_w=1.08, iris="#2f8f78", brow="#140d0a", brow_w=1.6, bags=.05, stub=.45, neck=1.10, eye_r=.0248, ear=1.0, lips=1.10)
    P = Ace_(S, dict(top="#777", mat=linen("#e8641e", dirt=.16), pants="#3a3f52", shoe="#4a2c18", sole="#1c120a", loose=1.10, fat=1.02), F.coils(n=520, L=.040, r0=.0056, turn=.0095, turns=2.0, seed=6, front=.084), "#1d120d", s=1.05, hs=1.17, hands=hands, pockets=True)
    neckcloth(P, "#16b5ac"); goggles(P, .100, "#4a2a16", "#ffb03a"); gloves(P, "#4a2a16")
    b = P.on("abelt2", lambda p: smax(np.abs(np.hypot(p[:, 0] / 1.20, p[:, 1] - .004) - .156) - .010, np.abs(p[:, 2] - .965) - .024, .004), (-.26, -.22, .92), (.26, .22, 1.01), leather("#3a2012"), ["hips", "chest"], h=.0036)
    P.nest = P.bird = None
    if nested:
        P.nest = nest(); P.nest.parent = P.head.e; P.nest.location = (.012, .035, .168); P.nest.rotation_euler = (-.10, .08, 0)
        P.bird = susan(); P.bird.parent = P.head.e; P.bird.location = (.012, .030, .165); P.bird.scale = (1e-3,) * 3
    return P


class Tail:
    """the long ends of his scarf, streaming"""

    def __init__(self, c="#16b5ac", L=1.15, w=.085, n=22, seed=0):
        self.L, self.w, self.n, self.sd = L, w, n, seed; m = linen(c, dirt=.1)
        V = np.zeros((n * 2, 3)); I = [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)]
        self.o = meshobj("tail", V + A([(0, 0, i * .001) for i in range(n * 2)]), A(I), m); s = self.o.modifiers.new("s", "SOLIDIFY"); s.thickness = .010; self.o.shape_key_add(name="Basis"); self.k = 0; self.bones = []
        for i in range(n):
            e = link(bpy.data.objects.new("tb", None)); e.empty_display_size = .01; self.bones.append(e); g = self.o.vertex_groups.new(name=f"b{i}"); g.add([2 * i, 2 * i + 1], 1.0, "REPLACE")
        bpy.data.objects.remove(self.o)
        self.o = None; self.S = []
        for i in range(n):  # flat links that overlap: cloth in pieces, never a stretched mesh
            q = cube((0, 0, 0), (w * (1 - .15 * i / n), L / n * 1.55, .009), m, .004); self.S.append(q)
        for e in self.bones:
            bpy.data.objects.remove(e)

    def key(self, f, at, dirv, t, flap=1.0):
        """at: the knot; dirv: where the wind takes it"""
        d = Vector(dirv).normalized(); side = d.cross(Vector((0, 0, 1))).normalized(); up = side.cross(d).normalized(); p = Vector(at); q0 = p.copy(); st = self.L / self.n
        for i, o in enumerate(self.S):
            u = i / self.n; a = flap * u ** .7
            v = (d + up * (.55 * a * math.sin(9.0 * t - 5.2 * u + self.sd) - .25 * u * (1.6 - flap)) + side * (.35 * a * math.sin(6.3 * t - 3.9 * u + 1.3 * self.sd))).normalized(); q = p + v * st
            s2 = v.cross(Vector((0, 0, 1))); s2 = s2.normalized() if s2.length > 1e-4 else side; n = s2.cross(v).normalized()
            M = Matrix((s2, v, n)).transposed().to_4x4() @ R(0, .35 * a * math.sin(7 * t - 4 * u), 0); M.translation = (p + q) / 2; put(o, M, f); p = q


class Me:
    """a body without a head: we are in it. arms, legs, a bracelet somebody made him"""

    def __init__(self, small=False, hands=("flat", "flat"), legs=True):
        if small:
            S = F.spec(name="mekid", skin="#f2c4a4", fat=.3, neck=.7); C = dict(top="#777", mat=linen("#f4cf4a", stripe="#e8823a"), pants="#3f5f9a", shoe="#d84a3a", loose=.96)
        else:
            S = F.spec(name="meman", skin="#e8b594", neck=1.0); C = dict(top="#777", mat=linen("#5d6b80", dirt=.10), pants="#35425c", shoe="#e8e2d4", sole="#d8d0c0", loose=1.06)
        self.small = small; self.P = P = Ace_(S, C, None, "#6b4424", s=.66 if small else 1.0, hs=1.0, hands=hands, pockets=False, legs=legs)
        for o in [P.head.e, *P.head.e.children_recursive]:
            o.hide_render = True
        m = [pbr(c, .85) for c in (("#e8442e", "#ffd23f", "#2f9fd8") if small else ("#a8584a", "#c9ad6a", "#5f8aa0"))]; self.br = []
        for e in P.hands[:1]:  # red, yellow, blue: mum made it. it still fits, just about
            for k in range(14):
                a = 2 * PI * k / 14; q = ell_(.0088, m[k % 3]); q.location = (.0315 * math.cos(a), .001 + .0295 * math.sin(a), -.010); q.parent = e; q["keep"] = 1; self.br.append(q)

    def key(self, f, c, R_=None, L_=None, at=None, face=PI, eye=None, fwd=-.10, **k):
        """c: the camera, already in place. R_/L_: (x right, y up, z ahead, fingers, palm) as the lens sees them"""
        M = c.matrix_basis if c.rotation_mode == "QUATERNION" else c.matrix_world; M = Matrix.Translation(c.location) @ c.rotation_quaternion.to_matrix().to_4x4(); Q = M.to_3x3(); P = self.P; s = P.s
        if at is None:
            fw = Q @ Vector((0, 0, -1)); at = Vector(c.location) - Vector((0, 0, (eye or 1.60) * s)) - Vector((fw.x, fw.y, 0)).normalized() * -fwd
        d = {}
        for side, h in (("R", R_), ("L", L_)):
            if h is None:
                continue
            p = M @ Vector((h[0], h[1], -h[2])); q = lambda v: Q @ Vector((v[0], v[1], -v[2])); d["hand" + side] = p; d["rot" + side] = X0.hand_m(side, q(h[3]), q(h[4])); d["pole" + side] = (-.7, .3, -.9) if side == "R" else (.7, .3, -.9)
        P.key(f, at=tuple(at), face=face, **{**d, **k})


import types
X0 = types.SimpleNamespace(hand_m=hand_m)
