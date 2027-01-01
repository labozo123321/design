"""python look.py OUT.png me|cab|faces"""
import sys, time
import script, groove
groove.at("night", 1)
from folk2 import *
t0 = time.time(); reset(); w = sys.argv[2]; c = camera(8); c.data.dof.use_dof = False; c.data.sensor_fit = "AUTO"
mk = me if w == "me" else gran
EX = [dict(smile=.5, brow=(.2, .0)), dict(open=.8, wide=.9, worry=.6, brow=(.6, .6)), dict(press=.3, sleepy=.35, brow=(.05, .05))]
for i, (x, fc) in enumerate(((-1.25, .35), (0, -.1), (1.25, 2.7))): P = mk(); P.beat = 0; P.key(1, at=(x, 0, 0), face=fc, **EX[i])
c.location = (0, -5.4, 1.35); look(c, (0, 0, 1.0)); c.data.lens = 52
if len(sys.argv) > 3: c.location = (-.62, -3.6, 1.62); look(c, (-.62, 0, 1.45)); c.data.lens = 62
world("#8fa8d0", .7); light("AREA", (-2.2, -3.0, 2.8), (0, 0, 1.2), 200, "#ffe6c4", 1.0); light("AREA", (2.6, 1.8, 2.6), (0, 0, 1.3), 260, "#b48cff", 1.0); plane((0, 0, 0), 30, 30, pbr("#4a4f5a", .8))
sc = settings(70, 6); sc.cycles_curves.shape = "THICK"; sc.render.resolution_x, sc.render.resolution_y = 1700, 1000; sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True); print("done", round(time.time() - t0))
