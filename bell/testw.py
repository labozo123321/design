import sys, time
from world import *
which, out = sys.argv[1], sys.argv[2]
pct = int(sys.argv[3]) if len(sys.argv) > 3 else 40
reset(); T0 = time.time()
if which == "giant":
    fog("#2b3560", .0035)
    sky("#121a3c", "#3d3f73", "#c9785a", light=("#5b6ca8", .55))
    light("SUN", (-1, -1, 1.0), (0, 0, 0), 2.6, "#ffb98a", .03)
    light("SUN", (1.2, .9, .8), (0, 0, 0), 2.2, "#7aa2ff", .03)
    G = Giant()
    G.key(1, T(0, 0, 95), arms=dict(R=((-34, -8, 62), (-24, -26, 52)), L=((34, 0, 66), (30, -10, 40))), hands=dict(R=R(0, 0, 0), L=R(-1.2, 0, 0)), lid=.75)
    cube((0, 0, -2), (900, 900, 4), ground_mat(scale=.05), 0)
    c = cam(16); cam_key(c, 1, (-30, -150, 30), (0, 0, 72), 24, None, 0, 0)
elif which == "loft":
    fog("#28305a", .012)
    sky("#0e1534", "#2b2f62", "#8a5670", stars=1, light=("#4a5a98", .5))
    e, c_, rope = loft()
    far_city(n=50)
    lantern((-2.2, -1.6, 2.9), 60, 1.6); light("AREA", (4.5, 5, 5), (0, 0, 2), 500, "#6f94ff", 2)
    p = bram(); e.rotation_euler = (0, .35, 0); rope.location = (.15, 0, 4.4)
    p.key(1, at=(.1, .35, 0), face=.2, handR=(.12, 0, 2.05), handL=(.18, 0, 1.75), aim=(0, -1.5, 3.2), aimw=.6, eyes="half", brows="flat", mouth="grit")
    c = cam(5); cam_key(c, 1, (-1.5, -4.6, 1.0), (0, 0, 2.5), 22, (0, .2, 1.8), 0, 0)
elif which == "house":
    fog("#4a4468", .012)
    sky("#1a2350", "#5a4a78", "#e8905c", light=("#6a78b0", .5))
    cube((0, 0, -.1), (60, 200, .2), cobble(), 0)
    for k in range(6):
        for s in (-1, 1):
            h = house(k + (s > 0) * 3); h.location = (s * 6, 2 + k * 6.4, 0); h.rotation_euler = (0, 0, s * PI / 2)
    tower_far((0, 44, 0), 1.2)
    light("AREA", (-6, -4, 9), (0, 6, 1), 900, "#ffc48a", 3); light("SUN", (1.2, .9, .8), (0, 0, 0), .9, "#7aa2ff", .03)
    p = bram(); p.key(1, at=(0, 1, 0), **walk(.2), eyes="half", brows="flat", mouth="flat")
    c = cam(6); cam_key(c, 1, (-.6, -4.5, 1.2), (0, 6, 2.6), 24, (0, 1, 1.6), 0, 0)
elif which == "face":
    sky("#141b3a", "#40406e", "#d08050", light=("#5a6a9a", .5))
    light("AREA", (-2.2, -2.5, 3.2), (0, 0, 1.7), 170, "#ffc48a", 1.2); light("AREA", (2.2, 1.6, 2.8), (0, 0, 1.6), 260, "#7fa4ff", 1)
    p = bram(); p.key(1, at=(-.42, 0, 0), face=.15, eyes="half", brows="worry", mouth="flat")
    q = wren(); q.key(1, at=(.55, -.2, .45), face=-.2, eyes="happy", brows="up", mouth="a")
    c = cam(3); cam_key(c, 1, (0, -3.1, 1.65), (0, 0, 1.5), 40, None, 0, 0)
sc = settings(pct, 6, blur=False); sc.frame_set(1); sc.render.filepath = out
print("build", time.time() - T0, flush=True); t = time.time(); bpy.ops.render.render(write_still=True); print("render", time.time() - t)
