"""Quay walls, corners, steps, piers, moles, beacons, lamps, bollards, fountains."""
from hk import *
K = {'stone': (8, C(8, '#8d8878'), 9, C(9, '#a59d8c'), 6), 'worn': (7, C(7, '#7d7464'), 7, C(7, '#8f8674'), 6), 'pale': (9, C(9, '#cdbd9c'), 9, C(9, '#d8caac'), 7), 'brick': (10, C(10, '#8a4a38'), 9, C(9, '#aaa294'), 10), 'timber': (14, C(14, '#6d6355'), 12, C(12, '#7c6850'), 13)}
PAVE = {'stone': C(6, '#8d8576'), 'worn': C(6, '#80776a'), 'pale': C(7, '#b0a489'), 'brick': C(10, '#8d6a58'), 'timber': C(13, '#857660')}
YS = [0, -.34, -.9, -1.5, -2.0, -2.5, -3.2, -5, -9]
def wall_run(m, L, kind, z=0.0, ys=YS, cap=True, rag=.05):
    """Wall and cap stones from x=0 to x=L, front at z, facing +z."""
    lay, t, cl, ct, _ = K[kind]
    if kind == 'timber':
        n = max(1, round(L / .3)) if hi() else max(1, round(L / 1.2))
        for a, b in zip(ys[1:], ys[2:]): m.quad((0, a, z - .22), (L, a, z - .22), (L, b, z - .22), (0, b, z - .22), 14, t, (0, 0, 1), .75, [(a, 0), (a, L), (b, L), (b, 0)])
        k = max(1, round(L / 1.333))
        for i in range(k): post(m, (i + .5) * L / k, z - .12, -9, -.12, .17, 23, jt(C(23, '#6b5a48'), .2), 8)
        if cap:
            m.beam((0, -.17, z - .1), (L, -.17, z - .1), .34, .3, 12, ct)
            if hi(): m.beam((0, -1.5, z + .07), (L, -1.5, z + .07), .16, .2, 12, jt(ct)); [m.cyl(((i + .5) * L / k, -1.5, z + .15), .03, .03, .05, 5, 26, W, True, (0, 0, 1)) for i in range(k)]
        return
    n = max(1, round(L / 1.0)) if hi() else 2
    for a, b in zip(ys[1:], ys[2:]):
        for i in range(n if a > -3 else 1):
            q = n if a > -3 else 1; x0, x1 = L * i / q, L * (i + 1) / q; m.quad((x0, a, z), (x1, a, z), (x1, b, z), (x0, b, z), lay, t, (0, 0, 1), 1, [(x0, a), (x1, a), (x1, b), (x0, b)])
    if hi():
        for i in range(int(L * (1.4 if kind == 'worn' else .8))):  # stones that stand out of the wall
            x, y, w, h = ru(.4, L - .4), ru(-2.6, -.6), ru(.35, .7), ru(.22, .34); m.box((x, y, z), (w, h, ru(.08, .16)), lay, jt(t, .2), 'xXyYZ')
    if cap:
        x = 0; k = 0
        while x < L - .01:
            w = min(L - x, ru(1.0, 1.7) if hi() else 4); w = L - x if L - x - w < .5 else w; dy = -ru(0, rag) if kind == 'worn' else -ru(0, .015); o = ru(.08, .15); m.box((x + w / 2, -.17 + dy, z - .4 + o / 2), (w - .025, .34, .8 + o), cl, jt(ct, .12), 'xXzZYy'); x += w
def top(m, x0, z0, x1, z1, kind, y=0.0):
    lay = K[kind][4]
    if kind == 'timber': planks(m, x0, z0, x1, z1, y, .07, 'z', .27, 13, PAVE[kind], .015); return
    n = max(1, round((x1 - x0) / 2)); [m.quad((x0 + (x1 - x0) * i / n, y - .01, z0), (x0 + (x1 - x0) * (i + 1) / n, y - .01, z0), (x0 + (x1 - x0) * (i + 1) / n, y - .01, z1), (x0 + (x1 - x0) * i / n, y - .01, z1), lay, PAVE[kind], (0, 1, 0)) for i in range(n)]
def ends(m, kind, x0=-4, x1=4, z0=-3):
    lay, t = K[kind][:2]
    for x, s in ((x0, -1), (x1, 1)): m.quad((x, 0, z0), (x, 0, 0), (x, -9, 0), (x, -9, z0), lay, t, (s, 0, 0))
def ring(m, x, y, z):
    m.box((x, y + .13, z + .03), (.12, .12, .1), 26); n = 9 if hi() else 6; m.tube([(x + .15 * math.sin(2 * math.pi * i / n), y - .02 + .15 * math.cos(2 * math.pi * i / n), z + .09) for i in range(n + 1)], .022, 4, 26)
@piece('quay_stone', 'quay_worn', 'quay_pale', 'quay_brick', 'quay_timber', 'quay_stone_rings')
def quay(m, id):
    kind = id.split('_')[1]
    with m.at(move(-4, 0, 0)): wall_run(m, 8, kind)
    top(m, -4, -3, 4, -.32 if kind == 'timber' else -.78, kind); ends(m, kind)
    if kind == 'brick' and hi(): m.box((0, -.95, .03), (8, .22, .12), 9, C(9, '#aaa294')); [m.box((x, -2.6, .1), (.35, 5.2, .22), 12, TAR) for x in (-2.7, 2.7)]
    if kind == 'pale' and hi(): m.box((0, -.55, .04), (8, .16, .14), 9, C(9, '#d8caac')); ring(m, 0, -1.2, 0)
    if id.endswith('rings') or kind == 'worn':
        [ring(m, x, -.95, 0) for x in ((-3, 0, 3) if kind == 'stone' else (1.2,))]
        if kind == 'stone': [m.beam((x, -5, .16), (x, -.5, .14), .28, .24, 12, jt(TAR, .3)) for x in (-1.6, 1.6)]
    sea_stain(m)
@piece('corner_stone', 'corner_worn', 'corner_pale', 'corner_brick', 'corner_timber')
def corner(m, id):
    kind = id.split('_')[1]
    with m.at(move(-3, 0, 0)): wall_run(m, 3, kind)
    with m.at(rotY(90)): wall_run(m, 3, kind)
    top(m, -3, -3, -.3, -.3, kind)
    if kind != 'timber': m.box((-.38, -.16, -.38), (1.0, .36, 1.0), K[kind][2], K[kind][3]); [m.box((-.3 + .03 * (i % 2), -.55 - i * .42, -.3 + .03 * ((i + 1) % 2)), (.7, .38, .7), 9, jt(K[kind][3], .12), 'xXzZYy') for i in range(9 if hi() else 0)]
    else: post(m, -.12, -.12, -9, .7, .24, 23, C(23, '#6b5a48'), 9); m.quad((-.25, -.1, -3), (-.25, -.1, -.25), (-.25, -9, -.25), (-.25, -9, -3), 14, K['timber'][1], (1, 0, 0))
    m.quad((-3, 0, -3), (-3, 0, 0), (-3, -9, 0), (-3, -9, -3), K[kind][0], K[kind][1], (-1, 0, 0)); m.quad((-3, 0, -3), (0, 0, -3), (0, -9, -3), (-3, -9, -3), K[kind][0], K[kind][1], (0, 0, -1)); sea_stain(m)
@piece('steps_stone', 'steps_pale', 'steps_brick', 'steps_timber')
def steps(m, id):
    kind = id.split('_')[1]; lay, t, cl, ct, _ = K[kind]; zb = -1.75; n = 12; r = 2.2 / n
    with m.at(move(-4, 0, 0)): wall_run(m, .7, kind)
    with m.at(move(2.3, 0, 0)): wall_run(m, 1.7, kind)
    with m.at(move(-3.3, 0, zb)): wall_run(m, 5.6, kind, 0, [0, -.34, -1.2, -2.3])
    top(m, -4, -3, 4, zb - .7, kind); top(m, -4, zb - .72, -3.3, -.75, kind); top(m, 2.3, zb - .72, 4, -.75, kind); ends(m, kind)
    m.quad((-3.3, -.02, zb), (-3.3, -.02, 0), (-3.3, -9, 0), (-3.3, -9, zb), lay, t, (1, 0, 0)); m.quad((2.3, -.02, zb), (2.3, -.02, 0), (2.3, -.4, 0), (2.3, -.4, zb), lay, t, (-1, 0, 0))
    k = n if hi() else 5; r = 2.2 / k; tr = 3.6 / k
    for i in range(k):
        y = -r * (i + 1); x = 2.3 - tr * i; w = tr if i < k - 1 else x + 3.3; m.box((x - w / 2, y - .11, zb / 2 + .03), (w + .04, .22, -zb + .06), 12 if kind == 'timber' else cl, jt(ct, .14), 'xXzZY'); m.quad((x, y - .2, 0), (x - w, y - .2, 0), (x - w, -9, 0), (x, -9, 0), lay, t, (0, 0, 1), .9)
    if hi(): ring(m, -2.4, -1.3, zb); [m.cyl((x, 0, zb - .12), .04, .04, .95, 5, 26) for x in (-3.2, -1.8, -.4, 1, 2.3)]; m.tube([(-3.2, .85, zb - .12), (-2.5, .72, zb - .12), (-1.8, .85, zb - .12), (-1.1, .72, zb - .12), (-.4, .85, zb - .12), (.3, .72, zb - .12), (1, .85, zb - .12), (1.7, .72, zb - .12), (2.3, .85, zb - .12)], .02, 4, 28, ROPE)
    sea_stain(m)
@piece('ladder_wood', 'ladder_iron')
def ladder(m, id):
    w = id.endswith('wood'); lay = 12 if w else 26; t = GREYW if w else C(26, '#4a3a30')
    for s in (-1, 1): m.beam((s * .27, -3.6, .16), (s * .27, .55 if not w else .1, .16), .08 if w else .05, .09 if w else .05, lay, C(12, '#7c6a54') if w else t); (not w) and m.tube([(s * .27, .5, .16), (s * .27, .62, 0), (s * .27, .4, -.25), (s * .27, 0, -.3)], .025, 5, 26, t)
    [m.beam((-.27, -3.4 + i * .3, .16), (.27, -3.4 + i * .3, .16), .05 if w else .035, .05 if w else .035, lay, C(12, '#8a7860') if w else t) for i in range(12)]; [m.box((s * .27, y, .06), (.06, .06, .16), 26) for s in (-1, 1) for y in (-.4, -2)]; sea_stain(m)
def pierdeck(m, x0, z0, x1, z1, px, pz, rail=(), worn=0):
    planks(m, x0, z0, x1, z1, 0, .08, 'x', .27, 13, C(13, '#8a7a66'), .02, .12)
    for x in px: m.beam((x, -.24, z0), (x, -.24, z1), .22, .3, 12, C(12, '#6b5844'))
    for z in pz:
        m.beam((x0 - .1, -.5, z), (x1 + .1, -.5, z), .26, .26, 12, C(12, '#5f4e3d'))
        for x in px: y = .75 if (x in (px[0], px[-1]) and random.random() < .45 + worn) else -.35; post(m, x + ru(-.04, .04), z, -9, y, .16, 23, jt(C(23, '#6b5a48'), .2), 8)
        if hi(): m.beam((px[0], -.7, z + .15), (px[-1], -2.3, z + .15), .08, .18, 12, C(12, '#5a4a3a')); m.beam((px[-1], -.7, z - .15), (px[0], -2.3, z - .15), .08, .18, 12, C(12, '#5a4a3a'))
@piece('pier_timber', 'pier_timber_b')
def pier(m, id):
    b = id.endswith('b'); pierdeck(m, -2.25, 0, 2.25, 8, (-1.95, 0, 1.95), (1, 3, 5, 7) if not b else (1, 4, 7), (), .3 if b else 0)
    if b and hi(): [m.beam((s * 2.12, .09, 0), (s * 2.12, .09, 8), .16, .18, 12, C(12, '#6b5844')) for s in (-1, 1)]; coil(m, 1.6, 0, 5.8, .36, 3); m.tube([(-1.95, .6, 1), (-2.0, .5, 2.4), (-1.95, .55, 4), (-2, .45, 5.6), (-1.95, .6, 7)], .03, 5, 28, ROPE); [post(m, -1.95, z, 0, .8, .13, 23, C(23, '#6b5a48'), 7) for z in (1, 4, 7)]
    sea_stain(m)
@piece('pier_head')
def pierhead(m):
    pierdeck(m, -4.5, 0, 4.5, 7, (-4.2, -2.1, 0, 2.1, 4.2), (.8, 3.5, 6.5)); [post(m, x, 6.6, -9, 1.0, .19, 23, jt(C(23, '#5b4a3a')), 9) for x in (-4.2, 0)]; coil(m, 0, 0, 5.9, .42, 4); lamppost(m, 4.1, 6.4)
    if hi(): barrel(m, -3.7, 0, 1.0); barrel(m, -3.0, 0, .8); crate(m, 3.5, 0, 1.0, yaw=12); [m.beam((-3.3 + s * .25, -3.4, 7.12), (-3.3 + s * .25, .5, 7.12), .07, .08, 12) for s in (-1, 1)]; [m.beam((-3.55, -3.2 + i * .32, 7.12), (-3.05, -3.2 + i * .32, 7.12), .05, .05, 12) for i in range(11)]
    sea_stain(m)
@piece('pier_stone')
def pierstone(m):
    for s in (-1, 1):
        with m.at(rotY(90 * s)):
            with m.at(move(-8 if s > 0 else 0, 0, 2.25)): wall_run(m, 8, 'stone')
    top(m, -1.5, 0, 1.5, 8, 'stone')
    with m.at(move(-2.25, 0, 8)): wall_run(m, 4.5, 'stone')
    m.quad((-2.25, 0, 0), (2.25, 0, 0), (2.25, -9, 0), (-2.25, -9, 0), 8, C(8, '#8d8878'), (0, 0, -1)); ring(m, 0, -1, 8.0); sea_stain(m)
# ------------------------------------------------------------ rocks, mole, beacons
@piece('breakwater_rocks', 'breakwater_rocks_b')
def brk(m, id):
    b = id.endswith('b'); L = 4.2 if not b else 3.2; T = C(19, '#7d776c'); rocks(m, -L, -3.6, L, 3.6, -5.5, 1.5, 34 if not b else 24, (1.0, 1.9), T, True, 0); rocks(m, -L, -1.6, L, 1.6, -.4, 1.6, 16 if not b else 10, (.7, 1.3), T, True, 0); rocks(m, -L, -4, L, 4, -7, -2, 14, (1.6, 2.2), T); sea_stain(m, -.2)
def mole_body(m, L, w=3.4):
    for s in (-1, 1):
        with m.at(rotY(90 * s)):
            with m.at(move(-L / 2, 0, w)): wall_run(m, L, 'stone')
    top(m, -w + .75, -L / 2, w - .75, L / 2, 'stone')
@piece('mole_stone')
def mole(m):
    mole_body(m, 8)
    with m.at(move(0, 0, 0)): m.box((-3.0, .55, 0), (.7, 1.1, 8), 8, C(8, '#8d8878'), 'xXzZY'); m.box((-3.0, 1.16, 0), (.86, .14, 8), 9, C(9, '#a59d8c'))
    if hi(): [rock(m, -3.9 - ru(0, .9), ru(-3.2, -2), -3.6 + i * .8, ru(.7, 1.2), .75, 19, C(19, '#7d776c')) for i in range(10)]
    m.quad((-3.4, 0, 4), (3.4, 0, 4), (3.4, -9, 4), (-3.4, -9, 4), 8, C(8, '#8d8878'), (0, 0, 1)); m.quad((-3.4, 0, -4), (3.4, 0, -4), (3.4, -9, -4), (-3.4, -9, -4), 8, C(8, '#8d8878'), (0, 0, -1)); bollard(m, 'bollard_stone', 2.7, 2.2); sea_stain(m)
@piece('mole_head')
def molehead(m):
    S = C(8, '#938d7d'); m.lathe([(5.5, -9), (5.3, -.34)], sg(20), 8, S); m.lathe([(5.45, -.34), (5.45, 0), (4.2, 0)], sg(20), 9, C(9, '#a59d8c')); m.lathe([(4.25, -.02), (.1, -.01)], sg(20), 6, PAVE['stone'])
    ngon(m, 0, -.4, 1.9, 8, 0, 4.6, 8, S, lambda i: [H(.73, .0, .8, 2.1, 'G', .14)] if i == 0 else [H(.73, 2.6, .4, .9, 'd', .1)] if i % 2 == 0 else []); m.lathe([(1.8, 4.5), (2.3, 4.75), (2.3, 4.95), (.1, 4.95)], 8, 9, W, (0, 0, -.4)); crenr(m, 0, -.4, 2.2, 4.95, 9, W, .35, .45, .25, 12)
    lamphouse(m, 0, 4.95, -.4, .8, 1.9); rocks(m, -5.5, -5.5, 5.5, 5.5, -6, -2.2, 16, (.9, 1.6), C(19, '#7d776c')) if hi() else None; bollard(m, 'bollard_stone', 3.6, 2.4); bollard(m, 'bollard_stone', -3.6, 2.4); sea_stain(m)
def lamphouse(m, x, y, z, r, h, lay=1, tint=COPPER):
    n = 8; m.lathe([(r, 0), (r, .3)], n, 9, W, (x, y, z), False); m.lathe([(r * .8, .3), (r * .8, h * .85)], n, 24, W, (x, y, z), False)
    for i in range(n if hi() else 4): a = 2 * math.pi * (i + .0) / (n if hi() else 4); m.box((x + r * .86 * math.cos(a), y + .3 + h * .275, z + r * .86 * math.sin(a)), (.1, h * .55, .1), 26, W, 'xXzZ')
    m.lathe([(r * 1.25, h * .84), (r * 1.2, h * .9), (r * .75, h * 1.12), (.1, h * 1.3)], n, lay, tint, (x, y, z), False); ball(m, x, y + h * 1.35, z, .13)
@piece('beacon_tower')
def beacon(m):
    S = C(8, '#a39a86'); bld(m, -3.8, -3.8, 3.8, 3.8, -.5, 3.7, 8, C(8, '#8f8775'), [H(3.8, .5, 1.3, 2.5, 'G', .2)], low=.6); band(m, -3.8, -3.8, 3.8, 3.8, 3.2, .35, .15); w = 3.1
    bld(m, -w, -w, w, w, 3.5, 9.5, 8, S, [H(3.1, 1, .5, 1.2, 'd', .15), H(3.1, 5.2, 1.2, 1.9, 'W', .18)], [H(3.1, 5, .5, 1.2, 'd', .15)], [H(3.1, 3, .5, 1.2, 'd', .15)], [H(3.1, 6, .5, 1.2, 'd', .15)])
    if hi(): [m.box((x * w, 3.5 + .35 + i * .7, z * w), (.75 if i % 2 else .95, .66, .95 if i % 2 else .75), 9, jt(W, .08), 'xXzZ') for x in (-1, 1) for z in (-1, 1) for i in range(13)]
    corbels(m, -w, -w, w, w, 12.4, .55, .7, 8, S); crenels(m, -w, -w, w, w, 13.4, 8, S, .8, .65, .7, .7, .4, .55); cells(m, -w - .3, -w - .3, w + .3, w + .3, 13.5, 6, PAVE['stone']); ngon(m, 0, 0, 1.5, 8, 13.4, 3.2, 8, S, lambda i: [H(.57, 0, .7, 1.9, 'G')] if i == 0 else []); m.lathe([(1.5, 16.5), (1.95, 16.8), (1.95, 17.0), (.1, 17.0)], 8, 9); lamphouse(m, 0, 17.0, 0, 1.15, 3.0)
@piece('beacon_wood')
def beaconw(m):
    T = C(12, '#6f5a42'); [rock(m, 1.9 * a, .1, 1.9 * b, .7, .6, 19, C(19, '#7d776c')) for a in (-1, 1) for b in (-1, 1)]
    for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1)): m.beam((a * 2.0, 0, b * 2.0), (a * .95, 8.6, b * .95), .26, .26, 12, T)
    for y in (2.6, 5.4):
        r = 2.0 - 1.05 * y / 8.6
        for s in (-1, 1): m.beam((-r, y, s * r), (r, y, s * r), .16, .2, 12, T); m.beam((s * r, y, -r), (s * r, y, r), .16, .2, 12, T); (hi()) and [m.beam((-r * s, y - 2.5, q * (r + .3)), (r * s, y, q * r), .1, .12, 12, T) for q in (-1, 1)]
    planks(m, -1.7, -1.7, 1.7, 1.7, 8.7, .1, 'x', .25, 13); [m.beam((-1.6, 9.6, s * 1.6), (1.6, 9.6, s * 1.6), .07, .07, 12, T) for s in (-1, 1)]; [m.beam((s * 1.6, 9.6, -1.6), (s * 1.6, 9.6, 1.6), .07, .07, 12, T) for s in (-1, 1)]; [post(m, a * 1.6, b * 1.6, 8.6, 11, .08, 12, T, 6) for a in (-1, 1) for b in (-1, 1)]
    m.box((0, 8.95, 0), (1, .5, 1), 7); firebasket(m, 0, 9.2, 0, .45, .7); m.hip(-1.6, -1.6, 1.6, 1.6, 11, 1.1, .3, 14, C(14, '#6f665a'))
    [m.beam((s * .25, 0, 2.35), (s * .25, 8.7, 1.45), .07, .08, 12, T) for s in (-1, 1)]; [m.beam((-.25, .4 + i * .4, 2.35 - .9 * (.4 + i * .4) / 8.7), (.25, .4 + i * .4, 2.35 - .9 * (.4 + i * .4) / 8.7), .05, .05, 12, T) for i in range(20 if hi() else 0)]
@piece('beacon_white')
def beaconm(m):
    w = C(3, '#e6dfd0'); bld(m, -3.2, -3.2, 3.2, 3.2, -.5, 9.5, 3, w, [H(3.2, .5, 1.2, 2.4, 'G', .2), H(3.2, 5.6, .7, 1.3, 'W', .15)], [H(3.2, 5.6, .7, 1.3, 'W', .15)], [H(3.2, 5.6, .7, 1.3, 'W', .15)], [H(3.2, 5.6, .7, 1.3, 'W', .15)], low=.6); band(m, -3.2, -3.2, 3.2, 3.2, 8.2, .3, .08, 5, C(5, '#3f7f86')); band(m, -3.2, -3.2, 3.2, 3.2, 9, .25, .2, 3, w); crenels(m, -3.2, -3.2, 3.2, 3.2, 9.25, 3, w, .6, .5, .6, .5, .35, .1, peak=.3); cells(m, -3, -3, 3, 3, 9.3, 4)
    bld(m, -1.4, -1.4, 1.4, 1.4, 9.2, 4.2, 3, w, *[[H(1.4, 1.2, .8, 2.0, 'D', .12)]] * 4); band(m, -1.4, -1.4, 1.4, 1.4, 13.4, .25, .3, 3, w); lamphouse(m, 0, 13.6, 0, 1.0, 2.4, 3, w)
@piece('chain_tower')
def chaintower(m):
    S = C(8, '#8f8775'); rtower(m, 0, 0, 4.0, 3.6, -9, 19.4, 8, S, 18); m.lathe([(3.6, 10.0), (4.0, 10.7), (4.0, 11)], sg(18), 8, S); crenr(m, 0, 0, 4.0, 11, 8, S, .8, .7, .45, 18); m.lathe([(3.7, 11.02), (.1, 11.05)], sg(18), 6, PAVE['stone'])
    rslots(m, 0, 0, 3.72, 7, 5, .3, 1.3, 36, ft=S); m.box((0, 1.2, 3.75), (1.8, 2.2, .5), 9); m.box((0, 1.1, 4.0), (1.0, 1.3, .1), 25, DARK); chain(m, [(0, 1.0, 4.0), (0, .3, 4.7), (0, -2.6, 5.4)], .22); m.lathe([(4.8, -9), (4.5, -1.6), (3.95, -1.2)], sg(18), 8, S); firebasket(m, 0, 11.4, 0, .5, .8); m.box((0, 11.2, 0), (.9, .5, .9), 7); sea_stain(m)
@piece('chain_boom')
def boom(m):
    for i in range(3):
        x = -4 + i * 4; m.cyl((x - 1.4, 0, 0), .42, .42, 2.8, 9, 23, jt(C(23, '#6b5a48')), True, (1, 0, 0)); [m.cyl((x + q, 0, 0), .45, .45, .12, 9, 26, W, False, (1, 0, 0)) for q in (-1.1, 1.0)]
    chain(m, [(-6, .1, 0), (-5.4, .35, 0), (-4, .5, 0), (-2.6, .35, 0), (-2, .1, 0), (-1.4, .35, 0), (0, .5, 0), (1.4, .35, 0), (2, .1, 0), (2.6, .35, 0), (4, .5, 0), (5.4, .35, 0), (6, .1, 0)], .16)
# ------------------------------------------------------------ bollards, lamps
def bollard(m, id, x=0, z=0):
    with m.at(move(x, 0, z)):
        if id.endswith('stone'): m.lathe([(.3, 0), (.26, .1), (.2, .3), (.22, .55), (.29, .62), (.27, .72), (.1, .78)], sg(10), 9, C(9, '#a59d8c')); hi() and m.tube([(.23 * math.cos(a), .32 + .035 * a / 3, .23 * math.sin(a)) for a in [i * .7 for i in range(19)]] + [(.5, .1, .4), (.9, .03, .8)], .03, 5, 28, ROPE)
        elif id.endswith('iron'): m.lathe([(.24, 0), (.2, .06), (.17, .5), (.2, .56), (.21, .7), (.12, .78), (.03, .8)], sg(10), 26); hi() and m.tube([(.2 * math.cos(a), .25 + .035 * a / 3, .2 * math.sin(a)) for a in [i * .7 for i in range(19)]] + [(.4, .1, .4), (.5, .03, .9)], .03, 5, 28, ROPE)
        else: [post(m, s * .27, 0, -.3, .85, .13, 23, C(23, '#5b4a3a'), 8) for s in (-1, 1)]; m.beam((-.45, .5, 0), (.45, .5, 0), .16, .16, 12, C(12, '#6b5844')); hi() and m.tube([(-.27 + .16 * math.cos(a), .62 + .03 * a / 3, .16 * math.sin(a)) for a in [i * .7 for i in range(14)]], .028, 5, 28, ROPE)
@piece('bollard_stone', 'bollard_iron', 'bollard_wood')
def bol(m, id): bollard(m, id)
@piece('mooring_posts')
def mposts(m):
    P = [(-.45, -.3), (.45, -.3), (0, .5)]; [m.cyl((x * 2.1, -7, z * 2.1), .2, .16, 9.3 + i * .3, 8, 23, jt(C(23, '#6b5a48')), True, (-x * .15, 1, -z * .15)) for i, (x, z) in enumerate(P)]
    [m.lathe([(q, y), (q + .04, y + .04), (q, y + .08)], 9, 28, ROPE) for y, q in ((1.35, .38), (1.45, .38), (1.55, .37))]; [m.lathe([(q, y), (q + .03, y + .05), (q, y + .1)], 9, 26) for y, q in ((.9, .43),)]; sea_stain(m, 0)
def lamppost(m, x, z, h=3.1):
    T = C(12, '#5d4a38')
    with m.at(move(x, 0, z)): m.box((0, .15, 0), (.34, .3, .34), 9, C(9, '#a59d8c'), 'xXzZY'); m.beam((0, 0, 0), (0, h, 0), .14, .14, 12, T); m.beam((0, h - .05, -.1), (0, h - .05, .45), .09, .1, 12, T); m.beam((0, h - .5, .03), (0, h - .08, .32), .06, .07, 12, T); lantern(m, 0, h - .12, .32)
@piece('lamp_post')
def lamp(m): lamppost(m, 0, 0)
@piece('lamp_double')
def lamp2(m):
    m.lathe([(.3, 0), (.3, .12), (.18, .22), (.1, .5), (.075, .7), (.065, 3.3), (.12, 3.36), (.05, 3.5)], 8, 26); m.tube([(-.55, 3.25, 0), (-.5, 3.42, 0), (-.25, 3.45, 0), (0, 3.2, 0)], .025, 5, 26); m.tube([(.55, 3.25, 0), (.5, 3.42, 0), (.25, 3.45, 0), (0, 3.2, 0)], .025, 5, 26); [lantern(m, s * .55, 3.28, 0, .95) for s in (-1, 1)]; ball(m, 0, 3.6, 0, .09)
@piece('lamp_bracket')
def lampb(m): m.box((0, .1, .03), (.12, .6, .06), 26); m.tube([(0, .3, .05), (0, .36, .35), (0, .28, .6), (0, .12, .68), (0, .02, .68)], .022, 5, 26); m.tube([(0, -.1, .05), (0, .05, .2), (0, .33, .38)], .016, 4, 26); lantern(m, 0, .03, .68, 1.05)
@piece('lamp_basket')
def lampk(m): m.cyl((0, 0, 0), .05, .04, 1.75, 6, 26); [m.beam((0, .5, 0), (.33 * math.cos(a), 0, .33 * math.sin(a)), .04, .04, 26) for a in (0, 2.09, 4.19)]; firebasket(m, 0, 1.72, 0)
@piece('lamp_basket_wall')
def lampkw(m): m.box((0, -.2, .03), (.14, .7, .06), 26); m.beam((0, .02, 0), (0, .02, .75), .05, .05, 26); m.beam((0, -.45, .04), (0, .0, .6), .04, .04, 26); firebasket(m, 0, .02, .75, .27, .38)
# ------------------------------------------------------------ fountains
WATER = C(25, '#5f8f9c')
@piece('fountain_round')
def fr(m):
    S = C(9, '#c9bb9c'); n = 8; m.lathe([(2.5, 0), (2.5, .16), (2.25, .16)], n, 9, S, smooth=False); m.lathe([(2.2, .16), (2.1, .3), (2.1, .75), (2.25, .82), (2.25, .92), (1.92, .92)], n, 9, S, smooth=False); m.lathe([(1.92, .92), (1.9, .3)], n, 9, S, smooth=False) if False else None
    R = lambda r, y: [(r * math.cos(2 * math.pi * i / n), y, r * math.sin(2 * math.pi * i / n)) for i in range(n)]; m.loft([R(1.92, .92), R(1.9, .6)], 9, S, inside=True, smooth=False); m.poly(R(1.91, .72), 25, WATER, (0, 1, 0)); m.lathe([(.5, .3), (.45, .8), (.22, 1.0), (.2, 1.6), (.3, 1.75), (.95, 2.0), (1.0, 2.12), (.85, 2.08), (.2, 1.98), (.16, 2.7), (.26, 2.8), (.45, 2.92), (.48, 3.0), (.1, 2.98), (.1, 3.3), (.2, 3.45), (.12, 3.65), (.02, 3.8)], sg(12), 9, S)
    if hi(): [m.tube([(.95 * math.cos(a), 2.1, .95 * math.sin(a)), (1.2 * math.cos(a), 1.9, 1.2 * math.sin(a)), (1.4 * math.cos(a), .72, 1.4 * math.sin(a))], .035, 4, 25, C(25, '#a9c6cc'), .06) for a in (.78, 2.35, 3.92, 5.5)]
@piece('fountain_wall')
def fw(m):
    S = C(9, '#c9bb9c'); face(m, (1.5, .1), (-1.5, .1), 2.6, 9, S, [H(1.5, .7, 1.3, 1.7, 'S', .15)]); m.box((0, 1.3, -.15), (3, 2.6, .5), 9, S, 'xXzY'); band(m, -1.5, -.4, 1.5, .1, 2.6, .22, .12, 9, S); m.poly(((-1.5, 2.8, .1), (1.5, 2.8, .1), (0, 3.4, .1)), 9, S, (0, 0, 1)); m.poly(((-1.5, 2.8, -.4), (1.5, 2.8, -.4), (0, 3.4, -.4)), 9, S, (0, 0, -1)); [m.quad((s * 1.5, 2.8, .1), (0, 3.4, .1), (0, 3.4, -.4), (s * 1.5, 2.8, -.4), 9, S, (s, 1, 0)) for s in (-1, 1)]
    m.box((0, .35, 1.32), (2.4, .7, .2), 9, S); [m.box((s * 1.1, .35, .66), (.2, .7, 1.2), 9, S) for s in (-1, 1)]; m.quad((-1, .55, .1), (1, .55, .1), (1, .55, 1.25), (-1, .55, 1.25), 25, WATER, (0, 1, 0)); ball(m, 0, 1.45, -.12, .2, 9, S); m.tube([(0, 1.42, 0), (0, 1.35, .35), (0, .95, .6), (0, .55, .68)], .035, 5, 25, C(25, '#a9c6cc'))
@piece('fountain_kiosk')
def fk(m):
    S = C(9, '#d3c6a8'); m.lathe([(2.3, 0), (2.3, .3)], 8, 9, S, smooth=False); ngon(m, 0, 0, 1.75, 8, .3, 3.0, 9, S, lambda i: [H(.67, 1.0, .85, 1.6, 'P', .1)] if i % 2 == 0 else [H(.67, .5, .7, 1.5, 'S', .08)]); m.lathe([(1.75, 3.3), (2.7, 3.55), (2.7, 3.7), (1.6, 4.05)], 8, 1, LEAD, smooth=False); dome(m, 0, 0, 1.6, 4.0, 1.3, 1, LEAD, 14, .8, 4)
    [m.box((1.95 * math.sin(a), .55, 1.95 * math.cos(a)), (.8, .5, .5) if abs(math.cos(a)) > .5 else (.5, .5, .8), 9, S) for a in (0, math.pi / 2, math.pi, -math.pi / 2)]; [m.tube([(1.62 * math.sin(a), 1.15, 1.62 * math.cos(a)), (1.85 * math.sin(a), 1.12, 1.85 * math.cos(a)), (1.93 * math.sin(a), .85, 1.93 * math.cos(a))], .03, 4, 27) for a in (0, math.pi / 2, math.pi, -math.pi / 2)]
