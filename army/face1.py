"""python face1.py OUT.png name[:arg] [expr]   one person, close, lit like the film"""
import sys
import troops as X, groove
from troops import *
groove.at("s01", 1); reset(); c = camera(8); c.data.dof.use_dof = False
fn, _, a = sys.argv[2].partition(":"); P = getattr(X, fn)(*([int(a)] if a else []))
E = dict(cool=dict(smile=.75, press=.15, squint=.55, brow=(-.05, .75), sleepy=.35), mad=dict(frown=.8, worry=-.9, brow=(-.6, -.6), squint=.5), grin=dict(smile=1, grin=1, squint=.45, brow=(.25, .25)))[sys.argv[3] if len(sys.argv) > 3 else "cool"]
P.key(1, face=.12, **E); wall("#13306e", "#02040c", y=5, glow="#2f62c0", gr=1.6)
world("#0a1636", .5); light("AREA", (-1.4, -1.9, 2.8), (0, 0, 1.45), 105, "#ffe0b8", .7); light("AREA", (1.7, 1.5, 2.4), (0, 0, 1.45), 170, "#5f8dff", .9); light("AREA", (-1.8, 1.4, 2.3), (0, 0, 1.45), 110, "#ffb060", .9)
c.location = (0, -1.75, 1.50); look(c, (0, 0, 1.38)); c.data.lens = 40
sc = settings(100, 10, blur=False); sc.cycles_curves.shape = "THICK"; sc.render.resolution_x, sc.render.resolution_y = 720, 900; c.data.sensor_fit = "AUTO"
sc.frame_set(1); sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True)
