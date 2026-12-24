"""python test.py NAME OUT.png : a line-up"""
import sys
from cast import *
which, out = sys.argv[1], sys.argv[2]
reset()
sky("#141b3a", "#40406e", "#d08050", light=("#5a6a9a", .5))
cube((0, 0, -.05), (40, 40, .1), cobble(), 0)
light("AREA", (-3.2, -3.5, 4.2), (0, 0, 1.2), 420, "#ffc48a", 1.6)
light("AREA", (3.2, 2.6, 3.4), (0, 0, 1.3), 460, "#7fa4ff", 1.2)
if which == "a":
    P = [(bram(), -1.9), (father(), -.75), (boy(), .25), (wren(), 1.05), (king(True), 2.05)]
    F = [("half", "flat", "flat"), ("open", "flat", "smile"), ("open", "worry", "sad"), ("happy", "up", "a"), ("half", "one", "smirk")]
    c = cam(8); cam_key(c, 1, (0, -6.8, 1.45), (0, 0, 1.0), 36, None, 0, 0)
    h = hammer(); put(h, T(-2.75, -.1, .45), 1)
else:
    P = [(folk(i), -2.2 + i * .85) for i in range(5)] + [(folk(9, True), 2.2)]
    F = [("open", "flat", "flat"), ("wide", "up", "o"), ("angry", "angry", "grit"), ("sad", "sad", "sad"), ("open", "flat", "smile"), ("half", "flat", "flat")]
    c = cam(8); cam_key(c, 1, (0, -7.6, 1.45), (0, 0, 1.0), 36, None, 0, 0)
for (p, x), (e, b, m) in zip(P, F):
    p.key(1, at=(x, 0, 0), face=.25 * -x / 2, rR=(.15, .10, 0), rL=(-.1, .10, 0), eyes=e, brows=b, mouth=m)
sc = settings(int(sys.argv[3]) if len(sys.argv) > 3 else 50, 6, blur=False)
sc.render.resolution_x, sc.render.resolution_y = 1920, 1080
sc.frame_set(1); sc.render.filepath = out
import time; t = time.time(); bpy.ops.render.render(write_still=True); print("render", time.time() - t)
