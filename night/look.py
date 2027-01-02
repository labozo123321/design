"""python look.py OUT.png : his face, close, in the expressions the film uses"""
import sys, time
import script, groove
groove.at("night", 1)
from scene import *
reset(); c = camera(8); c.data.dof.use_dof = False; c.data.sensor_fit = "AUTO"
EX = [(EASY, {}), (HYPE, dict(open=.6)), (MEAN, {}), (SLY, {})]
for i, (e, x) in enumerate(EX): P = me(); P.beat = 0; P.key(1, at=(-.99 + .66 * i, 0, 0), face=(.0, .0, .25, -.3)[i], gaze=(-.99 + .66 * i, -3, 1.6), **{**e, **x})
c.location = (0, -4.6, 1.62); look(c, (0, 0, 1.60)); c.data.lens = 62
world("#8fa8d0", .6); light("AREA", (-2.2, -3.0, 2.8), (0, 0, 1.5), 230, "#ffe9d2", 1.0); light("AREA", (2.6, 1.8, 2.6), (0, 0, 1.5), 260, "#b48cff", 1.0)
sc = settings(70, 6); sc.cycles_curves.shape = "THICK"; sc.render.resolution_x, sc.render.resolution_y = 2200, 760; sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
