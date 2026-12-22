"""Signed-distance modelling on numpy, meshed with marching cubes and cached. Units are metres, z up, characters face -y."""
import hashlib, os
import numpy as np

CACHE = os.environ.get("FILM_CACHE", "/tmp/film-cache")
A = np.array


def length(v):
    return np.sqrt((v * v).sum(-1))


def smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.clip(0.5 + 0.5 * (b - a) / k, 0, 1)
    return b * (1 - h) + a * h - k * h * (1 - h)


def smax(a, b, k):
    return -smin(-a, -b, k)


def sphere(p, c, r):
    return length(p - A(c)) - r


def ell(p, c, r):
    """ellipsoid (good approximation of the distance near the surface)"""
    q = p - A(c)
    r = A(r, float)
    k0 = length(q / r)
    k1 = length(q / (r * r))
    return k0 * (k0 - 1.0) / np.maximum(k1, 1e-9)


def cap(p, a, b, ra, rb=None):
    """capsule from a to b, radius ra to rb"""
    a, b = A(a, float), A(b, float)
    rb = ra if rb is None else rb
    ba = b - a
    h = np.clip(((p - a) @ ba) / max(ba @ ba, 1e-9), 0, 1)
    return length(p - a - h[:, None] * ba) - (ra + (rb - ra) * h)


def box(p, c, half, r=0.0):
    q = np.abs(p - A(c)) - (A(half, float) - r)
    return length(np.maximum(q, 0)) + np.minimum(q.max(-1), 0) - r


def polycap(p, pts, rs, k=0.0):
    d = None
    for i in range(len(pts) - 1):
        e = cap(p, pts[i], pts[i + 1], rs[i], rs[i + 1])
        d = e if d is None else smin(d, e, k)
    return d


def _hash3(i, j, k, seed):
    n = (i * 73856093) ^ (j * 19349663) ^ (k * 83492791) ^ (seed * 2654435761 % (1 << 31))
    n = (n ^ (n >> 13)) * 1274126177
    return ((n ^ (n >> 16)) & 0xFFFFFF) / float(0xFFFFFF)


def noise(p, f=1.0, seed=0):
    """value noise, -1..1"""
    q = p * f
    i = np.floor(q).astype(np.int64)
    u = q - i
    u = u * u * (3 - 2 * u)
    out = 0
    for dx in (0, 1):
        for dy in (0, 1):
            for dz in (0, 1):
                w = (u[:, 0] if dx else 1 - u[:, 0]) * (u[:, 1] if dy else 1 - u[:, 1]) * (u[:, 2] if dz else 1 - u[:, 2])
                out = out + w * _hash3(i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz, seed)
    return out * 2 - 1


def fbm(p, f=1.0, o=3, seed=0):
    return sum(noise(p, f * 2 ** k, seed + k) * 0.5 ** k for k in range(o))


def evalgrid(f, lo, hi, h):
    n = np.ceil((A(hi) - A(lo)) / h).astype(int) + 1
    xs = [lo[i] + np.arange(n[i]) * h for i in range(3)]
    out = np.empty(n, np.float32)
    yy, zz = np.meshgrid(xs[1], xs[2], indexing="ij")
    base = np.stack([np.zeros(yy.size), yy.ravel(), zz.ravel()], -1)
    step = max(1, int(400000 / base.shape[0]))
    for s in range(0, n[0], step):
        xb = xs[0][s:s + step]
        q = np.repeat(base[None], len(xb), 0)
        q[..., 0] = xb[:, None]
        out[s:s + step] = f(q.reshape(-1, 3)).reshape(len(xb), n[1], n[2])
    return out


def mesh(key, f, lo, hi, h, attrs=None, relax=0):
    """(verts, tris, {attr: per-vertex values}); cached on `key` (a string that names everything f depends on)"""
    from skimage.measure import marching_cubes

    os.makedirs(CACHE, exist_ok=True)
    fn = os.path.join(CACHE, hashlib.sha1(f"{key}|{lo}|{hi}|{h}{"|r%d" % relax if relax else ""}".encode()).hexdigest()[:20] + ".npz")
    if os.path.exists(fn):
        z = np.load(fn)
        v, t = z["v"], z["t"]
    else:
        g = evalgrid(f, lo, hi, h)
        v, t, _, _ = marching_cubes(g, 0.0, spacing=(h, h, h))
        v = v + A(lo)
        t = t[:, ::-1]
        # pull the vertices onto the surface; relax slides them along it first, so no sliver triangle can fold over
        ed = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]])
        cnt = np.maximum(np.bincount(ed[:, 0], minlength=len(v)), 1)[:, None]
        for k in range(2 + relax):
            if k < relax:
                v = v + 0.6 * (np.stack([np.bincount(ed[:, 0], v[ed[:, 1], c], len(v)) for c in range(3)], -1) / cnt - v)
            e = h * 0.25
            d = f(v)
            n = np.stack([f(v + A(o) * e) - f(v - A(o) * e) for o in ((1, 0, 0), (0, 1, 0), (0, 0, 1))], -1) / (2 * e)
            nn = np.maximum((n * n).sum(-1), 0.2)
            v = v - np.clip(d / nn, -h, h)[:, None] * n
        np.savez(fn, v=v.astype(np.float32), t=t.astype(np.int32))
    v = v.astype(np.float64)
    return v, t, {k: fa(v) for k, fa in (attrs or {}).items()}
