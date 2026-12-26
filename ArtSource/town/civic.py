"""Public buildings: halls, churches, mosques, towers, walls, sheds, far rows, mills."""
from townlib import *
from houses import *
from types import SimpleNamespace as N
WD = T(12, '#5a4230')
ST = dict(
    iberian=N(w=(3, T(3, '#f5efe0')), s=(9, T(9, '#dccfb4')), r=(0, T(0, '#c5683c')), k=.42, sh='arch', leaf=T(12, '#2f6a4a'), shut=None, a=(5, T(5, '#e0a126')), top='hip', win=dict(t=.16, nh=3), low=(3, T(3, '#f5efe0'))),
    italian=N(w=(5, T(5, '#dca868')), s=(9, T(9, '#ebe3d2')), r=(0, T(0, '#b06a45')), k=.36, sh='arch', leaf=T(12, '#4c3423'), shut=T(12, '#2f5c43'), a=(9, T(9, '#ebe3d2')), top='hip', win=dict(t=.18, nh=3, hood=True), low=(9, T(9, '#cdb893'))),
    french=N(w=(9, T(9, '#dacdae')), s=(9, T(9, '#e8dec6')), r=(1, T(1, '#5a6370')), k=1.1, sh='seg', leaf=T(12, '#39566b'), shut=T(12, '#6d8aa0'), a=(9, T(9, '#e8dec6')), top='hip', win=dict(t=.18, nh=4), low=(9, T(9, '#cabd9e'))),
    english=N(w=(3, T(3, '#efe5cd')), s=(9, T(9, '#c9bda0')), r=(1, T(1, '#6a6258')), k=1.0, sh='rect', leaf=T(12, '#4a3524'), shut=None, a=(12, T(12, '#2e241c')), top='gable', win=dict(nh=3, nv=3, sill=False, dp=.1), low=(10, T(10, '#96543f')), timber=T(12, '#2e241c')),
    hanse=N(w=(10, T(10, '#a04b37')), s=(9, T(9, '#e6dcc6')), r=(0, T(0, '#a84a30')), k=1.4, sh='seg', leaf=T(12, '#2f5a45'), shut=None, a=(9, T(9, '#e6dcc6')), top='step', win=dict(nh=4, frame=T(3, '#f2ecdf')), low=(10, T(10, '#8a4030'))),
    nordic=N(w=(11, T(11, '#8c2a1e')), s=(12, T(12, '#e9e3d4')), r=(31, T(31, '#6b6257')), k=1.1, sh='rect', leaf=T(12, '#2f5a4a'), shut=None, a=(12, T(12, '#e9e3d4')), top='gable', win=dict(t=.14, nh=3), low=(7, W)),
    maghreb=N(w=(3, T(3, '#f7f2e6')), s=(9, T(9, '#d9c49a')), r=(0, T(0, '#3f8a63')), k=.5, sh='horse', leaf=T(12, '#2d6c86'), shut=None, a=(5, T(5, '#2c6f8f')), top='flat', win=dict(t=.13, nh=2, lattice=T(12, '#6b4527'), sill=False), low=(3, T(3, '#f7f2e6'))),
    ottoman=N(w=(11, T(11, '#a34a33')), s=(9, T(9, '#d8ccb0')), r=(0, T(0, '#a8603e')), k=.36, sh='rect', leaf=T(12, '#5f3d24'), shut=None, a=(12, T(12, '#e4dac4')), top='hip', win=dict(t=.12, nh=3, sill=False), low=(7, T(7, '#a89a80'))),
    aegean=N(w=(3, T(3, '#fbf9f4')), s=(3, T(3, '#f2ede2')), r=(0, T(0, '#b8704a')), k=.4, sh='arch', leaf=T(12, '#2467b0'), shut=T(12, '#2f7fc0'), a=(5, T(5, '#3a7fc0')), top='flat', win=dict(t=.12, nh=2), low=(3, T(3, '#fbf9f4'))))
LEAD = (26, (1, 1, 1)); COPPER = (25, T(25, '#5f9482')); GREEN = (0, T(0, '#2f7f5c'))
def top(b, s, w, d, y, cx=0, cz=0, kind=None, over=.55, axis=None):
    kind = kind or s.top; ax = axis or ('x' if w >= d else 'z'); m = min(w, d); h = m * s.k / 2
    if kind == 'hip': b.hiproof(w, d, y, h, over, *s.r, cx=cx, cz=cz, rafters=0)
    elif kind in ('gable', 'step'):
        h = m * (.5 if kind == 'gable' else .7); x0, x1, z0, z1 = cx - w / 2, cx + w / 2, cz - d / 2, cz + d / 2; st = kind == 'step'; b.roof(x0 + (.35 if st and ax == 'x' else 0), x1 - (.35 if st and ax == 'x' else 0), z0 + (.35 if st and ax == 'z' else 0), z1 - (.35 if st and ax == 'z' else 0), y, h * (.95 if st else 1), 0 if st else .4, .35, *s.r, axis=ax, wall=s.w)
        for k in ((0, 2) if ax == 'z' else (1, 3)):
            with b.on(k, w, d, 0, cx, cz):
                if st: stepgable(b, m, y, h, max(4, int(m / 1.6)), s.w, s.s)
                else: mw(b, 0, y + .5, 1.2, 1.3, trim=s.a, nh=3); timber_gable(b, m, y, h, s) if hasattr(s, 'timber') else None
    else:
        b.poly([(cx - w / 2, y, cz - d / 2), (cx + w / 2, y, cz - d / 2), (cx + w / 2, y, cz + d / 2), (cx - w / 2, y, cz + d / 2)], 3, T(3, '#e0d2b4'), (0, 1, 0))
        for k in range(4):
            L = w if k % 2 == 0 else d
            with b.on(k, w, d, 0, cx, cz): b.box((0, y + .35, -.15), (L, .7, .3), *s.w, 'zZY'); b.band(L, y - .06, y + .1, .08, *s.s); s is ST['maghreb'] and b.crenel(L, y + .7, -.15, *s.w, w=.6, g=.4, h=.7, t=.28, kind='step')
def timber_gable(b, w, y, h, s):
    lt = dict(layer=12, tint=s.timber); [(b.strip((q * w / 2, y), (0, y + h), .28, .3, **lt, big=True), b.strip((q * w * .3, y), (q * w * .3, y + h * .4), .16, **lt)) for q in (-1, 1)]; b.strip((-w * .3, y + h * .4), (w * .3, y + h * .4), .16, **lt); b.strip((0, y + h * .4), (0, y + h), .16, **lt)
def block(b, s, w, d, hs, cx=0, cz=0, bay=2.8, doors=((0, 0),), arc=(), roof=None, y0=0, dw=1.7, bal=None, quoins=True, over=.55, ax=None, small=False):
    """Storeys hs over a plan w x d. doors: (side, place 0..1 from left, 0 = middle). arc: sides with an open arcade on the ground floor."""
    b.stone = s.s; y = y0
    for f, h in enumerate(hs):
        lay = s.low if f == 0 else s.w; tm = hasattr(s, 'timber') and f > 0
        for k in range(4):
            L = w if k % 2 == 0 else d; n = max(1, round(L / bay)); n += (n % 2 == 0) if any(q[0] == k for q in doors) and f == 0 else 0; xs = spread(L, n, .3)
            with b.on(k, w, d, 0, cx, cz):
                if f == 0 and k in arc: b.face(L, h, *lay, [Op(x=x, y=y, w=L / n - .7, h=h - .6, k='open', sh=s.sh if s.sh in ('arch', 'horse') else 'arch', dp=.55, t=.2, trim=s.s) for x in xs], y=y); continue
                ops = []
                for x in xs:
                    if f == 0 and any(q[0] == k and abs(x - q[1] * L / 2) < L / n / 2 for q in doors): o = door(x, dw, min(h - .5, dw * 1.75), sh=s.sh if s.sh != 'rect' else 'seg', leaf=s.leaf, t=.28, trim=s.s, y=y); ops.append(o); b.lamp(x - dw / 2 - .7, y + 2.6, .02); b.lamp(x + dw / 2 + .7, y + 2.6, .02)
                    else: hh = h * (.4 if f == 0 or small else .56); ops.append(win(x, y + h * (.36 if f == 0 or small else .2), min(1.15, L / n * .45), hh, sh=s.sh, trim=s.a, shut=s.shut if f else None, grille=f == 0 and s.sh != 'horse' and k == 0, bal=bal if (f == 1 and k == 0 and abs(x) < .1) else None, **s.win))
                b.face(L, h, *lay, ops, y=y)
                if tm: timber(b, L, y, h, ops, s.timber, 'stud' if f % 2 else 'x')
                elif f: b.band(L, y - .12, y + .1, .1, *s.s, big=True)
                if f == len(hs) - 1: b.band(L, y + h - .3, y + h, .16, *s.a, big=True)
                if quoins and not tm and s.sh != 'horse' and s.w[0] in (3, 5, 11): b.strip((L / 2 - .22, y), (L / 2 - .22, y + h), .44, .07, *s.s, big=True); b.strip((-L / 2 + .22, y), (-L / 2 + .22, y + h), .44, .07, *s.s, big=True)
        y += h
    if arc:   # inner walls and ceiling of the arcade
        h = hs[0]; b.box((cx, y0 + h - .1, cz), (w - .6, .2, d - .6), 12, WD, 'y', .4)
        g = 2.6; iw, id_ = w - (g if 1 in arc else .1) - (g if 3 in arc else .1), d - (g if 0 in arc else .1) - (g if 2 in arc else .1); ix, iz = cx + ((g if 3 in arc else 0) - (g if 1 in arc else 0)) / 2, cz + ((g if 2 in arc else 0) - (g if 0 in arc else 0)) / 2
        if len(arc) < 4:
            for k in arc:
                L = iw if k % 2 == 0 else id_
                with b.on(k, iw, id_, 0, ix, iz): b.face(L, h, *mul2(s.low, .85), [door(x, 1.4, 2.6, sh=s.sh if s.sh != 'rect' else 'seg', leaf=s.leaf, t=.15) for x in spread(L, max(1, int(L / 4)))], y=y0)
    if roof != 'none': top(b, s, w, d, y, cx, cz, roof, over, ax)
    return y
def mul2(l, k): return (l[0], mul(l[1], k))
def tower(b, s, x, z, w, levels, y=0, wall=None, sh=None, bell=1, clock=False, buttress=False, pil=True):
    """Square tower; the last level is the belfry."""
    wall = wall or s.w; sh = sh or s.sh
    for f, h in enumerate(levels):
        last = f >= len(levels) - bell
        for k in range(4):
            with b.on(k, w, w, 0, x, z):
                ops = [Op(x=u, y=y + h * .18, w=min(1.7, w / 2 * .62), h=h * .64, k='open', sh=sh, dp=.6, t=.18, trim=s.s) for u in (spread(w, 2, .5) if w > 3.4 else [0])] if last else [win(0, y + h * .4, w * .16, h * .34, sh=sh, t=.14, trim=s.s, nh=2, sill=False)] if (f or k != 0) else []
                b.face(w, h, *wall, ops, y=y); b.band(w + .24, y + h - .3, y + h + .05, .2, *s.s, big=True, mask=.95)
                if pil: [b.strip((q * (w / 2 - w * .07), y), (q * (w / 2 - w * .07), y + h), w * .14, .12, *(s.s if s.w[0] != 10 else wall), big=True) for q in (-1, 1)]
                if clock and f == len(levels) - 1 - bell: c = [(1.0 * math.cos(a), y + h * .72 + 1.0 * math.sin(a), .16) for a in (math.pi * 2 * i / 12 for i in range(12))]; b.poly(c, 5, T(5, '#e9dfc4'), (0, 0, 1)); b.strip((0, y + h * .72), (0, y + h * .72 + .75), .08, .05, 26, IRON, .16); b.strip((0, y + h * .72), (.5, y + h * .72 - .2), .08, .05, 26, IRON, .16)
        if last and not b.lod: b.box((x, y + .05, z), (w - .8, .1, w - .8), 13, W, 'Y', .5); b.lathe([(.62, 0), (.5, .2), (.36, .8), (.2, 1.0), (0, 1.05)], 8, 27, T(27, '#8a6a3a'), (x, y + h * .42, z)); b.box((x, y + h * .42 + 1.15, z), (w - .6, .2, .2), 12, WD)
        y += h
    return y
def buttress(b, L, h, n, lt, z=0, d=1.1, w=.7):
    for x in [-L / 2 + L * i / n for i in range(n + 1)]: b.box((x, h * .36, z + d / 2), (w, h * .72, d), *lt, 'xXZ'); b.poly([(x - w / 2, h * .72, z + d), (x + w / 2, h * .72, z + d), (x + w / 2, h * .9, z), (x - w / 2, h * .9, z)], *lt, (0, 1, 1)); [b.poly([(x + q * w / 2, h * .72, z + d), (x + q * w / 2, h * .9, z), (x + q * w / 2, h * .72, z)], *lt, (q, 0, 0)) for q in (-1, 1)]
def rose(b, y, r, z, lt):
    c = lambda q, n=16, zz=0: [(q * math.cos(2 * math.pi * i / n), y + q * math.sin(2 * math.pi * i / n), zz) for i in range(n)]
    b.poly(c(r, 16, z + .03), 24, (.62, .5, .5), (0, 0, 1))
    if b.lod: return
    b.loft([c(r, 16, z), c(r * 1.02, 16, z + .22), c(r * 1.22, 16, z + .22), c(r * 1.24, 16, z)], *lt, smooth=False); b.loft([c(r * .3, 8, z + .1), c(r * .38, 8, z + .1)], *lt); [b.strip((r * .36 * math.cos(a), y + r * .36 * math.sin(a)), (r * math.cos(a), y + r * math.sin(a)), .1, .06, *lt, z=z + .04) for a in (math.pi / 6 * i for i in range(12))]
def nave(b, s, w, d, h, rh, cx, cz, sh, n, wall=None, but=False, roof=None, clere=None, door_=False, wn=None):
    wall = wall or s.w
    for k in range(4):
        L = w if k % 2 == 0 else d
        with b.on(k, w, d, 0, cx, cz):
            ops = [win(x, h * .3, min(1.5, L / n * .4), h * .52, sh=sh, t=.2, trim=s.s, nh=5, nv=2, sill=None) for x in spread(L, n, .6)] if k % 2 else []
            b.face(L, h, *wall, ops); b.band(L, h - .4, h, .22, *s.s, big=True); b.band(L, .5, .8, .15, *s.s)
            if but and k % 2: buttress(b, L - .6, h, n, mul2(wall, 1.05))
    b.roof(cx - w / 2, cx + w / 2, cz - d / 2, cz + d / 2, h, rh, .15, .4, *(roof or s.r), axis='z', wall=wall)
def portal(b, s, x, w, h, z=0, sh=None, steps=3):
    sh = sh or s.sh; o = door(x, w, h, sh=sh, leaf=s.leaf, y=0)
    b.shape(o, z + .05, 12, s.leaf, .9)
    for i in range(1 if b.lod else 3): b.around(Op(x=x, y=0, w=w + .5 * i, h=h + .25 * i, sh=sh), .25, .12 + .14 * i, *mul2(s.s, 1 - .08 * i), z=z)
    b.strip((x, 0), (x, h * .9), .05, .03, 26, IRON, z + .05); [b.box((x, .15 * (steps - i) / 2, z + .4 + .35 * i), (w + 2 + .5 * i, .15 * (steps - i), .5 + .35 * i), 9, W, 'xXYZ') for i in range(steps)]; b.lamp(x - w / 2 - 1.1, 2.8, z + .3, 1.2); b.lamp(x + w / 2 + 1.1, 2.8, z + .3, 1.2); b.door = b.wp(x, 0, z + .3)
def minaret(b, x, z, h, r, y=0, lt=None):
    n = 7 if b.lod else 12; lt = lt or (9, T(9, '#e2d9c4')); b.lathe([(r * 1.7, 0), (r * 1.7, h * .13), (r, h * .2)], n, *lt, at=(x, y, z)); b.lathe([(r, h * .2), (r * .94, h * .55), (r * 1.7, h * .59), (r * 1.7, h * .625), (r * .85, h * .625), (r * .8, h * .8)], n, *lt, at=(x, y, z), smooth=False); b.lathe([(r * .95, h * .8), (0, h)], n, *LEAD, at=(x, y, z)); b.lathe([(r * .8, h * .78), (r * 1.02, h * .8)], n, *lt, at=(x, y, z))
    if not b.lod: b.cyl((x, y + h - .1, z), .05, .03, 1.2, 5, 27); b.lathe([(0, -.15), (.15, 0), (0, .15)], 6, 27, W, (x, y + h + .4, z)); [b.box((x + r * 1.62 * math.cos(a), y + h * .645, z + r * 1.62 * math.sin(a)), (.12, h * .035, .12), *lt, 'xXzZY') for a in (math.pi * 2 * i / 10 for i in range(10))]; [b.shape(Op(x=0, y=h * .63, w=.6, h=1.6, sh='arch'), 0, 12, WD) for _ in ()]
# ---------------------------------------------------------------- churches
def church(b, st, w, d, h):
    s = ST[st]; b.stone = s.s; z = d / 2
    if st in ('maghreb', 'ottoman'):
        q = w * .9
        if st == 'maghreb':
            block(b, s, w, d * .6, [5.6], cz=-d * .2, bay=3.2, doors=(), small=True); b.dome(0, 6.2, -d * .2, w * .24, 5, T(5, '#f3ecdc'), drum=1.2, dw=s.w, point=.12); [b.dome(e * w * .33, 5.9, -d * .2 + g * d * .16, 1.15, *s.w, n=10) for e in (-1, 1) for g in (-1, 1)]
            for k in (0, 1, 3):
                L = w if k == 0 else d * .4
                with b.on(k, w, d * .4, 0, 0, d * .3):
                    b.face(L, 4.2, *s.w, [Op(x=x, y=.0, w=1.9, h=3.1, k='open', sh='horse', dp=.4, t=.16, trim=s.a) for x in spread(L, 4 if k == 0 else 2, .5) if not (k == 0 and abs(x) < 2)]); b.crenel(L, 4.2, -.2, *s.w, w=.6, g=.4, h=.7, t=.3, kind='step')
                    if k == 0: portal(b, s, 0, 2.0, 3.6, .02); b.strip((-1.9, 0), (-1.9, 4.6), .35, .12, *s.a); b.strip((1.9, 0), (1.9, 4.6), .35, .12, *s.a); b.strip((-2.1, 4.5), (2.1, 4.5), .4, .12, *s.a, ends=True)
            maghreb_minaret(b, -w / 2 + 2, -d / 2 + 2, 3.6, h * .95); b.well(0, d * .28)
        else:
            H = 7.0; block(b, s, w, w, [H], cz=-d * .5 + w / 2, bay=3.4, doors=(), roof='none', small=True) if False else None
            sq = N(**{**s.__dict__, 'w': (9, T(9, '#dccfb4')), 'low': (9, T(9, '#dccfb4')), 'sh': 'arch', 'top': 'flat', 'a': (9, T(9, '#e8dfca'))}); cz = -d / 2 + w / 2; block(b, sq, w, w, [H], cz=cz, bay=3.4, doors=(), small=True, quoins=False); b.dome(0, H + .3, cz, w * .4, *LEAD, n=18, drum=1.6, dw=sq.w, ribs=12, h=.85); [b.dome(e * w * .38, H + .3, cz + g * w * .38, 1.0, *LEAD, n=8, h=.9) for e in (-1, 1) for g in (-1, 1)]
            p = z - 4.6
            with b.at(move(0, 0, p + 4)): b.face(w, 5, *sq.w, [Op(x=x, y=0, w=w / 4 - .8, h=4.0, k='open', sh='arch', dp=.5, t=.2, trim=(9, T(9, '#c08a70'))) for x in spread(w, 4)]); b.band(w, 4.7, 5.05, .2, *s.s, big=True)
            [b.poly([(e * w / 2, 0, p), (e * w / 2, 0, p + 4), (e * w / 2, 5, p + 4), (e * w / 2, 5, p)], *sq.w, (e, 0, 0)) for e in (-1, 1)]; b.poly([(-w / 2, 5, p), (w / 2, 5, p), (w / 2, 5, p + 4), (-w / 2, 5, p + 4)], *LEAD, (0, 1, 0)); [b.dome(x, 5, p + 2, w / 8 - .25, *LEAD, n=10, h=.8) for x in spread(w, 4)]
            with b.at(move(0, 0, p + .1)): portal(b, sq, 0, 1.7, 3.4, 0, 'arch', 1)
            minaret(b, w / 2 + .2, p - .2, h * 1.02, 1.0)
        return
    if st == 'aegean':
        nz = -2.5; block(b, s, w * .8, d * .62, [5.2], cz=nz, bay=3.6, doors=(), small=True, quoins=False, roof='none'); b.vault(w * .8, d * .62, 5.2, 2.4, *s.w, cz=nz)
        with b.at(move(0, 0, nz) @ rotY(90)): b.vault(4.5, w, 5.0, 2.8, *s.w); b.box((0, 2.5, 0), (4.5, 5, w), *s.w, 'xXzZ')
        b.dome(0, 7.3, nz, 2.7, 5, T(5, '#2f78bd'), n=16, drum=1.9, dw=s.w); 
        with b.at(move(0, 0, nz + d * .31)):
            portal(b, s, 0, 1.6, 3.1, 0, 'arch', 2); b.box((0, 8.2, -.4), (3.6, 2.8, .7), *s.w, 'xXzZY'); [b.shape(Op(x=x, y=7.4, w=.9, h=1.7, sh='arch'), -.03, 12, T(12, '#20344a')) for x in (-.8, .8)]; b.poly([(-1.9, 9.6, -.05), (1.9, 9.6, -.05), (0, 10.6, -.05)], *s.w, (0, 0, 1)); b.box((0, 11.1, -.4), (.1, 1.0, .1), 26); b.box((0, 11.25, -.4), (.6, .1, .1), 26); rose(b, 5.4, .5, 0, s.a)
        b.dome(0, 0, nz - d * .31, 2.1, *s.w, h=2.0, fin=False); y = tower(b, s, w * .42, z - 3.2, 2.9, [5, 4, 3.4], bell=2, sh='arch'); b.dome(w * .42, y, z - 3.2, 1.35, 5, T(5, '#2f78bd'), n=12); b.pot(-2.2, 0, nz + d * .31 + 1.2, 1.4); b.vine(-w * .4 + 1, .1, 4, 1.6, z=nz + d * .31 + .06, fl='#cf2f86'); return
    if st == 'nordic':
        body = (12, T(12, '#3a281b')); s = N(**{**s.__dict__, 'w': body, 'a': (12, T(12, '#b5772e')), 's': (12, T(12, '#5a3d26')), 'leaf': T(12, '#8c2a1e')}); b.stone = s.s
        for ww, dd, y0, hh, rh in ((w, d * .8, .4, 2.6, 1.6), (w * .68, d * .66, 2.4, 4.4, 3.6), (w * .36, w * .36, 8.8, 2.4, 3.0)):
            for k in range(4):
                L = ww if k % 2 == 0 else dd
                with b.on(k, ww, dd, 0, 0, -1): b.face(L, hh, *body, [win(x, y0 + hh * .5, .5, hh * .3, sh='arch', sill=False, t=.1, trim=s.a) for x in spread(L, max(1, int(L / 2.6)), .5)] if y0 > 1 else [], y=y0); b.strip((-L / 2 + .1, y0), (-L / 2 + .1, y0 + hh), .22, .08, *s.s, big=True); b.strip((L / 2 - .1, y0), (L / 2 - .1, y0 + hh), .22, .08, *s.s, big=True)
            if ww < w and dd > ww + 1 or ww == w: b.roof(-ww / 2, ww / 2, -1 - dd / 2, -1 + dd / 2, y0 + hh, ww * .5 if ww < w else rh * 2.1, .5, .55, *s.r, axis='z', wall=body)
            else: b.spire(0, y0 + hh, -1, ww + 1.2, 7.5, *s.r)
        with b.at(move(0, 0, -1 + d * .4)): portal(b, s, 0, 1.5, 2.9, .05, 'arch', 2)
        for g, yy, ww in ((d * .33 - 1, 6.8 + w * .34, 0), (-d * .33 - 1, 6.8 + w * .34, 0)): e = 1 if g > 0 else -1; b.beam((0, yy - .3, g + e * .4), (0, yy + 1.2, g + e * 1.3), .22, .3, 12, T(12, '#5a3d26')); b.beam((0, yy + 1.2, g + e * 1.3), (0, yy + 1.5, g + e * .9), .16, .2, 12, T(12, '#5a3d26'))
        for k in range(4):
            with b.on(k, w, d * .8, 0, 0, -1): b.face(w if k % 2 == 0 else d * .8, .4, 7, W)
        return
    gothic = st in ('french', 'english', 'hanse'); wl = {'english': (8, T(8, '#b7ad97')), 'french': (9, T(9, '#d6c9ab'))}.get(st, s.w); sh = 'point' if gothic else 'arch'; nw = w - 1.6 if gothic else w; nh = 8.5 if gothic else 8; tw = 4.6; tz = z - tw / 2; nd = d - tw + .4
    nave(b, s, nw, nd, nh, nw * (.75 if st == 'hanse' else .62 if gothic else .24), 0, -tw / 2 + .2, sh, 4, wl, gothic)
    b.lathe([(nw * .32, 0), (nw * .32, nh * .8)], 8, *wl, at=(0, 0, -d / 2 + .2), smooth=False); b.lathe([(nw * .36, nh * .8), (.05, nh * 1.15)], 8, *s.r, at=(0, 0, -d / 2 + .2), smooth=False)
    tx = 0 if st in ('hanse', 'english', 'french') else -w / 2 + tw / 2 - .2; lv = [nh * .55, nh * .55, nh * .45, 4.2] if gothic else [nh * .6, nh * .6, 4.4]; y = tower(b, s, tx, tz if tx == 0 else tz - 1.0, tw, lv, wall=wl, sh=sh, clock=True, pil=st != 'english')
    zz = tz if tx == 0 else tz - 1.0
    if st == 'hanse': b.spire(tx, y, zz, tw + .5, 11, *COPPER)
    elif st == 'french': b.spire(tx, y, zz, tw + .5, 9, *s.r); [b.spire(tx + e * (tw / 2 - .3), y, zz + g * (tw / 2 - .3), .8, 2.4, *s.s, fin=False) for e in (-1, 1) for g in (-1, 1)]
    elif st == 'english': [b.on(k, tw, tw, 0, tx, zz).__enter__().crenel(tw, y, -.2, *wl, w=.7, g=.5, h=.9, t=.4) or b.M.pop() for k in range(4)]; [b.spire(tx + e * (tw / 2 - .3), y + .6, zz + g * (tw / 2 - .3), .75, 2.6, *s.s) or b.box((tx + e * (tw / 2 - .3), y + .3, zz + g * (tw / 2 - .3)), (.75, 1.0, .75), *wl) for e in (-1, 1) for g in (-1, 1)]; b.hiproof(tw - .6, tw - .6, y, 1.0, 0, *LEAD, cx=tx, cz=zz)
    elif st == 'iberian': b.lathe([(tw * .42, 0), (tw * .42, 1.2), (tw * .36, 1.9), (tw * .22, 2.6), (0, 3.0)], 8, *s.r, at=(tx, y, zz), smooth=False); [b.spire(tx + e * (tw / 2 - .35), y, zz + g * (tw / 2 - .35), .7, 1.5, *s.s, fin=False) for e in (-1, 1) for g in (-1, 1)]
    else: b.spire(tx, y, zz, tw + .5, 5, *s.r)
    with b.at(move(0, 0, z + .02 if tx == 0 else z - tw + .22)):
        portal(b, s, 0 if tx == 0 else tw / 2 - .4, 2.0, 3.8, 0, 'point' if gothic else 'arch')
        if tx: rose(b, 6.2, 1.0, 0, s.s); b.strip((tw / 2 - 3.4, 4.6), (tw / 2 + 2.4, 4.6), .3, .15, *s.s)
        elif st != 'english': rose(b, 6.4, 1.1, 0, s.s)
def maghreb_minaret(b, x, z, w, h):
    s = ST['maghreb']; tl = T(5, '#2f8a6a'); wl = (9, T(9, '#dfc394')); H = h * .78
    for k in range(4):
        with b.on(k, w, w, 0, x, z):
            b.face(w, H, *wl, [win(0, H * .28, w * .2, H * .09, sh='horse', sill=False, t=.12, trim=s.s), win(0, H * .5, w * .2, H * .09, sh='horse', sill=False, t=.12, trim=s.s)]); b.strip((-w / 2 + .25, H * .2), (-w / 2 + .25, H * .95), .16, .06, *s.s); b.strip((w / 2 - .25, H * .2), (w / 2 - .25, H * .95), .16, .06, *s.s); b.band(w, H * .87, H * .93, .06, 5, tl, big=True); b.band(w * .8, H * .64, H * .645 + .1, .08, *s.s)
            n = 3
            for r in range(3):
                for u in spread(w * .74, n): b.around(Op(x=u, y=H * .66 + r * H * .062, w=w * .74 / n - .12, h=H * .06, sh='horse'), .09, .06, *s.s)
            b.crenel(w, H, -.2, *wl, w=.7, g=.35, h=1.0, t=.4, kind='step')
    b.poly([(x - w / 2, H, z - w / 2), (x + w / 2, H, z - w / 2), (x + w / 2, H, z + w / 2), (x - w / 2, H, z + w / 2)], *wl, (0, 1, 0)); q = w * .48; hh = h * .15
    for k in range(4):
        with b.on(k, q, q, 0, x, z): b.face(q, hh, *wl, [win(0, H + hh * .3, q * .4, hh * .5, sh='horse', sill=False, t=.1, trim=s.a)], y=H); b.band(q, H + hh - .3, H + hh, .1, 5, tl, big=True)
    b.dome(x, H + hh, z, q * .48, *s.w, n=12, h=1.15, fin=False); [b.lathe([(0, -.3 * r), (.3 * r, 0), (0, .3 * r)], 7, 27, W, (x, H + hh + q * .55 + .35 + i * .62, z)) for i, r in enumerate((1.3, 1, .7))]; b.cyl((x, H + hh + q * .4, z), .05, .03, 2.6, 5, 26)
def cathedral(b, st, w, d, h):
    s = ST[st]; b.stone = s.s; z = d / 2
    if st == 'maghreb':
        sq = s; H = 7; md = d * .52; block(b, s, w, md, [H], cz=-d / 2 + md / 2, bay=4, doors=(), roof='none', small=True); mz = -d / 2 + md / 2
        for x in spread(w, 4): b.roof(x - w / 8 + .1, x + w / 8 - .1, mz - md / 2 + .3, mz + md / 2 - .3, H, 2.0, 0, .1, *GREEN, axis='z', wall=s.w)
        b.dome(0, H + 1.4, mz, 3.4, *s.w, n=16, drum=1.6, dw=s.w, point=.15)
        for k in (0, 1, 3):
            L = w if k == 0 else d - md
            with b.on(k, w, d - md, 0, 0, md / 2): n = 6 if k == 0 else 4; b.face(L, 5.2, *s.w, [Op(x=x, y=0, w=2.3, h=3.9, k='open', sh='horse', dp=.5, t=.2, trim=s.a if i % 2 else s.s) for i, x in enumerate(spread(L, n, .6)) if k or abs(x) > 2.5]); b.crenel(L, 5.2, -.25, *s.w, w=.7, g=.45, h=.9, t=.35, kind='step'); (k == 0) and (portal(b, s, 0, 2.8, 5.0, .3), b.box((0, 3.6, .05), (6.2, 7.2, .5), *s.w, 'xXZY'), b.strip((-2.7, 0), (-2.7, 6.6), .5, .12, *s.a, z=.3), b.strip((2.7, 0), (2.7, 6.6), .5, .12, *s.a, z=.3), b.strip((-2.95, 6.5), (2.95, 6.5), .5, .12, *s.a, z=.3, ends=True), b.crenel(6.2, 7.2, .05, *s.w, w=.7, g=.4, h=.9, t=.4, kind='step'))
            with b.on(k, w - 5, d - md - 2.5, 0, 0, md / 2 - 1.2): b.face(L - 5, 5.0, *s.w, [Op(x=x, y=0, w=1.9, h=3.8, k='open', sh='horse', dp=.3) for x in spread(L - 5, 4, .3)])
        b.poly([(-w / 2, 5.15, -d / 2 + md), (w / 2, 5.15, -d / 2 + md), (w / 2, 5.15, z), (-w / 2, 5.15, z)], *GREEN, (0, 1, 0)); maghreb_minaret(b, -w / 2 + 3.2, z - 3.4, 6.0, h); return
    if st == 'ottoman':
        sq = N(**{**s.__dict__, 'w': (9, T(9, '#ddd2b8')), 'low': (9, T(9, '#ddd2b8')), 'sh': 'arch', 'a': (9, T(9, '#eae2ce'))}); m = w; H = 11; cz = -d / 2 + m / 2; block(b, sq, m, m, [H * .5, H * .5], cz=cz, bay=3.6, doors=(), roof='none', small=True, quoins=False); b.box((0, H + .2, cz), (m, .4, m), *sq.w, 'xXYzZ'); R = m * .29
        b.box((0, H + 2, cz), (m * .62, 4, m * .62), *sq.w, 'xXYzZ'); b.dome(0, H + 3.8, cz, R, *LEAD, n=24, drum=2.2, dw=sq.w, ribs=16, h=.9)
        if not b.lod: [b.box((R * 1.05 * math.cos(a), H + 5, cz + R * 1.05 * math.sin(a)), (.5, 2.4, .5), *sq.w) for a in (math.pi * 2 * i / 12 for i in range(12))]
        for k in range(4):
            with b.on(k, m * .62, m * .62, 0, 0, cz): b.dome(0, H + .2, 0, R * .78, *LEAD, n=16, h=.92, fin=False, drum=1.0, dw=sq.w)
        [b.dome(e * m * .39, H + .2, cz + g * m * .39, 2.0, *LEAD, n=12, drum=1.2, dw=sq.w, h=.9) for e in (-1, 1) for g in (-1, 1)]; cd = d - m
        for k in (0, 1, 3):
            L = w if k == 0 else cd
            with b.on(k, w, cd, 0, 0, d / 2 - cd / 2): n = 7 if k == 0 else 4; b.face(L, 5.4, *sq.w, [Op(x=x, y=0, w=L / n - .8, h=4.2, k='open', sh='arch', dp=.5, t=.2, trim=(9, T(9, '#c08a70'))) for x in spread(L, n)]); b.band(L, 5.1, 5.45, .2, *s.s, big=True)
        b.poly([(-w / 2, 5.4, d / 2 - cd), (w / 2, 5.4, d / 2 - cd), (w / 2, 5.4, d / 2), (-w / 2, 5.4, d / 2)], *LEAD, (0, 1, 0)); [b.dome(x, 5.4, z - 2, 1.45, *LEAD, n=10, h=.8) for x in spread(w, 7)]; [b.dome(e * (w / 2 - 1.9), 5.4, z - 5.6 - 3.4 * i, 1.4, *LEAD, n=10, h=.8) for e in (-1, 1) for i in range(2)]
        with b.at(move(0, 0, z - .6)): portal(b, sq, 0, 2.6, 4.4, .1, 'arch')
        [minaret(b, e * (w / 2 - .4), g, h, 1.25) for e in (-1, 1) for g in (cz + m / 2 + .6, -d / 2 + .6)]; return
    if st == 'aegean':
        block(b, s, w * .8, d * .7, [7.5], cz=-3, bay=4, doors=(), small=True, quoins=False); 
        with b.at(move(0, 0, -3)): b.vault(7, d * .7, 7.5, 3.4, *s.w); b.box((0, 4.5, 0), (7, 6, d * .7 + .1), *s.w, 'xXzZ')
        with b.at(move(0, 0, -3) @ rotY(90)): b.vault(7, w * .8, 7.5, 3.4, *s.w)
        bl = (5, T(5, '#2f78bd')); b.dome(0, 10.2, -3, 4.3, *bl, n=20, drum=3.2, dw=s.w); [b.dome(e * w * .29, 7.9, -3 + g * d * .25, 1.9, *bl, n=12, drum=1.7, dw=s.w) for e in (-1, 1) for g in (-1, 1)]
        if not b.lod: [mw_at(b, 0, 10.6, -3, 4.42, a, s) for a in range(0, 360, 45)]
        with b.at(move(0, 0, -3 + d * .35)): portal(b, s, 0, 2.4, 4.6, .1, 'arch'); rose(b, 8.0, .9, .06, s.a)
        for e in (-1, 1): y = tower(b, s, e * w * .39, z - 3.4, 4.0, [7, 6, 4.6, 4.0], bell=2, sh='arch'); b.dome(e * w * .39, y, z - 3.4, 1.8, *bl, n=14)
        return
    if st == 'nordic':
        body = (12, T(12, '#4a2f1c')); s = N(**{**s.__dict__, 'w': body, 'a': (12, T(12, '#c4802c')), 's': (12, T(12, '#6b4628')), 'leaf': T(12, '#8c2a1e')}); b.stone = s.s; y = 0
        for ww, dd, y0, hh in ((w * .8, d * .85, .5, 3.6), (w * .56, d * .72, 6.2, 4.6), (w * .3, d * .5, 14.2, 2.6)):
            for k in range(4):
                L = ww if k % 2 == 0 else dd; n = max(2, int(L / 3))
                with b.on(k, ww, dd, 0, 0, -1): b.face(L, hh, *body, [win(x, y0 + hh * .45, .8, hh * .38, sh='arch', sill=False, t=.12, trim=s.a) for x in spread(L, n, .5) if not (k == 0 and y0 < 1 and abs(x) < 2.4)], y=y0); [b.strip((-L / 2 + L * i / n, y0), (-L / 2 + L * i / n, y0 + hh), .22, .1, *s.s) for i in range(n + 1)]; b.band(L, y0 + hh - .2, y0 + hh, .15, *s.a, big=True)
            b.roof(-ww / 2, ww / 2, -1 - dd / 2, -1 + dd / 2, y0 + hh, ww * (.55 if y0 < 1 else .6), .7, .7, *s.r, axis='z', wall=body, n=5)
            yy = y0 + hh + ww * (.55 if y0 < 1 else .6)
            for e in (-1, 1): g = -1 + e * (dd / 2 + .6); b.beam((0, yy - .4, g), (0, yy + 1.5, g + e * 1.5), .28, .4, 12, s.s[1]); b.beam((0, yy + 1.5, g + e * 1.5), (0, yy + 2.0, g + e * .9), .2, .26, 12, s.s[1])
        y = tower(b, s, 0, -1, 3.4, [2.6, 2.8], 18.4, sh='arch', pil=True); b.spire(0, y, -1, 4.8, 9, *s.r)
        with b.at(move(0, 0, -1 + d * .425)): portal(b, s, 0, 2.2, 3.6, .05, 'arch', 3); b.roof(-2.4, 2.4, 0, 2.6, 4.2, 2.2, .3, .3, *s.r, axis='z', wall=body); [b.box((q * 2.1, 2.1, 2.3), (.3, 4.2, .3), *s.s, 'xXzZ') for q in (-1, 1)]
        for k in range(4):
            with b.on(k, w * .8, d * .85, 0, 0, -1): b.face(w * .8 if k % 2 == 0 else d * .85, .5, 7, W)
        return
    if st == 'italian':
        wl = (9, T(9, '#efe8d9')); g = (9, T(9, '#5f7a6a')); s2 = N(**{**s.__dict__, 'w': wl}); nw, nh = w * .52, 15; nave(b, s2, w * .92, d * .72, 8.5, 3.2, 0, -2, 'arch', 6, wl); nave(b, s2, nw, d * .74, nh, 2.6, 0, -2, 'arch', 6, wl); b.dome(0, 14.5, -d * .22, 5.2, 0, T(0, '#b5623e'), n=20, drum=5.0, dw=wl, ribs=8, h=1.15); b.lathe([(1.1, 0), (1.1, 2.4), (0, 4)], 8, *wl, at=(0, 25.2, -d * .22), smooth=False); b.dome(0, 0, -d * .36 - 2, 4.5, *wl, h=2.4, fin=False)
        with b.at(move(0, 0, -2 + d * .37 + .01)):
            [b.band(nw, y, y + .35, .04, *g) for y in (1.6, 3.2, 4.8, 8.4, 10.2, 12.6)]; portal(b, s2, 0, 2.6, 5.2, .02, 'arch'); [b.shape(Op(x=e * 4, y=0, w=1.5, h=3.2, sh='arch'), .05, 12, s.leaf) or b.around(Op(x=e * 4, y=0, w=1.5, h=3.2, sh='arch'), .25, .15, *s.s) for e in (-1, 1)]; rose(b, 11.2, 1.7, .03, s.s); b.poly([(-nw / 2 - .5, nh, .2), (nw / 2 + .5, nh, .2), (0, nh + 4, .2)], *wl, (0, 0, 1)); b.poly([(-nw / 2 - .5, nh, -.3), (nw / 2 + .5, nh, -.3), (0, nh + 4, -.3)], *wl, (0, 0, -1)); b.box((0, nh, -.05), (nw + 1, .4, .7), *s.s); [b.strip((q * (nw / 2 + .5), nh), (0, nh + 4), .4, .3, *s.s, big=True) for q in (-1, 1)]
        y = tower(b, s2, w / 2 - 2.8, z - 3.2, 5.4, [h * .2] * 3 + [h * .13] * 2, wall=(10, T(10, '#b56a4c')), bell=2, sh='arch', clock=True); b.lathe([(2.2, 0), (2.2, 1.6)], 8, *wl, at=(w / 2 - 2.8, y, z - 3.2), smooth=False); b.spire(w / 2 - 2.8, y + 1.5, z - 3.2, 4.6, h * .13, 0, T(0, '#8f9a7a') if 0 else s.r[1]); return
    # gothic and iberian cathedrals
    ib = st == 'iberian'; wl = dict(iberian=(9, T(9, '#dccba6')), french=(9, T(9, '#d9ceb4')), english=(8, T(8, '#c2b89f')), hanse=(10, T(10, '#a04b37')))[st]; sh = 'arch' if ib else 'point'; rf = LEAD if st == 'english' else s.r; nw, nh = w * .46, 16 if not ib else 13; aw = w * .84; s2 = N(**{**s.__dict__, 'w': wl})
    nave(b, s2, aw, d * .8, nh * .55, 2.6 if st != 'hanse' else 1, 0, -2.5, sh, 6, wl, True, rf) if st != 'hanse' else None
    if st == 'hanse': nave(b, s2, aw, d * .82, 13, aw * .62, 0, -2.5, sh, 6, wl, True, rf)
    else: nave(b, s2, nw, d * .84, nh, nw * (.75 if not ib else .3), 0, -2, sh, 7, wl, False, rf); b.at(move(0, 0, -d * .12) @ rotY(90)).__enter__(); nave(b, s2, nw * .9, w * .96, nh, nw * (.68 if not ib else .28), 0, 0, sh, 1, wl, False, rf); b.M.pop()
    b.lathe([(nw * .5, 0), (nw * .5, nh * .85)], 10, *wl, at=(0, 0, -d * .42 - 1), smooth=False); b.lathe([(nw * .54, nh * .85), (.05, nh * 1.2)], 10, *rf, at=(0, 0, -d * .42 - 1), smooth=False)
    if not b.lod and st in ('french', 'english'):
        for e in (-1, 1):
            for i in range(5): zz = -2.5 - d * .33 + d * .66 * i / 4; b.beam((e * nw / 2, nh * .82, zz), (e * (aw / 2 + .8), nh * .5, zz), .45, .5, *wl); b.box((e * (aw / 2 + .8), nh * .3, zz), (.9, nh * .6, .8), *wl, 'xXzZ'); b.spire(e * (aw / 2 + .8), nh * .6, zz, .9, 2.2, *s.s, fin=False)
    tw = dict(iberian=6.6, french=6.2, english=5.6, hanse=7.0)[st]; tz = z - tw / 2 - .4; H = h * (.62 if st == 'hanse' else .74 if st == 'french' else .8)
    ts = [-1, 1] if st in ('french', 'hanse') else [-1] if ib else [-1, 1]; lv = [H * .3, H * .27, H * .2, H * .23]
    if st == 'english':
        cy = tower(b, s2, 0, -d * .12, 7.4, [nh + 5, 9, 9], wall=wl, sh=sh, bell=2); [b.on(k, 7.4, 7.4, 0, 0, -d * .12).__enter__().crenel(7.4, cy, -.25, *wl, w=.8, g=.55, h=1.1, t=.45) or b.M.pop() for k in range(4)]; [(b.box((e * 3.4, cy + .8, -d * .12 + g * 3.4), (1.1, 2, 1.1), *wl), b.spire(e * 3.4, cy + 1.8, -d * .12 + g * 3.4, 1.1, h - cy - 3.3, *s.s)) for e in (-1, 1) for g in (-1, 1)]; b.hiproof(6.6, 6.6, cy, 1.4, 0, *LEAD, cz=-d * .12); lv = [nh * .6, nh * .5, 6]
    for e in ts:
        x = e * (w / 2 - tw / 2 - (.6 if st != 'iberian' else 0)) * (1 if st != 'hanse' else .86); y = tower(b, s2, x, tz, tw, lv, wall=wl, sh=sh, bell=1 if st != 'hanse' else 2, clock=e == -1)
        if st == 'hanse': b.spire(x, y, tz, tw + .7, h - y - 1.4, *COPPER, n=8); [b.spire(x + a * (tw / 2 - .5), y, tz + g * (tw / 2 - .5), 1.2, 3.5, *COPPER, fin=False) for a in (-1, 1) for g in (-1, 1)]
        elif st == 'french': b.spire(x, y, tz, tw * .9, h - y - 1.4, *s.r, n=8) if e < 0 else b.hiproof(tw - 1, tw - 1, y, 2, 0, *s.r, cx=x, cz=tz); [b.spire(x + a * (tw / 2 - .5), y, tz + g * (tw / 2 - .5), 1.1, 3.6, *s.s, fin=False) for a in (-1, 1) for g in (-1, 1)]
        elif st == 'english': [b.spire(x + a * (tw / 2 - .5), y, tz + g * (tw / 2 - .5), 1.0, 4.0, *s.s) for a in (-1, 1) for g in (-1, 1)]; [b.on(k, tw, tw, 0, x, tz).__enter__().crenel(tw - 1.6, y, -.2, *wl, w=.7, g=.5, h=.9, t=.4) or b.M.pop() for k in range(4)]; b.hiproof(tw - .8, tw - .8, y, 1.0, 0, *LEAD, cx=x, cz=tz)
        else:
            q = tw * .62; y2 = tower(b, s2, x, tz, q, [h - y - 7], y, wall=wl, sh=sh); [b.on(k, tw, tw, 0, x, tz).__enter__().crenel(tw, y, -.25, *wl, w=.6, g=.4, h=1.1, t=.4, kind='point') or b.M.pop() for k in range(4)]; b.dome(x, y2, tz, q * .5, *wl, n=12, ribs=8, h=1.2); [b.spire(x + a * (tw / 2 - .4), y, tz + g * (tw / 2 - .4), .9, 3.0, *s.s) for a in (-1, 1) for g in (-1, 1)]; b.cyl((x, y2 + 3.2, tz), .05, .05, 2.0, 5, 26); b.lathe([(0, -.55), (.55, 0), (0, .55)], 8, 27, W, (x, y2 + 4, tz))
    with b.at(move(0, 0, -2 + d * .42 + .01) if st != 'hanse' else move(0, 0, -2.5 + d * .41 + .01)):
        nx = 1.2 if ib else 0; portal(b, s2, nx, 3.0, 6.0, .02, 'ogee' if ib else 'point', 4); rose(b, nh * .66 if st != 'hanse' else 10.5, 2.1 if st != 'hanse' else 1.6, .03, s.s)
        if ib: rope_portal(b, Op(x=nx, y=0, w=4.4, h=6.6, sh='arch'), s.s); [b.spire(e * nw * .47, nh, -.4, 1.0, 3.0, *s.s) for e in (-1, 1)]; b.crenel(nw, nh + .3, -.2, *s.s, w=.5, g=.4, h=.9, t=.3, kind='point')
    if ib: b.dome(0, nh, -d * .12, nw * .36, *s.r, n=12, drum=3, dw=wl, ribs=8)
    if st == 'french': b.spire(0, nh + nw * .7, -d * .12, 1.8, 13, *LEAD, n=8)
def mw_at(b, x, y, z, r, a, s):
    with b.at(move(x, 0, z) @ rotY(a) @ move(0, 0, r)): mw(b, 0, y + .3, .7, 2.0, sh='arch', trim=s.w)
# ---------------------------------------------------------------- others
def goods(b, L, z=.6, n=5):
    for i, x in enumerate(spread(L, n, .5)):
        k = int(b.rnd('gd', i) * 5)
        if b.door and abs(x - b.door[0]) < 1.6: continue
        if k == 0: b.barrel(x, z); b.barrel(x + .7, z); b.barrel(x + .35, z, .85)
        elif k == 1: b.crate(x, z, turn=10); b.crate(x + .8, z, turn=-6); b.crate(x + .35, z, .58, .6)
        elif k == 2: b.sack(x, z); b.sack(x + .55, z); b.sack(x + .27, z, .45)
        elif k == 3: b.logs(x, z - .2, 1.8, .9)
        else: b.bench(x, z - .1, 1.6)
def market(b, st, w, d, h):
    s = ST[st]; b.stone = s.s; b.poly([(-w / 2, .12, -d / 2), (w / 2, .12, -d / 2), (w / 2, .12, d / 2), (-w / 2, .12, d / 2)], 7, W, (0, 1, 0)); [b.on(k, w, d).__enter__().face(w if k % 2 == 0 else d, .12, 7, W) or b.M.pop() for k in range(4)]
    if st in ('english', 'french', 'nordic', 'hanse', 'ottoman'):   # timber hall on posts, some with an upper floor
        P = [(x, z) for x in spread(w - .4, 5) for z in (-d / 2 + .5, 0, d / 2 - .5)]; tm = getattr(s, 'timber', T(12, '#6b4d33')); hh = 4.0
        for x, z in P: b.box((x, hh / 2, z), (.36, hh, .36), 12, tm, 'xXzZ', low=.7); b.bx((x, .3, z), (.6, .5, .6), 7, W)
        for x, z in P:
            for q in (-1, 1): not b.lod and (b.beam((x, hh - 1.0, z), (x + q * .9, hh - .05, z), .16, .16, 12, tm))
        [b.beam((-w / 2, hh, z), (w / 2, hh, z), .32, .32, 12, tm) for z in (-d / 2 + .5, 0, d / 2 - .5)]; [b.beam((x, hh + .05, -d / 2), (x, hh + .05, d / 2), .28, .3, 12, tm) for x in spread(w - .4, 5)]
        if st in ('english', 'hanse', 'ottoman'):
            b.poly([(-w / 2, hh + .2, -d / 2), (w / 2, hh + .2, -d / 2), (w / 2, hh + .2, d / 2), (-w / 2, hh + .2, d / 2)], 13, W, (0, -1, 0), .4); s2 = N(**{**s.__dict__, 'low': s.w}); y = block(b, s2, w, d, [.01, 3.2] if False else [3.2], y0=hh + .2, doors=(), bay=2.6); (st == 'english') and [b.on(k, w, d).__enter__() and timber(b, w if k % 2 == 0 else d, hh + .2, 3.2, [], s.timber, 'stud') or b.M.pop() for k in range(4)]
            tx = 0; ty = y + min(w, d) * (.5 if st != 'ottoman' else .1)
            if st != 'ottoman': b.box((0, ty, 0), (2, 3.4, 2), *s.w, 'xXzZ'); b.spire(0, ty + 1.7, 0, 2.6, 3.2, *(s.r if st == 'english' else COPPER))
        else: b.roof(-w / 2, w / 2, -d / 2, d / 2, hh + .2, d * .5, .6, .8, *s.r, wall=(12, tm))
    else:   # vaulted loggia
        y = block(b, s, w, d, [4.8] + ([3.0] if st in ('italian', 'iberian') else []), arc=(0, 1, 2, 3), doors=(), bay=3.2)
        if st == 'maghreb': b.dome(0, y, 0, 2.6, 5, T(5, '#2f8a6a'), drum=.8, dw=s.w, n=14)
        if st == 'aegean': [b.dome(x, y, 0, 1.9, 5, T(5, '#2f78bd'), drum=.5, dw=s.w, n=12) for x in spread(w, 3)]
        if st in ('italian',): tower(b, s, 0, 0, 2.4, [1.2, 2.4], y + 1.2); b.spire(0, y + 4.8, 0, 2.8, 1.6, *s.r)
    c = ('#b8402c', '#2d5f94', '#c79a3e', '#3f7a52')
    for i, x in enumerate(spread(w - 1, 4)):
        for z in (d / 2 - 1.9, -d / 2 + 1.9):
            b.bx((x, .95, z), (2.4, .1, 1.1), 12, T(12, '#8a6a48')); [b.bx((x + q * 1.0, .5, z), (.12, .9, .9), 12, W, 'xXzZ') for q in (-1, 1)]
            for j in range(4): u = x - .85 + j * .56; b.bx((u, 1.1, z), (.46, .2, .8), 13, T(13, '#9a7a52')); [b.plant(u + (b.rnd('v', i, j, k, z) - .5) * .25, 1.17, z - .28 + k * .19, .11, .14, b.pick(('#c23b2a', '#e0a02a', '#6f9a3a', '#d8c7a0', '#8a3a5a', '#d87a2a'), 'mk', i, j, z), 4) for k in range(4)]
    for x in spread(w - 1, 4)[::2]: b.spots.append(b.wp(x, .12, d / 2 - 3.1) + [0, 0])
    b.awning(-w / 4, 3.1, d / 2 + .1, 3, 1.4, c[0]); b.awning(w / 4, 3.1, d / 2 + .1, 3, 1.4, c[1]); b.lamp(0, 3.0, d / 2 + .02); b.door = [0, .12, d / 2]; b.sign = [0, 3.8, d / 2 + .3]
def shipyard(b, st, w, d, h):
    """Open shed: posts and trusses, roof over the back part, timber stacks, ribs of a hull on the slip."""
    s = ST[st]; b.stone = s.s; tm = T(12, '#7a5a3c'); hh = 6.6; zs = [-d / 2 + .5 + (d * .72) * i / 4 for i in range(5)]; flat = st in ('maghreb', 'aegean')
    for z in zs:
        for q in (-1, 1): b.box((q * (w / 2 - .4), hh / 2, z), (.45, hh, .45), *((12, tm) if not flat else s.w), 'xXzZ', low=.7); not b.lod and b.beam((q * (w / 2 - .4), hh - 1.6, z), (q * (w / 2 - 2.2), hh, z), .22, .22, 12, tm)
        b.beam((-w / 2, hh, z), (w / 2, hh, z), .35, .4, 12, tm)
        if not b.lod: [b.beam((q * w * .25, hh + .1, z), (q * w * .06, hh + w * .2, z), .2, .2, 12, tm) for q in (-1, 1)]; b.beam((0, hh, z), (0, hh + w * .22, z), .24, .24, 12, tm)
    [b.beam((q * (w / 2 - .4), hh + .2, zs[0]), (q * (w / 2 - .4), hh + .2, zs[-1]), .35, .4, 12, tm) for q in (-1, 1)]; rh = w * (.24 if s.k < .5 else .4); r = s.r if st != 'maghreb' else (12, T(12, '#8a6a48')); b.roof(-w / 2, w / 2, zs[0] - .4, zs[-1] + .4, hh + .4, rh, .3, .7, *r, axis='z', n=5, sag=.12)
    with b.on(2, w, d): b.face(w, hh, *(s.w if st not in ('hanse',) else (12, T(12, '#5a4230'))), [win(x, 2, 1.2, 1.4, nh=2, t=.12, trim=(12, tm)) for x in spread(w, 4, 1)])
    with b.on(0, w, 1.0, 0, 0, -d / 2): b.face(w, hh, 12, T(12, '#6b5038'))
    b.poly([(-w / 2, hh, zs[0] - .3), (w / 2, hh, zs[0] - .3), (0, hh + rh, zs[0] - .3)], 12, T(12, '#6b5038'), (0, 0, -1)); b.poly([(-w / 2, hh, zs[0] - .3), (w / 2, hh, zs[0] - .3), (0, hh + rh, zs[0] - .3)], 12, T(12, '#6b5038'), (0, 0, 1))
    # hull in frame
    for q in (-1.6, 1.6): b.beam((q, .15, -d / 2 + 2), (q, .15, d / 2), .3, .3, 12, tm)
    b.beam((0, .75, -d / 2 + 4), (0, .75, d * .30), .4, .5, 12, T(12, '#9a7850')); L0, L1 = -d / 2 + 4, d * .30; n = 5 if b.lod else 13
    for i in range(n):
        t = (i + .5) / n; z = L0 + (L1 - L0) * t; bw = 3.3 * (math.sin(math.pi * min(1, .18 + t * .82 if t < .5 else (1 - t) * 1.45 + .12)) ** .6); H = 4.2 + 1.2 * (2 * t - 1) ** 2
        for q in (-1, 1): b.tube([(0, .95, z), (q * bw * .62, 1.25, z), (q * bw * .97, 2.3, z), (q * bw, 3.4, z), (q * bw * .9, H + .9, z)], .13, 4, 12, T(12, '#a5825a'), smooth=False)
    m = 4 if b.lod else 12
    for q in (-1, 1):   # lower planks already on
        ring = lambda t, k: (q * 3.36 * (math.sin(math.pi * min(1, .18 + t * .82 if t < .5 else (1 - t) * 1.45 + .12)) ** .6) * (.62, .97, 1.0)[k], (1.2, 2.3, 2.9)[k], L0 + (L1 - L0) * t)
        for i in range(m):
            for k in range(2): p = [ring((i + a + .4) / (m + .8), k + c) for a, c in ((0, 0), (1, 0), (1, 1), (0, 1))]; b.poly(p, 11, T(11, '#8d6a44'), (q, -.4, 0)); b.poly(p, 11, T(11, '#6d5238'), (-q, .4, 0))
    b.beam((0, .8, L1), (0, 5.2, L1 + 2.2), .35, .5, 12, T(12, '#9a7850')); b.beam((0, .8, L0), (0, 5.6, L0 - 1.0), .35, .5, 12, T(12, '#9a7850'))
    if not b.lod:
        for q in (-1, 1): [b.beam((q * 4.6, 0, z), (q * 3.1, 2.4, z), .16, .16, 12, tm) for z in (L0 + 3, 0, L1 - 3)]
        for i in range(9): b.beam((w / 2 - 1.6 - .36 * (i % 4), .2 + .34 * (i // 4), -d * .1), (w / 2 - 1.6 - .36 * (i % 4), .2 + .34 * (i // 4), d * .3), .3, .3, 12, T(12, b.pick(('#a98658', '#8f7048', '#bb9a68'), 'tb', i)))
        for i in range(6): b.cyl((-w / 2 + 1.4 + .5 * (i % 3), .25 + .42 * (i // 3), -d * .02), .24, .24, d * .28, 7, 23, W, axis=(0, 0, 1))
        b.lathe([(.5, .3), (.62, .7), (.55, .75)], 9, 26, W, (w / 2 - 2.2, 0, d / 2 - 2.6)); b.box((w / 2 - 2.2, .12, d / 2 - 2.6), (.9, .2, .9), 23, W); b.barrel(w / 2 - 1.1, d / 2 - 1.6); b.barrel(-w / 2 + 1.1, d / 2 - 1.4); b.box((-w / 2 + 2, .75, d / 2 - 3), (2.4, .12, .8), 12, T(12, '#9a7a52')); [b.box((-w / 2 + 2 + e, .36, d / 2 - 3), (.12, .7, .7), 12, W, 'xXzZ') for e in (-1, 1)]
        with b.on(0, w, d): pass
    b.spots += [[3.9, 0, -1.0, 270, 7], [-3.9, 0, 2.0, 90, 7], [w / 2 - 3.6, 0, d / 2 - 2.6, 90, 0], [-w / 2 + 2, 0, d / 2 - 1.9, 180, 7]]; b.door = [w / 2 - 1.5, .1, d / 2]; b.sign = [w / 2 - .4, 4.2, zs[-1] + .5]; b.lights.append([w / 2 - .4, 3.4, zs[-1] + .5])
    with b.at(move(w / 2 - .4, 0, zs[-1] + .25)): b.lamp(0, 3.4, 0, 1.2)
def tavern(b, st, w, d, h):
    HOUSE[st](b, 3 if st in ('hanse', 'aegean', 'english') else 2, w, d, 3 if st in ('italian', 'hanse', 'french') else 2, True); s = ST[st]; dx = b.door[0]; z = b.door[2]
    q = 1 if dx < 0 else -1; c = {'iberian': T(12, '#8a2f22'), 'italian': T(12, '#2f5c43'), 'hanse': T(12, '#23405c'), 'english': T(12, '#7a2419'), 'aegean': T(12, '#2467b0')}.get(st, T(12, '#7a3b24'))
    with b.at(move(0, 0, d / 2 + (.45 if st == 'english' else .35 if st == 'french' else .72 if st == 'ottoman' else 0))): b.hang(dx + q * 1.35, 3.5, 0, c, 'mug', 1.05, .9)
    if not b.lod:
        for x in (dx + q * 3.0, dx + q * 5.4):
            if abs(x) < w / 2 - .4: b.box((x, .78, d / 2 + 1.7), (1.5, .08, .8), 12, T(12, '#7a5a3c')); [b.box((x + e * .6, .38, d / 2 + 1.7), (.1, .76, .6), 12, W, 'xXzZ') for e in (-1, 1)]; b.bench(x, d / 2 + 1.05, 1.5); b.bench(x, d / 2 + 2.35, 1.5); [b.lathe([(.05, 0), (.06, .15), (.05, .16)], 6, 13, W, (x + e, .82, d / 2 + 1.6 + .2 * (e > 0))) for e in (-.4, .1, .45)]; b.spots.append([round(x, 2), 0, d / 2 + 1.05, 0, 4]); b.spots.append([round(x + .4, 2), 0, d / 2 + 2.35, 180, 17])
        b.barrel(dx - q * 1.3, d / 2 + .5, k=1.1); b.barrel(dx - q * 2.0, d / 2 + .5, k=1.1)
    with b.on(0, w, d): b.lamp(dx + q * 1.0, 2.4, .02, 1.3)
def harbor(b, st, w, d, h):
    s = ST[st]; hs = [4.0, 3.3]; tw = 3.6
    y = block(b, s, w, d, hs, arc=(0,) if s.sh in ('arch', 'horse') and st != 'aegean' else (), doors=() if s.sh in ('arch', 'horse') and st != 'aegean' else ((0, 0),), bay=2.5, bal='iron' if st in ('iberian', 'italian', 'french') else None, ax='x', roof='gable' if st == 'hanse' else None)
    x, z = -w / 2 + tw / 2 + .3, -d / 2 + tw / 2 + 1; lay = s.w; y2 = tower(b, s, x, z, tw, [2.2, 2.8], y + (.2 if s.top == 'flat' else .6 if s.k < .5 else 1.6), wall=lay, sh=s.sh if s.sh != 'seg' else 'arch'); (b.dome(x, y2, z, tw * .46, *({'maghreb': s.w, 'aegean': (5, T(5, '#2f78bd')), 'ottoman': LEAD}[st]), n=12) if st in ('maghreb', 'aegean', 'ottoman') else b.spire(x, y2, z, tw + .6, 2.6 if s.k < .5 else 4.6, *(s.r if st != 'hanse' else COPPER)))
    if not b.lod: b.cyl((w / 2 - .8, y, -d * .1), .06, .04, 5.6, 5, 12, WD); [b.poly([(w / 2 - .8, y + 5.4, -d * .1), (w / 2 + .9, y + 5.2, -d * .1 + .15), (w / 2 + .9, y + 4.3, -d * .1 + .2), (w / 2 - .8, y + 4.4, -d * .1)], 22, T(22, '#b8402c'), (0, 0, e)) for e in (-1, 1)]
    with b.on(0, w, d):
        if not b.door: b.door = b.wp(0, 0, -2.6)
        b.hang(w * .33, 3.35, .05, T(12, '#24507d'), 'anchor'); b.lamp(-w / 2 + .9, 2.8, .3); b.lamp(w / 2 - .9, 2.8, .3)
        if not b.lod: b.box((2.2, .8, 1.0), (1.8, .1, .8), 12, T(12, '#7a5a3c')); [b.box((2.2 + e * .75, .4, 1.0), (.1, .8, .7), 12, W, 'xXzZ') for e in (-1, 1)]; b.box((2.0, .88, 1.0), (.5, .06, .36), 22, T(22, '#efe6d0')); b.beam((3.8, 0, 1.0), (3.8, 1.9, 1.0), .1, .1, 12); b.beam((3.2, 1.85, 1.0), (4.4, 1.85, 1.0), .06, .06, 26); [(b.tube([(e, 1.85, 1), (e, 1.0, 1)], .012, 3), b.lathe([(.04, 0), (.26, .08), (.26, .1)], 8, 27, W, (e, .95, 1))) for e in (3.25, 4.35)]
        goods(b, w * .5, .7, 2) if False else None; b.crate(-3.4, 1.0, turn=12); b.crate(-2.5, 1.1, turn=-8); b.crate(-3.0, 1.0, .58, .6); b.barrel(-4.3, .9)
    b.spots += [[2.2, 0, d / 2 + .3, 0, 0], [3.8, 0, d / 2 + 1.8, 180, 0]]
def guild(b, st, w, d, h):
    s = ST[st]
    if st in ('hanse', 'english', 'nordic', 'french'):
        i = {'hanse': 3, 'english': 0, 'nordic': 4, 'french': 2}[st]; HOUSE[st](b, i, w, d, 4 if st == 'hanse' else 3, True)
    else: y = block(b, s, w, d, [4.4, 4.0, 3.0] if st != 'aegean' else [3.6, 3.4], bay=2.4, bal='stone' if st == 'italian' else 'iron' if st == 'iberian' else None); (st == 'ottoman') and [b.on(0, w, d).__enter__().oriel(0, 4.4, 4.2, 4.0, 1.0, *s.w, 4, None, hh=2.1, yy=.9, t=.12, trim=s.a, nh=3) or b.M.pop()]; (st == 'maghreb') and b.on(0, w, d).__enter__() and [lattice_box(b, x, 5.2, 2.0, 2.4, .9, T(12, '#6b4527')) for x in (-3, 3)] and b.M.pop()
    z = d / 2 + (.9 if st == 'english' else .64 if st == 'french' else .02)
    with b.at(move(0, 0, z)):   # shield and banners
        yy = 5.0 if st not in ('aegean', 'english') else 3.7
        for e in (-1, 1):
            x = e * (w / 2 - .75); b.box((x, yy + 1.6, .45), (.06, .06, .9), 26, W); c = T(22, ('#9c2f2a', '#24507d', '#c79a3e')[int(b.rnd('bn') * 3)])
            for o in (-1, 1): b.poly([(x, yy + 1.6, .1), (x, yy + 1.6, .85), (x, yy - .3, .85), (x, yy - .7, .48), (x, yy - .3, .1)], 22, c, (o, 0, 0))
        b.sign = b.wp(0, 3.4, .5)
def warehouse(b, st, w, d, h):
    s = ST[st]; b.stone = s.s; one = w < 12; brick = {'hanse': s.w, 'english': (10, T(10, '#8e5240')), 'french': (9, T(9, '#c9bc9c')), 'nordic': (12, T(12, '#8c2a1e' if one else '#54381f')), 'iberian': (3, T(3, '#eadcb8')), 'italian': (5, T(5, '#c98f5a')), 'maghreb': (3, T(3, '#e6cda0')), 'ottoman': (7, T(7, '#a89a80')), 'aegean': s.w}[st]; g, u = 4.0, 3.0; fl = (4 if st == 'hanse' else 3) if one or st == 'hanse' else 2; H = g + u * (fl - 1); wh = (12, T(12, '#4f3a28')); k = 1.35 if st == 'hanse' else 1.0 if st in ('nordic', 'english', 'french') else .45; rh = w / 2 * k
    for q in range(4):
        L = w if q % 2 == 0 else d
        with b.on(q, w, d):
            for f in range(fl):
                y = g + u * (f - 1) if f else 0; n = max(3 if q == 0 else 2, round(L / 3)); xs = spread(L, n, .4)
                if q == 0: ops = [o for x in xs for o in [door(x, 2.1, 3.0, sh='rect' if st in ('nordic', 'ottoman') else 'seg' if st not in ('maghreb',) else 'horse', leaf=T(12, '#5b4630'), t=.18) if f == 0 and (abs(x) < .1 or not one) else door(x, 1.7, 2.2, y=y + .12, sh='seg', leaf=s.leaf if s.leaf else wh[1], t=.12) | {'k': 'hatch'} if abs(x) < .1 and f else win(x, y + .9, .8, 1.1, sh='seg', shut=T(12, '#5b4630'), t=.1, nh=2, trim=s.s if s.w[0] != 11 else s.a, grille=f == 0)]]
                else: ops = [win(x, y + 1.0, .7, .9, sh='seg', nh=2, sill=False, grille=True) for x in xs] if q != 2 or f else []
                b.face(L, u if f else g, *brick, ops, y=y); f and b.band(L, y - .08, y + .08, .06, *s.s)
            if q == 0:
                [b.strip((e * w * .32, g + .4), (e * w * .32, H - .3), .08, .04, 26, IRON) for e in (-1, 1)]
                if st == 'hanse': stepgable(b, w, H, rh, 6 if one else 8, brick, s.s)
                elif s.top == 'flat': b.crenel(w, H + .7, -.15, *brick, w=.7, g=.5, h=.7, t=.3, kind='step') if st == 'maghreb' else None
                elif H: mw(b, 0, H + rh * .15, 1.3, min(1.8, rh * .55), glass=False, trim=s.s)
                yy = H + (rh * .72 if s.top != 'flat' else 1.1); b.bx((0, yy, .7), (.26, .32, 2.2), 12, T(12, '#4c3626'), 'xXyYZ'); b.bx((0, (yy + 2.6) / 2, 1.6), (.04, yy - 2.6, .04), 28, W, 'xXzZ'); b.sack(0, 1.6, 1.5, 1.3); b.lathe([(0, -.2), (.16, -.1), (.16, .1), (0, .2)], 6, 12, W, (0, yy - .3, 1.6)) if not b.lod else 0
                b.lamp(1.6 if one else 0, 3.0, .02); goods(b, w - .5, .7, 5 if not one else 3)
    if s.top == 'flat': top(b, N(**{**s.__dict__, 'w': brick}), w, d, H)
    else: b.roof(-w / 2, w / 2, -d / 2, d / 2 - (.4 if st == 'hanse' else 0), H, rh * (.95 if st == 'hanse' else 1), 0 if st == 'hanse' else .45, .3, *s.r, axis='z', wall=brick, n=5)
    b.spots += [[1.6, 0, d / 2 + 1.7, 200, 6], [-1.8, 0, d / 2 + 2.0, 160, 5]]
WALLS = dict(iberian=((8, '#cdbd97'), 'sq'), italian=((10, '#b06a4c'), 'swallow'), french=((9, '#cfc2a2'), 'sq'), english=((8, '#b5ab95'), 'sq'), hanse=((10, '#94442f'), 'sq'), nordic=((19, '#8f8a80'), 'sq'), maghreb=((3, '#dfbd8a'), 'step'), ottoman=((7, '#b3a07c'), 'point'), aegean=((8, '#d6c8a6'), 'sq'))
def wl(st): (l, c), k = WALLS[st]; return (l, T(l, c)), ('point' if k == 'swallow' else k)
def wall(b, st, w, d, h):
    m, k = wl(st); H = h - 1.6; b.stone = ST[st].s
    for q in (0, 2):
        with b.on(q, w, d):
            b.poly([(-w / 2, 0, .35), (w / 2, 0, .35), (w / 2, 1.6, 0), (-w / 2, 1.6, 0)], *m, (0, .2, 1), .7); b.face(w, H - 1.6 + (.5 if q == 0 else 0), *m, [win(x, H * .6, .22, 1.0, sill=False, nv=0, nh=1, bare=True, dp=.5) for x in spread(w, 2)] if q == 0 else [], y=1.6); q == 0 and (b.band(w, H + .1, H + .4, .2, *m, big=True), [b.bx((x, H - .12, .1), (.24, .45, .3), *m, 'xXyZ') for x in spread(w, 8)])
    b.poly([(-w / 2, H, -d / 2), (w / 2, H, -d / 2), (w / 2, H, d / 2 - .5), (-w / 2, H, d / 2 - .5)], 7, W, (0, 1, 0)); b.box((0, H + .25, d / 2 - .22), (w, .9, .45), *m, 'zY'); b.crenel(w, H + .7, d / 2 - .22, *m, w=1.0, g=.6, h=.9, t=.45, kind=k)
    [b.poly([(e * w / 2, 0, -d / 2), (e * w / 2, 0, d / 2), (e * w / 2, H, d / 2), (e * w / 2, H, -d / 2)], *m, (e, 0, 0), .7) for e in (-1, 1)]
def wtower(b, st, w, d, h):
    m, k = wl(st); H = h - 1.8; b.stone = ST[st].s; r = st in ('french', 'hanse', 'ottoman', 'english')
    if r:
        n = 10 if b.lod else 20; R = w / 2 * .94; b.lathe([(R * 1.1, 0), (R, 1.8), (R, H), (R * 1.12, H + .5), (R * 1.12, H + 1.1), (R * .9, H + 1.1), (R * .9, H + .3)], n, *m, smooth=True); b.lathe([(R * .9, H + .3), (0.02, H + .32)], n, 7, W); c = 6 if b.lod else 12
        for i in range(c):
            with b.at(rotY(360 / c * i) @ move(0, 0, R * 1.01)): b.box((0, H + 1.45, 0), (R * 2 * math.pi / c * .58, .75, .45), *m, 'xXzZY')
        for a in range(0, 360, 60):
            with b.at(rotY(a) @ move(0, 0, R * .995)): mw(b, 0, H * .62, .3, 1.2, nv=0, nh=1, trim=ST[st].s)
        if st in ('french', 'hanse'): b.spire(0, H + 1.1, 0, w * .98, 5.5, *(ST[st].r), n=12 if not b.lod else 8, flare=.1)
    else:
        for q in range(4):
            with b.on(q, w, w): b.poly([(-w / 2 - .3, 0, .3), (w / 2 + .3, 0, .3), (w / 2, 1.8, 0), (-w / 2, 1.8, 0)], *m, (0, .2, 1), .75); b.face(w, H - 1.8, *m, [win(0, H * .6, .35, 1.3, nv=0, nh=1, bare=True, sill=False, dp=.4, sh='arch' if st != 'maghreb' else 'horse')], y=1.8); b.band(w + .4, H, H + 1.0, .2, *m, big=True); [b.bx((x, H - .2, .1), (.3, .5, .3), *m, 'xXyZ') for x in spread(w, 7)]; b.crenel(w + .3, H + 1.0, -.05, *m, w=1.0, g=.6, h=.9, t=.45, kind=k)
        b.box((0, H + .2, 0), (w, .3, w), 7, W, 'Y')
    if not b.lod: b.cyl((0, H, 0), .07, .04, 5 if st not in ('french', 'hanse') else .5, 5, 12); [b.poly([(0, H + 4.9, 0), (1.9, H + 4.6, .2), (1.9, H + 3.8, .3), (0, H + 3.7, 0)], 22, T(22, '#b8402c'), (0, 0, e)) for e in ((-1, 1) if st not in ('french', 'hanse') else ())]
def gate(b, st, w, d, h):
    m, k = wl(st); H = h - 1.6; s = ST[st]; b.stone = s.s; sh = {'maghreb': 'horse', 'hanse': 'point', 'english': 'point', 'french': 'point', 'ottoman': 'point'}.get(st, 'arch'); aw, ah = 4.0, 5.2
    for q in range(4):
        L = w if q % 2 == 0 else d
        with b.on(q, w, d):
            ops = [Op(x=0, y=0, w=aw, h=ah, k='open', sh=sh, dp=d / 2 + .01, t=.4, trim=s.s, tp=.14), *[win(x, H * .66, .6, 1.4, sh='arch' if sh != 'horse' else sh, t=.12, nh=2, sill=False) for x in spread(w, 3, 1)]] if q % 2 == 0 else [win(0, H * .6, .4, 1.3, sh='arch', sill=False, nv=0)]
            if b.lod and q % 2 == 0: [b.face(L / 2 - aw / 2, H, *m) or b.M.pop() for e in (-1, 1) if b.at(move(e * (L / 4 + aw / 4), 0, 0)).__enter__()]; b.face(aw, H - ah, *m, y=ah)
            else: b.face(L, H, *m, ops)
            b.band(L + .2, H - .1, H + .5, .2, *m, big=True); b.crenel(L, H + .5, -.1, *m, w=.9, g=.55, h=.9, t=.4, kind=k)
            if q == 0:
                b.lamp(-aw / 2 - .8, 3.2, .02, 1.3); b.lamp(aw / 2 + .8, 3.2, .02, 1.3); sy = ah + 1.0; b.poly([(-.6, sy + .7, .12), (.6, sy + .7, .12), (.6, sy, .12), (0, sy - .7, .12), (-.6, sy, .12)], 5, T(5, '#b8402c'), (0, 0, 1)); b.strip((-.7, sy + .75), (.7, sy + .75), .14, .16, *s.s)
                if not b.lod: [b.box((x, ah - .9, -d / 2 + .6), (.09, 1.8, .09), 12, T(12, '#4c3626'), 'xXzZy') for x in spread(aw, 9)]; b.box((0, ah - 1.3, -d / 2 + .6), (aw, .1, .11), 26)
    if b.lod: [b.poly([(e * aw / 2, 0, -d / 2), (e * aw / 2, 0, d / 2), (e * aw / 2, ah, d / 2), (e * aw / 2, ah, -d / 2)], *m, (-e, 0, 0), .5) for e in (-1, 1)]; b.poly([(-aw / 2, ah, -d / 2), (aw / 2, ah, -d / 2), (aw / 2, ah, d / 2), (-aw / 2, ah, d / 2)], *m, (0, -1, 0), .4)
    b.box((0, H + .2, 0), (w - .3, .3, d - .3), 7, W, 'Y'); [b.dome(e * (w / 2 - 1), H + .5, 0, .9, *s.w, n=8) for e in (-1, 1)] if st in ('aegean',) else 0
    if st in ('hanse', 'french', 'nordic'): b.hiproof(w - 1.6, d - 1.6, H + .5, 3.4, 0, *s.r)
    [b.box((e * (aw / 2 - .12 if False else aw / 2 - .1), 2.0, -d / 2 - .9 + .2), (.14, 4.0, 1.9), 12, T(12, '#5b4630')) for e in (-1, 1)]; b.door = [0, 0, d / 2]; b.spots += [[-aw / 2 - .9, 0, d / 2 + .7, 0, 0], [aw / 2 + .9, 0, d / 2 + .7, 0, 0]]
def palace(b, st, w, d, h):
    s = ST[st]; b.stone = s.s; cw = 9.5
    if st in ('nordic', 'aegean'):   # fort with a keep
        m, k = wl(st)
        for q in range(4):
            L = w if q % 2 == 0 else d
            with b.on(q, w, d):
                b.face(L, 6.4, *m, [door(0, 3.0, 4.2, sh='arch', leaf=s.leaf, t=.4, trim=s.s)] if q == 0 else []); b.band(L, 6.2, 6.5, .2, *m, big=True); b.crenel(L, 6.5, -.3, *m, w=1.1, g=.7, h=1.0, t=.6)
            with b.on(q, w - 1.4, d - 1.4): pass
        b.box((0, 6.3, 0), (w - .2, .2, d - .2), 7, W, 'Y'); t = N(**{**s.__dict__, 'low': s.w}); y = block(b, t, 11, 8, [3.6, 3.4, 3.0], y0=6.3, cz=-2.5, doors=(), bay=2.6); [tower_at(b, st, e * (w / 2 - 1.2), g * (d / 2 - 1.2), 4.4, 9.4, m, k, s) for e in (-1, 1) for g in (-1, 1)]
        if st == 'aegean': b.dome(0, y, -2.5, 2.4, 5, T(5, '#2f78bd'), drum=1, dw=s.w)
        with b.on(0, w, d): b.lamp(-2.4, 3.2, .02, 1.4); b.lamp(2.4, 3.2, .02, 1.4)
        b.spots += [[-2.4, 0, d / 2 + .8, 0, 0], [2.4, 0, d / 2 + .8, 0, 0]]; return
    hs = [4.6, 4.2, 3.0]; cz = -1.5; dd = d - 5
    if st == 'ottoman': s = N(**{**s.__dict__, 'w': (9, T(9, '#ddd2b8')), 'low': (9, T(9, '#cfc3a4')), 'sh': 'arch', 'a': (9, T(9, '#eae2ce'))}); hs = [4.4, 4.2]
    if st == 'maghreb': hs = [4.8, 4.0]
    y = block(b, s, w, dd, hs, cz=cz, bay=2.9, doors=((0, 0),) if st not in ('italian', 'maghreb', 'ottoman') else (), arc=(0,) if st in ('italian', 'maghreb', 'ottoman') else (), bal='stone', dw=2.0, ax='x')
    with b.at(move(0, 0, cz + dd / 2)):
        if st in ('iberian', 'italian', 'french'): [b.column(e * 1.9, .9, .3, 4.0, .26) for e in (-1, 1)]; b.box((0, .15, .9), (5.2, .3, 1.6), *s.s, 'xXYZ'); b.box((0, 4.5, .9), (5.0, .45, 1.4), *s.s); not b.lod and b.poly([(-2.5, 4.75, 1.6), (2.5, 4.75, 1.6), (0, 5.9, 1.6)], *s.s, (0, 0, 1))
        b.door = b.door or b.wp(0, 0, -2.6); b.sign = b.wp(0, 3.6, 1.0); b.lamp(-3.2, 3.2, .02, 1.5); b.lamp(3.2, 3.2, .02, 1.5)
        for e in (-1, 1): x = e * w * .3; b.pot(x, 0, .9, 1.6); c = T(22, '#9c2f2a' if st != 'ottoman' else '#2f7a58'); [b.poly([(x + e * 1.4 - .5, 7.6, .35), (x + e * 1.4 + .5, 7.6, .35), (x + e * 1.4 + .5, 4.4, .35), (x + e * 1.4, 3.8, .35), (x + e * 1.4 - .5, 4.4, .35)], 22, c, (0, 0, o)) for o in (-1, 1)]
    tw = 5.4
    if st in ('french', 'hanse', 'english', 'iberian', 'italian'):
        for e in ((-1, 1) if st != 'italian' else (1,)):
            x, z = e * (w / 2 - tw / 2 + .8), cz + dd / 2 - tw / 2 + 1.0
            if st == 'french': b.lathe([(tw / 2, 0), (tw / 2, y + 1.5), (tw / 2 + .3, y + 1.8), (tw / 2 + .3, y + 2.2)], 8 if b.lod else 16, *s.w, at=(x, 0, z)); b.spire(x, y + 2.2, z, tw + .9, 7.5, *s.r, n=8 if b.lod else 12); [mw_at2(b, x, 1.4 + f * 4, z, tw / 2, a, s) for f in range(3) for a in (-50, 0, 50)]
            else: t = tower(b, s, x, z, tw, [4.6, 4.2, 4.0, 3.6], sh=s.sh if s.sh not in ('seg', 'rect') else 'arch', wall=s.w if st != 'english' else s.low); (b.spire(x, t, z, tw + .6, 7 if st == 'hanse' else 3.0, *(COPPER if st == 'hanse' else s.r)) if st != 'english' else [b.on(k, tw, tw, 0, x, z).__enter__().crenel(tw, t, -.2, *s.low, w=.8, g=.5, h=.9, t=.4) or b.M.pop() for k in range(4)] and b.hiproof(tw - .8, tw - .8, t, .8, 0, *LEAD, cx=x, cz=z))
    if st == 'ottoman': [b.dome(x, y, cz, r, *LEAD, n=16, drum=1.2, dw=s.w, ribs=10) for x, r in ((0, 4.0), (-8, 2.6), (8, 2.6))]
    if st == 'maghreb': b.dome(0, y, cz, 3.2, 5, T(5, '#2f8a6a'), drum=1.6, dw=s.w, point=.12, n=16); [b.dome(e * 9, y, cz, 1.7, *s.w, n=12) for e in (-1, 1)]; maghreb_minaret(b, w / 2 - 2.2, cz - dd / 2 + 2.2, 3.6, 17)
    b.spots += [[-2.6, 0, d / 2 - 2, 0, 0], [2.6, 0, d / 2 - 2, 0, 0]]
def tower_at(b, st, x, z, w, h, m, k, s):
    n = 8 if b.lod else 14; b.lathe([(w / 2 * 1.1, 0), (w / 2, 1.5), (w / 2, h - 1), (w / 2 * 1.12, h - .6), (w / 2 * 1.12, h)], n, *m, at=(x, 0, z)); b.lathe([(w / 2 * 1.12, h - .01), (.02, h)], n, 7, W, at=(x, 0, z))
    for i in range(8):
        with b.at(move(x, 0, z) @ rotY(45 * i) @ move(0, 0, w / 2)): b.box((0, h + .4, 0), (w * .22, .8, .4), *m, 'xXzZY')
def mw_at2(b, x, y, z, r, a, s):
    with b.at(move(x, 0, z) @ rotY(a) @ move(0, 0, r * .99)): mw(b, 0, y, .9, 1.9, trim=s.s, nh=3)
def windmill(b, st, w, d, h):
    s = ST[st]; b.stone = s.s; R = w / 2 * .72; n = 9 if b.lod else 16; ag = st in ('aegean', 'iberian')
    if ag:
        H = h * .66; b.lathe([(R * 1.12, 0), (R, H)], n, *s.w); b.lathe([(R * 1.15, H - .1), (R * 1.1, H + .2), (0.03, h * .97)], n, 2, T(2, '#a08a5c'), smooth=True); st == 'iberian' and b.lathe([(R * 1.14, 0), (R * 1.125, 1.0)], n, 5, T(5, '#2b62ab')); hub = (0, H + .35, R * 1.12)
    elif st == 'hanse':
        H = h * .74; b.lathe([(w / 2 * .98, 0), (w / 2 * .9, 3.6)], 8, *s.w, smooth=False); b.lathe([(w / 2 * 1.2, 3.55), (w / 2 * 1.2, 3.75)], 8, 12, W, smooth=False); b.lathe([(w / 2 * .82, 3.7), (w / 2 * .5, H)], 8, 31, T(31, '#6b5a48'), smooth=False); b.lathe([(w / 2 * .56, H - .1), (w / 2 * .5, H + .9), (0.03, h * .95)], 8, 12, T(12, '#5a4230'), smooth=False); hub = (0, H + .55, w / 2 * .62); not b.lod and [b.beam((w / 2 * 1.17 * math.cos(a), 3.75, w / 2 * 1.17 * math.sin(a)), (w / 2 * 1.17 * math.cos(a), 4.7, w / 2 * 1.17 * math.sin(a)), .1, .1, 12) for a in (math.pi / 8 * i for i in range(16))]
    else:
        [b.beam((0, 3.0, 0), (2.6 * math.cos(a), .1, 2.6 * math.sin(a)), .35, .35, 12, WD) for a in (math.pi / 4 + math.pi / 2 * i for i in range(4))]; b.box((0, 2, 0), (.7, 4, .7), 12, WD); H = h * .72; [b.on(k, 3.8, 4.6).__enter__().face(3.8 if k % 2 == 0 else 4.6, H - 3, 11, T(11, '#d6cdb8'), [door(0, 1.0, 1.9, y=3.3, leaf=s.leaf, t=.1) | {'k': 'hatch'}] if k == 2 else [win(.9, H - 2, .6, .7, t=.1)] if k else [], y=3) or b.M.pop() for k in range(4)]; b.poly([(-1.9, 3, -2.3), (1.9, 3, -2.3), (1.9, 3, 2.3), (-1.9, 3, 2.3)], 12, WD, (0, -1, 0), .4); b.roof(-1.9, 1.9, -2.3, 2.3, H, 2.6, .2, .2, 31, T(31, '#6b5a48'), axis='z', wall=(11, T(11, '#d6cdb8'))); b.beam((0, 3.4, -2.3), (0, .4, -6.4 if False else -4), .3, .3, 12, WD); hub = (0, H - .2, 2.8)
    b.cyl((hub[0], hub[1], hub[2] - 1.0), .22, .18, 1.6, 8, 12, WD, axis=(0, 0, 1)); z = hub[2] + .45; L = h * (.46 if ag else .56); m = 8 if ag else 4
    for i in range(m):
        a = math.pi * 2 * i / m + .2; c, e = math.cos(a), math.sin(a); p = lambda r, o: (hub[0] + c * r - e * o, hub[1] + e * r + c * o, z + .05); b.beam((*p(0, 0)[:2], z), (*p(L, 0)[:2], z), .12, .12, 12, WD)
        if ag: a2 = a + math.pi * 2 / m; q = [(*p(L * .2, 0)[:2], z + .03), (*p(L * .96, 0)[:2], z + .03), (hub[0] + math.cos(a2) * L * .5, hub[1] + math.sin(a2) * L * .5, z - .25)]; [b.poly(q, 22, T(22, '#efe8d8'), (0, 0, o)) for o in (-1, 1)]
        else:
            [b.poly([p(L * .22, 0), p(L * .97, 0), p(L * .97, 1.25), p(L * .22, 1.25)], 22, T(22, '#e6dcc4'), (0, 0, o), .95) for o in (-1, 1)]
            if not b.lod: [b.beam(p(L * (.22 + .75 * j / 6), -.1), p(L * (.22 + .75 * j / 6), 1.35), .05, .05, 12) for j in range(7)]; b.beam(p(L * .22, 1.27), p(L * .97, 1.27), .07, .07, 12)
    if st != 'english':
        with b.at(move(0, 0, R * 1.1 if ag else w / 2 * .92) @ rotY(0)): portal(b, s, 0, 1.0, 2.1, 0, 'arch', 1)
        if ag: [mw_at2(b, 0, 2.8 + .1 * i, 0, R * 1.04, a, N(s=s.a)) for i, a in enumerate((70, 180, 290))] if not b.lod else 0
def far(b, st, w, d, h, i):
    """Low detail rows for the back of the town: under 200 triangles."""
    b.lod = True; s = ST[st]; n = 6 if st in ('hanse', 'nordic', 'english') else 7; x = -w / 2; r = random.Random(f'{st}{i}'); C = dict(iberian=['#f6f1e4', '#f3e7cb', '#e6b558', '#f7f3ea'], italian=['#dca05a', '#b5503c', '#e8c894', '#d47f5c', '#dd9c86'], french=['#d9cdb0', '#cfc3a6', '#e6cda0', '#e0d6bd'], english=['#efe5d0', '#e9d9b4', '#96543f', '#f3ecdc'], hanse=['#a8513c', '#93422f', '#d8a35a', '#7f3a2c', '#e8dcc0'], nordic=['#8c2a1e', '#c4802c', '#54381f', '#d9cfb8'], maghreb=['#f7f3e8', '#ecd5a8', '#f8f5ec', '#e2b48a'], ottoman=['#a34a33', '#d6a24e', '#7c5a3a', '#e6d9bb'], aegean=['#fbf9f4', '#fbf9f4', '#f3e3c4', '#f8f2e4'])[st]; ly = {'italian': 5, 'french': 9, 'hanse': 10, 'nordic': 11, 'ottoman': 11}.get(st, 3); ws = [r.uniform(.75, 1.25) for _ in range(n)]; t = sum(ws)
    for j, q in enumerate(ws):
        ww = w * q / t; cx = x + ww / 2; x += ww; H = h * r.uniform(.5, .72) if st not in ('maghreb', 'aegean') else h * r.uniform(.5, .95); c = r.choice(C); wq = (3 if c in ('#e8dcc0', '#d8a35a') and ly == 10 else 10 if c == '#96543f' else ly); wt = (wq, T(wq, c)); dd = d * r.uniform(.82, 1); b.box((cx, H / 2, 0), (ww, H, dd), *wt, 'xXzZ' + ('Y' if s.top == 'flat' else ''), low=.7)
        for zz, o in ((dd / 2, 0), (-dd / 2, 180)):
            with b.at(move(cx, 0, 0) @ rotY(o) @ move(0, 0, dd / 2 + .04)):
                f = max(1, int(H / 3))
                for k in range(f if o == 0 else 0):
                    b.poly([(-ww * .33, H - (k + .8) * H / f, 0), (ww * .33, H - (k + .8) * H / f, 0), (ww * .33, H - (k + .4) * H / f, 0), (-ww * .33, H - (k + .4) * H / f, 0)], 25, T(25, '#3a3530'), (0, 0, 1)) if k == f - 1 else [b.poly([(e * ww * .22 - .45, H - (k + .8) * H / f, 0), (e * ww * .22 + .45, H - (k + .8) * H / f, 0), (e * ww * .22 + .45, H - (k + .3) * H / f, 0), (e * ww * .22 - .45, H - (k + .3) * H / f, 0)], 24, (r.uniform(.35, .65),) * 3, (0, 0, 1)) for e in (-1, 1)]
        if st in ('hanse', 'nordic', 'english'): p = ww * (.75 if st == 'hanse' else .6); y = H + p; [b.poly([(cx + e * ww / 2, H, -dd / 2), (cx + e * ww / 2, H, dd / 2), (cx, y, dd / 2), (cx, y, -dd / 2)], *s.r, (e, 1, 0)) for e in (-1, 1)]; [b.poly([(cx - ww / 2, H, g * dd / 2), (cx + ww / 2, H, g * dd / 2), (cx, y, g * dd / 2)], *wt, (0, 0, g)) for g in (-1, 1)]
        elif st in ('maghreb', 'aegean'): (r.random() < .35) and b.dome(cx, H, 0, ww * .3, *((5, T(5, '#2f78bd')) if st == 'aegean' and r.random() < .5 else wt), n=6, fin=False); (r.random() < .5) and b.box((cx - ww * .2, H + .8, -dd * .2), (ww * .5, 1.6, dd * .4), *wt, 'xXzZY')
        else: p = dd * (.5 if st == 'french' else .2); [b.poly([(cx - ww / 2, H - .15, g * (dd / 2 + .4)), (cx + ww / 2, H - .15, g * (dd / 2 + .4)), (cx + ww / 2, H + p, 0), (cx - ww / 2, H + p, 0)], *s.r, (0, 1, g)) for g in (-1, 1)]; [b.poly([(cx + e * ww / 2, H, -dd / 2), (cx + e * ww / 2, H, dd / 2), (cx + e * ww / 2, H + p, 0)], *wt, (e, 0, 0)) for e in (-1, 1)]
def build(b, st, k, w, d, h):
    f = {'market': market, 'shipyard': shipyard, 'tavern': tavern, 'harbor': harbor, 'guild': guild, 'church': church, 'cathedral': cathedral, 'palace': palace, 'warehouse_1': warehouse, 'warehouse_2': warehouse, 'wall': wall, 'tower': wtower, 'gate': gate, 'windmill': windmill}.get(k)
    if f: f(b, st, w, d, h)
    else: far(b, st, w, d, h, int(k[-1]))
