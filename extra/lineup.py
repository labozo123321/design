"""python lineup.py OUT.png name,name:arg,... [close]"""
import sys, time
import script, groove
groove.at("stroll", 1)
from people import *
t0 = time.time(); reset(); names = sys.argv[2].split(","); close = len(sys.argv) > 3; n = len(names); W_ = .62 if close else (1.2 if "car" not in sys.argv[2] else 3)
for i, nm in enumerate(names):
    k, *a = nm.split(":"); x = (i - (n - 1) / 2) * W_
    if k in ("Car", "Bus", "Truck_"):
        globals()[k]().key(1, T(x * 2.6, 3, 0) @ R(0, 0, -.6)); continue
    P = globals()[k](*map(int, a)); P.key(1, at=(x, 0, 0), face=-.25 + .1 * i, **(hold_((x, 0, 0), -.25 + .1 * i, (-.14, -.32, 1.16)) if k == "man" else {}), smile=.3, brow=(-.1, .2))
    if k == "man":
        sip(P, 1)
world("#8fb0d8", .8); light("AREA", (-2.2, -3.0, 2.8), (0, 0, 1.2), 230, "#ffe6c4", 1.0); light("AREA", (2.6, 1.8, 2.6), (0, 0, 1.3), 240, "#ffb06a", 1.0)
plane((0, 0, 0), 30, 30, pbr("#6a7a8a", .8)); c = camera(8); c.data.dof.use_dof = False
v = "Car" in sys.argv[2]; c.location = (0, -6.5 - 6 * v, 1.5 + v); look(c, (0, 0, 1.62 if close else 1.08)); c.data.sensor_fit = "AUTO"; c.data.lens = 100 if close else 58 - 10 * v
sc = settings(100, 8); sc.cycles_curves.shape = "THICK"; sc.render.resolution_x, sc.render.resolution_y = 1700, 900; sc.render.filepath = sys.argv[1]
bpy.ops.render.render(write_still=True); print("done", round(time.time() - t0))
