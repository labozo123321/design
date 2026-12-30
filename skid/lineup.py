"""python lineup.py OUT.png name,name,... [close]   the cast standing in a row"""
import sys, time
from beasts import *
try:
    from robots import *
except ImportError:
    pass
groove.at("fall", 1); t0 = time.time(); reset()
names = sys.argv[2].split(","); close = len(sys.argv) > 3; n = len(names); W_ = .62 if close else 1.25
for i, nm in enumerate(names):
    P = globals()[nm]()
    P.key(1, at=((i - (n - 1) / 2) * W_, 0, 0), face=-.30 + .12 * i, **(dict(smile=.6, squint=.3, brow=(-.3, .4)) if i % 2 == 0 else dict(squint=.3, brow=(-.3, -.3), worry=-.5)), **(dict(spread=.85) if nm == "vesper" else {}))
world("#0a0d18", .35)
light("AREA", (-2.2, -3.0, 2.8), (0, 0, 1.2), 230, "#ffe6c4", 1.0); light("AREA", (2.6, 1.8, 2.6), (0, 0, 1.3), 340, "#6f9cff", 1.0); light("AREA", (-2.6, 1.8, 2.4), (0, 0, 1.3), 200, "#ff8a50", 1.0)
plane((0, 0, 0), 20, 20, pbr("#2a2622", .8))
c = camera(8); c.data.dof.use_dof = False
c.location = (0, -6.5, 1.5); look(c, (0, 0, 1.62 if close else 1.08)); c.data.sensor_fit = "AUTO"; c.data.lens = 100 if close else 58
sc = settings(100, 8); sc.cycles_curves.shape = "THICK"
sc.render.resolution_x, sc.render.resolution_y = (1700, 900) if close else (1700, 1000)
sc.render.filepath = sys.argv[1]
t1 = time.time(); bpy.ops.render.render(write_still=True); print("build", round(t1 - t0), "render", round(time.time() - t1))
