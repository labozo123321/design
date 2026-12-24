"""Who is in it."""
from toy import *


def scarf(p, c, tail=True, z=.70):
    m = cloth(c, 90)
    p.box("body", (0, -.005, z), (.44, .42, .13), m, .055, (.05, 0, .04))
    p.box("body", (0, .01, z + .055), (.38, .37, .09), m, .04, (-.06, 0, -.05))
    if tail:
        p.box("body", (.13, -.215, z - .20), (.15, .05, .36), m, .022, (-.03, .06, .04))
        for k in range(4):
            p.box("body", (.075 + .036 * k, -.218, z - .40), (.022, .03, .07), m, .008)


def coat(p, c, trim=None, open_=False, skirt=True):
    m = cloth(c, 60)
    w = p.w
    if skirt:
        for s in (-1, 1):
            p.box("body", (s * .165 * w, 0, -.11), (.325 * w, .40, .36), m, .05, (0, -s * .05, 0))
    p.box("body", (0, 0, .34), (.665 * w, .385, .60), m, .055)
    if trim:
        t = metal(trim, .3)
        for k in range(4):
            p.box("body", (.0 if not open_ else .12, -.198, .52 - .14 * k), (.045, .03, .045), t, .015)


def bram(name="bram", old=False, wraps=True):
    p = Toy(name, "#d99a74", 1.0, dict(eye="#7d9bb0", brow="#4a2a1c" if not old else "#8a7a70", bags=True, scar=False, size=.82), 1.12)
    ct = cloth("#23453f", 60)
    p.base(cloth("#c9b48f"), ct, cloth("#3a322c"), leather("#2c1c14"), None)
    coat(p, "#23453f")
    ap = leather("#6a4327")
    p.box("body", (0, -.205, .16), (.50, .035, .66), ap, .016)
    p.box("body", (0, 0, .06), (.76, .41, .085), leather("#2a1a12"), .025)
    p.box("body", (0, -.225, .06), (.12, .05, .11), bronze(), .018)
    p.box("body", (.23, -.235, .0), (.05, .03, .16), metal(), .01)
    for q in "RL":
        p.box("l" + q, (0, 0, -.17), (.262, .27, .10), ct, .035)
        for k in range(3):
            p.box("l" + q, (0, 0, -.262 - .034 * k), (.232, .242, .026), cloth("#cbb894", 120), .010, (.06 * (k - 1), .05, 0))
    scarf(p, "#c58a1f")
    p.hair("swept", "#4e2415" if not old else "#6b625c", "#9a5a34" if not old else "#b8afa6", 3, 430, ((.05, .10), 380))
    return p


def father():
    p = Toy("father", "#d1916b", 1.04, dict(eye="#7d9bb0", brow="#1d1512", bags=False, size=.80), 1.14)
    ct = cloth("#23453f", 60)
    p.base(cloth("#a89672"), ct, cloth("#2f2a28"), leather("#2c1c14"))
    coat(p, "#23453f")
    p.box("body", (0, -.205, .16), (.50, .035, .66), leather("#54341f"), .016)
    p.box("body", (0, 0, .06), (.76, .41, .085), leather("#2a1a12"), .025)
    p.box("body", (0, -.225, .06), (.12, .05, .11), bronze(), .018)
    p.hair("swept", "#17110f", "#3d2b22", 8, 430, ((.09, .17), 430))
    return p


def boy():
    p = Toy("boy", "#e0a37c", .66, dict(eye="#7d9bb0", brow="#5a3020", blush=.32, size=1.08), .92)
    p.base(cloth("#d9cba8"), cloth("#d9cba8"), cloth("#4b3b2c"), leather("#3a2417"))
    p.box("body", (0, -.005, .30), (.60, .37, .60), cloth("#6b4a2c", 60), .05)
    p.hair("mop", "#4e2415", "#a8623a", 5, 620)
    return p


def wren():
    p = Toy("wren", "#eab48e", .62, dict(eye="#6b8f5a", brow="#7a3c1e", blush=.42, size=1.12), .88)
    dr = cloth("#b8503c", 70)
    p.base(cloth("#efe4cc"), cloth("#efe4cc"), cloth("#efe4cc"), leather("#4a2c1c"))
    p.box("body", (0, 0, .36), (.57, .37, .58), dr, .05)
    p.box("body", (0, 0, -.05), (.66, .46, .42), dr, .07)
    p.box("body", (0, 0, -.27), (.70, .50, .05), cloth("#efe4cc"), .02)
    p.box("body", (0, -.20, .17), (.44, .05, .60), cloth("#efe4cc"), .02)
    p.hair("long", "#7a3216", "#c8733a", 6, 520)
    return p


def king(crown=False, mask=True):
    p = Toy("king", "#f0c9ab", 1.0, dict(eye="#8a7bb0", brow="#b08a4a", blush=.28, size=.92), .98)
    vel = cloth("#5a2c70", 80, sheen=.6)
    p.base(cloth("#efe6d6"), vel, cloth("#efe6d6"), cloth("#7a3f92"))
    coat(p, "#5a2c70")
    p.box("body", (0, -.202, .22), (.16, .03, .92), cloth("#efe6d6"), .012)
    f = cloth("#f2ece2", 30)
    p.box("body", (0, -.01, .665), (.74, .48, .16), f, .075)
    for q in "RL":
        p.box("l" + q, (0, 0, -.225), (.28, .29, .09), f, .042)
    for k in range(9):
        a = 2 * PI * k / 9
        p.box("body", (.33 * math.cos(a), -.01 + .22 * math.sin(a), .672), (.035, .035, .06), pbr("#1d1820", .8), .012)
    p.hair("curl", "#b98a3c", "#ecca7c", 12, 420)
    if mask:
        m = cloth("#2f3f86", 90, sheen=.6)
        p.mask = p.box("head", (0, -HY - .035, .165), (.44, .05, .14), m, .024, (.16, 0, 0))
        p.box("head", (0, .0, .165), (HX * 2 + .075, HY * 2 + .06, .035), m, .012)
    if crown:
        p.crown = crown_obj(p)
    return p


def crown_mesh(s=1.0):
    g = Group()
    m = bronze("#d9973a", None, .24)
    n = 20
    for k in range(n):
        a = 2 * PI * k / n
        g.box((.245 * math.cos(a) * s, .245 * math.sin(a) * s, .045 * s), (.082 * s, .028 * s, .10 * s), m, .008, (0, 0, a + PI / 2))
        if k % 4 == 0:
            o = g.box((.250 * math.cos(a) * s, .250 * math.sin(a) * s, .135 * s), (.066 * s, .026 * s, .15 * s), m, .010, (0, 0, a + PI / 2))
            o2 = g.box((.258 * math.cos(a) * s, .258 * math.sin(a) * s, .205 * s), (.05 * s, .03 * s, .05 * s), m, .012, (.0, PI / 4, a + PI / 2))
    return g.done("crown")


def crown_obj(p, s=1.10):
    o = crown_mesh(s)
    o.scale = (1.04, .98, 1)
    o.location = (0, 0, HZ + .035)
    return p.add("head", o)


def folk(i, armor=False):
    r = np.random.default_rng(100 + i)
    sk = ["#e2a27c", "#8a5638", "#f0c4a0", "#5f3b28", "#c98a60", "#d9a37a"][i % 6]
    kid = i % 5 == 4
    c = ["#7b3b34", "#3c5a7a", "#6d6a3a", "#a86c2c", "#59406b", "#4a6b4f", "#8a4a5a"][i % 7]
    p = Toy(f"folk{i}{'g' if armor else ''}", sk, .70 if kid else 1.0, dict(eye=["#5a4030", "#6b8f5a", "#54708a"][i % 3], brow=["#2a1a14", "#6a3a20", "#8a7a6a"][(i // 2) % 3], size=1.05 if kid else .9), 1.0)
    if armor:
        st = metal("#7e828c", .38)
        p.base(cloth("#5a2c70"), st, cloth("#2a2630"), st, st)
        p.box("body", (0, -.0, .40), (.66, .39, .52), st, .06)
        p.box("body", (0, -.20, .12), (.34, .04, .66), cloth("#5a2c70"), .012)
        p.box("head", (0, .015, .10), (.60, .57, .33), st, .10)
        p.box("head", (0, -.275, .06), (.07, .05, .28), st, .018)
        p.box("head", (0, .01, .275), (.09, .56, .06), st, .02)
        return p
    p.base(cloth(c), cloth(["#d8c8a4", c][i % 2]), cloth(["#3c342e", "#4a3a2a", "#2d3440"][i % 3]), leather())
    p.box("body", (0, 0, .30), (.655, .375, .60), cloth(c), .05)
    if i % 3 == 0:
        p.box("body", (0, 0, -.14), (.68, .42, .34), cloth(c), .06)
    p.box("body", (0, 0, .05), (.70, .40, .07), leather(), .02)
    h = [("#2a1a14", "#5a3a28"), ("#6a3a20", "#a8683a"), ("#8a7a6a", "#c8bcae"), ("#14100f", "#33251e")][i % 4]
    p.hair(["mop", "long", "swept"][i % 3], *h, seed=40 + i, n=230, beard_=((.05, .10), 200) if i % 6 == 2 else None)
    return p


def hammer(s=1.0):
    """the ringing hammer: a man's height of ash wood and a bronze head; grip at the origin, head up"""
    g = Group()
    g.add(cyl((0, 0, -.42 * s), (0, 0, .82 * s), .030 * s, wood("#7a5130", scale=14), 14))
    for k in range(5):
        g.add(cyl((0, 0, (-.10 + .045 * k) * s), (0, 0, (-.065 + .045 * k) * s), .038 * s, leather("#2c1a10"), 12))
    b = bronze("#c0843a", None, .30)
    g.box((0, 0, .80 * s), (.50 * s, .24 * s, .24 * s), b, .05 * s)
    for q in (-1, 1):
        g.box((q * .235 * s, 0, .80 * s), (.055 * s, .285 * s, .285 * s), b, .025 * s)
    g.box((0, 0, .80 * s), (.10 * s, .27 * s, .27 * s), metal("#4a4c54"), .02 * s)
    return g.done("hammer")
