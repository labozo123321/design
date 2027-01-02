"""python render.py shot OUTDIR [--pct 75] [--spp 6] [--frames a:b[:step] | .1,.5,.9]   frames already there are kept, so it can be stopped and started"""
import argparse, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.makedirs(os.environ.get("BELL_TEX", "/tmp/bell-tex"), exist_ok=True)
from script import SH, FPS
import groove, scene as scenes
from scene import *

a = argparse.ArgumentParser()
a.add_argument("shot"); a.add_argument("out"); a.add_argument("--pct", type=int, default=75); a.add_argument("--spp", type=int, default=6); a.add_argument("--frames", default=""); a.add_argument("--pre", default="ACCURATE"); a.add_argument("--q", default="BALANCED")
a.add_argument("--mask", action="store_true", help="only his outline, as see-through pictures: the ring goes behind him")
a = a.parse_args()
card = a.shot
s = SH[card]; n = s["frames"]
if ":" in a.frames:
    q = [int(x) if x else 0 for x in a.frames.split(":")]
    fs = list(range(q[0], min(n, q[1] or n), q[2] if len(q) > 2 else 1))
elif a.frames:
    fs = [min(n - 1, int(float(x) * (n - 1))) if "." in x else int(x) for x in a.frames.split(",")]
else:
    fs = list(range(n))
os.makedirs(a.out, exist_ok=True)
fs = [f for f in fs if not os.path.exists(f"{a.out}/{f:04d}.png")]
if not fs:
    print(a.shot, "nothing to do"); sys.exit()
t0 = time.time()
reset()
fr = getattr(scenes, a.shot)(n / FPS, s["start"] / FPS)
t1 = time.time()
every = range(max(0, min(fs) - 1), max(fs) + 2) if len(fs) > 12 else sorted({g for f in fs for g in (f - 1, f, f + 1) if g >= 0})
fr(every[0], groove.at(card, every[0]))  # twice: heads look at where the camera already is
for f in every:
    fr(f, groove.at(card, f))
t2 = time.time()
sc = settings(a.pct, a.spp, FPS, blur=False)
sc.cycles_curves.shape = "THICK"
sc.cycles.denoising_prefilter, sc.cycles.denoising_quality = a.pre, a.q
if a.mask:
    for o in bpy.data.objects:
        if not o.get("hero") and o.type != "CAMERA": o.hide_render = True
    sc.render.film_transparent = True; sc.render.image_settings.color_mode = "RGBA"; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.cycles.use_fast_gi = False
print(a.shot, "build", round(t1 - t0, 1), "keys", round(t2 - t1, 1), flush=True)
for f in fs:
    sc.frame_set(f)
    tmp = f"{a.out}/tmp_{f:04d}.png"
    sc.render.filepath = tmp
    t = time.time()
    bpy.ops.render.render(write_still=True)
    os.replace(tmp, f"{a.out}/{f:04d}.png")
    print(a.shot, f, round(time.time() - t, 1), flush=True)
