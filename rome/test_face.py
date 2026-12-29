"""python test_face.py OUT.png [who]   a line-up of expressions"""
import sys, os, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import face as F
from bl import *
import bl
from mathutils import Vector
t0 = time.time()
reset()
who = sys.argv[2] if len(sys.argv) > 2 else "hero"
def hero(): return F.Head(F.spec(name="hero", stub=.25, chin=1.15), F.roman(), "#6b3f1f")
def boss(): return F.Head(F.spec(name="boss", skin="#a8683f", w=1.10, jaw=1.12, nose=1.35, nose_w=1.35, hook=.8, old=1.0, iris="#3a2414", brow="#17100c", brow_w=1.6, ear=1.15, beard=dict(n=320, L=.095), beardc="#1c120d"), None)
EX = [dict(), dict(smile=.9, grin=1, squint=.5, brow=(.3, .5)), dict(open=1, wide=1, brow=(.8, .8)), dict(worry=-1, brow=(-.5, -.5), grin=.9, open=.2, frown=.3), dict(smile=.6, brow=(-.2, .9), look=(.35, 0), squint=.3), dict(smile=1, grin=.6, open=.8, blink=1), dict(worry=1, frown=.7, brow=(.4, .4)), dict(blink=1, press=1, frown=.4)]
for i, ex in enumerate(EX):
    h = (hero if who == "hero" else boss)()
    x, z = (i % 4 - 1.5) * .30, -(i // 4) * .46
    h.e.location, h.e.rotation_euler = (x, 0, z), (0, 0, -.35 if i % 2 else .25)
    h.pose(**ex)
world("#05070d", .25)
light("AREA", (-1.2, -1.5, .5), (0, 0, -.2), 42, "#ffe6c4", .6)
light("AREA", (1.6, .9, .7), (0, 0, -.2), 60, "#6f9cff", .5)
light("AREA", (-1.5, 1.2, .6), (0, 0, -.2), 40, "#ffb070", .5)
c = camera(8); c.data.dof.use_dof = False
c.location = (0, -3.1, -.25); look(c, (0, 0, -.27)); c.data.lens = 85
sc = settings(100, 24)
sc.cycles_curves.shape = "THICK"
sc.render.resolution_x, sc.render.resolution_y = 1500, 1200
c.data.sensor_fit = "AUTO"
sc.view_settings.view_transform = "AgX"
sc.render.filepath = sys.argv[1]
t1 = time.time()
bpy.ops.render.render(write_still=True)
print("build", round(t1 - t0), "render", round(time.time() - t1))
