"""Small helpers over bpy: objects from arrays, materials, lights, render settings."""
import math
import bpy
import numpy as np
from mathutils import Matrix, Quaternion, Vector, Euler

A = np.array


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()


def coll():
    return bpy.context.scene.collection


def link(o):
    coll().objects.link(o)
    return o


def srgb(h):
    if not isinstance(h, str):
        return tuple(h)[:3]
    h = h.lstrip("#")
    c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)


def meshobj(name, v, t, mat=None, attrs=None, smooth=True):
    me = bpy.data.meshes.new(name)
    t = np.asarray(t)
    if isinstance(t, np.ndarray) and t.ndim == 2:
        n = t.shape[1]
        me.vertices.add(len(v))
        me.vertices.foreach_set("co", np.asarray(v, np.float32).ravel())
        me.loops.add(t.size)
        me.loops.foreach_set("vertex_index", t.astype(np.int32).ravel())
        me.polygons.add(len(t))
        me.polygons.foreach_set("loop_start", np.arange(0, t.size, n, dtype=np.int32))
        me.update(calc_edges=True)
    if smooth:
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    for k, a in (attrs or {}).items():
        a = np.asarray(a, np.float32)
        at = me.attributes.new(k, "FLOAT_VECTOR" if a.ndim == 2 else "FLOAT", "POINT")
        at.data.foreach_set("vector" if a.ndim == 2 else "value", a.ravel())
    o = link(bpy.data.objects.new(name, me))
    if mat:
        me.materials.append(mat)
    return o


def pyobj(name, verts, faces, mat=None, smooth=False):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    me.update()
    if smooth:
        me.polygons.foreach_set("use_smooth", np.ones(len(me.polygons), bool))
    o = link(bpy.data.objects.new(name, me))
    if mat:
        me.materials.append(mat)
    return o


def bevel(o, w=0.006, seg=3):
    m = o.modifiers.new("b", "BEVEL")
    m.width, m.segments, m.limit_method = w, seg, "ANGLE"
    o.data.polygons.foreach_set("use_smooth", np.ones(len(o.data.polygons), bool))
    return o


def cube(c, size, mat, bev=0.006, rot=(0, 0, 0), name="box"):
    x, y, z = [s / 2 for s in size]
    v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    o = pyobj(name, v, f, mat)
    o.location, o.rotation_euler = c, rot
    if bev:
        bevel(o, min(bev, min(size) * 0.45))
    return o


def lathe(prof, mat, c=(0, 0, 0), seg=40, rot=(0, 0, 0), name="lathe"):
    """profile [(r, z)] spun around z"""
    v, f = [], []
    for r, z in prof:
        for k in range(seg):
            a = 2 * math.pi * k / seg
            v.append((r * math.cos(a), r * math.sin(a), z))
    n = len(prof)
    for i in range(n - 1):
        for k in range(seg):
            k2 = (k + 1) % seg
            f.append((i * seg + k, i * seg + k2, (i + 1) * seg + k2, (i + 1) * seg + k))
    f.append(tuple(range(seg))[::-1])
    f.append(tuple((n - 1) * seg + k for k in range(seg)))
    o = pyobj(name, v, f, mat, smooth=True)
    o.location, o.rotation_euler = c, rot
    m = o.modifiers.new("b", "BEVEL")
    m.width, m.segments, m.limit_method, m.angle_limit = 0.003, 2, "ANGLE", 0.6
    return o


def cyl(a, b, r, mat, seg=20, name="cyl", r2=None):
    a, b = Vector(a), Vector(b)
    d = b - a
    o = lathe([(r, 0), (r if r2 is None else r2, d.length)], mat, a, seg, name=name)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = d.to_track_quat("Z", "Y")
    return o


def grid(nx, ny, f, mat, name="grid", smooth=True, thick=0):
    """a sheet: f(u, v) -> (x, y, z) with u, v arrays in 0..1"""
    u, v = np.meshgrid(np.linspace(0, 1, nx), np.linspace(0, 1, ny), indexing="ij")
    p = np.stack(np.broadcast_arrays(*f(u, v)), -1).reshape(-1, 3)
    i = (np.arange(nx - 1)[:, None] * ny + np.arange(ny - 1)[None]).ravel()
    q = np.stack([i, i + ny, i + ny + 1, i + 1], -1)
    o = meshobj(name, p, q, mat, smooth=smooth)
    uv = o.data.uv_layers.new(name="uv")
    li = q.ravel()
    uv.data.foreach_set("uv", np.stack([u.ravel()[li], v.ravel()[li]], -1).astype(np.float32).ravel())
    if thick:
        m = o.modifiers.new("s", "SOLIDIFY")
        m.thickness = thick
    return o


def plane(c, w, h, mat, rot=(0, 0, 0), name="plane"):
    """w along x, h along y before rotation, with uv 0..1"""
    o = grid(2, 2, lambda u, v: ((u - 0.5) * w, (v - 0.5) * h, 0 * u), mat, name, smooth=False)
    o.location, o.rotation_euler = c, rot
    return o


# ------------------------------------------------------------------------------------------ materials
MATS = {}


class N:
    """node graph sugar"""

    def __init__(self, name):
        self.m = bpy.data.materials.new(name)
        try:
            self.m.use_nodes = True
        except Exception:
            pass
        self.t = self.m.node_tree
        self.t.nodes.clear()
        self.out = self.t.nodes.new("ShaderNodeOutputMaterial")

    def n(self, kind, _p=None, **inp):
        x = self.t.nodes.new(kind)
        for k, v in (_p or {}).items():
            setattr(x, k, v)
        for k, v in inp.items():
            self.set(x, k.replace("_", " "), v)
        return x

    def set(self, x, k, v):
        s = x.inputs[int(k)] if k.isdigit() else x.inputs[k]
        if isinstance(v, bpy.types.NodeSocket):
            self.t.links.new(v, s)
        elif isinstance(v, bpy.types.Node):
            self.t.links.new(v.outputs[0], s)
        elif isinstance(v, str) or (s.type == "RGBA" and not isinstance(v, (int, float))):
            s.default_value = (*srgb(v), 1)
        else:
            s.default_value = v

    def attr(self, name):
        return self.n("ShaderNodeAttribute", {"attribute_name": name}).outputs["Fac"]

    def vattr(self, name):
        return self.n("ShaderNodeAttribute", {"attribute_name": name}).outputs["Vector"]

    def math(self, op, a, b=0.0, c=0.0, clamp=False):
        x = self.n("ShaderNodeMath", {"operation": op, "use_clamp": clamp})
        for i, v in enumerate((a, b, c)):
            self.set(x, str(i), v)
        return x.outputs[0]

    def mix(self, fac, a, b, mode="MIX"):
        x = self.n("ShaderNodeMix", {"data_type": "RGBA", "blend_type": mode})
        self.set(x, "0", fac)
        for i, v in ((6, a), (7, b)):
            self.set(x, str(i), v)
        return x.outputs[2]

    def ramp(self, fac, stops, interp="LINEAR"):
        x = self.n("ShaderNodeValToRGB")
        self.set(x, "Fac", fac)
        cr = x.color_ramp
        cr.interpolation = interp
        while len(cr.elements) < len(stops):
            cr.elements.new(0.5)
        for e, (p, c) in zip(cr.elements, stops):
            e.position, e.color = p, (*srgb(c), 1)
        return x.outputs[0]

    def noise(self, scale, detail=2, coord="Object", rough=0.5, vec=None):
        v = vec or self.coord(coord)
        return self.n("ShaderNodeTexNoise", Vector=v, Scale=scale, Detail=detail, Roughness=rough).outputs[0]

    def coord(self, which="Object"):
        return self.n("ShaderNodeTexCoord").outputs[which]

    def mapv(self, vec, scale=(1, 1, 1), rot=(0, 0, 0), loc=(0, 0, 0)):
        return self.n("ShaderNodeMapping", Vector=vec, Scale=scale, Rotation=rot, Location=loc).outputs[0]

    def bump(self, h, strength=0.3, dist=0.002):
        return self.n("ShaderNodeBump", Height=h, Strength=strength, Distance=dist).outputs[0]

    def pbr(self, **inp):
        b = self.n("ShaderNodeBsdfPrincipled", **inp)
        self.t.links.new(b.outputs[0], self.out.inputs[0])
        return b

    def emit(self, color, strength=1.0):
        b = self.n("ShaderNodeEmission", Color=color, Strength=strength)
        self.t.links.new(b.outputs[0], self.out.inputs[0])
        return b


def pbr(color, rough=0.5, metal=0.0, key=None, bump=None, var=0.0, coat=0.0, sheen=0.0, spec=0.5):
    """a plain surface; bump=(scale, strength, dist); var = brightness variation by noise"""
    k = key or ("pbr", str(color), rough, metal, bump, var, coat, sheen, spec)
    if k in MATS:
        return MATS[k]
    g = N("m")
    col = color
    if var:
        nz = g.noise(4, 4)
        c = A(srgb(color))
        col = g.ramp(nz, [(0.3, tuple(c * (1 - var))), (0.7, tuple(np.minimum(1, c * (1 + var))))])
    inp = dict(Base_Color=col, Roughness=rough, Metallic=metal, Coat_Weight=coat, Sheen_Weight=sheen, Specular_IOR_Level=spec)
    if bump:
        inp["Normal"] = g.bump(g.noise(bump[0], 3), bump[1], bump[2])
    g.pbr(**inp)
    MATS[k] = g.m
    return g.m


def emit(color, strength=1.0):
    k = ("emit", str(color), strength)
    if k not in MATS:
        g = N("e")
        g.emit(color, strength)
        MATS[k] = g.m
    return MATS[k]


def image_mat(path, emission=0.0, rough=0.5, coat=0.0, alpha=False):
    k = ("img", path, emission, rough)
    if k in MATS:
        return MATS[k]
    g = N("img")
    im = g.n("ShaderNodeTexImage", {"image": bpy.data.images.load(path, check_existing=True), "extension": "EXTEND"}, Vector=g.coord("UV"))
    if emission:
        g.emit(im.outputs[0], emission)
    else:
        inp = dict(Base_Color=im.outputs[0], Roughness=rough, Coat_Weight=coat)
        if alpha:
            inp["Alpha"] = im.outputs[1]
        g.pbr(**inp)
    MATS[k] = g.m
    return g.m


# --------------------------------------------------------------------------------------------- lights
def look(o, target, roll=0.0):
    d = Vector(target) - Vector(o.location)
    q = d.to_track_quat("-Z", "Y") @ Quaternion((0, 0, 1), roll)
    o.rotation_mode = "QUATERNION"
    o.rotation_quaternion = q
    return o


def light(kind, loc, target, energy, color="#ffffff", size=1.0, size_y=None, spread=None, angle=0.7, blend=0.5, name="light"):
    d = bpy.data.lights.new(name, kind)
    d.energy, d.color = energy, srgb(color)
    if kind == "AREA":
        d.size = size
        if size_y:
            d.shape, d.size_y = "RECTANGLE", size_y
        if spread:
            d.spread = spread
    elif kind == "SUN":
        d.angle = size
    else:
        d.shadow_soft_size = size
        if kind == "SPOT":
            d.spot_size, d.spot_blend = angle, blend
    o = link(bpy.data.objects.new(name, d))
    o.location = loc
    return look(o, target)


def world(color="#101420", strength=1.0, ao=2.0):
    sc = bpy.context.scene
    w = bpy.data.worlds.new("w")
    sc.world = w
    try:
        w.use_nodes = True
    except Exception:
        pass
    b = w.node_tree.nodes.get("Background") or w.node_tree.nodes.new("ShaderNodeBackground")
    b.inputs[0].default_value = (*srgb(color), 1)
    b.inputs[1].default_value = strength
    w.light_settings.distance = ao
    return w


# --------------------------------------------------------------------------------------------- render
def camera(fstop=2.0):
    d = bpy.data.cameras.new("cam")
    d.sensor_fit, d.sensor_height, d.sensor_width = "VERTICAL", 32, 32
    d.dof.use_dof, d.dof.aperture_fstop = True, fstop * 2.3  # soft behind them, never on them
    d.clip_start = 0.005
    o = link(bpy.data.objects.new("cam", d))
    bpy.context.scene.camera = o
    return o


def settings(pct=100, spp=3, fps=24, blur=True, bounces=2):
    sc = bpy.context.scene
    r = sc.render
    r.engine = "CYCLES"
    r.resolution_x, r.resolution_y, r.resolution_percentage, r.fps = 1080, 1920, pct, fps
    c = sc.cycles
    c.samples, c.use_adaptive_sampling, c.adaptive_threshold = spp, False, 0.05
    c.use_denoising, c.denoiser = True, "OPENIMAGEDENOISE"
    c.denoising_prefilter, c.denoising_quality = "ACCURATE", "HIGH"
    c.use_light_tree = False
    c.max_bounces, c.diffuse_bounces, c.glossy_bounces, c.transmission_bounces, c.transparent_max_bounces = bounces, bounces, 2, 3, 24
    c.min_transparent_bounces = 24  # never cut a see-through layer short at random: that is speckle
    c.use_fast_gi, c.fast_gi_method, c.ao_bounces_render = True, "REPLACE", 1
    c.caustics_reflective = c.caustics_refractive = False
    c.sample_clamp_indirect, c.sample_clamp_direct = 3, 8
    c.seed = 0
    r.use_persistent_data = True
    r.use_motion_blur, r.motion_blur_shutter = blur, 0.45
    r.film_transparent = False
    sc.view_settings.view_transform = "AgX"
    sc.view_settings.look = "AgX - Medium High Contrast"
    r.image_settings.file_format = "PNG"
    r.image_settings.compression = 20
    return sc
