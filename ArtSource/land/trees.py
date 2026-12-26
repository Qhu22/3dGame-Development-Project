"""Trees, bushes and rocks. Layers 40+n = tile n of leaves_diff.png with uv 0..1. blender -b -P trees.py -- <repo>/ArtSource/lib out.fbx [preview.png]"""
import sys; P = sys.argv[sys.argv.index('--') + 1:]; sys.path.insert(0, P[0])
from meshkit import *
import random, math, bmesh
rnd = random.Random(11); U = [(0, 0), (1, 0), (1, 1), (0, 1)]; pi = math.pi
def card(m, c, n, s, tile, tint, mask=1.0, roll=None, uv=U):
    c, n = V(c), V(n).normalized(); r = (V(0, 1, 0) if abs(n.y) < .95 else V(1, 0, 0)).cross(n).normalized(); u = n.cross(r); a = rnd.uniform(0, 2 * pi) if roll is None else roll; x, y = r * math.cos(a) + u * math.sin(a), u * math.cos(a) - r * math.sin(a); h = s / 2
    m.poly((c - x * h - y * h, c + x * h - y * h, c + x * h + y * h, c - x * h + y * h), 40 + tile, tint, n, mask, uv)
def g(k): return (k, k, k)
def trunk(m, pts, r0, r1, n, tint=(.5, .5, .5)):
    m.tube(pts, r0, n, 23, tint, r1, True, .85)
def blob(m, c, rad, cards, size, tile, k=1.0, flat=1.0, low=.45):
    """Leaf clump: cards on and inside an ellipsoid; darker inside and below."""
    c = V(c)
    for i in range(cards):
        y = 1 - 2 * (i + .5) / cards; a = i * 2.39996 + rnd.uniform(-.3, .3); q = math.sqrt(max(0, 1 - y * y)); d = Vec((math.cos(a) * q, y, math.sin(a) * q)); f = rnd.uniform(.62, 1.0); p = c + Vec((d.x * rad[0], d.y * rad[1], d.z * rad[2])) * f; n = d + Vec((rnd.uniform(-.55, .55), rnd.uniform(-.2, .7) * flat, rnd.uniform(-.55, .55))); card(m, p, n, size * rnd.uniform(.82, 1.18), tile, g(.5 * k * rnd.uniform(.86, 1.12)), max(.15, min(1, low + (f - .62) * .9 + .33 * (y + .3))))
def crooked(h, bend, n=4): a = rnd.uniform(0, 2 * pi); return [(math.cos(a) * bend * (i / n) ** 1.7 * 1.0, h * i / n - (.6 if i == 0 else 0), math.sin(a) * bend * (i / n) ** 1.7) for i in range(n + 1)]
def leafy(lod, h, crown, blobs, cards, size, tile, bark=(.5, .5, .5), r=.28, k=1.0, bend=.5):
    m = MK(); t = crooked(h, bend); trunk(m, t, r, r * .45, 7 if lod == 0 else 4, bark); top = V(t[-1])
    for (x, y, z, rx, ry, rz) in blobs:
        if lod == 0: trunk(m, [tuple(V(t[-2])), (x * .6, y - ry * .55, z * .6), (x, y, z)], r * .4, .05, 4, bark)
        blob(m, (x, y, z), (rx, ry, rz), cards if lod == 0 else max(5, cards // 3), size if lod == 0 else size * 1.62, tile, k)
    return m
def oak(l): return leafy(l, 5.2, 0, [(0, 8.6, 0, 3.2, 2.6, 3.2), (2.9, 7.0, .8, 2.5, 1.9, 2.4), (-2.6, 7.2, 1.3, 2.5, 2.0, 2.4), (.4, 6.9, -2.9, 2.6, 1.9, 2.4), (-.6, 6.6, 3.0, 2.3, 1.7, 2.1)], 24, 2.7, 0, (.45, .42, .4), .42, .95)
def beech(l): return leafy(l, 8, 0, [(0, 12.8, 0, 2.7, 3.0, 2.7), (1.9, 10, .7, 2.5, 2.6, 2.4), (-1.7, 9.7, 1.1, 2.5, 2.6, 2.4), (.2, 9.3, -2.0, 2.5, 2.4, 2.3), (0, 7.4, .6, 2.9, 1.7, 2.9)], 24, 2.6, 1, (.62, .62, .6), .36)
def birch(l): return leafy(l, 9, 0, [(0, 11.2, 0, 1.4, 2.2, 1.4), (.9, 8.8, .3, 1.6, 2.2, 1.6), (-.9, 8.0, .4, 1.6, 2.1, 1.6), (.1, 6.8, -.9, 1.7, 1.8, 1.6)], 17, 2.0, 2, (1.0, 1.0, .98), .17, 1.05, .8)
def olive(l): return leafy(l, 1.9, 0, [(.1, 4.0, 0, 1.9, 1.5, 1.8), (1.5, 3.3, .5, 1.5, 1.15, 1.4), (-1.4, 3.4, .3, 1.5, 1.2, 1.5), (0, 3.1, -1.4, 1.5, 1.1, 1.4)], 20, 1.6, 3, (.5, .47, .43), .34, 1.0, .6)
def poplar(l): return leafy(l, 12, 0, [(0, 16.3, 0, .9, 2.4, .9), (.15, 12.8, 0, 1.25, 2.8, 1.25), (-.1, 9.2, .1, 1.45, 2.8, 1.45), (0, 5.6, 0, 1.3, 2.4, 1.3)], 24, 1.9, 8, (.55, .53, .48), .28, 1.0, .15)
def umbrella(l):
    m = MK(); t = crooked(8.6, 1.0); trunk(m, t, .34, .22, 7 if l == 0 else 4, (.62, .45, .36)); T = V(t[-1])
    for i in range(7):
        a = i * 2 * pi / 6; r = 3.1 if i < 6 else 0; c = (T.x + math.cos(a) * r, 11.0 + (.7 if i == 6 else rnd.uniform(-.25, .25)), T.z + math.sin(a) * r); 
        if l == 0 or i % 2 == 0: trunk(m, [tuple(T), (T.x + math.cos(a) * r * .6, 10.0, T.z + math.sin(a) * r * .6), c], .15, .05, 4, (.62, .45, .36))
        blob(m, c, (2.1, .95, 2.1), 15 if l == 0 else 6, 2.3 if l == 0 else 3.5, 4, .95, 1.6, .5)
    return m
def pine(l, h=12.5, tint=(.66, .43, .32), k=1.0, n=8, spread=2.2):
    m = MK(); t = crooked(h, .9); trunk(m, t, .30, .08, 7 if l == 0 else 4, tint)
    for i in range(n):
        f = .48 + .52 * i / (n - 1); a = i * 2.4; r = spread * (1.12 - f) * 1.9 if i < n - 1 else 0; y = h * f; b = V(t[min(4, int(f * 4))]); c = (b.x * f + math.cos(a) * r, y + .5, b.z * f + math.sin(a) * r)
        if l == 0 and r > 0: trunk(m, [(b.x * f, y - .5, b.z * f), c], .11, .04, 4, tint)
        blob(m, c, (1.45, .95, 1.45), 12 if l == 0 else 5, 2.1 if l == 0 else 3.2, 4, k, 1.2, .5)
    return m
def spruce(l):
    m = MK(); h = 17.0; trunk(m, [(0, -.6, 0), (0, h * .5, 0), (0, h - .3, 0)], .26, .03, 6 if l == 0 else 4, (.5, .42, .38)); L = 15 if l == 0 else 8
    for i in range(L):
        f = i / (L - 1); y = 1.7 + (h - 2.4) * f ** .92; r = 3.5 * (1 - f) ** .86 + .42; n = (7 if f < .7 else 5) if l == 0 else 4
        for j in range(n):
            a = 2 * pi * (j + (i % 2) * .5) / n + rnd.uniform(-.18, .18); R = r * rnd.uniform(.88, 1.1); w = R * (.62 if l == 0 else .95) + .25; d = Vec((math.cos(a), 0, math.sin(a))); s = Vec((-d.z, 0, d.x)); dr = -.36 * R; o = Vec((0, y, 0)); up = Vec((0, .34 * w * (1 if j % 2 else -1), 0)) * .5; q = (.42, 1, 1, .42)
            m.poly((o - s * w / 2 - up, o + d * R - s * w / 2 + Vec((0, dr, 0)) - up, o + d * R + s * w / 2 + Vec((0, dr, 0)) + up, o + s * w / 2 + up), 45, g(.5 * rnd.uniform(.85, 1.15)), (0, 1, 0), q, U)
    for a in (0, pi / 2): d = Vec((math.cos(a), 0, math.sin(a))) * .5; o = Vec((0, h - 1.7, 0)); m.poly((o - d, o + d, o + d + Vec((0, 2.2, 0)), o - d + Vec((0, 2.2, 0))), 45, g(.52), (d.z, 0, -d.x), 1, [(0, 0), (0, 1), (1, 1), (1, 0)])
    return m
def cypress(l):
    m = MK(); trunk(m, [(0, -.5, 0), (0, 3, 0)], .2, .12, 5); L = 7 if l == 0 else 4
    for i in range(L):
        f = i / (L - 1); y = 1.6 + 10.2 * f; r = .95 * math.sin(pi * (.24 + .70 * f)) + .12; n = 7 if l == 0 else 4
        for j in range(n): a = 2 * pi * (j + (i % 2) * .5) / n; d = Vec((math.cos(a), .12, math.sin(a))); card(m, Vec((d.x * r * .7, y, d.z * r * .7)), d + Vec((rnd.uniform(-.3, .3), 0, rnd.uniform(-.3, .3))), 1.0, 6, g(.5 * rnd.uniform(.85, 1.15)), .55 + .45 * f, 0) if False else m.poly(*_up(d, y, r, 1.5 * r + .5, 2.9 if l == 0 else 4.2))
    return m
def _up(d, y, r, w, h):
    s = Vec((-d.z, 0, d.x)); c = Vec((d.x * r * .72, y, d.z * r * .72)); u = Vec((-d.x * .10, 1, -d.z * .10)); w /= 2; h /= 2; k = .5 * rnd.uniform(.82, 1.15); return (c - s * w - u * h, c + s * w - u * h, c + s * w + u * h, c - s * w + u * h), 46, (k, k, k), tuple(d), (.6, .6, 1, 1), U
def palm(l):
    m = MK(); t = crooked(8.2, 1.1, 5); m.tube(t, .24, 7 if l == 0 else 4, 23, (.62, .54, .42), .19, True, .9); T = V(t[-1]); n = 24 if l == 0 else 11
    for i in range(n):
        a = i * 2.39996; e = 1.05 - 1.75 * (i / n); L = 3.7 * rnd.uniform(.9, 1.1); d = Vec((math.cos(a), 0, math.sin(a))); s = Vec((-d.z, 0, d.x)); w = (.62 if l == 0 else 1.0); p = T.copy(); sg = 4 if l == 0 else 2; k = .5 * rnd.uniform(.85, 1.15)
        for j in range(sg):
            u0, u1 = j / sg, (j + 1) / sg; an = e - 1.25 * (j + .5) / sg; q = p + (d * math.cos(an) + Vec((0, math.sin(an), 0))) * (L / sg); m.poly((p - s * w, q - s * w, q + s * w, p + s * w), 47, (k, k, k), (0, 1, 0), (.55 if j == 0 else .9, .95, .95, .55 if j == 0 else .9), [(u0, 0), (u1, 0), (u1, 1), (u0, 1)]); p = q
    if l == 0: blob(m, (T.x, T.y - .3, T.z), (.35, .3, .35), 6, .7, 7, .7)
    return m
def bush(l, tile=9, k=1.0, s=1.0):
    m = MK(); 
    for x, z, r in ((0, 0, 1.0), (.95, .3, .75), (-.7, .6, .8)): blob(m, (x * s, .75 * r * s, z * s), (r * s, .8 * r * s, r * s), 13 if l == 0 else 5, 1.15 * s if l == 0 else 1.8 * s, tile, k, 1, .5)
    return m
def reed(l):
    m = MK()
    for i in range(9 if l == 0 else 4): a = i * 2.4; r = .25 + .85 * rnd.random(); w = 1.0 if l == 0 else 1.5; d = Vec((math.cos(a * 1.7), 0, math.sin(a * 1.7))) * w; c = Vec((math.cos(a) * r, -.2, math.sin(a) * r)); h = rnd.uniform(1.9, 2.7); m.poly((c - d, c + d, c + d + Vec((0, h, 0)), c - d + Vec((0, h, 0))), 50, g(.5 * rnd.uniform(.85, 1.1)), (d.z, .3, -d.x), (.5, .5, 1, 1), U)
    return m
def rock(l, sx, sy, sz, seed, cut=.42):
    from mathutils import noise; b = bmesh.new(); bmesh.ops.create_icosphere(b, subdivisions=3 if l == 0 else 2, radius=1); pl = []; r = random.Random(seed)
    for i in range(9): d = Vec((r.gauss(0, 1), r.gauss(0, .8), r.gauss(0, 1))).normalized(); pl.append((d, r.uniform(.62, .9)))
    for v in b.verts:
        p = v.co.normalized()
        for d, q in pl:
            t = p.dot(d)
            if t > q: p = p - d * (t - q)
        p = p * (1 + .16 * noise.noise(p * 2.1 + Vec((seed, 0, 0)))); v.co = Vec((p.x * sx, p.y * sy, p.z * sz))
    m = MK()
    for f in b.faces: c = f.calc_center_median(); y = c.y / sy; m.poly([tuple(v.co) for v in f.verts], 19, g(.5 * (1 + .08 * r.uniform(-1, 1))), tuple(c), max(.45, min(1, .75 + .35 * y)), None, True)
    return m
def birchlow(l): return bush(l, 14, 1.0, .75)
parts = {}
for n, f in dict(umbrella=umbrella, pine=lambda l: pine(l, 13.5, (.5, .4, .34), .95, 9, 2.3), spruce=spruce, scots=lambda l: pine(l, 14.5, (.82, .5, .34), 1.08, 8, 1.9), birch=birch, oak=oak, beech=beech, olive=olive, cypress=cypress, palm=palm, poplar=poplar, bush=bush, reed=reed, rockA=lambda l: rock(l, 1.6, 1.1, 1.3, 3), rockB=lambda l: rock(l, 1.0, 1.5, .9, 8), heather=birchlow).items():
    for l in (0, 1): rnd.seed(hash_ := sum(map(ord, n)) * 7); parts[f'{n}_{l}'] = f(l)
print({n: m.tris() for n, m in parts.items()}); export_all(P[1], parts)
if len(P) > 2: preview(P[2], {n: m for n, m in parts.items() if n.endswith('_0')}, size=(1600, 420))
