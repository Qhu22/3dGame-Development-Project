"""Rural buildings seen from the sea: full model and a very simple _lod1. blender -b -P sites.py -- <repo>/ArtSource/lib out.fbx [preview.png]"""
import sys; P = sys.argv[sys.argv.index('--') + 1:]; sys.path.insert(0, P[0])
from meshkit import *
import math, random
rnd = random.Random(5); F = -3.0; pi = math.pi
def foot(m, x0, z0, x1, z1, layer, t=W, top=.35, out=.12): m.box(((x0 + x1) / 2, (F + top) / 2, (z0 + z1) / 2), (x1 - x0 + 2 * out, top - F, z1 - z0 + 2 * out), layer, t, 'xXzZY', .8, .5)
def house(l, w, d, h, rh, wl, wt, rl, rt=W, base=4, chim=10, shut=None, over=.35, door=(.38, .28, .2), win=True, kind='window'):
    m = MK(); a, b = w / 2, d / 2; foot(m, -a, -b, a, b, base)
    if l:
        for q in (((a, b), (-a, b)), ((-a, b), (-a, -b)), ((-a, -b), (a, -b)), ((a, -b), (a, b))): m.wall(*q, h, wl, wt)
        if rh: m.gable(-a, -b, a, b, h, rh, over, rl, rt, wl, wt)
        else: m.box((0, h + .1, 0), (w + .1, .5, d + .1), wl, wt)
        for x in (-w * .27, w * .27): m.quad((x - .4, 1.1, b + .03), (x + .4, 1.1, b + .03), (x + .4, 2.1, b + .03), (x - .4, 2.1, b + .03), 24, W, (0, 0, 1), 1)
        return m
    k = dict(kind='shutter', shutter_tint=shut) if shut else dict(kind=kind); H = [dict(u=w * .5, v=0, w=1.05, h=2.05, kind='door', door_tint=door), dict(u=w * .23, v=.95, w=.8, h=1.05, **k), dict(u=w * .77, v=.95, w=.8, h=1.05, **k)]
    m.wall((a, b), (-a, b), h, wl, wt, H); m.wall((-a, b), (-a, -b), h, wl, wt, [dict(u=d * .5, v=1, w=.7, h=.9)]); m.wall((-a, -b), (a, -b), h, wl, wt, [dict(u=w * .3, v=1, w=.7, h=.9)]); m.wall((a, -b), (a, b), h, wl, wt, [dict(u=d * .5, v=1, w=.7, h=.9)])
    if rh:
        m.gable(-a, -b, a, b, h, rh, over, rl, rt, wl, wt); chim and m.box((w * .32, h + rh * .8, 0), (.75, rh + 1.1, .6), chim, W); 
    else:
        m.box((0, h + .12, 0), (w, .24, d), wl, wt)
        for x, z, sx, sz in ((0, b - .1, w, .2), (0, -b + .1, w, .2), (a - .1, 0, .2, d), (-a + .1, 0, .2, d)): m.box((x, h + .42, z), (sx, .5, sz), wl, wt)
        m.box((w * .3, h + .8, -d * .25), (.6, 1.1, .6), wl, wt)
    return m
WH = (.60, .59, .56); parts = {}
def add(n, f):
    for l in (0, 1):
        rnd.seed(3); m = f(l); 
        if l == 0: m.ao(2.5, 10)
        parts[n + ('_lod1' if l else '')] = m
add('house_white', lambda l: house(l, 8.6, 5.6, 2.9, 1.5, 3, WH, 0, (.55, .5, .46), 4, 3, (.18, .34, .42)))
def stone(l):
    m = house(l, 8.2, 6, 4.9, 1.7, 4, (.55, .5, .43), 0, (.5, .47, .42), 7, 4, (.24, .33, .26))
    if not l: m.box((-5.0, 1.1, -.4), (1.9, 2.2, 3.4), 4, (.52, .48, .42)); m.quad((-6.2, 2.15, -2.3), (-6.2, 2.15, 1.5), (-4.05, 2.9, 1.5), (-4.05, 2.9, -2.3), 0, W, (-1, 2, 0))
    return m
add('house_stone', stone); add('house_thatch', lambda l: house(l, 9.4, 5.4, 2.3, 3.0, 4, (.62, .6, .54), 2, (.5, .48, .42), 7, 7, None, .55))
add('house_timber', lambda l: house(l, 8.8, 5.4, 2.6, 2.1, 11, (.62, .27, .2), 13, (.42, .44, .36), 7, 7, None, .5, (.25, .2, .17))); add('house_brick', lambda l: house(l, 8.4, 6.0, 2.7, 3.5, 10, (.52, .48, .45), 0, (.52, .42, .38), 10, 10, (.2, .34, .24), .3))
def cube(l):
    m = house(l, 6.2, 5.2, 3.0, 0, 3, (.64, .64, .64), 0, W, 4, 0, (.13, .30, .52), door=(.14, .3, .5)); m.box((-4.6, 1.2, -.6), (3.4, 2.4 + .2, 3.8), 3, (.64, .64, .64)); return m
add('house_cube', cube)
def barn(l):
    m = MK(); foot(m, -5, -3.2, 5, 3.2, 7); H = [] if l else [dict(u=5, v=0, w=2.6, h=2.7, kind='door', door_tint=(.3, .24, .2))]; m.wall((5, 3.2), (-5, 3.2), 3, 11, (.5, .47, .42), H); m.wall((-5, 3.2), (-5, -3.2), 3, 11, (.48, .45, .4)); m.wall((-5, -3.2), (5, -3.2), 3, 11); m.wall((5, -3.2), (5, 3.2), 3, 11, (.48, .45, .4)); m.gable(-5, -3.2, 5, 3.2, 3, 3.1, .5, 2, (.46, .44, .4), 11); return m
add('barn', barn)
def chapel(l, wl, wt, rl, rt, tower, base=4):
    m = MK(); foot(m, -3, -6, 3, 6, base); H = [] if l else [dict(u=3, v=0, w=1.5, h=2.8, kind='arch'), dict(u=3, v=3.7, w=.9, h=.9)]; S = [] if l else [dict(u=u, v=1.9, w=.7, h=1.7) for u in (2.5, 6, 9.5)]; m.wall((3, 6), (-3, 6), 4.6, wl, wt, H); m.wall((-3, 6), (-3, -6), 4.6, wl, wt, S); m.wall((-3, -6), (3, -6), 4.6, wl, wt); m.wall((3, -6), (3, 6), 4.6, wl, wt, S); m.gable(-3, -6, 3, 6, 4.6, 2.1, .3, rl, rt, wl, wt, axis='z')
    if tower == 'bell':
        for x in (-.75, .75): m.box((x, 7.5, 6), (.45, 2.2, .5), wl, wt)
        m.box((0, 8.75, 6), (2.0, .4, .55), wl, wt); m.poly(((-1.1, 8.95, 6), (1.1, 8.95, 6), (0, 9.8, 6)), wl, wt, (0, 0, 1)); m.poly(((-1.1, 8.95, 5.9), (1.1, 8.95, 5.9), (0, 9.8, 5.9)), wl, wt, (0, 0, -1)); l or m.lathe([(.32, 7.5), (.26, 7.8), (.14, 8.15)], 8, 27, W, (0, 0, 6)); m.box((0, 10.3, 5.95), (.08, 1, .08), 26); m.box((0, 10.45, 5.95), (.5, .08, .08), 26)
    else:
        m.box((0, 4.2 + F / 2, 7.4), (3.6, 8.4 - F, 3.6), wl, wt, 'xXzZY', 1, .6); b = 1.95; y = 8.4
        for q in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)): m.poly(((q[0] * b, y, 7.4 + q[1] * b), (q[2] * b, y, 7.4 + q[3] * b), (0, y + 7.5, 7.4)), rl if rl != 2 else 1, rt, (q[0] + q[2], .5, q[1] + q[3]))
        if not l:
            for x, z in ((0, 9.22), ): m.quad((x - .5, 6, z), (x + .5, 6, z), (x + .5, 7.6, z), (x - .5, 7.6, z), 25, (.12, .11, .1), (0, 0, 1)); m.quad((-.6, 0, z), (.6, 0, z), (.6, 2.4, z), (-.6, 2.4, z), 12, (.35, .27, .2), (0, 0, 1))
        m.box((0, y + 7.9, 7.4), (.09, 1.4, .09), 26); m.box((0, y + 8.1, 7.4), (.6, .09, .09), 26)
    return m
add('chapel_south', lambda l: chapel(l, 3, WH, 0, (.55, .5, .46), 'bell')); add('chapel_north', lambda l: chapel(l, 7, (.52, .5, .47), 1, W, 'spire', 7))
def greek(l):
    m = MK(); w = (.64, .64, .64); foot(m, -2.6, -4, 2.6, 4, 4); H = [] if l else [dict(u=2.6, v=0, w=1.2, h=2.3, kind='arch', door_tint=(.13, .3, .52))]; m.wall((2.6, 4), (-2.6, 4), 3.6, 3, w, H); m.wall((-2.6, 4), (-2.6, -4), 3.6, 3, w, [] if l else [dict(u=4, v=1.6, w=.5, h=1)]); m.wall((-2.6, -4), (2.6, -4), 3.6, 3, w); m.wall((2.6, -4), (2.6, 4), 3.6, 3, w, [] if l else [dict(u=4, v=1.6, w=.5, h=1)]); n = 6 if l else 10
    m.loft([[(math.cos(pi * i / n) * 2.75, 3.5 + math.sin(pi * i / n) * 1.5, z) for i in range(n + 1)] for z in (-4.1, 4.1)], 3, w, closed=False); [m.poly([(math.cos(pi * i / n) * 2.75, 3.5 + math.sin(pi * i / n) * 1.5, z) for i in range(n + 1)], 3, w, (0, 0, z)) for z in (-4.1, 4.1)]
    m.cyl((0, 4.6, -.8), 1.5, 1.5, 1.5, 8 if l else 14, 3, w); m.lathe([(1.66, 6.05), (1.6, 6.5), (1.3, 7.1), (.75, 7.55), (.08, 7.75)], 8 if l else 14, 25, (.10, .27, .55), (0, 0, -.8)); m.box((0, 8.2, -.8), (.08, 1, .08), 25, (.6, .6, .6)); m.box((0, 8.35, -.8), (.5, .08, .08), 25, (.6, .6, .6)); return m
add('chapel_greek', greek)
def stave(l):
    m = MK(); t = (.36, .27, .2); foot(m, -4, -5, 4, 5, 7); m.box((0, 1.3, 0), (8, 2.6, 10), 11, t, 'xXzZ', 1, .6); m.gable(-4, -5, 4, 5, 2.6, 2.2, .4, 13, (.36, .3, .25), 11, t, axis='z'); m.box((0, 5, 0), (4.6, 4, 7), 11, t, 'xXzZ'); m.gable(-2.3, -3.5, 2.3, 3.5, 6.6, 2.8, .35, 13, (.36, .3, .25), 11, t, axis='z'); m.box((0, 10, 0), (1.9, 2.4, 1.9), 11, t); b = 1.2
    for q in ((-1, -1, 1, -1), (1, -1, 1, 1), (1, 1, -1, 1), (-1, 1, -1, -1)): m.poly(((q[0] * b, 11.1, q[1] * b), (q[2] * b, 11.1, q[3] * b), (0, 15, 0)), 13, (.36, .3, .25), (q[0] + q[2], .5, q[1] + q[3]))
    m.quad((-.7, 0, 5.03), (.7, 0, 5.03), (.7, 2.2, 5.03), (-.7, 2.2, 5.03), 12, (.5, .4, .3), (0, 0, 1)); [m.quad((s * 2.33, 5.2, z - .3), (s * 2.33, 5.2, z + .3), (s * 2.33, 6.1, z + .3), (s * 2.33, 6.1, z - .3), 24, W, (s, 0, 0)) for s in (-1, 1) for z in (-2, 0, 2)]; return m
add('chapel_stave', stave)
def mosque(l):
    m = MK(); w = (.62, .6, .56); foot(m, -4.2, -4.2, 4.2, 4.2, 4); H = [] if l else [dict(u=4.2, v=0, w=1.7, h=2.9, kind='arch', door_tint=(.16, .34, .28)), dict(u=1.6, v=1.3, w=.8, h=1.5), dict(u=6.8, v=1.3, w=.8, h=1.5)]
    for i, q in enumerate((((4.2, 4.2), (-4.2, 4.2)), ((-4.2, 4.2), (-4.2, -4.2)), ((-4.2, -4.2), (4.2, -4.2)), ((4.2, -4.2), (4.2, 4.2)))): m.wall(*q, 4.6, 3, w, H if i == 0 else [])
    m.box((0, 4.8, 0), (8.8, .4, 8.8), 9); m.cyl((0, 4.9, 0), 3.5, 3.4, 1.0, 8 if l else 16, 3, w); m.lathe([(3.55, 5.85), (3.3, 7.0), (2.4, 8.2), (1.2, 8.9), (.06, 9.1)], 8 if l else 16, 25, (.34, .42, .42)); m.cyl((0, 9.1, 0), .05, .05, .9, 4, 27); x, z = 5.0, 3.6; m.cyl((x, F, z), .85, .7, 12.5 - F, 6 if l else 10, 9, W); m.cyl((x, 11.2, z), 1.15, 1.15, .7, 6 if l else 10, 9, W); m.cyl((x, 12.5, z), .55, .5, 1.7, 6 if l else 10, 9, W); m.cyl((x, 14.2, z), .72, .03, 2.4, 6 if l else 10, 25, (.3, .38, .38)); return m
add('mosque', mosque)
def tower(l):
    m = MK(); n = 9 if l else 18; m.lathe([(4.0, F), (3.7, 0), (3.0, 10), (3.3, 10.8), (3.45, 11), (3.45, 12.2)], n, 7, (.56, .5, .41)); m.cyl((0, 11.4, 0), 3.0, 3.0, .1, n, 7, (.4, .37, .33))
    for i in range(9): a = 2 * pi * i / 9; m.box((math.cos(a) * 3.2, 12.6, math.sin(a) * 3.2), (.75, .85, .75), 7, (.56, .5, .41))
    for y, a in ((4.4, pi / 2), (7.8, pi / 2 - .5), (7.8, pi / 2 + .6)): r = 3.7 - .7 * y / 10 + .02; c, s = math.cos(a), math.sin(a); m.quad((c * r - s * .3, y, s * r + c * .3), (c * r + s * .3, y, s * r - c * .3), (c * r + s * .3, y + 1.1, s * r - c * .3), (c * r - s * .3, y + 1.1, s * r + c * .3), 24, W, (c, 0, s))
    l or m.beam((0, 11, 0), (0, 17, 0), .12, .12, 12); m.quad((.05, 15.6, 0), (2.1, 15.4, .3), (2.1, 16.6, .3), (.05, 16.8, 0), 22, (.62, .18, .14), (0, 0, 1)); m.quad((.05, 15.6, -.01), (2.1, 15.4, .29), (2.1, 16.6, .29), (.05, 16.8, -.01), 22, (.62, .18, .14), (0, 0, -1)); return m
add('watchtower', tower)
def crown(m, x0, z0, x1, z1, y, t, layer=8, s=1.5):
    for a, b, ax in ((x0, x1, 0), (z0, z1, 1)):
        n = max(2, int((b - a) / s)); 
        for i in range(n):
            u = a + (i + .5) * (b - a) / n
            for e in ((z0, z1) if ax == 0 else (x0, x1)): m.box((u, y + .45, e) if ax == 0 else (e, y + .45, u), (.8, .9, .5) if ax == 0 else (.5, .9, .8), layer, t)
def castle(l):
    m = MK(); t = (.56, .53, .47); R = 13; h = 6.2
    for q in (((R, R), (-R, R)), ((-R, R), (-R, -R)), ((-R, -R), (R, -R)), ((R, -R), (R, R))): m.wall(*q, h - F * 2, 8, t, y=F * 2, low=.7)
    m.box((0, h, R - .5), (2 * R, .3, 1), 8, t); m.box((0, h, -R + .5), (2 * R, .3, 1), 8, t); m.box((R - .5, h, 0), (1, .3, 2 * R), 8, t); m.box((-R + .5, h, 0), (1, .3, 2 * R), 8, t); m.box((0, .1, 0), (2 * R, .2, 2 * R), 16, (.5, .48, .42), 'Y'); l or crown(m, -R, -R, R, R, h, t, 8, 2.2); n = 7 if l else 14
    for x, z in ((-R, -R), (R, -R), (R, R), (-R, R)): m.lathe([(3.4, F * 2), (3.0, 0), (2.9, 8.6), (3.3, 9.1), (3.3, 10.2)], n, 8, t, (x, 0, z)); m.cyl((x, 10.2, z), 3.5, .05, 3.4, n, 1 if x > 0 else 0, W)
    m.box((-3.2, 8, -3.5), (9, 16, 9), 8, (.6, .56, .5)); crown(m, -7.7, -8, 1.3, 1, 16, (.6, .56, .5), 8, 1.8 if l == 0 else 4)
    for u in (-5.5, -3.2, -.9):
        for y in (5, 9, 12.6): m.quad((u - .4, y, 1.03), (u + .4, y, 1.03), (u + .4, y + 1.5, 1.03), (u - .4, y + 1.5, 1.03), 24, W, (0, 0, 1))
    m.box((7, 2.4, -6), (8, 4.8, 11), 4, (.55, .5, .44)); m.gable(3, -11.5, 11, -.5, 4.8, 3, .4, 0, W, 4, (.55, .5, .44), axis='z'); m.box((0, 4.2, R), (6, 8.4 - F, 3.4), 8, t); crown(m, -3, R - 1.7, 3, R + 1.7, 8.4 - F / 2, t); m.quad((-1.4, 0, R + 1.73), (1.4, 0, R + 1.73), (1.4, 3.6, R + 1.73), (-1.4, 3.6, R + 1.73), 12, (.3, .23, .18), (0, 0, 1)); return m
add('castle', castle)
def millS(l): m = MK(); n = 9 if l else 18; w = (.62, .61, .58); m.lathe([(3.0, F), (2.9, 0), (2.6, 6.4), (2.75, 6.5)], n, 3, w); m.cyl((0, 6.5, 0), 2.95, .1, 2.4, n, 2, (.46, .42, .36)); m.beam((0, 7.3, -.5), (0, 7.3, 3.4), .3, .3, 12); m.quad((-.55, 0, 2.93), (.55, 0, 2.93), (.55, 2.1, 2.86), (-.55, 2.1, 2.86), 12, (.4, .3, .22), (0, 0, 1)); m.quad((-.3, 4, 2.76), (.3, 4, 2.76), (.3, 4.8, 2.73), (-.3, 4.8, 2.73), 24, W, (0, 0, 1)); return m
def millN(l):
    m = MK(); m.lathe([(3.4, F), (3.3, 0), (3.3, 1.8)], 8, 10, W); m.lathe([(3.2, 1.8), (2.0, 8.4)], 8, 14, (.42, .39, .35), smooth=False); m.lathe([(2.3, 8.3), (2.2, 9.2), (1.4, 10.4), (.1, 10.9)], 8, 2, (.44, .4, .34)); m.beam((0, 9.2, -1), (0, 9.2, 3.1), .32, .32, 12); m.quad((-.6, 0, 3.1), (.6, 0, 3.1), (.6, 2.1, 3.1), (-.6, 2.1, 3.1), 12, (.4, .3, .22), (0, 0, 1)); m.quad((-.35, 5, 2.55), (.35, 5, 2.55), (.35, 5.9, 2.4), (-.35, 5.9, 2.4), 24, W, (0, 0, 1)); m.beam((0, 8.6, -2), (0, .3, -6.4), .22, .22, 12); return m
add('mill_south', millS); add('mill_north', millN)
def sailsS(l):
    m = MK(); n = 8
    for i in range(n):
        a = 2 * pi * i / n; b = a + 2 * pi / n * .62; c, s = math.cos(a), math.sin(a); m.beam((0, 0, 0), (c * 5, s * 5, 0), .1, .1, 12)
        for z, o in ((.02, 1), (-.02, -1)): m.poly(((c * .9, s * .9, z), (c * 4.9, s * 4.9, z), (math.cos(b) * 3.7, math.sin(b) * 3.7, z + .35)), 22, (.66, .63, .56), (0, 0, o))
    return m
def sailsN(l):
    m = MK()
    for i in range(4):
        a = pi / 2 * i + pi / 4; c, s = math.cos(a), math.sin(a); T = lambda r, w, z=0: (c * r - s * w, s * r + c * w, z); m.beam((0, 0, 0), T(7.4, 0), .2, .2, 12)
        for z, o in ((.06, 1), (.02, -1)): m.quad(T(1.4, .1, z), T(7.3, .1, z), T(7.3, 1.75, z + .12), T(1.4, 1.75, z + .12), 22, (.6, .54, .44), (0, 0, o))
        if not l: [m.beam(T(r, 0, .1), T(r, 1.75, .2), .06, .06, 12) for r in (1.4, 2.9, 4.4, 5.9, 7.3)]
    return m
add('sails_south', sailsS); add('sails_north', sailsN)
def beacon(l):
    m = MK(); t = (.58, .56, .52); foot(m, -3.3, -3.3, 3.3, 3.3, 7, W, 1.2, .3); k = [(3.1, 1.2), (2.7, 7), (2.4, 12.6)]; sq = lambda r, y: [(-r, y, -r), (r, y, -r), (r, y, r), (-r, y, r)]; m.loft([sq(r, y) for r, y in k], 9, t, smooth=False); m.box((0, 12.8, 0), (6.0, .5, 6.0), 9, W)
    for x, z, sx, sz in ((0, 2.85, 5.9, .2), (0, -2.85, 5.9, .2), (2.85, 0, .2, 5.9), (-2.85, 0, .2, 5.9)): m.box((x, 13.5, z), (sx, .9, sz), 9, W)
    m.box((0, 14.1, 0), (1.5, 2.2, 1.5), 7, W); m.lathe([(.5, 15.2), (1.3, 16.2), (1.35, 16.5)], 8, 26); [m.beam((math.cos(a) * 1.2, 16.2, math.sin(a) * 1.2), (math.cos(a) * 1.35, 17.0, math.sin(a) * 1.35), .08, .08, 26) for a in (0, pi / 2, pi, 3 * pi / 2)]; m.lathe([(1.1, 16.4), (.7, 16.9), (.05, 17.2)], 7, 24, W)
    m.quad((-.6, 1.2, 3.12), (.6, 1.2, 3.12), (.6, 3.3, 3.05), (-.6, 3.3, 3.05), 12, (.4, .3, .22), (0, 0, 1)); [m.quad((-.3, y, 3.12 - .0575 * y + .08), (.3, y, 3.12 - .0575 * y + .08), (.3, y + .9, 3.07 - .0575 * y + .08), (-.3, y + .9, 3.07 - .0575 * y + .08), 24, W, (0, 0, 1)) for y in (5, 9)]; return m
add('beacon', beacon)
def monastery(l):
    m = MK(); t = (.57, .53, .46); c = chapel(l, 4, t, 0, W, 'spire'); m.add(c, move(-9, 0, 1)); B = lambda x0, z0, x1, z1, h, ax: (foot(m, x0, z0, x1, z1, 7), m.box(((x0 + x1) / 2, h / 2, (z0 + z1) / 2), (x1 - x0, h, z1 - z0), 4, t, 'xXzZ', 1, .6), m.gable(x0, z0, x1, z1, h, 1.9, .3, 0, W, 4, t, axis=ax)); B(-5, 3, 12, 8, 5.4, 'x'); B(8, -11, 13, 3, 5.0, 'z'); B(-9, -13, 8, -8, 5.0, 'x')
    for i in range(6):
        x = -3 + i * 2.5; m.quad((x - .4, 3.2, 8.03), (x + .4, 3.2, 8.03), (x + .4, 4.4, 8.03), (x - .4, 4.4, 8.03), 24, W, (0, 0, 1)); m.quad((x - .45, 0.2, 8.03), (x + .45, .2, 8.03), (x + .45, 2.2, 8.03), (x - .45, 2.2, 8.03), 25, (.16, .14, .12), (0, 0, 1))
    return m
add('monastery', monastery)
def boat(l):
    m = MK(); R = []
    for z, w, y0, y1 in ((-2.5, .35, .35, 1.0), (-1.6, .8, .12, .82), (0, 1.0, .05, .74), (1.6, .75, .12, .85), (2.7, .06, .45, 1.2)): R.append([(-w, y1, z), (-w * .72, y0 + .2, z), (0, y0, z), (w * .72, y0 + .2, z), (w, y1, z)])
    m.loft(R, 13, (.42, .5, .55), closed=False); m.loft([[(x * .93, y + .04, z * .97) for x, y, z in r] for r in R], 13, (.45, .38, .3), closed=False, inside=True); [m.box((0, .62, z), (1.6, .05, .28), 12) for z in (-1.3, 0, 1.2)]; return m
add('boat', boat)
def racks(l):
    m = MK()
    for i in range(4): m.beam((i * 2.4 - 3.6, -1, 0), (i * 2.4 - 3.6, 2.1, 0), .1, .1, 13)
    m.beam((-3.9, 2, 0), (3.9, 2, 0), .08, .08, 13); m.beam((-3.9, 1.2, 0), (3.9, 1.2, 0), .06, .06, 13)
    for z in (.05, -.05): m.quad((-3.5, .55, z * 5), (2.6, .5, z * 5), (2.7, 2, z), (-3.4, 2, z), 22, (.3, .29, .24), (0, 0, z), 1)
    return m
add('racks', racks)
def pan(l):
    m = MK(); d = (.42, .36, .28)
    for i in range(3):
        for j in range(2):
            x, z = -8 + i * 8, -5 + j * 10; m.quad((x - 3.6, .35, z - 4.5), (x + 3.6, .35, z - 4.5), (x + 3.6, .35, z + 4.5), (x - 3.6, .35, z + 4.5), 25, ((.42, .46, .46), (.55, .5, .47), (.6, .6, .6))[(i + j) % 3], (0, 1, 0)); (i + j) % 3 == 2 and m.cyl((x, .3, z), 1.5, .05, 1.2, 7, 25, (.9, .9, .9))
    for z in (-10, 0, 10): m.box((0, F / 2 + .3, z), (24.8, .6 - F, .8), 15, d)
    for x in (-12, -4, 4, 12): m.box((x, F / 2 + .3, 0), (.8, .6 - F, 20.8), 15, d)
    return m
add('saltpan', pan); add('hay', lambda l: (lambda m: (m.lathe([(1.7, -1), (1.8, .4), (1.95, 1.3), (1.3, 2.5), (.15, 3.5)], 6 if l else 10, 2, (.66, .56, .36)), m)[1])(MK())); add('wall', lambda l: (lambda m: (m.box((0, .2, 0), (12.2, 2.0, .55), 7, (.52, .5, .46), 'xXzZY', 1, .6), m)[1])(MK()))
print({n: m.tris() for n, m in parts.items()}); export_all(P[1], parts)
if len(P) > 2: preview(P[2], {n: m for n, m in parts.items() if not n.endswith('_lod1')}, size=(1800, 620))
