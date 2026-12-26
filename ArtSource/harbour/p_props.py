"""Market stalls and small things on the quay. Front = +z (customer side of a stall)."""
from hk import *
CL = lambda c: C(22, c)
FR = {'orange': (C(25, '#e08a2a'), .1), 'lemon': (C(25, '#dfc43c'), .1), 'apple': (C(25, '#a8342a'), .1), 'pear': (C(25, '#9aa83c'), .1), 'grape': (C(25, '#54304f'), .07), 'fig': (C(25, '#4a3a50'), .08), 'cabbage': (C(25, '#7fa050'), .2), 'onion': (C(25, '#b88a5a'), .1), 'carrot': (C(25, '#cf6f2c'), .08), 'olive': (C(25, '#5c6330'), .05), 'bread': (C(5, '#b47a3a'), .16), 'melon': (C(25, '#a3a04a'), .22)}
def awn(m, c1, c2=None, w=3.2, z0=-1.15, z1=1.45, y0=2.75, y1=2.2, val=.26, n=8):
    n = n if hi() else 4; t1, t2 = CL(c1), CL(c2 or c1); f = lambda u, v: (-w / 2 + w * u, y0 + (y1 - y0) * v - .1 * math.sin(math.pi * v) - .03 * math.sin(math.pi * u), z0 + (z1 - z0) * v); g = lambda i, k: t1 if i % 2 == 0 else t2
    patch(m, f, n, 3 if hi() else 1, 22, t1, (0, 1, .1), True, g)
    for i in range(n):
        a, b = f(i / n, 1), f((i + 1) / n, 1); c = ((a[0] + b[0]) / 2, a[1] - val, a[2] + .03); two(m, (a, b, (b[0], b[1] - val * .65, b[2] + .02), c, (a[0], a[1] - val * .65, a[2] + .02)), 22, g(i, 0), (0, .1, 1))
def frame(m, c1, c2=None, w=3.2, counter=True, cloth=None, y0=2.75, y1=2.2):
    T = C(12, '#7a6148'); [m.beam((s * (w / 2 - .08), 0, z), (s * (w / 2 - .08), y, z), .08, .08, 12, T) for s in (-1, 1) for z, y in ((-1.1, y0 - .02), (1.38, y1 - .02))]; [m.beam((-w / 2, y - .05, z), (w / 2, y - .05, z), .06, .06, 12, T) for z, y in ((-1.1, y0), (1.38, y1))]; awn(m, c1, c2, w, y0=y0, y1=y1)
    if counter:
        planks(m, -w / 2 + .1, -.1, w / 2 - .1, .95, .88, .06, 'x', .26, 13, C(13, '#947a58')); [m.beam((s * (w / 2 - .25), 0, z), (s * (w / 2 - .25), .82, z), .07, .07, 12, T) for s in (-1, 1) for z in (0, .85)]
        t = CL(c1 if cloth in (None, 'none') else cloth); two(m, ((-w / 2 + .12, .86, .97), (w / 2 - .12, .86, .97), (w / 2 - .12, .22, 1.0), (-w / 2 + .12, .22, 1.0)), 22, t, (0, 0, 1)) if cloth != 'none' else None
def tray(m, x, y, z, w, d, f, h=.12):
    T = C(13, '#a5865c'); m.box((x, y + h / 2, z), (w, h, d), 13, T, 'xXzZ'); heap(m, x, y + h * .6, z, w * .96, d * .96, h * .5, 25, tuple(c * .7 for c in f[0])); s = f[1]
    if hi():
        nx, nz = max(2, int(w / s / 1.15)), max(2, int(d / s / 1.15))
        while nx * nz > 12: s *= 1.12; nx, nz = max(2, int(w / s / 1.15)), max(2, int(d / s / 1.15))
        [m.lathe([(s * .42, -s * .3), (s * .5, 0), (s * .34, s * .34), (0, s * .46)], 5, 25, jt(f[0], .22), (x - w / 2 + w * (i + .5) / nx, y + h + s * .25 + ru(0, .03), z - d / 2 + d * (k + .5) / nz)) for i in range(nx) for k in range(nz)]
def goods(m, id):
    n = id.split('_')[1]; Y = .88
    if n == 'fish':
        frame(m, '#8fa3ab', '#d6ccb4', cloth='none')
        for i in range(3):
            x = -1.0 + i; m.box((x, Y + .05, .42), (.86, .1, .8), 13, C(13, '#8f7f6a'), 'xXzZY'); [fish(m, x - .3 + .15 * k, Y + .13, .42 + ru(-.05, .05), ru(.5, .66), ru(-8, 8) + (180 if k % 2 else 0), C(25, ('#9fb0b8', '#b98f86', '#7f929c')[i])) for k in range(5 if hi() else 2)]
        [fish(m, -1.1 + i * .36, 2.0, 1.3, .5, 0, C(25, '#a59a86'), True) for i in range(5 if hi() else 3)]; m.beam((-1.4, 2.26 - .02, 1.3), (1.0, 2.24, 1.3), .03, .03, 28); basket(m, -1.25, 0, 1.55, .3, .34, C(25, '#8fa0a8')); barrel(m, 1.2, 0, -.6, open=C(25, '#8a8f90'))
    elif n == 'cloth':
        frame(m, '#6f2d3a', '#c9a84f'); cs = ['#8a2f34', '#2f4f7a', '#c79a3a', '#3f6b4a', '#d8ccb0', '#5b3a63', '#b5653a']
        for i in range(12 if hi() else 5): m.cyl((-1.35 + (i % 6) * .53, Y + .1 + .19 * (i // 6), .1), .1, .1, .75, 7, 22, CL(cs[i % 7]), True, (0, 0, 1))
        for i in range(4): c = CL(cs[(i * 2 + 1) % 7]); x = -1.15 + i * .77; patch(m, lambda u, v: (x - .28 + .56 * u, 2.62 - 1.5 * v, -1.02 + .05 * math.sin(u * 9)), 3 if hi() else 1, 1, 22, c, (0, 0, 1))
        bale(m, 1.15, 0, 1.75, .8, .5, .5, 14, CL('#b8a882'))
    elif n == 'spices':
        frame(m, '#b0622a', '#6d2a2a'); cs = ['#c8641e', '#8f2b1c', '#d9a92c', '#5f3a1f', '#74632a', '#e2cf9a', '#3b2a22', '#a3402a']
        for i in range(8 if hi() else 4): x, z = -1.2 + (i % 4) * .78, .15 + .48 * (i // 4); sack2(m, x, Y - .02, z, .2, .22, C(25, cs[i]))
        [jar(m, -1.2 + i * .5, Y, .78, .09, .24) for i in range(3)]; [sack2(m, -1.1 + i * .62, 0, 1.55, .28, .5, C(25, cs[7 - i])) for i in range(3)]; scale_small(m, 1.25, Y, .6)
    elif n == 'fruit':
        frame(m, '#4f7a4a', '#ddd2b8', cloth='#cdbb92'); ks = ['orange', 'lemon', 'apple', 'pear', 'grape', 'fig']; [tray(m, -1.02 + (i % 3) * 1.0, Y + .02 + (0 if i > 2 else .12), .62 if i > 2 else .13, .9, .44, FR[ks[i]]) for i in range(6)]; [basket(m, -1.2 + .75 * i, 0, 1.6, .3, .32, FR[('melon', 'orange', 'apple')[i]]) for i in range(3)]
    elif n == 'bread':
        frame(m, '#c79a55', '#e4d8bd', cloth='#e0d3b4'); t = FR['bread'][0]
        for i in range(12 if hi() else 5): m.lathe([(.13, 0), (.17, .05), (.1, .12), (.01, .14)], 7 if hi() else 5, 5, jt(t, .2), (-1.25 + (i % 6) * .5, Y + (.0), .12 + .32 * (i // 6)))
        for i in range(7 if hi() else 3): m.lathe([(.02, -.3), (.07, -.15), (.075, .1), (.02, .3)], 6, 5, jt(t, .2)) if False else sack(m, -1.2 + i * .4, Y, .78, 80 + ru(-10, 10), .45, .13, .15, jt(t, .2))
        basket(m, -1.2, 0, 1.55, .32, .5, t); basket(m, -.45, 0, 1.6, .28, .4, t); sack(m, 1.2, 0, -.6, stand=True)
    elif n == 'pottery':
        frame(m, '#9b5d3f', '#d8c9a8', cloth='none'); [jar(m, -1.25 + (i % 6) * .5, Y, .15 + .5 * (i // 6), ru(.13, .19), ru(.25, .5), [None, C(5, '#4f7f86'), C(5, '#d8cfb8'), None][i % 4]) for i in range(12 if hi() else 6)]; [jar(m, -1.3 + i * .62, 0, 1.6 + .1 * (i % 2), .26, .62) for i in range(4)]; amphora(m, 1.2, 0, 1.6)
        for i in range(4): m.lathe([(.17, 0), (.05, .02)], 8, 5, C(5, '#d8cfb8'), (0, 0, 0)) if False else None
    elif n == 'wine':
        frame(m, '#5d2433', '#cbb78a', cloth='none'); [barrel(m, -1.0 + i, Y - .02, .4, .3, .7, 0) for i in range(3)]; [(m.box((-1.0 + i, Y + .03, z), (.5, .1, .1), 12)) for i in range(3) for z in (.2, .62)]; barrel(m, -1.1, 0, 1.7); barrel(m, 1.2, 0, 1.6, open=C(25, '#4a1f2a')); [jar(m, .35 + i * .16, Y, .85, .06, .2, C(5, '#6f8f8a')) for i in range(4 if hi() else 2)]
    elif n == 'cheese':
        frame(m, '#d2b04e', '#efe6cc', cloth='#e8dcbc')
        for i in range(10 if hi() else 5): r = ru(.16, .24); m.lathe([(r * .92, 0), (r, .06), (r * .92, .13), (.01, .135)], 9 if hi() else 6, 25, jt(C(25, ('#d6a63c', '#e0c987', '#a8402c')[i % 3])), (-1.2 + (i % 5) * .58, Y + .13 * (i % 3 == 0 and 0), .2 + .45 * (i // 5)))
        [m.lathe([(.22, 0), (.24, .07), (.22, .15), (.01, .15)], 9, 25, C(25, '#d6a63c'), (1.1, Y + .13 + .14 * k, .2)) for k in range(2)]; basket(m, -1.2, 0, 1.6, .33, .36, C(25, '#e6d9b8')); barrel(m, 1.2, 0, 1.6, .28, .7)
    elif n == 'greens':
        frame(m, '#7a8f4a', '#d6c9a5', cloth='none'); ks = ['cabbage', 'carrot', 'onion', 'olive', 'pear', 'cabbage']; [tray(m, -1.02 + (i % 3) * 1.0, Y + .02 + (0 if i > 2 else .12), .62 if i > 2 else .13, .9, .44, FR[ks[i]]) for i in range(6)]; [basket(m, -1.2 + .8 * i, 0, 1.6, .32, .36, FR[('cabbage', 'onion')[i]]) for i in range(2)]; sack(m, 1.1, 0, 1.6, 30)
    elif n == 'leather':
        frame(m, '#7d5a3a', '#bfa57a', cloth='#8a6a4a')
        for i in range(5 if hi() else 3): c = jt(C(29, ('#8a5a34', '#5b3a22', '#a5774a')[i % 3])); x = -1.2 + i * .6; two(m, ((x - .22, 2.6, -1.0), (x + .22, 2.6, -1.0), (x + .27, 1.7, -.98), (x + .1, 1.35, -.98), (x - .12, 1.4, -.98), (x - .26, 1.75, -.98)), 29, c, (0, 0, 1))
        [m.box((-1.1 + i * .55, Y + .09, .4), (.34, .18, .28), 29, jt(C(29, '#7d5030'), .25)) for i in range(5)]; [m.lathe([(q, 0), (q + .02, .03), (q, .06)], 8, 29, C(29, '#5b3a22'), (-1 + i * .5, Y, .78)) for i, q in enumerate((.1, .12, .1, .13))]; bale(m, -1.1, 0, 1.65, .8, .4, .5, 5, C(29, '#9a7350'), 29)
    elif n == 'iron':
        frame(m, '#56606a', '#a89a80', cloth='none')
        for i in range(6 if hi() else 3): x = -1.25 + i * .48; m.beam((x, Y + .03, .1), (x + .08, Y + .03, .6), .035, .035, 12); m.box((x, Y + .05, .08), (.2, .05, .07), 26)
        [m.lathe([(.14, 0), (.17, .1), (.16, .2), (.12, .21), (.1, .05)], 8, 26, W, (-1.1 + i * .5, Y, .78)) for i in range(3)]; [m.beam((-1.2 + i * .45, 2.05, 1.32), (-1.2 + i * .45, 1.55, 1.32), .03, .1, 26) for i in range(5)]; m.beam((-1.4, 2.12, 1.32), (1, 2.12, 1.32), .03, .03, 12); chain(m, [(.9, 2.1, 1.32), (1.0, 1.6, 1.32), (1.2, 1.5, 1.32), (1.35, 2.05, 1.32)], .05); m.lathe([(.2, 0), (.27, .2), (.25, .4), (.2, .42), (.18, .1)], 9, 26, W, (-1.1, 0, 1.6)); crate(m, 1.1, 0, 1.65, .7, .4, .5)
    elif n == 'baskets':
        frame(m, '#b59a62', '#e0d3b0', cloth='none'); [basket(m, -1.25 + (i % 6) * .5, Y, .2 + .48 * (i // 6), ru(.16, .23), ru(.2, .34)) for i in range(11 if hi() else 5)]; [basket(m, -1.2 + i * .68, 0, 1.6, .32, ru(.35, .6)) for i in range(4)]; [basket(m, -1.1 + i * .7, 1.7, 1.33, .16, .2) for i in range(4)]
    elif n == 'maps':
        frame(m, '#2f4a63', '#cbb98c', cloth='#5a2f34')
        for i in range(5 if hi() else 3): m.box((-1.05 + i * .5, Y + .012 + .004 * i, .5 + .05 * (i % 2)), (.46, .012, .36), 3, jt(C(3, '#d8c79c'))); (hi()) and m.cyl((-1.2 + i * .5, Y + .04, .12), .035, .035, .4, 6, 3, C(3, '#d8c79c'), True, (1, 0, .15))
        ball(m, 1.15, Y + .28, .3, .17, 25, C(25, '#4a6f7a'), 10); m.lathe([(.1, 0), (.03, .05), (.03, .12)], 7, 27, W, (1.15, Y, .3)); m.lathe([(.19, -.01), (.2, 0), (.19, .01)], 12, 27, W, (1.15, Y + .28, .3)); [two(m, ((x - .3, 2.6, -1.0), (x + .3, 2.6, -1.0), (x + .3, 1.75, -1.0), (x - .3, 1.75, -1.0)), 3, C(3, '#d8c79c'), (0, 0, 1)) for x in (-1, -.2, .6)]; m.box((-1, 0 + .25, 1.6), (.6, .5, .4), 12, C(12, '#6b4a30'))
piece(*['stall_' + n for n in 'fish cloth spices fruit bread pottery wine cheese greens leather iron baskets maps'.split()])(goods)
def sack2(m, x, y, z, r, h, f): t = jt(CL('#b59c70')); m.lathe([(r * .85, 0), (r, h * .35), (r * .95, h * .85), (r * 1.08, h), (r * 1.0, h * 1.04), (r * .84, h * .92)], 8 if hi() else 6, 22, t, (x, y, z)); heap(m, x, y + h * .9, z, r * 1.76, r * 1.76, r * .5, 25, f)
def scale_small(m, x, y, z): m.cyl((x, y, z), .015, .015, .45, 5, 27); m.beam((x - .2, y + .44, z), (x + .2, y + .44, z), .015, .02, 27); [m.lathe([(.02, 0), (.09, .03), (.085, .03)], 8, 27, W, (x + s * .19, y + .12, z)) for s in (-1, 1)]; [m.beam((x + s * .19, y + .14, z), (x + s * .19, y + .44, z), .008, .008, 28) for s in (-1, 1)]
@piece('prop_barrel')
def _(m): barrel(m, h=1.0, r=.37, n=12)
@piece('prop_barrels_3')
def _(m): barrel(m, -.4, 0, -.35); barrel(m, .42, 0, -.3); barrel(m, .05, 0, .42, .3, .8)
@piece('prop_barrels_stack')
def _(m): [barrel(m, -1.02 + i * .7, 0, 0, .34, .95, 0) for i in range(4)] if hi() else [barrel(m, -1.02 + i * .7, 0, 0, .34, .95, 0) for i in range(4)]; [barrel(m, -.68 + i * .7, .59, 0, .34, .95, 0) for i in range(3)]; [barrel(m, -.33 + i * .7, 1.18, 0, .34, .95, 0) for i in range(2)]; [m.poly(((s * 1.36, 0, .2), (s * 1.62, 0, .2), (s * 1.36, .2, .2)), 12, WOOD, (0, 0, 1)) or m.poly(((s * 1.36, 0, -.2), (s * 1.62, 0, -.2), (s * 1.36, .2, -.2)), 12, WOOD, (0, 0, -1)) or m.quad((s * 1.62, 0, .2), (s * 1.36, .2, .2), (s * 1.36, .2, -.2), (s * 1.62, 0, -.2), 12, WOOD, (s, 1, 0)) for s in (-1, 1)]
@piece('prop_barrel_lying')
def _(m): barrel(m, 0, .06, 0, .33, .95, 90); [m.box((x, .05, 0), (.12, .1, .7), 12, WOOD) for x in (-.25, .25)]; [m.box((x, .13, s * .29), (.12, .1, .1), 12, WOOD) for x in (-.25, .25) for s in (-1, 1)]
@piece('prop_barrel_water')
def _(m): barrel(m, r=.4, h=.95, open=C(25, '#4f7480'), n=12); m.beam((.3, .97, -.1), (-.1, .97, .38), .05, .02, 12)
@piece('prop_crate')
def _(m): crate(m, w=.95, h=.78, d=.8)
@piece('prop_crates')
def _(m): crate(m, -.5, 0, 0, yaw=4); crate(m, .55, 0, -.1, .95, .75, .8, -8); crate(m, -.1, .72, -.05, .85, .6, .65, 14); crate(m, .3, 0, .72, .6, .45, .5, 25)
@piece('prop_crates_tall')
def _(m): crate(m, -.62, 0, -.3, 1.1, .85, .9, 3); crate(m, .6, 0, -.35, 1.05, .8, .85, -5); crate(m, -.55, 0, .62, .85, .65, .7, 10); crate(m, -.5, .86, -.3, 1, .75, .8, -6); crate(m, .55, .81, -.35, .9, .7, .7, 12); crate(m, -.1, 1.62, -.3, .9, .65, .7, 20); barrel(m, .6, 0, .65); 
@piece('prop_chest')
def _(m):
    t = C(12, '#6b4a30'); m.box((0, .22, 0), (.95, .44, .55), 12, t); m.loft([[(x, .44 + .2 * math.sin(math.pi * i / 6), -.275 * math.cos(math.pi * i / 6)) for i in range(7)] for x in (-.475, .475)], 12, t, caps=True); [m.loft([[(x + q, .43 + .215 * math.sin(math.pi * i / 6), -.29 * math.cos(math.pi * i / 6)) for i in range(7)] for q in (-.03, .03)], 26, caps=True) for x in (-.33, .33)]; [m.box((x, .22, 0), (.06, .44, .58), 26) for x in (-.33, .33)]; m.box((0, .4, .285), (.12, .16, .04), 27)
@piece('prop_sacks')
def _(m): sack(m, -.42, 0, 0, 10); sack(m, .4, 0, .1, -15); sack(m, 0, .22, .02, 5); sack(m, 0, 0, -.45, 80); sack(m, .65, 0, -.4, stand=True)
@piece('prop_sacks_big')
def _(m):
    for y, n, k in ((0, 4, 3), (.25, 3, 3), (.5, 3, 2), (.75, 2, 2), (1.0, 2, 1)): [sack(m, (i - (n - 1) / 2) * .72 + ru(-.04, .04), y, (j - (k - 1) / 2) * .5, ru(-7, 7), .78, .3, .52) for i in range(n) for j in range(k) if hi() or i in (0, n - 1) or j == k - 1]
@piece('prop_sacks_open')
def _(m): [sack2(m, x, 0, z, .29, .55, C(25, c)) for x, z, c in ((-.45, -.2, '#d8c48a'), (.25, -.25, '#8a5a34'), (-.1, .32, '#e6dfcc'))]; sack(m, .62, 0, .3, 60, tint=None); m.beam((-.42, .58, -.2), (-.25, .9, -.1), .04, .04, 12)
@piece('prop_bales')
def _(m): bale(m, -.55, 0, -.3, yaw=3); bale(m, .55, 0, -.32, yaw=-4); bale(m, -.5, 0, .42, yaw=-3); bale(m, .5, 0, .4, yaw=6); bale(m, 0, .66, -.05, 1.1, .65, .7, 12)
@piece('prop_bales_cloth')
def _(m): cs = ('#8a2f34', '#2f4f7a', '#c79a3a', '#4f7a55'); bale(m, -.55, 0, 0, .95, .5, .6, 4, CL('#cbbd98')); bale(m, .5, 0, -.1, .95, .5, .6, -6, CL('#b8a882')); [m.cyl((-.9 + i * .3, .6 + (.0), -.4), .12, .12, .85, 8, 22, CL(cs[i % 4]), True, (0, 0, 1)) for i in range(5)]; [m.cyl((-.75 + i * .3, .81, -.4), .12, .12, .85, 8, 22, CL(cs[(i + 2) % 4]), True, (0, 0, 1)) for i in range(4 if hi() else 0)]; two(m, ((.3, .52, .2), (.8, .52, .15), (.86, .1, .42), (.3, .05, .5)), 22, CL('#8a2f34'), (0, 1, 1))
@piece('prop_amphorae')
def _(m): [amphora(m, x, 0, z, ru(.85, 1.05), le, yw) for x, z, le, yw in ((-.6, -.3, 5, 0), (-.2, -.35, 4, 90), (.2, -.3, 6, 200), (.6, -.32, 5, 10), (-.4, .12, 8, 180), (.05, .1, 5, 40), (.45, .14, 7, 170))]; amphora(m, -.1, .17, .52, .9, 88, 75)
@piece('prop_amphora')
def _(m): amphora(m, 0, .04, 0, .95); m.lathe([(.2, 0), (.22, .05), (.14, .1)], 9, 26)
@piece('prop_jars')
def _(m): [jar(m, x, 0, z, r, h, t) for x, z, r, h, t in ((-.45, -.15, .27, .85, None), (.1, -.25, .25, .7, C(5, '#4f7f86')), (.5, .1, .2, .5, None), (-.1, .25, .19, .42, C(5, '#d8cfb8')), (.3, .35, .13, .3, None))]
@piece('prop_baskets')
def _(m): basket(m, -.4, 0, -.2, .32, .4, FR['apple']); basket(m, .35, 0, -.15, .3, .36); basket(m, 0, 0, .35, .27, .3, FR['onion']); basket(m, .37, .2, -.13, .28, .34); basket(m, .6, 0, .4, .2, .25)
@piece('prop_cargo_mix')
def _(m): crate(m, -1.2, 0, -.6, 1.1, .85, .9, 5); crate(m, -1.15, .86, -.62, .9, .7, .75, -10); barrel(m, 0, 0, -.8); barrel(m, .75, 0, -.75); barrel(m, .4, 0, -.1); sack(m, -1.2, 0, .5, 10); sack(m, -1.05, .24, .5, -14); sack(m, -.5, 0, .75, 70); bale(m, 1.4, 0, .4, yaw=80); coil(m, .5, 0, .85, .36, 3); sack(m, -1.2, 1.56, -.6, 20)
@piece('prop_cargo_mix_b')
def _(m): bale(m, -.95, 0, -.5, yaw=5); bale(m, -.95, .66, -.5, .95, .6, .6, -8); barrel(m, .1, 0, -.6, lie=0); barrel(m, .8, 0, -.6, lie=0); barrel(m, .45, .57, -.6, lie=0); crate(m, -.6, 0, .55, yaw=20); [amphora(m, .6 + i * .33, 0, .5 + .1 * (i % 2), .85, 6, i * 70) for i in range(3)]; basket(m, .15, 0, .65, .27, .3, FR['lemon']); crate(m, .15, 1.2, -.6, .7, .5, .5, 10) if False else None
@piece('prop_cargo_tarp')
def _(m):
    t = CL('#8f8468'); f = lambda u, v: ((u - .5) * 3.2 * (1 - .12 * math.sin(math.pi * v)), 1.6 * (min(1, 3.2 * u, 3.2 * (1 - u)) * min(1, 3.0 * v, 3.0 * (1 - v))) ** .55 * (.88 + .12 * math.sin(u * 7 + v * 5)) + .02, (v - .5) * 2.2)
    n = 8 if hi() else 4; G = [[V(f(i / n, k / n)) for i in range(n + 1)] for k in range(n + 1)]
    for k in range(n):
        for i in range(n): m.quad(G[k][i], G[k][i + 1], G[k + 1][i + 1], G[k + 1][i], 22, t, (0, 1, 0), 1, None, True)
    [m.tube([f(u, v) if True else 0 for v in [j / 10 for j in range(11)]], .025, 4, 28, ROPE) for u in (.33, .67)]; m.tube([Vec(f(j / 10, .5)) + Vec((0, .02, 0)) for j in range(11)], .025, 4, 28, ROPE); [rock(m, s * 1.55, .1, .8, .16, .7, 19) for s in (-1, 1)]
@piece('prop_fishrack')
def _(m):
    T = C(12, '#7d6a55')
    for x in (-1.8, 0, 1.8): [m.beam((x, 0, s * .6), (x, 2.25, -s * .08), .07, .07, 12, T) for s in (-1, 1)]
    for y, z in ((2.1, 0), (1.55, .22), (1.55, -.22)): m.beam((-1.95, y, z), (1.95, y, z), .05, .05, 12, T)
    [fish(m, -1.65 + i * 3.3 / 8, 2.08 - .27, 0, .5, ru(-15, 15), C(25, '#b0a083'), True) for i in range(9 if hi() else 5)]; [fish(m, -1.6 + i * 3.2 / 6, 1.53 - .27, s * .22, .48, ru(-15, 15), C(25, '#a39377'), True) for i in range(7 if hi() else 3) for s in (-1, 1)]
def netcloth(m, f, nu, nv, t): 
    """Net: criss-cross cords and thin veil strips."""
    for i in range(nu + 1): m.tube([f(i / nu, k / nv) for k in range(nv + 1)], .009, 3, 28, t)
    for k in range(nv + 1): m.tube([f(i / nu, k / nv) for i in range(nu + 1)], .009, 3, 28, t)
@piece('prop_nets')
def _(m):
    T = C(12, '#7d6a55'); t = C(28, '#6b5136'); [m.beam((x, 0, 0), (x, 2.35, 0), .09, .09, 12, T) for x in (-2.15, 0, 2.15)]; [m.beam((x, .9, 0), (x, 0, .4 * s), .06, .06, 12, T) for x in (-2.15, 2.15) for s in (-1, 1)]; m.beam((-2.25, 2.3, 0), (2.25, 2.3, 0), .07, .07, 12, T)
    for a in (-1, 1): netcloth(m, lambda u, v: (a * (.12 + 1.95 * u), 2.28 - .16 * math.sin(math.pi * u) - v * (1.55 + .2 * math.sin(u * 5)), .1 * math.sin(u * 6 + v * 2) + .1 * v), 9 if hi() else 3, 5 if hi() else 2, t)
    [m.lathe([(.01, -.06), (.06, 0), (.01, .06)], 5, 23, C(23, '#b5915c'), (x, 2.26, .06)) for x in (-1.7, -1.2, -.7, .5, 1, 1.5)]
@piece('prop_net_heap')
def _(m):
    t = C(28, '#6b5136'); heap(m, 0, 0, 0, 1.7, 1.2, .38, 28, t, 10); [m.tube([(r * .85 * math.cos(a) * 1.0, .4 * (1 - (r) ** 2) + .03, r * .62 * math.sin(a)) for r, a in [(.2 + .75 * abs(math.sin(k * 1.7 + j * .5)), k + j * .7) for j in range(9)]], .02, 4, 28, jt(t, .4)) for k in range(6 if hi() else 2)]; [m.lathe([(.01, -.06), (.07, 0), (.01, .06)], 6, 23, C(23, '#c09a5e'), (.75 * math.cos(a), .1 + .12 * (a % 1), .55 * math.sin(a))) for a in (0, .8, 1.7, 2.8, 4, 5.2)]
@piece('prop_fish_baskets')
def _(m):
    for x, z in ((-.42, 0), (.38, -.1)): basket(m, x, 0, z, .36, .36); heap(m, x, .28, z, .62, .62, .1, 25, C(25, '#8fa0a8')); [fish(m, x + ru(-.12, .12), .39, z + ru(-.1, .1), .42, i * 63, C(25, '#a9bac2')) for i in range(5 if hi() else 2)]
@piece('prop_crab_pots')
def _(m):
    for x, y, z, yw in ((-.45, 0, 0, 0), (.42, 0, -.1, 10), (0, .42, 0, 40)):
        with m.at(move(x, y, z) @ rotY(yw)): m.loft([[(.34 * math.cos(math.pi * i / 6), .02 + .38 * math.sin(math.pi * i / 6), s * .38) for i in range(7)] for s in (-1, 1)], 28, C(28, '#8d7146'), caps=True); [m.tube([(.36 * math.cos(math.pi * i / 6), .02 + .4 * math.sin(math.pi * i / 6), z2) for i in range(7)], .018, 4, 12) for z2 in (-.36, 0, .36)]
    coil(m, .2, 0, .5, .22, 2, .03)
@piece('prop_oars')
def _(m): T = C(12, '#7d6a55'); [m.beam((s * .9, 0, -.2), (s * .9, 1.5, .05), .08, .08, 12, T) for s in (-1, 1)]; m.beam((-1.1, 1.4, .05), (1.1, 1.4, .05), .07, .07, 12, T); [oar(m, (-.85 + i * .34, 0, .3 + .03 * (i % 2)), (-.95 + i * .36, 1.9 + .1 * (i % 3), -.02), .14) for i in range(6)]
@piece('prop_coil')
def _(m): coil(m, 0, 0, 0, .38, 4, .045); m.tube([(.38, .03, 0), (.42, .03, .25), (.25, .03, .42)], .04, 5, 28, ROPE)
@piece('prop_coils')
def _(m): coil(m, -.45, 0, 0, .42, 5, .05); coil(m, .5, 0, .15, .34, 3, .045, C(28, '#7a6a50')); coil(m, .1, 0, -.42, .26, 3, .035); coil(m, .48, .25, .13, .28, 2, .04)
@piece('prop_chain')
def _(m): P = [(-.9, .06, .3), (-.4, .06, .45), (.2, .06, .3), (.4, .06, -.1), (0, .06, -.35), (-.5, .06, -.2), (-.45, .1, .15), (.1, .16, .15), (.6, .06, .35), (.95, .06, -.1)]; chain(m, P, .085)
def anchor(m, h=2.6):
    I = C(26, '#4b423c'); m.beam((0, .12, 0), (0, h, 0), .12, .1, 26, I); R = h * .3; m.tube([(R * math.sin(a) * 1.15, .1 + R * .8 * (1 - math.cos(a)), 0) for a in [-1.15 + 2.3 * i / 8 for i in range(9)]], .065, 6, 26, I, caps=True)
    for s in (-1, 1): x = s * R * 1.15 * math.sin(1.0); y = .1 + R * .8 * (1 - math.cos(1.0)); m.loft([[(x + s * .02, y - .14, -.17), (x + s * .02, y - .14, .17), (x - s * .05, y - .12, .17), (x - s * .05, y - .12, -.17)], [(x + s * .16, y + .3, -.015), (x + s * .16, y + .3, .015), (x + s * .12, y + .3, .015), (x + s * .12, y + .3, -.015)]], 26, I, caps=True, smooth=False)
    m.beam((0, h - .3, -.95 * h / 2.6), (0, h - .3, .95 * h / 2.6), .2, .2, 12, C(12, '#6b523a')); m.tube([(.0 + .16 * math.sin(a), h + .14 + .16 * math.cos(a), 0) for a in [i * math.pi / 5 for i in range(11)]], .03, 5, 26, I)
@piece('prop_anchor')
def _(m):
    with m.at(move(0, .02, -.25) @ Matrix.Rotation(math.radians(0), 4, 'X')): anchor(m, 2.6)
    m.box((0, .15, -.25), (1.1, .3, .5), 9, C(9, '#a59d8c')); chain(m, [(0, 2.7, -.2), (.25, 1.6, .05), (.35, .2, .3), (.8, .06, .35), (1.1, .06, .1)], .07)
@piece('prop_anchor_flat')
def _(m):
    with m.at(move(-1.5, .1, 0) @ Matrix.Rotation(math.radians(-90), 4, 'Z') @ Matrix.Rotation(math.radians(8), 4, 'Y')): anchor(m, 2.9)
    m.box((-1.0, .04, 0), (.2, .1, 1.6), 12, WOOD); m.box((.9, .03, 0), (.2, .1, .9), 12, WOOD)
def gun(m, L=2.2, r=.2, lay=27, tint=None): m.lathe([(.02, -r * 1.6), (r * .42, -r * 1.3), (r * .25, -r * .9), (r * .9, -r * .4), (r * 1.05, 0), (r * 1.05, .12), (r * .92, .14), (r * .8, L * .55), (r * .84, L * .57), (r * .68, L * .92), (r * .9, L * .97), (r * .8, L), (r * .45, L), (r * .42, L - .2)], sg(12), lay, tint or C(27, '#8a7440')); m.cyl((-r * 1.7, L * .43, 0), r * .3, r * .3, r * 3.4, 7, lay, tint or C(27, '#8a7440'), True, (1, 0, 0))
@piece('prop_cannon')
def _(m):
    T = C(12, '#6b4a30')
    with m.at(move(0, .78, -.75) @ Matrix.Rotation(math.radians(86), 4, 'X')): gun(m, 2.1, .19)
    for s in (-1, 1): m.poly(((s * .3, .25, -1.05), (s * .3, .25, .55), (s * .3, .72, .45), (s * .3, .72, -.1), (s * .3, .5, -.35), (s * .3, .45, -1.05)), 12, T, (s, 0, 0)); m.poly(((s * .2, .25, -1.05), (s * .2, .25, .55), (s * .2, .72, .45), (s * .2, .72, -.1), (s * .2, .5, -.35), (s * .2, .45, -1.05)), 12, T, (-s, 0, 0)); [m.quad((s * .2, a[0], a[1]), (s * .3, a[0], a[1]), (s * .3, b[0], b[1]), (s * .2, b[0], b[1]), 12, T, o) for a, b, o in (((.72, .45), (.72, -.1), (0, 1, 0)), ((.5, -.35), (.45, -1.05), (0, 1, 0)), ((.72, -.1), (.5, -.35), (0, 1, -1)), ((.45, -1.05), (.25, -1.05), (0, 0, -1)), ((.25, .55), (.72, .45), (0, 0, 1)))]; [m.cyl((s * .32 - (.1 if s < 0 else 0), .2, z), .2, .2, .1, 10, 12, T, True, (1, 0, 0)) for z in (.3, -.75)]
    [m.box((0, .24, z), (.7, .12, .14), 12, T) for z in (.3, -.75)]; m.box((0, .5, -.75), (.4, .1, .4), 12, T)
@piece('prop_cannon_barrels')
def _(m):
    [m.box((x, .06, 0), (.16, .12, 1.4), 12, WOOD) for x in (-.7, .7)]
    for i, (z, y) in enumerate(((-.45, .33), (0, .33), (.45, .33), (-.22, .7), (.23, .7)) if hi() else ((-.45, .33), (0, .33), (.45, .33), (0, .7))):
        with m.at(move(-1.05 if i % 2 else 1.05, y, z) @ Matrix.Rotation(math.radians(-90 if i % 2 else 90), 4, 'Z')): gun(m, 2.0, .18, 26, W)
@piece('prop_cannonballs')
def _(m): r = .1; [m.lathe([(0, -r), (r * .87, -r * .5), (r * .87, r * .5), (0, r)], 6, 26, W, ((i - (3 - L) / 2) * 2 * r, r + L * r * 1.5, (k - (3 - L) / 2) * 2 * r)) for L in range(4) for i in range(4 - L) for k in range(4 - L) if hi() or i in (0, 3 - L)]; [m.box((0, .04, s * .43), (.95, .08, .06), 12) for s in (-1, 1)]; [m.box((s * .43, .04, 0), (.06, .08, .8), 12) for s in (-1, 1)]
@piece('prop_timber')
def _(m):
    [m.box((x, .07, 0), (.18, .14, 1.6), 12, WOOD) for x in (-2, 0, 2)]
    for L in range(3): [m.box((ru(-.15, .15), .14 + .14 + L * .28, -.62 + i * .31), (ru(5.6, 6.2), .26, .27), 12, jt(C(12, '#a5835a'), .2)) for i in range(5 - (L == 2) * 2)]
@piece('prop_planks')
def _(m):
    [m.box((x, .05, 0), (.12, .1, 1.35), 12, WOOD) for x in (-1.4, 1.4)]
    for L in range(6): [m.box((ru(-.1, .1), .1 + .045 + L * .12, -.43 + i * .43), (ru(3.8, 4.1), .07, .38), 13, jt(C(13, '#a88a5e'), .2)) for i in range(3)]; (L < 5) and [m.box((x, .1 + .1 + L * .12, 0), (.06, .05, 1.2), 12, WOOD, 'xXzZ') for x in (-1.4, 1.4)]
@piece('prop_spars')
def _(m): [m.box((x, .1, 0), (.2, .2, 1.4), 12, WOOD) for x in (-3, 0, 3)]; [m.cyl((-4.4 + ru(0, .3), .2 + r, z), r, r * .65, 8.4, 9, 12, jt(C(12, '#b08a5a'), .15), True, (1, 0, 0)) for z, r in ((-.4, .16), (0, .19), (.42, .15))]; m.cyl((-4.2, .55, .2), .13, .08, 7.6, 8, 12, jt(C(12, '#b08a5a')), True, (1, -.005, 0))
@piece('prop_logs')
def _(m): [m.cyl((-2.4 + ru(0, .2), .26 + y, z), r, r * .85, 4.7, 9, 23, jt(C(23, '#7a6148'), .2), True, (1, 0, 0)) for y, z, r in ((0, -.6, .26), (0, 0, .28), (0, .6, .25), (.45, -.3, .25), (.45, .3, .24), (.88, 0, .23))]; [m.cyl((2.31, .26 + y, z), r * .8, r * .8, .03, 8, 12, C(12, '#c8a06a'), True, (1, 0, 0)) for y, z, r in ((0, -.6, .2), (0, 0, .2), (0, .6, .2), (.45, -.3, .2), (.45, .3, .2), (.88, 0, .18))] if False else None
@piece('prop_stones')
def _(m): [m.box((x, y + .19, z), (.68, .37, .48), 9, jt(C(9, '#b5ab98'), .15)) for x, y, z in ((-.7, 0, -.3), (.02, 0, -.32), (.72, 0, -.28), (-.62, 0, .25), (.15, 0, .27), (-.4, .38, -.28), (.35, .38, -.3))]; rock(m, .85, .1, .45, .22, .8, 9)
@piece('prop_bench')
def _(m): m.box((0, .44, 0), (1.7, .06, .36), 13, C(13, '#8f7650')); [m.box((x, .2, 0), (.08, .41, .32), 12, WOOD) for x in (-.65, .65)]; m.beam((-.65, .2, 0), (.65, .2, 0), .05, .08, 12, WOOD)
@piece('prop_bench_stone')
def _(m): m.box((0, .42, 0), (2, .12, .5), 9, C(9, '#b5ab98')); [m.box((x, .18, 0), (.22, .36, .4), 9, C(9, '#a59d8c')) for x in (-.7, .7)]
@piece('prop_table')
def _(m): planks(m, -1.1, -.38, 1.1, .38, .78, .05, 'x', .25, 13, C(13, '#8f7650')); [m.beam((x, 0, s * .35), (x, .74, -s * .1), .07, .07, 12, WOOD) for x in (-.8, .8) for s in (-1, 1)]; [(m.box((0, .44, z), (2.0, .05, .28), 13, C(13, '#8f7650')), [m.box((x, .2, z), (.07, .42, .24), 12, WOOD) for x in (-.8, .8)]) for z in (-.8, .8)]; [m.lathe([(.045, 0), (.05, .12), (.04, .12)], 7, 27, W, (x, .78, z)) for x, z in ((-.5, .15), (.3, -.2), (.6, .2))]; jar(m, 0, .78, .05, .09, .24)
@piece('prop_customs')
def _(m):
    m.box((-.2, .4, 0), (1.5, .8, .6), 12, C(12, '#6b4a30')); m.box((-.2, .83, 0), (1.7, .06, .75), 12, C(12, '#7d5a3a')); m.box((-.5, .875, -.05), (.42, .03, .32), 3, C(3, '#e0d3b0')); m.box((-.5, .89, -.05), (.02, .02, .32), 29); m.lathe([(.04, 0), (.05, .06), (.02, .08)], 6, 26, W, (-.1, .86, -.1)); scale_small(m, .3, .86, .05); [m.box((.25, .87 + i * .03, -.22), (.2, .03, .15), 27) for i in range(2)]
    crate(m, .85, 0, .55, .7, .5, .55, 12); sack(m, .85, .5, .55, 5, .55, .24, .36); post(m, -1.1, -.3, 0, 1.6, .04, 12, W, 5); two(m, ((-1.1, 1.55, -.28), (-.45, 1.55, -.28), (-.55, 1.35, -.28), (-.45, 1.15, -.28), (-1.1, 1.15, -.28)), 22, C(22, RED), (0, 0, 1)); m.box((-.2, .22, -.75), (.4, .44, .35), 12, WOOD)
@piece('prop_scales')
def _(m):
    T = C(12, '#6b523a'); [m.beam((s * .5, 0, -.5), (0, 2.75, 0), .1, .1, 12, T) for s in (-1, 1)]; m.beam((0, 0, .65), (0, 2.75, 0), .1, .1, 12, T); m.tube([(0, 2.7, 0), (0, 2.3, 0)], .02, 4, 26); m.beam((-.95, 2.28, 0), (.95, 2.28, 0), .05, .08, 26)
    for s in (-1, 1): m.box((s * .85, .5, 0), (.7, .05, .6), 13); [m.tube([(s * .85, 2.26, 0), (s * .85 + a * .33, .52, b * .28)], .012, 3, 28, ROPE) for a in (-1, 1) for b in (-1, 1)]
    bale(m, .85, .53, 0, .55, .4, .45); [m.lathe([(.1, 0), (.11, .16), (.05, .2), (.03, .26)], 7, 26, W, (-.95 + .22 * i, .53, .05 * (i % 2))) for i in range(3)]
@piece('prop_well')
def _(m):
    S = C(7, '#8f8674'); n = 10; m.lathe([(1.0, 0), (1.0, .8), (1.05, .8), (1.05, .92), (.72, .92)], n, 7, S); R = lambda r, y: [(r * math.cos(2 * math.pi * i / n), y, r * math.sin(2 * math.pi * i / n)) for i in range(n)]; m.loft([R(.72, .92), R(.72, .25)], 7, S, inside=True, mask=.5); m.poly(R(.72, .3), 25, C(25, '#2a3a40'), (0, 1, 0), .4)
    T = C(12, '#6b523a'); [post(m, s * .88, 0, .85, 2.35, .07, 12, T, 6) for s in (-1, 1)]; m.gable(-1.1, -.75, 1.1, .75, 2.3, .55, .1, 14, C(14, '#7d7468'), 12, T, .06); m.cyl((-.9, 1.7, 0), .09, .09, 1.8, 8, 12, T, True, (1, 0, 0)); m.tube([(.95, 1.7, 0), (1.1, 1.7, 0), (1.1, 1.45, .1)], .02, 4, 26); m.tube([(0, 1.65, .09), (0, 1.15, .09)], .015, 4, 28, ROPE); m.lathe([(.1, 0), (.14, .24), (.12, .24)], 8, 12, WOOD, (0, .93, .09))
@piece('prop_well_stone')
def _(m):
    S = C(9, '#c9bb9c'); n = 8; m.lathe([(1.0, 0), (1.0, .12), (.8, .14), (.72, .7), (.88, .85), (.88, .95), (.58, .95)], n, 9, S, smooth=False); R = lambda r, y: [(r * math.cos(2 * math.pi * i / n), y, r * math.sin(2 * math.pi * i / n)) for i in range(n)]; m.loft([R(.58, .95), R(.58, .3)], 9, S, inside=True, mask=.5); m.poly(R(.58, .4), 25, C(25, '#2a3a40'), (0, 1, 0), .4)
    m.tube([(-.78, .9, 0), (-.72, 1.6, 0), (-.4, 2.15, 0), (0, 2.35, 0), (.4, 2.15, 0), (.72, 1.6, 0), (.78, .9, 0)], .035, 5, 26); m.tube([(0, 2.33, 0), (0, 1.35, 0)], .012, 4, 28, ROPE); m.lathe([(.1, 0), (.15, .22), (.13, .22)], 8, 27, W, (0, 1.1, 0)); ball(m, 0, 2.42, 0, .07)
@piece('prop_trough')
def _(m):
    S = C(8, '#8d8878'); m.box((0, .15, .33), (2.2, .1, .1), 8, S) if False else None; [m.box((0, .35, s * .38), (2.2, .7, .14), 8, S) for s in (-1, 1)]; [m.box((s * 1.03, .35, 0), (.14, .7, .62), 8, S) for s in (-1, 1)]; m.quad((-.96, .58, -.31), (.96, .58, -.31), (.96, .58, .31), (-.96, .58, .31), 25, C(25, '#4f7480'), (0, 1, 0))
def fire(m, r=.4, y=0): [rock(m, r * 1.3 * math.cos(a), y + .06, r * 1.3 * math.sin(a), .14, .8, 19) for a in [i * .79 for i in range(8 if hi() else 5)]]; m.lathe([(r, 0), (r * .8, .12), (r * .3, .3), (.01, .42)], 7, 24, W, (0, y + .02, 0)); [m.beam((r * math.cos(a), y + .05, r * math.sin(a)), (-r * .2 * math.cos(a), y + .32, -r * .2 * math.sin(a)), .08, .08, 23, (.22, .19, .17)) for a in (.3, 1.6, 2.7, 4.2, 5.3)]
def pot(m, y, r=.26, fill='#7a5a34'): m.lathe([(r * .5, 0), (r, r * .7), (r * .95, r * 1.3), (r * 1.08, r * 1.45), (r * .88, r * 1.45), (r * .8, r * 1.1)], sg(10), 26, W, (0, y, 0)); m.lathe([(r * .84, r * 1.2), (.01, r * 1.22)], sg(10), 25, C(25, fill), (0, y, 0))
@piece('prop_fire_pot')
def _(m): fire(m); [m.beam((.62 * math.cos(a), 0, .62 * math.sin(a)), (-.03 * math.cos(a), 1.55, -.03 * math.sin(a)), .05, .05, 12) for a in (.5, 2.6, 4.7)]; m.tube([(0, 1.5, 0), (0, .95, 0)], .012, 4, 26); pot(m, .55); m.tube([(-.25, .9, 0), (0, 1.0, 0), (.25, .9, 0)], .012, 4, 26)
@piece('prop_pitch_pot')
def _(m): fire(m, .38); [m.beam((x, 0, s * .5), (x, .75, s * .5), .05, .05, 26) for x in (-.4, .4) for s in (-1, 1)]; [m.beam((-.45, .74, s * .5), (.45, .74, s * .5), .04, .04, 26) for s in (-1, 1)]; [m.beam((x, .74, -.5), (x, .74, .5), .04, .04, 26) for x in (-.2, .2)]; pot(m, .62, .36, '#15110e'); m.beam((.1, 1.05, .05), (.55, 1.45, .3), .03, .03, 12); barrel(m, .85 - .1, 0, -.55, .26, .7, tint=TAR) 
@piece('prop_grindstone')
def _(m): m.cyl((-.06, .72, 0), .36, .36, .12, 14, 9, C(9, '#a59d8c'), True, (1, 0, 0)); [m.beam((s * .2, .72, 0), (s * .28, 0, z), .06, .07, 12, WOOD) for s in (-1, 1) for z in (-.4, .4)]; m.cyl((-.3, .72, 0), .025, .025, .65, 6, 26, W, True, (1, 0, 0)); m.tube([(.35, .72, 0), (.35, .5, .1), (.48, .5, .1)], .02, 4, 26); m.box((0, .3, 0), (.2, .16, .7), 12, WOOD)
@piece('prop_anvil')
def _(m): m.cyl((0, 0, 0), .26, .24, .55, 9, 23); m.loft([[(x * w, y, z * d) for x, z in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for y, w, d in ((.55, .2, .12), (.62, .12, .07), (.72, .12, .07), (.76, .28, .09), (.88, .28, .09))], 26, W, caps=True, smooth=False); m.cyl((.28, .82, 0), .08, .015, .28, 7, 26, W, True, (1, .1, 0)); m.beam((-.3, .9, .02), (.1, .92, .08), .03, .03, 12); m.box((.12, .93, .08), (.07, .07, .16), 26); barrel(m, -.45 + 1.0, 0, -.2 - .05, .24, .5, open=C(25, '#4f7480'))
@piece('prop_workbench')
def _(m): planks(m, -1.05, -.35, 1.05, .35, .86, .08, 'x', .23, 13, C(13, '#a88a5e')); [m.beam((x, 0, z), (x, .8, z), .1, .1, 12, WOOD) for x in (-.9, .9) for z in (-.28, .28)]; m.box((0, .25, 0), (1.8, .04, .6), 13); m.box((.3, .92, .05), (1.0, .06, .14), 13, C(13, '#c8a06a')); m.box((-.6, .92, 0), (.3, .1, .09), 12, C(12, '#6b4a30')); m.beam((-.2, .88, -.25), (.15, .88, -.18), .03, .03, 12); m.box((.15, .9, -.18), (.06, .06, .13), 26); [m.box((-.4 + i * .3, .3, 0), (.2, .08, .4), 13, jt(C(13, '#a88a5e'))) for i in range(3)]; [m.lathe([(.05, 0), (.07, .02), (.01, .05)], 5, 13, C(13, '#d8b684'), (ru(-.9, .9), 0, ru(.4, .6))) for i in range(6 if hi() else 0)]
def shrub(m, x, y, z, r, h, c='#4f6b34', bloom=None):
    n = 26 if hi() else 9
    for i in range(n):
        a = i * 2.4; v = (i + .5) / n; q = r * math.sqrt(1 - (2 * v - 1) ** 2) if r else 0; p = Vec((x + q * math.cos(a), y + h * v, z + q * math.sin(a))); o = Vec((math.cos(a), (v - .4) * 1.4, math.sin(a))).normalized(); s = Vec((0, 1, 0)).cross(o).normalized() * r * .42; u = o.cross(s).normalized() * r * .5; two(m, (p - s, p - u, p + s + o * r * .12, p + u), 17, jt(C(17, c), .3), o, mask=.55 + .45 * v)
        if bloom and hi() and i % 3 == 0: m.lathe([(0, -.03), (.04, 0), (0, .03)], 5, 25, jt(C(25, bloom)), tuple(p + o * .07))
@piece('prop_planter')
def _(m): m.box((0, .22, 0), (1.1, .44, 1.1), 9, C(9, '#b5ab98')); m.box((0, .47, 0), (1.2, .08, 1.2), 9, C(9, '#c5baa4')); m.box((0, .5, 0), (.95, .04, .95), 21, C(21, '#4a3a28'), 'Y'); shrub(m, 0, .45, 0, .45, .95, bloom='#c8506a')
@piece('prop_planter_long')
def _(m): m.box((0, .22, 0), (2, .44, .55), 13, C(13, '#8f7650')); [m.box((x, .22, 0), (.08, .48, .6), 12, WOOD) for x in (-.8, .8)]; m.box((0, .45, 0), (1.9, .02, .46), 21, C(21, '#4a3a28'), 'Y'); [shrub(m, -.65 + i * .65, .4, 0, .27, .55, ('#5d7a3a', '#4f6b34', '#6b7f45')[i], ('#d8a83a', '#b8405a', '#d8d0c0')[i]) for i in range(3)]
@piece('prop_flowerpots')
def _(m): [(m.lathe([(r * .7, 0), (r, h), (r * 1.1, h + .03), (r * .9, h + .02)], 9, 5, jt(C(5, '#b4724a')), (x, 0, z)), m.lathe([(r * .92, h - .02), (.01, h)], 9, 21, C(21, '#4a3a28'), (x, 0, z)), shrub(m, x, h - .03, z, r * 1.05, r * 2, bloom=b)) for x, z, r, h, b in ((-.35, 0, .2, .35, '#c8506a'), (.15, -.1, .17, .3, '#d8a83a'), (.42, .15, .14, .24, None))]
@piece('prop_noticeboard')
def _(m): T = C(12, '#5d4a38'); [m.beam((s * .75, 0, 0), (s * .75, 2.15, 0), .1, .1, 12, T) for s in (-1, 1)]; m.box((0, 1.5, 0), (1.5, 1.0, .05), 13, C(13, '#8f7650')); m.gable(-.9, -.18, .9, .18, 2.12, .22, .05, 14, C(14, '#7d7468'), 12, T, .04); [(m.box((x, y, .035), (w, h, .012), 3, jt(C(3, '#dccba0'), .1)), m.box((x, y + h * .42, .045), (.03, .03, .02), 26)) for x, y, w, h in ((-.45, 1.6, .38, .5), (.02, 1.68, .34, .42), (.45, 1.55, .36, .55), (-.1, 1.2, .4, .3))]
@piece('prop_signpost')
def _(m):
    T = C(12, '#5d4a38'); post(m, 0, 0, 0, 2.8, .07, 12, T, 7); ball(m, 0, 2.86, 0, .09, 12, T)
    for y, yaw in ((2.45, 20), (2.1, -160), (1.78, 95)):
        with m.at(move(0, y, 0) @ rotY(yaw)): P = [(.05, -.13), (.75, -.13), (.92, 0), (.75, .13), (.05, .13)]; m.poly([(x, yy, .1) for x, yy in P], 13, C(13, '#a88a5e'), (0, 0, 1)); m.poly([(x, yy, .055) for x, yy in P], 13, C(13, '#a88a5e'), (0, 0, -1)); [m.quad((*P[i], .1), (*P[(i + 1) % 5], .1), (*P[(i + 1) % 5], .055), (*P[i], .055), 13, C(13, '#a88a5e'), Vec((P[i][0] + P[(i + 1) % 5][0] - .9, P[i][1] + P[(i + 1) % 5][1], 0))) for i in range(5)]
    [rock(m, .16 * math.cos(a), .03, .16 * math.sin(a), .13) for a in (0, 2, 4)]
@piece('prop_flagpole')
def _(m): m.box((0, .2, 0), (.6, .4, .6), 9, C(9, '#a59d8c')); flag(m, 0, .3, 0, 8.6, '#a33a2a', '#d8c48a', 1.9); ball(m, 0, 8.95, 0, .1)
def plinth(m, s=1.5, h=2.4):
    S = C(9, '#c9bb9c'); m.box((0, .12, 0), (s, .24, s), 9, S); m.box((0, .33, 0), (s * .82, .2, s * .82), 9, S); m.box((0, h / 2 + .2, 0), (s * .55, h - .4, s * .55), 9, S, 'xXzZ'); m.box((0, h + .06, 0), (s * .72, .16, s * .72), 9, S); m.box((0, h - .08, 0), (s * .63, .12, s * .63), 9, S); hi() and m.box((0, h * .55, s * .28), (s * .36, h * .3, .04), 9, C(9, '#a89a7c')); return h + .14
@piece('prop_statue_saint')
def _(m): y = plinth(m); statue(m, 0, y, 0, 2.0, 1, 9, C(9, '#ddd2ba')); m.tube([(.24 * math.cos(a), y + 2.02, .24 * math.sin(a)) for a in [i * math.pi / 5 for i in range(11)]], .015, 4, 27)
@piece('prop_statue_navigator')
def _(m): y = plinth(m, 1.6, 2.6); t = C(26, '#4f6b5e'); statue(m, 0, y, 0, 2.0, 1, 26, t, False); m.lathe([(.32, 1.62), (.2, 1.78), (.16, 1.95), (.02, 2.0)], 9, 26, t, (0, y + .1, 0)); [m.tube([(.54 + .3 * math.cos(a) * math.cos(b), y + 2.0 + .3 * math.sin(a), .28 + .3 * math.cos(a) * math.sin(b)) for a in [i * math.pi / 5 for i in range(11)]], .018, 4, 27) for b in (0, 1.05, 2.1)]; coil(m, -.3, y, .3, .2, 2, .03)
@piece('prop_cross_stone')
def _(m): S = C(8, '#99917f'); [m.lathe([(r, y), (r, y + .22)], 8, 8, S, smooth=False) for r, y in ((.9, 0), (.65, .22), (.42, .44))]; m.lathe([(.2, .66), (.14, .9), (.11, 3.2), (.22, 3.35), (.22, 3.5), (.1, 3.55)], 8, 8, S, smooth=False); m.box((0, 4.02, 0), (.15, .95, .13), 8, S); m.box((0, 4.15, 0), (.72, .15, .13), 8, S); [m.box((x, y, 0), (.1 if x else .24, .24 if x else .1, .16), 8, S) for x, y in ((-.36, 4.15), (.36, 4.15), (0, 4.5))]
@piece('prop_cross_wood')
def _(m): T = C(14, '#8a8072'); m.beam((0, 0, 0), (0, 3.3, 0), .15, .14, 14, T); m.beam((-.6, 2.65, .03), (.6, 2.65, .03), .13, .12, 14, T); [m.beam((s * .75, 3.0, .0), (0, 3.45, 0), .2, .04, 14, T) for s in (-1, 1)]; [rock(m, .25 * math.cos(a), .05, .25 * math.sin(a), .2) for a in (0, 1.3, 2.6, 3.9, 5.2)]
@piece('prop_shrine')
def _(m): S = C(3, '#e0d8c4'); m.box((0, .5, 0), (.75, 1.0, .7), 7, C(7, '#99917f'), 'xXzZ'); m.box((0, 1.03, 0), (.95, .1, .85), 9); face(m, (.38, .32), (-.38, .32), 1.25, 3, S, [H(.38, .15, .5, .85, 'S', .06)], 1.08, .3); [m.quad((s * .38, 1.08, -.32), (s * .38, 1.08, .32), (s * .38, 2.33, .32), (s * .38, 2.33, -.32), 3, S, (s, 0, 0)) for s in (-1, 1)]; m.quad((-.38, 1.08, -.32), (.38, 1.08, -.32), (.38, 2.33, -.32), (-.38, 2.33, -.32), 3, S, (0, 0, -1)); m.gable(-.32, -.38, .32, .38, 2.33, .33, .1, 0, W, 3, S, .06, 'z'); cross(m, 0, 2.6, .3, .35); statue(m, 0, 1.23, .16, .6, 0, 5, C(5, '#7a9ab5'), False); m.box((.2, 1.28, .22), (.05, .1, .05), 24)
@piece('prop_hayrack')
def _(m): S = C(18, '#c8a552'); heap(m, 0, .25, 0, 2.0, 1.3, 1.1, 18, S, 9); [m.beam((x, 0, s * .55), (x, .55, s * .55), .08, .08, 12, WOOD) for x in (-.85, .85) for s in (-1, 1)]; m.box((0, .3, 0), (1.9, .12, 1.2), 13); [m.beam((-.95, .55, s * .58), (.95, .55, s * .58), .06, .06, 12, WOOD) for s in (-1, 1)]; m.beam((.6, .4, .8), (.35, 1.7, .25), .04, .04, 12)
@piece('prop_firewood')
def _(m):
    [m.beam((s * 1.1, 0, 0), (s * 1.1, 1.25, 0), .09, .09, 12, WOOD) for s in (-1, 1)]; m.box((0, .55, 0), (2.1, 1.1, .5), 23, C(23, '#5b4a3a'), 'xXY')
    for k in range(6 if hi() else 3):
        q = 12 if hi() else 6; rr = 2.1 / q / 2; [m.cyl((-1.05 + rr + i * 2 * rr, .1 + k * (.18 if hi() else .36), -.33), rr, rr * .95, .66, 6, 23, jt(C(23, '#8a6f50'), .3), True, (0, 0, 1)) for i in range(q)]
@piece('prop_beehive')
def _(m): m.box((0, .35, 0), (1, .06, .6), 13); [m.beam((x, 0, z), (x, .33, z), .07, .07, 12, WOOD) for x in (-.42, .42) for z in (-.22, .22)]; [(m.lathe([(.2, 0), (.24, .12), (.24, .3), (.17, .46), (.07, .54), (.01, .56)], 9, 2, C(2, '#b09050'), (x, .38, 0)), m.box((x, .44, .235), (.1, .06, .03), 25, DARK)) for x in (-.24, .26)]
@piece('prop_laundry')
def _(m):
    T = C(12, '#7d6a55'); [post(m, s * 2.2, 0, 0, 2.25, .05, 12, T, 6) for s in (-1, 1)]; m.tube([(-2.2, 2.2, 0), (-1.1, 2.08, 0), (0, 2.04, 0), (1.1, 2.08, 0), (2.2, 2.2, 0)], .012, 4, 28, ROPE)
    for x, w, h, c in ((-1.65, .7, .95, '#e6dfcc'), (-.75, .8, 1.15, '#8a5a4a'), (.15, .65, .8, '#dcd2b8'), (.95, .7, 1.1, '#5f7a94'), (1.7, .5, .7, '#e6dfcc')): patch(m, lambda u, v: (x - w / 2 + w * u, 2.09 - h * v, .06 * v * math.sin(u * 8 + x * 3)), 4 if hi() else 2, 2 if hi() else 1, 22, C(22, c), (0, 0, 1))
@piece('prop_awning')
def _(m): T = C(12, '#7a6148'); [post(m, s * 1.9, 1.35, 0, 2.25, .05, 12, T, 6) for s in (-1, 1)]; [post(m, s * 1.9, -1.35, 0, 2.65, .05, 12, T, 6) for s in (-1, 1)]; awn(m, '#c7b48a', '#a8563c', 4, -1.4, 1.45, 2.65, 2.25)
@piece('prop_tent')
def _(m):
    a, b = C(22, '#d8c9a5'), C(22, '#4f6b7a'); n = 8; post(m, 0, 0, 0, 3.0, .05, 12, W, 6); f = lambda q, y, i: (q * math.cos(2 * math.pi * (i + .5) / n), y, q * math.sin(2 * math.pi * (i + .5) / n))
    for i in range(n): o = Vec(f(1, 0, i + .5)); t = a if i % 2 else b; two(m, (f(1.55, 1.75, i), f(1.55, 1.75, i + 1), f(.05, 2.95, i + 1), f(.05, 2.95, i)), 22, t, o + Vec((0, 1, 0))); two(m, (f(1.6, 1.5, i), f(1.6, 1.5, i + 1), f(1.55, 1.75, i + 1), f(1.55, 1.75, i)), 22, b if i % 2 else a, o); (i != 1) and two(m, (f(1.6, 0, i), f(1.6, 0, i + 1), f(1.55, 1.75, i + 1), f(1.55, 1.75, i)), 22, a, o)
    ball(m, 0, 3.02, 0, .07)
@piece('prop_gangplank')
def _(m):
    with m.at(Matrix.Rotation(math.radians(-4), 4, 'X') @ move(0, .2, 0)): planks(m, -.42, -2.5, .42, 2.5, 0, .05, 'z', .28, 13, C(13, '#94805f')); [m.box((0, .02, -2.2 + i * .44), (.8, .04, .05), 12, WOOD) for i in range(11 if hi() else 5)]
@piece('prop_fence')
def _(m): T = C(14, '#7d7468'); [m.beam((x, 0, 0), (x, 1.05, 0), .1, .1, 14, T) for x in (-1.45, 0, 1.45)]; [m.beam((-1.5, y, .04), (1.5, y, .04), .04, .1, 14, T) for y in (.4, .85)]
@piece('prop_hoist')
def _(m): T = C(12, '#5d4a38'); m.beam((0, .95, 0), (0, .95, 2.3), .2, .24, 12, T); m.beam((0, .1, .08), (0, .85, 1.3), .12, .14, 12, T); m.beam((0, .0, .08), (0, 1.1, .08), .16, .16, 12, T); m.cyl((-.05, .72, 2.1), .16, .16, .1, 10, 12, WOOD, True, (1, 0, 0)); m.tube([(0, .72, 1.94), (0, -1.4, 1.94)], .018, 4, 28, ROPE); m.tube([(0, .72, 2.26), (0, .1, 2.26)], .018, 4, 28, ROPE); m.tube([(0, -1.4, 1.94), (.07, -1.52, 1.94), (0, -1.62, 1.94), (-.06, -1.55, 1.94)], .02, 4, 26)
