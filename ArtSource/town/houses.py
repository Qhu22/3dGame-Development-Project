"""Town houses and small farms of the nine styles. i = number of the house, w x d = plan, fl = floors, det = stands alone (windows on every side)."""
from townlib import *
def P(l, *c): return [(l, T(l, k)) for k in c]
def mw(b, x, y, w, h, z=0, sh='rect', t=.09, trim=None, shut=None, nh=2, nv=1, glass=True):
    """Light window set on the face of any wall."""
    o = win(x, y, w, h, sh=sh, trim=trim, shut=shut); r = b.rnd('mw', x, y, b.M[-1].translation.x); b.shape(o, z + .02, 24 if glass else 12, (.35 + .3 * r,) * 3 if glass else shut or T(12, '#4a3626'), .8)
    if b.lod: return
    if glass:
        ft = T(3, '#d9d0bd')
        for i in range(1, nv + 1): u = x - w / 2 + w * i / (nv + 1); b.poly([(u - .025, y, z + .03), (u + .025, y, z + .03), (u + .025, y + h, z + .03), (u - .025, y + h, z + .03)], 3, ft, (0, 0, 1))
        for i in range(1, nh): v = y + h * i / nh; b.poly([(x - w / 2, v - .025, z + .03), (x + w / 2, v - .025, z + .03), (x + w / 2, v + .025, z + .03), (x - w / 2, v + .025, z + .03)], 3, ft, (0, 0, 1))
    b.around(o, t, .07, *(trim or b.stone), z=z)
    if glass and shut: b.leaves(o, z + .02, [b.pick((0, 0, 20, 80), 'ml', x, y), b.pick((0, 0, 20, 80), 'mr', x, y)])
def rest(b, w, d, H, wall, det=False, fl=2, base=None, z0=0, **k):
    """Side and back walls. Row houses get a blind side and a few windows at the back."""
    base = base or wall
    for s in (1, 2, 3):
        L = w if s == 2 else d
        with b.on(s, w, d):
            ops = [win(x, .95 + i * 2.9 + (.45 if i else 0), .85, 1.2, **{'nh': 2, 'sill': False, **k}) for i in range(fl) for x in (spread(L, max(1, int(L / 3.2)), .5) if det else spread(L, 2 if L > 5 else 1, .6))] if (det or s == 2) else []
            if z0: b.face(L, z0, *base, [o for o in ops if o.y < z0])
            b.face(L, H - z0, *wall, [o for o in ops if o.y >= z0], y=z0)
def timber(b, L, y, H, ops, t, kind='x', w=.17):
    """Timber frame between and around the windows of a storey."""
    lt = dict(layer=12, tint=t, p=.05); big = dict(lt, big=True); b.strip((-L / 2, y + .12), (L / 2, y + .12), .24, **big); b.strip((-L / 2, y + H - .1), (L / 2, y + H - .1), .2, **big); [b.strip((q * (L / 2 - .1), y), (q * (L / 2 - .1), y + H), .2, **big) for q in (-1, 1)]
    if b.lod: [b.strip((o.x + q * (o.w / 2 + .1), y), (o.x + q * (o.w / 2 + .1), y + H), .18, **big) for o in ops for q in (-1, 1)]; return
    ed = [-L / 2 + .2]; O = sorted(ops, key=lambda o: o.x)
    for o in O:
        [b.strip((o.x + q * (o.w / 2 + w / 2), y + .2), (o.x + q * (o.w / 2 + w / 2), y + H - .2), w, **lt) for q in (-1, 1)]; ed += [o.x - o.w / 2 - w, o.x + o.w / 2 + w]
        if o.y > y + .4: b.strip((o.x - o.w / 2, o.y - .07), (o.x + o.w / 2, o.y - .07), .14, **lt); n = max(1, int(o.w / .5)); [b.strip((u, y + .2), (u, o.y - .1), .11, **lt) for u in [o.x - o.w / 2 + o.w * i / (n + 1) for i in range(1, n + 1)]]
        if y + H - o.y - o.h > .3: b.strip((o.x - o.w / 2, o.y + o.h + .06), (o.x + o.w / 2, o.y + o.h + .06), .12, **lt)
    ed.append(L / 2 - .2)
    for k in range(0, len(ed), 2):
        a, c = ed[k], ed[k + 1]; g = c - a
        if g < .35: continue
        if kind == 'stud':
            n = max(1, int(g / .42)); [b.strip((a + g * i / (n + 1), y + .2), (a + g * i / (n + 1), y + H - .2), .15, **lt) for i in range(1, n + 1)]
        else:
            b.strip((a, y + H * .5), (c, y + H * .5), .13, **lt)
            if g > .55 and kind == 'x': b.strip((a, y + .24), (c, y + H * .5 - .06), .13, **lt); b.strip((c, y + .24), (a, y + H * .5 - .06), .13, **dict(lt, p=.045))
            b.strip((a, y + H * .5) if k % 4 else (c, y + H * .5), (c, y + H - .2) if k % 4 else (a, y + H - .2), .13, **lt)
def street(b, i, w, x0=None):
    """Something of daily life in front of the house (stays within 1.1 m of the wall)."""
    z = .5; k = int(b.rnd('street') * 7); x = (w / 2 - 1.1) * (1 if b.door is None or b.door[0] <= 0 else -1) if x0 is None else x0
    if k == 0: b.bench(x, z)
    elif k == 1: b.pot(x - .3, 0, z, 1.1); b.pot(x + .35, 0, z, .8)
    elif k == 2: b.barrel(x, z); b.barrel(x + .45, z - .05, k=.7)
    elif k == 3: b.crate(x, z, turn=8); b.sack(x + .7, z)
    elif k == 4: b.logs(x, z - .15)
    elif k == 5: b.pot(x, 0, z, 1.2); b.bench(x - .1 + (1.2 if x < 0 else -1.2), z, 1.1)
    else: b.sack(x, z); b.sack(x + .5, z, k=.8); b.crate(x - .6, z, w=.55)
def rope_portal(b, o, lt):
    """Portal with twisted columns and knots."""
    b.around(o, .26, .1, *lt)
    if b.lod: return
    for q in (-1, 1):
        x = o.x + q * (o.w / 2 + .4); H = o.h + .35; b.box((x, .2, .16), (.34, .4, .32), *lt); n = 10; b.loft([[(x + .1 * math.cos(a + j * .9) * (1.15 if (i + 0) % 2 else .85), .4 + (H - .4) * j / 9, .17 + .1 * math.sin(a + j * .9) * (1.15 if i % 2 else .85)) for i, a in enumerate(math.pi / 3 * i for i in range(6))] for j in range(10)], *lt); b.box((x, H + .1, .17), (.36, .22, .34), *lt); b.lathe([(.12, 0), (.17, .15), (.06, .38), (.1, .45), (0, .62)], 6, *lt, at=(x, H + .2, .17))
    b.lathe([(0, 0), (.2, .1), (.2, .25), (.05, .4), (.12, .5), (0, .7)], 6, *lt, at=(o.x, o.h + .3, .14))
# ---------------------------------------------------------------- iberian
def iberian(b, i, w, d, fl, det=False):
    wall = [(3, T(3, c)) for c in ('#f6f1e4', '#f3e7cb', '#f7f3ea', '#e6b558', '#f5f0e2', '#f7f3ea', '#e9c27a', '#f4eee0')][i % 8]; c = ('#2b62ab', '#e0a126', '#e0a126', '#f2ead8', '#2b62ab', '#b9472c', '#2b62ab', '#e0a126')[i % 8]; bt = (5, T(5, c)); b.stone = (9, T(9, '#dccfb4')); leaf = T(12, ('#2f6a4a', '#24507d', '#6b3a22', '#35603f')[i % 4]); g, u = 3.3, 2.9; H = g + u * (fl - 1); n = max(2, round(w / 2.3)); xs = spread(w, n, .25); di = i % n
    rest(b, w, d, H, wall, det, fl, frame=T(3, '#e8e0cf'))
    with b.on(0, w, d):
        ds = ('ogee', 'arch', 'rect', 'arch')[i % 4]; dw = 1.25 if ds != 'rect' else 1.1; ops = []
        for j, x in enumerate(xs):
            if j == di: ops.append(door(x, dw, 2.55 if ds != 'rect' else 2.3, sh=ds, leaf=leaf, t=.0 if i % 4 == 0 else .2, trim=b.stone if i % 2 else bt))
            elif i in (2, 7) and w > 5.4: ops.append(door(x, min(1.7, w / n - .5), 2.5, sh='arch', leaf=T(12, '#54402c'), t=.18))
            else: ops.append(win(x, 1.1, .9, 1.25, grille=True, t=.13, trim=bt, nh=3))
        b.face(w, .8, *bt, ops, draw=False); b.face(w, g - .8, *wall, ops, y=.8); dd = ops[di]
        if i % 4 == 0: rope_portal(b, dd, b.stone)
        for f in range(1, fl):
            y = g + u * (f - 1); top = f == fl - 1 and fl > 2; o2 = [win(x, y + (.75 if top else .12), .85 if top else 1.0, 1.25 if top else 2.05, t=.13, trim=bt, nh=2 if top else 4, shut=leaf if (i + f) % 3 == 0 else None, bal='iron' if not top and (j + i) % 2 == 0 else None, fl=.5 if top else 0, sill=None if top else False) for j, x in enumerate(xs)]; b.face(w, u, *wall, o2, y=y)
        [b.strip((q * (w / 2 - .14), .8), (q * (w / 2 - .14), H - .3), .28, .04, *bt, big=True) for q in (-1, 1)]; b.band(w, H - .32, H, .07, *bt, big=True); b.band(w, H - .1, H + .02, .16, *wall)
        if fl > 1: b.band(w, g - .08, g + .06, .06, *(b.stone if i % 2 else bt))
        b.lamp(dd.x + dw / 2 + .42, 2.35, .02)
        if i in (0, 3, 6) and fl > 1: b.laundry(-w / 2 + .4, w / 2 - .4, H - .35 if fl == 2 else H - u + .4, .55)
        if i in (2, 7): b.awning(xs[(di + 1) % n], 2.95, .05, min(2.4, w / n), 1.2, '#b8402c' if i == 2 else '#2d5f94')
        if i == 5: b.vine(xs[(di + 1) % n], .2, H - .6, 1.6, fl='#c2337a')
        street(b, i, w)
    r = (0, T(0, ('#c9693c', '#bf5f36', '#cf7444', '#b85a34')[i % 4]))
    if det: b.hiproof(w, d, H, d * .2, .4, *r)
    else: b.roof(-w / 2, w / 2, -d / 2, d / 2, H, d * .23, 0, .38, *r, wall=wall, ends=True)
    b.chimney(-w * .3, -d * .16, H + d * .1, 1.9, .6, *wall, kind='cap')
    if i == 5 and not det:
        with b.at(move(w * .2, 0, -d * .12)): b.box((0, H + 1.6, 0), (2.4, 3.2, 2.4), *wall, 'xXzZ'); 0; b.hiproof(2.4, 2.4, H + 3.2, .8, .25, *r)
        for k in range(4):
            with b.on(k, 2.4, 2.4, 0, w * .2, -d * .12): mw(b, 0, H + 1.95, .7, .95, trim=bt, sh='arch')
# ---------------------------------------------------------------- italian
def italian(b, i, w, d, fl, det=False):
    ven = i in (1, 6); wall = (5, T(5, ('#dca05a', '#b5503c', '#e8c894', '#d47f5c', '#e6b877', '#dd9c86', '#a94a3a', '#cf8a4a')[i % 8])); st = b.stone = (9, T(9, '#e9e1cf')); sh = T(12, ('#2f5c43', '#35604a', '#3f6b4c', '#4a5f3a')[i % 4]); g, u = 3.7, 3.05; H = g + u * (fl - 1); n = max(2, round(w / 2.2)); xs = spread(w, n, .2); di = i % n
    rest(b, w, d, H, wall, det, fl, shut=sh if det else None)
    with b.on(0, w, d):
        rust = i % 2 == 0; gw = (9, T(9, '#c9b48e')) if rust else wall; ops = []
        for j, x in enumerate(xs):
            if j == di: ops.append(door(x, 1.35, 2.85, sh='arch', leaf=T(12, '#4c3423'), t=.2))
            else: ops.append(win(x, 1.0, 1.35, 1.95, sh='arch', t=.18, nh=3, grille=True) if i % 3 else door(x, 1.45, 2.85, sh='arch', leaf=T(12, '#5b4630'), t=.2))
        b.face(w, g, *gw, ops); b.band(w, 0, .0, .0)
        for f in range(1, fl):
            y = g + u * (f - 1); top = f == fl - 1
            if ven and f < 3: ops = [win(x, y + .55, .95, 2.05, sh='ogee', t=.15, nh=3, bal='stone' if f == 1 and j == n // 2 else None, sill=None if not (f == 1 and j == n // 2) else False) for j, x in enumerate(xs)]
            elif top and i in (2, 5) and fl > 2: ops = [Op(x=x, y=y + .95, w=w / n - .35, h=1.7, k='open', sh='arch', dp=.4) for x in xs]
            elif top and fl > 3: ops = [win(x, y + .8, .85, .95, t=.13, nh=1, shut=sh) for x in xs]
            else: ops = [win(x, y + .75, .95, 1.7, t=.14, shut=sh, hood=f == 1, nh=3, bal='iron' if (f == 2 and j == di) else None, fl=.3) for j, x in enumerate(xs)]
            b.face(w, u, *wall, ops, y=y)
            if top and i in (2, 5) and fl > 2:   # loggia under the roof
                b.poly([(-w / 2, y, -1.8), (w / 2, y, -1.8), (w / 2, y + u, -1.8), (-w / 2, y + u, -1.8)], *wall[:1], mul(wall[1], .8), (0, 0, 1), .5); b.poly([(-w / 2, y + .9, 0), (w / 2, y + .9, 0), (w / 2, y + .9, -1.8), (-w / 2, y + .9, -1.8)], 7, W, (0, 1, 0), .6); b.poly([(-w / 2, y + u, 0), (w / 2, y + u, 0), (w / 2, y + u, -1.8), (-w / 2, y + u, -1.8)], 13, W, (0, -1, 0), .4); b.pot(xs[0], y + .95, -.4, .8)
            b.band(w, y - .1, y + .08, .08, *st, big=f == 1)
        b.band(w, H - .22, H, .12, *st, big=True); [b.bx((x, H - .16, .3), (.12, .2, .55), 12, T(12, '#5f452f'), 'xXyZ') for x in spread(w, int(w / .55))]
        if not ven: [b.bx((q * (w / 2 - .18), .35 + .5 * k, .03), (.36 + .12 * (k % 2), .44, .07), *st, 'xXyYZ') for q in (-1, 1) for k in range(int(g / .5) - 0)]
        b.lamp(ops[0].x if n < 2 else (xs[di] + 1.05 if di < n - 1 else xs[di] - 1.05), 2.5, .02)
        if i in (0, 3, 7) and fl > 1: b.laundry(-w / 2 + .3, w / 2 - .3, g + u * (fl - 2) + .45, .6)
        if i in (0, 3): b.awning(xs[(di + 1) % n], 3.15, .05, w / n - .1, 1.2, '#c79a3e' if i else '#9c3a2e')
        if i == 4: b.vine(-w / 2 + .8, .1, H - 2, 1.5)
        street(b, i, w)
    r = (0, T(0, ('#b8704a', '#a9603f', '#bd7850')[i % 3]))
    if det or i % 3 == 0: b.hiproof(w, d, H, d * .17, .7 if det else .55, *r) if det else b.roof(-w / 2, w / 2, -d / 2, d / 2, H, d * .16, 0, .75, *r, wall=wall, ends=True)
    else: b.roof(-w / 2, w / 2, -d / 2, d / 2, H, d * .18, 0, .75, *r, wall=wall, ends=True)
    b.chimney(w * .28, -d * .1, H + d * .1, 2.0 if ven else 1.6, .6, *(wall if ven else st), kind='funnel' if ven else 'cap')
# ---------------------------------------------------------------- french
def french(b, i, w, d, fl, det=False):
    half = i % 2 == 0; st = b.stone = (9, T(9, '#ddd0b2')); stw = (9, T(9, ('#d9cdb0', '#cfc3a6', '#e0d6bd')[i % 3])); inf = (3, T(3, ('#efe4c8', '#ead9b0', '#f0e8d6', '#e6cda0')[i // 2 % 4])); tim = T(12, ('#6e2f22', '#4b6a7d', '#5b4330', '#3f6652')[i // 2 % 4]); sh = T(12, ('#6d8aa0', '#7d95a3', '#54788f', '#8b9a8a')[i % 4]); g, u = 3.2, 2.8; H = g + u * (fl - 1); n = max(2, round(w / 2.4)); xs = spread(w, n, .3); di = (i + 1) % n; j0 = .32 if half else 0
    rest(b, w, d, H, inf if half else stw, det, fl, stw, g if half else 0, shut=sh if det else None)
    with b.on(0, w, d):
        ops = [door(x, 1.2, 2.45, sh='seg', leaf=T(12, ('#39566b', '#6e3a2a', '#3f5a40')[i % 3]), t=.2) if j == di else win(x, .85, 1.35 if half else 1.0, 1.55, sh='seg', t=.17, nh=3, nv=2 if half else 1, shut=None if half else sh, fl=.5) for j, x in enumerate(xs)]; b.face(w, g, *stw, ops); b.lamp(xs[di] - 1.0, 2.3, .02); dx = xs[di]
    z = d / 2
    for f in range(1, fl):
        y = g + u * (f - 1); z += j0
        with b.at(move(0, 0, z)):
            if half:
                ops = [win(x, y + .85, 1.05, 1.45, nh=3, sill=False, fl=.45, dp=.12) for x in xs]; b.face(w, u, *inf, ops, y=y); timber(b, w, y, u, ops, tim)
                b.poly([(-w / 2, y, -j0), (w / 2, y, -j0), (w / 2, y, 0), (-w / 2, y, 0)], 12, T(12, '#4a3626'), (0, -1, 0), .4); [b.bx((x, y - .1, -j0 * .3), (.16, .2, j0 * 1.7), 12, tim, 'xXyZ') for x in spread(w, int(w / .7))]
                for q in (-1, 1): b.poly([(q * w / 2, y, -z - d / 2 + d if False else -j0 * f), (q * w / 2, y, 0), (q * w / 2, y + u, 0), (q * w / 2, y + u, -j0 * f)], *inf, (q, 0, 0), .9)
            else:
                ops = [win(x, y + .55, .95, 1.75, sh='rect', t=.16, nh=4, shut=sh, hood=f == 1, fl=.35) for x in xs]; b.face(w, u, *stw, ops, y=y); b.band(w, y - .08, y + .08, .07, *st)
    with b.at(move(0, 0, z)): b.band(w, H - .16, H, .14, *(st if not half else (12, tim)), big=True); street_z = 0
    with b.on(0, w, d): street(b, i, w)
    r = (1, T(1, ('#5d6672', '#656b74', '#596068')[i % 3])); h = d * .52; zz = z + .3; zb = -d / 2; k = h / ((z - zb) / 2)
    b.roof(-w / 2, w / 2, zb, z, H, h, .25 if det else 0, .3, *r, wall=inf if half else stw)
    for x in (xs[:2 + (w > 8)] if w > 6.2 else [xs[(di + 1) % n]] if n > 1 else xs)[:3]: b.dormer(x, H + .5 * k - .45, z - .5, 1.15, 1.6, *r, wall=inf if half else stw, k=k, t=.1, trim=(12, tim) if half else st)
    b.chimney(w / 2 - .45, (z + zb) / 2, H + h * .75, h * .25 + 1.7, .6, *(stw if i % 3 else (10, T(10, '#8e5240'))), d=1.3, pots=3)
    if i == 4: b.vine(-w / 2 + .5, .1, 2.8, 1.0, z=d / 2 + .06)
# ---------------------------------------------------------------- english
def english(b, i, w, d, fl, det=False):
    inf = (3, T(3, ('#f0e6cf', '#e9d9b4', '#f3ecdc', '#e6c88f', '#efe5d0', '#f1e8d2', '#e8d6b0', '#f2ead8')[i % 8])); tim = T(12, ('#2e241c', '#3a2c20', '#33271d', '#463423')[i % 4]); brick = (10, T(10, '#96543f')); b.stone = (12, tim); g, u = 2.8, 2.6; H = g + u * (fl - 1); n = max(1, round(w / 2.9)); xs = spread(w, n, .35); di = i % max(1, n); gf = i % 4 != 3 and not det; jt = .45; low = brick if i % 3 == 1 else inf
    thatch = i in (4, 6) or det; rf = (2, T(2, '#9a8152')) if thatch else (1, T(1, '#6a6258')) if i % 2 else (0, T(0, '#8f4a34'))
    rest(b, w, d, H, inf, det, fl, low, g, nv=2, nh=3)
    with b.on(0, w, d):
        if n == 1: ops = [door(-w / 2 + .95, 1.1, 2.15, sh='seg', leaf=T(12, '#4a3524')), win(w / 2 - 1.35, .95, 1.7, 1.25, nv=3, nh=3, dp=.1, sill=False)]
        else: ops = [o for j, x in enumerate(xs) for o in ([door(x - (.5 if w / n > 3.4 else 0), 1.15, 2.15, sh='seg', leaf=T(12, '#4a3524'))] if j == di else [win(x, .95, 1.8, 1.25, nv=3, nh=3, dp=.1, sill=False, fl=.5)])]
        b.face(w, g, *low, ops); dr = [o for o in ops if o.k == 'door'][0]
        if low is inf: timber(b, w, 0, g, ops, tim, 'stud' if i % 2 else 'x')
        else: b.around(dr, .16, .08, 12, tim)
        b.lamp(dr.x + .95, 2.1, .02)
    z = d / 2
    for f in range(1, fl):
        y = g + u * (f - 1); z += jt * (1 if f < 3 else 0)
        with b.at(move(0, 0, z)):
            ops = [win(x, y + .85, 1.75 if f == 1 else 1.4, 1.25, nv=3, nh=3, dp=.1, sill=False, fl=.35) for x in xs]; ori = f == 1 and i in (2, 5)
            if ori: ops = ops[1:] if n > 1 else []
            b.face(w, u, *inf, ops, y=y); timber(b, w, y, u, ops + ([Op(x=xs[0], y=y + .3, w=1.9, h=2)] if ori else []), tim, ('x', 'stud', 'd')[(i + f) % 3])
            if ori: b.oriel(xs[0], y + .25, 1.9, 2.05, .6, 12, tim, 3, rf, hh=1.15, yy=.6, nh=3, nv=1)
            b.poly([(-w / 2, y, -jt), (w / 2, y, -jt), (w / 2, y, 0), (-w / 2, y, 0)], 12, tim, (0, -1, 0), .4); [b.bx((x, y - .1, -jt * .3), (.15, .2, jt * 1.5), 12, tim, 'xXyZ') for x in spread(w, int(w / .55))]; b.strip((-w / 2, y - .02), (w / 2, y - .02), .24, .09, 12, mul(tim, 1.3), big=True)
            for q in (-1, 1): b.poly([(q * w / 2, y, -(z - d / 2)), (q * w / 2, y, 0), (q * w / 2, y + u, 0), (q * w / 2, y + u, -(z - d / 2))], *inf, (q, 0, 0), .9)
    zb = -d / 2; th = .42 if thatch else .15
    if gf:
        h = w * .62; b.roof(-w / 2, w / 2, zb, z, H, h, .45, .12, *rf, axis='z', wall=inf, thick=th)
        with b.at(move(0, 0, z)):
            mw(b, 0, H + .45, 1.2, 1.0, trim=(12, tim), nv=2, nh=3); lt = dict(layer=12, tint=tim); b.strip((-w * .3, H + h * .4 - .1), (w * .3, H + h * .4 - .1), .16, **lt); b.strip((0, H + h * .4), (0, H + h - .1), .15, **lt); [(b.strip((q * w * .5, H), (0, H + h), .26, .4, **dict(lt, tint=mul(tim, 1.2)), big=True), b.strip((q * w * .36, H + .05), (q * w * .36, H + h * .27), .14, **lt), b.strip((q * w * .22, H + .05), (q * w * .22, H + h * .52), .14, **lt), b.strip((0, H + h * .42), (q * w * .2, H + h * .58), .12, **lt)) for q in (-1, 1)]
        b.chimney(-w / 2 + .5, -d * .15, H, h + 1.3, .75, *brick, d=1.2, pots=3)
    else:
        h = d * .5; b.roof(-w / 2, w / 2, zb, z, H, h, .4 if det else 0, .35, *rf, wall=inf, thick=th); k = h / ((z - zb) / 2)
        for x in xs[:3]: b.dormer(x, H + .35 * k - .3, z - .35, 1.4, 1.25, *rf, wall=inf, k=k, t=.12, trim=(12, tim), nv=2)
        b.chimney(w / 2 - .5, (z + zb) / 2, H + h * .6, h * .4 + 1.6, .8, *brick, d=1.4, pots=3)
        if det: b.box((-w / 2 - .45, (H + 2) / 2, 0), (.9, H + 2, 1.9), *brick, 'xXzZY'); b.chimney(-w / 2 - .45, 0, H + 2, h, .7, *brick, d=1.1, pots=2)
    with b.on(0, w, d): street(b, i, w); (i == 1 or det) and b.vine(w / 2 - .8, .1, 2.6, 1.3, z=.08, fl='#c8506a')
# ---------------------------------------------------------------- hanse
def stepgable(b, w, H, h, n, wall, cap, t=.45, niches=True, kind='step'):
    """Gable wall in front of a roof of height h over a front of width w, in the wall frame."""
    s = h / n
    if kind == 'step':
        for i in range(n):
            ww = w * (1 - i / n); y = H + s * i; b.box((0, y + s / 2 + .1, -t / 2), (ww, s + .2, t), *wall, 'xXzZ'); nx = w * (1 - (i + 1) / n) if i < n - 1 else 0
            for q in ((-1, 1) if nx else (0,)): cw = (ww - nx) / 2 + .1 if nx else ww + .16; x = q * (ww / 2 + .04 - cw / 2 + .04); b.box((x, y + s + .25, -t / 2), (cw, .14, t + .16), *cap, 'xXYzZ' if not b.lod else 'YZ')
    else:
        pts = [(-w / 2, H), (-w / 2, H + h * .16), (-w * .42, H + h * .2), (-w * .33, H + h * .34), (-w * .33, H + h * .52), (-w * .24, H + h * .58), (-w * .17, H + h * .74), (-w * .17, H + h * .9), (-w * .1, H + h * 1.02), (0, H + h * 1.08)] if kind == 'curve' else [(-w / 2, H), (-w / 2, H + .3), (0, H + h + .3)]; o = pts + [(-x, y) for x, y in reversed(pts[:-1])]
        for z, q in ((0, 1), (-t, -1)): b.poly([(x, y, z) for x, y in o], *wall, (0, 0, q))
        for (a, c), (e, f) in zip(o, o[1:]): b.poly([(a, c, .06), (e, f, .06), (e, f, -t), (a, c, -t)], *cap, (-(f - c), (e - a), 0)); not b.lod and b.strip((a, c), (e, f), .18, .06, *cap)
        if kind == 'pin' and not b.lod:
            for f in (0, .33, .66, 1): [(b.box((q * w / 2 * (1 - f) * .97, H + h * f + .75, -t / 2 + .05), (.42, 1.5, .5), *wall), b.spire(q * w / 2 * (1 - f) * .97, H + h * f + 1.55, -t / 2 + .05, .5, .7, *cap, fin=False)) for q in ((-1, 1) if f < 1 else (0,))]
    if niches and not b.lod:
        for i in range(n - 1):
            ww = w * (1 - (i + 1.0) / n) - .3; m = max(1, int(ww / .95)); y = H + s * i + .1
            for x in spread(ww, m):
                o = win(x, y + .12, .5, s * .78, sh='point'); mid = abs(x) < .3 and i < 3; b.shape(o, .012, 24 if mid else 3, (.4 + .2 * b.rnd('ng', i, x),) * 3 if mid else T(3, '#efe6d2')); b.around(o, .09, .05, *wall)
def hanse(b, i, w, d, fl, det=False):
    wall = [(10, T(10, '#a8513c')), (10, T(10, '#93422f')), (3, T(3, '#ecdfc0')), (10, T(10, '#b0583f')), (10, T(10, '#7f3a2c')), (3, T(3, '#d8a35a')), (10, T(10, '#a24a36')), (10, T(10, '#994733'))][i % 8]; cap = b.stone = (9, T(9, '#e6dcc6')); g, u = 3.6, 2.8; H = g + u * (fl - 1); n = max(2, round(w / 1.75)); xs = spread(w, n, .25); di = n // 2 if i % 2 == 0 else 0; gr = T(12, ('#2f5a45', '#7a2f25', '#2f4f6b')[i % 3]); wk = dict(sh='seg', nh=4, nv=1, frame=T(3, '#f2ecdf'), t=0, sl=cap)
    rest(b, w, d, H, wall if wall[0] == 10 else (10, T(10, '#9a4a36')), det, fl, sh='seg', frame=T(3, '#f2ecdf'))
    with b.on(0, w, d):
        ops = [door(x, 1.3 if w < 7 else 1.6, 2.8, y=.34, sh='point', leaf=gr, t=.24, trim=cap if i % 2 else (10, T(10, '#6f3226'))) if j == di else win(x, 1.15, 1.0, 2.0, **wk) for j, x in enumerate(xs)]; b.face(w, g, *wall, ops); b.lamp(xs[di] + (1.05 if di < n - 1 else -1.05), 2.75, .02)
        for f in range(1, fl):
            y = g + u * (f - 1); b.face(w, u, *wall, [door(x, 1.2, 2.0, y=y + .35, sh='seg', leaf=gr, k2=1) | {'k': 'hatch'} if (f == fl - 1 and i % 2 == 0 and x == min(xs, key=abs)) else win(x, y + .6, .95, 1.8, shut=gr if i in (2, 5) else None, **wk) for x in xs], y=y); b.band(w, y - .02, y + .14, .06, *cap, big=f == 1)
            for x in [(a + c) / 2 for a, c in zip(xs, xs[1:])]: b.strip((x, y + .75), (x, y + 1.5), .06, .03, 26, IRON); b.strip((x - .2, y + 1.1), (x + .2, y + 1.1), .06, .03, 26, IRON)
        b.band(w, H - .1, H + .1, .1, *cap, big=True); h = w * .78; k = ('step', 'step', 'curve', 'pin')[i % 4]; stepgable(b, w, H, h, min(7, max(4, round(w * .78 / .95))), wall, cap, kind=k)
        if i % 2 == 0 and not det: y = H + h * .62; b.bx((0, y, .7), (.2, .24, 1.6), 12, T(12, '#4c3626'), 'xXyYZ'); b.tube([(0, y - .1, 1.3), (0, y - 2.6, 1.3)], .025, 4) if not b.lod else 0; b.bx((0, y - 2.7, 1.3), (.1, .22, .1), 26)
        if i == 1: b.oriel(xs[-1], g + .3, 1.5, 2.2, .6, *wall, 2, (0, T(0, '#9c4a34')), nh=3)
        street(b, i, w)
    r = (0, T(0, ('#a84a30', '#9a432c', '#b05238')[i % 3])); b.roof(-w / 2, w / 2, -d / 2, d / 2 - .3, H, w * .74, 0, .02, *r, axis='z', wall=(10, T(10, '#9a4a36')), thick=.1)
    [b.dormer(0, 0, 0, 0, 0, 0, W, wall) for _ in ()]; b.chimney(w * .22, -d * .25, H + w * .3, w * .3 + 1.6, .7, 10, T(10, '#8a4433'), pots=2)
# ---------------------------------------------------------------- nordic
def nordic(b, i, w, d, fl, det=False):
    c = ('#8c2a1e', '#c4802c', '#54381f', '#96321f', '#d9cfb8', '#7a2419', '#b06a26', '#3f2b1c')[i % 8]; ly = 11 if i % 2 else 12; wall = (ly, T(ly, c)); wh = (12, T(12, '#e9e3d4')) if i % 8 != 4 else (12, T(12, '#7a2c20')); b.stone = wh; g, u = 2.8, 2.55; H = .5 + g + u * (fl - 1); n = max(2, round(w / 2.2)); xs = spread(w, n, .25); di = i % n; turf = i in (1, 5) or det; rf = (17, T(17, '#5f7d35')) if turf else (31, T(31, ('#6b6257', '#5a4a3a', '#756a5c')[i % 3])); h = w * .6
    for s in range(4):
        L = w if s % 2 == 0 else d
        with b.on(s, w, d): b.face(L, .5, 7, W); b.band(L, .42, .56, .05, 12, T(12, '#4a3524'))
    dt = T(12, ('#2f5a4a', '#23405c', '#8c2a1e', '#e0b04a')[i % 4])
    for s in (1, 2, 3):
        L = w if s == 2 else d
        with b.on(s, w, d): b.face(L, H - .5, *wall, [win(x, 1.5 + f * 2.6, .8, 1.1, t=.12, nh=2, sill=False) for f in range(fl) for x in spread(L, 2, .6)] if (s == 2 or det) else [], y=.5); [b.strip((q * (L / 2 - .1), .5), (q * (L / 2 - .1), H), .2, .05, *wh) for q in (-1, 1)]
    with b.on(0, w, d):
        ops = [door(x, 1.1, 2.1, y=.5, leaf=dt, t=.15) if j == di else win(x, 1.35, .95, 1.25, t=.14, nh=3, fl=.4) for j, x in enumerate(xs)]; b.face(w, g, *wall, ops, y=.5); b.lamp(xs[di] + .95, 2.55, .02); b.bx((xs[di], 2.85, .4), (1.8, .1, .9), *rf); [b.brace(xs[di] + q * .75, 2.8, 0, .6) for q in (-1, 1)]
        for f in range(1, fl):
            y = .5 + g + u * (f - 1); hat = f == fl - 1 and i % 3 == 0; b.face(w, u, *wall, [(door(x, 1.2, 1.9, y=y + .3, leaf=T(12, '#3f2b1c'), t=.13) | {'k': 'hatch'}) if hat and x == min(xs, key=abs) else win(x, y + .75, .9, 1.25, t=.14, nh=3, fl=.3) for x in xs], y=y); b.band(w, y - .1, y + .1, .06, *wh, big=True)
            if i in (2, 7) and f == 1:   # open gallery on the wharf houses
                b.balcony(0, y, w - .3, 0, 'wood', 1.0); [b.brace(q * (w / 2 - .5), y - .1, 0, .8) for q in (-1, 1)]
        [b.strip((q * (w / 2 - .1), .5), (q * (w / 2 - .1), H), .2, .06, *wh, big=True) for q in (-1, 1)]
    z = d / 2; b.roof(-w / 2, w / 2, -d / 2, z, H, h, .55, .12, *rf, axis='z', wall=(12, T(12, c)), thick=.3 if turf else .14, sag=.1)
    with b.on(0, w, d):
        mw(b, 0, H + .55, .9, 1.1, trim=wh, nh=3); b.band(w, H - .1, H + .1, .07, *wh, big=True); bb = mul(wh[1], .95)
        for q in (-1, 1): b.strip((q * (w / 2 + .14), H - .32), (q * -.0, H + h - .12), .3, .06, 12, bb, z=.56, big=True); (i % 3 == 2 or turf) and b.strip((0, H + h - .2), (q * .75, H + h + .7), .2, .06, 12, bb, z=.56, ends=True)
        if i % 3 == 0: y = H + h * .72; b.bx((0, y, .9), (.18, .2, 1.8), 12, T(12, '#3f2b1c'), 'xXyYZ'); b.bx((0, y - 1.5, 1.5), (.03, 2.8, .03), 28, W, 'xXzZ'); b.bx((0, y - 2.95, 1.5), (.12, .2, .12), 26)
        (i % 2 == 0) and b.logs(xs[(di + 1) % n], .35, min(1.8, w / n), .8); (i % 2) and street(b, i, w)
    if turf and not b.lod: [b.plant((b.rnd('t', q) - .5) * w * .8, H + h * (1 - abs(2 * (b.rnd('t', q) - .5) * .8)) - .02, (b.rnd('u', q) - .5) * d * .8, .22, .3, '#7d9440') for q in range(12)]
    b.chimney(w * .18, -d * .2, H + h * .45, h * .55 + 1.1, .75, 7, W, pots=0)
# ---------------------------------------------------------------- maghreb
def lattice_box(b, x, y, w, h, d, t, z=0):
    """Wooden screened balcony."""
    lt = (12, t); b.box((x, y + h / 2, z + d / 2), (w, h, d), 12, mul(t, .6), 'xXyYZ')
    if b.lod: return
    for o in (y + .05, y + h * .33, y + h - .05): b.box((x, o, z + d / 2 + .02), (w + .08, .1, d + .08), *lt)
    [b.strip((u, y), (u, y + h), .07, .03, *lt, z=z + d) for u in [x - w / 2 + w * k / 4 for k in range(5)]]; n = int(w / .16); [b.strip((x - w / 2 + w * (k + .5) / n, y + h * .35), (x - w / 2 + w * (k + .5) / n, y + h * .93), .025, .015, *lt, z=z + d) for k in range(n)]; [b.strip((x - w / 2, y + h * v), (x + w / 2, y + h * v), .025, .02, *lt, z=z + d) for v in (.45, .55, .65, .75, .85)]
    [b.brace(x + q * (w / 2 - .1), y, z, d * .9, t, .1) for q in (-1, 1)]; b.poly([(x - w / 2 - .12, y + h, z + d + .15), (x + w / 2 + .12, y + h, z + d + .15), (x + w / 2 + .12, y + h + .35, z), (x - w / 2 - .12, y + h + .35, z)], 0, T(0, '#3f8a63'), (0, 1, 1))
def maghreb(b, i, w, d, fl, det=False):
    wall = [(3, T(3, c)) for c in ('#f7f3e8', '#ecd5a8', '#f8f5ec', '#e2b48a', '#f6f1e4', '#f8f4ea', '#e8cfa0', '#f7f3e8')][i % 8]; b.stone = (9, T(9, '#d9c49a')); tl = (5, T(5, ('#2c6f8f', '#2f7a58', '#2f6aa3', '#b5562e')[i % 4])); leaf = T(12, ('#2d6c86', '#3f6f4c', '#6b4527', '#2b5f94')[i % 4]); wd = T(12, '#6b4527'); g, u = 3.4, 3.0; H = g + u * (fl - 1)
    hs = H + (b.rnd('par') - .5) * .6; rest(b, w, d, hs, wall, det, fl, sh='horse')
    n = max(2, round(w / 2.6)); xs = spread(w, n, .35); di = i % n
    with b.on(0, w, d):
        D = door(xs[di], 1.45, 2.7, sh='horse', leaf=leaf, t=.0); ops = [D] + [win(x, 1.9, .55, .8, sh='horse', lattice=wd, sill=False) for j, x in enumerate(xs) if j != di]; bl = i in (3, 5)
        if bl: b.face(w, 1.3, 5, T(5, '#5f9cc4' if i == 5 else '#c96f3a'), ops, draw=False)
        b.face(w, g - (1.3 if bl else 0), *wall, ops, y=1.3 if bl else 0)
        b.strip((D.x - 1.15, 0), (D.x - 1.15, 3.1), .24, .05, *tl); b.strip((D.x + 1.15, 0), (D.x + 1.15, 3.1), .24, .05, *tl); b.strip((D.x - 1.27, 3.1), (D.x + 1.27, 3.1), .24, .05, *tl, ends=True); b.around(D, .17, .06, *b.stone); b.lamp(D.x + 1.5 if D.x < w / 2 - 1.8 else D.x - 1.5, 2.5, .02)
        for f in range(1, fl):
            y = g + u * (f - 1); sc = [j for j in range(n) if (j + i + f) % 3 == 0]; b.face(w, hs - H + u if f == fl - 1 else u, *wall, [win(x, y + .8, .75, 1.35, sh='horse', lattice=wd if (j + f) % 2 else None, t=.12, trim=tl if (i + j) % 2 else b.stone, nh=2) for j, x in enumerate(xs) if j not in sc], y=y); [lattice_box(b, xs[j], y + .45, 1.5, 1.95, .7, wd) for j in sc]
        [b.cyl((x, H - .55, 0), .07, .07, .4, 5, 23, W, axis=(0, 0, 1)) for x in spread(w, int(w / .75))] if not b.lod else 0
        if i in (1, 6): b.awning(xs[(di + 1) % n], 3.0, .05, 2.0, 1.4, '#a8452c' if i == 1 else '#c98a2f')
        street(b, i, w)
    b.poly([(-w / 2, hs - .75, -d / 2), (w / 2, hs - .75, -d / 2), (w / 2, hs - .75, d / 2), (-w / 2, hs - .75, d / 2)], 3, T(3, '#dcc9a4'), (0, 1, 0), .8)
    for s in range(4):
        L = w if s % 2 == 0 else d
        with b.on(s, w, d): b.box((0, hs - .3, -.13), (L, .9, .26), *wall, 'zY'); b.band(L, hs - .18, hs - .02, .06, *(b.stone if s == 0 else wall)); (s == 0 and i % 3 != 2) and b.crenel(L, hs + .15, -.14, *wall, w=.55, g=.35, h=.6, t=.25, kind='step')
    rw, rd = w * .45, d * .4; q = 1 if i % 2 else -1; x, z = q * (w / 2 - rw / 2 - .02), -d / 2 + rd / 2 + .02
    if i % 4 == 2: b.box((0, hs + .2, z), (rd, 1.9, rd), *wall, 'xXzZY'); b.dome(0, hs + 1.15, z, rd * .46, *wall, n=12, h=1.05)
    else:
        b.box((x, hs + .75, z), (rw, 3, rd), *wall, 'xXzZY')
        with b.at(move(x, 0, z + rd / 2)): mw(b, 0, hs - .7, .85, 1.9, sh='horse', shut=leaf, glass=False, trim=wall)
        with b.at(move(x, hs + 2.25, z + rd / 2 - .1)): b.crenel(rw, 0, 0, *wall, w=.5, g=.35, h=.5, t=.22, kind='step')
    b.laundry(-w * .4, w * .4, hs + 1.2, d * .15); not b.lod and [b.box((s * w * .42, hs + .25, d * .15), (.07, 2.0, .07), 12, W, 'xXzZY') for s in (-1, 1)]; b.pot(-q * w * .3, hs - .75, d * .3)
# ---------------------------------------------------------------- ottoman
def ottoman(b, i, w, d, fl, det=False):
    st = b.stone = (7, T(7, '#a89a80')); c = ('#a34a33', '#d6a24e', '#7c5a3a', '#8fa08a', '#e6d9bb', '#9c5b3a', '#6b8299', '#c98f4a')[i % 8]; ly = 11 if i % 3 != 1 else 5; up = (ly, T(ly, c)); wd = T(12, '#5a3f28'); wh = T(12, '#e4dac4'); g, u = 3.1, 2.9; H = g + u * (fl - 1); n = max(2, round(w / 2.2)); xs = spread(w, n, .2); di = i % n; j0 = .7
    rest(b, w, d, H, up, det, fl, st, g, t=.1, trim=(12, wd))
    with b.on(0, w, d):
        b.face(w, g, *st, [door(x, 1.35, 2.4, sh='arch', leaf=T(12, '#5f3d24'), t=.18, trim=(10, T(10, '#a55a40'))) if j == di else win(x, 1.35, .75, 1.0, grille=True, t=.14, trim=(10, T(10, '#a55a40'))) for j, x in enumerate(xs)]); [b.band(w, y, y + .14, .015, 10, T(10, '#a55a40')) for y in (2.75,)]; b.lamp(xs[di] + 1.0, 2.35, .02); street(b, i, w)
    z = d / 2
    for f in range(1, fl):
        y = g + u * (f - 1); full = (i + f) % 3 != 0 or w < 5.6; cw = w if full and f > 1 else w * (.5 if w > 6 else .6); cx = 0 if i % 2 == 0 else (w - cw) / 2 * (1 if i % 4 == 1 else -1); wk = dict(t=.1, trim=(12, wh if i % 2 else wd), nh=3, lattice=mul(wd, 1.3) if i % 3 == 0 else None, sill=False, frame=wh)
        zf = z
        with b.at(move(0, 0, zf)):   # wall behind the oriel
            free = [x for x in xs if abs(x - cx) > cw / 2 + .4]; b.face(w, u, *up, [win(x, y + .75, .8, 1.6, **wk) for x in free], y=y); b.band(w, y - .1, y + .12, .07, 12, wd, big=True)
            b.oriel(cx, y, cw, u, j0, *up, max(2, round(cw / 1.05)), None, hh=1.6, yy=.75, **{k: v for k, v in wk.items() if k != 'sill'}); [b.strip((cx + q * (cw / 2 - .07), y), (cx + q * (cw / 2 - .07), y + u), .14, .05, 12, wd, z=j0, big=True) for q in (-1, 1)]
            for yy in (y + .08, y + .62, y + u - .12): b.strip((cx - cw / 2, yy), (cx + cw / 2, yy), .15, .05, 12, wd, z=j0, big=yy < y + .3)
            if f == fl - 1 or cw < w: b.poly([(cx - cw / 2, y + u, 0), (cx + cw / 2, y + u, 0), (cx + cw / 2, y + u, j0), (cx - cw / 2, y + u, j0)], 13, W, (0, 1, 0))
    r = (0, T(0, ('#a8603e', '#9c5638', '#b06a45')[i % 3])); b.hiproof(w, d + j0, H, 1.7, .75 if det else .62, *r, cz=j0 / 2, soffit=wd, rafters=.6); b.chimney(w * .25, -d * .15, H + .6, 2.4, .55, 3, T(3, '#efe6d2'), kind='cap')
    if i in (1, 4): b.laundry(-w / 2 + .3, w / 2 - .3, g - .25, d / 2 + .35)
    if i in (2, 7) or det:
        with b.on(0, w, d): b.vine(xs[(di + 1) % n] + .6, .1, 2.9, 1.4, z=.08)
# ---------------------------------------------------------------- aegean
def aegean(b, i, w, d, fl, det=False):
    wall = (3, T(3, ('#fbf9f4', '#fbf9f4', '#f8f2e4', '#fbf9f4', '#fbf9f4', '#f3e3c4', '#fbf9f4', '#fbf9f4')[i % 8])); bl = T(12, ('#2467b0', '#2f7fc0', '#1f5a9c', '#3a8cc4')[i % 4]); bt = (5, T(5, ('#3a7fc0', '#5ca3d0')[i % 2])); b.stone = wall; g, u = 3.0, 2.8; H = g + u * (fl - 1); n = max(2, round(w / 2.5)); xs = spread(w, n, .3); di = i % n; stair = w >= 5.8 and fl > 1 and i % 2 == 1; back = 1.25 if stair else 0; z = d / 2 - back; dd = d - back; cz = -back / 2
    with b.at(move(0, 0, cz)): rest(b, w, dd, H, wall, det, fl, shut=bl)
    with b.at(move(0, 0, z)):
        for f in range(fl):
            y = g + u * (f - 1) if f else 0; ops = []
            for j, x in enumerate(xs):
                if f == 0 and j == di: ops.append(door(x, 1.1, 2.25, sh='arch' if i % 2 else 'rect', leaf=bl, t=.12, trim=bt))
                elif f == 1 and stair and j == n - 1: ops.append(door(x, 1.0, 2.1, y=y + .02, leaf=bl, t=.12, trim=bt) | {'k': 'hatch'})
                elif stair and f == 0 and x > -w / 2 + 2.2: ops.append(win(x, .5, .9, 1.0, sh='arch', sill=False, shut=None))
                else: ops.append(win(x, y + .95, .75, 1.15, shut=bl, t=.1, trim=bt, fl=.6, bal='wood' if f == 1 and j == 0 and i % 3 == 0 else None))
            b.face(w, u if f else g, *wall, ops, y=y)
        b.lamp(xs[di] + .85 if xs[di] < w / 2 - 1.2 else xs[di] - .85, 2.2, .02)
        if stair:   # steps along the front, climbing to the right
            m = 6 if b.lod else 12; L = w - 1.35; x1 = xs[-1] - .55; x0 = max(-w / 2 + 1.75 if di == 0 else -w / 2, x1 - 3.4)
            for k in range(m): a = x0 + (x1 - x0) * k / m; e = x0 + (x1 - x0) * (k + 1) / m; hh = g * (k + 1) / m; b.box(((a + e) / 2, hh / 2, back / 2), (e - a, hh, back), *wall, 'xYZ')
            b.box(((x1 + w / 2) / 2, g / 2, back / 2), (w / 2 - x1, g, back), *wall, 'xXYZ')
            if not b.lod: o = Op(x=(x1 + w / 2) / 2, y=0, w=1.0, h=1.9, sh='arch'); b.shape(o, back + .015, 12, T(12, '#2a241e'), .4); b.pot(w / 2 - .25, g, back - .25, .8); b.pot(x0 + .2, g / m, back - .2, .6); [b.strip((x0 + (x1 - x0) * k / m, g * (k + 1) / m), (x0 + (x1 - x0) * (k + 1) / m, g * (k + 1) / m), .07, .02, 5, T(5, '#7fb2d8'), z=back) for k in range(0, m)]
        else: street(b, i, w)
        if i in (0, 5, 6): b.vine(xs[(di + 1) % n] + .55, .1, H - .3, 1.8, fl='#cf2f86' if i != 5 else '#e08a2a')
        if i in (2, 7) or det:   # vine arbour
            x = xs[(di + 1) % n]; b.box((x, 2.5, .75), (2.4, .1, 1.5), 12, T(12, '#6f5236')) if b.lod else [b.box((x + q * 1.1, 1.25, 1.4), (.1, 2.5, .1), 12, W, 'xXzZ') for q in (-1, 1)] + [b.box((x + q * .55, 2.52, .75), (.08, .08, 1.7), 12) for q in (-2, -1, 0, 1, 2)] + [b.plant(x + (b.rnd('p', q) - .5) * 2.2, 2.5, .2 + b.rnd('r', q) * 1.3, .35, .3, '#5a7d33') for q in range(12)]; b.bench(x, .5)
    kind = ('vault', 'flat', 'dome', 'vault', 'flat', 'flat', 'vault', 'flat')[i % 8] if not det else 'flat'
    if kind == 'vault': b.vault(w, dd, H, w * .3, *wall, cz=cz); (not b.lod) and [mw(b, 0, H + .25, .6, .9, sh='arch', trim=bt, z=z)]
    else:
        b.poly([(-w / 2, H - .1, cz - dd / 2), (w / 2, H - .1, cz - dd / 2), (w / 2, H - .1, cz + dd / 2), (-w / 2, H - .1, cz + dd / 2)], *wall, (0, 1, 0), .9)
        for s in range(4):
            L = w if s % 2 == 0 else dd
            with b.on(s, w, dd, 0, 0, cz): b.box((0, H + .15, -.17), (L, .5, .34), *wall, 'xXzZ'); b.vault(.34, L, H + .4, .12, *wall, 4, ends=False) if False else b.box((0, H + .42, -.17), (L, .06, .26), *wall, 'xXzZY')
        if kind == 'dome': b.dome(0, H + .35, cz, min(w, dd) * .33, 5, T(5, '#3c86c8') if i == 2 or det else wall[1], n=14, drum=.7, dw=wall)
        elif i % 2: b.box((w * .22, H + 1.1, cz - dd * .22), (w * .5, 2.4, dd * .45), *wall, 'xXzZY'); [mw(b, w * .22, H + .05, .8, 1.9, sh='arch', glass=False, shut=bl, trim=bt, z=cz)] if not b.lod else 0; b.laundry(-w * .4, w * .4, H + 1.5, cz + dd * .25)
    b.box((-w * .3, H + 1.0, cz - dd * .3), (.55, 1.6 + (w * .3 if kind == 'vault' else 0), .55), *wall, 'xXzZY'); (not b.lod) and b.spire(-w * .3, H + 2.0 + (w * .15 if kind == 'vault' else 0), cz - dd * .3, .6, .35, *wall, fin=False)
HOUSE = dict(iberian=iberian, italian=italian, french=french, english=english, hanse=hanse, nordic=nordic, maghreb=maghreb, ottoman=ottoman, aegean=aegean)
