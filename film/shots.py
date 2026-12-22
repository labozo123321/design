"""Every shot: a function of (duration, events) that builds a place, puts people in it and returns frame(f, t)."""
import math, os
import numpy as np
import bpy
from mathutils import Matrix, Vector
from PIL import Image, ImageDraw
from sdf import A
from bl import *
import sets, cast, drawing
from sets import TEX, font
from anim import *

PI = math.pi
SIT = dict(hip=(0, 0, -0.27), footR=(-0.11, -0.40, 0.085), footL=(0.11, -0.38, 0.085))


def hold_phone(char, c=(0.0, -0.30, 1.14), tilt=0.62, yaw=0.0, two=True):
    """the phone's matrix from the chest, and hands that hold it"""
    s = char.s

    def P(Hc, He=None):
        m = Hc @ T(*c) @ R(tilt) @ R(0, 0, PI + yaw)
        l, q, _ = m.decompose()
        return Matrix.Translation(l) @ q.to_matrix().to_4x4()

    a = dict(handR=lambda Hc, He: grip(P(Hc), "R", s), poleR=(-0.9, 0.5, -0.7))
    if two:
        a.update(handL=lambda Hc, He: grip(P(Hc), "L", s), poleL=(0.9, 0.5, -0.7))
    return P, a


def glow(phone, energy, color="#cfe0ff"):
    """light from the screen"""
    l = light("AREA", (0, 0, 0), (0, -1, 0), energy, color, 0.07, 0.15)
    l.parent = phone
    l.location = (0, -0.012, 0)
    l.rotation_mode = "XYZ"
    l.rotation_euler = (-PI / 2, 0, 0)
    l.visible_camera = False
    return l


def kv(o, path, v, f):
    setattr(o, path, v)
    o.keyframe_insert(path, frame=f)


# ================================================================================================= 1 the front camera
def s01(d, ev):
    h = sets.bedroom()
    sets.night_light(0.8, 0.7)
    lamp = light("POINT", h["lamp"], (0, 0, 0), 9, "#ffb468", 0.05)
    w = cast.wes()
    w.hoodo = None
    c = camera(3.2)
    scr = light("AREA", (0, 0, 0), (0, 1, 0), 0.0, "#d5e4ff", 0.09, 0.16)
    scr.visible_camera = False
    on, fl, sg = 0.10, ev["accident"], ev["yeah"]
    end = d - 0.42

    def fr(f, t):
        j = spring(t, fl, 2.2, 4.5) * (1 - K(t, (fl + 0.7, 0), (fl + 1.6, 1)))
        away = K(t, (sg + 0.45, 0), (sg + 1.0, 1))
        try_ = K(t, (sg - 0.25, 0), (sg + 0.1, 1), (sg + 0.55, 1), (sg + 0.95, 0))
        w.key(f, at=(-0.15, 1.75, 0), face=0.0, bend=(0.20 - 0.10 * j, 0, 0), headr=(0.24 - 0.24 * j + 0.05 * wob(t, 3, .8) + 0.05 * away, 0.03 + 0.05 * away, 0.05 * wob(t, 4, .7) + 0.22 * away), headt=(0, 0.022 * j, 0.004 * j),
              look=(0.30 * away, -0.32 + 0.12 * j - 0.12 * away), wide=0.95 * j, sleepy=0.55 * (1 - j) * (1 - 0.4 * try_), brow=(0.9 * j - .1, 0.9 * j - .1), worry=0.35 + 0.3 * j + 0.2 * away, open=0.16 * (1 - try_) * (1 - away) + 0.25 * j, smile=0.42 * try_, frown=0.15 + 0.45 * away, press=0.35 * away,
              blink=blinks(t, (0.75, fl - 0.55, fl + 0.55, sg + 0.35, sg + 1.35)), handR=("c", -.12, -.22, 1.22), handL=("c", .16, -.12, .92))
        p = w.headM @ Vector((0.016, -0.37, -0.105))
        q = w.headM @ Vector((0.004, -0.02, 0.012))
        sh = j * 0.012
        dr = K(t, (end, 0), (d, 1), e=lambda u: u * u)
        p = Vector(p) + Vector((sh * math.sin(t * 34), 0, sh * math.sin(t * 27 + 1))) + Vector((0.05, -0.03, -0.55)) * dr
        q = Vector(q) + Vector((0.5, 0.3, 0.9)) * dr
        cam_key(c, f, p, q, 27, w.headM @ Vector((0, -0.095, 0.01)), roll=-0.05 + 1.5 * dr + 0.03 * j, hand=0.9, seed=2)
        scr.location = p + Vector((0, 0.0, 0.015))
        look(scr, q)
        scr.keyframe_insert("location", frame=f)
        scr.keyframe_insert("rotation_quaternion", frame=f)
        kv(scr.data, "energy", 2.3 * min(1, max(0, (t - on) / 0.05)) * (1 - 0.8 * dr), f)
        kv(lamp.data, "energy", 9 * min(1, max(0, (t - on) / 0.05)), f)

    return fr


# ================================================================================================= 2 his room
def on_bed(w, f, t, P, a, **k):
    b = dict(at=(-0.80, 2.32, 0), face=PI / 2, bend=(0.42, 0, 0), headr=(0.34, 0, 0), sleepy=.55, frown=.2, worry=.3, look=(0, -.30), **SIT)
    b.update(a)
    b.update(k)
    w.key(f, **b)


def s02(d, ev):
    h = sets.bedroom()
    sets.night_light(1.5, 1.6)
    light("POINT", h["lamp"], (0, 0, 0), 20, "#ffb468", 0.05)
    h["oldcam"].scale = (1.12,) * 3
    light("SPOT", (0.2, 2.5, 2.35), (-0.42, 3.48, 1.66), 75, "#ffd9a8", 0.05, angle=0.62, blend=1.0)
    w = cast.wes(("hold", "hold"))
    ph = sets.phone(None, 1.6)
    glow(ph, 1.6)
    P, a = hold_phone(w)
    c = camera(3.0)

    def fr(f, t):
        br = 0.012 * math.sin(t * 2.0)
        on_bed(w, f, t, P, a, bend=(0.42 + br, 0, 0), headr=(0.34 + 0.03 * wob(t, 2, .6), 0, 0.04 * wob(t, 5, .5)), blink=blinks(t, (0.9, 2.3)))
        put(ph, P(w.Hc), f)
        u = K(t, (0.25, 0), (min(d, 2.4), 1))
        pos = K(t, (0, (0.35, 2.10, 1.78)), (min(d, 2.5), (0.72, 1.52, 1.22)), (d + .2, (0.66, 1.58, 1.20)))
        tgt = Vector((-0.42, 3.48, 1.67)).lerp(Vector((-0.55, 2.36, 0.98)), u)
        cam_key(c, f, pos, tgt, K(t, (0, 44), (2.4, 33)), focus=tgt if u < .5 else (-0.55, 2.35, 1.1), seed=5)

    return fr


# ================================================================================================= 3 four thousand photos
def grid_img():
    p = os.path.join(TEX, "grid.png")
    if os.path.exists(p):
        return p
    r = np.random.default_rng(12)
    n = ["group", "gramps", "cake", "moms", "blur", "aunt", "two", "tooth"]
    im = {k: Image.open(f"{TEX}/p_{k}.png").convert("RGB") for k in n}
    T_, g, cols, rows = 236, 6, 3, 48
    W = cols * T_ + (cols - 1) * g
    out = Image.new("RGB", (W, rows * (T_ + g)), "#0d0e12")
    last = [None] * 4
    for j in range(rows):
        for i in range(cols):
            while True:
                k = n[r.integers(len(n))]
                if k not in last:
                    break
            last = last[1:] + [k]
            a = im[k]
            s = min(a.size)
            z = r.uniform(0.62, 1.0) if r.random() < .75 else 1.0
            q = int(s * z)
            x0 = int((a.width - q) * r.uniform(0.2, 0.8))
            y0 = int((a.height - q) * r.uniform(0.15, 0.6))
            b = a.crop((x0, y0, x0 + q, y0 + q)).resize((T_, T_), Image.LANCZOS)
            t = A(b).astype(float) * A(r.uniform(0.86, 1.14, 3)) * r.uniform(0.85, 1.15)
            b = Image.fromarray(np.clip(t, 0, 255).astype("uint8"))
            out.paste(b, (i * (T_ + g), j * (T_ + g)))
    out.save(p)
    return p


def scroll_mat(path, strength=1.5):
    g = N("scroll")
    uv = g.n("ShaderNodeTexCoord").outputs["UV"]
    mp = g.n("ShaderNodeMapping", Vector=uv)
    im = bpy.data.images.load(path)
    tx = g.n("ShaderNodeTexImage", {"image": im}, Vector=mp.outputs[0])
    g.pbr(Base_Color="#000000", Roughness=0.08, Emission_Color=tx.outputs[0], Emission_Strength=strength, Specular_IOR_Level=0.5)
    return g.m, mp


def s03(d, ev):
    sets.bedroom()
    sets.night_light(1.0, 1.0)
    w = cast.wes(("hold", "pinch"))
    g = grid_img()
    ph = sets.phone(None, 1.0)
    m, mp = scroll_mat(g)
    old = bpy.data.objects[ph["screen"]]
    old.data.materials.clear()
    old.data.materials.append(m)
    gi = Image.open(g)
    vis = (gi.width * 0.152 / 0.072) / gi.height
    mp.inputs["Scale"].default_value = (1, vis, 1)
    glow(ph, 0.40)
    P, a = hold_phone(w, two=False)
    c = camera(3.2)
    zero = ev["zero"]
    ks = [(0.0, 0.0), (0.35, .06), (0.75, .30), (1.35, .52), (zero - 1.35, .62), (zero - 0.55, .86), (zero - 0.1, .895), (d, .90)]

    def fr(f, t):
        off = K(t, *ks)
        mp.inputs["Location"].default_value = (0, (1 - vis) * (1 - off), 0)
        mp.inputs["Location"].keyframe_insert("default_value", frame=f)
        # thumb hand flicks up the screen
        def flick(t):
            v = 0
            for a_ in (0.12, 0.55, zero - 1.25):
                v = max(v, math.sin(PI * max(0, min(1, (t - a_) / 0.42))))
            return v
        k = flick(t)
        o_ = Matrix.Translation(Vector((0.004 * k, -0.050 - 0.016 * k, 0.010))) @ OFF["R"] @ R(0, 0, 0.16 * k - 0.05)
        a["handR"] = lambda Hc, He: grip(P(Hc), "R", w.s, o_)
        on_bed(w, f, t, P, a, handL=("c", .30, -.10, .85), bend=(0.42 + 0.008 * math.sin(t * 2), 0, 0))
        put(ph, P(w.Hc), f)
        M = P(w.Hc)
        p = M @ Vector(K(t, (0, (-0.045, -0.155, -0.075)), (d, (0.012, -0.205, -0.030))))
        q = M @ Vector(K(t, (0, (0.006, 0, 0.018)), (d, (0.0, 0, 0.0))))
        cam_key(c, f, p, q, 34, q, roll=PI * 0 + K(t, (0, -0.22), (d, -0.03)), hand=0.10, seed=8)
        up = M.to_3x3() @ Vector((0, 0, 1))
        # keep the phone's top at the top of the picture
        z = (Vector(q) - Vector(p)).normalized()
        x = z.cross(up).normalized()
        y = x.cross(z)
        mm = Matrix((x, y, -z)).transposed()
        c.rotation_quaternion = (mm @ Matrix.Rotation(K(t, (0, -0.20), (d, -0.02)), 3, "Z")).to_quaternion()
        c.keyframe_insert("rotation_quaternion", frame=f)

    return fr


# ================================================================================================= 4 "I'll take it"
def s04(d, ev):
    sets.yard()
    sets.sunset(4.6, 0.30, 0.36)
    w = cast.wes(("hold", "hold"))
    g, m, j, e = cast.grandpa(), cast.mom(), cast.june(("flat", "flat")), cast.dee()
    ph = sets.phone(f"{TEX}/p_group.png", 1.3)
    c = camera(2.8)
    call, take = ev["group"], ev["take"]
    light("AREA", (0.5, -0.1, 1.9), (0.3, -2.05, 1.4), 26, "#ffdcb4", 1.0)
    for i, (x, y, z) in enumerate(((-4.6, -8.5, 1.35), (-1.9, -10.5, 1.5), (7.2, -9.0, 1.5), (-7.5, -6.0, 1.2))):
        sets.tree((x, y, 0), z, ("#5f8a3a", "#4f7d33")[i % 2], 5 + i, 14000)
    s0 = take - 0.35
    Pw = lambda Hc: (lambda m_: Matrix.Translation(m_.translation) @ m_.to_3x3().normalized().to_4x4())(Hc @ T(*pp[0]) @ R(pp[1]) @ R(0, 0, PI) @ R(0, PI / 2 * pp[2], 0))
    pp = [None, None, None]

    def fr(f, t):
        up = K(t, (s0 - 0.15, 0), (s0 + 0.55, 1))
        pp[0] = K(up, (0, (-0.10, -0.24, 1.05)), (1, (0.0, -0.36, 1.50)), e=lin)
        pp[1] = 0.65 * (1 - up) + 0.02
        pp[2] = 0
        turn = K(t, (call - 0.75, 0), (call - 0.1, 1))
        w.key(f, at=(0.30, -2.05, 0), face=PI - 0.55 * (1 - turn), bend=(0.10 - 0.05 * up, 0, 0), headr=(0.10, 0.03 * wob(t, 1), 0), aim=Vector((0.0, 0.7, 1.35)) * turn + Vector((1.1, -0.9, 1.45)) * (1 - turn), aimw=0.75,
              handR=lambda Hc, He: grip(Pw(Hc), "R", w.s), handL=(lambda Hc, He: grip(Pw(Hc), "L", w.s)) if up > 0.55 else ("c", *K(up, (0, (0.21, -0.06, 0.87)), (0.55, (0.10, -0.30, 1.42)), e=lin)), poleR=(-1, .4, -.7), poleL=(1, .4, -.7),
              sleepy=.35, smile=K(t, (0.3, 0.05), (0.9, 0.45), (call, 0.45), (call + .3, 0.1)), brow=(0, K(t, (0.5, 0), (0.9, 0.7), (call, .7), (call + .2, 0))), look=(0, 0), blink=blinks(t, (0.4, call + 0.05)), worry=.2, hip=(0.008 * wob(t, 6), 0, 0))
        put(ph, Pw(w.Hc), f)
        hey = K(t, (call - 0.2, 0), (call + 0.15, 1), (take + 0.1, 1), (take + 0.6, 0))
        wv = 0.16 * math.sin((t - call) * 13) * hey
        j.key(f, at=(-0.02, 0.10, 0.05 * abs(math.sin((t - call) * 6.5)) * hey), face=0.02, smile=1, open=.35 + .5 * hey, handR=("c", -.36 + wv, -.10, 1.62), handL=("c", .36, -.10, K(t, (take, 1.15), (take + .5, 1.60))), poleR=(-1, .5, -.6), poleL=(1, .5, -.6), aim=(0.3, -2.0, 1.4), aimw=.5, blink=blinks(t, (1.2, 3.1)))
        g.key(f, at=(-0.80, 0.72, 0), face=0.10, smile=.6, handL=("c", .34, .10, 1.24), squint=.3, aim=(0.3, -2.0, 1.5), aimw=.6, bend=(0, 0.02 * wob(t, 11, .7), 0), blink=blinks(t, (.8, 3.4)))
        m.key(f, at=(-0.26, 0.62, 0), face=0.02, smile=.9, open=.2 + .3 * hey, handR=("c", -.14 - .2 * hey, -.24, 1.02 + .3 * hey), aim=(0.3, -2.0, 1.5), aimw=.6, bend=(0, 0.03 * wob(t, 12, .7), 0), blink=blinks(t, (1.7, 3.9)))
        e.key(f, at=(0.34, 0.66, 0), face=-0.08, smile=1, open=.3, handR=("c", -.30, .02, 1.28), aim=(0.3, -2.0, 1.5), aimw=.6, bend=(0, 0.03 * wob(t, 13, .8), 0), blink=blinks(t, (.5, 2.6)))
        # orbit: from his face, round his shoulder, to behind him
        a_ = K(t, (0.2, 0), (call - 0.75, 0.16), (call + 0.55, 0.92), (d, 1))
        th = -0.62 + a_ * 2.22  # angle from +y toward +x
        r = 1.15 + 0.62 * a_
        ctr = Vector((0.30, -2.05, 1.30))
        pos = ctr + Vector((math.sin(th + 0.95) * r, math.cos(th + 0.95) * r, 0.10 + 0.30 * a_))
        tgt = ctr.lerp(Vector((-0.26, 0.4, 0.98)), K(a_, (0.40, 0), (0.97, 1))) + Vector((0, 0, 0.10 * (1 - a_)))
        fo = Vector((0.30, -2.0, 1.45)).lerp(Vector((0, .5, 1.2)), K(a_, (0.55, 0), (0.95, 1)))
        cam_key(c, f, pos, tgt, K(a_, (0, 40), (1, 31)), fo, seed=3, hand=1.1)

    return fr


# ================================================================================================= 5 hallway
def s05(d, ev):
    sets.hallway()
    w = cast.wes(("pinch", "fist"), hood_up=True)
    ks = [cast.kid(i) for i in range(5)]
    # (lane x, start y, direction, speed, phase)
    lanes = [(-0.62, 7.6, -1, 1.95, .1), (0.74, 6.9, -1, 1.75, .6), (0.52, -0.6, 1, 1.35, .3), (-0.84, 0.6, 1, 1.25, .8), (0.92, 9.2, -1, 1.8, .45)]
    straps = []
    fill = light("AREA", (0, 0, 0), (0, 1, 0), 15, "#fff0da", 0.7)
    w.hands[1].children[0].hide_render = True  # in his pocket
    c = camera(2.2)
    hoodt = ev["hood"]
    bump = min(d - 1.0, ev["hair"] - 0.1)

    def fr(f, t):
        y = 4.6 - 1.02 * t
        q = walk(t, 1.02, 1.02)
        tug = K(t, (hoodt - 0.35, 0), (hoodt + 0.05, 1), (hoodt + 0.45, 1), (hoodt + 0.95, 0))
        b = math.exp(-((t - bump) / 0.16) ** 2)
        sw = q.pop("swing")
        q["bend"] = (0.17, 0, q["bend"][2] * .6 - 0.30 * b)
        w.key(f, at=(0.02 - 0.05 * b, y, 0), face=0.0, headr=(0.26 - 0.06 * tug, 0.02 * sw, 0.10 * b), sleepy=.35, worry=.45, frown=.3, press=.4 * b, blink=blinks(t, (0.7, bump, bump + 1.0)), look=(0.10 * wob(t, 3, .6), -.10),
              handL=("c", .115, -.118, 1.00), poleL=(1, .8, -.1), handR=("c", *K(tug, (0, (-.20, -.05 - .10 * sw, .865)), (1, (-.155, -.17, 1.60)), e=lin)), poleR=(-1, .4 - .3 * tug, -.4), shrug=.6, **q)
        for i, (k, (x, y0, s, v, ph)) in enumerate(zip(ks, lanes)):
            qq = walk(t, v * 0.85, 0.86, ph)
            sw2 = qq.pop("swing")
            k.key(f, at=(x, y0 + s * v * t, 0), face=0 if s < 0 else PI, smile=.7, open=.25 + .25 * math.sin(t * 9 + i), aim=None, headr=(0, 0, (.35 if x < 0 else -.35) * (1 if i % 2 else .3)),
                  handR=("c", -.23, -.04 - .17 * sw2, .87), handL=("c", .23, -.04 + .17 * sw2, .87), blink=blinks(t, (.5 + i * .4, 2.2 + i * .3)), **qq)
        fill.location = (.45, y - 1.25, 1.62)
        look(fill, (0, y, 1.45))
        fill.keyframe_insert("location", frame=f)
        fill.keyframe_insert("rotation_quaternion", frame=f)
        dist = K(t, (0, 2.05), (d, 1.20))
        cam_key(c, f, (0.16 + 0.10 * math.sin(t * 1.1), y - dist, 1.36 + 0.012 * math.sin(t * 6.1)), (0.03, y, 1.37), K(t, (0, 34), (d, 38)), (0, y - 0.08, 1.45), seed=9, hand=1.6)

    return fr


# ================================================================================================= 6 classroom
def seat(k, f, x, y, **kw):
    b = dict(at=(x, y, 0), face=0, hip=(0, 0, -.35), footR=(-.10, -.38, .085), footL=(.10, -.34, .085), bend=(.12, 0, 0), handR=("c", -.12, -.34, .985), handL=("c", .12, -.34, .985), poleR=(-1, .4, -.4), poleL=(1, .4, -.4))
    b.update(kw)
    k.key(f, **b)


def s06(d, ev):
    sets.classroom()
    X = [-1.9, -.7, .5, 1.7]
    n = 0
    for j in range(4):
        for i in range(4):
            sets.desk(X[i], 0.2 + j * 1.25, seed=n)
            n += 1
    w = cast.wes(("flat", "relax"), hood_up=True)
    ks = [cast.kid(i, ("flat", "relax")) for i in range(6)]
    spots = [(X[1], .85), (X[2], .82), (X[3], 2.1), (X[0], 2.1), (X[1], 3.35), (X[3], 3.38)]
    light("AREA", (1.35, 3.55, 1.65), (.5, 4.5, 1.2), 9, "#fff0da", .6)
    c = camera(2.0)
    ab, rt = ev["absent"], ev["right"]

    def fr(f, t):
        for i, (k, (x, y)) in enumerate(zip(ks, spots)):
            up = K(t, (0.15 + .38 * i, 0), (0.45 + .38 * i, 1), (0.85 + .38 * i, 1), (1.2 + .38 * i, 0))
            seat(k, f, x, y, smile=.35, open=.35 * up, handR=("c", *K(up, (0, (-.12, -.34, .985)), (1, (-.24, -.10, 1.80)), e=lin)), headr=(.05 + .03 * wob(t, i, .8), 0, .12 * wob(t, i + 9, .7)), blink=blinks(t, (.6 + i * .3, 2.8 + i * .2)))
        up = K(t, (ab - 0.75, 0), (ab - 0.1, 0.72), (ab + 0.35, 0.80), (rt - 0.1, 0.74), (rt + 0.9, 0))
        sad = K(t, (rt - .2, 0), (rt + .7, 1))
        seat(w, f, X[2], 4.60, bend=(.16 + .06 * sad, 0, 0), handR=("c", *K(up, (0, (-.12, -.33, .985)), (.8, (-.27, -.14, 1.74)), e=lin)), headr=(.10 - .10 * up + .20 * sad, 0, 0), brow=(.6 * up, .7 * up), worry=.35 + .45 * sad, open=.22 * up * (1 - sad), frown=.2 + .35 * sad, press=.3 * sad, sleepy=.25,
             look=(0, .05 - .32 * sad), blink=blinks(t, (1.0, ab + .3, rt + .55)))
        y = K(t, (0, -1.15), (ab, 1.55), (d, 2.95))
        x = K(t, (0, -.12), (ab, -.08), (d, .33))
        cam_key(c, f, (x, y, K(t, (0, 1.55), (d, 1.24))), (K(t, (0, .20), (ab, .47)), 4.6, K(t, (0, 1.12), (d, 1.22))), K(t, (0, 30), (d, 42)), (.5, 4.5, 1.2), seed=4, hand=.9)

    return fr


# ================================================================================================= 7 June and the photos
TBL = Vector((-0.55, 1.75, 0.762))


def pile(n=20, seed=5, skip=1.0):
    r = np.random.default_rng(seed)
    N_ = ["gramps", "cake", "moms", "blur", "aunt", "two", "tooth"]
    out = []
    for i in range(n):
        p = drawing.print_(f"p_{N_[i % 7]}.png", 0.105, 0.105, 0.0025)
        a, b = r.uniform(-.56, .56), r.uniform(-.34, .24)
        p.location = (TBL.x + a, TBL.y + b, TBL.z + 0.0012 * i + 0.001)
        p.rotation_euler = (0, 0, r.uniform(-.9, .9) + (0 if r.random() < .3 else PI))
        out.append(p)
    return out


JAT = (-0.55, 2.42, 0.20)


def s07(d, ev):
    sets.kitchen("evening")
    cube((-0.55, 2.42, 0.10), (.36, .34, .20), sets.wood("#8a5a36"), .01)
    j, m = cast.june(("pinch", "pinch")), cast.mom()
    P = pile(24)
    mov = [drawing.print_(f"p_{n}.png", 0.105, 0.105, 0.003) for n in ("two", "cake", "gramps", "blur", "moms")]
    c = camera(2.6)
    per = (d - 0.2) / 5

    def fr(f, t):
        i = min(4, int(t / per))
        u = (t - i * per) / per
        # pick from her right, hold up, put down on her left
        A0, H0, B0 = Vector((-.24, -.40, .97)), Vector((-.04, -.33, 1.24)), Vector((.26, -.42, .97))
        k1, k2 = K(u, (0, 0), (.32, 1)), K(u, (.62, 0), (.95, 1))
        tgt = A0.lerp(H0, k1).lerp(B0, k2) + Vector((0, 0, .06 * math.sin(PI * k2)))
        lh = Vector((.10, -.36, 1.06)).lerp(H0 + Vector((.12, 0, 0)), k1 * (1 - k2)).lerp(Vector((.24, -.40, .99)), k2)
        no = K(t, (d * .55, 0), (d, 1))
        j.key(f, at=JAT, face=0, bend=(.20, 0, 0), handR=("c", *tgt), handL=("c", *lh), poleR=(-1, .3, -.5), poleL=(1, .3, -.5), headr=(.30 - .10 * k1 * (1 - k2), 0, .22 * (tgt.x + .02) / .26), smile=.45 * (1 - no), worry=.1 + .6 * no, look=(tgt.x * .9, -.18), open=.12, blink=blinks(t, (.8, 2.0, 3.4, 4.6)), brow=(.2, .2))
        for q, p in enumerate(mov):
            if q == i:
                hw = j.hw["R"]
                lp = hw @ Vector((.02, -.04, -.10))
                m_ = Matrix.Translation(lp + Vector((.03 * k1, 0, 0))) @ R(K(k1 * (1 - k2), (0, 0.05), (1, .95), e=lin), 0, PI + .25 * math.sin(q * 3)) 
                put(p, m_, f)
            elif q < i:
                put(p, Matrix.Translation((TBL.x + .20 + .035 * q, TBL.y + .20 - .05 * q, TBL.z + .032 + .002 * q)) @ R(0, 0, PI + .4 * math.sin(q * 5)), f)
            else:
                put(p, Matrix.Translation((TBL.x - .20, TBL.y + .20, TBL.z + .035 - .002 * q)) @ R(0, 0, PI + .2 * math.sin(q * 5)), f)
        m.key(f, at=(0.10, 3.05, 0), face=PI - .15, bend=(.12, 0, .05 * wob(t, 3, .9)), handR=("c", -.16 + .05 * wob(t, 5, 1.7), -.36, 1.02), handL=("c", .16 + .05 * wob(t, 6, 1.9), -.36, 1.02), headr=(.2, 0, .1 * wob(t, 7, .5)))
        cam_key(c, f, K(t, (0, (-1.55, 0.15, 1.75)), (d, (-.18, .62, 1.38))), K(t, (0, (-.50, 2.1, .92)), (d, (-.53, 2.3, 1.00))), K(t, (0, 27), (d, 34)), (-.55, 2.25, 1.10), seed=6)

    return fr


def s08(d, ev):
    """close: not in this one either"""
    sets.kitchen("evening")
    j = cast.june(("pinch", "pinch"))
    pile(24)
    p = drawing.print_("p_group.png")
    c = camera(2.0)

    def fr(f, t):
        up = K(t, (d * .52, 0), (d * .52 + .45, 1))
        P_ = lambda Hc: (lambda m_: Matrix.Translation(m_.translation) @ m_.to_3x3().normalized().to_4x4())(Hc @ T(0, -.36, 1.21 - .06 * up) @ R(-.95) @ R(0, 0, PI) @ R(PI, 0, PI) @ R(0, 0, PI))
        j.key(f, at=JAT, face=0, bend=(.16, 0, 0), handR=("c", -.105, -.35, 1.19 - .06 * up), handL=("c", .105, -.35, 1.19 - .06 * up), poleR=(-1, .3, -.6), poleL=(1, .3, -.6), headr=(.30 - .34 * up, -.05 * up, .16 * wob(t, 2, .9) * (1 - up) + .42 * up), look=(.18 * math.sin(t * 5.5) * (1 - up) + .10 * up, -.22 + .30 * up),
              worry=.45 + .5 * up, frown=.35 * up, open=.10, wide=.25 * up, brow=(.2, .2 + .3 * up), blink=blinks(t, (.55, d * .52 + .1, d - .5)))
        q = (j.hw["R"] @ Vector((.0, -.03, -.09)) + j.hw["L"] @ Vector((0, -.03, -.09))) / 2
        put(p, Matrix.Translation(q + Vector((0, .0, .015))) @ R(.70, 0, PI) , f)
        cam_key(c, f, K(t, (0, (-.36, 1.52, 1.17)), (d, (-.42, 1.62, 1.17))), (-.545, 2.3, 1.155), 40, (-.55, 2.28, 1.17), seed=7, hand=.8)

    return fr


# ================================================================================================= 9 she draws him in
def s09(d, ev):
    sets.kitchen("evening")
    j = cast.june(("relax", "pinch"))
    pile(16, 9)
    p = drawing.print_("p_group.png")
    base = Matrix.Translation((-.56, 2.03, TBL.z + .034)) @ R(0, 0, PI + .07)
    put(p, base)
    D = drawing.Drawing(p)
    a, k, sm = ev["drew"], ev["phone"], ev["smile"]
    D.schedule(dict(head=(a, a + .75), hair=(a + .8, a + 1.65), body=(a + 1.7, k - 1.05), arm=(k - 1.0, k - .30), phone=(k - .20, k + .85), eyes=(k + .95, sm - .48), smile=(sm - .32, sm + .30)))
    mk = drawing.marker()
    pen = R(-.62, 0, 0) @ R(0, .55, 0)
    # in the hand: the pen passes between thumb and finger
    hold = T(.030, -.056, -.112)
    light("AREA", (-.95, 1.55, 1.45), (-.55, 2.0, .78), 3.5, "#ffe6c4", .35)
    c = camera(3.2)
    end = d

    def fr(f, t):
        x, y, z = D.key(t, f)
        tip = base @ Vector((x, y, z + .0012))
        M = Matrix.Translation(tip) @ Vector((-.42, .50, .80)).to_track_quat("Z", "Y").to_matrix().to_4x4()
        put(mk, M, f)
        g = M @ Vector((0, 0, .030))
        hr = R(1.05, 0.25, -.15 + PI * 0).to_3x3()
        # her right hand, seen from over her shoulder
        zz = -Vector((.22, -.74, -.62)).normalized()
        xx = Vector((.80, .10, -.58))
        xx = (xx - zz * xx.dot(zz)).normalized()
        rot = Matrix((xx, zz.cross(xx), zz)).transposed()
        off = rot @ (Vector((.036, -.052, -.104)) * j.s)
        j.key(f, at=(-.77, 2.27, .12), face=.35, bend=(.10, 0, 0), handR=lambda Hc, He: (g - off, rot), poleR=(-1, .6, -.2), handL=("c", .16, -.40, .99), poleL=(1, .3, -.4), headr=(.2, 0, 0))
        w0 = base @ Vector((.022, -.004, 0))
        w1 = base @ Vector((.046, -.004, 0))
        w2 = base @ Vector((.047, .013, 0))
        q = Vector(K(t, (0, tuple(w0)), (k - .3, tuple(w1)), (sm - .5, tuple(w1)), (sm + .35, tuple(w2))))
        r = K(t, (0, (.03, .200, .245)), (k - .2, (.015, .125, .165)), (sm - .5, (.0, .118, .155)), (sm + .4, (-.012, .066, .092)), (d, (-.016, .060, .086)))
        cam_key(c, f, q + Vector(r), q, 33, q, seed=3, hand=.16)

    show(j.head.e, False, 0)
    return fr


# ================================================================================================= 10-12 the fridge
FD = 0.42  # how far the door is open


def night_kitchen(col="#dff0ff", e=26):
    fr = sets.kitchen("night")
    L = light("POINT", fr["light"], (0, 0, 0), e, col, 0.08)
    L2 = light("AREA", (1.05, 3.12, 1.25), (1.02, 1.6, 1.1), e * .55, col, .16, 1.35)
    L2.visible_camera = False
    fr["door"].rotation_euler = (0, 0, FD)
    # the photo, under a magnet, on the outside of the door
    p = drawing.print_("p_group.png")
    drawing.finished(p)
    p.parent = fr["door"]
    p.scale = (1.35,) * 3
    p.location, p.rotation_euler = (-.50, -.0725, 1.43), (PI / 2, .05, 0)
    mg = lathe([(.0001, 0), (.015, 0), (.015, .006), (.0001, .008)], pbr("#e8543f", .3, coat=.5), (-.50, -.074, 1.518), 24, (PI / 2, 0, 0))
    mg.parent = fr["door"]
    for i, (x, z, cc) in enumerate(((-.30, 1.62, "#e2b13c"), (-.16, 1.20, "#3c8f8a"), (-.12, 1.60, "#7d5ba6"))):
        q = lathe([(.0001, 0), (.013, 0), (.013, .006), (.0001, .008)], pbr(cc, .3), (x, -.072, z), 20, (PI / 2, 0, 0))
        q.parent = fr["door"]
    note = cube((-.15, -.0715, 1.10), (.10, .001, .14), pbr("#f3e9a8", .8), 0)
    note.parent = fr["door"]
    return fr, p, L, L2


WAT = (1.10, 2.36, 0)


def s10(d, ev):
    """his face, looking at it"""
    fr_, p, L, L2 = night_kitchen()
    w = cast.wes(("relax", "relax"))
    light("AREA", (1.75, 2.35, 1.85), (1.12, 2.3, 1.5), 3.0, "#ffcf9e", .3)
    c = camera(1.9)
    bpy.context.view_layer.update()
    ph = fr_["door"].matrix_world @ Vector((-.50, -.08, 1.45))
    know = ev["got"]

    def fr(f, t):
        b = K(t, (know - .3, 0), (know + .5, 1))
        w.key(f, at=WAT, face=PI - .25, bend=(.08, 0, 0), gaze=ph + Vector((.02 * math.sin(t * 3), 0, .02 * math.sin(t * 2.3 + 1))), aim=ph, aimw=.55, headr=(.06, -.06 - .06 * b, 0), sleepy=.20, worry=.55 + .4 * b, press=.25 + .5 * b, frown=.10 + .30 * b, wide=.10, blink=blinks(t, (.7, know + .25, know + .62)), hip=(0, 0, .004 * math.sin(t * 1.9)))
        cam_key(c, f, Vector(K(t, (0, (1.335, 2.90, 1.535)), (d, (1.285, 2.86, 1.53)))), w.headM @ Vector((0, -.05, .006)), 37, w.headM @ Vector((.036, -.09, .01)), seed=5, hand=.7)

    return fr


def s11(d, ev):
    """pull back from the drawing until he is small"""
    fr_, p, L, L2 = night_kitchen(e=30)
    w = cast.wes(("relax", "fist"))
    c = camera(2.6)
    bpy.context.view_layer.update()
    ph = fr_["door"].matrix_world @ Vector((-.48, -.08, 1.43))
    n = (fr_["door"].matrix_world.to_3x3() @ Vector((0, -1, 0))).normalized()
    bp = ev["beeping"]
    ex = (fr_["door"].matrix_world.to_3x3() @ Vector((1, 0, 0))).normalized()

    def fr(f, t):
        jmp = math.exp(-((t - bp - .12) / .10) ** 2) if t > bp - .2 else 0
        w.key(f, at=(1.10, 2.36, 0), face=PI - .25, bend=(.10 - .08 * jmp, 0, 0), aim=ph, aimw=.6, headr=(.05 - .10 * jmp, -.05, 0), shrug=.9 * jmp, hip=(0, 0, .004 * math.sin(t * 1.9)), handR=("c", -.20, -.05, .87), handL=("c", .20, -.06, .87), worry=.5)
        s = K(t, (.35, 0), (max(bp - .2, 2.2), 1), (d + .5, 1.06))
        a0 = ph + n * .27 + ex * .05
        a1 = Vector((1.62, 2.20, 1.52))
        a2 = Vector((-.62, -.75, 1.30))
        pos = a0.lerp(a1, min(1, s / .35)).lerp(a2, max(0, (s - .18) / .82))
        tg = (ph + ex * .055 * (1 - min(1, s * 4))).lerp(Vector((1.02, 2.9, .98)), K(s, (.1, 0), (.8, 1)))
        cam_key(c, f, pos, tg, K(s, (0, 40), (1, 29), e=lin), ph.lerp(Vector((1.0, 2.4, 1.2)), min(1, s * 2)), seed=6, hand=.5)

    return fr


def s12(d, ev):
    """he shuts the fridge; pushes his hair back; there he is"""
    fr_, p, L, L2 = night_kitchen()
    w = cast.wes(("flat", "relax"))
    # second hair, pushed back, swapped in under the hand
    import head as H
    S = w.S
    hb = lambda S_: H.wes_hair(S_, back=1.0)
    hb.key = "wesback"
    w2 = H.Head(dict(S), hb, cast.BR, 0.0019)
    keep = [o for o in w2.e.children_recursive if o.type == "CURVES"]
    for o in [q for q in w2.e.children_recursive if q not in keep]:
        o.hide_render = True
    w2.e.parent = w.head.e
    front = [o for o in w.head.e.children_recursive if o.type == "CURVES" and o not in keep]
    big = max(front, key=lambda o: len(o.data.points))
    moon = light("AREA", (-.95, 3.35, 1.95), (.30, 2.3, 1.45), 34, "#8fb2ff", .8)
    warm = light("AREA", (1.6, 1.3, 1.9), (.35, 2.3, 1.45), 5.0, "#ffcf9e", .5)
    c = camera(2.2)
    pic, real = ev["picture"], ev["real"]
    sw = real - .62
    at = (.38, 2.35, 0)

    def fr(f, t):
        cl = K(t, (.25, 0), (.75, 1))
        kv(L.data, "energy", 26 * (1 - cl), f)
        kv(L2.data, "energy", 14 * (1 - cl), f)
        up = K(t, (sw - .75, 0), (sw - .12, .55), (sw + .32, 1), (sw + .75, 1), (sw + 1.35, 1.6))
        hp = K(up, (0, (-.20, -.06, .87)), (.55, (-.115, -.21, 1.60)), (1, (-.10, .02, 1.80)), (1.6, (-.20, -.05, .90)), e=lin)
        done = t >= sw
        dec = K(t, (pic - .4, 0), (pic + .3, 1))
        w.key(f, at=at, face=PI + .55 - .10 * dec, bend=(.12 - .10 * dec, 0, 0), headr=(.20 - .20 * dec - .06 * K(t, (sw - .1, 0), (sw + .3, 1)), .03 * wob(t, 2, .6), .04 * wob(t, 3, .5)), look=(.0, -.22 + .24 * dec), sleepy=.25 * (1 - dec), worry=.55 * (1 - .7 * dec), press=.35, frown=.12, brow=(-.15 * dec, -.15 * dec), handR=("c", *hp), poleR=(-1, .1, -.35),
              smile=.12 * K(t, (real + .1, 0), (real + .7, 1)), blink=blinks(t, (.9, 2.5, sw - .02, real + .55)))
        big.hide_render = done
        big.keyframe_insert("hide_render", frame=f)
        for o in keep:
            o.hide_render = not done
            o.keyframe_insert("hide_render", frame=f)
        fc = w.headM @ Vector((0, -.09, .012))
        pos = Vector(K(t, (0, (-.42, 3.32, 1.42)), (d, (-.14, 3.06, 1.49))))
        cam_key(c, f, pos, w.headM @ Vector((0, -.04, -.010)), K(t, (0, 34), (d, 46)), fc, seed=8, hand=.8)

    return fr


# ================================================================================================= 13-14 how to mog
def s13(d, ev):
    h = sets.bedroom()
    sets.night_light(1.2, 1.2)
    light("POINT", h["lamp"], (0, 0, 0), 14, "#ffb468", 0.05)
    w = cast.wes(("hold", "relax"))
    ph = sets.phone(f"{TEX}/p_jaw.png", 1.5)
    glow(ph, .9, "#ffc9de")
    P, a = hold_phone(w, two=False)
    a["handR"] = lambda Hc, He: grip(P(Hc), "R", w.s, Matrix.Translation(Vector((0, -0.052, 0.010))) @ OFF["R"])
    c = camera(2.8)
    c.data.clip_start = .10  # his chest is right behind the lens

    def fr(f, t):
        on_bed(w, f, t, P, a, handL=("c", .24, -.12, .86), bend=(.36 + .008 * math.sin(t * 2), 0, 0))
        put(ph, P(w.Hc), f)
        M = P(w.Hc)
        s = K(t, (0, 0), (d, 1), e=lin)
        p, q = M @ Vector((-.040 + .035 * s, -.186 + .012 * s, .016)), M @ Vector((.004, 0, .004))
        cam_key(c, f, p, q, 28, q, hand=.10, seed=4)
        up = M.to_3x3() @ Vector((0, 0, 1))
        z = (Vector(q) - Vector(p)).normalized()
        x = z.cross(up).normalized()
        c.rotation_quaternion = (Matrix((x, x.cross(z), -z)).transposed() @ Matrix.Rotation(-.10 + .07 * s, 3, "Z")).to_quaternion()
        c.keyframe_insert("rotation_quaternion", frame=f)

    show(w.head.e, False, 0)
    return fr


def s14(d, ev):
    """deadpan, then the phone goes and he talks to us"""
    h = sets.bedroom()
    sets.night_light(1.5, 1.6)
    light("POINT", h["lamp"], (0, 0, 0), 22, "#ffb468", 0.05)
    light("AREA", (.95, 1.35, 1.75), (-.6, 2.3, 1.1), 11, "#ffcf9e", .5)
    w = cast.wes(("hold", "relax"))
    ph = sets.phone(None, 1.3)
    gl = glow(ph, 1.7, "#ffb9d2")
    P, a = hold_phone(w, two=False)
    c = camera(2.2)
    no, me = ev["no"], ev["easy"]
    th = no - .15
    land = Matrix.Translation((-1.28, 2.05, .640)) @ R(-PI / 2 + .05, 0, 2.2)

    def fr(f, t):
        dead = K(t, (ev["different"] - .15, 0), (ev["different"] + .25, 1))
        g = K(t, (no - .2, 0), (no + .35, 1))
        toss = K(t, (th - .35, 0), (th, 1), (th + .45, 1), (th + 1.1, 2))
        sh = K(t, (me - .7, 0), (me - .3, 1), (me + .3, 1), (me + .7, 0))
        cam = Vector((.45, 2.02, 1.18))
        ha = {} if toss <= 0 else dict(handR=("c", *K(toss, (0, (-.09, -.31, 1.10)), (1, (-.36, -.16, 1.12)), (2, (-.17, -.36, .93)), e=lin)))
        on_bed(w, f, t, P, dict(a, **ha), handL=("c", *K(sh, (0, (.19, -.34, .90)), (1, (.27, -.30, 1.08)), e=lin)), bend=(.40 - .16 * g, 0, -.05 * g), headr=(.32 * (1 - dead) + .02, .07 * sh, 0), aim=cam if dead > 0 else None, aimw=.62 * dead, look=(0, -.30 * (1 - dead)), gaze=cam if dead > .5 else None,
               sleepy=.50 - .15 * g, frown=.2, worry=.15 + .25 * g + .3 * sh, brow=(.1 + .5 * sh, .1 + .55 * dead * (1 - g) + .4 * sh), press=.45 * dead * (1 - g) + .2 * sh, smile=.30 * sh, open=.10 * g * (.5 + .5 * math.sin(t * 13)) * (1 - sh), shrug=.7 * sh,
               blink=blinks(t, (.6, ev["different"] + .75, no + .5, no + 2.0, me + .5)))
        M = P(w.Hc)
        if t > th:
            u = min(1, (t - th) / .42)
            l0, q0, _ = M.decompose()
            l1, q1, _ = land.decompose()
            l0 = Vector((-.62, 2.05, 1.05))
            pos = l0.lerp(l1, u) + Vector((0, 0, .30 * 4 * u * (1 - u) * .5))
            M = Matrix.Translation(pos) @ q0.slerp(q1, smooth(u)).to_matrix().to_4x4() @ (R(0, 0, 6.283 * u) if u < 1 else R())
        elif toss > 0:
            pass
        put(ph, M, f)
        cam_key(c, f, K(t, (0, (.52, 1.98, 1.13)), (d, (.24, 2.07, 1.17))), K(t, (0, (-.60, 2.30, 1.05)), (no + .5, (-.68, 2.31, 1.12))), 36, w.headM @ Vector((.02, -.09, .01)), seed=2, hand=1.0)

    return fr


# ================================================================================================= 15 A: aunt Dee
def s15(d, ev):
    sets.groomer(.29)
    w, e = cast.wes(("relax", "relax")), cast.dee(("hold", "flat"))
    dog = cast.poodle()
    dog.location, dog.rotation_euler = (.24, 2.0, .725), (0, 0, .35)
    cl = sets.clippers()
    # a cape round his shoulders
    cube((-.55, 2.02, .24), (.36, .36, .48), pbr("#3c8f8a", .4), .02)
    from sdf import mesh, ell, smax, smin, fbm, noise, cap as cp
    def cape(p):
        r = np.interp(p[:, 2], [.55, .80, 1.10, 1.30, 1.40], [.335, .295, .225, .172, .072])
        a = np.arctan2(p[:, 1], p[:, 0])
        rr = np.hypot(p[:, 0], (p[:, 1] + .215 * np.clip((1.33 - p[:, 2]) / .42, 0, 1)) * 1.05)
        ph = a * 7.5 + 2.2 * noise(p * np.array((1, 1, .35)), 5, 2)
        dr = np.clip((1.38 - p[:, 2]) / .55, 0, 1)
        o = (rr - r * (1 + .085 * (1.5 * np.sqrt(np.sin(ph) ** 2 + .015) - 1) * dr + .02 * np.sin(ph * 2.7 + 1) * dr)) * .7
        o = o - .0045 * fbm(p * np.array((1, 1, .4)), 15, 3, 3)
        return smax(smax(o, p[:, 2] - 1.40, .01), .56 - p[:, 2], .01)
    v, t_, _ = mesh("cape5", cape, (-.48, -.70, .52), (.48, .46, 1.44), .011)
    cp_ = meshobj("cape", v, t_, sets.cloth("#d9dfe0", 700, sheen=.35))
    c = camera(2.6)
    buzz, dogs = ev["cut"], ev["dogs"]

    def fr(f, t):
        lk = K(t, (dogs - .75, 0), (dogs - .35, 1), (dogs + .55, 1), (dogs + .85, 0))
        z = .010 * math.sin(t * 1.9)
        w.key(f, at=(-.55, 2.02, 0), face=.10, hip=(0, 0, -.30), footR=(-.12, -.40, .085), footL=(.12, -.38, .085), headr=(.02, .02 * wob(t, 3, 2), .75 * lk), look=(.35 * lk, -.02), wide=.45 + .4 * lk, worry=.75, frown=.35, press=.5, brow=(.4, .5), shrug=.5, blink=blinks(t, (.8, dogs - .5, dogs + .75)), handR=("c", -.1, -.2, .86), handL=("c", .1, -.2, .86))
        put(cp_, Matrix.Translation((-.55, 2.02, -.265)) @ R(0, 0, .1), f)
        a = K(t, (buzz - .5, 0), (buzz + .1, 1))
        jit = .0016 * math.sin(t * 150) * a
        tip = w.headM @ Vector((-.170 + jit, -.010, .035))
        M = Matrix.Translation(tip + Vector((-.03, .03, .05)) * (1 + 1.6 * (1 - a))) @ R(.2, 1.25, .2)
        rot = (M @ R(0, 0, -PI / 2)).to_3x3()
        e.key(f, at=(-1.10, 2.40, 0), face=.80, bend=(.10, 0, 0), aim=w.headM @ Vector((-.08, 0, .1)), aimw=.6, handR=lambda Hc, He: (Vector((-.80, 2.10, 1.55)).lerp(tip + Vector((-.17, .06, -.01)), a), (R(0, PI / 2, 0) @ R(0, 0, .3)).to_3x3()) if False else (tip + Vector((-.150, .03, .0 + .07 * (1 - a))), (R(0, -1.35, 0) @ R(0, 0, PI)).to_3x3()),
              poleR=(-.6, .2, -1), handL=("c", .20, -.30, 1.22), smile=1, open=.35 + .15 * math.sin(t * 8), squint=.25, blink=blinks(t, (1.3, 3.0)))
        hm = e.hw["R"]
        put(cl, Matrix.Translation(hm @ Vector((.030, -.012, -.085))) @ R(.1, 1.05, 0), f)
        dog.rotation_euler = (0, 0, .35 - .55 * lk + .05 * wob(t, 6, 1.3))
        dog.keyframe_insert("rotation_euler", frame=f)
        cam_key(c, f, K(t, (0, (-.62, -.15, 1.36)), (dogs - .7, (-.45, .25, 1.30)), (dogs - .05, (-.17, -.12, 1.24)), (d, (-.14, -.10, 1.23))), K(t, (0, (-.62, 2.1, 1.22)), (dogs - .8, (-.60, 2.1, 1.22)), (dogs - .05, (-.15, 2.05, 1.13)), (d, (-.14, 2.05, 1.12))), K(t, (0, 34), (d, 33)), (-.54, 1.95, 1.35), seed=9, hand=.9)

    return fr


# ================================================================================================= 16 B: the phone sleeps in the kitchen
def lock_img():
    p = os.path.join(TEX, "lock.png")
    if not os.path.exists(p):
        im = Image.new("RGB", (430, 900), "#141a2e")
        q = ImageDraw.Draw(im)
        for i in range(900):
            q.line([(0, i), (430, i)], fill=(18 + i // 26, 24 + i // 34, 58 + i // 12))
        q.text((215, 210), "10:00", font=font(128, "Nunito-Bold.ttf"), fill="white", anchor="mm")
        for k in range(3):
            q.rounded_rectangle((28, 420 + k * 118, 402, 520 + k * 118), 26, fill=(74, 84, 128))
            q.ellipse((46, 446 + k * 118, 94, 494 + k * 118), fill=("#ff5a7a", "#5ad1ff", "#ffc24a")[k])
            q.rounded_rectangle((112, 450 + k * 118, 330 - 30 * k, 464 + k * 118), 7, fill="white")
            q.rounded_rectangle((112, 476 + k * 118, 372 - 60 * (k % 2), 488 + k * 118), 6, fill=(170, 178, 210))
        im.save(p)
    return p


def s16(d, ev):
    fr_ = sets.kitchen("night")
    ph = sets.phone(lock_img(), 1.3)
    base = (-.80, 1.52, .762)
    put(ph, Matrix.Translation((base[0], base[1], base[2] + .098)) @ R(-.20, 0, .10))
    cube((base[0], base[1] + .015, base[2] + .010), (.10, .075, .020), pbr("#e8e4da", .5), .008)
    cube((base[0], base[1] + .040, base[2] + .045), (.07, .012, .080), pbr("#e8e4da", .5), .005, (-.20, 0, .1))
    g = glow(ph, 1.0, "#a9c4ff")
    w = cast.wes(("relax", "relax"))
    # a lit hall behind him, on the right
    light("AREA", (1.55, 2.9, 2.35), (.6, 2.6, 1.0), 26, "#ffc58a", .5)
    light("AREA", (-.75, 1.2, 1.42), (.1, 2.8, 1.42), 20, "#b4ccff", .7)
    cu = bpy.data.curves.new("cord", "CURVE")
    cu.dimensions, cu.bevel_depth = "3D", .0022
    sp = cu.splines.new("BEZIER")
    pts = [(base[0], base[1] + .05, base[2] + .012), (base[0] + .12, base[1] + .16, base[2] + .003), (base[0] + .05, base[1] + .33, base[2] + .003), (base[0] + .10, base[1] + .52, base[2] - .10)]
    sp.bezier_points.add(3)
    for b, q in zip(sp.bezier_points, pts):
        b.co, b.handle_left_type, b.handle_right_type = q, "AUTO", "AUTO"
    cu.materials.append(pbr("#f2efe6", .5))
    link(bpy.data.objects.new("cord", cu))
    c = camera(1.7)
    ten = ev["ten"]

    def fr(f, t):
        rk = K(t, (ten - .9, 0), (ten - .35, 1))
        lean = K(t, (ten + .1, 0), (d, 1))
        w.key(f, at=(.10, 2.86, 0), face=-.28, bend=(.10 + .12 * lean, 0, 0), headr=(.12, .10 * lean, 0), aim=(base[0], base[1], .86), aimw=.35, gaze=(base[0], base[1], .86), wide=.3 * rk, worry=.95, frown=.55, press=.35, brow=(.2, .2), handR=("c", -.20 - .02 * lean, -.10 - .22 * lean, .90 + .16 * lean), handL=("c", .20, -.05, .87), blink=blinks(t, (.7, ten - .3, ten + 1.0)))
        pu = .5 + .5 * math.sin(t * 2.6)
        kv(g.data, "energy", .8 + .5 * pu, f)
        cam_key(c, f, K(t, (0, (-1.02, 1.02, .99)), (d, (-.90, 1.09, .97))), K(t, (0, (-.74, 1.75, .92)), (ten - .3, (-.40, 2.2, 1.07)), (d, (-.37, 2.2, 1.08))), 30, Vector((base[0], base[1], .87)).lerp(Vector((.08, 2.78, 1.45)), rk), seed=3, hand=.5)

    return fr


# ================================================================================================= 17 the vote / 18 lights out
def s17(d, ev):
    h = sets.bedroom()
    sets.night_light(1.5, 1.6)
    light("POINT", h["lamp"], (0, 0, 0), 24, "#ffb468", 0.05)
    light("AREA", (.95, 1.35, 1.75), (-.6, 2.3, 1.1), 12, "#ffcf9e", .5)
    w = cast.wes(("pinch", "pinch"))
    p = drawing.print_("p_group.png")
    drawing.finished(p)
    c = camera(2.6)
    do = ev["actually"]

    def fr(f, t):
        dn = K(t, (.4, 0), (.9, 1))
        nod = .06 * math.sin(max(0, min(1, (t - do) / .5)) * PI)
        cam = Vector((.60, 2.0, 1.25))
        on_bed(w, f, t, None, {}, bend=(.24, 0, -.04), handR=("c", -.105, -.33, 1.13), handL=("c", .105, -.33, 1.13), poleR=(-1, .3, -.6), poleL=(1, .3, -.6), headr=(.26 * (1 - dn) + nod, .03 * wob(t, 2, .7), 0), aim=cam if dn > 0 else None, aimw=.62 * dn, look=(0, -.28 * (1 - dn)), gaze=cam if dn > .4 else None, sleepy=.2, worry=.35, brow=(.1, .1 + .3 * nod * 16), press=.15, smile=.16 * K(t, (do, 0), (do + .5, 1)), open=.08 * (.5 + .5 * math.sin(t * 13)) * (1 if t < do else 0), blink=blinks(t, (.45, 1.9, 3.3)))
        q = (w.hw["R"] @ Vector((.02, -.03, -.09)) + w.hw["L"] @ Vector((-.02, -.03, -.09))) / 2
        put(p, Matrix.Translation(q + Vector((.01, 0, .02))) @ R(0, 0, PI / 2) @ R(1.05, 0, 0), f)
        cam_key(c, f, K(t, (0, (.78, 1.94, 1.36)), (d, (.62, 1.99, 1.34))), (-.66, 2.31, .86), 31, w.headM @ Vector((.02, -.09, .01)), seed=2, hand=.8)

    return fr


def s18(d, ev):
    """the photo on the shelf, leaning on the old camera. the lamp goes off"""
    h = sets.bedroom()
    sets.night_light(1.6, 1.0)
    L = light("POINT", h["lamp"], (0, 0, 0), 26, "#ffb468", 0.05)
    K2 = light("SPOT", (-.1, 2.5, 2.2), (-.42, 3.48, 1.70), 22, "#ffcf98", .06, angle=.45)
    oc = h["oldcam"]
    oc.scale = (1.15,) * 3
    oc.location, oc.rotation_euler = (-.44, 3.495, 1.668), (0, 0, .14)
    p = drawing.print_("p_group.png")
    drawing.finished(p)
    put(p, Matrix.Translation((-.275, 3.455, 1.707)) @ R(PI / 2 - .20, 0, .10))
    mo = light("AREA", (.15, 2.75, 2.15), (-.44, 3.45, 1.68), 2.2, "#7ea6ff", .22)
    c = camera(2.4)
    off = ev["off"]

    def fr(f, t):
        a = 1 if t < off else max(0, 1 - (t - off) / .06)
        kv(L.data, "energy", 26 * a, f)
        kv(K2.data, "energy", 22 * a, f)
        kv(mo.data, "energy", 2.2 + 11 * (1 - a), f)
        fo = K(t, (off + .15, 0), (off + 1.0, 1))
        cam_key(c, f, K(t, (0, (-.24, 2.95, 1.78)), (d, (-.33, 2.60, 1.775))), K(t, (0, (-.28, 3.45, 1.71)), (off, (-.315, 3.45, 1.70)), (d, (-.362, 3.46, 1.695))), 40, Vector((-.275, 3.45, 1.71)).lerp(Vector((-.44, 3.44, 1.668)), fo), seed=7, hand=.35)

    return fr


SHOTS = ["s01", "s02", "s03", "s04", "s05", "s06", "s07", "s08", "s09", "s10", "s11", "s12", "s13", "s14", "s15", "s16", "s17", "s18"]
