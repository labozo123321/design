"""Five takes. No cuts you can feel; the lens is always your eye."""
from acts import *

TP, TU = 3.5, 9.0  # he presses pause. he presses play


def leap(d, T0):
    """he jumps, you jump, mum calls. nineteen years. you press play"""
    MV0[0] = .06; c = camera(11); A_ = Air("DAY", "DUSK", sun=(-.62, .70, .50), sun2=(-.40, 1.0, .16), e=3.4, e2=2.9); cloudsea(-24, 120, 12, 170, 2, (-1.1, 1.1), hi=0); W_ = far_isles()
    bridge(-21.6, 3, seed=0); bridge(12.6, 5, seed=1, z=-1.2); rubble(16, (0, -.3, -.1), (1.3, .35), 3); rubble(16, (0, 12.9, -1.3), (1.3, .35), 4)
    SP = Serpent(30, 1.4, ivy=150); PA = spline([(13, 15, -44), (12.5, 14, -16), (9.5, 12.8, -3), (5.0, 11.8, 2.6), (2.5, 10.9, 2.0), (-.4, 9.2, -1.2), (-3, 7.4, -7), (-6.5, 5, -18), (-8, 4, -50)]); sN = 50.6
    P = ace(("relax", "flat")); P.other("L", "fist"); TL = Tail(); kd, ad = Me(True, ("flat", "relax")), Me(False, ("flat", "relax")); B_ = Button(); sp = sparkle(.085); hl = light("POINT", (0, 0, 0), (0, 0, 0), 0, "#ffc860", .05)
    L_ = [(sparkle(.15), y) for y in (-4.6, -3.1, -1.6)]; du = Puffs(18, "#e8d4b8", 2); D2 = Puffs(10, "#e8d4b8", 5); lf = light("AREA", (-1.5, 3.5, 3.5), (0, 8, 1.5), 90, "#ffe8d0", 2.0)
    nb = [m for m in (P.nest, P.bird)]; CH = Chunks(14, stone(ST2, 2, moss=MOSS), (.05, .22), 3)

    def fr(f, t_):
        t = f / FPS; frozen = TP <= t < TU; g = t if t < TP else TP if t < TU else TP + (t - TU); a = g - TP; yr = smooth((t - TP - 1.5) / (TU - TP - 2.5)); q = lin((t - TP - 1.5) / (TU - TP - 2.5))
        # the years go by
        cyc = .5 + .5 * math.cos(2 * PI * 4 * q); A_.key(f, yr, 1.0 if q in (0, 1) else .30 + .70 * cyc, .05 * g + 2.6 * yr, 0 if q in (0, 1) else .9 * math.sin(2 * PI * 4 * q)); moss_key(f, .06 + .17 * yr)
        for w in W_: w.key(f, g)
        # him
        y = K(g, (0, -5.6), (1.75, .2), e=lin) if g < 1.75 else .2 + 4.35 * (g - 1.75) if g < TP else 7.81 + (14.4 - 7.81) * lin(a / .95); u = (g - 1.75) / 1.75
        z = 0 if g < 1.75 else 1.30 * math.sin(min(1, u) * PI / 2) + .10 * u if g < TP else max(-1.2, 1.40 + .6 * a - 3.75 * a * a); x = -.55 + .25 * smooth(a / .9) if a > 0 else -.55
        run_ = sprint(g * 1.75, lean=.22, arms=True); reach = dict(AIR, bend=(.06, .08, -.40), handL=("c", .16, -.36, 1.86), poleL=(.9, .3, -.4), handR=("c", -.52, .10, 1.36), poleR=(-.4, .8, -.5)); flail = dict(AIR, footR=(-.2, .1, .30), footL=(.22, -.15, .44), bend=(.25, 0, -.25), handL=("c", .46, -.18, 1.66), handR=("c", -.50, -.10, 1.76), poleL=(1, .3, -.3), poleR=(-1, .3, -.3))
        land = dict(hip=(0, .05, -.40), bend=(.75, 0, 0), footR=(-.16, -.10, .085), footL=(.18, .18, .12), fpL=.5, handR=("c", -.25, -.42, .80), handL=("c", .30, -.25, 1.0)); pt = .5 + .5 * math.cos(2 * PI * 2 * (t - TU)); up = dict(bend=(.20, 0, 0), footR=(-.13, .05, .085), footL=(.15, -.12, .085), handR=("c", .02, -.47, 1.44 + .07 * pt), poleR=(-.8, .2, -.7), handL=("c", .36, -.12, 1.02), poleL=(.9, .6, -.2))
        two = dict(up, handR=("c", .05, -.45, 1.50 + .05 * pt), bend=(.10 + .05 * pt, 0, .05))
        ps = poses(g, (0, run_), (1.70, reach), (TP + .12, flail), (TP + .90, land), (TP + 1.45, up), (TP + 2.55, two), d=.28); bl = blinks(t, (TP + 1.25, TP + 1.62, 5.9, 7.3, TU + 2.2))
        fa = faces(t, (0, GLAD), (1.6, dict(GLAD, open=.45, grin=.8)), (TP + .75, dict(GLAD, open=.42, grin=.75, brow=(.5, .5))), (TP + 1.9, dict(grin=.25, open=.20, brow=(.8, -.2), squint=.2)), (7.6, dict(frown=.45, open=.05, brow=(-.3, -.3), sleepy=.5)), (TU, dict(LIVID, wide=1.0, open=.8)), (TU + 1.1, LIVID))
        lk = (0, 0) if t < TP + .9 else K(t, (TP + .9, (0, 0)), (TP + 1.15, (.42, -.10)), (TU - .5, (.42, -.10)), (TU, (0, 0)))
        fc = PI - 1.55 * smooth((g - 1.7) / .7) if g < TP + .5 else PI - 1.55 - (PI - 1.55) * smooth((g - TP - .60) / .45); hd = K(g, (0, (0, 0, .0)), (.5, (-.1, 0, -.9)), (1.4, (-.05, 0, -.9)), (1.75, (0, 0, .0)), (2.4, (-.05, .10, -1.0)), (TP + .4, (-.05, .05, -.95)), (TP + .95, (.1, 0, 0)))
        P.key(f, at=(x, y, z), face=fc, headr=hd, look=lk, blink=bl, **ps, **talk(fa, "leap", "ace", t)); kn = P.hw["L"]; TL.key(f, P.Hc @ Vector((.03, .10, 1.44)), K(g, (1.7, (.25, -1, .25)), (2.2, (-1, -.30, .12)), (TP + .7, (-1, -.30, .2)), (TP + 1.1, (.9, .5, -.35))), g, 1.0 if g < TP + .9 else .55)
        # what he is reaching for. what he gets is something else
        P.swap("L", t >= TP - .12, f); pz = Vector((-.02, 8.05, 3.02)); hp = kn @ Vector((.02, -.005, -.10)); put(sp, Matrix.Translation(pz.lerp(hp, smooth((g - 3.0) / .45))) @ R(0, 0, 2 * g) @ Matrix.Scale(1 - .72 * smooth((t - TP) / .6) if t >= TP else 1, 4), f); sp.keyframe_insert("scale", frame=f); hl.location = hp; hl.keyframe_insert("location", frame=f); hl.data.energy = 9 + 3 * math.sin(9 * g); hl.data.keyframe_insert("energy", frame=f)
        for o, yy in L_:
            hit = g > (yy + 5.6) / 3.31 - .05; put(o, T(-.55, yy, 1.35 + .06 * math.sin(3 * g + yy)) @ R(0, 0, 2 * g) @ Matrix.Scale(1e-4 if hit else 1, 4), f); o.keyframe_insert("scale", frame=f)
        n1 = smooth((q - .30) / .25); n2 = smooth((q - .62) / .10); P.nest.scale = (max(1e-4, n1),) * 3; P.nest.keyframe_insert("scale", frame=f); P.bird.scale = (max(1e-4, n2 * (.96 + .04 * math.sin(5 * t))),) * 3; P.bird.location = (.012, .030, .165 + .5 * (1 - smooth((q - .62) / .16)) - .055 * smooth((g - TP - .05) / .1)); P.bird.rotation_euler.z = .5 * math.sin(1.9 * t) if t < TU else 0
        for ch in ("scale", "location", "rotation_euler"): P.bird.keyframe_insert(ch, frame=f)
        # the thing under the bridge
        s = K(g, (0, 14), (2.0, 30), (TP, sN), e=lambda u: u) if g < TP else sN + K(a, (0, 0), (.13, 1.7), (.30, .8), (1.3, -24)); SP.key(f, PA, s, K(g, (2.2, .15), (3.3, .95), (TP + .10, .95), (TP + .26, .04)), ivy=q if t > TP else 0, light_=1.0, look_=(-.6, 6.6, 2.0))
        # you
        bob = abs(math.sin(PI * g * 3.3)) * .05 if g < 2.45 else 0; ey = 1.06; cy = K(g, (0, -9.4), (2.5, -.25), e=lin) if g < 2.5 else -.25 + 4.35 * (g - 2.5) if g < TP else 4.10 + (12.95 - 4.10) * lin(a / 1.25); b = g - 2.5
        cz = ey + bob if g < 2.5 else ey + 1.55 * math.sin(min(1, b) * PI / 2) if g < TP else max(.40 - .22 * 0, 2.61 + .9 * a - 3.3 * a * a) if a < 1.25 else K(a, (1.25, -.55), (1.42, -.72), (2.0, .40)); dr = smooth((t - TP) / 5.0) if t > TP else 0; dr2 = dr * (1 - smooth(a / .8)) if a > 0 else dr
        pos = (.15 + .22 * dr2 + .10 * smooth(a), cy, max(cz, -.75)); tg = K(g, (0, (-.3, 2, 1.25)), (2.0, (-.3, 8, 1.3)), (TP, (.55, 10, 2.55)), (TP + .7, (-.1, 14, .4)), (TP + 1.3, (-.25, 14.5, .15)), (TP + 2.0, (-.28, 14.5, .48)), (TP + 4, (-.28, 14.5, .50)))
        eye(c, f, pos, tg, K(t, (0, 17.5), (TP, 16.5), (TU, 17.5), (TU + 2, 19)), roll=.03 * math.sin(PI * g * 3.3) if g < 2.45 else -.05 * smooth(a / .3) * (1 - smooth((a - .8) / .5)) if a > 0 else 0, sh=.8 if not frozen else .25); M = camM(c)
        # the button, the small hand, the big hand
        kb = smooth((t - 3.05) / .18) * (1 - smooth((t - TU - .06) / .12)); bp = (.085, -.105, .47 if t > 5 else .40); B_.key(f, M @ T(bp[0], bp[1], -bp[2]) @ R(-PI / 2, 0, 0) @ R(.10, 0, .12), kb, t >= TU, jolt(abs(t - TP), .10) + jolt(abs(t - TU), .08))
        pr = lambda w: (bp[0] + .035 + .05 * (1 - w), bp[1] - (.105 if t > 5 else .062) - .32 * (1 - w), bp[2] - .050 - .12 * (1 - w), (-.20, .92, .36), (-.15, -.28, 1)); kw = smooth((t - 3.10) / .32) * (1 - smooth((t - 4.35) / .5)); aw = smooth((t - 7.75) / .85) * (1 - smooth((t - TU - .25) / .35)); aw *= 1.0 if t > TU - .25 else .93
        sw = math.sin(2 * PI * 1.65 * g); rr = (.17, -.27 - .05 * sw, .37 + .10 * sw, (-.1, .6, .9), (-1, 0, .1)); lr = (-.17, -.27 + .05 * sw, .37 - .10 * sw, (.1, .6, .9), (1, 0, .1)); air = (.30, -.30, .40, (.3, .8, .7), (-.6, -.7, .2)); aL = (-.30, -.30, .40, (-.3, .8, .7), (.6, -.7, .2))
        mixh = lambda h1, h2, w: tuple(tuple(p + (r - p) * w for p, r in zip(i, j)) if isinstance(i, tuple) else i + (j - i) * w for i, j in zip(h1, h2)); w0 = smooth((g - 2.35) / .3); kid_on = t < 5.2
        kd.key(f, c, mixh(mixh(rr, air, w0), pr(1), kw), mixh(lr, aL, w0), **(dict(fwd=.0, eye=1.66) if kid_on else dict(at=(0, -60, 0)))); ad.key(f, c, mixh((.30, -.50, .30, (.1, .7, .7), (-.6, -.7, .2)), pr(1), aw) if t < TU + .6 else mixh(air, (.30, -.55, .36, (0, .6, .8), (-1, 0, 0)), smooth((a - 1.3) / .5)), mixh((-.30, -.52, .30, (-.1, .7, .7), (.6, -.7, .2)), mixh(aL, (-.30, -.55, .36, (0, .6, .8), (1, 0, 0)), smooth((a - 1.3) / .5)), smooth(a / .4)), **(dict(at=(0, -60, 0)) if kid_on else {}))
        for m, v in ((kd, kid_on), (ad, not kid_on)):
            m.P.arm.hide_render = not v
        du.key(f, a - .93 if a > 0 else -1, (x, 14.2, -1.1), reach=(1.1, 1.0, .5), size=(.25, .6), life=1.0, span=.1, spread=(.3, .3, .05), a=.5); D2.key(f, a - 1.22 if a > 0 else -1, (.1, 13.6, -1.1), reach=(1.0, .9, .4), size=(.2, .5), life=.9, span=.08, spread=(.3, .2, .05), a=.45); CH.key(f, a if a > 0 else -1, (2.5, 9.5, 2.0), (-1.5, -2.5, 1.5), spread=1.2)
        lf.data.energy = (90 if t < TP else 90 + 40 * yr); lf.location = (pos[0] - 1.4, pos[1] - .3, pos[2] + 1.6); look(lf, (x, y, z + 1.4)); lf.keyframe_insert("location", frame=f); lf.keyframe_insert("rotation_quaternion" if lf.rotation_mode == "QUATERNION" else "rotation_euler", frame=f); lf.data.keyframe_insert("energy", frame=f)
    return fr


def run(d, T0):
    """explain later"""
    MV0[0] = .21; c = camera(11); A_ = Air("DUSK", "DUSK", sun=(-.40, 1.0, .16), e=2.9); A_.key(1, 0, 1, 2.85); cloudsea(-24, 120, 12, 170, 2, (-1.1, 1.1), y=10, hi=0); W_ = far_isles(1)
    for o in []: pass
    bridge(-10.8, 9, seed=1); rubble(18, (0, 54.1, -.2), (1.3, .3), 3); SP = Serpent(40, 1.5, ivy=90)
    PA = spline([(16, 10, -34), (11.5, 16, -10), (6.2, 21, 3.6), (0, 25, 6.4), (-6.4, 29, 3.0), (-11, 36, -9), (-5, 43, -17), (6, 48, -9), (9.0, 51, 1.5), (5, 56, 6.5), (-2, 60, 6), (-9, 64, 0), (-14, 70, -24)])
    near = lambda q: min((i * .5 for i in range(int(PA.L * 2))), key=lambda z: float(np.linalg.norm(PA(z) - A(q)))); LA, LB, LC, LD, LE, LF = [near(q) for q in ((5.2, 21.8, 4.6), (-3, 26.4, 5.6), (-10.5, 35, -7), (7, 48.5, -6), (9.0, 51.6, 2.6), (0, 59, 6.6))]
    P = ace(("relax", "fist")); TL = Tail(); ad = Me(False, ("relax", "relax")); ad.P.other("R", "fist"); ad.P.other("L", "fist"); K1, K2 = Kite("#f4e3c0", "#16a7a0"), Kite("#f4e3c0", "#e8503a"); hl = light("POINT", (0, 0, 0), (0, 0, 0), 0, "#ffc860", .05)
    L_ = [(sparkle(.15), x, y) for x, y in ((.9, 9), (.9, 10.6), (.9, 12.2), (-.9, 30), (-.9, 31.6), (-.9, 33.2), (.7, 40), (.7, 41.6))]; C1 = Chunks(22, stone(ST2, 2, moss=MOSS), (.08, .40), 3); C2 = Chunks(26, stone(ST2, 2, moss=MOSS), (.10, .5), 8); D1, D2 = Puffs(20, "#d8b8a8", 2), Puffs(22, "#d8b8a8", 5); lf = light("AREA", (-1.5, 0, 2.5), (0, 2, 1.5), 130, "#ffe0c8", 1.6)
    TR, TJ, V_ = 2.05, 9.15, 6.3
    run_y = lambda t: 0 if t < TR - .5 else V_ * .5 * (t - TR + .5) ** 2 if t < TR + .5 else V_ * (t - TR)
    YJ = run_y(TJ); OFFY = 52.6 - YJ

    def fr(f, t_):
        t = f / FPS; A_.key(f, 0, 1, 2.85 + .05 * t); moss_key(f, .21); y0 = run_y(t) + OFFY; j = max(0, t - TJ); ph = (run_y(t)) / 2.35
        for w in W_: w.key(f, t)
        go_ = smooth((t - TR + .6) / .8); bob = abs(math.sin(PI * ph * 2)) * .075 * go_ * (1 if j == 0 else 0); cz = 1.62 - .08 * go_ + bob if j == 0 else 1.55 + 2.9 * j - 2.2 * j * j
        # him: right in front of you, then running, then running backwards to have a look at you, then off the edge
        rel = K(t, (0, (-.34, 1.30)), (TR - .55, (-.34, 1.30)), (TR + .9, (-.50, 3.3)), (3.5, (-.50, 3.3)), (4.3, (-.42, 1.85)), (7.9, (-.42, 1.95)), (TJ - .1, (-.62, 3.5)), (10, (-1.0, 4.6))); ay = y0 + rel[1]; over = max(0, ay - 53.2); az = 0 if over == 0 else .50 * over - .035 * over * over
        fc = K(t, (TR - .55, 0), (TR + .05, PI - .25), (3.55, PI - .25), (4.05, .04), (7.95, .04), (8.45, -PI + .25), (10, -PI + .1)); back = smooth((t - 3.7) / .3) * (1 - smooth((t - 8.1) / .3)); pa = ph * 1.06
        r1 = sprint(pa, lean=.34); r2 = sprint(-pa, st=.40, lift=.24, lean=.02); pt = math.sin(2 * PI * 2 * t)
        st_ = dict(bend=(.18, 0, 0), footR=(-.13, .05, .085), footL=(.15, -.12, .085), handR=("c", .05, -.45, 1.46 + .03 * pt), poleR=(-.8, .2, -.7), handL=("c", .33, -.10, 1.00), poleL=(.9, .6, -.2)); pnt = dict(st_, bend=(.05, 0, -.25), handR=("c", -.40, .02, 1.72), poleR=(-1, .5, -.2))
        r2 = dict(r2, handL=("c", .30, -.16 - .05 * math.cos(2 * PI * pa), 1.16)); q = dict(r2, handR=("c", -.12, -.46, 1.16 + .03 * pt), poleR=(-.8, .3, -.7), bend=(.14, 0, r2["bend"][2] * .5)); hp = dict(r2, handR=("c", -.42, -.18, 1.58), poleR=(-.8, .5, -.9), bend=(-.04, 0, r2["bend"][2] * .5)); hang = dict(AIR, handR=("c", -.20, -.16, 2.02), poleR=(-.9, .3, -.3), handL=("c", .30, -.20, 1.05))
        ps = poses(t, (0, st_), (1.15, pnt), (TR - .15, r1), (3.75, q), (6.6, hp), (8.15, r1), (TJ + .28, hang), d=.26)
        fa = faces(t, (0, LIVID), (.75, dict(FEAR, open=.25)), (1.25, dict(LIVID, worry=.3, brow=(.4, .4), wide=.8)), (TR, dict(GLAD)), (3.9, HUH), (5.9, dict(HUH, brow=(.9, .9), open=.15)), (6.7, dict(LIVID, loud=1, wide=.1, squint=.3)), (8.2, GLAD))
        P.key(f, at=(rel[0], ay, az), face=fc, headr=K(t, (.6, (.05, 0, 0)), (.85, (-.12, 0, -.35)), (1.3, (0, 0, 0)), (3.9, (0, 0, 0)), (4.2, (.30, .05, .0)), (5.6, (.28, -.05, 0)), (6.1, (.02, .12, 0)), (7.1, (-.06, 0, 0)), (7.6, (.02, 0, .35)), (8.2, (0, 0, 0))), look=K(t, (.6, (0, 0)), (.85, (-.45, .25)), (1.25, (.1, 0)), (4.2, (.1, -.25)), (5.8, (.1, -.25)), (6.1, (.1, .05))), blink=blinks(t, (.72, 2.2, 5.85, 7.45)), **ps, **talk(fa, "run", "ace", t))
        TL.key(f, P.Hc @ Vector((.03, .10, 1.44)), (.9 * (1 - go_) + .15 + 1.5 * back, 1 - 2.2 * go_ + .75 * back, -.3 + .45 * go_ - .30 * back), t, .4 + .6 * go_); hl.location = P.hw["L"] @ Vector((.01, -.01, -.10)); hl.keyframe_insert("location", frame=f); hl.data.energy = 6 + 2 * math.sin(9 * t); hl.data.keyframe_insert("energy", frame=f)
        if f <= 1 or abs(t - 9) < 9: P.bird.scale = (1e-4,) * 3; P.bird.keyframe_insert("scale", frame=f); P.nest.rotation_euler.y = .08 + .10 * math.sin(2 * PI * pa * 2) * go_; P.nest.keyframe_insert("rotation_euler", frame=f)
        # it
        s = K(t, (0, 6), (1.35, 22), (2.1, LA), (3.0, LB), (3.9, LC), (7.3, LD), (8.1, LE), (9.2, LF), (10, LF + 9), e=lambda u: u); SP.key(f, PA, s, K(t, (1.2, .2), (2.2, .9), (3.3, .7), (3.6, .1), (7.6, .2), (8.6, .95), (9.9, .9)), ivy=1, nod=.0)
        C1.key(f, t - 2.75, (3.4, 22.5, 1.0), (-2.0, -2.5, 3.0), spread=2.2); D1.key(f, t - 2.6, (3.2, 22.5, .3), reach=(2.0, 1.8, 1.4), size=(.4, 1.1), life=1.6, span=.3, spread=(.8, 1, .3), a=.5); C2.key(f, t - 8.0, (3.6, 51.5, .6), (-2.5, -3.0, 4.0), spread=2.4); D2.key(f, t - 7.9, (3.4, 51.5, .3), reach=(2.4, 1.8, 1.6), size=(.5, 1.3), life=1.7, span=.35, spread=(.8, 1, .3), a=.5)
        for o, x, y in L_:
            hit = (x < 0 and ay > y - .2) or y0 > y - .6; put(o, T(x, y, 1.35 + .06 * math.sin(3 * t + y)) @ R(0, 0, 2 * t) @ Matrix.Scale(1e-4 if hit else 1, 4), f); o.keyframe_insert("scale", frame=f)
        yK = 57.4; g1 = smooth((t - 9.38) / .16); h = P.hw["R"] @ Vector((.02, -.01, -.08)); K1.key(f, Matrix.Translation(Vector((-1.0, yK + .2, 3.05 + .06 * math.sin(2 * t))).lerp(h, g1)) @ R(.10, .05 * math.sin(1.7 * t), 0))
        # you
        pos = (.10 + .03 * math.sin(PI * ph * 2) * go_ + .35 * smooth(j / .6), y0 + .2 * j, cz); loo = smooth((t - 4.25) / .35) * (1 - smooth((t - 6.9) / .4)); tg = Vector(K(t, (0, (-.30, y0 + 1.3, 1.62)), (.72, (-.30, y0 + 1.3, 1.60)), (1.0, (-.24, y0 + 1.3, 1.62)), (TR + .3, (-.35, y0 + 4, 1.75)), (2.9, (.1, y0 + 6, 2.5)), (3.9, (-.20, y0 + 4, 1.55)), (8.1, (-.15, y0 + 4, 1.55)), (9.0, (.25, y0 + 5, 2.0)), (10, (.3, y0 + 4, 1.8 + max(0, cz - 1.5))))); tg.z -= .34 * loo * 1.0
        eye(c, f, pos, tg, K(t, (0, 19), (TR, 19), (TR + .8, 16.5)), roll=.026 * math.sin(PI * ph * 2 + .6) * go_ * (j == 0), sh=.9); sw = math.sin(2 * PI * ph) * go_; tu = math.sin(1.6 * (t - 5.1)); w = loo
        mixh = lambda h1, h2, w: tuple(tuple(p + (r - p) * w for p, r in zip(i, j)) if isinstance(i, tuple) else i + (j - i) * w for i, j in zip(h1, h2))
        rr = (.19, -.28 - .05 * sw, .40 + .12 * sw, (-.1, .6, .9), (-1, 0, .1)); lr = (-.19, -.28 + .05 * sw, .40 - .12 * sw, (.1, .6, .9), (1, 0, .1)); sr = (.15, -.235 + .01 * sw, .40, (-.25, .95, .25), (-.5 * tu - .1, .2, -1 if tu < 0 else -.8)); sl = (-.15, -.245 - .01 * sw, .40, (.25, .95, .25), (.5 * tu + .1, .2, -1)); up = smooth((t - 1.0) / .3) * 0; gr = smooth((t - TJ - .15) / .55); bar = lambda sd: (sd * .125, .150, .325, (0, 1, .08), (0, 0, 1)); rest = lambda sd: (sd * .30, -.62, .30, (0, .5, .8), (-sd, 0, 0)); plead = lambda sd: (sd * .20, -.27 + .01 * pt, .40, (-sd * .15, .93, .30), (-sd * .25, -.2, 1)); pl = smooth((t - .0) / .2) * (1 - smooth((t - 1.35) / .4))
        H_ = lambda sd, a, b: mixh(mixh(mixh(mixh(rest(sd), plead(sd), pl), a, go_), b, w), bar(sd), gr); ad.key(f, c, H_(1, rr, sr), H_(-1, lr, sl), fwd=-.10 + .16 * gr); ad.P.swap("R", gr > .8, f); ad.P.swap("L", gr > .8, f)
        g2 = smooth((t - 9.52) / .16); b2 = camM(c) @ Vector((0, .235, -.36)); K2.key(f, Matrix.Translation(Vector((.45, yK - .2, 2.95 + .06 * math.sin(2 * t + 1))).lerp(b2, g2)) @ R(.10, .05 * math.sin(1.9 * t), 0))
        lf.location = (pos[0] - 1.3, pos[1] + .1, pos[2] + 1.2); look(lf, (rel[0], ay, az + 1.4)); lf.keyframe_insert("location", frame=f); lf.keyframe_insert("rotation_quaternion" if lf.rotation_mode == "QUATERNION" else "rotation_euler", frame=f)
    return fr


def fly(d, T0):
    """nineteen years, in the middle of a jump"""
    MV0[0] = .21; c = camera(11); A_ = Air("DUSK", "LATE", sun=(-.34, 1.0, .14), e=3.0, e2=2.7); cloudsea(-26, 150, 6, 190, 2, (-1.15, 1.15), y=20, hi=0); W_ = []
    for k, (x, y, z, r, fa_) in enumerate(((-15, 34, -3, 7, 1), (13, 44, -8, 8, 0), (-17, 74, 4, 9, 1), (16, 92, 1, 9, 1), (-15, 122, -7, 8, 0), (-34, 150, 8, 15, 1), (36, 165, 6, 17, 1), (-60, 210, 14, 22, 0), (62, 220, 16, 24, 1))):
        w = isle((x, y, z), r, k, 7, k % 3 == 0, (-PI / 2 + .5 * (1 if x < 0 else -1), r * .26, 24) if fa_ else None)[1]
        if w: W_.append(w)
    for k, (x, y, z, r) in enumerate(((4.5, 27, 7.5, 1.3), (-6, 58, 8, 1.6), (6.5, 70, -6, 1.5), (-4, 104, -7, 1.7), (7, 118, 8, 1.4))): isle((x, y, z), r, k, 1, False)
    m, m2 = stone(ST, 1.6, moss=MOSS), stone(ST2, 1.6, moss=MOSS)  # a gate nobody uses any more
    for s_ in (-1, 1):
        for j in range(9): cube((s_ * 5.6 + .15 * ((j * 7) % 3 - 1), 58, -13 + 2.3 * j), (2.6, 2.8, 2.25), (m, m2)[j % 2], .12, (0, 0, .05 * ((j * 5) % 3 - 1)))
    for j in range(7): cube((-6.0 + 2.0 * j, 58, 8.6 + .9 * math.sin(PI * (j + .5) / 7)), (1.95, 3.0, 2.3), (m2, m)[j % 2], .12, (0, (j - 3) * -.10, 0))
    isle((0, 184, 15), 16, 2, 14, True); G_ = [Falls((x, 167.6 + .5 * abs(x) * .3, 14.6), -PI / 2, 6.5, 52, fade=False) for x in (-15, -9, -3, 3, 9, 15)]
    SP = Serpent(36, 1.9, ivy=90); V_ = 13.6; PA = spline([(16, 60, -50), (14, 84, -32), (10, 100, -12), (6.6, 113, -1.5), (4.6, 125, 1.2), (3.6, 136, 1.0), (1.6, 147, 2.6), (-3.5, 157, 3.0), (-9, 163, -4), (-13, 168, -22), (-14, 170, -60)])
    P = ace(("fist", "fist")); TL = Tail(L=1.3); ad = Me(False, ("fist", "fist")); K1, K2 = Kite("#f4e3c0", "#16a7a0"), Kite("#f4e3c0", "#e8503a"); hl = light("POINT", (0, 0, 0), (0, 0, 0), 0, "#ffc860", .05); lf = light("AREA", (0, 0, 0), (0, 2, 0), 190, "#ffe0c8", 1.8); MT = Puffs(16, "#ffffff", 4); WP = Puffs(20, "#ffffff", 9)
    L_ = [(sparkle(.24), 8.2 * math.sin(k * .55) * .22, 24 + 2.6 * k) for k in range(8)] + [(sparkle(.20), 4.2 + .2 * k, 82 + 2.6 * k) for k in range(6)]; near = lambda q: min((i * .5 for i in range(int(PA.L * 2))), key=lambda z: float(np.linalg.norm(PA(z) - A(q)))); LA, LB = near((6.6, 113, -1.5)), near((3.6, 136, 1.0))
    py = lambda t: V_ * t + 2.0; px = lambda t: 2.1 * math.sin(.95 * t - .5) * (1 - .55 * smooth((t - 6.2) / 1.2)) + .4; pz = lambda t: K(t, (0, 2.6), (1.5, -4.2), (3.3, .6), (4.6, .4), (6.5, 1.8), (9, .2), (12, -1.0))

    def fr(f, t_):
        t = f / FPS; A_.key(f, smooth(t / 12), 1, 3.35 + .05 * t); moss_key(f, .21)
        for w in W_ + G_: w.key(f, t)
        vx, vz = (px(t + .1) - px(t - .1)) / .2, (pz(t + .1) - pz(t - .1)) / .2; bank = -.11 * (px(t + .25) - 2 * px(t) + px(t - .25)) / .0625 * .25 - .06 * vx
        pos = Vector((px(t), py(t), pz(t))); slip = smooth((t - 7.95) / .2) * (1 - smooth((t - 10.3) / .5)); wob_ = .05 * math.sin(2.3 * t)
        # him, on the next kite, holding on with one hand
        t2 = t + .10; rel = K(t, (0, (-.75, 4.3, .2)), (1.1, (-.78, 2.9, .05)), (4.0, (-.72, 2.75, .05)), (6.0, (-.62, 2.35, .0)), (7.6, (-.66, 2.5, .05)), (8.1, (-.60, 2.9, -.28)), (10.2, (-.72, 2.9, -.10)), (12, (-.5, 3.6, .1)))
        bar = Vector((px(t2) + rel[0], py(t) + rel[1], pz(t2) + rel[2] + .62)); kb_ = bank * 1.1 + wob_ + .42 * slip * math.sin(7 * t) * math.exp(-1.2 * max(0, t - 8)); KM = Matrix.Translation(bar) @ R(-.05 - .06 * vz / 6, kb_, -.06 * vx); hp = KM @ Vector((.02, 0, 0))
        sw = .16 * math.sin(2.6 * t) + .5 * slip * math.sin(6.2 * (t - 8)); fc = PI + K(t, (0, -.3), (.9, -2.55), (3.9, -2.75), (7.6, -2.75), (8.2, -2.35), (10.9, -2.75), (11.3, -.6)) + .10 * math.sin(1.7 * t)
        base = Matrix.Translation(hp) @ R(.10 * math.sin(2.1 * t) + .25 * slip, sw * .55, 0) @ R(0, 0, fc) @ T(.19, .12, -2.04); kick = .14 * math.sin(5.2 * t) * (1 + 1.6 * slip)
        ps = dict(handR=tuple(hp + Vector((0, 0, -.075))), poleR=(-.9, .3, -.5), rotR=hand_m("R", (0, 0, 1), base.to_3x3() @ Vector((.0, -1, 0))), footR=(-.14, .18 + kick, .30), footL=(.13, .10 - kick, .18), fpR=.6, fpL=.5, **poses(t, (0, dict(handL=("c", .26, -.26, 1.12), poleL=(.9, .5, -.5))), (1.3, dict(handL=("c", .34, -.34, 1.30), poleL=(.9, .4, -.6))), (4.3, dict(handL=("c", .20, -.25, 1.14), poleL=(.9, .5, -.5))), (9.2, dict(handL=("c", .20, -.42, 1.40), poleL=(.9, .3, -.8))), (11, dict(handL=("c", .20, -.25, 1.14), poleL=(.9, .5, -.5)))))
        fa = faces(t, (0, GLAD), (1.2, dict(LIVID, worry=-.4, brow=(.2, .2))), (3.0, dict(LIVID)), (3.95, dict(brow=(-.3, .2), press=.3)), (5.6, dict(DEADPAN)), (7.35, dict(smile=.35, brow=(.2, .2))), (7.9, dict(FEAR, open=.5)), (9.1, dict(GLAD, worry=.5, loud=1)), (10.9, GLAD))
        P.key(f, base=base, headr=K(t, (1.2, (.05, 0, 0)), (1.6, (-.05, .08, 0)), (2.6, (.05, -.08, .1)), (4.5, (.0, 0, 0)), (5.9, (.0, .0, 0)), (7.0, (.02, 0, 0)), (7.9, (-.1, 0, -.35)), (9.1, (0, .10, 0))), look=K(t, (4.4, (0, 0)), (4.7, (0, .36)), (5.5, (0, .36)), (5.8, (0, 0)), (7.8, (0, 0)), (8.0, (-.35, 0)), (9.0, (0, 0))), blink=blinks(t, (.9, 3.9, 5.75, 7.2, 9.05)), **ps, **talk(fa, "fly", "ace", t))
        gp = P.hw["R"] @ Vector((.02, -.01, -.085)) - KM.to_3x3() @ Vector((.02, 0, 0)); K1.key(f, Matrix.Translation(gp) @ KM.to_3x3().to_4x4())  # the bar is wherever his fist is
        TL.key(f, P.Hc @ Vector((.05, .09, 1.44)), (.85, -1, -.05), t, 1.0); hl.location = P.hw["L"] @ Vector((.01, -.01, -.10)); hl.keyframe_insert("location", frame=f); hl.data.energy = 6 + 2 * math.sin(9 * t) + 6 * slip; hl.data.keyframe_insert("energy", frame=f)
        bd = smooth((t - 4.75) / .16); hd = smooth((t - 7.75) / .12) * (1 - smooth((t - 10.6) / .2)); sus = max(1e-3, bd); P.bird.scale = (sus,) * 3; P.bird.location = (.012, .030, .120 + .050 * bd * (1 - .7 * hd) + .006 * math.sin(11 * t)); P.bird.rotation_euler.z = K(t, (4.9, 0), (5.1, .5), (5.5, -.5), (5.9, 0), (6.9, 0), (7.05, -.3))
        for ch in ("scale", "location", "rotation_euler"): P.bird.keyframe_insert(ch, frame=f)
        # it
        s = K(t, (0, 0), (5.6, LA - 44), (7.55, LA), (9.2, LB - 1), (10.1, LB + 12), (12, LB + 46), e=lambda u: u); SP.key(f, PA, s, K(t, (6.6, .3), (7.6, .95), (8.9, .75), (9.5, 1.0), (9.72, .05), (11, .3)), ivy=1, look_=tuple(pos + Vector((-.4, 3.2, .2))) if 7.4 < t < 9.7 else None)
        for o, x, y in L_:
            hit = pos.y > y - 1.2; tt = (y - 2) / V_; put(o, T(px(tt) + x * .5 + 1.15, y, pz(tt) + .1 + .1 * math.sin(3 * t + y)) @ R(0, 0, 2 * t) @ Matrix.Scale(1e-4 if hit else 1, 4), f); o.keyframe_insert("scale", frame=f)
        # you
        tg = pos + Vector(K(t, (0, (-.1, 4, -1.0)), (.9, (-.25, 3.4, -.55)), (1.6, (-.25, 3.0, -.10)), (3.2, (.10, 3.0, .0)), (4.1, (-.10, 3.0, .02)), (4.7, (-.60, 2.75, .10)), (6.0, (-.52, 2.6, .08)), (6.9, (-.40, 2.5, .06)), (7.5, (.05, 3.2, -.05)), (8.0, (.25, 3.2, -.12)), (9.6, (.05, 3.2, -.10)), (10.6, (-.08, 3.4, .10)), (12, (0, 4, .2)))); buf = jolt(abs(t - 7.7), .25) * .02
        eye(c, f, pos + Vector((buf * math.sin(50 * t), 0, buf * math.cos(43 * t))), tg, K(t, (0, 15.5), (1.5, 17), (4.0, 16.5), (4.8, 27), (6.8, 29), (7.45, 16.5), (12, 15)), roll=bank * .8 + .5 * wob_, sh=1.3); M = camM(c); bm = M @ T(0, .262, -.46) @ R(PI / 2, 0, 0) @ R(0, -bank * .2, 0)
        K2.key(f, Matrix.Translation(M @ Vector((0, .235, -.36))) @ R(0, bank * .8, 0) @ R(.06, 0, 0)); g_ = lambda sd: (sd * .125, .150, .325, (0, 1, .08), (0, 0, 1)); ad.key(f, c, g_(1), g_(-1), fwd=.06)
        lf.location = pos + Vector((.9, .6, 1.0)); look(lf, tuple(bar + Vector((0, 0, -.9)))); lf.keyframe_insert("location", frame=f); lf.keyframe_insert("rotation_quaternion" if lf.rotation_mode == "QUATERNION" else "rotation_euler", frame=f)
        WP.key(f, t - 10.9, (pos.x, 165.5, -2), reach=(3.5, 1.5, 3), size=(1.6, 3.6), life=2.4, span=.6, spread=(5, 1.5, 3), a=.8); MT.key(f, t - 7.0, (6.5, 113, -18), reach=(5, 4, 5), size=(2, 5), life=2.6, span=.3, spread=(2, 2, .5), a=.8)
    return fr


DOOR = Vector((.55, 6.6, 0))


def doorway():
    """a kitchen door, standing on nothing. the light is on. two places are laid"""
    x, y = DOOR.x, DOOR.y; w = pbr("#f6ead2", .6); wal = pbr("#f0c98a", .85); fl = wood("#a86a3a", .5, 6); tb = wood("#8f5a30", .45, 6); P = []
    P += jamb()
    P += [cube((x, y + 2.9, 1.2), (3.5, .08, 2.8), wal, 0), cube((x - 1.7, y + 1.5, 1.2), (.08, 2.9, 2.8), wal, 0), cube((x + 1.7, y + 1.5, 1.2), (.08, 2.9, 2.8), wal, 0), cube((x, y + 1.5, -.05), (3.5, 2.9, .08), fl, 0), cube((x, y + 1.5, 2.60), (3.5, 2.9, .08), wal, 0), cube((x, y + .13, 2.46), (3.5, .06, .34), wal, 0)] + [cube((x + s_ * 1.19, y + .13, 1.2), (1.03, .06, 2.8), wal, 0) for s_ in (-1, 1)]
    cl = pbr("#f3ead8", .9); rd = pbr("#d9523c", .9); P += [cube((x + .02, y + 1.55, .49), (1.32, .82, .59), cl, .03)] + [cube((x + .02, y + 1.137, z_), (1.325, .004, .035), rd, 0) for z_ in (.25, .33)]
    P += [cube((x + .02, y + 1.55, .74), (1.25, .75, .06), tb, .02)] + [cube((x + .02 + sx * .54, y + 1.55 + sy * .30, .36), (.07, .07, .72), tb, .01) for sx in (-1, 1) for sy in (-1, 1)]
    for dx, dy in ((-.22, -.20), (.22, .20)):
        b = lathe([(0, 0), (.05, .0), (.085, .03), (.105, .065), (.095, .065), (.075, .035), (0, .012)], pbr("#3f8fb8", .3, coat=.6), seg=26); b.location = (x + dx, y + 1.55 + dy, .775); s2 = lathe([(0, .0), (.088, .0)], pbr("#d9782c", .5), seg=22); s2.location = (x + dx, y + 1.55 + dy, .825); P += [b, s2]
    for z in (.45, .75): P.append(cube((x - .42, y + .80, z), (.34, .03, .07), tb, .01))
    P += [cube((x - .42, y + .96, .44), (.36, .34, .04), tb, .01)] + [cyl((x - .42 + sx * .15, y + .96 + sy * .14, .44), (x - .42 + sx * .15, y + .96 + sy * .14, 0), .018, tb, 8) for sx in (-1, 1) for sy in (-1, 1)] + [cyl((x - .42 + sx * .15, y + .81, .44), (x - .42 + sx * .15, y + .80, .82), .018, tb, 8) for sx in (-1, 1)]
    P += [cube((x + .95, y + 2.82, 1.45), (.72, .05, .62), pbr("#ffffff", .6), .01), cube((x + .95, y + 2.79, 1.45), (.60, .03, .50), glow("#2c3f78", .5), 0), cyl((x, y + 1.55, 2.56), (x, y + 1.55, 2.12), .008, pbr("#3a2a1a", .5), 8), lathe([(.03, .14), (.07, .12), (.20, .0), (.19, .0), (.06, .11)], pbr("#d9482c", .5), (x, y + 1.55, 1.98), 30)]
    P[-1].visible_shadow = False; q = ell_(.055, glow("#ffe0a0", 14)); q.location = (x, y + 1.55, 2.0); P.append(q)
    for k, (sx, c) in enumerate(((-.9, "#e8842e"), (-.62, "#5f9a4a"), (-1.2, "#3f7fb0"))): P.append(cube((x + sx, y + 2.82, 1.5 + .12 * (k % 2)), (.22, .03, .28), pbr(c, .8), .004))  # drawings on the wall
    L1 = light("POINT", (x, y + 1.45, 1.80), (0, 0, 0), 62, "#ffc880", .30); light("AREA", (x - .35, y + .75, 1.45), (x + .30, y + 2.1, 1.22), 16, "#ffe6c4", .6); L2 = light("AREA", (x, y + .45, 1.5), (x, y - 3, .6), 110, "#ffb860", 1.1, 2.0); return P, L1, L2


def jamb():
    x, y = DOOR.x, DOOR.y; w = pbr("#f6ead2", .6); P = [cube((x + s_ * .60, y, 1.10), (.16, .22, 2.36), w, .02) for s_ in (-1, 1)]
    return P + [cube((x, y, 2.30), (1.52, .26, .18), w, .02), cube((x, y + .02, .0), (1.36, .30, .08), w, .01)]


def bank():
    """the cloud it stands in: one soft heap with a room-shaped hole. (a handle to lift it by)"""
    r = np.random.default_rng(8); Q = []
    for _ in range(190):
        a = (0, 0, 0, 1, 2, 3, 4)[r.integers(0, 7)]; u, v = r.uniform(-1, 1), r.uniform(0, 1)
        c = ((u * 2.0, -.16 + .34 * r.uniform(), -.5 + 3.5 * v), (-1.95, .5 + 2.6 * v, -.3 + 1.6 * (u + 1)), (1.95, .5 + 2.6 * v, -.3 + 1.6 * (u + 1)), (u * 1.9, .5 + 2.5 * v, 2.85), (u * 2.2, .3 + .7 * v, -.55))[a]; Q.append((np.array(c), r.uniform(.26, .56)))
    Q += [(np.array((s_ * x_, .02 + .05 * r.normal(), z_ + .1 * r.normal())), r.uniform(.40, .52)) for s_ in (-1, 1) for x_ in (1.0, 1.5, 1.95) for z_ in np.arange(-.2, 2.9, .5)] + [(np.array((x_, .0, 2.72 + .05 * r.normal())), .42) for x_ in np.arange(-1.2, 1.3, .4)]

    def f(p):
        d = np.full(len(p), 9.0)
        for c, q in Q: d = smin(d, length(p - c) - q, .035)
        d = d - .05 * fbm(p, 3.5, 3, 4); hole = np.maximum(np.maximum(np.abs(p[:, 0]) - .69, np.abs(p[:, 2] - 1.15) - 1.28), p[:, 1] - 1.2); room = np.maximum(np.maximum(np.abs(p[:, 0]) - 1.72, np.abs(p[:, 2] - 1.25) - 1.40), np.abs(p[:, 1] - 1.58) - 1.46); return smax(smax(d, -hole, .08), -room, .02)
    v, t_, _ = mesh("bank6", f, (-3.0, -.9, -1.6), (3.0, 4.0, 4.0), .05); o = meshobj("bank", v, t_, cloud_bases("#fff2ec", "#ffc8b0", .10)[0].data.materials[0]); o.location = DOOR; return o


def pane():
    """light with a door in front of it: key(f, how much)"""
    o = cube((DOOR.x, DOOR.y + .03, 1.1), (1.10, .03, 2.24), glow("#ffe0a0", 5), 0); o.visible_shadow = False; m = bpy.data.materials.new("pane"); m.use_nodes = True; N = m.node_tree; N.nodes.clear(); e, t_, x, u, v = (N.nodes.new(k) for k in ("ShaderNodeEmission", "ShaderNodeBsdfTransparent", "ShaderNodeMixShader", "ShaderNodeOutputMaterial", "ShaderNodeValue")); e.inputs[0].default_value = (1, .74, .36, 1); e.inputs[1].default_value = 2.2
    for a, b in ((v.outputs[0], x.inputs[0]), (t_.outputs[0], x.inputs[1]), (e.outputs[0], x.inputs[2]), (x.outputs[0], u.inputs[0])): N.links.new(a, b)
    o.data.materials.clear(); o.data.materials.append(m)

    def key(f, k): v.outputs[0].default_value = k; v.outputs[0].keyframe_insert("default_value", frame=f)
    return o, key


def mother():
    S = F.spec(name="mother3", skin="#eab08a", w=1.04, jaw=1.03, chin=.84, fat=.95, cheek=.55, nose=.60, nose_w=.95, lips=1.15, lipc="#b04a44", iris="#5a3a22", brow="#5a3218", brow_w=.9, flush=.9, neck=.80, eye_r=.0262, bags=0)
    P = Ace_(S, dict(top="#777", mat=linen("#3f8f86"), pants="#4a3a44", shoe="#3a2418", loose=.96, hem=.55), F.mane(n=760, L=.105, wild=.03), "#4a2814", s=.95, hs=1.13, hands=("relax", "relax"), pockets=False); neckcloth(P, "#f4d98a"); return P


def ledge(gap=0.0):
    """the edge of everything, and a pool behind it. gap: how much of the lip has crumbled away under his knees"""
    m, m2 = stone(ST, 1.6, moss=MOSS), stone(ST2, 1.6, moss=MOSS); r = np.random.default_rng(3)
    for k in range(11): g = gap * (k == 4); cube((-4.6 + k * .92 + .1, -.42 + r.uniform(-.02, .02) - g / 2, -.16), (.88, .98 - g, .34), (m, m2)[k % 2], .05, (r.uniform(-.01, .01), 0, 0))
    for k in range(9): cube((-5 + k * 1.25, -1.5, -.20), (1.2, 1.15, .34), (m2, m)[k % 2], .05)
    for j in range(4):
        for k in range(7): g = gap * (k == 2 or (k == 3 and j % 2 == 0)); cube((-4.4 + k * 1.5 + .7 * (j % 2), -.50 + .05 * (j % 2) - g / 2, -.60 - .55 * j), (1.46, 1.0 - g, .53), (m, m2)[(j + k) % 2], .07)
    for k in range(26):
        x = r.uniform(-4, 4); x = x if abs(x + .4) > 1.1 else x + 2.4; o = dup(base_("tuft", tuft), (x, -.05 - r.uniform(0, .5), 0.0), (0, 0, r.uniform(0, 6)), r.uniform(.7, 1.5))


def tuft():
    P = [cyl((0, 0, 0), (.05 * math.cos(a), .05 * math.sin(a), .13), .007, pbr("#6fae3c", .8, var=.3), 5, r2=.001) for a in np.linspace(0, 5.5, 8)]; q = ell_(.014, pbr("#fff0a0", .7)); q.location = (0, 0, .135); return join(P + [q], "tuft")


SEAT = dict(hip=(0, .0, -.455), footR=(-.13, -.44, .02), footL=(.14, -.46, .04))


def evening(c):
    A_ = Air("LATE", "LATE", sun=(.10, 1.0, .115), e=2.5); cloudsea(-22, 150, 14, 190, 5, (-1.2, 1.2), hi=0, c="#fff2ec", e="#ffc8b0"); W_ = []
    for k, (x, y, z, r, fa_) in enumerate(((-26, 60, -6, 11, 1), (30, 74, -2, 13, 1), (-52, 120, 6, 18, 0), (58, 140, 8, 20, 1), (-8, 170, -8, 15, 0))):
        w = isle((x, y, z), r, k + 2, 8, k == 1, (-PI / 2 + .4 * (1 if x < 0 else -1), r * .24, 24) if fa_ else None)[1]
        if w: W_.append(w)
    SP = Serpent(30, 1.5, ivy=40); a = lambda q: (-10.5 + 9.0 * math.cos(q / 9.0 + 2.2), 40 + 7.0 * math.sin(q / 9.0 + 2.2), -11.5 + .9 * math.sin(q / 5.5)); return A_, W_, SP, a


def sit(d, T0):
    """how was dinner"""
    MV0[0] = .20; c = camera(7); A_, W_, SP, PA = evening(c); ledge(.27); P = ace(("relax", "fist")); P.other("L", "offer"); TL = Tail(L=.55); ad = Me(False, ("relax", "offer")); MT = Motes(34, ((-3, .5, -.5), (3, 7, 3)), "#ffd9a0", (.006, .013), 4, 3, (.05, 0, .08)); WP = Puffs(16, "#fff6f0", 9)
    hl = light("POINT", (0, 0, 0), (0, 0, 0), 0, "#ffc860", .04); orb = ell_(1.0, glow("#ffbe4a", 3.2)); orb.visible_shadow = False; lf = light("AREA", (-.1, .9, 1.3), (-.9, -.3, .9), 62, "#ffd9ac", 1.1); lk_ = light("AREA", (1.8, -1.6, 1.7), (-.6, -.2, .7), 26, "#a9b4ff", 1.2)
    r = np.random.default_rng(6); sb = ell_(1.0, glow("#ffb640", 3.6)); sb.visible_shadow = False; NV = 64; V_ = [(sb if i == 0 else dup(sb), r.uniform(0, 1), r.normal(0, 1, 3), r.uniform(0, 6.28), r.uniform(.7, 1.3)) for i in range(NV)]
    tO = when("sit", "a10", 17.2) + 1.9; tM = when("sit", "m2b", tO + .7); gl, gk = pane(); JB = bundle(jamb(), "jamb"); BK = bank(); dl = light("AREA", (DOOR.x, DOOR.y - .2, 1.1), (DOOR.x, 0, .6), 0, "#ffc070", 1.2, 2.0)
    t8, t5, t6, t9, t7, t10 = (when("sit", k, v) for k, v in (("a8", 2.6), ("y5", 5.6), ("y6", 8.7), ("a9", 12.3), ("y7", 16.0), ("a10", 17.2)))

    def fr(f, t_):
        t = f / FPS; A_.key(f, 0, 1, 1.2 + .012 * t); moss_key(f, .20); MT.key(f)
        for w in W_: w.key(f, t)
        if f % 4 == 0 or f < 2: SP.key(f, PA, 21 + .10 * math.sin(.9 * t), 0, ivy=1, light_=0)
        g1 = smooth((t - t10 + .1) / .7); op = t >= tO; ol = smooth((t - tO) / .35); sent = smooth((t - tM - .2) / 2.6)
        # him
        at = (-.98, -.36, -.47); fc = PI - .62; hd = K(t, (0, (.05, 0, .25)), (1.9, (.05, 0, .25)), (2.35, (.02, .05, -.62)), (t5 + .9, (.02, .06, -.62)), (t6 + .6, (.03, .12, -.58)), (t9 - 1.2, (.06, .05, -.15)), (t9 - .2, (.20, .04, -.12)), (t9 + 1.7, (.18, .04, -.20)), (t9 + 2.3, (.03, .08, -.62)), (t10 + .2, (.03, .08, -.62)), (t10 + .9, (.16, .05, -.45)), (t10 + 1.6, (.02, .09, -.64)), (tM + .5, (.02, .08, -.60)), (tM + 1.8, (-.05, .02, -.05)))
        gv = dict(handL=("c", -.13, -.46, 1.30), poleL=(.7, .1, -.9), bend=(.16, 0, -.20)); ho = dict(handL=("c", .10, -.30, 1.02), poleL=(.9, .2, -.6), bend=(.12, 0, -.05)); rs = dict(handL=("c", .20, -.27, .93), poleL=(.9, .4, -.5), bend=(.08, .02, -.14))
        ps = poses(t, (0, rs), (t9 - 1.1, ho), (t10 - .1, gv), d=.7); kk = .05 * math.sin(1.5 * t)
        fa = faces(t, (0, dict(smile=.25, brow=(.1, .1), open=.12)), (1.0, dict(KIND, smile=.2)), (2.3, dict(smile=.50, grin=.15, brow=(.25, .05))), (t5 + .3, dict(smile=.28, brow=(.2, .2), worry=.2)), (t5 + 1.6, dict(KIND, smile=.08, worry=.6)), (t6 + 1.4, dict(worry=.95, brow=(.25, .25), press=.25, frown=.10)), (t9 - .2, dict(KIND, smile=.15, worry=.7)), (t10 - .2, TENDER), (tO + .2, dict(TENDER, smile=.5, brow=(.35, .35))))
        kw = dict(at=at, face=fc, **{**SEAT, "footR": (-.14, -.42 + kk, .03), "footL": (.13, -.45 - kk, .05)}, **ps, handR=("c", -.36, .12, .86), poleR=(-.8, .9, .1), headr=hd, look=K(t, (2.2, (0, 0)), (2.5, (-.08, .02)), (t9 - .8, (-.02, -.05)), (t9 - .2, (.05, -.30)), (t9 + 1.6, (.0, -.25)), (t9 + 2.2, (-.08, .02)), (t10 + .5, (-.02, -.28)), (t10 + 1.3, (-.08, .02))), blink=blinks(t, (.8, 2.2, 4.4, 6.9, 9.6, 11.1, 13.6, 15.3, t10 + .1, 20.1, 21.9)), **talk(fa, "sit", "ace", t))
        P.key(f, **kw)
        if g1 > 0: q0, q1 = P.hw["L"].to_quaternion(), hand_m("L", (.80, .42, .12), (.10, -.12, 1)).to_quaternion(); P.key(f, **kw, rotL=q0.slerp(q1, g1).to_matrix())
        TL.key(f, P.Hc @ Vector((.0, .10, 1.43)), (-.35, -.25, -1), .5 * t, .22); P.swap("L", op, f); P.bird.scale = (1, 1, 1); P.bird.location = (.012, .030, .158 + .003 * math.sin(2.2 * t)); P.bird.rotation_euler = (.10 * math.sin(.7 * t), 0, K(t, (0, .4), (3, .4), (3.3, -.5), (9, -.5), (9.3, .3), (15, .3), (15.3, -.6)))
        for ch in ("scale", "location", "rotation_euler"): P.bird.keyframe_insert(ch, frame=f)
        hc = P.hw["L"] @ Vector((-.030, -.012, -.085)) if op else P.hw["L"] @ Vector((-.01, -.01, -.08)); q = (.006 + .022 * ol * (1 + .08 * math.sin(7 * t))) * (1 - .75 * sent); orb.location = hc + Vector((0, 0, .030 * ol)); orb.scale = (q,) * 3; orb.keyframe_insert("location", frame=f); orb.keyframe_insert("scale", frame=f); hl.location = orb.location + Vector((0, 0, .05)); hl.keyframe_insert("location", frame=f); hl.data.energy = (1.5 + .4 * math.sin(5 * t) + 9 * ol) * (1 - .6 * sent); hl.data.keyframe_insert("energy", frame=f)
        # her voice, going home
        for i, (o, u, n, w, k) in enumerate(V_):
            a = t - tM - .1 - 2.1 * u; z = a / 1.7
            if a <= 0 or z >= 1: p, sc = Vector((0, 0, -60)), 1e-4
            else:
                e = smooth(z); p = Vector(orb.location).lerp(DOOR + Vector((n[0] * .22, 0, 1.1 + .45 * n[1])), e) + Vector((.28 * math.sin(3 * z * PI + w) * math.sin(PI * z), 0, .55 * math.sin(PI * z) + .18 * math.cos(4 * z * PI + w) * math.sin(PI * z))); sc = .011 * k * min(1, z * 8) * (1 + .8 * e)
            o.location = p; o.scale = (sc,) * 3; o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)
        dv = smooth((t - tM - 1.0) / 1.2); bk = smooth((t - tM + .2) / 2.0); lw = -4.5 * (1 - bk) if bk > 0 else -60; BK.location.z = lw; BK.keyframe_insert("location", frame=f); JB.location.z = lw; JB.keyframe_insert("location", frame=f); gl.location.z = 1.1 + lw; gl.keyframe_insert("location", frame=f); gk(f, dv); dl.data.energy = 90 * dv; dl.data.keyframe_insert("energy", frame=f)
        # you
        e0 = Vector((.10, -.30, .80 + .004 * math.sin(1.4 * t))); S_ = Vector((.12, 6, .70)); H_ = Vector((-.90, -.02 - .25, .88)); DN = Vector((.04, .30, .16)); fo = K(t, (0, 5), (1.7, 5), (2.3, 1.0), (t5 + .4, 1.0), (t5 + 1.1, .5), (t6 - .3, .5), (t6 + .5, 5), (t9 - .9, 5), (t9 - .3, 1.0), (tM + 1.0, 1.0), (tM + 1.9, 6.5))
        ac = H_ + Vector((.03, 0, -.08)); tg = Vector(K(t, (0, tuple(S_ + Vector((0, 0, .1)))), (1.6, tuple(S_)), (2.45, tuple(ac)), (t5 + .2, tuple(ac)), (t5 + 1.15, tuple(DN)), (t6 - .2, tuple(DN)), (t6 + .9, tuple(S_ + Vector((.2, 0, .1)))), (t9 - 1.0, tuple(S_ + Vector((.2, 0, .12)))), (t9 - .2, tuple(ac)), (t10 + .4, tuple(ac + Vector((.02, 0, -.02)))), (tO - .3, tuple(ac + Vector((.10, .02, -.20)))), (tM + .9, tuple(ac + Vector((.10, .02, -.18)))), (tM + 2.1, tuple(DOOR + Vector((-.1, 0, 1.0))))))
        eye(c, f, e0, tg, K(t, (0, 19), (1.6, 19), (2.5, 25), (t5 + .2, 26), (t5 + 1.2, 19), (t6 + 1, 21), (t9 - 1, 22), (t9 - .2, 26), (t10 + .3, 25), (tO - .3, 20), (tM + .8, 21), (tM + 2.1, 22)), sh=.55, focus=fo); hm = lambda sd: (Vector((.10 + sd * .10, .03, .10)))
        br = smooth((t - t5 - .7) / .6) * (1 - smooth((t - t9 + 1.2) / .6)); tk = 0.0; wl = Vector((.02, .17, .24)); rest = {sd: Vector((.10 + sd * .17, .16, .19)) for sd in (-1, 1)}; pR = rest[1].lerp(Vector((.055, .185, .268)), br); pL = rest[-1].lerp(wl, br).lerp(Vector((-.43, .02, .50)), tk)
        rub = .012 * math.sin(3.1 * t) * br
        ad.P.key(f, at=(.10, -.40, -.47), face=PI, **{**SEAT, "footR": (-.12, -.45 - .05 * math.sin(1.3 * t + 1), .05), "footL": (.13, -.43 + .05 * math.sin(1.3 * t + 1), .05)}, handR=pR + Vector((rub, 0, 0)), rotR=hand_m("R", Vector((-.25, 1, -.25)).lerp(Vector((-.95, .25, -.12)), br), Vector((0, -.2, -1))), poleR=(-.9, .3, -.4), handL=pL, rotL=hand_m("L", Vector((.2, 1, -.25)).lerp(Vector((.35, .9, .05)), br).lerp(Vector((-.9, .35, .05)), tk), Vector((0, -.2, -1)).lerp(Vector((.1, -.1, 1)), max(br * .0, tk))), poleL=(.9, .3, -.4))
        WP.key(f, t + .5, (0, 1.5, .8), reach=(3, 1, 2), size=(.8, 1.8), life=1.9, span=.5, spread=(2, .5, 1), a=.55)
    return fr


def door(d, T0):
    """it's getting cold"""
    MV0[0] = .20; c = camera(7); A_, W_, SP, PA = evening(c); ledge(); D_, L1, L2 = doorway(); P = ace(("relax", "relax")); TL = Tail(L=.9); M_ = mother(); ad, kd = Me(False, ("offer", "relax")), Me(True, ("offer", "relax")); MT = Motes(40, ((-3, .5, -.5), (3, 7, 3)), "#ffd9a0", (.006, .013), 4, 3, (.05, .1, .08)); m = stone(ST, 1.6, moss=MOSS)
    gl, gk = pane(); BK = bank(); ST_ = [cube((.10 + .09 * k + .10 * math.sin(2.3 * k), .55 + .80 * k, -.14), (1.15 - .05 * (k % 2), .66, .22), m, .06, (0, 0, .06 * math.sin(3 * k))) for k in range(8)]; lf = light("AREA", (.5, 1.1, 1.7), (-.95, -.35, 1.4), 62, "#ffd9ac", 1.0); ST0 = [Vector(o.location) for o in ST_]; ty = when("door", "y8", 5.9); TS = 5.55

    def fr(f, t_):
        t = f / FPS; t0 = SH["sit"]["frames"] / FPS; gk(f, 1 - smooth((t - .15) / 1.3)); A_.key(f, 0, 1, 1.2 + .012 * (t + t0)); moss_key(f, .20); MT.key(f)
        for w in W_: w.key(f, t + t0)
        if f % 4 == 0 or f < 2: SP.key(f, PA, 21 + .10 * math.sin(.9 * (t + t0)), 0, ivy=1, light_=0)
        for k, (o, p) in enumerate(zip(ST_, ST0)): o.location = p + Vector((0, 0, .015 * math.sin(1.3 * t + k) - 3.2 * (1 - smooth((t + .55 - .10 * k) / .7)))); o.keyframe_insert("location", frame=f)
        w = lin((t - 2.0) / 5.6); wy = smooth(w) * .5 + w * .5; y = -.30 + 6.2 * wy; up = smooth((t - .3) / 1.1); sm = smooth((t - TS + .1) / .9); ez = (.80 + .80 * up) * (1 - sm) + 1.08 * sm; bob = .022 * abs(math.sin(PI * 1.5 * (t - 2.0))) * (1 if 2.0 < t < 7.4 else 0); e0 = Vector((.10 + .36 * wy, y, ez + bob))
        # him: he stays. he was only looking after something
        P.key(f, at=(-.95, .02 - .42, 0), face=PI - 1.15 + .25 * smooth((t - 2) / 2), headr=K(t, (0, (0, .05, -.45)), (1.5, (.0, .08, -.45)), (1.75, (.16, .08, -.45)), (2.1, (.0, .08, -.42)), (4, (0, .05, -.1))), look=(-.1, 0), handR=("c", -.28, -.20, .98), handL=("c", .20, -.28, 1.0), poleL=(.9, .3, -.6), blink=blinks(t, (.5, 2.2)), **dict(smile=.95, grin=.08, worry=.5, brow=(.45, .45), squint=.12)); TL.key(f, P.Hc @ Vector((.0, .10, 1.43)), (-.5, -.3, -.8), .6 * t, .35); P.bird.scale = (1, 1, 1); P.bird.location = (.012, .030, .160 + .004 * math.sin(9 * t)); P.bird.keyframe_insert("scale", frame=f); P.bird.keyframe_insert("location", frame=f)
        M_.key(f, at=(DOOR.x + .30, DOOR.y + 2.12, 0), face=-.10, hip=(0, .05, -.42), footR=(-.13, -.30, .085), footL=(.13, -.32, .085), bend=(.10, .02, 0), headr=K(t, (0, (.22, 0, 0)), (4.4, (.22, 0, 0)), (5.1, (-.02, .09, 0)), (9, (-.02, .11, 0))), look=K(t, (4.4, (0, -.2)), (5.0, (0, 0))), handR=("c", -.20, -.34, 1.20), handL=("c", .10, -.36, 1.20), poleR=(-.9, .3, -.5), poleL=(.9, .3, -.5), blink=blinks(t, (3.2, 4.9, 7.0)), **faces(t, (0, dict(smile=.25)), (5.0, dict(smile=.72, worry=.35, brow=(.30, .30), grin=.12))))
        tg = Vector(K(t, (0, tuple(DOOR + Vector((-.1, 0, 1.0)))), (.5, tuple(DOOR + Vector((-.1, 0, 1.1)))), (1.25, (-.93, -.38, 1.56)), (2.05, (-.93, -.38, 1.56)), (3.0, tuple(DOOR + Vector((.02, .5, 1.25)))), (TS, tuple(DOOR + Vector((.12, 2, 1.18)))), (9, tuple(DOOR + Vector((.24, 2.1, 1.12)))))); eye(c, f, e0, tg, K(t, (0, 22), (1.2, 23), (3, 21), (5, 24), (9, 33)), sh=K(t, (0, .55), (1.2, .7)), focus=K(t, (.5, 6), (1.2, 1.0), (2.0, 1.0), (3, 6), (9, 2.6)))
        r_ = smooth((t - 3.9) / 1.1); sw = .05 * math.sin(PI * 1.5 * t); hR = (.09 + .12 * (1 - r_), -.085 - .36 * (1 - r_) + .008 * math.sin(3 * t), .44 - .10 * (1 - r_), (-.18, .28, 1), (-.25, .9, -.35)); kid = t >= TS; hK = (.075, -.115, .36, (-.18, .30, 1), (-.25, .9, -.35)); hL = (-.24, -.52, .30 + sw, (0, .4, .9), (1, 0, 0)); away = dict(at=(0, -60, 0))
        ad.key(f, c, hR, hL, **(away if kid else {})); kd.key(f, c, hK, hL, **({} if kid else away)); L1.data.energy = 75 * (1 + .9 * smooth((t - TS) / 3)); L1.data.keyframe_insert("energy", frame=f); L2.data.energy = 110 * (1 + .6 * smooth((t - TS + .5) / 1)); L2.data.keyframe_insert("energy", frame=f)
    return fr
