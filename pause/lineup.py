"""python lineup.py OUT.png ace|me|kid [close]"""
import sys, time
import script, groove
groove.at("leap", 1)
from cast import *
t0 = time.time(); reset(); w = sys.argv[2]; z = 1.0
c = camera(8); c.data.dof.use_dof = False; c.data.sensor_fit = "AUTO"
if w == "ace":
    for i, (x, fc) in enumerate(((-1.35, .3), (-.1, -.25), (1.15, 2.6))):
        P = ace(); P.key(1, at=(x, 0, 0), face=fc, **(dict(smile=.7, grin=.5, brow=(.3, .1)) if i else dict(open=.9, worry=-.8, brow=(-.5, -.5)))); P.bird.scale = (1, 1, 1); TL = Tail(seed=i); TL.key(1, (x, .12, 1.48), (.7, .8, .1), .3 * i)
    c.location = (0, -6.2, 1.5); look(c, (0, 0, 1.05)); c.data.lens = 55
    if len(sys.argv) > 3:
        c.location = (-.1, -3, 1.75); look(c, (-.1, 0, 1.68)); c.data.lens = 95
world("#8fb0d8", .9); light("AREA", (-2.2, -3.0, 2.8), (0, 0, 1.2), 230, "#ffe6c4", 1.0); light("AREA", (2.6, 1.8, 2.6), (0, 0, 1.3), 240, "#ffb06a", 1.0)
plane((0, 0, 0), 30, 30, pbr("#6a7a8a", .8))
sc = settings(70, 6); sc.cycles_curves.shape = "THICK"; sc.render.resolution_x, sc.render.resolution_y = 1700, 1000; sc.render.filepath = sys.argv[1]
bpy.ops.render.render(write_still=True); print("done", round(time.time() - t0))
