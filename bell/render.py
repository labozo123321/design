"""python render.py shot OUTDIR [--pct 60] [--spp 8] [--frames a:b[:step] | f1,f2]  renders frames of one shot"""
import argparse, json, os, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import shots


a = argparse.ArgumentParser()
a.add_argument("shot"); a.add_argument("out"); a.add_argument("--pct", type=int, default=75); a.add_argument("--spp", type=int, default=2)
a.add_argument("--frames", default=""); a.add_argument("--noblur", action="store_true"); a.add_argument("--tl", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "timeline.json"))
a = a.parse_args()
s = json.load(open(a.tl))["shots"][a.shot]
n = s["frames"]
if ":" in a.frames:
    q = [int(x) for x in a.frames.split(":")]
    fs = list(range(q[0], min(n, q[1]), q[2] if len(q) > 2 else 1))
elif a.frames:
    fs = [min(n - 1, int(float(x) * (n - 1))) if "." in x else int(x) for x in a.frames.split(",")]
else:
    fs = list(range(n))
os.makedirs(a.out, exist_ok=True)
fs = [f for f in fs if not os.path.exists(f"{a.out}/{f:04d}.png")]
if not fs:
    print("nothing to do"); sys.exit()
BLUR = {"s27": .16, "s28": .2, "s29": .18, "s30": .2, "s25": .16, "s26": .14, "s22": .14, "s08": .25}
t0 = time.time()
reset()
fr = getattr(shots, a.shot)(n / FPS, s["ev"])
t1 = time.time()
lo, hi = max(0, min(fs) - 1), min(n + 1, max(fs) + 2)
every = range(max(0, lo - 14), hi) if len(fs) > 12 else sorted({g for f in fs for g in (f - 1, f, f + 1) if g >= 0})
fr(every[0], every[0] / FPS)  # once more than needed: some parts look at where the camera already is
for f in every:
    fr(f, f / FPS)
# keyed samples are one per frame: straight lines between them
t2 = time.time()
sc = settings(a.pct, a.spp, FPS, blur=a.shot in BLUR and not a.noblur)
sc.cycles.denoising_prefilter, sc.cycles.denoising_quality = "FAST", "BALANCED"
sc.render.motion_blur_shutter = BLUR.get(a.shot, 0.45)
if a.shot in BLUR:  # the scene cache goes stale for one frame when a blurred part comes to rest
    sc.render.use_persistent_data = False
print(a.shot, "build", round(t1 - t0, 1), "keys", round(t2 - t1, 1), flush=True)
for f in fs:
    sc.frame_set(f)
    tmp = f"{a.out}/tmp_{f:04d}.png"
    sc.render.filepath = tmp
    t = time.time()
    bpy.ops.render.render(write_still=True)
    os.replace(tmp, f"{a.out}/{f:04d}.png")
    print(a.shot, f, round(time.time() - t, 1), flush=True)
