"""Timing helpers: every shot is a function of seconds, sampled once a frame."""
import math
import bpy
from mathutils import Matrix, Vector, Euler
from bl import look

FPS = 24


def smooth(u):
    u = max(0.0, min(1.0, u))
    return u * u * u * (u * (6 * u - 15) + 10)


def K(t, *keys, e=smooth):
    """piecewise eased keys: K(t, (0, a), (1.2, b), ...); numbers or tuples"""
    if t <= keys[0][0]:
        return keys[0][1]
    for (a, x), (b, y) in zip(keys, keys[1:]):
        if t <= b:
            u = e((t - a) / max(1e-6, b - a))
            if isinstance(x, (tuple, list, Vector)):
                return tuple(p + (q - p) * u for p, q in zip(x, y))
            return x + (y - x) * u
    return keys[-1][1]


def lin(u):
    return max(0.0, min(1.0, u))


def spring(t, t0, f=2.6, d=5.0):
    """0 -> 1 with a small overshoot, starting at t0"""
    t -= t0
    return 0.0 if t <= 0 else 1 - math.exp(-d * t) * math.cos(2 * math.pi * f * t * 0.5)


def wob(t, seed=0, f=1.0, a=1.0):
    """slow, never-repeating drift"""
    s = seed * 12.9898
    return a * (0.55 * math.sin(t * f * 2.1 + s) + 0.30 * math.sin(t * f * 3.7 + s * 1.7 + 1) + 0.15 * math.sin(t * f * 7.3 + s * 2.3 + 2))


def blinks(t, times, w=0.17):
    b = 0.0
    for x in times:
        u = (t - x) / w
        if 0 <= u <= 1:
            b = max(b, math.sin(math.pi * min(1, u * 1.15)) ** 0.7 if u * 1.15 < 1 else 0)
    return b


def cam_key(c, f, pos, tgt, lens=35, focus=None, roll=0.0, hand=1.0, seed=1, fstop=None):
    """handheld camera"""
    t = f / FPS
    p = Vector(pos) + Vector((wob(t, seed, 0.9), wob(t, seed + 1, 0.8), wob(t, seed + 2, 1.0))) * 0.0055 * hand
    q = Vector(tgt) + Vector((wob(t, seed + 3, 1.1), wob(t, seed + 4, 1.0), wob(t, seed + 5, 1.3))) * 0.0075 * hand
    old = c.rotation_quaternion.copy()
    c.location = p
    look(c, q, roll + wob(t, seed + 6, 0.8, 0.0035 * hand))
    if f > 0 and old.dot(c.rotation_quaternion) < 0:
        c.rotation_quaternion.negate()
    c.data.lens = lens
    fo = (Vector(focus) - p).dot((q - p).normalized()) if focus is not None and not isinstance(focus, (int, float)) else (focus or (q - p).length)
    c.data.dof.focus_distance = max(0.02, fo)
    c.keyframe_insert("location", frame=f)
    c.keyframe_insert("rotation_quaternion", frame=f)
    c.data.keyframe_insert("lens", frame=f)
    c.data.dof.keyframe_insert("focus_distance", frame=f)
    if fstop:
        c.data.dof.aperture_fstop = fstop
        c.data.dof.keyframe_insert("aperture_fstop", frame=f)


def put(o, m, f=None):
    o.rotation_mode = "QUATERNION"
    loc, q, sc = m.decompose()
    if o.rotation_quaternion.dot(q) < 0:
        q.negate()
    o.location, o.rotation_quaternion, o.scale = loc, q, sc
    if f is not None:
        o.keyframe_insert("location", frame=f)
        o.keyframe_insert("rotation_quaternion", frame=f)


def show(o, vis, f):
    """visibility, including children"""
    for q in [o, *o.children_recursive]:
        q.hide_render = bool(not vis)
        q.keyframe_insert("hide_render", frame=f)


def T(x, y, z):
    return Matrix.Translation(Vector((x, y, z)))


def R(x=0, y=0, z=0):
    return Euler((x, y, z)).to_matrix().to_4x4()


OFF = {
    "R": T(0.022, -0.034, -0.070) @ Matrix(((0, -1, 0, 0), (0, 0, -1, 0), (1, 0, 0, 0), (0, 0, 0, 1))),
    "L": T(-0.022, -0.034, -0.070) @ Matrix(((0, 1, 0, 0), (0, 0, -1, 0), (-1, 0, 0, 0), (0, 0, 0, 1))),
}


def grip(P, side="R", s=1.0, off=None):
    """wrist target and hand rotation that hold a phone-like thing whose world matrix is P (screen -y, up +z)"""
    o = off or OFF[side]
    o = Matrix.Translation(o.translation * s) @ o.to_3x3().to_4x4()
    H = P @ o.inverted()
    return H.translation, H.to_3x3().normalized()


def walk(t, speed=1.15, cad=0.92, phase=0.0, amp=1.0):
    """a walk cycle in body space (moving toward -y): feet, hip bob and sway, arm swing"""
    ph = (t / cad + phase) % 1.0
    st = speed * cad / 2 * 0.98
    out = {}
    for n, sd, p in (("R", -1, ph), ("L", 1, (ph + 0.5) % 1.0)):
        if p < 0.58:  # planted, sliding back under the body
            u = p / 0.58
            y, z = -st * (0.5 - u) * 1.16, 0.0
            fp = -0.28 * max(0, 1 - u / 0.14) * -1 * -1 + (0.0 if u < 0.62 else 0.75 * ((u - 0.62) / 0.38) ** 1.5) * 1
        else:
            u = (p - 0.58) / 0.42
            y, z = st * 0.58 - st * 1.16 * smooth(u), 0.075 * math.sin(math.pi * u) ** 0.9
            fp = 0.75 * (1 - smooth(u * 1.4)) - 0.28 * smooth((u - 0.5) * 2)
        lift = 0.075 * max(0, fp)
        out["foot" + n] = (sd * 0.075, y + 0.012, 0.085 + z + lift)
        out["fp" + n] = fp
    c = 2 * math.pi * ph
    out["hip"] = (0.013 * math.sin(c), 0, -0.030 + 0.014 * math.cos(2 * c + 0.6))
    out["hipr"] = (0.03, 0.02 * math.sin(c), 0.10 * math.cos(c) * amp)
    out["bend"] = (0.05, 0, -0.17 * math.cos(c) * amp)
    out["swing"] = math.cos(c) * amp
    return out
