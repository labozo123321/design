"""python test_folk.py OUT.png name,name,...  [lens cy cz tz]   people standing in a row"""
import sys, os, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import folk
from bl import *
t0 = time.time()
reset()
names = sys.argv[2].split(",")
n = len(names)
for i, nm in enumerate(names):
    fn, _, a = nm.partition(":")
    P = getattr(folk, fn)(*([a] if a and fn == "hero" else [int(a)] if a else []))
    if a in ("armour", "triumph"): folk.cape(P, folk.CRIMSON)
    P.key(1, at=((i - (n - 1) / 2) * .62, 0, 0), face=-.15 + .1 * i, smile=.8 * (i % 2), grin=.9 * (i % 2), brow=(.2, .3))
world("#0a0d18", .35)
light("AREA", (-2.2, -3.0, 2.8), (0, 0, 1.2), 210, "#ffe6c4", 1.0)
light("AREA", (2.6, 1.8, 2.6), (0, 0, 1.3), 300, "#6f9cff", 1.0)
light("AREA", (-2.6, 1.8, 2.4), (0, 0, 1.3), 160, "#ffb070", 1.0)
plane((0, 0, 0), 20, 20, pbr("#2a2622", .8))
c = camera(8); c.data.dof.use_dof = False
c.location = (0, -5.4, 1.35); look(c, (0, 0, 1.12)); c.data.lens = 60; c.data.sensor_fit = "AUTO"
sc = settings(100, 12)
sc.cycles_curves.shape = "THICK"
sc.render.resolution_x, sc.render.resolution_y = 1700, 1150
sc.render.filepath = sys.argv[1]
t1 = time.time()
bpy.ops.render.render(write_still=True)
print("build", round(t1 - t0), "render", round(time.time() - t1))
