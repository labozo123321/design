"""python lineup.py OUT.png name[:arg],...   people standing in a row"""
import sys, time
import troops as X, groove
from troops import *
groove.at("s01", 1); t0 = time.time(); reset()
names = sys.argv[2].split(","); n = len(names); W_ = 1.0 if n < 4 else .74
for i, nm in enumerate(names):
    fn, _, a = nm.partition(":")
    P = getattr(X, fn)(*([int(a)] if a else []))
    P.key(1, at=((i - (n - 1) / 2) * W_, 0, 0), face=-.15 + .1 * i, **(dict(smile=.7, press=.1, squint=.5, brow=(-.3, .5), sleepy=.2) if i % 2 == 0 else dict(squint=.35, brow=(-.4, -.4), worry=-.5, frown=.2)))
world("#0a0d18", .35)
light("AREA", (-2.2, -3.0, 2.8), (0, 0, 1.2), 210, "#ffe6c4", 1.0); light("AREA", (2.6, 1.8, 2.6), (0, 0, 1.3), 300, "#6f9cff", 1.0); light("AREA", (-2.6, 1.8, 2.4), (0, 0, 1.3), 160, "#ffb070", 1.0)
plane((0, 0, 0), 20, 20, pbr("#2a2622", .8))
c = camera(8); c.data.dof.use_dof = False
c.location = (0, -5.0, 1.45); look(c, (0, 0, 1.33)); c.data.lens = 88; c.data.sensor_fit = "AUTO"
sc = settings(100, 10); sc.cycles_curves.shape = "THICK"
sc.render.resolution_x, sc.render.resolution_y = 1800, 1000
sc.render.filepath = sys.argv[1]
t1 = time.time(); bpy.ops.render.render(write_still=True); print("build", round(t1 - t0), "render", round(time.time() - t1))
