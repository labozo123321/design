"""python look1.py OUT.png what : a look at the props"""
import sys, time
import script, groove
groove.at("leap", 1)
from isles import *
t0 = time.time(); reset(); w = sys.argv[2]; c = camera(11); c.data.dof.use_dof = False
if w == "day" or w == "dusk":
    a = Air(); a.key(1, 0 if w == "day" else 1); cloudsea(); bridge(-8, 6)
    for k, (x, y, z, r) in enumerate(((-22, 48, -4, 9), (19, 62, 2, 11), (-44, 95, 8, 16), (42, 120, 3, 18), (6, 130, -8, 14))): isle((x, y, z), r, k, 7, k % 2 == 0, (-PI / 2 + .3 * (k - 2), r * .22, 24))[0]
    c.location = (.2, -4, 1.6); look(c, (0, 10, 1.9)); c.data.lens = 21
    S_ = Serpent(30, 1.5, ivy=120 if w == "dusk" else 0); S_.key(1, spline([(14, 14, -40), (13, 14, -12), (9, 15, 3), (5.5, 12.5, 6), (3.6, 9, 4.3)]), 53, .8, look_=(0, -2, 1.5), ivy=1)
    for k in range(4):
        s = sparkle(); s.location = (-.8, 1 + 2.2 * k, 1.3)
if w == "head":
    a = Air(); S_ = Serpent(5, 1.5, ivy=60); S_.key(1, lambda s: (0, -s, 0), 0, .75, ivy=1); c.location = (5.5, -8, 1.4); look(c, (0, -1.0, .2)); c.data.lens = 34; K2 = Kite(); K2.key(1, T(-3.5, 1, 1.4))
sc = settings(50, 4); sc.cycles_curves.shape = "THICK"; sc.render.filepath = sys.argv[1]; bpy.ops.render.render(write_still=True); print("done", round(time.time() - t0))
