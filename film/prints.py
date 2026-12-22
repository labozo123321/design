"""The family photos inside the film. Every one of them was taken by the same person, and something of theirs is always in it.
   python prints.py name [px]"""
import os, sys, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl import *
import sets, cast
from sets import TEX
from anim import *
from mathutils import Vector

ARMS = lambda x, y, z: ("c", x, y, z)


def shadow_man(x=0.12):
    """the photographer, seen by the sun and not by the camera"""
    w = cast.wes(("hold", "hold"))
    w.key(None, at=(x, -2.55, 0), face=math.pi, handR=("c", -0.07, -0.22, 1.50), handL=("c", 0.07, -0.22, 1.50), poleR=(-1, .3, -.5), poleL=(1, .3, -.5))
    for o in [w.arm, w.head.e, *w.hands, *w.shoes]:
        for q in [o, *o.children_recursive]:
            q.visible_camera = False
    return w


def cam(pos, tgt, lens=30, f=9):
    c = camera(f)
    c.location, c.data.lens = pos, lens
    look(c, tgt)
    c.data.dof.focus_distance = (Vector(tgt) - Vector(pos)).length
    return c


def group():
    """the one June picks: everybody, and a gap at the end"""
    sets.yard(); sets.sunset(4.6, 0.10, 0.36); shadow_man(1.02)
    g, m, j, d = cast.grandpa(), cast.mom(), cast.june(), cast.dee()
    g.key(None, at=(-0.80, 0.72, 0), face=0.10, smile=.6, headr=(0, .05, 0), handL=("c", .34, .10, 1.24), look=(.0, .02), squint=.35)
    m.key(None, at=(-0.26, 0.62, 0), face=0.02, smile=.9, open=.15, headr=(0, -.08, 0), handL=("c", .10, -.17, 1.00), handR=("c", -.10, -.17, 1.00), squint=.2)
    j.key(None, at=(-0.02, 0.10, 0), face=-0.05, smile=1, open=.45, handR=("c", -.38, -.10, 1.62), handL=("c", .38, -.08, 1.60), headr=(-.05, .08, 0), poleR=(-1, .5, -.6), poleL=(1, .5, -.6))
    d.key(None, at=(0.34, 0.66, 0), face=-0.08, smile=1, open=.3, headr=(0, .10, 0), handR=("c", -.30, .02, 1.28), squint=.2)
    cam((0.18, -3.0, 1.40), (0.13, 0.6, 0.83), 49)


def gramps():
    sets.yard(); sets.sunset(4.6, -0.15, 0.36); shadow_man()
    g, j = cast.grandpa(), cast.june()
    g.key(None, at=(-0.28, 0.35, 0), face=-.2, smile=.7, aim=(0.4, .1, 1.0), aimw=.6, handL=("c", .30, -.25, 1.05), squint=.3)
    j.key(None, at=(0.30, 0.15, 0), face=.45, smile=1, open=.6, aim=(-.3, .3, 1.5), aimw=.7, handR=("c", -.3, -.25, 1.45))
    cam((0.0, -2.0, 1.15), (0.02, .3, .82), 30)


def cake():
    sets.yard(); sets.sunset(4.6, 0.35, 0.40); shadow_man()
    j = cast.june()
    j.key(None, at=(0.05, 0.1, 0), face=0, smile=1, open=.5, blink=1, handR=("c", -.14, -.30, 1.42), handL=("c", .14, -.30, 1.42), shrug=.5)
    cam((0.05, -1.7, 1.0), (0.05, .1, .82), 30)


def moms():
    sets.kitchen("evening")
    m, j = cast.mom(), cast.june()
    m.key(None, at=(-0.45, 2.75, 0), face=.05, smile=.8, headr=(.1, -.25, 0), handL=("c", .20, -.25, .95))
    j.key(None, at=(-0.12, 2.52, .16), face=-.1, smile=.9, headr=(0, .28, 0))
    cam((-0.25, 0.95, 1.25), (-0.28, 2.7, 1.12), 32)


def blur():
    sets.yard(); sets.sunset(4.6, 0.3, 0.4); shadow_man()
    j = cast.june()
    j.key(None, at=(0.1, -.5, .22), face=.5, smile=1, open=.8, handR=("c", -.42, .0, 1.5), handL=("c", .42, -.1, 1.55), footR=(-.2, -.2, .15), footL=(.2, .3, .25), headr=(-.1, .2, 0))
    cam((0.0, -2.2, .8), (0.05, -.4, .85), 28)


def aunt():
    sets.groomer()
    d, p = cast.dee(), cast.poodle(False)
    p.location, p.rotation_euler = (0.62, 2.0, 0.725), (0, 0, -.5)
    d.key(None, at=(0.05, 2.15, 0), face=.1, smile=1, open=.4, headr=(0, -.15, 0), handL=("c", .34, -.22, 1.05))
    cam((0.2, 0.2, 1.35), (0.28, 2.1, 1.22), 30)


def two():
    sets.yard(); sets.sunset(4.6, 0.0, 0.36); shadow_man()
    m, d = cast.mom(), cast.dee()
    m.key(None, at=(-0.25, .3, 0), face=.25, smile=1, open=.6, squint=.6, headr=(-.2, .1, .1))
    d.key(None, at=(0.30, .35, 0), face=-.3, smile=1, open=.7, squint=.6, headr=(-.1, .15, -.1), handR=("c", -.30, -.12, 1.2))
    cam((0.0, -1.75, 1.35), (0.02, .3, 1.12), 30)


def tooth():
    sets.kitchen("evening")
    j = cast.june()
    j.key(None, at=(-0.5, 2.5, .3), smile=1, open=.7, headr=(-.1, 0, 0), wide=.3)
    cam((-0.5, 1.75, 1.42), (-0.5, 2.5, 1.33), 30)


def wesid():
    """the picture they used for the vote"""
    w = cast.wes()
    w.key(None, headr=(-.12, .10, .05), blink=.45, open=.35, sleepy=.5, look=(.3, .1), brow=(.4, -.2))
    cube((0, .9, 1.5), (6, .1, 4), pbr("#8d9aa8", .9), 0)
    light("AREA", (.05, -1.3, 1.62), (0, 0, 1.5), 30, "#ffffff", .12)
    world("#c8ccd2", .5)
    cam((0, -1.02, 1.42), (0, 0, 1.475), 48)


def jaw():
    """the guy in the video"""
    import head as H
    from body import Char
    sp = H.spec(name="jaw", skin="#d29a72", w=1.02, jaw=1.42, chin=1.75, cheek=1.25, nose=1.05, iris="#4f88a8", brow_w=1.35, seed=40)
    c = Char(sp, dict(top="#17181c", pants="#22242a", shoe="#ffffff", sleeve="short", rib=False, hem=.84, fat=1.22, loose=1.05), cast.crop(0.012, 0.05), "#2a1a10", s=1.08, hs=1.04)
    c.key(None, face=.30, headr=(-.10, .06, -.05), squint=.75, press=.6, brow=(.5, -.3), smile=.15, look=(-.28, 0))
    cube((0, 1.2, 1.5), (6, .1, 4), pbr("#26233a", .9), 0)
    light("AREA", (-1.2, -1.3, 2.4), (0, 0, 1.6), 75, "#ffe9d2", .5)
    light("AREA", (1.2, .8, 2.0), (0, 0, 1.6), 90, "#ff3f7f", .5)
    light("AREA", (-1.4, .8, 1.8), (0, 0, 1.6), 70, "#3f8cff", .5)
    world("#1a1826", .4)
    cam((0, -1.25, 1.60), (0, 0, 1.62), 50)


ALL = ["group", "gramps", "cake", "moms", "blur", "aunt", "two", "tooth", "jaw", "wesid"]
if __name__ == "__main__":
    n = sys.argv[1]
    t0 = time.time()
    reset()
    globals()[n]()
    w, h = (900, 780) if n == "group" else (430, 900) if n == "jaw" else (640, 640) if n == "wesid" else (480, 480)
    k = float(sys.argv[2]) if len(sys.argv) > 2 else 1
    sc = settings(100, 32, blur=False)
    sc.render.resolution_x, sc.render.resolution_y = int(w * k), int(h * k)
    sc.render.filepath = os.path.join(TEX, f"p_{n}.png")
    bpy.ops.render.render(write_still=True)
    print(n, "t", round(time.time() - t0, 1))
