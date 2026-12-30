"""Everybody. A man with a coffee; the player; a boy; and the ones who only ever walk past."""
from town import *
import beasts, folk
from troops import neckcloth, gloves, press, cap_flat, capmesh, tf_of, sig_of, chin


def tie(P, c="#b8342a"):
    tf = tf_of(P)
    def f(p):
        z = p[:, 2]; w = np.interp(z, [1.02, 1.06, 1.33, 1.37, 1.41], [.004, .036, .018, .024, .020])
        return smax(smax(np.abs(tf(p) - .012) - .006, np.abs(p[:, 0]) - w, .004), np.maximum(np.maximum(z - 1.405, 1.02 - z), p[:, 1] + .02), .004)
    P.on("tie" + sig_of(P), f, (-.07, -.27, 1.0), (.07, .0, 1.44), linen(c), ["hips", "chest"], h=.0030)


def man_spec(name="cof"):
    return F.spec(name=name, skin="#e6b08c", w=1.02, jaw=1.02, chin=.92, fat=.42, nose=1.12, nose_w=1.22, iris="#7a4a22", brow="#3a2416", brow_w=1.6, bags=.85, ear=1.12, flush=.6, neck=1.05, eye_r=.0232, beard=dict(n=300, L=.034, full=0.0), beardc="#3a2416")


def man(hands=("hold", "relax"), hue="#e0a02c"):
    """MAN WITH COFFEE"""
    P = X.Troop(man_spec(), dict(top="#777", mat=linen(hue, dirt=.12), pants="#5a4636", shoe="#3a2418", loose=1.08, fat=1.08), F.roman(n=640, L=.058), "#3a2416", s=1.0, hs=1.17, hands=hands, pockets=False)
    tie(P); P.cup = cup_(); return P


def cup_(s=1.0):
    """paper cup, brown sleeve, white lid. it never spills"""
    w, b = pbr("#fbf7ee", .5), pbr("#a8683a", .8, bump=(60, .4, .002))
    return bundle([lathe([(0, -.065), (.030, -.065), (.041, .060), (0, .060)], w, seg=26), lathe([(.0338, -.038), (.0355, -.038), (.0405, .030), (.0385, .030)], b, seg=26), lathe([(.0445, .058), (.0445, .068), (.038, .078), (0, .078)], pbr("#2a2024", .4), seg=26)], "cup")


GRIP = T(.030, 0, -.080) @ R(PI / 2, 0, 0)
GRIPL = T(-.030, 0, -.080) @ R(PI / 2, 0, 0)


def sip(P, f, side="R", cup=None):
    """the cup goes where the hand goes. call it after P.key"""
    put(cup or P.cup, P.hw[side] @ (GRIP if side == "R" else GRIPL), f)


def hold_(at, face, p, side="R", tilt=0.0, side_=0.0):
    """hand and wrist for a cup held upright at p in front of his body"""
    return {**rod(T(*at) @ R(0, 0, face) @ T(*p) @ R(tilt, side_, 0), side), "pole" + side: ((-.7, .5, -.8) if side == "R" else (.7, .5, -.8))}


def player(hands=("relax", "relax")):
    """black suit, lime stripes, a helmet you can't see into"""
    S = F.spec(name="plr", skin="#2a2a30", w=.94, jaw=.9, nose=.5, iris="#111111", brow="#111111", ear=.5, neck=1.1)
    C = dict(top="#17181d", mat=pbr("#1b1c22", .38, bump=(30, .3, .004), coat=.4), pants="#1b1c22", shoe="#b8ff2a", sole="#111114", loose=1.10, fat=1.0)
    P = X.Troop(S, C, None, "#111111", s=1.04, hs=1.06, hands=hands, pockets=False)
    sh = lambda p: smin(ell(p, (0, .014, .012), (.138, .158, .162)), ell(p, (0, -.020, -.075), (.112, .128, .100)), .05)
    o = lambda key, f, m, h=.0034: on_head(P, meshobj(key, *mesh(key, f, (-.17, -.20, -.21), (.17, .20, .20), h)[:2], m))
    vz = lambda p: np.abs(p[:, 2] + .010 - .10 * np.clip(p[:, 1] + .12, -1, 1)) - .052
    o("phelm3", lambda p: smax(smax(sh(p), -(sh(p) + .012), .003), -smax(vz(p), p[:, 1] + .015, .01), .006), pbr("#f4f2ea", .22, coat=1.0))
    o("pvis3", lambda p: smax(np.abs(sh(p) + .006) - .006, smax(vz(p) - .004, p[:, 1] + .010, .01), .004), pbr("#121a10", .05, .6, coat=1.0))
    o("pstr3", lambda p: smax(smax(np.abs(sh(p) - .002) - .005, np.abs(np.abs(p[:, 0]) - .030) - .014, .003), .045 - p[:, 2] + .3 * np.clip(-p[:, 1], 0, 1) * 0, .004), pbr("#b8ff2a", .3, coat=1.0))
    tf = tf_of(P)
    P.on("pline2" + sig_of(P), lambda p: smax(smax(np.abs(tf(p) - .004) - .005, np.abs(p[:, 2] - 1.245 - .55 * np.abs(p[:, 0])) - .022, .004), np.abs(p[:, 0]) - .20, .004), (-.24, -.27, 1.12), (.24, .24, 1.44), pbr("#b8ff2a", .35, coat=.6), ["hips", "chest"], h=.0034)
    gloves(P, "#101014", None)
    return P


def boy(hands=("hold", "hold")):
    """eleven. his dad's eyes and his dad's eyebrows"""
    S = F.spec(name="boy11", skin="#eab994", w=1.03, jaw=.82, chin=.60, long=.76, fat=.58, cheek=.95, nose=.52, nose_w=.98, iris="#7a4a22", brow="#3a2416", brow_w=1.15, eye_r=.0275, flush=1.0, ear=1.3, neck=.70, bags=.2)
    return X.Troop(S, dict(top="#777", mat=linen("#3f6fb8"), pants="#3a3a48", shoe="#e8e2d4", loose=.98), F.roman(n=640, L=.078, seed=6), "#3a2416", s=.74, hs=1.36, hands=hands, pockets=False)


def pad_():
    """a game controller of nobody's make"""
    b = pbr("#e8e4da", .4); P = [cube((0, 0, 0), (.150, .040, .070), b, .018), cube((-.062, .0, -.030), (.040, .036, .070), b, .016, (0, .25, 0)), cube((.062, .0, -.030), (.040, .036, .070), b, .016, (0, -.25, 0)), cyl((-.040, -.018, .008), (-.040, -.034, .008), .013, pbr("#23232a", .5), 18), cyl((.040, -.018, .008), (.040, -.028, .008), .010, glow("#b8ff2a", 2.0), 18), cube((0, -.021, .012), (.022, .006, .010), glow("#b8ff2a", 2.0), .002)]
    return bundle(P, "pad")


WHO = (dict(S=dict(skin="#a8683f", w=.95, jaw=.90, chin=.88, nose=.85, lips=1.2, iris="#4a2a14", brow="#1a100a", brow_w=.9, neck=.8), C=dict(m="#f0508a", pants="#2a2c38"), hair=("mane", .13, "#1a100a"), s=.97),
       dict(S=dict(skin="#e9b99c", fat=.7, old=1.3, nose=1.2, nose_w=1.2, iris="#6b7a86", brow="#cfc8bc", flush=.9), C=dict(m="#8a62c0", pants="#4a4058", fat=1.15, hem=.66), hair=("mane", .07, "#e6e0d6"), s=.90),
       dict(S=dict(skin="#f0c4a2", w=.94, long=1.05, jaw=.95, iris="#4f86a8", brow="#b07a34", brow_w=1.1), C=dict(m="#4a5a72", pants="#3a4658", tie="#e8c02c"), hair=("roman", .05, "#b87a34"), s=1.04),
       dict(S=dict(skin="#7a4a2c", w=1.02, jaw=1.08, iris="#2a180c", brow="#120b07", brow_w=1.4, nose_w=1.35, stub=.7), C=dict(m="#3aa86a", pants="#54483a"), hair=("roman", .03, "#120b07"), s=1.02),
       dict(S=dict(skin="#d89a72", w=.98, jaw=.92, nose=.95, iris="#5a8a4a", brow="#6a2a14", lips=1.1, neck=.8), C=dict(m="#f07a2c", pants="#4a6a9a"), hair=("mane", .15, "#a83a1c"), s=.95))


def passer(i=0, hands=("relax", "relax")):
    w = WHO[i % 5]; c = dict(w["C"]); m, t_ = c.pop("m"), c.pop("tie", None); kind, L, hc = w["hair"]
    P = X.Troop(F.spec(name=f"ps{i % 5}", seed=i + 3, **w["S"]), dict(top="#777", mat=linen(m, dirt=.1), shoe="#ece6da" if i % 5 == 0 else "#33251c", loose=c.pop("loose", 1.0), **c), F.mane(n=520, L=L, wild=.12) if kind == "mane" else F.roman(n=600, L=L, seed=i + 2), hc, s=w["s"], hs=1.17, hands=hands, pockets=False)
    if t_:
        tie(P, t_)
    return P


def hotdog(hands=("fist", "fist")):
    """thirty years behind that cart"""
    S = F.spec(name="hdm", skin="#e8a684", w=1.10, jaw=1.15, chin=1.0, fat=.95, nose=1.0, nose_w=1.5, iris="#4a7a9a", brow="#2a1a12", brow_w=2.0, flush=1.0, neck=1.4, stub=.5, beard=dict(n=320, L=.045, full=0.0), beardc="#2a1a12")
    P = X.Troop(S, dict(top="#777", mat=linen("#f4efe2", dirt=.35), pants="#8a2a22", shoe="#23201e", fat=1.30, loose=1.12), None, "#2a1a12", s=1.05, hs=1.13, hands=hands, pockets=False)
    tf = tf_of(P); P.on("apron" + sig_of(P), lambda p: smax(smax(np.abs(tf(p) - .010) - .006, np.abs(p[:, 0]) - np.interp(p[:, 2], [.8, 1.12, 1.18, 1.36], [.20, .20, .11, .09]), .004), np.maximum(np.maximum(p[:, 2] - 1.36, .62 - p[:, 2]), p[:, 1] + .02), .004), (-.24, -.34, .60), (.24, .02, 1.40), linen("#d8342a", dirt=.2), ["hips", "chest"], h=.0040)
    capmesh(P, "hdhat", lambda p: smin(ell(p, (0, .016, .110), (.112, .134, .062)), smax(np.abs(ell(p, (0, .018, .05), (.110, .130, .13))) - .005, np.abs(p[:, 2] - .085) - .022, .003), .02), linen("#fbf6ea"))
    return P


def wiener(s=1.0):
    return bundle([cyl((0, -.10 * s, 0), (0, .10 * s, 0), .026 * s, pbr("#c8482a", .3, coat=.6), 16), *[(lambda o: (setattr(o, "scale", (1, 1, 1)), o)[1])(ell_(.026 * s, pbr("#c8482a", .3, coat=.6))) for _ in ()], cube((-.030 * s, 0, -.008 * s), (.034 * s, .19 * s, .050 * s), pbr("#e8b46a", .7), .014 * s), cube((.030 * s, 0, -.008 * s), (.034 * s, .19 * s, .050 * s), pbr("#e8b46a", .7), .014 * s), cube((0, 0, .026 * s), (.010 * s, .17 * s, .008 * s), pbr("#f2c22e", .4), .003 * s)], "wiener")


def cart():
    m, w, b = pbr("#e8e4da", .3, .4), pbr("#d8342a", .5), pbr("#23232a", .5)
    P = [cube((0, 0, .78), (1.30, .66, .70), w, .04), cube((0, 0, 1.15), (1.40, .74, .06), m, .02), cyl((.66, .2, 1.15), (.66, .2, 2.62), .025, m, 12), lathe([(.72, 2.42), (.42, 2.62), (.05, 2.72), (0, 2.72)], w, (.66, .2, 0), 8)] + [lathe([(0, -.04), (.20, -.04), (.24, 0), (.20, .04), (0, .04)], b, (s * .72, 0, .26), 24, (0, PI / 2, 0)) for s in (-1, 1)]
    e = bundle(P, "cart"); text("HOT DOGS", .26, pbr("#fff4dc", .6), T(0, -.35, .80), .01).parent = e
    return e
