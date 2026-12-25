"""Builds the ships of 1530. usage: vt.py blend ships.py <ship id or all> [preview folder]. Writes Resources/Voyage/Ships/<id>.fbx (meshes, each around its own pivot),
<id>.json (rigging lines, pivots, crew places... read by ShipView) and ArtSource/shipart/geo/<id>.json (one entry of ship_geometry.json, joined by geometry.py)."""
import os, sys, json; HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from hull import *
OUT = os.path.join(HERE, '../../Game/Assets/Voyage/Resources/Voyage/')
JS = os.environ['VSCRATCH'] + '/stage/shipart/Game/Assets/Voyage/Resources/Voyage/' if os.environ.get('VSCRATCH') else OUT  # json files go through the private copy
SPEC = {s['id']: s for s in json.load(open(OUT + 'Data/ships.json', encoding='utf-8-sig'))}
# hull: arguments of Hull. aft / fore: castles from low to high (s limit, floor above the deck, bulwark height). mast: z at deck, radius, rake, sails.
# sq: node -> (yard y, foot y, head width, foot width); la: node -> (tack z, tack y, length along the ship, height, mast point as share of the yard)
C = {
 'barca': dict(hull=dict(hm=.78, p1=2.1, p2=1.8, th=.1, sm=.52, fl=1.6, fh=2.1, ml=1.0, mh=.75, al=1.6, ah=2.2, tw=.42, t0=.5, t1=1.0, rk=.17, ra=.05, sa=.35, sf=.75, bul=.32, wl=.72, stemh=.65), col=OAK, draft=1.36,
    bands=[(.72, 1, PNT, BLUE)], wales=[.62], masts=[dict(z=1.9, r=.13, rake=.05, sh=2, head=1.2)], la={'sail0': (6.9, 2.95, 10.4, 11.6, .47)}, guns=[(-.6, 's')]),
 'caravel': dict(hull=dict(hm=.74, p1=2.3, p2=1.85, th=.35, sm=.54, fl=1.6, fh=2.3, mh=.68, al=1.6, ah=2.4, tw=.56, t0=.62, t1=1.05, rk=.19, ra=.055, sa=.95, sf=1.0, bul=.78, wl=.76, stemh=.75), col=TAR, draft=2.28,
    bands=[(.80, .90, PNT, OCHRE), (.90, 1, PNT, GREEN)], wales=[.30, .52, .75], aft=[(.36, 1.25, .72)], masts=[dict(z=3.6, r=.20, rake=.045, sh=4, head=1.3), dict(z=-5.6, r=.13, rake=-.03, sh=2, head=.9)],
    la={'sail0': (10.0, 4.95, 13.6, 14.4, .47), 'sail1': (-1.5, 6.35, 8.2, 9.2, .5)}, guns=[(-1.0, 'd'), (1.2, 'd')], boomkin=1.6),
 'redonda': dict(hull=dict(hm=.74, p1=2.3, p2=1.85, th=.38, sm=.54, fl=1.65, fh=2.4, mh=.66, al=1.65, ah=2.4, tw=.55, t0=.64, t1=1.05, rk=.18, ra=.055, sa=1.05, sf=.9, bul=.85, wl=.70, stemh=.4), col=TAR, draft=2.52,
    bands=[(.80, .90, PNT, OCHRE), (.90, 1, PNT, RED)], wales=[.30, .52, .75], aft=[(.37, 1.55, .8), (.15, 3.1, .6)], fore=[(.86, .95, .6)], masts=[dict(z=8.2, r=.19, rake=.06, sh=3, head=1.3, pole=1.6), dict(z=-.4, r=.25, rake=.02, sh=5, head=1.4), dict(z=-7.8, r=.15, rake=-.03, sh=2, head=.9)],
    sq={'sail0': (14.0, 6.3, 10.2, 11.6)}, la={'sail1': (6.2, 5.6, 14.6, 15.4, .45), 'sail2': (-4.2, 8.6, 8.0, 9.6, .46)}, guns=[(-2.6, 'd'), (-.2, 'd'), (2.2, 'd'), (4.6, 'd')], sprit=(4.6, 24), boomkin=1.8, boat=(1.6, 0)),
 'cog': dict(hull=dict(hm=.80, p1=2.6, p2=2.1, th=.12, sm=.52, fl=1.9, fh=2.4, mh=.62, al=1.8, ah=2.4, tw=.50, t0=.70, t1=1.25, rk=.20, ra=.10, round=False, sa=.8, sf=.9, bul=.9, wl=.70, stemh=.7, keelw=.17), col=(.92, .74, .52), draft=2.9,
    bands=[], wales=[.2, .38, .56, .74, .92], clinker=True, aft=[(.36, 2.15, .95)], fore=[(.86, 1.75, .85)], masts=[dict(z=.4, r=.33, rake=0, sh=6, head=1.6, top=.85, pole=2.2), dict(z=-7.6, r=.15, rake=-.02, sh=2, head=.9)],
    sq={'sail0': (18.0, 5.9, 13.6, 14.8)}, la={'sail1': (-4.6, 8.9, 6.8, 8.4, .46)}, guns=[(-3.0, 'd'), (3.0, 'd')], sprit=(4.2, 28), boomkin=1.6, boat=(2.4, 1.2)),
 'nao': dict(hull=dict(hm=.70, p1=2.7, p2=2.1, th=.42, sm=.53, fl=1.9, fh=2.9, mh=.55, al=1.75, ah=2.5, tw=.56, t0=.66, t1=1.10, rk=.17, ra=.065, sa=1.5, sf=1.2, bul=.95, wl=.62, stemh=.0, keelw=.17), col=TAR, draft=3.05,
    bands=[(.90, 1, PNT, RED)], wales=[.10, .28, .46, .66, .86], skids=True, aft=[(.40, 1.95, .85), (.20, 3.85, .75)], beak=dict(s=.80, y=1.05, nose=2.6, h=1.75, r=.8), masts=[dict(z=9.8, r=.30, rake=.05, sh=4, head=1.4, top=.75, pole=3.0), dict(z=.4, r=.45, rake=0, sh=7, head=1.6, top=1.35, tm=(29.3, .2)), dict(z=-8.6, r=.2, rake=-.03, sh=3, head=1.0)],
    sq={'sail0': (18.0, 10.2, 12.2, 13.6), 'sail1': (18.4, 7.2, 16.4, 17.6), 'sail2': (26.2, 19.5, 6.6, 12.4)}, la={'sail3': (-4.4, 11.1, 11.2, 12.6, .40)}, guns=[(-7.4, 'p', .77), (-4.8, 'p', .76), (-2.2, 'p', .76), (3.0, 'p', .76), (5.6, 'p', .77), (-1.6, 'd'), (1.6, 'd'), (4.2, 'd')], sprit=(8.0, 30), spritsail=True, boomkin=2.2, boat=(2.2, 1.6), shields=True),
 'galley': dict(hull=dict(hm=.75, p1=2.3, p2=2.0, th=.1, sm=.52, fl=2.0, fh=2.4, mh=.8, al=1.9, ah=2.3, tw=.35, t0=.5, t1=1.1, rk=.13, ra=.07, sa=1.0, sf=.55, bul=.35, wl=.58, stemh=.1, ex=3.0), col=RED, draft=1.3,
    bands=[(.0, .5, PLK, TAR), (.8, 1, PNT, OCHRE)], wales=[.45, .78], galley=True, masts=[dict(z=10.6, r=.27, rake=.05, sh=4, head=1.3, top=.7), dict(z=-4.4, r=.21, rake=.02, sh=3, head=1.1)],
    la={'sail0': (19.0, 3.9, 18.6, 15.0, .46), 'sail1': (1.7, 3.8, 13.4, 11.8, .47)}, guns=[(19.2, 'b', 0), (19.0, 'b', -.8), (19.0, 'b', .8), (18.8, 'b', -1.55), (18.8, 'b', 1.55)]),
 'galleon': dict(hull=dict(hm=.66, p1=2.6, p2=2.05, th=.50, sm=.54, fl=1.75, fh=2.6, mh=.62, al=1.7, ah=2.5, tw=.66, t0=.60, t1=.90, rk=.15, ra=.07, sa=1.7, sf=.8, bul=.95, wl=.55, stemh=-.4, keelw=.19), col=TAR, draft=3.05,
    bands=[(.78, .90, PNT, OCHRE), (.90, 1, PNT, RED)], wales=[.10, .24, .58, .78], aft=[(.42, 1.95, .85), (.21, 3.9, .8)], fore=[(.79, 1.75, .8, .935)], head=True, gallery=True, masts=[dict(z=12.6, r=.36, rake=.045, sh=5, head=1.5, top=1.05, tm=(28.4, .18)), dict(z=.8, r=.48, rake=0, sh=8, head=1.7, top=1.4, tm=(32.2, .22)), dict(z=-11.0, r=.24, rake=-.03, sh=3, head=1.1, top=.7)],
    sq={'sail0': (19.0, 10.1, 13.0, 14.0), 'sail1': (27.0, 20.2, 7.4, 11.6), 'sail2': (21.0, 8.6, 16.4, 17.6), 'sail3': (30.2, 22.4, 8.6, 14.0)}, la={'sail4': (-6.2, 12.6, 12.0, 13.4, .40)}, guns=[(z, 'p', .80) for z in (-12.0, -9.4, -6.8, -4.2, -1.6, 2.4, 5.0, 7.6, 10.2)] + [(-3.0, 'd'), (-.6, 'd'), (2.2, 'd'), (4.6, 'd'), (7.0, 'd')], sprit=(10.5, 27), spritsail=True, boomkin=2.6, boat=(3.0, 0)),
}
def P3(p): return [round(float(v), 3) for v in p]

class Ship:
    def __init__(s, id):
        s.id = id; s.c = C[id]; s.sp = SPEC[id]; s.rudw = .72 * s.sp['rudderArea'] / (s.c['draft'] * .93); s.h = Hull(s.sp['length'], s.sp['beam'], s.sp['depth'], **s.c['hull']); s.ropes = []; s.run = []; s.pts = {}; s.crew = []; s.guns = []; s.flags = []; s.lamps = []; s.fl = []
        h = s.h; aft = s.c.get('aft', []); s.waist = (aft[0][0] if aft else .03, s.c['fore'][0][0] if s.c.get('fore') else s.c['beak']['s'] if 'beak' in s.c else .985)
        s.sails = []; s.masts = []
        for i, m in enumerate(s.c['masts']):
            my = [n for n in list(s.c.get('sq', {})) + list(s.c.get('la', {})) if s.node(n)['mast'] == i]; low = my[0]; y0 = s.floor_at(m['z']) if not s.c.get('galley') else h.D
            if low in s.c.get('sq', {}): y1 = s.c['sq'][low][0] + m['head']
            else: t = s.c['la'][low]; y1 = t[1] + t[3] * t[4] + m['head']
            s.masts.append(dict(m, y0=y0 - .1, y1=y1, sails=my))
        for n in sorted(list(s.c.get('sq', {})) + list(s.c.get('la', {})), key=lambda q: int(q[4:])):
            q = s.node(n); mi = q['mast']; m = s.masts[mi]; zz = lambda y: m['z'] + m['rake'] * (y - m['y0'])
            if n in s.c.get('sq', {}):
                y, f, a, b = s.c['sq'][n]; r = m['r'] + .3 if n == m['sails'][0] else .42; pv = V(0, y, zz(y) + r); s.sails.append(dict(node=n, kind=0, mast=mi, pivot=pv, wh=a, wf=b, h=y - f - .1, area=q['area'], center=(0, (y + f) / 2, pv.z), size=((a + b) / 2, y - f), top=n != m['sails'][0]))
            else:
                z, y, w, H, k = s.c['la'][n]; sl = V(.0, y + H * k, m['z'] + m['rake'] * (y + H * k - m['y0'])); sl.x = m['r'] + .12; z = sl.z + w * k; T, Pk, Cw = V(0, y, z), V(0, y + H, z - w), V(0, y + H * .055, z - w * .93); s.sails.append(dict(node=n, kind=1, mast=mi, pivot=sl, T=T - V(0, sl.y, sl.z), P=Pk - V(0, sl.y, sl.z), C=Cw - V(0, sl.y, sl.z), area=q['area'], center=tuple((T + Pk + Cw) / 3), size=(w, H), top=False))
    def node(s, n): return next(q for q in s.sp['sails'] if q['node'] == n)
    def floors(s):
        """Walkable floors: (s0, s1, y function)."""
        h = s.h; r = [(s.waist[0], s.waist[1], h.deck)]
        for k in s.c.get('aft', []): r.append((0, k[0], lambda t, e=k[1]: h.deck(t) + e))
        for k in s.c.get('fore', []): r.append((k[0], k[3] if len(k) > 3 else 1, lambda t, e=k[1]: h.deck(t) + e))
        if 'beak' in s.c: b = s.c['beak']; r.append((b['s'], 1, lambda t: s.beak_y() + b['h']))
        return r
    def floor_at(s, z):
        t = s.h.s_at(z, s.h.D); return max([f(t) for a, b, f in s.floors() if a <= t <= b] or [s.h.deck(t)])
    def beak_y(s): b = s.c['beak']; return s.h.rail(.92) + b['y'] - .55
    def rope(s, r, mast, *p): s.ropes.append([r, mast, *[c for q in p for c in P3(q)]])
    # ---------------------------------------------------------------- hull
    def hull(s, q):
        m = SK(); h = s.h; c = s.c; D = h.D; w0, w1 = s.waist; h.shell(m, q, c['col'], c['bands']); Y = lambda k: (lambda t: lerp(h.wl, h.rail(t), k))
        if q < 2:
            for k in c['wales']: h.strip(m, Y(k), .0, 1, .20 if D > 2.5 else .12, .10 if D > 2.5 else .06, n=30 if q == 0 else 14)
        if c.get('clinker') and q == 0:
            for k in lin(9, .1, .96): h.strip(m, Y(k), 0, 1, .05, .035, PLK, mul(c['col'], .8), 22)
        open_ = s.id == 'barca'
        h.inner(m, w0 if not open_ else .02, w1, (h.deck if not open_ else (lambda t: .42 + .0 * t)), h.rail, .10 if D < 2.5 else .15, PNT, mul(OAK, .8), 22 if q == 0 else 9 if q == 1 else 4, captint=BLACK if not open_ else SPAR, rows=4 if open_ else 1)
        if q == 0 and not c.get('galley'):
            for sd in (1, -1): # stanchions inside the bulwark
                t = w0 + .02
                while t < w1 - .02: a, b = h.pos(t, h.deck(t), sd), h.pos(t, h.rail(t), sd); o = V(-sd * (.2 if D > 2.5 else .14), 0, 0); m.beam(a + o, b + o, .11, .13, PLK, TAR); t += .95 / h.L if D > 2.5 else .06
        if open_: s.barca(m, q)
        elif c.get('galley'): s.galley(m, q)
        else:
            h.floor(m, max(0, w0 - .02), min(w1 + .02, .985), h.deck, .1, q)
            s.castles(m, q)
            if q < 2: s.waistgear(m, q)
        if q == 0: s.details(m)
        return m
    def castles(s, m, q):
        h = s.h; c = s.c; prev = h.rail; lite = {'caravel': (OCHRE, OAK), 'redonda': (OCHRE, OAK), 'cog': (OAK, OAK), 'nao': (OCHRE, (.86, .66, .40)), 'galleon': (OCHRE, (.80, .55, .26))}[s.id]; low = h.deck; aft = c.get('aft', [])
        for i, (s1, e, b) in enumerate(aft):
            fl = lambda t, e=e: h.deck(t) + e; tp = lambda t, e=e, b=b: h.deck(t) + e + b; h.upper(m, 0, s1, prev, tp, .12, lite[1], q, [(.0, .34, PNT, lite[1]), (.34, .67, PNT, lite[0] if i == 0 else RED), (.67, 1, PNT, BLACK if i else GREEN if s.id == 'caravel' else RED)] if s.id != 'cog' else (), floor=fl, rows=3)
            h.floor(m, .004, s1 + .004, fl, .1, q, under=q == 0); y0 = low(s1); zb = h.bulkhead(m, s1 - (.0 if i == 0 else .0), y0, fl(s1), 1, .1, OAK, True, h.B > 5.5 and q == 0, 0 if s.id != 'galleon' else .0, q, RED if s.id != 'cog' else BLACK)
            hw = h.half(s1, fl(s1)) - .15; zr = lerp(h.za(fl(s1)), h.zs(fl(s1)), s1) - .08; lx = hw * .62; f1 = fl(s1) + .04
            if q == 0:
                rail(m, [(-hw, f1, zr), (-lx - .45, f1, zr)], .82, post=SPAR); rail(m, [(-lx + .45, f1, zr), (lx - .45, f1, zr)], .82, post=SPAR); rail(m, [(lx + .45, f1, zr), (hw, f1, zr)], .82, post=SPAR)
                for k in (-1, 1): ladder(m, k * lx, y0, zr + .3 + (fl(s1) - y0) * .55, fl(s1), zr + .1)
                t = .02
                while t < s1 - .01: h.rib(m, t, prev(t) + .05, tp(t) + .02, .09, .07, BLACK, PLK, 4); t += .85 / h.L
                h.strip(m, lambda t: lerp(prev(t), tp(t), .34), .0, s1, .10, .06, PNT, WHITE if s.id in ('nao', 'galleon') else BLACK, 14); h.strip(m, lambda t: lerp(prev(t), tp(t), .67), .0, s1, .10, .06, PNT, WHITE if s.id in ('nao', 'galleon') else BLACK, 14)
                if s.id in ('nao', 'galleon') and i == 0: # small cabin windows between the ribs
                    for t in lin(5, .06, s1 - .06):
                        for sd in (1, -1):
                            y = lerp(prev(t), tp(t), .5); window(m, hullT(h, t, y, sd), .36, .34)
            elif q == 1: m.beam((-hw, f1 + .8, zr), (hw, f1 + .8, zr), .16, .1, PLK, BLACK)
            if s.id == 'cog': s.crenels(m, tp, 0, s1, q)
            prev = tp; low = fl
        s.top_aft = prev; s.poop = low
        for s0, e, b, *r in c.get('fore', []):
            s1 = r[0] if r else 1.0; fl = lambda t: h.deck(t) + e; tp = lambda t: h.deck(t) + e + b; h.upper(m, s0, s1, h.rail, tp, .12, lite[1], q, [(.5, 1, PNT, lite[0])] if s.id != 'cog' else (), floor=fl, rows=2); h.floor(m, s0 - .004, min(s1, .985), fl, .1, q, under=q == 0); h.bulkhead(m, s0, h.deck(s0), fl(s0), -1, .1, OAK, e > 1.4, False, q=q)
            hw = h.half(s0, fl(s0)) - .15; zr = lerp(h.za(fl(s0)), h.zs(fl(s0)), s0) + .08; f1 = fl(s0) + .04
            if q == 0: rail(m, [(-hw, f1, zr), (-hw * .35, f1, zr)], .78, post=SPAR); rail(m, [(hw * .35, f1, zr), (hw, f1, zr)], .78, post=SPAR); ladder(m, 0, h.deck(s0), zr - .35 - e * .5, fl(s0), zr - .1, .7)
            if s.id == 'cog': s.crenels(m, tp, s0, 1, q)
            if s1 < 1: h.bulkhead(m, s1, h.deck(s1), tp(s1), 1, .0, lite[1], False, q == 0, q=q); h.floor(m, s1 - .01, .985, h.deck, .1, q)
        if 'beak' in c: s.beak(m, q, lite)
        # stern: windows, painted panel, gallery
        if q < 2 and s.id != 'cog':
            y = h.deck(0) + (aft[0][1] if aft else 0) * .45 + .25; z = h.za(y) - .01; n = {'caravel': 2, 'redonda': 2, 'nao': 4, 'galleon': 5}[s.id]; hw = h.half(0, y) * .8
            for i in range(n): window(m, move(lerp(-hw, hw, (i + .5) / n), y, z) @ rotY(180), .5 if n < 5 else .62, .55 if n < 5 else .72)
            m.beam((-h.half(0, y + .62) - .06, y + .62, h.za(y + .6) - .05), (h.half(0, y + .62) + .06, y + .62, h.za(y + .6) - .05), .14, .14, PNT, WHITE); m.beam((-h.half(0, y - .55) - .06, y - .55, h.za(y - .55) - .05), (h.half(0, y - .55) + .06, y - .55, h.za(y - .55) - .05), .14, .14, PNT, RED)
            if len(aft) > 1:
                y2 = h.deck(0) + aft[1][1] + .2; hw = h.half(0, y2) * .55
                for i in range(2 if n < 5 else 3): window(m, move(lerp(-hw, hw, (i + .5) / (2 if n < 5 else 3)), y2 - .75, h.za(y2 - .75) - .01) @ rotY(180), .46, .5)
            if c.get('gallery'):
                yg = y - .95; w = h.half(0, yg) + .55; zz = h.za(yg); m.box((0, yg, zz - .45), (w * 2, .14, 1.0), DK, DECK)
                if q == 0:
                    rail(m, [(-w, yg + .07, zz + .02), (-w, yg + .07, zz - .9), (w, yg + .07, zz - .9), (w, yg + .07, zz + .02)], .8, .32, RED, GOLD); [m.beam((x, yg - .1, zz - .85), (x * .92, yg - 1.0, zz), .12, .14, PNT, GOLD) for x in lin(6, -w * .93, w * .93)]
                else: m.beam((-w, yg + .85, zz - .9), (w, yg + .85, zz - .9), .12, .12, PNT, RED)
        s.lamps = []
        yt = prev(0); z0 = h.za(yt) - .28
        for x in ([0] if h.B < 8 else [-1.5, 0, 1.5]):
            k = {'caravel': .8, 'redonda': .9, 'cog': .8}.get(s.id, 1.15) * (1.25 if x == 0 and h.B > 8 else 1); s.lamps.append((x, yt + .55 * k + .25, z0)); lantern(m, x, yt + .25, z0, k, (x, yt - .1, h.za(yt) + .02)) if q == 0 else m.box((x, yt + .5 * k + .2, z0), (.36 * k, .55 * k, .36 * k), GLASS, W)
    def crenels(s, m, tp, a, b, q):
        h = s.h; n = int((b - a) * h.L / 1.15)
        for i in range(n + 1):
            t = lerp(a + .015, min(b, .97) - .01, i / n); [m.box(h.pos(t, tp(t), sd) + V(-sd * .06, .28, 0), (.13, .5, .6), PNT, OAK) for sd in (1, -1)]
        if a < .01: w = h.half(0, tp(0)); [m.box((x, tp(0) + .28, h.za(tp(0)) + .08), (.6, .5, .13), PNT, OAK) for x in lin(4, -w * .8, w * .8)]
    def beak(s, m, q, lite):
        """High forecastle of a carrack: a platform that reaches out over the stem to a blunt point, closed below, arcaded in the middle, open on top."""
        h = s.h; b = s.c['beak']; s0 = b['s']; yf = s.beak_y(); n = 13 if q == 0 else 7 if q == 1 else 4; S = lin(n, s0, 1); z0 = h.pos(s0, yf).z; zn = h.L / 2 + b['nose']; w0 = h.half(s0, h.rail(s0)) + .05; wn = .42; yu = yf + b['h']; yr = yu + b['r']
        O = [(lerp(wn, w0, (1 - (i / (n - 1)) ** 1.7)), lerp(z0, zn, (i / (n - 1)))) for i in range(n)]
        for sd in (1, -1):
            H = [h.pos(t, h.rail(t), sd) for t in S]; A = [V(sd * x, yf, z) for x, z in O]; B = [p + V(0, b['h'] * .52, 0) for p in A]; Cc = [p + V(0, b['h'], 0) for p in A]; Dd = [p + V(0, b['h'] + b['r'], 0) for p in A]
            for lo, hi, col, lay in ((H, A, s.c['col'], PLK), (A, B, lite[1], PNT), (B, Cc, lite[0], PNT)):
                for i in range(n - 1): P = [lo[i], lo[i + 1], hi[i + 1], hi[i]]; m.gf(P, lay, col, (sd, -.3 if lo is H else 0, .3), [(p.z * .8, p.y * .8) if lay == PLK else (p.y * .8, p.z * .8) for p in P])
            if q < 2:
                for L, t, col in ((A, .16, BLACK), (B, .09, WHITE), (Cc, .15, RED), (Dd, .12, BLACK)):
                    for a, bb in zip(L, L[1:]): m.beam(a, bb, t, t, PNT, col)
            if q == 0:
                for i in range(n):
                    m.beam(A[i], Dd[i], .10, .10, PLK, BLACK); m.beam(H[i] + V(sd * .02, 0, 0), A[i], .10, .10, PLK, BLACK)
                    if i < n - 2: # arcade: dark round-headed openings
                        a, d = Cc[i] - V(0, .12, 0), Cc[i + 1] - V(0, .12, 0); o = V(sd * .02, 0, .015); k = [(.2, -.62), (.8, -.62), (.8, -.25), (.67, -.1), (.5, -.04), (.33, -.1), (.2, -.25)]; m.poly([a.lerp(d, u) + V(0, v, 0) + o for u, v in k], FLAT, (.02, .015, .012), (sd, 0, .3), .3); m.tube([a.lerp(d, u) + V(0, v, 0) + o for u, v in k[2:]] + [a.lerp(d, .2) + V(0, -.62, 0) + o], .03, 4, FLAT, WHITE)
                    if i < n - 1:
                        for t in (.33, .66): p = A[i].lerp(A[i + 1], t) + V(0, b['h'], 0); m.beam(p, p + V(0, b['r'], 0), .055, .055, FLAT, OCHRE)
        for y, g in ((yf, 0), (yu, 1)):
            for i in range(n - 1): a, d = O[i], O[i + 1]; P = [V(-a[0], y, a[1]), V(a[0], y, a[1]), V(d[0], y, d[1]), V(-d[0], y, d[1])]; m.gf(P, DK, DECK, (0, 1, 0), [(p.x, p.z) for p in P]) if g else None; m.gf([p - V(0, .12, 0) for p in P], DK, mul(DECK, .7), (0, -1, 0), None, .5)
        for a, d in ((yf, yu), (yu, yr)) if q else ((yf, yu),): m.quad((-wn, a, zn), (wn, a, zn), (wn, d, zn), (-wn, d, zn), PNT, lite[1], (0, 0, 1))
        p = h.pos(1, h.rail(1)); m.poly((V(-.12, p.y, p.z), V(.12, p.y, p.z), V(wn, yf, zn), V(-wn, yf, zn)), PLK, s.c['col'], (0, -1, 1)); hw = w0 - .12
        m.poly((V(-hw, h.deck(s0) - .05, z0), V(hw, h.deck(s0) - .05, z0), V(hw, yu, z0), V(-hw, yu, z0)), PNT, OAK, (0, 0, -1), (.7, .7, .9, .9))
        if q == 0:
            for x in lin(8, -hw, hw): m.beam(V(x, h.deck(s0), z0 - .03), V(x, yu, z0 - .03), .1, .07, PLK, BLACK)
            m.box((0, h.deck(s0) + .9, z0 - .05), (.85, 1.8, .06), PNT, mul(TAR, .8)); m.beam((-hw, yu, z0 - .05), (hw, yu, z0 - .05), .14, .18, PNT, RED); m.beam((-hw, yf + .1, z0 - .05), (hw, yf + .1, z0 - .05), .12, .1, PNT, WHITE)
            rail(m, [(-hw, yu + .03, z0 + .06), (.6, yu + .03, z0 + .06)], .78, post=SPAR); ladder(m, 1.05, h.deck(s0), z0 - .5 - (yu - h.deck(s0)) * .45, yu, z0 - .12, .7); [window(m, move(x, yf + .75, z0) @ rotY(180), .42, .42) for x in (-hw * .6, hw * .62)]
        s.fy = yu
    def waistgear(s, m, q):
        """Bowsprit, chains, hatches, boat and everything the crew needs on deck."""
        h = s.h; c = s.c; D = h.D; big = h.B > 8
        if 'sprit' in c:
            L, a = c['sprit']; ca, sa = math.cos(math.radians(a)), math.sin(math.radians(a)); y = (s.beak_y() + .75) if 'beak' in c else h.deck(1) + (c['fore'][0][1] if len(c['fore'][0]) < 4 else .3) + .35; z = h.L / 2 + (c['beak']['nose'] - .2 if 'beak' in c else -.6); x = .0 if 'beak' not in c else .0; s.spr = V(x, y + L * sa, z + L * ca); spar(m, (x, y - 1.8 * sa, z - 1.8 * ca), s.spr, .20 if big else .14, .10 if big else .07, 10 if q == 0 else 5, bands=4 if q == 0 else 0)
            if c.get('spritsail'): p = V(x, y, z).lerp(s.spr, .66); spar(m, p + V(-4.4, -.3, .1), p + V(4.4, -.3, .1), .1, None, 8 if q == 0 else 5); bundle(m, p + V(-3.7, -.42, .12), p + V(3.7, -.42, .12), .19); s.rope(.018, -1, p + V(-4.2, -.3, .1), s.spr); s.rope(.018, -1, p + V(4.2, -.3, .1), s.spr); s.rope(.02, -1, p + V(-4.2, -.3, .1), (-1.6, s.floor_at(h.L * .36) + .9, h.L * .36)); s.rope(.02, -1, p + V(4.2, -.3, .1), (1.6, s.floor_at(h.L * .36) + .9, h.L * .36))
        else: s.spr = V(0, h.rail(1) + h.stemh, h.zs(h.rail(1) + h.stemh))
        if c.get('boomkin'): yb = (s.top_aft(0) - .35); zb = h.za(yb); s.bk = V(0, yb + .5, zb - c['boomkin']); spar(m, (0, yb - .2, zb + 1.2), s.bk, .10, .06, 8 if q == 0 else 5)
        if q: return
        mz = s.masts[1 if len(s.masts) > 1 and s.masts[0]['z'] > h.L * .22 else 0]['z']; w0z, w1z = lerp(h.za(D), h.zs(D), s.waist[0]), lerp(h.za(D), h.zs(D), s.waist[1]); y = lambda z: h.deck(h.s_at(z, D)) + .03
        zh = mz + (1.9 if big else 1.5); hatch(m, 0, y(zh), zh, 1.9 if big else 1.3, 2.2 if big else 1.6); hatch(m, 0, y(w0z + 1.7), w0z + 1.7, 1.2, 1.0, .18)
        for x in (-.35, .35): pump(m, x + .15 * (x > 0), y(mz - .9), mz - .9)
        s.pts['capstan'] = (0, y(w0z + 3.3) if big else s.floors()[1][2](.25) + .04, w0z + 3.3 if big else lerp(h.za(D), h.zs(D), .22))
        if 'boat' in c:
            bz, bx = c['boat'][0] + (mz if s.id != 'galleon' else 1.6), c['boat'][1]; b = Hull(5.4 if big else 4.2, 1.75 if big else 1.4, .8, hm=.9, p1=2, p2=1.8, th=0, tw=.4, t0=.3, t1=1, rk=.12, ra=.03, sa=.12, sf=.2, bul=.02, wl=.3, stemh=.05, keelw=.06); bm = SK(); b.shell(bm, 1, OAK, [(.6, 1, PNT, RED)]); b.inner(bm, .02, .98, lambda t: .14, b.rail, .05, PNT, OAK, 10, True, SPAR, .1, 2); b.floor(bm, .06, .92, lambda t: .15, .03, 1, OAK, 0)
            for t in (.25, .45, .65): z = lerp(b.za(.5), b.zs(.5), t); bm.box((0, .55, z), (b.half(t, .55) * 2 - .06, .045, .22), DK, DECK)
            for x in (-.25, .25): spar(bm, (x, .68, -1.7), (x * .8, .72, 1.6), .035, .03, 5); bm.box((x * .8, .72, 1.75), (.13, .02, .5), PNT, SPAR)
            m.add(bm, move(bx, y(bz) + .28, bz)); [m.box((bx, y(bz) + .14, bz + k), (1.3, .28, .16), PLK, TAR) for k in (-1.2, 1.2)]
        for i, (z, sd) in enumerate(((w0z + .7, 1), (w0z + 1.1, -1), (w1z - .8, -1), (w1z - 1.2, 1))): x = sd * (h.half(h.s_at(z, D), D) - .62); coil(m, x, y(z), z)
        z = w1z - .55; x = h.half(h.s_at(z, D), D) - .75; barrel(m, x, y(z), z); barrel(m, x - .68, y(z), z + .05); barrel(m, -x, y(z), z, .92)
        if big: coop(m, -h.half(h.s_at(w0z + 2.6, D), D) + .75, y(w0z + 2.6), w0z + 2.6, 1.5); m.box((0, y(w1z - 1.6) + .35, w1z - 1.6), (2.4, .22, .24), PLK, TAR); [m.box((k, y(w1z - 1.6) + .3, w1z - 1.6), (.2, .75, .22), PLK, TAR) for k in (-.8, .8)] # bitts
        if s.id == 'cog': coop(m, 2.2, y(w0z + 1.3), w0z + 1.3, 1.2)
    def details(s, m):
        """Chains, rudder irons, anchors, bell, binnacle, bow and mast fittings, guns, shields."""
        h = s.h; c = s.c; D = h.D; fl = s.floors()
        if not c.get('galley') and s.id != 'barca':
            k = {'caravel': .62, 'redonda': .72, 'cog': .8, 'nao': 1.0, 'galleon': 1.1}[s.id]
            for sd in (1, -1): # anchors hang from the catheads
                t = .84 if 'beak' not in c else .80; y = h.rail(t) + .1; p = h.pos(t, y, sd); o = V(sd * .85 * k + sd * .15, .15, .15); m.beam(p - V(sd * .9, 0, 0), p + o, .18, .2, PLK, BLACK); anchor(m, move(p.x + o.x * .82, y - 2.45 * k, p.z + .1) @ rotY(90 - 12 * sd), k); s.rope(.025, -1, p + o, (p.x + o.x * .82, y - .1, p.z + .1)); q = h.off(min(.955, t + .09), h.rail(t) - .55, sd, .03); s.rope(.045, -1, (p.x + o.x * .82, y - .12 * k, p.z + .1), ((p.x + q.x) / 2 + sd * .2, y - 1.3 * k, (p.z + q.z) / 2), q); port(m, h, min(.955, t + .09), h.rail(t) - .55, sd, .28, .24, False, False)
            zp = fl[1][2]; z = lerp(h.za(D), h.zs(D), s.waist[0]) - 1.0; f = lambda z, e=.03: s.floor_at(z) + e
            binnacle(m, 0, zp(s.waist[0]) + .03, z - .2 if len(c.get('aft', [])) > 1 else z - .2); m.box((0, zp(.05) + .06, lerp(h.za(D), h.zs(D), .06)), (1.6, .35, .4), PNT, OAK)
            if 'beak' in c: bell(m, 0, s.fy + .03, h.pos(c['beak']['s'], D).z + 1.0)
            elif c.get('fore'): t = c['fore'][0][0]; bell(m, 0, h.deck(t) + c['fore'][0][1] + .03, h.pos(t, D).z + .6)
            else: bell(m, 0, zp(.34) + .03, h.pos(.33, D).z - .1) if False else bell(m, 0, h.deck(.93) + .03, h.pos(.92, D).z)
        if c.get('skids'):
            for t in (.24, .32, .40, .47, .54, .61, .68, .75): h.rib(m, t, h.wl + .35, h.rail(t) + .02, .16, .20, BLACK, PLK, 7)
        if c.get('shields'):
            cols = [(RED, WHITE), (WHITE, RED), (OCHRE, BLACK), (GREEN, WHITE)]
            for sd in (1, -1):
                for i in range(15): t = lerp(.43, .775, i / 14); y = h.rail(t) + .16; T = hullT(h, t, y, sd); T.translation += h.nrm(t, y, sd) * .13; shield(m, T, *cols[i % 4])
        if c.get('head'): # galleon: long low beak with rails
            y0 = h.deck(1) - .1; z0 = h.zs(y0) - 1.0; T = V(0, y0 + .9, h.L / 2 + 4.6)
            for sd in (1, -1):
                w = h.half(.955, y0); A = [V(sd * w, y0 + e, z0) for e in (-.55, .25, 1.0)]
                for a, r, col in zip(A, (.13, .11, .14), (BLACK, OCHRE, RED)): P = [V(lerp(a.x, sd * .16, t ** .8), lerp(a.y, T.y - .3 + (a.y - y0) * .22, t) - .5 * math.sin(math.pi * t) * (1 - t * .5), lerp(z0, T.z, t)) for t in lin(9)]; [m.beam(u, v, r, r, PNT, col) for u, v in zip(P, P[1:])]
                for t in lin(7, .06, .94): x = lerp(w, .16, t ** .8) * sd; z = lerp(z0, T.z, t); d = -.5 * math.sin(math.pi * t) * (1 - t * .5); m.beam((x, lerp(y0 - .55, T.y - .42, t) + d, z), (x, lerp(y0 + 1.0, T.y - .08, t) + d, z), .09, .07, PNT, GOLD)
            P = [(-w, y0 - .02, z0), (w, y0 - .02, z0), (.18, T.y - .55, T.z - .3), (-.18, T.y - .55, T.z - .3)]; m.poly(P, DK, DECK, (0, 1, 0)); m.poly([(a, b - .1, cc) for a, b, cc in P], DK, TAR, (0, -1, 0)); m.lathe([(.05, -.35), (.2, -.1), (.17, .2), (.23, .36), (.15, .55), (.02, .62)], 9, PNT, GOLD, T + V(0, -.25, .12)); m.beam((0, y0 - 1.5, h.zs(y0 - 1.5) + .05), T + V(0, -.5, -.1), .2, .3, PLK, BLACK)
        for i, g in enumerate(c.get('guns', [])): # guns
            if g[1] == 'b': p = V(g[2], s.ram_y + .02, g[0] - 1.2); cannon(m, move(*p), 1.5 if i == 0 else 1.0); s.guns.append(('gunB%d' % i, p + V(0, .6, 1.7 if i == 0 else 1.1), 0)); continue
            if g[1] == 's': # swivel guns on the rail
                for sd in (-1, 1): t = h.s_at(g[0], D); p = h.pos(t, h.rail(t) + .32, sd); m.beam(p - V(0, .4, 0), p, .06, .06, IRON, W); m.lathe([(.03, -.55), (.06, -.5), (.055, -.1), (.045, .5), (.06, .56), (.02, .57)], 7, BRASS, (.42, .40, .34)) if False else m.tube([p + V(-sd * .5, .06, 0), p + V(sd * .1, .05, 0), p + V(sd * .6, .04, 0)], .055, 7, BRASS, (.42, .40, .34), .042, caps=True); s.guns.append(('gunL0' if sd < 0 else 'gunR0', p + V(sd * .65, .04, 0), sd))
                continue
            for sd in (-1, 1):
                nm = ('gunL%d' if sd < 0 else 'gunR%d') % i; k = {'caravel': .72, 'redonda': .8, 'cog': .8, 'nao': .95, 'galleon': 1.05}[s.id]
                if g[1] == 'p': y = D * g[2]; t = h.s_at(g[0], y); port(m, h, t, y, sd, k=k * 1.25); p = h.off(t, y, sd, .75)
                else: y = h.deck(h.s_at(g[0], D)) + .56 * k + .06; t = h.s_at(g[0], y); port(m, h, t, y, sd, .5 * k + .1, .46 * k + .06, False, False); f = h.pos(t, y, sd); x = abs(f.x); m.box((sd * (x - .165), y, g[0]), (.03, .46 * k, .5 * k), FLAT, (.012, .01, .009), 'xX', .3); cannon(m, move(sd * (x - .62 * k), h.deck(t) + .05, g[0]) @ rotY(90 * sd), k); p = V(sd * (x + .5 * k), y, g[0])
                s.guns.append((nm, p, sd))
    def barca(s, m, q):
        h = s.h; h.floor(m, .05, .93, lambda t: .42, .05, q, OAK, 0); [h.floor(m, a, b, lambda t: h.deck(t) - .18, .06, q, DECK, .02) for a, b in ((.004, .24), (.80, .985))]; h.bulkhead(m, .24, .42, h.deck(.24) - .18, 1, .06, OAK, False, False, q=q); h.bulkhead(m, .80, .42, h.deck(.8) - .18, -1, .06, OAK, False, False, q=q); s.spr = V(0, h.rail(1) + h.stemh, h.zs(h.rail(1) + h.stemh)); s.top_aft = h.rail; s.bk = V(0, h.rail(0) + .2, h.za(2) + .1); s.lamps = [(0, h.rail(0) + .75, h.za(2) - .05)]
        for t in (.36, .50, .64): y = 1.35; z = lerp(h.za(y), h.zs(y), t); m.box((0, y, z), (h.half(t, y) * 2 - .1, .07, .32), DK, DECK)
        if q: return
        for t in lin(13, .27, .78): h2 = [h.pos(t, y, 1) - V(.07, 0, 0) for y in lin(6, .4, h.rail(t) - .05)]; [m.tube([V(sd * p.x, p.y, p.z) for p in h2], .05, 4, PLK, TAR) for sd in (1, -1)]
        lantern(m, 0, h.rail(0) + .5, h.za(2) - .05, .7, (0, h.rail(0) - .1, h.za(2) + .05)); barrel(m, .55, .44, -1.1, .85); barrel(m, -.1, .44, -1.35, .85); crate(m, -.75, .44, -.9, .6, .45, .5, 12); coil(m, .6, h.deck(.12) - .14, -4.6); coil(m, -.5, h.deck(.88) - .12, 4.5, .24); sack(m, .5, .46, 2.3, 40); sack(m, -.45, .46, 2.35, 100)
        for x in (-1.25, 1.25): spar(m, (x, 1.46, -2.6), (x * .95, 1.5, 2.4), .045, .035, 6); m.box((x * .94, 1.5, 2.65), (.16, .025, .65), PNT, SPAR)
        m.tube([(0, h.deck(1) + .9, 5.9), (-.2, h.deck(1) + .55, 5.6), (.1, h.deck(.95) - .1, 5.2)], .03, 5); anchor(m, move(.35, h.deck(.9) - .1, 4.3) @ Matrix.Rotation(math.radians(90), 4, 'X') @ rotY(20), .5)
        for sd in (1, -1):
            for t in (.32, .46, .6, .72): p = h.pos(t, h.rail(t), sd); m.beam(p + V(-sd * .05, .05, -.08), p + V(-sd * .05, .28, -.08), .045, .045, PLK, SPAR); m.beam(p + V(-sd * .05, .05, .08), p + V(-sd * .05, .28, .08), .045, .045, PLK, SPAR)
    def galley(s, m, q):
        """Outrigger with 25 oars a side, benches, gangway, spur, fighting platform in the bow, tent on the poop."""
        h = s.h; D = h.D; s.spr = V(0, D + 1.4, h.L / 2 + 3.6); s.top_aft = lambda t: h.deck(t) + 1.5; X = 3.75; yo = D + .75; za, zb = -14.2, 14.2; h.floor(m, .01, .985, h.deck, .08, q)
        for sd in (1, -1):
            m.beam((sd * X, yo, za), (sd * X, yo, zb), .16, .24, PNT, OCHRE); m.beam((sd * X, yo + .55, za), (sd * X, yo + .55, zb), .1, .12, PNT, RED); m.beam((sd * (X - .15), yo, za), (sd * h.half(h.s_at(za, D), D), yo - .35, za - .3), .16, .2, PNT, OCHRE); m.beam((sd * (X - .15), yo, zb), (sd * h.half(h.s_at(zb, D), D), yo - .35, zb + .3), .16, .2, PNT, OCHRE)
            n = 26 if q == 0 else 9 if q == 1 else 0
            for i in range(n): z = lerp(za, zb, i / (n - 1)); x = h.half(h.s_at(z, D - .2), D - .2); m.beam((sd * x * .97, D - .15, z), (sd * X, yo - .06, z), .08, .16, PNT, RED); m.beam((sd * X, yo, z), (sd * X, yo + .55, z), .07, .07, PNT, OCHRE)
            if q == 0:
                for i in range(25): z = lerp(za, zb, (i + .5) / 25); m.beam((sd * .62, D + .42, z - .1), (sd * 2.75, D + .42, z + .22), .26, .07, DK, DECK); m.beam((sd * 1.9, D, z), (sd * 1.9, D + .4, z), .09, .09, PLK, TAR); m.beam((sd * .7, D + .12, z + .5), (sd * 2.6, D + .12, z + .7), .16, .06, PLK, TAR); m.cyl((sd * X - sd * .1, yo + .1, z), .028, .022, .22, 5, PLK, BLACK); T = hullT(h, h.s_at(z, D + .1), D + .1, sd)
                for i in range(12): z = lerp(za, zb, (i + .5) / 12); shield(m, move(sd * (X + .1), yo + .42, z) @ rotY(90 * sd), *((RED, WHITE) if i % 2 else (WHITE, BLUE)), .34)
        m.box((0, D + .33, 0), (1.0, .62, zb - za + 1), PNT, OAK, 'xXzZ'); m.gf([(-.56, D + .66, za - .6), (.56, D + .66, za - .6), (.56, D + .66, zb + .6), (-.56, D + .66, zb + .6)], DK, DECK, (0, 1, 0), [(-.56, za), (.56, za), (.56, zb), (-.56, zb)], 1, False)
        # bow: fighting platform and spur
        s.ram_y = yb = h.deck(.93) + .12; m.box((0, yb - .06, 17.6), (4.3, .12, 5.2), DK, DECK); yr = yb + 1.75
        for x in (-2.0, 2.0):
            for z in (15.3, 17.4): m.beam((x, yb, z), (x, yr, z), .16, .16, PNT, OCHRE)
        m.box((0, yr, 16.3), (4.6, .12, 2.7), DK, DECK)
        for a, b in (((-2.3, yr, 15), (-2.3, yr, 17.6)), ((2.3, yr, 15), (2.3, yr, 17.6)), ((-2.3, yr, 17.6), (2.3, yr, 17.6))): m.beam(V(a) + V(0, .35, 0), V(b) + V(0, .35, 0), .08, .62, PNT, RED); m.beam(V(a) + V(0, .7, 0), V(b) + V(0, .7, 0), .14, .09, PNT, GOLD)
        y1 = h.deck(1) - .1; tip = V(0, D + .95, h.L / 2 + 5.0)
        m.loft([[V(-a, y - b, z), V(a, y - b, z), V(a, y + b, z), V(-a, y + b, z)] for a, b, y, z in ((.7, .32, y1, h.L / 2 - 1.6), (.42, .26, y1 + .1, h.L / 2 + .8), (.2, .17, D + .8, h.L / 2 + 3.2), (.1, .1, tip.y, tip.z))], PNT, TAR, caps=True, smooth=False); m.lathe([(.02, -.3), (.17, -.1), (.17, .12), (.02, .34)], 8, BRASS, W, tip + V(0, 0, -.1))
        # stern: cabin, tent
        yp = h.deck(.06) + .55; z0, z1 = -20.4, -14.9; m.box((0, yp - .3, (z0 + z1) / 2), (3.5, .6, z1 - z0), PNT, OAK); m.gf([(-1.75, yp + .01, z0), (1.75, yp + .01, z0), (1.75, yp + .01, z1), (-1.75, yp + .01, z1)], DK, DECK, (0, 1, 0), None, 1, False); n = 11 if q == 0 else 5
        for sd in (1, -1):
            m.beam((sd * 2.05, yp + .72, z0 - .3), (sd * 2.05, yp + .62, z1), .12, .12, PNT, GOLD); m.loft([[(sd * 1.75, yp - .2, z), (sd * 2.05, yp + .68, z - .1)] for z in lin(8, z0, z1)], PNT, RED, closed=False); [m.beam((sd * 1.78, yp - .2, z), (sd * 2.1, yp + .68, z - .1), .07, .07, PNT, GOLD) for z in lin(9, z0, z1)]
        ring = lambda z, k=1.0, e=0: [(math.cos(a) * 2.02 * k, yp + .62 + math.sin(a) * 1.75 * k + e, z) for a in lin(9, 0, math.pi)]
        for i in range(n - 1): a, b = lerp(z0 - .5, z1 + .2, i / (n - 1)), lerp(z0 - .5, z1 + .2, (i + 1) / (n - 1)); e = .12 * math.sin(math.pi * i / (n - 1)); m.loft([ring(a), ring(b)], LINEN, (.62, .06, .02) if i % 2 else (1, .82, .5), closed=False); m.loft([ring(a, .985), ring(b, .985)], LINEN, (.40, .05, .02) if i % 2 else (.7, .55, .34), closed=False, inside=True)
        m.poly([(-1.75, yp - .3, z0), (1.75, yp - .3, z0), (2.0, yp + .7, z0 - .2), (-2.0, yp + .7, z0 - .2)], PNT, RED, (0, 0, -1)); s.lamps = [(x, yp + 2.95 if x == 0 else yp + 2.0, z0 - .75) for x in (-1.3, 0, 1.3)]; s.bk = V(0, yp + 1.0, z0 - .4); s.yp = yp
        for x, y, z in s.lamps: lantern(m, x, y - .4, z, 1.0 if x == 0 else .8, (x * .8, y - .8, z0 - .2)) if q == 0 else m.box((x, y, z), (.32, .5, .32), GLASS, W)
        for x in (-1.2, 1.2) if q == 0 else (): coil(m, x * 1.3, yb + .02, 15.6); barrel(m, x, h.deck(.12) + .04, za + .2, .8)
        s.oars = [(sd * X, yo + .20, lerp(za, zb, (i + .5) / 25)) for sd in (-1, 1) for i in range(25)]
    # ---------------------------------------------------------------- masts, yards, ropes
    def mast(s, i, q):
        m = SK(); k = s.masts[i]; z = lambda y: k['z'] + k['rake'] * (y - k['y0']); a, b = (0, k['y0'] - .4, z(k['y0'] - .4)), (0, k['y1'], z(k['y1'])); n = 12 if q == 0 else 6 if q == 1 else 4; r = k['r']; spar(m, a, b, r, r * .72, n, bands=(5 if r > .25 else 3) if q == 0 else 0)
        if q == 0: m.loft([[(math.cos(t) * (r + e), k['y0'] + d, z(k['y0']) + math.sin(t) * (r + e)) for t in [j * math.pi / 6 for j in range(12)]] for e, d in ((.14, 0), (.14, .16), (.03, .24))], PLK, TAR); m.box((0, k['y0'] + .95, z(k['y0']) - r - .16), (r * 2 + .7, .1, .12), PLK, TAR); [m.beam((x, k['y0'] + .7, z(k['y0']) - r - .16), (x, k['y0'] + 1.2, z(k['y0']) - r - .16), .04, .04, PNT, SPAR) for x in lin(5, -r - .25, r + .25)]
        yt = k['y1'] - .9
        if k.get('top'):
            if q == 0: top(m, yt + .1, z(yt), k['top'], (.86, .66, .40))
            else: m.lathe([(k['top'] * .3, yt - .4), (k['top'] * .85, yt), (k['top'] * 1.05, yt + 1.05)], 8 if q == 1 else 5, PNT, (.86, .66, .40), (0, 0, z(yt)))
        end = k['y1']
        if 'tm' in k: end, rt = k['tm']; spar(m, (0, yt - .2, z(yt) + r * .8), (0, end, z(end) + r * .8), rt, rt * .5, max(4, n - 3), bands=3 if q == 0 else 0)
        elif k.get('pole'): end = k['y1'] + k['pole']; spar(m, (0, yt, z(yt) + r * .5), (0, end, z(end) + r * .5), .09, .045, max(4, n - 5))
        zt = z(end) + (r * .8 if 'tm' in k else r * .5 if k.get('pole') else 0); m.lathe([(.02, 0), (.09, .04), (.09, .1), (.02, .16)], 8 if q == 0 else 4, PNT, GOLD, (0, end, zt)); k['truck'] = V(0, end + .1, zt); k['zf'] = z; return m, V(0, k['y0'], k['z'])
    def yard(s, sl, q=0):
        m = SK(); p = sl['pivot']
        if sl['kind'] == 0:
            w = sl['wh'] / 2 * 1.06 + .25; r = .052 * math.sqrt(sl['wh']) * (.8 if sl['top'] else 1.0); spar(m, (-w, 0, 0), (w, 0, 0), r, None, 10, bands=7); [block(m, (x, -.18, 0), 1.1) for x in (-w * .93, w * .93, -w * .3, w * .3)]; m.tube([(-r - .1, .0, 0), (-r * 1.1, .05, -.62), (0, .05, -.75), (r * 1.1, .05, -.62), (r + .1, 0, 0)], .05, 5); sl['w'] = w; sl['r'] = r
        else:
            T, P = sl['T'], sl['P']; d = (P - T).normalized(); a, b = T - d * .7, P + d * .5; r = .034 * math.sqrt((P - T).length); spar(m, a, T.lerp(P, .62), r * .75, r, 10); spar(m, T.lerp(P, .34), b, r * .95, r * .38, 10); sl['r'] = r
            for t in (.36, .42, .5, .56, .61, .2, .8): c = T.lerp(P, t); m.loft([[c + d * e + (V(1, 0, 0) * math.cos(j * math.pi / 4) + d.cross(V(1, 0, 0)) * math.sin(j * math.pi / 4)) * (r * 1.32) for j in range(8)] for e in (-.1, .1)], ROPE, W, caps=True)
            m.tube([(.0, .15, 0), (-.25, .1, .2), (-.45, .0, 0), (-.25, -.1, -.2), (0, -.15, 0)], .045, 5); block(m, T + V(0, -.1, .0)); block(m, P + V(0, -.2, 0))
        return m, p
    def rig(s, m):
        """Standing rigging: every line goes to s.ropes, dead-eyes and channels to mesh m. Running lines that follow a yard go to s.run."""
        h = s.h; gal = s.c.get('galley'); D = h.D
        for i, k in enumerate(s.masts):
            z = k['zf']; yh = k['y1'] - (1.0 if k.get('top') else .45); n = k['sh']; dz = .62 if h.B > 8 else .55; base = []
            for sd in (1, -1):
                L = []
                for j in range(n):
                    zb = k['z'] + .35 - j * dz - (.3 if n > 2 else 0); t = h.s_at(zb, D); yb = h.rail(t) - .22 if not gal else D + .75
                    if k['y0'] > h.rail(t) + .5: yb = k['y0'] + .35; p = h.off(t, yb, sd, .06)
                    else: p = h.off(t, yb, sd, .36) if not gal else V(sd * 3.75, yb, zb)
                    if s.id == 'barca': p = h.off(t, yb, sd, .05)
                    e = V(sd * k['r'] * .7, yh - j * .06, z(yh)); d = (e - p).normalized(); L.append((p, e)); s.rope(.026 if h.B > 6 else .02, i, p + d * .75, e); s.rope(.014, i, p + V(0, 0, -.05), p + d * .75 + V(0, 0, -.05)); s.rope(.014, i, p + V(0, 0, .05), p + d * .75 + V(0, 0, .05)); s.rope(.02, i, p - V(sd * .28, .75, 0), p) if not gal else None
                    for f in (.08, .75): m.lathe([(.02, -.05), (.10, -.03), (.10, .03), (.02, .05)], 7, PLK, BLACK, p + d * f)
                a, b = L[0][0], L[-1][0]
                if not gal and s.id != 'barca' and k['y0'] <= h.rail(h.s_at(k['z'], D)) + .5: r = [[l[0] + V(-sd * .40, -.06, 0), l[0] + V(sd * .05, -.06, 0), l[0] + V(sd * .05, .02, 0), l[0] + V(-sd * .40, .02, 0)] for l in ([(a + V(0, 0, .3), 0)] + L + [(b - V(0, 0, .3), 0)])]; m.loft(r, PLK, BLACK, caps=True, smooth=False)
                if n > 2:
                    y = max(l[0].y for l in L) + 1.15
                    while y < yh - 1.0: s.rope(.010, i + 100, *[l[0].lerp(l[1], (y - l[0].y) / (l[1].y - l[0].y)) for l in L]); y += .42
            top_ = V(0, yh, z(yh)) # stays
            if i == 0: tgt = V(0, s.spr.y, s.spr.z) if 'sprit' not in s.c else V(0, 0, 0).lerp(s.spr, 1) - V(0, .3, 1.2)
            else: pm = s.masts[i - 1]; tgt = V(0, pm['y0'] + 1.0, pm['z'] - pm['r'] - .05)
            if s.sails[0]['kind'] == 0 and i <= 1 and not (s.id == 'cog' and i): s.rope(.036, i, top_, tgt)
            elif i == 0 and s.id == 'cog': s.rope(.036, i, top_, tgt)
            if 'tm' in k:
                y1, _ = k['tm']; r = k['top']; yt = k['y1'] - .8; zt = z(yt)
                for sd in (1, -1):
                    L = [(V(sd * r * .95, yt + 1.0, zt - .1 - j * .4), V(sd * .08, y1 - 1.7, k['truck'].z)) for j in range(3)]; [s.rope(.018, i, a, b) for a, b in L]; y = yt + 1.5; [s.rope(.022, i, V(sd * r * .85, yt, zt - .1 - j * .4), V(sd * k['r'], yt - 1.9, zt)) for j in range(2)]
                    while y < y1 - 2.6: s.rope(.009, i + 100, *[a.lerp(b, (y - a.y) / (b.y - a.y)) for a, b in L]); y += .42
                s.rope(.022, i, V(0, y1 - 1.6, k['truck'].z), s.spr if i == 0 else V(0, s.masts[i - 1]['y1'] - .3, s.masts[i - 1]['zf'](s.masts[i - 1]['y1'])))
            t = .02 if i else .30; t = max(.02, h.s_at(k['z'] - h.L * .26, D)); yb = h.rail(t); [s.rope(.022, i, top_, h.off(t, yb, sd, .03) if not gal else V(sd * 3.75, D + .8, k['z'] - 7)) for sd in (1, -1)] if n > 2 else None
        # running rigging: [sail index, end (0 yard left, 1 yard right, 2 clew left, 3 clew right, 4 lateen tack, 5 lateen peak, 6 lateen clew), target x y z, sag, radius]
        def R(i, e, p, sag, r=.017): s.run.append([i, e, *P3(p), sag, r])
        for i, sl in enumerate(s.sails):
            k = s.masts[sl['mast']]; z = k['zf']; za = h.za(D); y1 = k['y1'] - .3
            if sl['kind'] == 0:
                aft = lambda zz, y=None: [V(sd * (h.half(h.s_at(zz, D), h.rail(h.s_at(zz, D))) - .05), s.floor_at(zz) + .8, zz) for sd in (-1, 1)]
                if not sl['top']:
                    b = aft(max(za + 1.0, k['z'] - h.L * .40)) if sl['mast'] or len(s.masts) < 3 else [V(sd * .4, s.masts[1]['y1'] * .62, s.masts[1]['z'] + .4) for sd in (-1, 1)]; [R(i, e, b[e], .35) for e in (0, 1)]; b = aft(max(za + 1.2, k['z'] - h.L * .24)); [R(i, 2 + e, b[e], .25, .02) for e in (0, 1)]; f = min(.94 * h.L / 2, k['z'] + h.L * .22); [R(i, 2 + e, (sd * h.half(h.s_at(f, D), D), h.rail(h.s_at(f, D)) + .05, f), .1, .02) for e, sd in ((0, -1), (1, 1))]
                    [R(i, e, V(0, y1, z(y1)), .05) for e in (0, 1)]
                else:
                    low = next(q for q in s.sails if q['mast'] == sl['mast'] and not q['top']); b = [V(sd * .3, s.masts[min(sl['mast'] + 1, len(s.masts) - 1)]['y1'] - .5, s.masts[min(sl['mast'] + 1, len(s.masts) - 1)]['z'] + .2) for sd in (-1, 1)]; [R(i, e, b[e], .5) for e in (0, 1)]; y2 = k['tm'][0] - .3; [R(i, e, V(0, y2, k['truck'].z), .05, .014) for e in (0, 1)]; j = s.sails.index(low); [s.run.append([i, 2 + e, 1000 + j, e, 0, .02, .016]) for e in (0, 1)]
            else:
                last = sl['mast'] == len(s.masts) - 1 and len(s.masts) > 1; zc = sl['pivot'].z + sl['C'].z; f = h.s_at(min(h.L * .47, sl['pivot'].z + sl['T'].z - .6), D); yy = s.floor_at(lerp(za, h.zs(D), f)) + .5
                R(i, 6, s.bk if last and hasattr(s, 'bk') else V(-.0, s.floor_at(max(za + .4, zc - .6)) + .7, max(za + .4, zc - .6)), .2, .022); [R(i, 4, V(sd * h.half(f, h.rail(f)) * .8, yy, lerp(za, h.zs(D), f)), .08, .02) for sd in (-1, 1)]; R(i, 5, V(.5, s.floor_at(max(za + .6, zc)) + .6, max(za + .6, zc)), .8, .014)
            s.rope(.024, sl['mast'], V(.0 if sl['kind'] else 0, sl['pivot'].y + .1, z(sl['pivot'].y) - k['r'] * .9), V(.35, k['y0'] + 1.0, k['z'] - k['r'] - .2))
    def rudder(s):
        m = SK(); h = s.h; y1 = h.deck(0) + (.5 if s.id != 'galley' else .1); y0 = .12; w = s.rudw; t = max(.05, h.keelw * .42); ax = V(0, y1, h.za(y1)) - V(0, y0, h.za(y0)); ax.normalize(); pv = V(0, y0, h.za(y0) - .24); R = []
        for y, k in ((y0, 1.0), (h.wl * .5, .97), (h.wl * 1.02, .78), (lerp(h.wl, y1, .55), .52), (y1, .40)): z = h.za(y) - .24 - pv.z; R.append([(-t, y - y0, z), (t, y - y0, z), (t * .55, y - y0, z - w * k), (-t * .55, y - y0, z - w * k)])
        for a in range(len(R) - 1): lay, tt = (PNT, TALLOW) if a < 2 else (PLK, TAR); m.loft(R[a:a + 2], lay, tt, smooth=False)
        m.poly(R[-1], PLK, TAR, (0, 1, 0)); m.poly(R[0], PNT, TALLOW, (0, -1, 0))
        for y in lin(4, h.wl * .25, y1 * .82): z = h.za(y) - .24 - pv.z; m.box((0, y - y0, z - .3), (t * 2 + .09, .10, .75), IRON, W); m.box((0, y - y0, z + .12), (.34, .10, .5), IRON, W)
        if s.id in ('barca', 'galley'): m.beam((0, y1 - y0 + .08, h.za(y1) - .2 - pv.z), (0, y1 - y0 + .35, h.za(y1) - pv.z + 1.5), .07, .08, PNT, SPAR)
        else: m.beam((0, h.deck(0) + .35 - y0, h.za(h.D) - .3 - pv.z), (0, h.deck(.2) + .6 - y0, h.za(h.D) - pv.z + .4), .11, .12, PNT, SPAR)
        return m, pv, ax
    def damage(s):
        """Two sets of shot holes on the sides, shown when the hull is hurt."""
        r = random.Random(3); out = []; h = s.h
        for n in (5, 8):
            m = SK()
            for i in range(n):
                sd = 1 if i % 2 else -1; t = r.uniform(.2, .82); y = r.uniform(h.wl * 1.05, h.rail(t) - .3); R0 = r.uniform(.28, .55) * (1 if h.B > 5 else .6)
                with m.at(hullT(h, t, y, sd)):
                    P = [(math.cos(a) * R0 * k * 1.5, math.sin(a) * R0 * k * .8, .035) for a, k in ((j * math.pi / 6, r.uniform(.65, 1.15)) for j in range(12))]; m.poly(P, FLAT, (.012, .009, .007), (0, 0, 1), .3)
                    for p in P[::2]: q = V(p[0] * 1.45, p[1] * 1.3, .10); m.beam((p[0] * .8, p[1] * .8, .03), q, .07, .05, PNT, OAK, (0, 0, 1))
            out.append(m)
        return out
    def cargo(s):
        a, b = SK(), SK(); h = s.h; D = h.D
        if s.id == 'barca': [barrel(a, x, .44, z, .85, k) for x, z, k in ((-.6, .2, False), (.1, .15, False), (.75, .25, False), (-.3, -.35, False))]; crate(b, .3, .44, 1.0, .9, .6, .6, 5); crate(b, -.7, .44, 1.1, .6, .5, .6, -8); sack(b, .3, 1.04, 1.0, 20); return a, b
        if s.c.get('galley'): [barrel(a, x, D + .7, z, .7) for x, z in ((0, -13.4), (0, -12.7), (0, 13.2))]; crate(b, 0, D + .68, 12.2, .8, .55, .7); sack(b, 0, D + .68, 11.3, 90); return a, b
        w0, w1 = [lerp(h.za(D), h.zs(D), t) for t in s.waist]; free = lambda z: all(abs(z - g[0]) > .95 for g in s.c.get('guns', []) if g[1] == 'd'); r = random.Random(5); z = w0 + .75; i = 0
        while z < w1 - 1.5:
            if free(z):
                t = h.s_at(z, D); x = h.half(t, D) - .72; y = h.deck(t) + .03; m = a if i % 2 else b
                for sd in (1, -1): (crate(m, sd * x, y, z, .75, .6, .65, r.uniform(-8, 8)), sack(m, sd * x, y + .6, z, 90)) if (i + (sd > 0)) % 3 == 0 else (barrel(m, sd * x, y, z, .95), barrel(m, sd * (x - .1), y + .77, z, .9) if h.B > 8 else None) if (i + (sd > 0)) % 3 == 1 else (sack(m, sd * x, y, z - .3, 90), sack(m, sd * x, y, z + .2, 80), sack(m, sd * x, y + .3, z, 95))
                i += 1
            z += .85
        return a, b
    def lid(s):
        m = SK(); h = s.h; S = lin(20, .0, 1.0); lo = .06 if s.id != 'galley' else -.05
        for i in range(19):
            a, b = [(h.half(t, h.rail(t)) - .05, h.rail(t) - lo, h.pos(t, h.rail(t)).z) for t in (S[i], S[i + 1])]; m.quad((-a[0], a[1], a[2]), (a[0], a[1], a[2]), (b[0], b[1], b[2]), (-b[0], b[1], b[2]), FLAT, W, (0, 1, 0))
        return m
    def people(s):
        """[x, y, z, yaw, act] act = PersonAct number: 0 stand 3 talk 6 haul 8 sweep 9 row 11 steer 14 lean 5 carry"""
        h = s.h; D = h.D; c = []; f = s.floor_at; z = lambda t: lerp(h.za(D), h.zs(D), t); w0, w1 = s.waist; e = lambda t, i=.6: h.half(t, D) - i
        if s.id == 'barca': c = [(.35, h.deck(.1) - .14, z(.10), -8, 11), (-.7, .46, z(.34), 0, 6), (.7, .46, z(.72), 180, 14), (0, h.deck(.9) - .12, z(.88), 0, 0), (.3, .46, z(.45), 60, 6), (-.3, .46, z(.6), 200, 3)]
        elif s.c.get('galley'):
            c = [(.4, s.yp + .03, -18.6, -4, 11), (-.8, s.yp + .03, -16.4, 0, 0), (0, D + .7, 0, 180, 0), (0, D + .7, -8, 0, 0), (.6, s.ram_y + 1.82, 16.2, 0, 0), (-.9, s.ram_y + .03, 15.6, 30, 14), (0, D + .7, 7.5, 160, 3)]
            for i in range(25):
                for sd in (-1, 1): q = lerp(-14.2, 14.2, (((i * 7) % 25) + .5) / 25); c.append((sd * 2.15, D + .05, q - .05, 180, 9))
        else:
            st = max(.05, .12); c = [(.35, f(z(w0 * .62)) + .03, z(w0 * .62), -5, 11), (-.75, f(z(w0 * .8)) + .03, z(w0 * .8), 10, 0), (e(w0 + .06), f(z(w0 + .06)) + .03, z(w0 + .06), 90, 6), (-e(w0 + .16), f(z(w0 + .16)) + .03, z(w0 + .16), -90, 6), (.7, f(z(.62)) + .03, z(.62), 40, 8), (0, f(z(.93)) + .03, z(.93), 0, 0), (-1.0, f(z(.7)) + .03, z(.7), 120, 3), (-1.7 if h.B > 6 else -1.4, f(z(.72)) + .03, z(.72), -60, 3)]
            r = random.Random(11)
            for i in range(20 if h.B > 8 else 12 if h.B > 6 else 6): t = r.choice([r.uniform(w0 + .03, w1 - .05), r.uniform(.05, w0 - .04), r.uniform(w0 + .03, w1 - .05)]); sd = r.choice((-1, 1)); c.append((sd * r.uniform(max(.9, e(t) - .5), max(.95, e(t))), f(z(t)) + .03, z(t), 90 * sd + r.uniform(-60, 60), r.choice((6, 0, 14, 5, 6, 8))))
        return [P3(q) for q in c]
    # ---------------------------------------------------------------- write
    def make(s, prev=None):
        h = s.h; parts = {}; piv = {}; L0 = s.hull(0); M = [s.mast(i, 0) for i in range(len(s.masts))]; s.rig(L0); L1 = SK(); 
        def put(n, m, p=(0, 0, 0), local=False):
            if not local: m.v = [v - V(p) for v in m.v]
            parts[n] = m; piv[n] = P3(p)
        keep = (s.ropes, s.run, s.guns, s.lamps); L0.ao(2.6, 14, .8, False); [m.ao(1.5, 8, .6, False) for m, _ in M]; put('hull', L0); lam = list(s.lamps); s.ropes, s.run, s.guns = [], [], []; put('hull_lod1', s.hull(1)); parts['hull_lod1'].ao(2.6, 10, .8, False); far = s.hull(2); [far.add(s.mast(i, 2)[0]) for i in range(len(s.masts))]; put('hull_lod2', far); s.ropes, s.run, s.guns = keep[:3]; s.lamps = lam
        for i, (m, p) in enumerate(M): put('mast%d' % i, m, p); a, p = s.mast(i, 1); put('mast%d_lod1' % i, a, p)
        for i, sl in enumerate(s.sails): m, p = s.yard(sl); put('yard%d' % i, m, p, True)
        r, p, ax = s.rudder(); put('rudder', r, p, True)
        if 'capstan' in s.pts: k = SK(); capstan(k); parts['capstan'] = k; piv['capstan'] = P3(s.pts['capstan'])
        for i, m in enumerate(s.damage()): put('damage%d' % i, m)
        for i, m in enumerate(s.cargo()): put('cargo%d' % i, m)
        put('lid', s.lid()); export_all(OUT + 'Ships/%s.fbx' % s.id, parts); D = h.D; B = h.B / 2
        k = s.masts; tk = [m['truck'] for m in k]; mb = max(range(len(k)), key=lambda i: tk[i].y); F = [[*P3(tk[mb] + V(0, .0, -.05)), h.L * .16 + 1.0, .55 + h.B * .06, 1, mb]] # pennant on the highest mast
        for i in range(len(k)):
            if i != mb: F.append([*P3(tk[i] + V(0, -.1, -.05)), h.L * .06 + .5, .4 + h.B * .06, 0, i])
        if s.id != 'barca': ye = s.top_aft(0); F.append([0, round(ye - .1, 3), round(h.za(ye) + .15, 3), h.L * .075 + .7, h.L * .05 + .45, 2, -1])
        zc = lerp(h.za(D), h.zs(D), s.waist[0]); H = s.floor_at(h.L * -.3)
        box = [[0, D * .55, 0, h.B * .86, D * .9, h.L * .62], [0, D * .62, h.L * .39, h.B * .55, D * .8, h.L * .18], [0, D * .62, -h.L * .39, h.B * .55, D * .8, h.L * .18]] + [[sd * (h.half(.55, D) - .1), D + h.bul * .45, 0, .25, h.bul, h.L * .5] for sd in (1, -1)]
        if s.c.get('aft'): t = s.waist[0]; y = h.deck(t) + s.c['aft'][-1][1]; box.append([0, (D + y) / 2, (h.za(D) + zc) / 2, h.half(t * .5, y) * 2, y - D, zc - h.za(D)])
        art = dict(id=s.id, draft=s.c['draft'], names=list(piv), pivots=[c for p in piv.values() for c in p], rudderAxis=P3(ax), ropes=[c for r in s.ropes for c in [r[0], r[1], (len(r) - 2) // 3, *r[2:]]], run=[c for r in s.run for c in r], flags=[round(float(c), 3) for f in F for c in f], lamps=[c for l in s.lamps for c in P3(l)], crew=[c for p in s.people() for c in p], boxes=[round(float(c), 3) for b in box for c in b], oars=[c for o in getattr(s, 'oars', []) for c in P3(o)], sails=[dict(node=q['node'], kind=q['kind'], mast=q['mast'], pivot=P3(q['pivot']), wh=q.get('wh', 0), wf=q.get('wf', 0), h=round(q.get('h', 0), 3), top=q['top'], r=round(q['r'], 3), yw=round(q.get('w', 0), 3), T=P3(q.get('T', (0, 0, 0))), P=P3(q.get('P', (0, 0, 0))), C=P3(q.get('C', (0, 0, 0)))) for q in s.sails])
        json.dump(art, open(JS + 'Ships/%s.json' % s.id, 'w', encoding='utf-8'), separators=(',', ':'))
        sp = s.sp; full = sp['hullMass'] + sp['ballastMass'] + sp['cargoMax'] + sp['gunMass'] * sp['gunsMax'] + sp['crewMax'] * .1; disp = h.volume(s.c['draft']) * 1.025; lo, hi = .1, D * 1.1
        for _ in range(30): mid = (lo + hi) / 2; lo, hi = (mid, hi) if h.volume(mid) * 1.025 < full else (lo, mid)
        lat = sum((h.zs((j + .5) * s.c['draft'] / 40) - h.za((j + .5) * s.c['draft'] / 40)) * s.c['draft'] / 40 for j in range(40)); hz = z = lerp(h.za(D), h.zs(D), s.waist[0] * .62); rz = (s.c['draft'] - .12) * s.rudw * .93
        geo = dict(id=s.id, hull=h.table(), sails=[dict(node=q['node'], kind=q['kind'], mast=q['mast'], area=q['area'], x=0, y=round(q['center'][1], 2), z=round(q['center'][2], 2), width=round(q['size'][0], 2), height=round(q['size'][1], 2)) for q in s.sails], guns=[dict(node=n, x=round(p[0], 2), y=round(p[1], 2), z=round(p[2], 2), side=sd) for n, p, sd in s.guns], masts=[[0, round(m['y0'], 2), m['z'], round(m['truck'].y - m['y0'], 2)] for m in k],
            helm=P3((0, s.floor_at(hz) + 1.6 if s.id != 'barca' else h.deck(.1) + 1.4, hz)), camera=P3((0, D + 4, 0)), bow=P3((0, D, h.zs(D))), stern=P3((0, D, h.za(D))), keelArea=round(lat, 1), rudderArea=round(rz, 2)); os.makedirs(HERE + '/geo', exist_ok=True); json.dump(geo, open(HERE + '/geo/%s.json' % s.id, 'w', encoding='utf-8'), separators=(',', ':'))
        print('SHIP', s.id, {n: m.tris() for n, m in parts.items() if n in ('hull', 'hull_lod1', 'hull_lod2')}, 'all lod0', sum(m.tris() for n, m in parts.items() if 'lod' not in n and n != 'lid'), 'ropes', len(s.ropes), 'run', len(s.run), 'design t %.0f masses t %.0f ratio %.2f full draft %.2f deck %.1f keelArea %.0f/%s rudder %.1f/%s' % (disp, full, disp / full, mid, D, lat, sp['keelArea'], rz, sp['rudderArea']))
        if prev:
            a = SK(); [a.add(m, move(*piv[n])) for n, m in parts.items() if 'lod' not in n and n != 'lid' and n[:3] not in ('dam', 'car')]
            for r in s.ropes: a.tube([r[2 + j:5 + j] for j in range(0, len(r) - 2, 3)], max(.02, r[0]), 3)
            for sl in s.sails:
                if sl['kind']: a.poly([sl['pivot'] + sl[k] for k in 'TPC'], LINEN, (1, .9, .7), (1, 0, 0))
                else: a.quad(*[sl['pivot'] + V(*p) for p in ((-sl['wh'] / 2, -.1, .1), (sl['wh'] / 2, -.1, .1), (sl['wf'] / 2, -sl['h'], .1), (-sl['wf'] / 2, -sl['h'], .1))], LINEN, (1, .9, .7), (0, 0, 1))
            Z = h.L; preview(prev + '/ship_%s_q.png' % s.id, {'a': a}, (Z * 1.15, Z * .75, -Z * 1.05), (0, D + Z * .22, 0), (1100, 800), False); preview(prev + '/ship_%s_b.png' % s.id, {'a': a}, (Z * 1.45, D + Z * .12, Z * .85), (0, D + Z * .25, 0), (1100, 800), False)
if __name__ == '__main__':
    a = args(); [Ship(i).make(a[1] if len(a) > 1 else None) for i in (C if a[0] == 'all' else a[0].split(','))]
