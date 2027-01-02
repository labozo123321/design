"""Ordinary people. A student in Tehran, a student in Tel Aviv, and the ones it happened to. Nobody real."""
from place14 import *
import folk

PAIN = dict(worry=1.0, brow=(.35, .35), frown=.55, squint=.25)
SCARED = dict(worry=.9, brow=(.7, .7), wide=.75, open=.16)
TIRED = dict(sleepy=.45, worry=.6, brow=(.1, .1), press=.2)
NUMB = dict(sleepy=.30, worry=.45, brow=(.05, .05), frown=.25)
SOFT = dict(worry=.45, brow=(.25, .25), smile=.35)
HARD = dict(worry=-.5, brow=(-.4, -.4), squint=.4, press=.4)
WAKE = dict(wide=.8, brow=(.6, .6), press=.15)
SIT = dict(hip=(0, .04, -.46), footR=(-.13, -.40, .085), footL=(.14, -.43, .085))
FLOOR = dict(hip=(0, .06, -.70), footR=(-.13, -.50, .085), footL=(.14, -.56, .085))


def troop(name, skin, m, pants="#33363f", hair=None, hc="#1c120c", s=1.0, hs=1.17, hands=("relax", "relax"), shoe="#e8e2d4", C=None, collar=True, **S):
    return X.Troop(F.spec(name=name, skin=skin, **S), dict(top="#777", mat=linen(m, dirt=.1) if isinstance(m, str) else m, pants=pants, shoe=shoe, collar=collar, **(C or {})), hair, hc, s=s, hs=hs, hands=hands, pockets=False)


def scarfed(P, c):
    """a head scarf: round the head, closed under the chin, lying on the shoulders"""
    m = linen(c); S = lambda p: smin(ell(p, (0, .020, .044), (.110, .134, .128)), ell(p, (0, -.010, -.094), (.094, .126, .116)), .05)
    def f(p):
        face_ = (p[:, 0] / np.interp(p[:, 2], [-.15, -.05], [.072, .080])) ** 2 + ((p[:, 2] + .006) / np.where(p[:, 2] > -.006, .090, .134)) ** 2; d = smax(np.abs(S(p)) - .0055, -(np.sqrt(face_) - 1) * .085 * np.where(p[:, 1] < .0, 1, 0) - np.where(p[:, 1] < .0, 0, 9), .006)
        return d - .0016 * np.sin(38 * p[:, 2] + 26 * np.abs(p[:, 0]) + 3 * noise(p, 9, 2)) * np.clip((p[:, 1] + .04) / .06, 0, 1)
    v, t, _ = mesh("hij6", f, (-.17, -.17, -.22), (.17, .21, .22), .0034); on_head(P, meshobj("hij6", v, t, m))
    def neck(p):
        a = np.arctan2(p[:, 0], -(p[:, 1] - .03)); r = np.hypot(p[:, 0] / 1.06, p[:, 1] - .030); z = p[:, 2]
        w = np.interp(z, [1.20, 1.30, 1.38, 1.44, 1.50], [.195, .176, .128, .098, .094]); d = np.abs(r - w) * .8 - .008
        return smax(smax(d, z - 1.50, .01), 1.265 + .05 * np.cos(a) * -1 + .10 * np.clip(np.abs(p[:, 0]) - .05, 0, 1) - z, .012) - .0030 * np.sin(a * 11 + z * 46 + 2 * noise(p, 8, 2))
    P.on("hijn4%.2f" % P.fat, neck, (-.25, -.22, 1.18), (.25, .25, 1.53), m, ["chest"], h=.0040)
    return P


def nika(hands=("relax", "relax"), **k):
    """Tehran. twenty-one. yellow jacket, green scarf round her neck"""
    P = troop("nika", "#dfa884", "#e8a820", "#2e3a52", F.mane(n=600, L=.155, wild=.10, seed=5), "#1e120c", s=.95, hs=1.16, hands=hands, C=dict(loose=1.0), w=.97, jaw=.86, chin=.74, long=.92, fat=.62, cheek=.94, nose=.60, nose_w=.82, lips=1.15, lipc="#b4534a", iris="#6a3c1a", brow="#1a100a", brow_w=1.25, eye_r=.0266, flush=.85, neck=.76, bags=.15, **k)
    neckcloth(P, "#2f8a6a"); return P


def adam(hands=("relax", "relax"), **k):
    """Tel Aviv. twenty-two. blue jacket, curls"""
    return troop("adam", "#d89c74", "#2f6fd0", "#3b3a44", F.coils(n=420, L=.040, seed=5), "#2a1a10", s=1.0, hs=1.15, hands=hands, C=dict(loose=1.06), w=.97, jaw=.98, chin=1.0, fat=.25, nose=1.12, nose_w=1.0, hook=.3, lips=1.0, iris="#5a6a3a", brow="#24160e", brow_w=1.45, eye_r=.0240, stub=.55, ear=1.05, neck=.98, bags=.25, flush=.5, **k)


def mum_g(hands=("relax", "relax")):
    """Gaza"""
    return scarfed(troop("mumg", "#cf9670", "#4a4f78", "#2c2c3a", None, s=.95, hs=1.13, hands=hands, shoe="#3a2c24", C=dict(hem=.42, loose=1.04, fat=1.06), w=.97, jaw=.88, chin=.76, long=.93, fat=.66, cheek=.94, nose=.72, nose_w=.9, lips=1.1, lipc="#a8584a", iris="#4a2a14", brow="#1a100a", brow_w=1.1, eye_r=.0254, bags=.9, old=.15, neck=.8), "#d8c8b4")


def boy_g(hands=("relax", "relax")):
    """Gaza. nine"""
    return troop("boyg", "#cf9468", "#d8442e", "#4a4a58", F.roman(n=640, L=.070, seed=8), "#1a100a", s=.69, hs=1.42, hands=hands, shoe="#5a4634", C=dict(loose=.98), w=1.05, jaw=.88, chin=.46, long=.68, fat=.86, cheek=.9, nose=.40, nose_w=.95, iris="#5a3216", brow="#1a100a", brow_w=1.05, eye_r=.0294, flush=.9, ear=1.3, neck=.70, bags=.45)


def girl(hands=("relax", "relax"), c="#e0628a", skin="#dca27c", name="girl"):
    return troop(name, skin, c, "#4a4466", F.mane(n=560, L=.12, wild=.14, seed=9), "#2a180e", s=.64, hs=1.44, hands=hands, C=dict(loose=.98), w=1.04, jaw=.86, chin=.44, long=.66, fat=.90, cheek=.9, nose=.34, nose_w=.9, lips=1.1, iris="#4a2c14", brow="#2a180e", brow_w=.85, eye_r=.0298, flush=1.0, ear=1.1, neck=.66, bags=0)


def mother(hands=("relax", "relax")):
    """Israel. her son is not at the table"""
    return troop("moth", "#e2ae8a", "#35707a", "#2c2c3a", F.coils(n=460, L=.056, seed=3), "#3a2014", s=.95, hs=1.14, hands=hands, C=dict(loose=.98, fat=1.05), w=.98, jaw=.88, chin=.78, long=.94, fat=.62, cheek=.95, nose=.78, nose_w=.9, lips=1.1, lipc="#a8564a", iris="#5a4a2a", brow="#2a180e", brow_w=1.0, eye_r=.0236, bags=1.0, old=.5, neck=.8)


def dad(hands=("relax", "relax"), c="#6a5a8a", name="dadi", skin="#d49a74", hc="#4a4038", beard_=True, seed=4):
    return troop(name, skin, c, "#3a342e", F.roman(n=620, L=.046, seed=seed), hc, s=1.02, hs=1.14, hands=hands, shoe="#3a2a1e", C=dict(loose=1.06, fat=1.12), w=1.03, jaw=1.06, chin=1.0, fat=.5, nose=1.2, nose_w=1.15, iris="#4a3018", brow="#2a1c14", brow_w=1.6, bags=.9, old=.5, ear=1.1, neck=1.15, stub=.6, **(dict(beard=dict(n=320, L=.034, full=1.0), beardc=hc) if beard_ else {}))


def opa(hands=("relax", "relax")):
    """Tehran. he has seen one war already"""
    return troop("opa4", "#d6a07a", "#7a4a34", "#3a332c", F.roman(n=420, L=.044, seed=2), "#e4ded2", s=.96, hs=1.15, hands=hands, shoe="#3a2a1e", C=dict(loose=1.06, fat=1.06), w=.98, jaw=.96, nose=1.35, nose_w=1.2, old=1.3, iris="#4a3420", brow="#e0dad0", brow_w=1.8, ear=1.35, bags=1.0, neck=.9, beard=dict(n=320, L=.040, full=1.0), beardc="#ebe5d9")


def nana(hands=("relax", "relax"), c="#5a3a6a", sc_="#8a9ab8"):
    return scarfed(troop("nana4", "#d8a480", c, "#2e2c34", None, s=.89, hs=1.15, hands=hands, shoe="#2a1c14", C=dict(hem=.46, fat=1.16), w=1.0, jaw=.92, fat=.7, nose=1.15, nose_w=1.15, old=1.3, iris="#4a3420", brow="#bfb8ac", lips=.8, flush=.8, bags=.9, neck=1.0), sc_)


def mama(hands=("relax", "relax")):
    """Ohio, or somewhere like it"""
    return troop("mama", "#8a5638", "#9a7ad0", "#3a3a4a", F.coils(n=420, L=.034, seed=6), "#4a423c", s=.96, hs=1.14, hands=hands, C=dict(loose=1.0, fat=1.14), w=1.02, jaw=.96, chin=.88, long=.95, fat=.75, nose=.78, nose_w=1.25, lips=1.25, lipc="#8a4238", iris="#2e1c10", brow="#1a100a", brow_w=1.05, eye_r=.0240, bags=.8, old=.6, neck=.9)


def dress(i=0, hands=("relax", "relax")):
    """two soldiers in their best uniform. they only come to the door for one reason"""
    P = troop(f"drs{i}", ("#e0b08c", "#7a4a2e")[i % 2], "#1c2748", "#33456e", press(F.roman(n=420, L=.030)), "#2a1a10", s=1.05, hs=1.08, hands=hands, shoe="#0c0a0a", C=dict(hem=.80, loose=1.04), w=.98, jaw=1.06, chin=1.08, nose=1.0, iris="#4a5a6a", brow="#2a1a10", brow_w=1.2, neck=1.1)
    m, b, g = linen("#1c2748"), pbr("#0c0d0f", .22, coat=.6), pbr("#d9a441", .3, 1.0)
    capmesh(P, "dcap", lambda p: smin(ell(p, (0, .012, .140), (.142, .152, .026)), smax(ell(p, (0, .018, .06), (.106, .126, .125)), np.abs(p[:, 2] - .10) - .04, .01), .02), m)
    capmesh(P, "dband", lambda p: smax(np.abs(ell(p, (0, .018, .05), (.108, .128, .135))) - .004, np.abs(p[:, 2] - .074) - .012, .003), g)
    capmesh(P, "dvis", lambda p: smax(ell(p + (p[:, 1:2] + .10) * A((0, 0, -.30)), (0, -.088, .066), (.088, .072, .007)), p[:, 1] + .070, .006), b)
    gloves(P, "#f4f2ea", None); return P


def suit(i=0, hands=("relax", "relax")):
    """the men who decide. grey on grey"""
    P = troop(f"suit{i}", ("#cf9a76", "#dcae90", "#c48e68", "#e0b294")[i % 4], ("#2a2f3a", "#3a3430")[i % 2], ("#22262f", "#302b28")[i % 2], F.roman(n=560, L=.040, seed=3 + i), ("#8a8680", "#5a5450")[i % 2], s=1.02, hs=1.12, hands=hands, shoe="#14100e", C=dict(loose=1.06, fat=(1.14, 1.04)[i % 2]), w=1.02, jaw=(1.1, 1.0)[i % 2], chin=1.05, fat=(.7, .3)[i % 2], nose=1.2, nose_w=1.15, old=1.0, iris="#3a3a3a", brow="#5a544c", brow_w=1.6, bags=1.1, neck=1.15)
    tie(P, ("#7a2420", "#20467a")[i % 2]); return P


STREET = (lambda h: troop("st0", "#d8a07a", "#c8506a", "#2c3040", F.mane(n=540, L=.14, wild=.12, seed=3), "#2a180e", s=.95, hands=h, w=.97, jaw=.86, chin=.76, long=.93, fat=.60, nose=.66, nose_w=.85, lips=1.15, iris="#4a2c14", brow="#1a100a", neck=.8, eye_r=.0242, bags=.3),
          lambda h: troop("st1", "#cf9468", "#3a8a80", "#3a342e", F.roman(n=620, L=.056, seed=7), "#1a100a", s=1.03, hands=h, w=1.0, jaw=1.05, nose=1.2, nose_w=1.1, iris="#3a2210", brow="#140c08", brow_w=1.7, stub=.8, bags=.4),
          lambda h: scarfed(troop("st2", "#dcaa84", "#26303e", "#1c222c", None, s=.94, hands=h, C=dict(hem=.46), w=.97, jaw=.88, chin=.76, long=.93, fat=.58, nose=.70, nose_w=.9, lips=1.1, iris="#4a2c14", brow="#1a100a", neck=.8, eye_r=.0240, bags=.5, old=.2), "#1e2430"),
          lambda h: opa(h), lambda h: nana(h, "#4a3a5a", "#6a7088"),
          lambda h: troop("st5", "#e0ae88", "#d87a2c", "#33363f", F.coils(n=400, L=.036, seed=8), "#22140c", s=1.0, hands=h, w=.96, jaw=.96, nose=1.1, iris="#5a3a1a", brow="#1a100a", brow_w=1.4, stub=.3, bags=.2))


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
