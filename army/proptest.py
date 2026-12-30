import sys, time
from gear import *
which = sys.argv[1]; reset(); groove.at("s01", 3); c = camera(8); c.data.dof.use_dof = False
world("#0a0d18", .4)
L = lambda t: (light("AREA", (-2.2, -3.0, 2.8), t, 160, "#ffe6c4", 1.0), light("AREA", (2.6, 1.8, 2.6), t, 220, "#6f9cff", 1.0))
if which == "guns":
    L((0, 0, .3)); wall("#2a3040", "#101420", y=4)
    for k, (g, x, z) in enumerate(((sten(), -.05, 1.05), (mg(), 0, .55), (pistol(), .45, .95), (rifle(), 0, .12))):
        g.location, g.rotation_euler = (x, 0, z), (0, 0, -1.2)
    g, q = grenade(2.2); g.location = (-.5, 0, .62); q.location = (-.32, 0, .85); q.rotation_euler = (1.3, 0, 0)
    h = helmet_prop(True); h.location = (.62, 0, .35); h = helmet_prop(); h.location = (-.62, 0, .22)
    c.location = (0, -3.6, .75); look(c, (0, 0, .62)); c.data.lens = 60
elif which == "blast":
    cobbles(); wall("#3a1408", "#0a0302", y=14, glow="#8a3010")
    B_ = [Blast((x, 0, 0), .8, seed=i) for i, x in enumerate((-2.4, 0, 2.4))]
    g = sten(); g.location = (0, -2.3, .7); g.rotation_euler = (0, 0, .9); m = Muzzle(g)
    c.location = (0, -6, 1.3); look(c, (0, 0, 1.0)); c.data.lens = 34
    for f in (0, 1, 2, 3, 4):
        groove.at("s01", f)
        for b, a in zip(B_, (.0, .12, .50)): b.key(f, a + f / 24 - 3 / 24 if a else f / 24 - 3 / 24 + .02)
        m.key(f, g.matrix_basis)
elif which == "street":
    wall("#1a2f5a", "#04060e", y=40, w=90, h=50, z=10, glow="#4a78c8", gz=6, gr=9); street(); L((0, 3, 2)); light("AREA", (0, 4, 7), (0, 8, 0), 700, "#7fa8ff", 4)
    c.location = (0, -1.4, 1.6); look(c, (0, 6, 2.4)); c.data.lens = 26
elif which == "field":
    wall("#f0b060", "#5a88b8", y=60, w=140, h=70, z=14, glow="#fff0c0", gz=5, gr=12); plane((0, 20, 0), 90, 60, ground_mat("#5a6a2a", "#8a8a3a")); skyline(34, "#5a4a52"); M_ = Mill((-2.6, 11, 0)); M_.key(3, .4)
    light("SUN", (-4, -3, 5), (0, 0, 0), 3, "#fff0d0", .05)
    e, k = cannon(); e.location = (1.8, 5, 0); sandbags(-1.2, .6, 2.4); b, wv = banner((.2, 3.5, .5), cols=("#d8402a", "#f4f0e6", "#3f6fc8")); wv(3, 0)
    c.location = (0, -1.4, 1.6); look(c, (0, 6, 2.2)); c.data.lens = 30
sc = settings(100, 8, blur=False); sc.render.resolution_x, sc.render.resolution_y = (900, 1200) if which in ("street", "field") else (1300, 850); c.data.sensor_fit = "AUTO"
sc.frame_set(3); sc.render.filepath = sys.argv[2]; t = time.time(); bpy.ops.render.render(write_still=True); print(which, round(time.time() - t))
