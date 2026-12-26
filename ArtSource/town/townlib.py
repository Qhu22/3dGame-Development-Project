"""Parts of buildings: walls with openings, roofs, towers, street things. All in the wall frame: x along the wall, y up, z out of the wall."""
import sys, os, math, random
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
import meshkit
from meshkit import *
MEAN = {0: (.299, .083, .025), 1: (.166, .160, .140), 2: (.090, .080, .067), 3: (.482, .475, .437), 4: (.058, .052, .039), 5: (.407, .365, .350), 6: (.272, .221, .142), 7: (.185, .146, .098), 8: (.265, .218, .141), 9: (.454, .376, .284), 10: (.148, .092, .075), 11: (.118, .072, .043), 12: (.152, .131, .105), 13: (.122, .091, .063), 14: (.062, .059, .051), 15: (.223, .17, .107), 16: (.169, .121, .024), 17: (.311, .229, .101), 18: (.416, .295, .194), 19: (.229, .143, .082), 20: (.378, .378, .388), 21: (.284, .243, .112), 22: (.284, .407, .613), 23: (.119, .097, .057), 24: (.05, .07, .1), 25: (.214, .214, .214), 26: (.033, .033, .036), 27: (.48, .23, .04), 28: (.26, .17, .073), 29: (.107, .04, .015), 30: (.57, .27, .155), 31: (.17, .15, .125)}
meshkit.LAYER_RGB.clear(); meshkit.LAYER_RGB.update(MEAN)
def lin(h):
    if isinstance(h, str): h = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return [c / 12.92 if c <= .04045 else ((c + .055) / 1.055) ** 2.4 for c in h]
def T(layer, h):
    """Tint that turns the average colour of a layer into the sRGB colour h."""
    return tuple(max(.015, min(1, a / (2 * b))) for a, b in zip(lin(h), MEAN[layer]))
def mul(t, k): return tuple(max(.01, min(1, c * k)) for c in t)
IRON = (.5, .5, .5); LAMP = (1, .5, .5)
SEG = [False]
def outline(k, hw, h):
    """Right half of an opening from the ground to the top, as (x, y)."""
    if k == 'arch': return [(hw, 0)] + [(hw * math.cos(a), h - hw + hw * math.sin(a)) for a in ((math.radians(30 * i) for i in range(4)) if SEG[0] else (math.radians(18 * i) for i in range(6)))]
    if k == 'seg':
        r = .3 * hw; R = (hw * hw + r * r) / (2 * r); c = h - R; a0 = math.asin(hw / R); return [(hw, 0)] + [(R * math.sin(a0 * (1 - i / 3)), c + R * math.cos(a0 * (1 - i / 3))) for i in range(4)]
    if k == 'point':
        R = 1.8 * hw; e = R - hw; am = math.acos(e / R); top = R * math.sin(am); return [(hw, 0)] + [(max(0, R * math.cos(am * i / 4) - e), h - top + R * math.sin(am * i / 4)) for i in range(5)]
    if k == 'horse':
        c = h - hw; return [(hw * .8, 0)] + [(hw * math.cos(a), c + hw * math.sin(a)) for a in ((math.radians(-37 + 127 * i / 4) for i in range(5)) if SEG[0] else (math.radians(-37 + 127 * i / 6) for i in range(7)))]
    if k == 'ogee': return [(hw, 0)] + [(hw * x, h - hw * 1.7 * (1 - y)) for x, y in ((1, 0), (.98, .22), (.8, .45), (.45, .62), (.16, .78), (0, 1))]
    return [(hw, 0), (hw, h)]
def full(o):
    l = [(-x, y) for x, y in reversed(o)]; return o + (l[1:] if o[-1][0] < 1e-3 else l)
class Op(dict):
    def __getattr__(s, k): return s.get(k)
def win(x, y, w, h, **k): return Op(x=x, y=y, w=w, h=h, k=k.pop('k', 'win'), sh=k.pop('sh', 'rect'), **k)
def door(x, w, h, **k): return Op(x=x, y=k.pop('y', 0), w=w, h=h, k='door', sh=k.pop('sh', 'rect'), **k)
def spread(L, n, m=.0): s = (L - 2 * m) / n; return [-L / 2 + m + s * (i + .5) for i in range(n)]
class B(MK):
    def __init__(s, lod=False, seed=0, eco=False): super().__init__(); s.lod = lod; s.eco = eco; SEG[0] = eco; s.seed = seed; s.door = None; s.sign = None; s.lights = []; s.spots = []; s.stone = (9, (.5, .5, .5))
    def rnd(s, *k): return random.Random(f'{s.seed}|{k}').random()
    def pick(s, seq, *k): return seq[int(s.rnd(*k) * len(seq)) % len(seq)]
    def wp(s, x, y, z): p = s.M[-1] @ V(x, y, z); return [round(p.x, 2), round(p.y, 2), round(p.z, 2)]
    def on(s, k, w, d, y=0, cx=0, cz=0):
        """Frame of side k (0 front, 1 right, 2 back, 3 left) of a block w x d."""
        return s.at(move(cx, y, cz) @ rotY(90 * k) @ move(0, 0, (d if k % 2 == 0 else w) / 2))
    # --- flat things on a wall
    def strip(s, a, b, w, p=.05, layer=12, tint=W, z=0, big=False, mask=1.0, ends=False):
        if s.lod and not big: return
        dx, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dx, dy) or 1e-6; nx, ny = -dy / L * w / 2, dx / L * w / 2; c = [(a[0] + nx, a[1] + ny), (a[0] - nx, a[1] - ny), (b[0] - nx, b[1] - ny), (b[0] + nx, b[1] + ny)]
        s.poly([(x, y, z + p) for x, y in c], layer, tint, (0, 0, 1), mask, [(0, 0), (w, 0), (w, L), (0, L)])
        if s.lod: return
        for i, j, o in ((0, 3, (nx, ny, 0)), (1, 2, (-nx, -ny, 0))) + (((0, 1, (-dx, -dy, 0)), (2, 3, (dx, dy, 0))) if ends else ()): s.poly([(*c[i], z), (*c[j], z), (*c[j], z + p), (*c[i], z + p)], layer, tint, o, mask * .9, [(0, 0), (0, L), (p, L), (p, 0)])
    def bx(s, c, size, layer=12, tint=W, faces='xXyYZ', mask=1.0, big=False, low=None):
        if s.lod and not big: return
        s.box(c, size, layer, tint, faces, mask, low)
    def band(s, L, y0, y1, p=.05, layer=9, tint=W, z=0, big=False, under=True, mask=1.0):
        """Course along the whole wall."""
        if s.lod and not big: return
        s.box((0, (y0 + y1) / 2, z + p / 2), (L, y1 - y0, p), layer, tint, 'Z' if s.lod else ('ZYy' if under else 'ZY'), mask)
    def around(s, op, t=.14, p=.05, layer=9, tint=W, z=0, foot=False):
        """Frame around an opening."""
        if s.lod: return
        o = full(outline(op.sh, op.w / 2, op.h)); n = len(o); q = []
        for i, (x, y) in enumerate(o):
            a, b = o[max(i - 1, 0)], o[min(i + 1, n - 1)]; e = (x - a[0], y - a[1]); f = (b[0] - x, b[1] - y); le, lf = math.hypot(*e), math.hypot(*f); e = (e[0] / le, e[1] / le) if le > 1e-6 else None; f = (f[0] / lf, f[1] / lf) if lf > 1e-6 else e; e = e or f; nx, ny = e[1] + f[1], -e[0] - f[0]; l = math.hypot(nx, ny) or 1; k = 1 / max(.5, (nx * e[1] - ny * e[0]) / l); q.append((x + nx / l * t * k, y + ny / l * t * k))
        for i in range(n - 1):
            a, b, c, d = o[i], o[i + 1], q[i + 1], q[i]; P = lambda r, zz: (op.x + r[0], op.y + r[1], zz)
            if math.hypot(a[0] - b[0], a[1] - b[1]) < 1e-4: continue
            s.poly([P(a, z + p), P(b, z + p), P(c, z + p), P(d, z + p)], layer, tint, (0, 0, 1)); m = ((c[0] + d[0] - a[0] - b[0]), (c[1] + d[1] - a[1] - b[1]), 0); s.poly([P(d, z), P(c, z), P(c, z + p), P(d, z + p)], layer, tint, m, .85)
            if not s.eco: s.poly([P(a, z), P(b, z), P(b, z + p), P(a, z + p)], layer, tint, (-m[0], -m[1], 0), .7)
    def face(s, L, H, layer, tint, ops=(), y=0, z=0, draw=True, **st):
        """Wall with openings. st = defaults for every opening."""
        ops = [Op({**st, **o}) for o in ops]; mk = lambda v: min(1, .5 + max(0, v) / 1.7 * .5)
        if s.lod:
            ys = [y, 1.7, y + H] if y < 1 and y + H > 2.2 else [y, y + H]
            for a, b in zip(ys, ys[1:]): s.poly([(-L / 2, a, z), (L / 2, a, z), (L / 2, b, z), (-L / 2, b, z)], layer, tint, (0, 0, 1), (mk(a), mk(a), mk(b), mk(b)))
        else:
            r = lambda v: round(v, 4); xs = sorted({r(-L / 2), r(L / 2), *[r(max(-L / 2, o.x - o.w / 2)) for o in ops], *[r(min(L / 2, o.x + o.w / 2)) for o in ops]}); ys = sorted({r(y), r(y + H), *([1.7] if y < 1 and y + H > 2.2 and not any(o.y < 1.7 < o.y + o.h for o in ops) else []), *[r(max(y, o.y)) for o in ops], *[r(min(y + H, o.y + o.h)) for o in ops]})
            for a, b in zip(xs, xs[1:]):
                for c, d in zip(ys, ys[1:]):
                    if b - a < 1e-3 or d - c < 1e-3 or any(abs((a + b) / 2 - o.x) < o.w / 2 and o.y < (c + d) / 2 < o.y + o.h for o in ops): continue
                    s.poly([(a, c, z), (b, c, z), (b, d, z), (a, d, z)], layer, tint, (0, 0, 1), (mk(c), mk(c), mk(d), mk(d)))
        if draw: [s.opening(o, layer, tint, z, mk) for o in ops]
    def shape(s, o, z, layer, tint, mask=1.0, out=(0, 0, 1)):
        p = outline(o.sh, o.w / 2, o.h)
        if s.lod and len(p) > 2: p = [p[0]] + p[1::2] + ([p[-1]] if len(p) % 2 else [])
        for (a, c), (b, d) in zip(p, p[1:]):
            if d - c > 1e-4: s.poly([(o.x - a, o.y + c, z), (o.x + a, o.y + c, z), (o.x + b, o.y + d, z), (o.x - b, o.y + d, z)] if b > 1e-3 else [(o.x - a, o.y + c, z), (o.x + a, o.y + c, z), (o.x, o.y + d, z)], layer, tint, out, mask)
    def opening(s, o, layer, tint, z, mk):
        D = o.dp or (.2 if o.k != 'open' else .35); hw = o.w / 2; r = s.rnd('o', round(o.x, 2), round(o.y, 2), round(z + s.M[-1].translation.x + s.M[-1].translation.z * 3, 1)); gl = (.35 + .3 * r,) * 3; wood = o.leaf or T(12, '#5a4230'); back = {'win': (24, gl), 'door': (12, wood), 'hatch': (12, wood), 'blind': (layer, mul(tint, .85))}.get(o.k)
        if o.k == 'door' and o.y < 1: s.door = s.door or s.wp(o.x, o.y, z)
        if s.lod:
            if o.k == 'open': s.shape(o, z + .03, 12, T(12, '#1c1712'), .3); return
            if o.shut and r < .12 and o.k == 'win': s.shape(o, z + .03, 12, o.shut); return
            s.shape(o, z + .03, *back, mask=.8)
            if o.shut and o.k == 'win':
                for q in (-1, 1): x = o.x + q * hw * 1.5; s.poly([(x - hw / 2, o.y, z + .05), (x + hw / 2, o.y, z + .05), (x + hw / 2, o.y + o.h, z + .05), (x - hw / 2, o.y + o.h, z + .05)], 12, o.shut, (0, 0, 1))
            return
        p = outline(o.sh, hw, o.h)
        for q in (-1, 1):
            for (a, c), (b, d) in zip(p, p[1:]):
                if d - c > 1e-4 and (hw - a > 1e-3 or hw - b > 1e-3): s.poly([(o.x + q * hw, o.y + c, z), (o.x + q * a, o.y + c, z), (o.x + q * b, o.y + d, z), (o.x + q * hw, o.y + d, z)], layer, tint, (0, 0, 1), mk(o.y + c))
                s.poly([(o.x + q * a, o.y + c, z), (o.x + q * b, o.y + d, z), (o.x + q * b, o.y + d, z - D), (o.x + q * a, o.y + c, z - D)], layer if o.k != 'open' else o.jl or layer, tint, ((c - d) and (-q, -(a - b) / max(1e-3, d - c), 0) or (0, -1, 0)), .7)
        if p[-1][0] > 1e-3: s.poly([(o.x - hw, o.y + o.h, z), (o.x + hw, o.y + o.h, z), (o.x + hw, o.y + o.h, z - D), (o.x - hw, o.y + o.h, z - D)], layer, tint, (0, -1, 0), .55)
        s.poly([(o.x - p[0][0], o.y, z), (o.x + p[0][0], o.y, z), (o.x + p[0][0], o.y, z - D), (o.x - p[0][0], o.y, z - D)], *(s.stone if o.y > .2 else (7, W)), (0, 1, 0), .8)
        if back: s.shape(o, z - D, *back)
        ft = o.frame or T(3, '#d9d0bd'); zf = z - D + .03
        if o.k == 'win':
            for i in range(1, (o.nv if o.nv is not None else 1) + 1): x = o.x - hw + o.w * i / ((o.nv if o.nv is not None else 1) + 1); s.poly([(x - .025, o.y, zf), (x + .025, o.y, zf), (x + .025, o.y + o.h, zf), (x - .025, o.y + o.h, zf)], 3, ft, (0, 0, 1))
            for i in range(1, (o.nh or 2)): y = o.y + o.h * i / (o.nh or 2); s.poly([(o.x - hw, y - .025, zf), (o.x + hw, y - .025, zf), (o.x + hw, y + .025, zf), (o.x - hw, y + .025, zf)], 3, ft, (0, 0, 1))
            if o.sh == 'rect' and not o.bare and not s.eco:
                for a, b in (((-hw, .03), (hw, .03)), ((-hw, o.h - .03), (hw, o.h - .03)), ((-hw + .03, 0), (-hw + .03, o.h)), ((hw - .03, 0), (hw - .03, o.h))): x0, x1 = min(a[0], b[0]) - (.03 if a[0] == b[0] else 0), max(a[0], b[0]) + (.03 if a[0] == b[0] else 0); y0, y1 = min(a[1], b[1]) - (.03 if a[1] == b[1] else 0), max(a[1], b[1]) + (.03 if a[1] == b[1] else 0); s.poly([(o.x + x0, o.y + y0, zf + .01), (o.x + x1, o.y + y0, zf + .01), (o.x + x1, o.y + y1, zf + .01), (o.x + x0, o.y + y1, zf + .01)], 3, ft, (0, 0, 1))
            if o.shut:
                if r < .12: s.leaves(o, z, [0, 0], closed=True)
                else: s.leaves(o, z, [s.pick((0, 0, 0, 12, 60, 95), 'l', o.x, o.y), s.pick((0, 0, 0, 12, 50, 100), 'r', o.x, o.y)])
            if o.grille:
                for i in range(1, max(3, int(o.w / .16))): x = o.x - hw + o.w * i / max(3, int(o.w / .16)); s.poly([(x - .015, o.y, z), (x + .015, o.y, z), (x + .015, o.y + o.h, z), (x - .015, o.y + o.h, z)], 26, IRON, (0, 0, 1))
                for i in (1, 2, 3): y = o.y + o.h * i / 4; s.poly([(o.x - hw, y - .015, z - .01), (o.x + hw, y - .015, z - .01), (o.x + hw, y + .015, z - .01), (o.x - hw, y + .015, z - .01)], 26, IRON, (0, 0, 1))
            if o.lattice:
                n = int((o.w + o.h) / (.32 if s.eco else .22))
                for i in range(1, n):
                    c = i * (o.w + o.h) / n
                    for q in (1, -1): x0 = -hw + min(c, o.w); y0 = max(0, c - o.w); x1 = -hw + max(0, c - o.h); y1 = min(c, o.h); dx = .018; s.poly([(o.x + q * x0 - dx, o.y + y0, z - .04), (o.x + q * x0 + dx, o.y + y0, z - .04), (o.x + q * x1 + dx, o.y + y1, z - .04), (o.x + q * x1 - dx, o.y + y1, z - .04)], 12, o.lattice, (0, 0, 1))
            if o.sill is not False: s.bx((o.x, o.y - .05, z + .07), (o.w + .28, .1, .14), *(o.sl or s.stone))
            if o.fl and s.rnd('fl', o.x, o.y) < o.fl: s.flowers(o.x, o.y + .02, z + .2, o.w)
        if o.k in ('door', 'hatch') and o.w < 2.2:
            for y in (.22, .75): s.poly([(o.x - hw * .9, o.y + o.h * y - .035, zf - .01), (o.x + hw * .25, o.y + o.h * y - .02, zf - .01), (o.x + hw * .25, o.y + o.h * y + .02, zf - .01), (o.x - hw * .9, o.y + o.h * y + .035, zf - .01)], 26, IRON, (0, 0, 1))
            s.bx((o.x + hw * .7, o.y + min(1.1, o.h * .5), zf + .03), (.06, .16, .08), 27)
        if o.t: s.around(o, o.t, o.tp or .05, *(o.trim or s.stone), z=z)
        if o.hood: s.bx((o.x, o.y + o.h + (o.t or 0) + .09, z + .1), (o.w + .5, .1, .2), *(o.trim or s.stone)); s.bx((o.x, o.y + o.h + (o.t or 0) + .01, z + .06), (o.w + .3, .07, .12), *(o.trim or s.stone))
        if o.bal: s.balcony(o.x, o.y, o.w + .8, z, o.bal)
        if o.k == 'door' and o.y < 1: s.step(o.x, o.w, z, o.y); s.door = s.door or s.wp(o.x, o.y, z)
    def leaves(s, o, z, ang, closed=False):
        hw = o.w / 2; h = o.h
        if closed: s.box((o.x, o.y + h / 2, z - .03), (o.w, h, .05), 12, o.shut, 'Z'); s.strip((o.x, o.y), (o.x, o.y + h), .03, .012, 12, mul(o.shut, .5), z); return
        for q, a in ((-1, ang[0]), (1, ang[1])):
            with s.at(move(o.x + q * (hw + .02), o.y, z + .02) @ rotY(-q * a)): s.box((q * hw / 2, h / 2, .025), (hw, h, .04), 12, o.shut, 'ZzxX' if a else 'ZxX'); s.eco or [s.poly([(q * hw / 2 - hw * .42, y, .05), (q * hw / 2 + hw * .42, y, .05), (q * hw / 2 + hw * .42, y + .06, .05), (q * hw / 2 - hw * .42, y + .06, .05)], 12, mul(o.shut, .6), (0, 0, 1)) for y in (h * .2, h * .78)]
    def step(s, x, w, z, y): s.bx((x, max(y, .16) / 2, z + .28), (w + .5, max(y, .16), .56), 7, W); (y > .3) and [s.bx((x, (y - .17 * i) / 2, z + .56 + .15 + .3 * (i - 1)), (w + .5 + .3 * i, y - .17 * i, .3), 7, W) for i in range(1, int(y / .17))]
    def balcony(s, x, y, w, z, kind='iron', d=.75):
        if s.lod: s.box((x, y - .07, z + d / 2), (w, .14, d), *s.stone, 'xXyYZ'); s.poly([(x - w / 2, y, z + d), (x + w / 2, y, z + d), (x + w / 2, y + .4, z + d), (x - w / 2, y + .4, z + d)], 26, IRON, (0, 0, 1), .8); return
        s.box((x, y - .07, z + d / 2), (w, .14, d), *(s.stone if kind != 'wood' else (12, T(12, '#5a4230'))), 'xXyYZ'); [s.box((x + q * (w / 2 - .2), y - .27, z + .16), (.14, .28, .32), *s.stone, 'xXyZ') for q in (-1, 1)]
        n = int(w / (.15 if kind == 'iron' else .26)); P = [(x - w / 2 + .03 + (w - .06) * i / n, z + d - .04) for i in range(n + 1)] + [(x + q * (w / 2 - .03), z + d * i / 5) for i in range(1, 5) for q in (-1, 1)]
        lt = (26, IRON) if kind == 'iron' else (12, T(12, '#6b4a30')) if kind == 'wood' else s.stone; t = .025 if kind == 'iron' else .07 if kind == 'wood' else .11
        for px, pz in P:
            if kind == 'stone': s.cyl((px, y, pz), t * .8, t * .5, .8, 5, *lt, caps=False)
            else: s.box((px, y + .45, pz), (t, .9, t), *lt, 'xXzZ')
        for c, e in (((x, y + .92, z + d - .04), (w, .06, .07 if kind != 'stone' else .2)), ((x - w / 2 + .03, y + .92, z + d / 2), (.07 if kind != 'stone' else .18, .06, d)), ((x + w / 2 - .03, y + .92, z + d / 2), (.07 if kind != 'stone' else .18, .06, d))): s.box(c, e, *lt)
        if s.rnd('bp', x, y) < .5: s.pot(x + w / 2 - .25, y, z + d - .25, .7)
    def oriel(s, x, y, w, h, d, layer, tint, n=2, roof=None, z=0, **k):
        """Closed box standing out of the wall with windows on three sides."""
        k = {'sill': False, **k}; hh = k.pop('hh', h * .62); y0 = k.pop('yy', h * .22)
        with s.at(move(x, 0, z + d)): s.face(w, h, layer, tint, [win(u, y + y0, min(.85, w / n - .25), hh) for u in spread(w, n)], y=y, **k)
        for q in (-1, 1):
            with s.at(move(x + q * w / 2, 0, z + d / 2) @ rotY(90 * q)): s.face(d, h, layer, tint, [win(0, y + y0, d * .5, hh)] if d > .7 else [], y=y, **k)
            s.brace(x + q * (w / 2 - .12), y, z, d * .85)
        s.poly([(x - w / 2, y, z), (x + w / 2, y, z), (x + w / 2, y, z + d), (x - w / 2, y, z + d)], 12, T(12, '#4a3626'), (0, -1, 0), .4)
        if roof: t = roof; s.poly([(x - w / 2 - .15, y + h - .05, z + d + .2), (x + w / 2 + .15, y + h - .05, z + d + .2), (x + w / 2 + .15, y + h + d * .5, z), (x - w / 2 - .15, y + h + d * .5, z)], *t, (0, 1, 1)); [s.poly([(x + q * (w / 2 + .15), y + h - .05, z + d + .2), (x + q * (w / 2 + .15), y + h + d * .5, z), (x + q * (w / 2 + .15), y + h - .05, z)], *t, (q, 0, 0)) for q in (-1, 1)]; s.poly([(x - w / 2 - .15, y + h - .05, z + d + .2), (x + w / 2 + .15, y + h - .05, z + d + .2), (x + w / 2 + .15, y + h - .05, z), (x - w / 2 - .15, y + h - .05, z)], 12, T(12, '#4a3626'), (0, -1, 0), .5)
    def brace(s, x, y, z, d, tint=None, w=.14):
        if not s.lod: s.beam((x, y - d * .95, z), (x, y - .04, z + d * .95), w, w, 12, tint or T(12, '#4a3626'))
    # --- roofs
    def roof(s, x0, x1, z0, z1, y, h, ox=0, oz=.4, layer=0, tint=W, axis='x', wall=None, thick=.14, sag=.05, n=4, ends=False, soffit=None):
        """Two slopes. ox = overhang at the gables, oz = at the eaves. wall = (layer, tint) of the gable triangles. ends = round tile ends."""
        if axis == 'z':
            with s.at(rotY(90)): s.roof(-z1, -z0, x0, x1, y, h, ox, oz, layer, tint, 'x', wall, thick, sag, n, ends, soffit)
            return
        zm = (z0 + z1) / 2; k = h / (zm - z0); a, b = x0 - ox, x1 + ox; e = y - oz * k; n = 1 if s.lod else n; sf = soffit or T(13, '#5f4a36'); X = [a + (b - a) * i / n for i in range(n + 1)]; dy = [0 if i in (0, n) else -sag * (.6 + .8 * s.rnd('sag', i)) for i in range(n + 1)]
        for g, z in ((-1, z0 - oz), (1, z1 + oz)):
            for i in range(n):
                (p, q), (u, v) = X[i:i + 2], dy[i:i + 2]; s.poly([(p, e + u * .5, z), (q, e + v * .5, z), (q, y + h + v, zm), (p, y + h + u, zm)], layer, tint, (0, 1, g), 1, [(p, 0), (q, 0), (q, math.hypot(h, zm - z0 + oz)), (p, math.hypot(h, zm - z0 + oz))]); s.poly([(p, e + u * .5 - thick, z), (q, e + v * .5 - thick, z), (q, e + v * .5, z), (p, e + u * .5, z)], layer, mul(tint, .8), (0, 0, g), .7)
            if not s.lod:
                s.poly([(a, e - thick - .03, z), (b, e - thick - .03, z), (b, y + h - thick - .1, zm), (a, y + h - thick - .1, zm)], 13, sf, (0, -1, 0), .4)
                if ends and g > 0:
                    m = int((b - a) / .27)
                    for i in range(m): x = a + (b - a) * (i + .5) / m; s.poly([(x - .1, e - .03, z + g * .05), (x + .1, e - .03, z + g * .05), (x + .06, e + .07, z + g * .05), (x - .06, e + .07, z + g * .05)], layer, mul(tint, .75 + .5 * s.rnd('te', i)), (0, 0, g)); s.poly([(x - .06, e + .07, z + g * .05), (x + .06, e + .07, z + g * .05), (x + .06, e + .07 + .3 * k + .02, z - g * .3), (x - .06, e + .07 + .3 * k + .02, z - g * .3)], layer, mul(tint, .75 + .5 * s.rnd('te', i)), (0, 1, g))
            for x, q in ((a, -1), (b, 1)): s.poly([(x, e - thick, z), (x, e, z), (x, y + h, zm), (x, y + h - thick, zm)], 13, sf, (q, 0, 0), .8)
        if not s.lod: [s.box(((X[i] + X[i + 1]) / 2, y + h + (dy[i] + dy[i + 1]) / 2 + .03, zm), (X[i + 1] - X[i], .16, .26), layer, mul(tint, .85), 'zZY' + ('x' if i == 0 else '') + ('X' if i == n - 1 else '')) for i in range(n)]
        if wall:
            for x, q in ((x0, -1), (x1, 1)): s.poly([(x, y, z0), (x, y, z1), (x, y + h, zm)], *wall, (q, 0, 0), .9)
    def hiproof(s, w, d, y, h, over=.5, layer=0, tint=W, cx=0, cz=0, soffit=None, thick=.13, rafters=0):
        x0, x1, z0, z1 = cx - w / 2, cx + w / 2, cz - d / 2, cz + d / 2; s.hip(x0, z0, x1, z1, y, h, over, layer, tint, thick)
        if s.lod: return
        i = min(w, d) / 2 + over; y0 = y - over * h / i; X0, X1, Z0, Z1 = x0 - over, x1 + over, z0 - over, z1 + over; r = min(X1 - X0, Z1 - Z0) / 2; xm, zm = cx, cz; r0, r1 = ((X0 + r, zm), (X1 - r, zm)) if w >= d else ((xm, Z0 + r), (xm, Z1 - r)); top = y + h + .04; c = mul(tint, .85)
        for p, q in (((X0, Z0), r0), ((X0, Z1), r0 if w >= d else r1), ((X1, Z0), r1 if w >= d else r0), ((X1, Z1), r1)): s.beam((p[0], y0 + .03, p[1]), (q[0], top, q[1]), .22, .12, layer, c)
        if abs(r0[0] - r1[0]) + abs(r0[1] - r1[1]) > .1: s.beam((r0[0], top, r0[1]), (r1[0], top, r1[1]), .24, .14, layer, c)
        if rafters:
            for k in range(4):
                with s.at(move(cx, 0, cz) @ rotY(90 * k) @ move(0, 0, (d if k % 2 == 0 else w) / 2)):
                    L = w if k % 2 == 0 else d
                    for x in spread(L, int(L / rafters)): s.box((x, y0 - .12, over / 2), (.1, .14, over), 12, soffit or T(12, '#5a4230'), 'xXyZ')
    def dormer(s, x, y, z, w, h, layer, tint, wall, k=.7, dz=2.2, **o):
        """Dormer whose front stands at z, on a slope that climbs k per metre towards -z."""
        with s.at(move(x, 0, z)):
            s.face(w, h, *wall, [win(0, y + .25, w * .6, h - .45, **{'sill': False, 't': .08, **o})], y=y); [s.poly([(q * w / 2, y, 0), (q * w / 2, y + h, 0), (q * w / 2, y + h, -h / k)], *wall, (q, 0, 0), .8) for q in (-1, 1)]
            g = w * .55; e = y + h; D = (h + g) / k; q = [(-w / 2 - .12, e - .12), (0, e + g), (w / 2 + .12, e - .12)]; s.poly([(-w / 2, e, 0), (w / 2, e, 0), (0, e + g, 0)], *wall, (0, 0, 1)); [s.poly([(a[0], a[1], .14), (b[0], b[1], .14), (b[0], b[1], -D), (a[0], a[1], -h / k)] if i == 0 else [(a[0], a[1], .14), (b[0], b[1], .14), (b[0], b[1], -h / k), (a[0], a[1], -D)], layer, tint, (-1 if i == 0 else 1, 1, 0)) for i, (a, b) in enumerate(zip(q, q[1:]))]
            if not s.lod: [s.strip(a, b, .12, .03, 12, T(12, '#4a3626'), .14, ends=True) for a, b in zip(q, q[1:])]
    def chimney(s, x, z, y, h, w=.7, layer=10, tint=W, d=None, pots=2, kind='box'):
        d = d or w; s.box((x, y + h / 2, z), (w, h, d), layer, tint, 'xXzZY')
        if s.lod: return
        s.box((x, y + h - .12, z), (w + .16, .14, d + .16), layer, tint); s.box((x, y + h + .04, z), (w + .06, .1, d + .06), layer, mul(tint, .8), 'xXYzZ')
        if kind == 'funnel': s.lathe([(w * .45, 0), (w * .5, .1), (w * .85, .8), (w * .8, .9)], 8, layer, tint, (x, y + h + .08, z))
        elif kind == 'cap': [s.box((x + a * w * .35, y + h + .25, z + b * d * .35), (.12, .35, .12), layer, tint, 'xXzZ') for a in (-1, 1) for b in (-1, 1)]; s.box((x, y + h + .47, z), (w + .2, .1, d + .2), 0, W)
        else: [s.cyl((x, y + h + .08, z + (i - (pots - 1) / 2) * .34), .13, .1, .38, 6, 10, T(10, '#a5603f')) for i in range(pots)]
    # --- solids
    def dome(s, x, y, z, r, layer=26, tint=W, n=14, h=1.0, ribs=0, point=0, fin=True, drum=0, dw=None):
        n = 8 if s.lod else n
        if drum: s.lathe([(r * 1.02, 0), (r * 1.02, drum)], n, *(dw or (3, W)), at=(x, y, z)); s.lathe([(r * 1.1, 0), (r * 1.1, .15), (r * .99, .22)], n, *(dw or (3, W)), at=(x, y + drum - .1, z)); y += drum
        k = 3 if s.lod else 6; pr = [(r * math.cos(a), r * h * math.sin(a) + point * r * max(0, (i / k) ** 4)) for i, a in ((i, math.pi / 2 * i / k) for i in range(k + 1))]; s.lathe(pr, n, layer, tint, (x, y, z))
        if ribs and not s.lod: [s.tube([(x + math.cos(t) * a * 1.005, y + b, z + math.sin(t) * a * 1.005) for a, b in pr], .035 * r ** .5, 3, layer, mul(tint, 1.25)) for t in (2 * math.pi * i / ribs for i in range(ribs))]
        if fin and not s.lod: t = y + pr[-1][1]; s.cyl((x, t - .05, z), .05, .03, r * .35 + .5, 5, 27); s.lathe([(0, -.13), (.13, 0), (0, .13)], 6, 27, W, (x, t + r * .18 + .2, z))
        return y + pr[-1][1]
    def spire(s, x, y, z, w, h, layer=1, tint=W, n=4, flare=.12, fin=True):
        rot = math.pi / 4 if n == 4 else math.pi / n; R = w / 2 / math.cos(math.pi / n); ring = lambda r, yy: [(x + r * math.cos(rot + 2 * math.pi * i / n), yy, z + r * math.sin(rot + 2 * math.pi * i / n)) for i in range(n)]
        s.loft([ring(R * 1.08, y - .1), ring(R * (1 - flare * 1.4), y + h * flare), ring(.03, y + h)], layer, tint, smooth=False)
        if not s.lod: s.poly(ring(R * 1.08, y - .1), 13, W, (0, -1, 0), .4)
        if fin and not s.lod: s.cyl((x, y + h - .1, z), .05, .03, 1.5, 5, 26); s.lathe([(0, -.2), (.2, 0), (0, .2)], 6, 27, W, (x, y + h + .3, z)); s.box((x + .35, y + h + 1.1, z), (.7, .3, .03), 27, W)
    def crenel(s, L, y, z, layer, tint, w=.8, g=.5, h=.8, t=.45, kind='sq'):
        n = max(2, round((L + g) / (w + g))); f = (L + g) / n; w2 = f - g
        if s.lod: n = max(1, n // 2); f = L / n; w2 = f * .6
        for i in range(n):
            x = -L / 2 + w2 / 2 + f * i if not s.lod else -L / 2 + f * (i + .5)
            if kind == 'step' and not s.lod: s.box((x, y + h * .28, z), (w2, h * .56, t), layer, tint, 'xXzZY'); s.box((x, y + h * .72, z), (w2 * .5, h * .56, t), layer, tint, 'xXzZY')
            elif kind == 'point' and not s.lod: s.poly([(x - w2 / 2, y, z + t / 2), (x + w2 / 2, y, z + t / 2), (x + w2 / 2, y + h * .6, z + t / 2), (x, y + h, z + t / 2), (x - w2 / 2, y + h * .6, z + t / 2)], layer, tint, (0, 0, 1)); s.poly([(x - w2 / 2, y, z - t / 2), (x + w2 / 2, y, z - t / 2), (x + w2 / 2, y + h * .6, z - t / 2), (x, y + h, z - t / 2), (x - w2 / 2, y + h * .6, z - t / 2)], layer, tint, (0, 0, -1)); [(s.poly([(x + q * w2 / 2, y, z + t / 2), (x + q * w2 / 2, y, z - t / 2), (x + q * w2 / 2, y + h * .6, z - t / 2), (x + q * w2 / 2, y + h * .6, z + t / 2)], layer, tint, (q, 0, 0)), s.poly([(x + q * w2 / 2, y + h * .6, z + t / 2), (x + q * w2 / 2, y + h * .6, z - t / 2), (x, y + h, z - t / 2), (x, y + h, z + t / 2)], layer, tint, (q, 1, 0))) for q in (-1, 1)]
            else: s.box((x, y + h / 2, z), (w2, h, t), layer, tint, 'xXzZY')
    def vault(s, w, L, y, h, layer, tint, n=8, cx=0, cz=0, ends=True, t=.0):
        """Half round roof, axis z."""
        n = 4 if s.lod else n; P = [(cx - w / 2 * math.cos(math.pi * i / n), y + h * math.sin(math.pi * i / n)) for i in range(n + 1)]; s.loft([[(a, b, cz + q * L / 2) for a, b in P] for q in (-1, 1)], layer, tint, closed=False)
        if ends: [s.poly([(a, b, cz + q * L / 2) for a, b in P], layer, tint, (0, 0, q)) for q in (-1, 1)]
    def column(s, x, z, y, h, r=.18, lt=None, n=8):
        lt = lt or s.stone
        if s.lod: s.box((x, y + h / 2, z), (r * 1.7, h, r * 1.7), *lt, 'xXzZ'); return
        s.box((x, y + .12, z), (r * 2.8, .24, r * 2.8), *lt, 'xXYzZ'); s.lathe([(r * 1.1, .24), (r, .4), (r * .88, h - .35), (r * 1.3, h - .18)], n, *lt, at=(x, y, z)); s.box((x, y + h - .09, z), (r * 3, .18, r * 3), *lt, 'xXyzZ')
    # --- street things (none in the far model)
    def lamp(s, x, y, z, big=1.0):
        s.lights.append(s.wp(x, y - .1, z + .5 * big))
        if s.lod: return
        s.box((x, y + .28 * big, z + .25 * big), (.04, .04, .5 * big), 26); s.box((x, y + .1 * big, z + .03), (.05, .4 * big, .04), 26); c = (x, y, z + .45 * big); s.box((c[0], c[1], c[2]), (.17 * big, .26 * big, .17 * big), 24, LAMP, 'xXzZ'); s.spire(c[0], c[1] + .16 * big, c[2], .24 * big, .14 * big, 26, W, 4, .2, False); s.box((c[0], c[1] - .15 * big, c[2]), (.21 * big, .04, .21 * big), 26)
    def hang(s, x, y, z, col, sign='mug', w=.9, h=.75):
        """Sign on an iron arm, seen from both sides along the street."""
        s.sign = s.wp(x, y, z + .7)
        if s.lod: s.box((x, y, z + .7), (.05, h, w), 12, col, 'xX'); return
        s.box((x, y + h / 2 + .16, z + .6), (.05, .05, 1.3), 26); s.beam((x, y + h / 2 + .65, z), (x, y + h / 2 + .18, z + .9), .03, .03, 26); [s.box((x, y + h / 2 + .08, z + .7 + q * w * .35), (.02, .16, .02), 26, W, 'xXzZ') for q in (-1, 1)]; s.box((x, y, z + .7), (.07, h, w), 12, col); s.box((x, y, z + .7), (.05, h + .08, w + .08), 27)
        g = T(27, '#e0b04a')
        for q in (-1, 1):
            with s.at(move(x + q * .04, y, z + .7) @ rotY(90 * q)):
                if sign == 'mug': s.box((-.04, -.03, .015), (.26, .32, .03), 27, g, 'xXyYZ'); s.box((.14, -.02, .015), (.1, .18, .02), 27, g, 'xXyYZ'); s.box((-.04, .15, .02), (.32, .09, .04), 3, W, 'xXyYZ')
                elif sign == 'anchor': s.strip((0, -.24), (0, .24), .05, .02, 27, g); s.strip((-.12, .14), (.12, .14), .05, .02, 27, g); s.strip((-.2, -.08), (0, -.24), .05, .02, 27, g); s.strip((.2, -.08), (0, -.24), .05, .02, 27, g)
                elif sign == 'fish': s.poly([(-.25, 0, .02), (-.05, -.13, .02), (.18, 0, .02), (-.05, .13, .02)], 27, g, (0, 0, 1)); s.poly([(.14, 0, .02), (.3, -.12, .02), (.3, .12, .02)], 27, g, (0, 0, 1))
                else: s.strip((-.2, .1), (.2, .1), .04, .02, 27, g); s.strip((0, -.2), (0, .22), .04, .02, 27, g); s.poly([(-.3, -.06, .02), (-.1, -.06, .02), (-.2, .1, .02)], 27, g, (0, 0, 1)); s.poly([(.1, -.06, .02), (.3, -.06, .02), (.2, .1, .02)], 27, g, (0, 0, 1))
    def plant(s, x, y, z, r, h, col='#4f7a33', n=5):
        if s.lod: return
        t = T(17, col); s.lathe([(r * .5, 0), (r, h * .45), (r * .6, h * .85), (0, h)], n, 17, t, (x, y, z), smooth=False)
    def flowers(s, x, y, z, w, col=None):
        if s.lod: return
        c = col or s.pick(('#c2342b', '#d8662b', '#c9416f', '#e7d7d2', '#8a4aa0'), 'fc', x, y); s.box((x, y + .1, z), (w, .2, .22), 12, T(12, '#8a5a3a'))
        for i in range(int(w / .2)): u = x - w / 2 + .1 + i * .2; q = s.rnd('fh', x, y, i); s.plant(u, y + .17, z + .03 * (i % 2), .12, .16 + .12 * q); s.plant(u + .04, y + .25 + .08 * q, z + .07, .06, .11, c, 4)
    def pot(s, x, y, z, k=1.0, col=None):
        if s.lod: return
        s.lathe([(.14 * k, 0), (.21 * k, .3 * k), (.23 * k, .34 * k)], 7, 10, T(10, '#b5673f'), (x, y, z)); s.plant(x, y + .3 * k, z, .25 * k, .55 * k); s.plant(x + .06, y + .62 * k, z + .05, .1 * k, .14 * k, col or s.pick(('#c2342b', '#e0803a', '#d0508a', '#efe6e0'), 'pc', x, z), 4)
    def vine(s, x, y0, y1, w, z=.06, col='#4f6f2f', fl=None):
        if s.lod: s.poly([(x - w * .3, y0, z), (x + w * .3, y0, z), (x + w * .5, y1, z), (x - w * .5, y1, z)], 17, T(17, col), (0, 0, 1), .8); return
        for i in range(int((y1 - y0) * w * 11)): a, b, c = s.rnd('va', i, x), s.rnd('vb', i, x), s.rnd('vc', i, x); r = .08 + .15 * c; cx = x + (a - .5) * w * (.35 + .65 * b); cy = y0 + (y1 - y0) * b; s.poly([(cx - r, cy, z), (cx, cy - r * .8, z + .1 * c), (cx + r, cy + .05, z), (cx + .1 * a, cy + r, z + .12)], 17, T(17, fl if fl and c > .55 else col), (0, 0, 1), .75 + .25 * a)
    def cloth(s, a, b, h, tint, layer=22):
        for o in (1, -1): s.poly([a, b, (b[0], b[1] - h, b[2] + .04), (a[0], a[1] - h, a[2] + .04)], layer, tint, (0, 0, o))
    def laundry(s, x0, x1, y, z):
        if s.lod: return
        s.tube([(x0, y, z), ((x0 + x1) / 2, y - .1, z), (x1, y, z)], .012, 3); x = x0 + .15; i = 0
        while x < x1 - .4: w = .35 + .45 * s.rnd('lw', x0, i); w = min(w, x1 - x - .1); s.cloth((x, y - .06, z), (x + w, y - .06, z), .4 + .55 * s.rnd('lh', x0, i), T(22, s.pick(('#e8e2d4', '#e9e4da', '#c9b79a', '#a8493c', '#6f86a3', '#d9c27a'), 'lc', x0, i))); x += w + .12; i += 1
    def awning(s, x, y, z, w, d, c1, c2='#e6dcc4', drop=.6, poles=True):
        n = max(3, int(w / .5)) if not s.lod else 1; f = w / n
        for i in range(n):
            t = T(22, c1 if i % 2 == 0 else c2); a, b = x - w / 2 + f * i, x - w / 2 + f * (i + 1)
            for o in ((0, 1, .3), (0, -1, -.3)): s.poly([(a, y, z), (b, y, z), (b, y - drop, z + d), (a, y - drop, z + d)], 22, t, o)
            if not s.lod: [s.poly([(a, y - drop, z + d), (b, y - drop, z + d), ((a + b) / 2, y - drop - .25, z + d)], 22, t, (0, 0, o)) for o in (1, -1)]
        if poles and not s.lod: [s.box((x + q * (w / 2 - .05), (y - drop) / 2, z + d - .05), (.07, y - drop, .07), 12, W, 'xXzZ') for q in (-1, 1)]
    def bench(s, x, z, w=1.5, turn=0):
        if s.lod: return
        with s.at(move(x, 0, z) @ rotY(turn)): s.box((0, .45, 0), (w, .06, .36), 12, T(12, '#7a5a3c')); [s.box((q * w * .4, .21, 0), (.07, .42, .32), 12, T(12, '#5f452f'), 'xXzZ') for q in (-1, 1)]
    def barrel(s, x, z, y=0, k=1.0, tint=None):
        if s.lod: return
        t = tint or T(12, '#7b5636'); s.lathe([(.26 * k, 0), (.34 * k, .42 * k), (.26 * k, .85 * k), (.22 * k, .85 * k), (0.05, .82 * k)], 8, 12, t, (x, y, z)); s.lathe([(.32 * k, .2 * k), (.33 * k, .26 * k)], 8, 26, W, (x, y, z)); s.lathe([(.33 * k, .58 * k), (.32 * k, .64 * k)], 8, 26, W, (x, y, z))
    def crate(s, x, z, y=0, w=.7, turn=0, tint=None):
        if s.lod: return
        with s.at(move(x, y, z) @ rotY(turn)): s.box((0, w * .4, 0), (w, w * .8, w * .8), 13, tint or T(13, '#8d6a46'), 'xXzZY'); [s.box((0, h, 0), (w + .04, .07, w * .8 + .04), 12, T(12, '#6a4c32'), 'xXzZY') for h in (.05, w * .77)]
    def sack(s, x, z, y=0, k=1.0):
        if not s.lod: s.lathe([(.2 * k, 0), (.3 * k, .15 * k), (.27 * k, .42 * k), (.1 * k, .6 * k), (.14 * k, .7 * k)], 6, 22, T(22, '#b59d72'), (x, y, z))
    def logs(s, x, z, w=1.6, h=1.0, turn=0):
        """Stacked firewood; the round ends look to +z."""
        if s.lod: return
        with s.at(move(x, 0, z) @ rotY(turn)):
            n = int(w / .22); m = int(h / .19); s.box((0, h * .47, -.02), (w - .1, h * .9, .5), 23, W, 'xXYZ', .5)
            for j in range(m):
                for i in range(n - j % 2): q = s.rnd('lg', i, j, x); s.poly([(-w / 2 + .11 + (j % 2) * .11 + i * .22 + .1 * math.cos(a), .1 + j * .19 + .1 * math.sin(a), .25 + .06 * q) for a in (math.pi / 3 * k for k in range(6))], 13, T(13, '#b58d5c' if q > .4 else '#98704a'), (0, 0, 1), .75 + .25 * q)
    def well(s, x, z):
        if s.lod: return
        s.lathe([(.75, 0), (.75, .8), (.55, .8), (.55, .1)], 10, 8, W, (x, 0, z), smooth=False); [s.box((x + q * .65, 1.3, z), (.12, 1.6, .12), 12) for q in (-1, 1)]; s.beam((x - .7, 1.95, z), (x + .7, 1.95, z), .1, .1, 12)
