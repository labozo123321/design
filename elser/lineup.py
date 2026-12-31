"""python lineup.py OUT.png name[:arg],... [close]"""
import sys, time
import script, groove
groove.at("close_", 1)
from cast13 import *
t0 = time.time(); reset(); names = sys.argv[2].split(","); close = len(sys.argv) > 3; n = len(names); W_ = .62 if close else 1.2
for i, nm in enumerate(names):
    k, *a = nm.split(":"); x = (i - (n - 1) / 2) * W_
    if k == "Machine":
        m = Machine(); m.key(1, T(x, 0, 1.2), 20, .3, 10); continue
    P = globals()[k](*map(int, a)) if k != "capels" else elser(cap=True); P.key(1, at=(x, 0, 0), face=-.25 + .1 * i, smile=.1, brow=(-.1, .2))
world("#8fb0d8", .8); light("AREA", (-2.2, -3.0, 2.8), (0, 0, 1.2), 230, "#ffe6c4", 1.0); light("AREA", (2.6, 1.8, 2.6), (0, 0, 1.3), 240, "#ffb06a", 1.0)
plane((0, 0, 0), 30, 30, pbr("#6a7a8a", .8)); c = camera(8); c.data.dof.use_dof = False; c.location = (0, -6.5, 1.5); look(c, (0, 0, 1.55 if close else 1.0)); c.data.sensor_fit = "AUTO"; c.data.lens = 95 if close else 55
sc = settings(100, 8); sc.cycles_curves.shape = "THICK"; sc.render.resolution_x, sc.render.resolution_y = 1700, 900; sc.render.filepath = sys.argv[1]
bpy.ops.render.render(write_still=True); print("done", round(time.time() - t0))
