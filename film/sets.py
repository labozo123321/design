"""The places. Each function builds one, at the origin, and returns handles a shot needs."""
import math, os
import numpy as np
import bpy
from mathutils import Matrix, Vector, Euler
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from sdf import A, box, cap, ell, fbm, length, mesh, noise, smax, smin
from bl import *
from body import cloth

TEX = os.environ.get("FILM_TEX", "/tmp/film-tex")
os.makedirs(TEX, exist_ok=True)
ROOT = os.path.dirname(os.path.abspath(__file__))
FONT = os.path.join(ROOT, "fonts")


def font(px, name="Nunito-Black.ttf"):
    return ImageFont.truetype(os.path.join(FONT, name), px)


def wood(c="#8a5a36", scale=1.0, rough=0.45, key=""):
    k = ("wood", c, scale, key)
    if k in MATS:
        return MATS[k]
    g = N("wood")
    v = g.mapv(g.coord("Object"), (18 * scale, 1.6 * scale, 18 * scale))
    n = g.noise(1.0, 5, vec=v, rough=0.65)
    b = A(srgb(c))
    col = g.ramp(n, [(0.25, tuple(b * 0.55)), (0.5, tuple(b)), (0.75, tuple(np.minimum(1, b * 1.35)))])
    g.pbr(Base_Color=col, Roughness=rough, Normal=g.bump(n, 0.15, 0.002), Coat_Weight=0.15, Coat_Roughness=0.3)
    MATS[k] = g.m
    return g.m


def tiles(a, b, size=0.3, rough=0.25, grout=0.012, checker=True, key="", coat=0.0):
    k = ("tiles", a, b, size, key)
    if k in MATS:
        return MATS[k]
    g = N("tiles")
    t = g.n("ShaderNodeTexBrick", {"offset": 0.0 if checker else 0.5}, Vector=g.coord("Object"), Color1=a, Color2=b, Mortar="#8d867c", Scale=1.0, Mortar_Size=grout * 0.5, Brick_Width=size, Row_Height=size if checker else size * 0.5)
    g.pbr(Base_Color=t.outputs[0], Roughness=rough, Coat_Weight=coat, Normal=g.bump(t.outputs[1], -0.4, 0.002))
    MATS[k] = g.m
    return g.m


def walls(w, d, h, mat, floor, ceil=None, open_front=True, x0=None, y0=0.0):
    """a room x in -w/2..w/2, y in y0..y0+d"""
    cube((0, y0 + d + 0.05, h / 2), (w + 0.2, 0.1, h), mat, 0)
    cube((-w / 2 - 0.05, y0 + d / 2, h / 2), (0.1, d, h), mat, 0)
    cube((w / 2 + 0.05, y0 + d / 2, h / 2), (0.1, d, h), mat, 0)
    cube((0, y0 + d / 2, -0.05), (w + 0.2, d + 0.2, 0.1), floor, 0)
    if ceil:
        cube((0, y0 + d / 2, h + 0.05), (w + 0.2, d + 0.2, 0.1), ceil, 0)
    if not open_front:
        cube((0, y0 - 0.05, h / 2), (w + 0.2, 0.1, h), mat, 0)
    sk = pbr("#e8e2d6", 0.5)
    cube((0, y0 + d - 0.01, 0.05), (w, 0.02, 0.1), sk, 0.004)
    for s in (-1, 1):
        cube((s * (w / 2 - 0.01), y0 + d / 2, 0.05), (0.02, d, 0.1), sk, 0.004)


def phone(screen=None, strength=2.0, case="#22252b"):
    """a phone: screen faces -y, top is +z, centre at the origin"""
    e = link(bpy.data.objects.new("phone", None))
    b = cube((0, 0, 0), (0.078, 0.009, 0.160), pbr(case, 0.35), 0.004)
    b.parent = e
    s = plane((0, -0.0048, 0), 0.072, 0.152, image_mat(screen, strength) if screen else emit("#bcd4ff", strength), (math.pi / 2, 0, 0))
    s.parent = e
    for i, (x, z) in enumerate(((0.022, 0.060), (0.022, 0.040))):
        o = lathe([(0.0001, 0), (0.008, 0), (0.008, 0.003), (0.0001, 0.003)], pbr("#0a0a0d", 0.1, coat=1.0), (x, 0.0045, z), 20, (-math.pi / 2, 0, 0))
        o.parent = e
    e["screen"] = s.name
    return e


def lump(name, c, r, mat, seed=1, amp=0.03, f=7, h=0.012, flat=0.0):
    """a heap of cloth"""
    def fn(p):
        d = ell(p, (0, 0, 0), r) - amp * fbm(p * A((1, 1, 1.4)), f, 3, seed) - amp * 0.35 * np.sin((p[:, 0] * 1.3 + p[:, 1]) * f * 9 + 5 * noise(p, f, seed + 3))
        return smax(d, -p[:, 2] - flat, 0.01)
    r = A(r, float)
    v, t, _ = mesh(f"lump2{name}{seed}{amp}{f}{flat}{tuple(r)}", fn, tuple(-r * 1.4), tuple(r * 1.4), h)
    o = meshobj(name, v, t, mat)
    o.location = c
    return o


def counter_img(n):
    """a frame counter: the number under the mark is how many pictures have been taken, of 36"""
    p = os.path.join(TEX, f"counter{n}.png")
    if not os.path.exists(p):
        im = Image.new("RGB", (512, 512), "#e9e1cc")
        d = ImageDraw.Draw(im)
        for k in range(-1, 2):
            q, a = n + k, math.radians(k * 72)
            x, y = 256 + 150 * math.sin(a), 330 - 150 * math.cos(a)
            if q > 36:
                continue
            t = Image.new("L", (260, 260), 0)
            ImageDraw.Draw(t).text((130, 130), str(q), font=font(200 if k == 0 else 92, "Nunito-Bold.ttf"), fill=255, anchor="mm")
            t = t.rotate(-math.degrees(a), resample=Image.BICUBIC)
            im.paste(Image.new("RGB", t.size, "#b3261e" if k == 0 else "#2a2724"), (int(x - 130), int(y - 130)), t)
        d.polygon([(256, 66), (236, 26), (276, 26)], fill="#b3261e")
        im.save(p)
    return p


def old_camera(s=1.0, count=35):
    """dad's old film camera: worn black leatherette, brushed top plate, ridged lens, a frame counter on top. lens to -y"""
    e = link(bpy.data.objects.new("oldcam", None))
    k = ("leatherette",)
    if k not in MATS:
        g = N("leatherette")
        v = g.n("ShaderNodeTexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=g.coord("Object"), Scale=620.0).outputs[0]
        wear = g.noise(30, 5, rough=0.7)
        g.pbr(Base_Color=g.ramp(wear, [(0.35, "#141211"), (0.62, "#1d1a18"), (0.74, "#4a3a2c")]), Roughness=0.55, Normal=g.bump(g.math("MINIMUM", v, 0.12), 0.9, 0.004))
        MATS[k] = g.m
        g = N("brushed")
        nz = g.noise(1.0, 4, vec=g.mapv(g.coord("Object"), (40, 2600, 2600)))
        sc = g.noise(55, 6, rough=0.75)
        g.pbr(Base_Color=g.ramp(sc, [(0.3, "#8f8a7e"), (0.62, "#c4bfb2"), (0.72, "#8a7448")]), Metallic=1.0, Roughness=g.math("ADD", 0.24, g.math("MULTIPLY", nz, 0.16)), Normal=g.bump(nz, 0.12, 0.0006))
        MATS[("brushed",)] = g.m
    lea, sil, blk = MATS[k], MATS[("brushed",)], pbr("#121110", 0.32, 0.6)
    glass = pbr("#0a1220", 0.03, coat=1.0)
    P = [cube((0, 0, 0), (0.135, 0.040, 0.058), lea, 0.007), cube((0, 0, 0.0355), (0.136, 0.041, 0.015), sil, 0.004), cube((0, 0, -0.0315), (0.136, 0.041, 0.006), sil, 0.002), cube((0.002, -0.001, 0.052), (0.046, 0.037, 0.022), sil, 0.006)]
    P += [cube((0.002, -0.0195, 0.052), (0.020, 0.003, 0.011), glass, 0.001), cube((0.002, 0.0185, 0.052), (0.013, 0.004, 0.009), glass, 0.001), cube((0.002, 0.004, 0.0640), (0.018, 0.016, 0.0022), blk, 0.0005)]
    # lens: barrel, two knurled rings, a front rim, the glass
    P.append(lathe([(0.0001, 0), (0.0295, 0), (0.0295, 0.006), (0.0280, 0.007), (0.0280, 0.040), (0.0262, 0.0415), (0.0240, 0.041), (0.0225, 0.034), (0.0001, 0.030)], blk, (0.004, -0.020, -0.004), 64, (math.pi / 2, 0, 0)))
    P.append(lathe([(0.0001, 0), (0.0215, 0.001), (0.016, 0.005), (0.008, 0.0072), (0.0001, 0.0078)], glass, (0.004, -0.049, -0.004), 48, (math.pi / 2, 0, 0)))
    for y0, w_, n_ in ((-0.0275, 0.009, 60), (-0.0440, 0.007, 60)):
        for a in np.linspace(0, 2 * math.pi, n_, endpoint=False):
            P.append(cube((0.004 + 0.0284 * math.cos(a), y0, -0.004 + 0.0284 * math.sin(a)), (0.0016, w_, 0.0016), blk, 0, (0, -a, 0)))
    P.append(lathe([(0.0283, 0), (0.0287, 0.0005), (0.0287, 0.0015), (0.0283, 0.002)], pbr("#d9d2c0", 0.4), (0.004, -0.0345, -0.004), 64, (math.pi / 2, 0, 0)))
    # rewind crank, speed dial, shutter button, advance lever
    P.append(lathe([(0.0001, 0), (0.0105, 0), (0.0110, 0.001), (0.0110, 0.0065), (0.0098, 0.0075), (0.0001, 0.0075)], sil, (-0.050, 0, 0.043), 40))
    P.append(cube((-0.047, 0, 0.0512), (0.016, 0.0035, 0.0018), sil, 0.0006))
    P.append(lathe([(0.0001, 0), (0.0090, 0), (0.0090, 0.006), (0.0001, 0.0066)], blk, (0.0330, 0.003, 0.043), 40))
    for a in np.linspace(0, 2 * math.pi, 36, endpoint=False):
        P.append(cube((0.0330 + 0.0091 * math.cos(a), 0.003 + 0.0091 * math.sin(a), 0.046), (0.0008, 0.0008, 0.0056), blk, 0, (0, 0, a)))
    P.append(lathe([(0.0001, 0), (0.0045, 0), (0.0045, 0.0035), (0.0036, 0.0040), (0.0036, 0.0064), (0.0001, 0.0060)], sil, (0.0480, -0.011, 0.043), 32))
    P.append(cube((0.0585, 0.0165, 0.0462), (0.022, 0.0045, 0.0020), sil, 0.0009, (0, 0, -0.35)))
    # the counter: a printed disc sunk under a small glass
    P.append(lathe([(0.0062, -0.0005), (0.0080, -0.0005), (0.0080, 0.0026), (0.0072, 0.0032), (0.0062, 0.0024)], sil, (0.0535, 0.0055, 0.0430), 48))
    a_ = np.linspace(0, 2 * math.pi, 49)[:-1]
    dsc = meshobj("counter", np.stack([0.0064 * np.cos(a_), 0.0064 * np.sin(a_), 0 * a_], -1), [list(range(48))], image_mat(counter_img(count), 0.0, 0.6), smooth=False)
    uv = dsc.data.uv_layers.new(name="uv")
    uv.data.foreach_set("uv", np.stack([0.5 - 0.5 * np.cos(a_), 0.5 - 0.5 * np.sin(a_)], -1).astype(np.float32).ravel())
    dsc.location = (0.0535, 0.0055, 0.04575)
    P.append(dsc)
    cu = bpy.data.curves.new("strap", "CURVE")
    cu.dimensions, cu.extrude, cu.bevel_depth = "3D", 0.007, 0.001
    sp = cu.splines.new("BEZIER")
    pts = [(-0.068, 0, 0.03), (-0.115, -0.03, -0.022), (-0.07, -0.10, -0.028), (0.02, -0.125, -0.028), (0.12, -0.09, -0.028), (0.125, -0.01, -0.02), (0.068, 0, 0.03)]
    sp.bezier_points.add(len(pts) - 1)
    for b, q in zip(sp.bezier_points, pts):
        b.co, b.handle_left_type, b.handle_right_type = q, "AUTO", "AUTO"
    cu.materials.append(pbr("#7a3f28", 0.7, bump=(300, 0.5, 0.001)))
    st = link(bpy.data.objects.new("strap", cu))
    st.name = "strap"
    P.append(st)
    for o in P:
        o.parent = e
    e.scale = (s,) * 3
    return e


def pendant(e=26, z=1.72):
    """the lamp over the kitchen table"""
    lathe([(0.02, 0.17), (0.17, 0.0), (0.165, 0.0), (0.015, 0.165)], pbr("#3c7a78", 0.4), (-0.55, 1.75, z), 40)
    cyl((-0.55, 1.75, z + 0.15), (-0.55, 1.75, 2.6), 0.005, pbr("#222222", 0.5))
    lathe([(0.0001, -0.03), (0.02, -0.024), (0.03, 0.0), (0.02, 0.024), (0.0001, 0.03)], emit("#ffd29a", 9), (-0.55, 1.75, z + 0.035), 20)
    return light("SPOT", (-0.55, 1.75, z + 0.03), (-0.55, 1.75, 0), e, "#ffc684", 0.05, angle=2.35, blend=0.8)


def hall_behind():
    """what is behind her at night: a wall, a lamp left on for somebody"""
    cube((-0.3, -1.95, 1.3), (5.0, 0.1, 2.6), pbr("#c9b48c", 0.9, var=0.05), 0)
    cube((-1.15, -1.72, 0.40), (0.55, 0.34, 0.80), wood("#6b4a34", 0.8), 0.01)
    lathe([(0.0001, 0), (0.06, 0), (0.05, 0.02), (0.018, 0.05), (0.03, 0.14), (0.012, 0.24), (0.0001, 0.24)], pbr("#8fa7a0", 0.25, coat=0.6), (-1.15, -1.72, 0.80), 32)
    lathe([(0.10, 0.26), (0.15, 0.02)], emit("#ffc27a", 2.2), (-1.15, -1.72, 1.02), 40)
    light("POINT", (-1.15, -1.70, 1.16), (0, 0, 0), 14, "#ffb468", 0.06)
    frame_pic((0.10, -1.895, 1.55), 0.42, 0.42, f"{TEX}/p_two.png", (math.pi / 2, 0, math.pi), "#3a2c22")


def doorway():
    """the bedroom door, seen from the bed: a dark wall, an open door, a lit hall behind it"""
    wall = pbr("#4d5f72", 0.9, var=0.05, bump=(60, 0.08, 0.002))
    x0, x1, h = 0.12, 0.98, 2.05
    cube(((-1.8 + x0) / 2, -0.05, 1.3), (x0 + 1.8, 0.1, 2.6), wall, 0)
    cube(((1.8 + x1) / 2, -0.05, 1.3), (1.8 - x1, 0.1, 2.6), wall, 0)
    cube(((x0 + x1) / 2, -0.05, (2.6 + h) / 2), (x1 - x0, 0.1, 2.6 - h), wall, 0)
    fr = pbr("#d9d4c8", 0.5)
    for x in (x0 - 0.035, x1 + 0.035):
        cube((x, 0.0, h / 2), (0.07, 0.14, h + 0.07), fr, 0.006)
    cube(((x0 + x1) / 2, 0.0, h + 0.035), (x1 - x0 + 0.14, 0.14, 0.07), fr, 0.006)
    cube((x1 + 0.02, 0.40, h / 2), (0.04, 0.82, h - 0.02), pbr("#cfc8b8", 0.5), 0.006)
    hall = pbr("#d8b98a", 0.9, var=0.05)
    cube((0.5, -1.65, 1.3), (3.2, 0.1, 2.6), hall, 0)
    cube((0.5, -0.85, -0.05), (3.2, 1.6, 0.1), wood("#6b4a34", 0.8, key="fl"), 0)
    cube((0.5, -0.85, 2.65), (3.2, 1.6, 0.1), hall, 0)
    light("AREA", (0.1, -0.95, 2.5), (0.45, -0.75, 0), 26, "#ffbe78", 0.6)


def frame_pic(c, w, h, img, rot=(math.pi / 2, 0, 0), col="#2f2a26", emi=0):
    cube(c, (w + 0.05, 0.02, h + 0.05), pbr(col, 0.4), 0.004, (rot[0] - math.pi / 2, rot[1], rot[2]))
    n = Euler(rot).to_matrix() @ Vector((0, 0, 1))
    return plane(tuple(Vector(c) + n * 0.0115), w, h, image_mat(img), rot)


def poster(fn, kind):
    p = os.path.join(TEX, fn)
    if os.path.exists(p):
        return p
    im = Image.new("RGB", (600, 850), "#1d2433")
    d = ImageDraw.Draw(im)
    if kind == "moon":
        for i in range(850):
            d.line([(0, i), (600, i)], fill=(24 + i // 14, 28 + i // 22, 62 + i // 9))
        d.ellipse((150, 170, 450, 470), fill="#f2dfb0")
        for x, y, r in ((230, 260, 34), (340, 230, 20), (360, 360, 44), (260, 390, 18)):
            d.ellipse((x - r, y - r, x + r, y + r), fill="#dcc48c")
        d.polygon([(0, 850), (0, 660), (150, 560), (290, 690), (420, 590), (600, 720), (600, 850)], fill="#141a2c")
    elif kind == "band":
        d.rectangle((0, 0, 600, 850), fill="#d94b34")
        for k in range(9):
            d.arc((60 + k * 26, 180 + k * 26, 540 - k * 26, 660 - k * 26), 0, 360, fill="#f5e3c0", width=9)
        d.text((300, 90), "LOUD", font=font(110), fill="#f5e3c0", anchor="mm")
        d.text((300, 760), "QUIET", font=font(110), fill="#f5e3c0", anchor="mm")
    im.save(p)
    return p


# ------------------------------------------------------------------------------------------------ bedroom
def bedroom(rain=True):
    wall = pbr("#4d5f72", 0.9, var=0.05, bump=(60, 0.08, 0.002))
    walls(3.6, 3.6, 2.6, wall, wood("#6b4a34", 0.8, key="fl"), pbr("#cfd2d6", 0.95))
    # bed along the left wall, headboard at the back
    cube((-1.18, 2.55, 0.20), (1.08, 2.0, 0.28), wood("#5b3b28"), 0.015)
    cube((-1.18, 3.52, 0.62), (1.12, 0.06, 1.05), wood("#5b3b28"), 0.02)
    cube((-1.18, 2.55, 0.42), (1.02, 1.94, 0.20), cloth("#c9ced6", 700), 0.06)
    lump("pillow", (-1.20, 3.28, 0.60), (0.33, 0.20, 0.10), cloth("#dfe3e8", 700), 2, 0.007, 5, 0.010, 0.08)

    def duvet(u, v):
        x, y = -1.78 + 1.22 * u, 1.52 + 1.25 * v
        p = np.stack([x, y, 0 * x], -1).reshape(-1, 3)
        z = 0.565 + 0.035 * fbm(p, 4.5, 4, 3).reshape(x.shape) + 0.018 * np.sin(x * 26 + 5 * noise(p, 3, 8).reshape(x.shape)) * np.exp(-((v - 0.75) / 0.3) ** 2)
        ov = np.clip((u - 0.86) / 0.14, 0, 1)
        return x - 0.05 * ov, y + 0.04 * noise(p, 5, 2).reshape(x.shape), z - 0.34 * ov ** 1.3
    grid(110, 110, duvet, cloth("#3e5c86", 500, var=0.16), "duvet", thick=0.018)
    # window: night, rain on the glass, blue street light
    cube((0.75, 3.575, 1.55), (1.12, 0.05, 1.12), pbr("#d9d4c8", 0.5), 0.01)
    plane((0.75, 3.545, 1.55), 1.0, 1.0, emit("#1c2f52", 1.1), (math.pi / 2, 0, 0))
    for x in (0.75,):
        cube((x, 3.54, 1.55), (0.035, 0.03, 1.0), pbr("#d9d4c8", 0.5), 0.004)
    cube((0.75, 3.54, 1.55), (1.0, 0.03, 0.035), pbr("#d9d4c8", 0.5), 0.004)
    r = np.random.default_rng(2)
    for i in range(12):
        lp = emit(("#ffb45e", "#ffd9a0", "#7fa8ff", "#ff7a5a")[i % 4], 5)
        o = lathe([(0.0001, 0), (1, 0), (0.0001, 0.02)], lp, (r.uniform(0.3, 1.2), 3.54, r.uniform(1.1, 1.55)), 16, (math.pi / 2, 0, 0))
        o.scale = (r.uniform(0.008, 0.02),) * 3
    for s, x in ((-1, 0.12), (1, 1.38)):
        grid(60, 20, lambda u, v: (x + (u - 0.5) * 0.30, 3.50 + 0.022 * np.sin(u * 38), 0.85 + 1.42 * v), cloth("#7c4a3a", 600), "curtain")
    cyl((-0.05, 3.50, 2.28), (1.55, 3.50, 2.28), 0.012, pbr("#3a3a3a", 0.4, 0.8))
    # desk under the window, its clutter, and the shelf with the camera
    cube((0.80, 3.18, 0.74), (1.45, 0.62, 0.035), wood("#a8764a"), 0.006)
    for x in (0.12, 1.48):
        cube((x, 3.18, 0.36), (0.04, 0.56, 0.72), wood("#a8764a"), 0.004)
    lap = cube((0.78, 3.22, 0.768), (0.36, 0.25, 0.016), pbr("#8b8f96", 0.35, 0.7), 0.006)
    cube((0.78, 3.375, 0.885), (0.36, 0.012, 0.24), pbr("#8b8f96", 0.35, 0.7), 0.006, (-0.25, 0, 0))
    for i, (x, y, h_, c) in enumerate(((0.33, 3.10, 0.12, "#c43d3d"), (0.41, 3.20, 0.12, "#2e7fc2"), (0.27, 3.24, 0.12, "#c43d3d"), (1.18, 3.05, 0.09, "#e9e2d0"))):
        lathe([(0.0001, 0), (0.030, 0), (0.033, 0.008), (0.033, h_ - 0.01), (0.027, h_), (0.0001, h_ - 0.002)], pbr(c, 0.3, 0.5 if i < 3 else 0), (x, y, 0.758), 28)
    for i, (c, w) in enumerate((("#b8503a", 0.030), ("#2f5d62", 0.024), ("#d8a43a", 0.034), ("#4a3b6b", 0.022))):
        cube((1.27 + 0.01 * i, 3.26, 0.775 + sum((0.030, 0.024, 0.034, 0.022)[:i]) + w / 2), (0.21, 0.15, w), pbr(c, 0.7), 0.003, (0, 0, 0.12 * (-1) ** i))
    # shelf over the bed's foot side wall
    cube((-0.50, 3.50, 1.62), (0.72, 0.18, 0.025), wood("#a8764a"), 0.004)
    oc = old_camera()
    oc.location, oc.rotation_euler = (-0.42, 3.48, 1.664), (0, 0, 0.18)
    for i, (c, h_, w) in enumerate((("#d8674a", 0.22, 0.028), ("#e6dcc2", 0.19, 0.035), ("#38627e", 0.23, 0.022), ("#7a8a4a", 0.20, 0.03))):
        cube((-0.80 + sum((0.028, 0.035, 0.022, 0.03)[:i]) + w / 2, 3.50, 1.633 + h_ / 2), (w, 0.14, h_), pbr(c, 0.7), 0.003)
    frame_pic((-1.35, 3.585, 1.85), 0.46, 0.65, poster("moon.png", "moon"))
    frame_pic((-1.79, 2.3, 1.75), 0.46, 0.65, poster("band.png", "band"), (math.pi / 2, 0, math.pi / 2))
    # floor: clothes, a backpack, shoes, a charger
    lump("heap", (0.05, 2.15, 0.02), (0.36, 0.28, 0.13), cloth("#6d3f3f"), 4, 0.05, 6, 0.014, 0.02)
    lump("heap2", (0.42, 2.42, 0.02), (0.27, 0.22, 0.10), cloth("#c2b59a"), 7, 0.045, 7, 0.013, 0.02)
    lump("heap3", (0.62, 1.70, 0.01), (0.25, 0.19, 0.06), cloth("#37506b"), 9, 0.04, 8, 0.012, 0.01)
    lump("pack", (1.45, 2.42, 0.22), (0.17, 0.13, 0.24), cloth("#2d3a31"), 11, 0.018, 7, 0.012, 0.22)
    cube((-0.42, 3.30, 0.26), (0.40, 0.38, 0.52), wood("#a8764a"), 0.01)
    lamp = lathe([(0.0001, 0), (0.055, 0), (0.055, 0.012), (0.010, 0.02), (0.008, 0.22), (0.0001, 0.22)], pbr("#b08d57", 0.3, 0.9), (-0.40, 3.34, 0.52), 28)
    sh = lathe([(0.065, 0.20), (0.095, 0.05)], pbr("#e9d5b0", 0.9), (-0.40, 3.34, 0.55), 36)
    rug = lathe([(0.0001, 0.0), (0.72, 0.0), (0.72, 0.012), (0.0001, 0.012)], cloth("#8a5a4a", 300, var=0.2), (0.35, 1.75, 0.001), 60)
    return dict(lamp=(-0.40, 3.34, 0.70), oldcam=oc)


def night_light(moon=1.0, fill=1.0):
    light("AREA", (0.75, 3.40, 1.75), (-0.4, 1.6, 0.5), 62 * moon, "#93aeea", 0.95, 0.95)
    light("AREA", (1.2, 0.2, 2.4), (-0.6, 2.4, 0.6), 16 * fill, "#8393b8", 1.6)
    world("#2b3140", 0.6, 1.5)


# ------------------------------------------------------------------------------------------------ outside
def sky(top="#3f7fd0", low="#ffd9a8", strength=1.0, sun=(0, -1, 0.35)):
    w = world(low, strength, 6)
    t = w.node_tree
    co = t.nodes.new("ShaderNodeTexCoord")
    sp = t.nodes.new("ShaderNodeSeparateXYZ")
    rp = t.nodes.new("ShaderNodeValToRGB")
    rp.color_ramp.elements[0].position, rp.color_ramp.elements[0].color = 0.0, (*srgb(low), 1)
    rp.color_ramp.elements[1].position, rp.color_ramp.elements[1].color = 0.45, (*srgb(top), 1)
    t.links.new(co.outputs["Generated"], sp.inputs[0])
    t.links.new(sp.outputs[2], rp.inputs[0])
    t.links.new(rp.outputs[0], t.nodes["Background"].inputs[0])
    return w


def grass(w=9, d=9, n=60000, c="#5f8a34", y0=-4.0, h=0.05):
    import head as H
    r = np.random.default_rng(1)
    g = plane((0, y0 + d / 2, 0), w + 30, d + 30, pbr("#4d6b2a", 1.0, var=0.25))
    p = np.stack([r.uniform(-w / 2, w / 2, n), y0 + d * r.random(n) ** 1.3, 0 * np.zeros(n)], -1)
    u = np.linspace(0, 1, 4)
    dirv = np.stack([r.normal(0, 0.45, n), r.normal(0, 0.45, n), np.ones(n)], -1)
    L = h * r.uniform(0.6, 1.5, n)
    P = p[:, None] + dirv[:, None] * (u[None, :, None] * L[:, None, None])
    P[..., 0] += (u ** 2)[None] * (dirv[:, 0] * L)[:, None]
    k = ("grass", c)
    if k not in MATS:
        m = N("grass")
        info = m.n("ShaderNodeHairInfo")
        b = A(srgb(c))
        col = m.ramp(info.outputs["Random"], [(0, tuple(b * 0.6)), (0.6, tuple(b)), (1, tuple(np.minimum(1, b * A((1.7, 1.35, 1.0)))))])
        m.pbr(Base_Color=col, Roughness=0.6, Subsurface_Weight=0.0)
        MATS[k] = m.m
    H.curves_obj("grass", P, 0.0016 * (1 - 0.8 * u), MATS[k])


def tree(c, s=1.0, col="#4f7d33", seed=1, n=26000):
    """a trunk, limbs, and a crown of separate leaves"""
    r = np.random.default_rng(seed)
    bark = pbr("#5c4330", 0.9, bump=(40, 0.8, 0.01))
    cyl(c, (c[0], c[1], c[2] + 1.7 * s), 0.11 * s, bark, r2=0.075 * s)
    blobs = []
    for i in range(15):
        a, e = r.uniform(0, 6.28), r.uniform(-0.25, 1.0)
        q = A((math.cos(a) * 0.75 * (1 - 0.45 * abs(e)), math.sin(a) * 0.75 * (1 - 0.45 * abs(e)), 2.25 + 0.75 * e))
        blobs.append((q, r.uniform(0.36, 0.55)))
        cyl((c[0], c[1], c[2] + 1.6 * s), tuple(A(c) + q * s), 0.05 * s, bark, 8, r2=0.012 * s)
    bi = r.integers(0, len(blobs), n)
    d = r.normal(size=(n, 3))
    d /= length(d)[:, None]
    p = (A([blobs[i][0] for i in bi]) + d * A([blobs[i][1] for i in bi])[:, None] * (r.random(n) ** 0.35)[:, None]) * s + A(c)
    u = np.cross(d + 0.7 * r.normal(size=(n, 3)), r.normal(size=(n, 3)))
    u /= length(u)[:, None]
    w = np.cross(u, d)
    w /= length(w)[:, None]
    L = (0.050 * s * r.uniform(0.7, 1.3, n))[:, None]
    V = np.stack([p - u * L, p - w * L * 0.55, p + u * L, p + w * L * 0.55], 1).reshape(-1, 3)
    F = np.arange(4 * n).reshape(-1, 4)
    k = ("leaf", col)
    if k not in MATS:
        g = N("leaf")
        b = A(srgb(col))
        cr = g.ramp(g.noise(2.5, 3), [(0.3, tuple(b * 0.55)), (0.55, tuple(b)), (0.8, tuple(np.minimum(1, b * A((2.0, 1.6, 0.9)))))])
        g.pbr(Base_Color=cr, Roughness=0.55, Transmission_Weight=0.0, Subsurface_Weight=0.0)
        MATS[k] = g.m
    pyobj("leaves", V.tolist(), F.tolist(), MATS[k])


def yard():
    grass(8, 8.5, 70000)
    f = wood("#b98a5c", 0.7, 0.8, "fence")
    for i in range(46):
        cube((-5.0 + i * 0.22, 3.6, 0.82), (0.20, 0.025, 1.64 + 0.02 * math.sin(i * 7)), f, 0.004)
    tree((-2.7, 4.6, 0), 1.25, seed=1)
    tree((2.4, 5.2, 0), 1.5, "#5f8a3a", 2)
    tree((0.2, 6.6, 0), 1.7, "#466f35", 3)
    # bunting along the fence, a table with a cake
    cols = ("#e8543f", "#f2b53a", "#3c8f8a", "#f4ead6")
    for i in range(22):
        u = i / 21
        x, z = -2.6 + 5.2 * u, 1.86 - 0.26 * math.sin((u * 2 % 1) * math.pi)
        pyobj("flag", [(x - 0.075, 3.50, z), (x + 0.075, 3.50, z), (x, 3.50, z - 0.17)], [(0, 1, 2)], cloth(cols[i % 4], 700))
    cube((1.75, 2.75, 0.72), (1.1, 0.62, 0.04), cloth("#f3efe6", 700), 0.01)
    cube((1.75, 2.75, 0.36), (1.09, 0.61, 0.71), cloth("#f3efe6", 700), 0.02)
    lathe([(0.0001, 0), (0.15, 0), (0.15, 0.11), (0.0001, 0.11)], pbr("#f2c0cb", 0.6), (1.7, 2.62, 0.74), 40)


def sunset(energy=4.2, az=0.35, el=0.42):
    """low sun behind the photographer"""
    sky("#5b8fd0", "#ffcf98", 0.85)
    d = Vector((math.sin(az) * 10, -10, 10 * el))
    return light("SUN", tuple(d), (0, 0, 0), energy, "#ffc27d", 0.012)


# ------------------------------------------------------------------------------------------------ school
def hallway(n=13):
    walls(2.9, 14, 2.75, pbr("#d9cdb4", 0.85, var=0.04), tiles("#c9bfa9", "#b7ab92", 0.45, 0.16, coat=0.3), pbr("#e9e6df", 0.95), y0=-3.0)
    cols = ("#35707a", "#2f6570")
    for s in (-1, 1):
        for i in range(30):
            y = -2.8 + i * 0.42
            if s == 1 and 14 <= i <= 16:
                continue
            m = pbr(cols[i % 2], 0.38, 0.25, bump=(9, 0.05, 0.003))
            cube((s * 1.33, y, 0.98), (0.24, 0.405, 1.86), m, 0.008)
            for k in range(3):
                cube((s * 1.207, y, 1.72 - k * 0.035), (0.006, 0.24, 0.010), pbr("#1d3f46", 0.6), 0)
            cube((s * 1.200, y + 0.13, 1.08), (0.020, 0.022, 0.075), pbr("#b9b6ae", 0.3, 0.9), 0.004)
    for i in range(6):
        plane((0, -1.8 + i * 2.2, 2.74), 0.55, 1.15, emit("#fff3dc", 3.6), (math.pi, 0, 0))
        light("AREA", (0, -1.8 + i * 2.2, 2.70), (0, -1.8 + i * 2.2, 0), 21, "#ffeccc", 0.6, 1.2)
    plane((0, 10.9, 1.45), 1.7, 2.3, emit("#e6f1ff", 3.4), (math.pi / 2, 0, 0))
    light("AREA", (0, 10.7, 1.6), (0, 0, 1.0), 105, "#dcecff", 1.7, 2.2)
    world("#c3c0ba", 0.26, 2.0)


def desk(x, y, rot=0.0, clutter=True, seed=0):
    r = np.random.default_rng(seed)
    e = link(bpy.data.objects.new("desk", None))
    P = [cube((0, 0, 0.72), (0.60, 0.44, 0.024), wood("#c79a63", 1.2, 0.4), 0.008)]
    st = pbr("#6e747c", 0.35, 0.8)
    for sx in (-1, 1):
        for sy in (-1, 1):
            P.append(cyl((sx * 0.27, sy * 0.19, 0), (sx * 0.25, sy * 0.17, 0.71), 0.011, st, 10))
    # chair behind (toward +y the student sits, facing -y)
    seat = pbr("#2f6f8f", 0.45)
    P += [cube((0, 0.52, 0.45), (0.38, 0.38, 0.022), seat, 0.010), cube((0, 0.72, 0.73), (0.38, 0.022, 0.24), seat, 0.010, (-0.14, 0, 0))]
    for sx in (-1, 1):
        P.append(cyl((sx * 0.16, 0.36, 0), (sx * 0.16, 0.38, 0.44), 0.010, st, 10))
        P.append(cyl((sx * 0.16, 0.71, 0), (sx * 0.16, 0.70, 0.66), 0.010, st, 10))
    if clutter:
        c = ("#d9d4c4", "#c4553f", "#3e6f9e", "#e2b13c")[seed % 4]
        P.append(cube((r.uniform(-0.12, 0.12), -0.02, 0.738), (0.20, 0.27, 0.014), pbr(c, 0.7), 0.003, (0, 0, r.uniform(-0.3, 0.3))))
        P.append(cyl((0.18, -0.08, 0.738), (0.20, 0.06, 0.738), 0.004, pbr("#e2b13c", 0.5), 8))
    for o in P:
        o.parent = e
    e.location, e.rotation_euler = (x, y, 0), (0, 0, rot)
    return e


def classroom():
    """students face -y; the teacher's end is y<0; the back row is at y=4.4"""
    walls(6.4, 7.6, 2.9, pbr("#dcd5c2", 0.9, var=0.04), tiles("#b9a98c", "#ab9a7c", 0.5, 0.35), pbr("#eceae4", 0.95), y0=-1.6)
    p = os.path.join(TEX, "board.png")
    if not os.path.exists(p):
        im = Image.new("RGB", (900, 500), "#c9a36a")
        d = ImageDraw.Draw(im)
        r = np.random.default_rng(1)
        for i in range(17):
            x, y = r.integers(20, 760), r.integers(20, 380)
            c = ["#f4efe2", "#e8c6b0", "#bcd7d9", "#f0dd93", "#d8d3ea"][i % 5]
            d.rectangle((x, y, x + 110, y + 90), fill=c)
            for k in range(4):
                d.line((x + 10, y + 20 + k * 16, x + 95 - 9 * (k % 3), y + 20 + k * 16), fill="#8a8378", width=3)
        im.save(p)
    frame_pic((1.2, 5.98, 1.65), 2.2, 1.2, p, col="#8a6540")
    # windows on his left (+x), sun coming in
    for y in (0.4, 2.2, 4.0):
        plane((3.18, y, 1.75), 1.25, 1.35, emit("#dcecff", 5.0), (math.pi / 2, 0, -math.pi / 2))
        for dy in (-0.63, 0, 0.63):
            cube((3.16, y + dy, 1.75), (0.05, 0.05, 1.4), pbr("#f0ece2", 0.5), 0.005)
        light("AREA", (3.05, y, 1.8), (0, y - 0.3, 0.4), 60, "#fff0d6", 1.2, 1.3)
    light("AREA", (-0.5, 1.5, 2.8), (-0.5, 1.5, 0), 60, "#e8ecff", 3.0)
    world("#c8c4ba", 0.55, 2.5)


# ------------------------------------------------------------------------------------------------ kitchen
def outside(night):
    """what is on the other side of the kitchen window: a street of roofs and trees, thrown out of focus"""
    p = os.path.join(TEX, f"outside{int(night)}.png")
    if os.path.exists(p):
        return p
    W, H_ = 640, 600
    y = np.linspace(0, 1, H_)[:, None, None]
    st = [(0, "#0a1226"), (.6, "#16244a"), (1, "#2c3a62")] if night else [(0, "#7f93b8"), (.35, "#e0a98c"), (.62, "#ffb765"), (.80, "#ffd58a"), (1, "#ffc06a")]
    g = np.stack([np.interp(y[:, 0, 0], [a for a, _ in st], [int(c[1 + 2 * k:3 + 2 * k], 16) for _, c in st]) for k in range(3)], -1)[:, None].repeat(W, 1)
    im = Image.fromarray(g.astype("uint8"))
    d = ImageDraw.Draw(im)
    r = np.random.default_rng(3)
    far, near = ("#121b36", "#0a1022") if night else ("#9c6a58", "#4a3a38")
    if not night:
        d.ellipse((400, 330, 470, 400), fill="#fff6dc")
    for x in range(-20, W, 13):
        h = 70 + 34 * math.sin(x * .021) + r.uniform(0, 26)
        d.ellipse((x - 26, H_ - 150 - h, x + 26, H_ - 80), fill=far)
    d.rectangle((0, H_ - 150, W, H_), fill=far)
    for x0, w, h in ((-30, 230, 130), (250, 190, 105), (470, 220, 150)):
        d.polygon([(x0, H_), (x0, H_ - h), (x0 + w / 2, H_ - h - 62), (x0 + w, H_ - h), (x0 + w, H_)], fill=near)
        for k in range(3):
            if r.random() < .8:
                d.rectangle((x0 + 26 + k * w / 3.3, H_ - h + 22, x0 + 54 + k * w / 3.3, H_ - h + 58), fill="#ffcf7a")
    im.filter(ImageFilter.GaussianBlur(7)).save(p)
    return p


def kitchen(time="evening"):
    walls(4.4, 4.0, 2.6, pbr("#e3cfa4", 0.88, var=0.04), tiles("#c58f63", "#b57f54", 0.32, 0.35), pbr("#efe9dc", 0.95))
    cab, top_ = pbr("#6d8b74", 0.5), pbr("#e9e2d4", 0.25, var=0.06, coat=0.3)
    # back counter with sink and window; fridge at the right end
    for i, x in enumerate((-1.92, -1.36, -0.80, -0.24, 0.32)):
        cube((x, 3.70, 0.44), (0.55, 0.58, 0.88), cab, 0.004)
        cube((x, 3.402, 0.46), (0.47, 0.012, 0.70), pbr("#769680", 0.5), 0.006)
        cube((x + 0.17, 3.385, 0.70), (0.09, 0.018, 0.016), pbr("#c9a45c", 0.3, 0.9), 0.005)
        if i not in (1, 2):
            cube((x, 3.83, 1.92), (0.55, 0.32, 0.72), cab, 0.004)
            cube((x, 3.665, 1.92), (0.47, 0.012, 0.64), pbr("#769680", 0.5), 0.006)
    cube((-0.80, 3.69, 0.90), (2.82, 0.64, 0.04), top_, 0.008)
    plane((-0.80, 3.985, 1.12), 2.8, 0.42, tiles("#efe8da", "#e6ddcb", 0.15, 0.2, 0.01, False, "bs"), (math.pi / 2, 0, 0))
    night = time == "night"
    cube((-1.08, 3.985, 1.86), (1.10, 0.03, 1.02), pbr("#f0ebe0", 0.5), 0.01)
    plane((-1.08, 3.965, 1.86), 1.0, 0.92, image_mat(outside(night), 1.0 if night else 2.3), (math.pi / 2, 0, 0))
    cube((-1.08, 3.955, 1.86), (0.03, 0.03, 0.92), pbr("#f0ebe0", 0.5), 0.004)
    cube((-1.08, 3.955, 1.80), (1.0, 0.03, 0.025), pbr("#f0ebe0", 0.5), 0.004)
    for s in (-1, 1):  # half curtains, tied back
        grid(46, 24, lambda u, v, s=s: (-1.08 + s * (0.50 - (u - 0.5) * (0.24 - 0.09 * np.sin(v * 3.1))), 3.93 + 0.016 * np.sin(u * 34 + v * 2), 1.38 + 0.96 * v), cloth("#d9c7a0", 600), "curtk")
    cyl((-1.68, 3.93, 2.36), (-0.48, 3.93, 2.36), 0.008, pbr("#8a744a", 0.35, 0.9))
    cyl((-1.08, 3.84, 0.92), (-1.08, 3.84, 1.16), 0.014, pbr("#c8c8c8", 0.15, 1))
    cyl((-1.08, 3.84, 1.16), (-1.08, 3.68, 1.18), 0.012, pbr("#c8c8c8", 0.15, 1))
    for i, (x, c, h_) in enumerate(((-0.35, "#c4553f", 0.16), (-0.22, "#e2b13c", 0.13), (-0.10, "#3c7a78", 0.10))):
        lathe([(0.0001, 0), (0.05, 0), (0.052, 0.01), (0.052, h_), (0.045, h_ + 0.008), (0.015, h_ + 0.012), (0.0001, h_ + 0.025)], pbr(c, 0.3, coat=0.5), (x, 3.78, 0.92), 32)
    lathe([(0.0001, 0), (0.06, 0), (0.075, 0.09), (0.07, 0.09), (0.0001, 0.07)], pbr("#b5653f", 0.8), (-1.45, 3.86, 0.92), 28)
    lump("plant", (-1.45, 3.86, 1.09), (0.11, 0.09, 0.10), pbr("#4f8a4a", 0.7, var=0.3), 5, 0.05, 13, 0.008, 0.1)
    # table
    cube((-0.55, 1.75, 0.74), (1.35, 0.85, 0.04), wood("#a86f42", 1.0, 0.35), 0.012)
    for sx in (-1, 1):
        for sy in (-1, 1):
            cube((-0.55 + sx * 0.60, 1.75 + sy * 0.35, 0.36), (0.055, 0.055, 0.72), wood("#a86f42", 1.0, 0.35), 0.008)
    fr = fridge()
    if not night:
        light("AREA", (-1.08, 3.85, 1.95), (-0.4, 1.5, 0.7), 88, "#ffbe88", 1.0, 0.9)
        light("SPOT", (-2.05, 3.55, 2.45), (0.35, 1.75, 0.95), 200, "#ffc493", 0.07, angle=1.15, blend=0.6)
        lathe([(0.02, 0.17), (0.17, 0.0), (0.165, 0.0), (0.015, 0.165)], pbr("#3c7a78", 0.4), (-0.55, 1.75, 1.72), 40)
        cyl((-0.55, 1.75, 1.87), (-0.55, 1.75, 2.6), 0.005, pbr("#222222", 0.5))
        light("POINT", (-0.55, 1.75, 1.70), (0, 0, 0), 15, "#ffd29a", 0.05)
        light("AREA", (1.4, -0.6, 2.2), (-0.4, 1.9, 0.9), 15, "#dfe4f2", 1.4)
        world("#b9b4bd", 0.24, 1.6)
    else:
        light("AREA", (-1.08, 3.85, 1.95), (0.2, 1.8, 0.4), 26, "#8ca5de", 1.0, 0.9)
        light("AREA", (-1.6, 0.2, 2.3), (0.6, 2.8, 0.8), 18.0, "#7486ae", 1.5)
        world("#242a39", 0.6, 1.5)
    return fr


def fridge(c=(1.42, 3.62)):
    """fridge at the right of the back wall; door hinged on its right, opening toward the camera"""
    x, y = c
    wh = pbr("#dfe6e4", 0.28, coat=0.4)
    e = link(bpy.data.objects.new("fr", None))
    for o in (cube((x, y + 0.34, 0.90), (0.76, 0.03, 1.80), wh, 0.004), cube((x - 0.365, y, 0.90), (0.03, 0.70, 1.80), wh, 0.004), cube((x + 0.365, y, 0.90), (0.03, 0.70, 1.80), wh, 0.004), cube((x, y, 1.785), (0.76, 0.70, 0.03), wh, 0.004), cube((x, y, 0.06), (0.76, 0.70, 0.12), wh, 0.004)):
        o.parent = e
    lin = pbr("#f4f8fa", 0.3)
    cube((x, y + 0.32, 0.95), (0.70, 0.01, 1.62), lin, 0)
    for z in (0.42, 0.75, 1.08, 1.40):
        cube((x, y + 0.02, z), (0.70, 0.58, 0.012), pbr("#cfe3ea", 0.1, coat=1.0), 0.003)
    r = np.random.default_rng(4)
    cols = ("#d9442f", "#f0b429", "#5a9a4a", "#f4efe4", "#e88a3a", "#7a4a8a", "#3b7fb0")
    k = 0
    for z in (0.426, 0.756, 1.086, 1.406):
        for xx in (-0.26, -0.13, 0.0, 0.12, 0.25):
            if r.random() < 0.8:
                h_, rd = r.uniform(0.09, 0.24), r.uniform(0.032, 0.052)
                if k % 3 == 1:
                    cube((x + xx, y + r.uniform(-0.1, 0.1), z + h_ / 2), (rd * 2, rd * 2, h_), pbr(cols[k % 7], 0.5), 0.005)
                else:
                    lathe([(0.0001, 0), (rd, 0), (rd, h_ * 0.7), (rd * 0.5, h_ * 0.88), (rd * 0.5, h_), (0.0001, h_)], pbr(cols[k % 7], 0.3, coat=0.4), (x + xx, y + r.uniform(-0.1, 0.1), z), 24)
                k += 1
    door = link(bpy.data.objects.new("door", None))
    door.location = (x + 0.38, y - 0.36, 0)
    d = cube((-0.38, -0.035, 0.96), (0.76, 0.07, 1.68), wh, 0.018)
    hn = cube((-0.70, -0.095, 1.10), (0.022, 0.03, 0.50), pbr("#b9bec0", 0.25, 0.9), 0.010)
    inn = cube((-0.38, 0.03, 0.96), (0.66, 0.06, 1.5), lin, 0.02)
    for o in (d, hn, inn):
        o.parent = door
    return dict(door=door, x=x, y=y, light=(x, y - 0.15, 1.70))


# ------------------------------------------------------------------------------------------------ groomer
def groomer(tx=0.62):
    walls(3.6, 3.2, 2.6, tiles("#f3c9d2", "#efbfca", 0.2, 0.2, 0.012, False, "pk"), tiles("#f4efe6", "#7fb7b0", 0.35, 0.25, key="gf"), pbr("#f4efe8", 0.95))
    # the wall tiles need the wall's own plane
    plane((0, 3.19, 1.3), 3.6, 2.6, tiles("#f3c9d2", "#efbfca", 0.2, 0.2, 0.012, False, "pk"), (math.pi / 2, 0, 0))
    for z in (1.35, 1.78):
        cube((0.0, 3.08, z), (2.9, 0.20, 0.03), pbr("#f7f3ea", 0.4), 0.005)
    r = np.random.default_rng(3)
    cols = ("#3c8f8a", "#f2b53a", "#e8543f", "#f4ead6", "#7d5ba6", "#4f86b8")
    for j, z in enumerate((1.365, 1.795)):
        for i in range(17):
            h_, rd = r.uniform(0.11, 0.23), r.uniform(0.028, 0.045)
            lathe([(0.0001, 0), (rd, 0), (rd, h_ * 0.72), (rd * 0.4, h_ * 0.85), (rd * 0.4, h_), (0.0001, h_)], pbr(cols[(i * 3 + j) % 6], 0.3, coat=0.5), (-1.32 + i * 0.165, 3.07, z), 20)
    cube((tx, 2.0, 0.70), (0.95, 0.60, 0.05), pbr("#3c8f8a", 0.35), 0.012)
    cyl((tx, 2.0, 0), (tx, 2.0, 0.68), 0.05, pbr("#c8c8c8", 0.2, 1))
    lathe([(0.0001, 0), (0.32, 0), (0.30, 0.03), (0.0001, 0.05)], pbr("#c8c8c8", 0.2, 1), (tx, 2.0, 0), 40)
    light("AREA", (-1.4, -0.9, 2.5), (0, 2.0, 1.0), 120, "#fff1dc", 1.3)
    light("AREA", (1.7, 1.2, 2.4), (0, 2.1, 1.0), 45, "#ffd9e4", 1.2)
    light("AREA", (0, 2.0, 2.55), (0, 2.0, 0), 45, "#ffffff", 1.6)
    world("#f0d8d4", 0.6, 2.0)


def clippers(color="#2a2d33"):
    e = link(bpy.data.objects.new("clip", None))
    for o in (cube((0, 0, 0), (0.044, 0.034, 0.150), pbr(color, 0.35), 0.014), cube((0, -0.004, 0.084), (0.042, 0.018, 0.026), pbr("#d0d0d0", 0.2, 1), 0.002), cube((0, -0.018, 0.02), (0.012, 0.004, 0.03), pbr("#e8543f", 0.4), 0.002)):
        o.parent = e
    return e
