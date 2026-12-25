"""The film toolkit plus what this world needs: fog in every material, painted skies, wood, stone, metal, glow, sparks."""
import math, os, sys
sys.path.insert(1, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../film"))
import bl
from bl import *
from anim import FPS, K, R, T, blinks, cam_key, lin, put, show, smooth, spring, wob
from mathutils import Matrix, Quaternion, Vector, Euler

PI = math.pi
FOG = dict(on=False, color="#1b2440", d=.02, start=0.0, top=1.0)


def fog(color=None, d=.02, start=0.0, top=1.0):
    """from here on every new material fades into `color` with distance from the camera"""
    FOG.update(on=color is not None, color=color, d=d, start=start, top=top)


def _wrap(g, shader):
    if not FOG["on"]:
        g.t.links.new(shader, g.out.inputs[0])
        return
    dist = g.n("ShaderNodeCameraData").outputs["View Distance"]
    cam = g.n("ShaderNodeLightPath").outputs["Is Camera Ray"]
    x = g.math("MULTIPLY", g.math("MAXIMUM", g.math("SUBTRACT", dist, FOG["start"]), 0.0), -FOG["d"])
    fac = g.math("MULTIPLY", g.math("MULTIPLY", g.math("SUBTRACT", 1.0, g.math("EXPONENT", x)), FOG["top"]), cam)
    if getattr(g, "m", None) and not getattr(g, "lit", False):
        g.m.cycles.emission_sampling = "NONE"  # the fog term only reaches the camera: without this every object counts as a lamp
    e = g.n("ShaderNodeEmission", Color=FOG["color"], Strength=1.0)
    m = g.n("ShaderNodeMixShader")
    g.set(m, "0", fac)
    g.t.links.new(shader, m.inputs[1])
    g.t.links.new(e.outputs[0], m.inputs[2])
    g.t.links.new(m.outputs[0], g.out.inputs[0])


def _pbr(self, **inp):
    b = self.n("ShaderNodeBsdfPrincipled", **inp)
    sh = b.outputs[0]
    self.lit = "Emission_Strength" in inp
    if not any(k.split("_")[0] in ("Emission", "Alpha", "Transmission", "Subsurface") for k in inp):
        # what the camera sees gets every detail; light bouncing off it only needs the colour
        m = self.n("ShaderNodeMixShader")
        self.set(m, "0", self.n("ShaderNodeLightPath").outputs["Is Camera Ray"])
        self.t.links.new(self.n("ShaderNodeBsdfDiffuse", Color=inp.get("Base_Color", "#808080")).outputs[0], m.inputs[1])
        self.t.links.new(sh, m.inputs[2])
        sh = m.outputs[0]
    _wrap(self, sh)
    return b


def _emit(self, color, strength=1.0):
    self.lit = True
    b = self.n("ShaderNodeEmission", Color=color, Strength=strength)
    _wrap(self, b.outputs[0])
    return b


def _noise(self, scale, detail=2, coord="Object", rough=0.5, vec=None):
    """octaves finer than a pixel cost time and shimmer when things move"""
    return self.n("ShaderNodeTexNoise", Vector=vec or self.coord(coord), Scale=scale, Detail=min(detail, 3), Roughness=rough).outputs[0]


bl.N.pbr, bl.N.emit, bl.N.noise = _pbr, _emit, _noise


def cached(k, f):
    if k not in MATS:
        MATS[k] = f()
    return MATS[k]


# ------------------------------------------------------------------------------------------- materials
def wood(c="#6b4428", rough=.62, scale=6.0):
    def f():
        g = N("wood")
        v = g.mapv(g.coord("Object"), (scale, scale, scale * .22))
        n = g.noise(1.5, 4, vec=v, rough=.6)
        col = A(srgb(c))
        g.pbr(Base_Color=g.ramp(n, [(.3, tuple(col * .55)), (.55, tuple(col)), (.75, tuple(np.minimum(1, col * 1.35)))]), Roughness=rough, Normal=g.bump(n, .35, .01))
        return g.m
    return cached(("wood", c, rough, scale), f)


def stone(c="#7d7a80", scale=2.2, rough=.85, dark=.62, moss=None, bump=.5):
    def f():
        g = N("stone")
        n = g.noise(scale, 6, rough=.62)
        col = A(srgb(c))
        k = g.ramp(n, [(.28, tuple(col * dark)), (.5, tuple(col)), (.74, tuple(np.minimum(1, col * 1.3)))])
        if moss:
            up = g.n("ShaderNodeSeparateXYZ", Vector=g.n("ShaderNodeNewGeometry").outputs["Normal"]).outputs[2]
            m = g.math("MULTIPLY", g.math("SUBTRACT", up, .35, clamp=True), 2.2, clamp=True)
            m = g.math("MULTIPLY", m, g.math("GREATER_THAN", g.noise(scale * 1.7, 4), .46))
            k = g.mix(m, k, moss)
        g.pbr(Base_Color=k, Roughness=rough, Normal=g.bump(n, bump, .05 / scale))
        return g.m
    return cached(("stone", c, scale, rough, dark, moss, bump), f)


def bricks(c="#77747c", mortar="#3a3a42", scale=1.0, rough=.88, w=.5, h=.25, coord="Object", axis=None):
    """laid stone; axis swaps coordinates so the courses run level on a wall facing x or y"""
    def f():
        g = N("bricks")
        s = g.n("ShaderNodeSeparateXYZ", Vector=g.coord(coord))
        cu = g.n("ShaderNodeCombineXYZ")
        a = {"x": (1, 2), "y": (0, 2), "z": (0, 1), None: (0, 2)}[axis]
        x = s.outputs[a[0]]
        if axis is None:  # round towers and mixed walls
            x = g.math("ADD", s.outputs[0], s.outputs[1])
        g.set(cu, "0", x)
        g.set(cu, "1", s.outputs[a[1]])
        col = A(srgb(c))
        b = g.n("ShaderNodeTexBrick", Vector=cu.outputs[0], Color1=tuple(col * .82), Color2=tuple(np.minimum(1, col * 1.18)), Mortar=mortar, Scale=scale, Mortar_Size=.018, Mortar_Smooth=.3)
        b.inputs["Brick Width"].default_value, b.inputs["Row Height"].default_value = w, h
        n = g.noise(5, 4)
        k = g.mix(.35, b.outputs[0], g.ramp(n, [(.3, tuple(col * .55)), (.7, tuple(np.minimum(1, col * 1.3)))]))
        g.pbr(Base_Color=k, Roughness=rough, Normal=g.bump(b.outputs[1], -.6, .03))
        return g.m
    return cached(("brk", c, mortar, scale, rough, w, h, coord, axis), f)


def cloth(c, scale=70, rough=.9, sheen=.25):
    return pbr(c, rough, sheen=sheen, bump=(scale, .18, .004), var=.10)


def leather(c="#3b2519"):
    return pbr(c, .52, bump=(26, .30, .006), var=.18)


def metal(c="#8d9198", rough=.34, var=.12):
    return pbr(c, rough, 1.0, bump=(9, .06, .01), var=var)


def bronze(c="#b8792f", patina=None, rough=.36, glow=0.0):
    """bell metal: warm where hands and hammers keep it bright, green where nobody goes"""
    def f():
        g = N("bronze")
        n = g.noise(1.6, 5, rough=.65)
        base = A(srgb(c))
        k = g.ramp(n, [(.3, tuple(base * .6)), (.65, tuple(np.minimum(1, base * 1.15)))])
        inp = dict(Base_Color=k, Metallic=1.0, Roughness=rough, Normal=g.bump(n, .12, .03))
        if patina:
            m = g.ramp(g.noise(2.6, 6, rough=.7), [(.44, "#000000"), (.60, "#ffffff")])
            inp["Base_Color"] = g.mix(m, k, patina)
            inp["Metallic"] = g.math("SUBTRACT", 1.0, m)
            inp["Roughness"] = g.math("ADD", rough, g.math("MULTIPLY", m, .4))
        if glow:
            inp["Emission_Color"], inp["Emission_Strength"] = "#ff7a1c", glow
        g.pbr(**inp)
        return g.m
    return cached(("bronze", c, patina, rough, glow), f)


def cobble(c="#6f6a70", scale=2.4):
    def f():
        g = N("cobble")
        v = g.n("ShaderNodeTexVoronoi", {"feature": "DISTANCE_TO_EDGE"}, Vector=g.coord("Object"), Scale=scale)
        cell = g.n("ShaderNodeTexVoronoi", Vector=g.coord("Object"), Scale=scale)
        edge = g.ramp(v.outputs[0], [(.0, "#000000"), (.12, "#ffffff")])
        col = A(srgb(c))
        tone = g.n("ShaderNodeSeparateColor", Color=cell.outputs[1]).outputs[0]
        k = g.ramp(tone, [(0, tuple(col * .62)), (1, tuple(np.minimum(1, col * 1.25)))])
        g.pbr(Base_Color=g.mix(edge, "#23212a", k), Roughness=.7, Normal=g.bump(g.ramp(v.outputs[0], [(0, "#000000"), (.25, "#ffffff")], "EASE"), .9, .06))
        return g.m
    return cached(("cobble", c, scale), f)


def glow(color, s=6.0):
    return emit(color, s)


def moon(c, r, color="#ffeccc", s=1.5):
    """a full moon: faint seas, and a rim that melts into the sky instead of stepping"""
    def f():
        g = N("moon")
        q = g.coord("Object")
        sea = g.math("ADD", g.math("MULTIPLY", g.noise(1.35 / r, 3, vec=q, rough=.55), .75), g.math("MULTIPLY", g.noise(5.0 / r, 2, vec=q), .25))
        up = g.math("SUBTRACT", 1.0, g.n("ShaderNodeLayerWeight", Blend=.5).outputs["Facing"])
        col = g.mix(g.ramp(sea, [(.40, "#000000"), (.58, "#ffffff")]), "#b9a58f", color)
        e = g.n("ShaderNodeEmission", Color=g.mix(g.ramp(up, [(0, "#000000"), (.75, "#ffffff")]), "#e8bd98", col), Strength=s)
        m = g.n("ShaderNodeMixShader", Fac=g.ramp(up, [(.06, "#000000"), (.52, "#ffffff")], "EASE"))
        g.t.links.new(g.n("ShaderNodeBsdfTransparent").outputs[0], m.inputs[1]); g.t.links.new(e.outputs[0], m.inputs[2]); g.t.links.new(m.outputs[0], g.out.inputs[0])
        g.m.cycles.emission_sampling = "NONE"
        return g.m
    return ico(c, r, cached(("moon", r, color, s), f), 5, "moon")


def halo(color, s=2.0):
    """a ring of light: bright in the middle of the tube, nothing at its edge"""
    def f():
        g = N("halo")
        up = g.math("SUBTRACT", 1.0, g.n("ShaderNodeLayerWeight", Blend=.5).outputs["Facing"])
        m = g.n("ShaderNodeMixShader", Fac=g.math("MULTIPLY", g.math("POWER", up, 2.6), .8))
        g.t.links.new(g.n("ShaderNodeBsdfTransparent").outputs[0], m.inputs[1]); g.t.links.new(g.n("ShaderNodeEmission", Color=color, Strength=s).outputs[0], m.inputs[2]); g.t.links.new(m.outputs[0], g.out.inputs[0])
        g.m.cycles.emission_sampling = "NONE"
        return g.m
    return cached(("halo", color, s), f)


def ground_mat(c1="#2f3f22", c2="#5a5a34", scale=.6):
    def f():
        g = N("ground")
        n = g.noise(scale, 6, rough=.6)
        g.pbr(Base_Color=g.ramp(n, [(.3, c1), (.7, c2)]), Roughness=.95, Normal=g.bump(n, .6, .1))
        return g.m
    return cached(("ground", c1, c2, scale), f)


# ------------------------------------------------------------------------------------------------- sky
def sky(top="#1a2350", mid="#5a4a78", low="#e8905c", cloud=("#c98f86", "#3a335e"), cover=.52, stars=0.0, strength=1.0, light=None, seed=0.0, scale=1.6, horizon=.0):
    """painted: three bands and lumpy clouds lit from below; `light` is the flat colour that lights the scene instead"""
    sc = bpy.context.scene
    w = bpy.data.worlds.new("sky")
    sc.world = w
    w.use_nodes = True
    g = N.__new__(N)
    g.m, g.t = None, w.node_tree
    g.t.nodes.clear()
    out = g.t.nodes.new("ShaderNodeOutputWorld")
    v = g.coord("Generated")
    z = g.math("SUBTRACT", g.n("ShaderNodeSeparateXYZ", Vector=v).outputs[2], horizon)
    base = g.ramp(g.math("ADD", g.math("MULTIPLY", z, .9), .12), [(.06, low), (.30, mid), (.72, top)], "EASE")
    q = g.mapv(v, (scale, scale, scale * 2.7), loc=(seed, seed * 1.7, seed * .3))
    n = g.n("ShaderNodeTexNoise", Vector=q, Scale=1.6, Detail=5, Roughness=.52, Distortion=.35).outputs[0]
    lit = g.n("ShaderNodeTexNoise", Vector=g.mapv(q, loc=(0, 0, .10)), Scale=1.6, Detail=5, Roughness=.52, Distortion=.35).outputs[0]
    m = g.ramp(n, [(cover, "#000000"), (cover + .10, "#ffffff")], "EASE")
    sh = g.math("ADD", .5, g.math("MULTIPLY", g.math("SUBTRACT", n, lit), 5.0), clamp=True)
    c = g.mix(sh, cloud[1], cloud[0])
    if stars:
        s = g.n("ShaderNodeTexVoronoi", Vector=v, Scale=90).outputs[0]
        st = g.math("MULTIPLY", g.math("LESS_THAN", s, .045), stars)
        base = g.mix(st, base, "#ffffff")
    col = g.mix(m, base, c)
    bg = g.n("ShaderNodeBackground", Color=col, Strength=strength)
    if light:
        b2 = g.n("ShaderNodeBackground", Color=light[0], Strength=light[1])
        mx = g.n("ShaderNodeMixShader")
        g.set(mx, "0", g.n("ShaderNodeLightPath").outputs["Is Camera Ray"])
        g.t.links.new(b2.outputs[0], mx.inputs[1])
        g.t.links.new(bg.outputs[0], mx.inputs[2])
        g.t.links.new(mx.outputs[0], out.inputs[0])
    else:
        g.t.links.new(bg.outputs[0], out.inputs[0])
    w.light_settings.distance = 6.0
    return w


# ------------------------------------------------------------------------------------------ small things
def lamp(c, color="#ffb050", e=40, size=.10):
    return light("POINT", c, (c[0], c[1], c[2] - 1), e, color, size)


def key_light(L, f, e):
    L.data.energy = e
    L.data.keyframe_insert("energy", frame=f)


def ico(c, r, mat, sub=2, name="ico"):
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub, radius=r, location=c)
    o = bpy.context.object
    o.name = name
    o.data.materials.append(mat)
    o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
    return o


def dup(o, loc=None, rot=None, s=None, parent=None):
    """a linked copy with its children"""
    c = o.copy()
    link(c)
    if loc is not None:
        c.location = loc
    if rot is not None:
        c.rotation_mode = "XYZ"
        c.rotation_euler = rot
    if s is not None:
        c.scale = (s, s, s) if isinstance(s, (int, float)) else s
    if parent is not None:
        c.parent = parent
    for k in o.children:
        dup(k, parent=c)
    return c


class Motes:
    """dust, sparks, ash: n small glowing specks with a path of their own"""

    def __init__(self, n, box, color="#ffd9a0", s=(.004, .010), strength=5, seed=0, vel=(0, 0, .10), sway=.12):
        r = np.random.default_rng(seed)
        self.r, self.box, self.vel, self.sway = r, box, np.array(vel), sway
        lo, hi = map(np.array, box)
        self.p = r.uniform(lo, hi, (n, 3)); self.ph = r.uniform(0, 6.28, (n, 3)); self.lo, self.hi = lo, hi
        base = ico((0, 0, -999), 1.0, glow(color, strength * .45), 3, "mote")
        n = self.n = max(6, n * 5 // 9)  # a few, small: many read as noise
        self.p, self.ph = self.p[:n], self.ph[:n]
        self.z = [float(r.uniform(*s)) * .72 for _ in range(n)]
        self.o = [dup(base, s=z) for z in self.z]

    def key(self, f):
        t = f / FPS
        q = self.p + self.vel * t + self.sway * np.sin(self.ph + t * (.6 + .5 * np.sin(self.ph)))
        q = self.lo + np.mod(q - self.lo, self.hi - self.lo)
        e = np.clip(np.minimum(q - self.lo, self.hi - q).min(1) / .25 - .35, 0, 1)  # gone before it wraps round: no pop, no streak
        cam = bpy.context.scene.camera  # a speck drifting past the lens stays a speck: at most 8 px across the radius at 1080 wide
        far = np.linalg.norm(q - np.array(cam.location), axis=1) * 8 * cam.data.sensor_height / cam.data.lens / 1920
        for o, c, z, k, m in zip(self.o, q, self.z, e, far):
            o.location = c; o.scale = (min(z * k, m),) * 3
            o.keyframe_insert("location", frame=f); o.keyframe_insert("scale", frame=f)


class Chunks:
    """debris thrown at t0 from around a point, falling under gravity"""

    def __init__(self, n, mat, s=(.05, .3), seed=0, kind="rock"):
        r = np.random.default_rng(seed)
        self.r, self.o = r, []
        for i in range(n):
            q = r.uniform(*s)
            o = cube((0, 0, -999), (q, q * r.uniform(.5, 1), q * r.uniform(.4, 1)), mat, q * .12)
            self.o.append(o)
        self.ax = r.normal(size=(n, 3)); self.w = r.uniform(1, 6, n); self.u = r.uniform(size=(n, 4))

    def key(self, f, t, src, vel, g=9.8, spread=1.0, vs=1.0, delay=0.0):
        for i, o in enumerate(self.o):
            u = self.u[i]
            tt = t - delay * u[3]
            if tt < 0:
                o.location = (0, 0, -999)
            else:
                p = Vector(src) + Vector(((u[0] - .5), (u[1] - .5), (u[2] - .5))) * spread * 2
                v = Vector(vel) + Vector((self.ax[i][0], self.ax[i][1], abs(self.ax[i][2]))) * vs
                o.location = p + v * tt + Vector((0, 0, -.5 * g * tt * tt))
            o.rotation_mode = "AXIS_ANGLE"
            a = Vector(self.ax[i]).normalized()
            o.rotation_axis_angle = (self.w[i] * tt, *a)
            o.keyframe_insert("location", frame=f)
            o.keyframe_insert("rotation_axis_angle", frame=f)


def join(objs, name="joined"):
    """bake modifiers and transforms of many boxes into one mesh"""
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    import bmesh
    bm = bmesh.new()
    mats, idx = [], {}
    for o in objs:
        ev = o.evaluated_get(dg)
        me = bpy.data.meshes.new_from_object(ev)
        me.transform(o.matrix_world)
        mp = []
        for m in me.materials:
            if m not in idx:
                idx[m] = len(mats); mats.append(m)
            mp.append(idx[m])
        if mp:
            a = np.zeros(len(me.polygons), np.int32)
            me.polygons.foreach_get("material_index", a)
            me.polygons.foreach_set("material_index", np.array(mp, np.int32)[np.clip(a, 0, len(mp) - 1)])
        bm.from_mesh(me)
        bpy.data.meshes.remove(me)
    out = bpy.data.meshes.new(name)
    bm.to_mesh(out)
    bm.free()
    for m in mats:
        out.materials.append(m)
    for o in objs:
        bpy.data.objects.remove(o, do_unlink=True)
    return link(bpy.data.objects.new(name, out))


class Group(list):
    """collect boxes and turn them into one mesh"""

    def box(self, c, size, mat, bev=.02, rot=(0, 0, 0)):
        o = cube(c, size, mat, 0, rot)
        if bev:
            bevel(o, min(bev, min(size) * .45), 2)
        self.append(o)
        return o

    def add(self, o):
        self.append(o)
        return o

    def done(self, name="group"):
        return join(self, name)


def cam(fstop=4.0):
    return camera(fstop)


def smoke_png(i):
    """one soft cloud, white, its shape in the alpha"""
    from PIL import Image
    fn = f"{os.environ.get('BELL_TEX', '/tmp/bell-tex')}/smoke_{i}.png"
    if not os.path.exists(fn):
        r = np.random.default_rng(70 + i)
        n = 384
        y, x = (np.mgrid[0:n, 0:n] + .5) / n * 2 - 1
        no = sum(np.asarray(Image.fromarray(r.uniform(0, 1, (2 ** q + 1,) * 2).astype(np.float32)).resize((n, n), Image.BICUBIC)) * .62 ** q for q in range(2, 7))
        no = (no - no.min()) / (no.max() - no.min())
        d = np.hypot(x, y) + .55 * (no - .5)
        a = np.clip((.80 - d) / .62, 0, 1); a = a * a * (3 - 2 * a) * (.72 + .28 * no) * np.clip((1 - np.hypot(x, y)) / .15, 0, 1)
        l_ = np.clip(.80 + .30 * (no - .5) - .22 * y, 0, 1)
        Image.fromarray((np.dstack([l_, l_, l_, a]) * 255).astype("uint8"), "RGBA").save(fn)
    return fn


class Puffs:
    """dust: soft clouds that always face the lens, swell, drift and thin away to nothing"""

    def __init__(self, n, mat, seed=0):
        r = np.random.default_rng(seed)
        self.o = []
        base = {}
        for i in range(n):
            j = i % 4
            if j not in base:
                g = N("smoke")
                im = g.n("ShaderNodeTexImage", {"image": bpy.data.images.load(smoke_png(j), check_existing=True), "extension": "CLIP"}, Vector=g.coord("UV"))
                ob = g.n("ShaderNodeObjectInfo")
                m = g.n("ShaderNodeMixShader", Fac=g.math("MULTIPLY", im.outputs[1], ob.outputs["Alpha"]))
                e = g.n("ShaderNodeEmission", Color=g.mix(1.0, im.outputs[0], ob.outputs["Color"], "MULTIPLY"), Strength=1.0)
                g.t.links.new(g.n("ShaderNodeBsdfTransparent").outputs[0], m.inputs[1]); g.t.links.new(e.outputs[0], m.inputs[2]); g.t.links.new(m.outputs[0], g.out.inputs[0])
                g.m.cycles.emission_sampling = "NONE"
                base[j] = plane((0, 0, -9999), 2, 2, g.m, name="puff")
                base[j].visible_shadow = False
            self.o.append(dup(base[j]))
        self.col = A(srgb(mat)) if isinstance(mat, str) else np.array((.3, .28, .3))
        self.u = r.uniform(size=(n, 6)); self.d = r.normal(size=(n, 3)); self.d /= np.linalg.norm(self.d, axis=1, keepdims=True)

    def key(self, f, t, src, reach=(4, 4, 2), size=(.6, 1.6), life=2.4, span=.4, up=1.0, spread=(1, 1, .2), a=.62):
        self.last = getattr(self, "last", {})
        cam = bpy.context.scene.camera
        for i, (o, u, d) in enumerate(zip(self.o, self.u, self.d)):
            q = (t - u[0] * span) / (life * (.6 + .6 * u[1]))
            al = 0
            if q <= 0 or q >= 1:
                s, p = .0001, Vector((0, 0, -9999))
            else:
                e = 1 - (1 - q) ** 3
                s = (size[0] + (size[1] - size[0]) * u[2]) * (.55 + 1.5 * e)
                p = Vector(src) + Vector(((u[3] - .5) * 2 * spread[0], (u[4] - .5) * 2 * spread[1], (u[5] - .5) * 2 * spread[2])) + Vector((d[0] * reach[0], d[1] * reach[1], abs(d[2]) * reach[2] * up)) * e
                al = a * min(1, q * 7) * (1 - q) ** 1.3 * (.7 + .5 * u[3])
                far = (p - cam.location).length  # nothing swims right in front of the lens
                al *= max(0, min(1, far / (s * 2.2) - .6))
            o.location, o.scale = p, (s, s, s)
            o.rotation_mode = "QUATERNION"
            o.rotation_quaternion = cam.matrix_basis.to_quaternion() @ Quaternion((0, 0, 1), u[4] * 6.28 + (u[5] - .5) * .5 * max(0, t))
            o.color = (*[float(v) for v in self.col[:3]], al)
            for ch in ("location", "scale", "rotation_quaternion", "color"):
                o.keyframe_insert(ch, frame=f)


def dust(c="#b9a48c"):
    return c


def vis(o, v, f):
    for q in [o, *o.children_recursive]:
        q.hide_render = not v
        q.keyframe_insert("hide_render", frame=f)
