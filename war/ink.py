"""Our look: a drawn page that moves. The render only supplies colour, light, depth and shape; this file turns them into flat paint, dot shadows and ink lines."""
import math
import numpy as np
import cv2

INK = np.array((.016, .012, .030), np.float32)  # the line: nearly black, a little violet
STEP = 1.35  # stops of light in one flat tone
LUM = np.array((.2126, .7152, .0722), np.float32)


def passes(sc):
    """switch on what the ink needs and write it all to one file"""
    v = sc.view_layers[0]
    v.use_pass_z = v.use_pass_normal = v.use_pass_diffuse_color = v.use_pass_glossy_color = v.use_pass_emit = v.use_pass_object_index = True
    i = sc.render.image_settings
    try:
        i.media_type = "MULTI_LAYER_IMAGE"
    except Exception:
        pass
    i.file_format = "OPEN_EXR_MULTILAYER"; i.color_depth = "16"; i.exr_codec = "DWAA"
    sc.render.film_transparent = False


def load(fn):
    import OpenEXR
    ch = {}
    with OpenEXR.File(fn, separate_channels=True) as f:
        for p in f.parts:
            n = p.name()
            for k, c in p.channels.items():
                ch[(k if "." in k else n + "." + k).replace("ViewLayer.", "")] = np.nan_to_num(np.asarray(c.pixels, np.float32), posinf=1e5, neginf=-1e5)
    def g(p, c="RGB"):
        k = [x for q in c for x in ch if x.startswith(p + ".") and x.endswith("." + q)]
        return np.stack([ch[x] for x in k], -1)
    one = lambda p: next(v for k, v in ch.items() if k.startswith(p + "."))
    return dict(com=g("Combined"), dif=g("Diffuse Color"), glo=g("Glossy Color"), emi=g("Emission"), nor=g("Normal", "XYZ"), z=one("Depth"), idx=np.round(one("Object Index")))


def curve(x):
    """scene light to screen brightness: a long toe, a firm middle, a soft top"""
    t = np.clip((np.log2(np.maximum(x, 1e-6)) + 9.2) / 13.2, 0, 1)
    return 1 / (1 + np.exp(-10.2 * (t - .535)))


def sm(a, b, x):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def dots(h, w, px=11.0, ang=.62):
    """a screen of round dots, 0..1"""
    y, x = np.mgrid[0:h, 0:w].astype(np.float32); c, s = math.cos(ang), math.sin(ang)
    return .5 - .25 * (np.cos((x * c + y * s) * 2 * math.pi / px) + np.cos((-x * s + y * c) * 2 * math.pi / px))


def draw(P, size=(1080, 1920), line=1.0, dot=True):
    """passes -> uint8 picture"""
    W, H = size; up = lambda a, m=cv2.INTER_CUBIC: cv2.resize(a, (W, H), interpolation=m) if a.shape[1] != W else a
    h0, w0 = P["z"].shape; k = H / 1920
    idx = P["idx"]; alb = P["dif"] + P["glo"]; emi = P["emi"]; com = np.maximum(P["com"] - emi, 0)
    al = np.maximum(alb @ LUM, .012); lit = com @ LUM; L = lit / al
    hue = com / np.maximum(lit, 1e-5)[..., None] / np.maximum(alb / al[..., None], .05)  # the colour of the light alone
    ok = ((emi @ LUM < .01) & (al > .015)).astype(np.float32); ok = cv2.erode(ok, np.ones((3, 3))) + 1e-4; wb = cv2.GaussianBlur(ok, (0, 0), 2.2)  # never read the light off a lamp's edge
    hue = np.clip(cv2.GaussianBlur(np.minimum(hue, 4) * ok[..., None], (0, 0), 2.2) / wb[..., None], .25, 2.6); hue /= np.maximum(hue @ LUM, 1e-3)[..., None]
    lg = np.log2(np.maximum(L, 2 ** -12))
    lg = cv2.bilateralFilter(lg.astype(np.float32), 5, .8, 1.6)
    gx = np.abs(np.diff(lg, axis=1, prepend=lg[:, :1])); gy = np.abs(np.diff(lg, axis=0, prepend=lg[:1])); steep = up(cv2.GaussianBlur(cv2.dilate(sm(.12, .30, np.maximum(gx, gy)), np.ones((3, 3))), (0, 0), .8), cv2.INTER_LINEAR)  # a real edge stays a clean edge
    # ------- flat tones with a dotted step between them
    LG = up(lg); fig = up((idx >= 1).astype(np.float32), cv2.INTER_LINEAR); skin = up(((idx % 10) == 1).astype(np.float32), cv2.INTER_LINEAR)
    u = LG / STEP; b = np.floor(u); f = u - b
    hard = sm(.46, .54, f)
    if dot:
        D = dots(H, W, 11 * k); wide = sm(.22, .78, f); dd = sm(-.10, .10, wide - (.08 + .84 * D)); m = np.clip(np.maximum(skin, steep), 0, 1); hard = hard * m + dd * (1 - m)
    q = (b + hard) * STEP
    tone = 2 ** (q * .84 + LG * .16)
    A_ = np.maximum(up(alb), 0); col = A_ * up(hue) * tone[..., None] + np.maximum(up(emi), 0)
    # ------- paint: brightness through the curve, colour kept strong, shadows pushed to violet
    l = np.maximum(col @ LUM, 1e-6); y = curve(l); ch = col / l[..., None]
    sat = 1.16; ch = 1 + (ch - 1) * sat
    lin = y ** 2.2
    out = np.maximum(ch * lin[..., None], 0)
    over = np.maximum(out.max(-1) - 1, 0); out = out / (1 + over[..., None]) + (over / (1 + over) * .55)[..., None]
    sh = (1 - sm(.0, .34, y))[..., None]; out = out * (1 - .30 * sh) + np.array((.030, .022, .085), np.float32) * sh * .42
    # ------- ink
    z, n = P["z"], P["nor"]; zz = np.minimum(z, 400)
    def both(a, d):
        return (np.roll(a, d, 1), np.roll(a, -d, 1), np.roll(a, d, 0), np.roll(a, -d, 0))
    lap = np.zeros_like(z); cre = np.zeros_like(z); ids = np.zeros_like(z)
    a, b_, c, d = both(zz, 1); inv = 1 / np.maximum(zz, .05); ia, ib, ic, id_ = both(inv, 1)
    lap = np.maximum(np.abs(ia + ib - 2 * inv), np.abs(ic + id_ - 2 * inv)) / inv  # curvature of depth: only real steps
    for m in both(n, 1)[:4:2] + both(n, 1)[1:4:2]:
        cre = np.maximum(cre, 1 - (n * m).sum(-1))
    for m in both(idx, 1)[::2]:
        ids = np.maximum(ids, (m != idx).astype(np.float32))
    eye = cv2.dilate(((idx % 10) == 4).astype(np.uint8), np.ones((3, 3), np.uint8)) > 0; ids[eye] = 0; cre[eye] = 0; lap[eye] = 0  # the lash line is already drawn
    for m in (ids, cre, lap):  # no line round the page itself
        m[:2] = m[-2:] = 0; m[:, :2] = m[:, -2:] = 0
    near = np.clip(3.2 / np.maximum(zz, .3), .0, 1)
    isfig = cv2.dilate((idx >= 1).astype(np.float32), np.ones((3, 3)))
    step = sm(.020, .060, lap); edge = np.maximum(step, ids)
    crease = sm(.20, .55, cre) * (.35 + .65 * isfig) * (.3 + .7 * near)
    bold = edge * isfig; thin = np.maximum(edge * (.35 + .65 * near), crease)
    def stroke(m, px):  # blow the mask up, round it, cut it clean
        m = up(m.astype(np.float32), cv2.INTER_LINEAR); m = cv2.GaussianBlur(m, (0, 0), 1.0 * px * k); return m
    sc_ = w0 / 1080
    l1 = sm(.10, .30, stroke(bold, 2.1 * line) * (1.0)) ; l2 = sm(.16, .44, stroke(thin, 1.25 * line)) * .86
    I = np.clip(np.maximum(l1, l2), 0, 1)[..., None]
    I *= (1 - sm(.55, 1.5, up(emi) @ LUM))[..., None]  # light burns the line away
    out = out * (1 - I) + INK * I
    return (np.clip(out, 0, 1) ** (1 / 2.2) * 255 + .5).astype(np.uint8)


def convert(src, dst, **k):
    import os
    im = draw(load(src), **k); t = dst + ".tmp.png"; cv2.imwrite(t, im[..., ::-1], [cv2.IMWRITE_PNG_COMPRESSION, 2]); os.replace(t, dst)
