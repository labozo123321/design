"""Ordinary people. A student in Tehran, a student in Tel Aviv, and the ones it happened to. Nobody real."""
from place14 import *
import folk
import inkcast as K

B.H = K  # our own heads on the same bones
_prof = B.prof


def prof(p, zs, rx, ry, cy=0.0):
    """long coats hang in one clean line to the hem"""
    if len(zs) == 8 and zs[1] < .8:
        zs, rx, ry = [zs[1] - .01, zs[1], .90, *zs[3:]], A(rx).copy(), A(ry).copy(); rx[:3], ry[:3] = rx[3] * A([1.30, 1.30, 1.04]), ry[3] * A([1.30, 1.30, 1.04])
    return _prof(p, zs, rx, ry, cy)


B.prof = prof

PAIN = dict(worry=1.0, brow=(.35, .35), frown=.55, squint=.25)
SCARED = dict(worry=.9, brow=(.7, .7), wide=.75, open=.16)
TIRED = dict(sleepy=.45, worry=.6, brow=(.1, .1), press=.2)
NUMB = dict(sleepy=.30, worry=.45, brow=(.05, .05), frown=.25)
SOFT = dict(worry=.45, brow=(.25, .25), smile=.35)
HARD = dict(worry=-.5, brow=(-.4, -.4), squint=.4, press=.4)
WAKE = dict(wide=.8, brow=(.6, .6), press=.15)
SIT = dict(hip=(0, .04, -.46), footR=(-.13, -.40, .085), footL=(.14, -.43, .085))
FLOOR = dict(hip=(0, .06, -.70), footR=(-.13, -.50, .085), footL=(.14, -.56, .085))


class Ours(X.Troop):
    """our people: every piece of cloth, skin and hair knows what it is, so the ink can find its edge"""
    def __init__(self, *a, **k):
        super().__init__(*a, **k); self.tag()

    def tag(self):
        n = 10 * (self.count % 9 + 1)
        def walk(o):
            yield o
            for c in o.children:
                yield from walk(c)
        for r, v in [(self.head.e, 0), (self.arm, 2)] + [(o, 1) for o in self.hands] + [(o, 6) for o in self.shoes]:
            for o in walk(r):
                if o.type in ("MESH", "CURVES"):
                    k = o.pass_index % 10 if o.pass_index else (v or 7); o.pass_index = n + k
        if getattr(self, "pants", None):
            self.pants.pass_index = n + 8


def troop(name, skin, m, pants="#33363f", hair=None, hc="#14101c", s=1.0, hs=1.10, hands=("relax", "relax"), shoe="#f2eee4", C=None, collar=False, trim="#f4efe4", stripe=True, yoke=None, zip_=False, **S):
    c = dict(loose=1.14, pl=1.12); c.update(C or {})
    P = Ours(K.spec(name=name, skin=skin, **S), dict(top="#777", mat=K.wear(m, trim, stripe, yoke, c.get("hem", .885), zip_, name) if isinstance(m, str) else m, pmat=K.flat(pants, .8, .1), shoe=shoe, collar=collar, **c), hair, hc, s=s, hs=hs, hands=hands, pockets=False)
    if c.get("hem", .885) > .8 and c.get("rib", True):
        band_(P, trim if stripe else m)
    return P


def band_(P, c):
    """the knitted band at the bottom of the jacket"""
    lo, ft = P.C["loose"], P.fat
    f = lambda p: smax(np.abs(B.prof(p, [0, 2], A([.149, .149]) * lo * ft, A([.110, .110]) * lo * ft)) - .006, np.abs(p[:, 2] - .902) - .026, .006); P.on("hemb%.2f%.2f" % (lo, ft), f, (-.26, -.24, .85), (.26, .22, .96), K.flat(c, .8, .15), ["hips", "chest"], h=.0040); P.tag()


def scarfed(P, c, c2=None):
    """a head scarf: round the head, closed under the chin, lying on the shoulders"""
    m = K.flat(c, .8, .15); S = lambda p: smin(ell(p, (0, .024, .050), (.112, .136, .128)), ell(p, (0, .000, -.096), (.090, .116, .112)), .05)
    def f(p):
        z = p[:, 2]; face_ = (np.abs(p[:, 0]) / np.interp(z, [-.16, -.12, -.03, .06, .11], [.046, .062, .083, .078, .050])) ** 2.4 + ((z + .030) / np.where(z > -.03, .120, .128)) ** 2
        d = smax(np.abs(S(p)) - .0065, np.where(p[:, 1] < .0, (1 - np.sqrt(face_)) * .085, -9), .004)
        fold = np.abs(np.sin(15 * z + 13 * np.abs(p[:, 0]) + 9 * p[:, 1])); return d + .0040 * np.exp(-(fold / .16) ** 2) * np.clip((p[:, 1] + .05) / .05, 0, 1)
    v, t, _ = mesh("hij9", f, (-.17, -.17, -.24), (.17, .21, .22), .0030, relax=2); on_head(P, meshobj("hij9", v, t, m))
    tf = tf_of(P)
    def neck(p):  # it lies on her shoulders: the body itself, a little fatter, cut in a soft point
        a = np.arctan2(p[:, 0], -(p[:, 1] - .03)); z = p[:, 2]; q = np.abs(p[:, 0]); cone = B.prof(p, [1.20, 1.30, 1.36, 1.41, 1.455], A([.190, .165, .128, .096, .074]), A([.150, .135, .118, .098, .080]), .022)
        d = smin(tf(p) - .013, cone, .03); fold = np.abs(np.sin(a * 2.0 + z * 17 + .6)); d = d + .0055 * np.exp(-(fold / .13) ** 2)
        return smax(smax(d, z - 1.452, .01), 1.215 + .055 * (q / .10) ** 1.5 + .030 * (p[:, 1] > .03) - z, .006)
    P.on("hijn9" + sig_of(P), neck, (-.27, -.25, 1.14), (.27, .27, 1.53), m, ["chest"], h=.0038); P.tag(); return P


def nika(hands=("relax", "relax"), **k):
    """Tehran. twenty-one. yellow bomber, green scarf, one green streak"""
    P = troop("nika", "#e6ab86", "#ffb81c", "#23263c", K.long_(.022, -.175, "#19c9a0", seed=5), "#16101e", s=.95, hands=hands, trim="#1a1830", yoke="#f4efe4", zip_=True, w=.97, jaw=.88, chin=.80, nose=.62, nose_w=.72, lips=.95, lipc="#c2504c", iris="#19c9a0", brow_w=.92, eye_r=.0308, slant=.20, lash=1.15, flush=.7, neck=.78, **k)
    neckcloth(P, "#14a884"); P.tag(); return P


def adam(hands=("relax", "relax"), **k):
    """Tel Aviv. twenty-two. blue hoodie, a crown of curls"""
    return troop("adam", "#d8986e", "#2f74ff", "#2a2836", K.curls(n=74, r=.0235, seed=5), "#2a1712", hands=hands, trim="#f4efe4", C=dict(hood="down", pocket=True, string="#f4efe4"), w=.99, jaw=1.02, chin=1.15, nose=1.02, nose_w=.95, iris="#ffae2e", brow_w=1.25, eye_r=.0280, slant=.15, stub=.55, neck=.98, flush=.35, **k)


def mum_g(hands=("relax", "relax")):
    """Gaza"""
    return scarfed(troop("mumg", "#d2976e", "#5a5fd0", "#26263a", None, s=.95, hands=hands, shoe="#2a2438", stripe=False, ear=0, C=dict(hem=.44, loose=1.08, fat=1.04), w=.97, jaw=.90, chin=.82, nose=.74, nose_w=.8, lips=.9, lipc="#b0584a", iris="#c98a3a", brow_w=.95, eye_r=.0292, slant=.10, lash=1.05, bags=.9, neck=.8), "#f0dcbc")


def boy_g(hands=("relax", "relax")):
    """Gaza. nine"""
    return troop("boyg", "#d6996c", "#f0402c", "#3c3f5a", K.crop(t=.012, spikes=8, lean=.35, seed=8, up=.038, r=.021), "#1a1218", s=.69, hs=1.36, hands=hands, shoe="#f0c060", C=dict(loose=1.10), w=1.03, jaw=.94, chin=.78, long=.90, nose=.42, nose_w=.75, lips=.6, iris="#c98a3a", brow_w=1.0, eye_r=.0345, slant=.06, flush=.9, ear=1.2, neck=.72, bags=.4, eye=(.0420, -.0560, -.002))


def girl(hands=("relax", "relax"), c="#ff5c98", skin="#e2a680", name="girl"):
    return troop(name, skin, c, "#4a4488", K.buns("#ffd23a"), "#2c1620", s=.64, hs=1.38, hands=hands, C=dict(loose=1.10), w=1.03, jaw=.92, chin=.74, long=.88, nose=.36, nose_w=.7, lips=.7, iris="#6a7cff", brow_w=.80, eye_r=.0352, slant=.06, lash=1.1, flush=1.0, neck=.68, eye=(.0425, -.0555, -.002))


def mother(hands=("relax", "relax")):
    """Israel. her son is not at the table"""
    return troop("moth", "#e8b08a", "#1f9aa4", "#26263a", K.bob(-.02, -.110, "#d8d0c8", seed=3), "#4a2018", s=.95, hands=hands, trim="#123a48", C=dict(loose=1.08), w=.98, jaw=.90, chin=.84, nose=.80, nose_w=.8, lips=.9, lipc="#b0564a", iris="#5a9a5a", brow_w=.9, eye_r=.0280, slant=.10, bags=1.0, old=.45, neck=.8)


def dad(hands=("relax", "relax"), c="#8a62e0", name="dadi", skin="#d49a72", hc="#2a2230", beard_=True, seed=4):
    return troop(name, skin, c, "#2e2a3a", K.slick(seed=seed), hc, s=1.02, hands=hands, shoe="#2a2030", trim="#2a2140", C=dict(loose=1.16, fat=1.08), w=1.04, jaw=1.10, chin=1.30, nose=1.15, nose_w=1.1, iris="#d0803a", brow_w=1.45, eye_r=.0264, slant=.08, bags=.9, old=.5, ear=1.05, neck=1.15, stub=.4, **(dict(beard=dict(length_=.026), beardc=hc) if beard_ else {}))


def opa(hands=("relax", "relax")):
    """Tehran. he has seen one war already"""
    return troop("opa4", "#d8a27a", "#b0562e", "#2e2a34", K.slick(front=.100, seed=2, part=-.03, grooves=26), "#ece6da", s=.96, hands=hands, shoe="#3a2a28", trim="#f0c060", C=dict(loose=1.14, fat=1.04), w=.99, jaw=.98, chin=1.1, nose=1.30, nose_w=1.1, old=1.0, iris="#8ab0c8", brow="#ece6da", brow_w=1.75, slant=-.02, eye_r=.0262, ear=1.25, bags=1.0, neck=.9, beard=dict(length_=.065), beardc="#f4efe4")


def nana(hands=("relax", "relax"), c="#7a3a8a", sc_="#8fa8d8"):
    return scarfed(troop("nana4", "#dca684", c, "#2a2836", None, s=.89, hands=hands, shoe="#2a1c24", stripe=False, ear=0, C=dict(hem=.48, fat=1.12, loose=1.08), w=1.0, jaw=.98, chin=1.0, nose=1.10, nose_w=1.05, old=1.0, iris="#7a8ac0", brow="#cfc8be", slant=-.02, eye_r=.0262, lips=.5, flush=.8, bags=.9, neck=1.0), sc_)


def mama(hands=("relax", "relax")):
    """Ohio, or somewhere like it"""
    return troop("mama", "#8a5236", "#ff8a3c", "#33305a", K.topknot(seed=6), "#1c1218", s=.96, hands=hands, trim="#fff0d8", C=dict(loose=1.08, fat=1.08), w=1.02, jaw=.96, chin=.95, nose=.78, nose_w=1.15, lips=1.25, lipc="#a04a40", iris="#d8a040", brow_w=.95, eye_r=.0286, slant=.14, bags=.7, old=.4, neck=.9)


def dress(i=0, hands=("relax", "relax")):
    """two soldiers in their best uniform. they only come to the door for one reason"""
    P = troop(f"drs{i}", ("#e6b48e", "#7c4a2e")[i % 2], "#22306a", "#3a4f8a", K.crop(t=.006, spikes=5, up=.006, r=.010), "#1a1218", s=1.05, hs=1.06, hands=hands, shoe="#100e16", trim="#ffc53a", yoke=None, zip_=True, C=dict(hem=.81, loose=1.06), w=.98, jaw=1.10, chin=1.35, nose=.95, iris=("#7ab0e0", "#c08a4a")[i % 2], brow_w=1.15, eye_r=.0262, slant=.10, neck=1.1)
    m, b, g = K.flat("#22306a", .8, .1), K.flat("#0e0c14", .25, .6), K.flat("#ffc53a", .4, .4)
    capmesh(P, "dcap", lambda p: smin(ell(p, (0, .012, .140), (.142, .152, .026)), smax(ell(p, (0, .018, .06), (.106, .126, .125)), np.abs(p[:, 2] - .10) - .04, .01), .02), m)
    capmesh(P, "dband", lambda p: smax(np.abs(ell(p, (0, .018, .05), (.108, .128, .135))) - .004, np.abs(p[:, 2] - .074) - .012, .003), g)
    capmesh(P, "dvis", lambda p: smax(ell(p + (p[:, 1:2] + .10) * A((0, 0, -.30)), (0, -.088, .066), (.088, .072, .007)), p[:, 1] + .070, .006), b)
    gloves(P, "#f4f2ea", None); P.tag(); return P


def suit(i=0, hands=("relax", "relax")):
    """the men who decide. grey on grey"""
    P = troop(f"suit{i}", ("#d09c76", "#deb090", "#c48e68", "#e0b294")[i % 4], ("#232838", "#38303c")[i % 2], ("#1c2030", "#2c2630")[i % 2], K.slick(seed=3 + i, part=(.03, -.03)[i % 2]), ("#a8a4a8", "#6a6468")[i % 2], s=1.02, hs=1.08, hands=hands, shoe="#100e16", stripe=False, C=dict(loose=1.12, fat=(1.12, 1.02)[i % 2], rib=False), collar=True, w=1.03, jaw=(1.14, 1.0)[i % 2], chin=(1.5, 1.1)[i % 2], nose=1.15, nose_w=1.05, old=.9, iris="#8a8f9c", brow="#3a343c", brow_w=1.5, slant=.06, eye_r=.0254, bags=1.1, neck=1.15)
    def shirt(p):  # the white wedge behind the tie
        z = p[:, 2]; w = np.interp(z, [1.12, 1.41], [.003, .052]); return smax(smax(np.abs(tf_of(P)(p) - .004) - .005, np.abs(p[:, 0]) - w, .002), np.maximum(np.maximum(z - 1.412, 1.12 - z), p[:, 1] + .02), .003)
    P.on("shirt" + sig_of(P), shirt, (-.08, -.27, 1.10), (.08, .0, 1.44), K.flat("#f4efe4", .8, .1), ["hips", "chest"], h=.0030); tie(P, ("#e0342c", "#2c7ae0")[i % 2]); P.tag(); return P


STREET = (lambda h: troop("st0", "#dca47c", "#f0527a", "#26283c", K.bob(.02, -.120, "#ff9a3c", seed=3), "#2a1420", s=.95, hands=h, w=.97, jaw=.88, chin=.80, nose=.66, nose_w=.75, lips=.95, iris="#ff9a3c", neck=.8, eye_r=.0296, slant=.18),
          lambda h: troop("st1", "#d29a6e", "#14a884", "#2e2a34", K.crop(t=.012, spikes=9, lean=-.3, seed=7), "#1a1218", s=1.03, hands=h, yoke="#123a48", w=1.0, jaw=1.08, chin=1.25, nose=1.1, nose_w=1.0, iris="#9ad04a", brow_w=1.4, stub=.6, slant=.12),
          lambda h: scarfed(troop("st2", "#dfae86", "#3a4468", "#1c2030", None, s=.94, hands=h, stripe=False, ear=0, C=dict(hem=.48, loose=1.08), w=.97, jaw=.90, chin=.80, nose=.70, nose_w=.8, lips=.9, iris="#b08aff", neck=.8, eye_r=.0294, slant=.16, lash=1.1), "#2c3050"),
          lambda h: opa(h), lambda h: nana(h, "#4a3a8a", "#e0a0b0"),
          lambda h: troop("st5", "#e4b48c", "#ff8a2c", "#26283c", K.curls(n=60, r=.022, seed=8), "#8a3a1c", s=1.0, hands=h, C=dict(hood="down"), w=.97, jaw=.98, chin=1.1, nose=1.0, iris="#3ab0e0", brow="#5a2414", brow_w=1.2, slant=.12))


def one_of(i=0, hands=("relax", "relax")):
    return STREET[i % len(STREET)](hands)


def read(P, at, face=0.0, p=(-.05, -.34, 1.30), side="R", tilt=-.55, ph=None, f=None):
    """a phone held up to his own face"""
    M = T(*at) @ R(0, 0, face) @ Matrix.Scale(P.s, 4) @ T(*p) @ R(tilt, 0, PI); M = Matrix.Translation(M.translation) @ M.to_3x3().normalized().to_4x4(); w, r = grip(M, side, P.s)
    if ph:
        ph.key(f, M)
    return {"hand" + side: w, "rot" + side: r, "pole" + side: (-.8, .5, -.7) if side == "R" else (.8, .5, -.7)}


def show_(P, at, face=0.0, p=(-.05, -.34, 1.30), side="R", tilt=0.0, yaw=0.0, ph=None, f=None):
    """a phone held out to us"""
    M = T(*at) @ R(0, 0, face) @ Matrix.Scale(P.s, 4) @ T(*p) @ R(tilt, 0, yaw); M = Matrix.Translation(M.translation) @ M.to_3x3().normalized().to_4x4(); w, r = grip(M, side, P.s)
    if ph:
        ph.key(f, M)
    return {"hand" + side: w, "rot" + side: r, "pole" + side: (-.8, .5, -.7) if side == "R" else (.8, .5, -.7)}
