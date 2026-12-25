"""Shared shapes for the harbour models (built on meshkit). Q.l = 1 while the simple version (lod1) is built."""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)) + '/../lib'); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from meshkit import *
from mathutils import noise
AVG = {0: (.304, .081, .021), 1: (.168, .161, .141), 2: (.088, .078, .065), 3: (.489, .482, .444), 4: (.055, .049, .035), 5: (.414, .373, .357), 6: (.276, .224, .142), 7: (.187, .146, .097), 8: (.27, .221, .141), 9: (.462, .383, .29), 10: (.149, .09, .073), 11: (.118, .07, .039), 12: (.153, .131, .104), 13: (.122, .089, .06), 14: (.059, .056, .048), 15: (.227, .172, .106), 16: (.171, .121, .021), 17: (.317, .233, .1), 18: (.424, .301, .197), 19: (.233, .144, .08), 20: (.386, .385, .396), 21: (.289, .247, .111), 22: (.29, .415, .621), 23: (.119, .096, .054), 25: (.214, .214, .214), 26: (.033, .033, .036), 27: (.477, .233, .04), 28: (.264, .171, .073), 29: (.107, .04, .015), 30: (.57, .274, .155)}
class Q: l = 0
REG = {}
def piece(*ids):
    def d(f):
        for i in ids: REG[i] = f
        return f
    return d
def _lathe(s, prof, n=12, layer=3, tint=W, at=(0, 0, 0), smooth=True, mask=1.0):
    """Turned shape whose outline runs bottom -> outside -> top -> inside, so rims and bowls face the right way."""
    b = V(at); cs = [(math.cos(2 * math.pi * i / n), math.sin(2 * math.pi * i / n)) for i in range(n + 1)]; v = 0; big = max(r for r, y in prof)
    P = lambda r, y, i: b + Vec((max(r, 1e-3) * cs[i][0], y, max(r, 1e-3) * cs[i][1]))
    for (r0, y0), (r1, y1) in zip(prof, prof[1:]):
        L = math.hypot(r1 - r0, y1 - y0)
        if L < 1e-5: continue
        for i in range(n):
            a = 2 * math.pi * (i + .5) / n; o = Vec((math.cos(a) * (y1 - y0), -(r1 - r0), math.sin(a) * (y1 - y0))); u0, u1 = 2 * math.pi * big * i / n, 2 * math.pi * big * (i + 1) / n
            if r0 < .004: q = (P(r0, y0, i), P(r1, y1, i + 1), P(r1, y1, i)); uv = [(u0, v), (u1, v + L), (u0, v + L)]
            elif r1 < .004: q = (P(r0, y0, i), P(r0, y0, i + 1), P(r1, y1, i)); uv = [(u0, v), (u1, v), (u0, v + L)]
            else: q = (P(r0, y0, i), P(r0, y0, i + 1), P(r1, y1, i + 1), P(r1, y1, i)); uv = [(u0, v), (u1, v), (u1, v + L), (u0, v + L)]
            s.poly(q, layer, tint, o, mask, uv, smooth)
        v += L
    for (r, y), o in ((prof[0], -1), (prof[-1], 1)):
        if r > .03: s.poly([P(r, y, i) for i in range(n)], layer, tint, (0, o, 0), mask)
MK.lathe = _lathe
def hi(): return Q.l == 0
def sg(n): return n if Q.l == 0 else max(4, n // 2)
def C(lay, r, g=None, b=None):
    """Tint that makes a layer look like this colour on average (sRGB 0..1 or '#rrggbb')."""
    if isinstance(r, str): r, g, b = [int(r[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    return tuple(min(1.0, (c ** 2.2) / (2 * a)) for c, a in zip((r, g, b), AVG[lay]))
def jt(c=W, a=.12):
    k = 1 + random.uniform(-a, a); return tuple(min(1, x * k * (1 + random.uniform(-a, a) * .25)) for x in c)
def ru(a, b): return random.uniform(a, b)
DARK = (.05, .045, .04); LEAD = C(1, '#7d8a90'); COPPER = C(1, '#5f8f7c'); SLATE = C(1, '#4a4f57'); WOOD = C(12, '#7a5a3c'); TAR = C(12, '#33291f'); GREYW = C(14, '#847c70'); RED = '#a33a2a'; ROPE = C(28, '#a08a62')
def two(m, pts, lay=22, tint=W, out=(0, 1, 0), smooth=False, mask=1, uv=None):
    """Cloth: visible from both sides."""
    if len(pts) == 4 and uv is None:
        two(m, pts[:3], lay, tint, out, smooth, mask, ()); two(m, (pts[0], pts[2], pts[3]), lay, tint, out, smooth, mask, ()); return
    uv = uv or None
    o = V(out).normalized() * .004; m.poly([V(p) + o for p in pts], lay, tint, out, mask, uv, smooth); m.poly([V(p) - o for p in pts], lay, tint, -V(out), mask if hasattr(mask, '__len__') else mask * .8, uv, smooth)
def patch(m, f, nu, nv, lay=22, tint=W, out=(0, 1, 0), smooth=True, tint_fn=None, uvs=1):
    """Two-sided curved cloth. f(u,v) -> point, u v 0..1"""
    G = [[V(f(i / nu, k / nv)) for i in range(nu + 1)] for k in range(nv + 1)]
    for k in range(nv):
        for i in range(nu): two(m, (G[k][i], G[k][i + 1], G[k + 1][i + 1], G[k + 1][i]), lay, tint_fn(i, k) if tint_fn else tint, out, smooth)
def weather(m, fn):
    """Multiply the tint of each corner by fn(point) -> (r,g,b)."""
    for k, f in enumerate(m.f):
        c = m.col[k]; r = []
        for i, v in enumerate(f): t = fn(m.v[v]); q = c[i]; r.append((min(1, q[0] * t[0]), min(1, q[1] * t[1]), min(1, q[2] * t[2]), q[3]))
        m.col[k] = r
def sea_stain(m, sea=-2.4):
    def f(p):
        y = p.y - sea; n = noise.noise(Vec((p.x * .5, p.y * .7, p.z * .5))) * .4
        if y > 1.6 + n: return (1, 1, 1)
        if y > .5: k = (1.6 + n - y) / 1.1; k = max(0, min(1, k)); return (1 - .4 * k, 1 - .36 * k, 1 - .42 * k)
        return (.42, .52, .32) if y > -.9 else (.3, .4, .3)
    weather(m, f)
# ---------------------------------------------------------------- buildings
def H(u, v, w, h, k='w', f=0): return (u, v, w, h, k, f)
def rows(L, n, v, w, h, k='w', f=0, pad=0): return [(pad + (L - 2 * pad) * (i + .5) / n, v, w, h, k, f) for i in range(n)]
BACK = {'w': (24, W, .9), 'W': (24, W, .9), 'd': (25, DARK, .3), 'D': (25, DARK, .3), 'g': (12, (.3, .24, .19), .6), 'G': (12, (.3, .24, .19), .6), 'P': (24, W, .9), 'S': (9, W, .4)}
def face(m, a, b, h, lay, tint=W, holes=(), y=0, depth=.3, low=1.0, ft=W, fl=9):
    """Wall like MK.wall (outside on the right hand from a to b, points (x,z)) with cheap openings (u,v,w,h,kind,frame): w glass, W arched glass, P pointed glass, d dark, D dark arch, g door, G arched door, S arched niche."""
    A, B = Vec((a[0], y, a[1])), Vec((b[0], y, b[1])); d = B - A; L = d.length; d.normalize(); up = Vec((0, 1, 0)); o = Vec((d.z, 0, -d.x)); P = lambda u, v, q=0.0: A + d * u + up * v + o * q
    if not hi(): holes = [k for k in holes if k[2] * k[3] > 1.2]; depth *= .7
    holes = [k for k in holes if k[0] - k[2] / 2 > 0 and k[0] + k[2] / 2 < L and k[1] + k[3] <= h + 1e-4]
    us = sorted({0.0, round(L, 4), *[round(k[0] + s * k[2] / 2, 4) for k in holes for s in (-1, 1)]}); mk = lambda v: 1 if low >= 1 else min(1, low + v / 2.2 * (1 - low))
    for i in range(len(us) - 1):
        u0, u1 = us[i], us[i + 1]; cu = (u0 + u1) / 2
        if u1 - u0 < 1e-3: continue
        cuts = sorted([(k[1], k[1] + k[3]) for k in holes if abs(cu - k[0]) < k[2] / 2]); v = 0.0; seg = []
        for q0, q1 in cuts + [(h, h)]:
            if q0 - v > 1e-3: seg.append((v, q0))
            v = max(v, q1)
        for v0, v1 in seg:
            parts = [(v0, v1)] if low >= 1 or v0 > 2 or v1 < 2.4 else [(v0, 2.2), (2.2, v1)]
            for q0, q1 in parts: m.quad(P(u0, q0), P(u1, q0), P(u1, q1), P(u0, q1), lay, tint, o, (mk(q0), mk(q0), mk(q1), mk(q1)), [(u0, q0 + y), (u1, q0 + y), (u1, q1 + y), (u0, q1 + y)])
    for u, v, w, hh, k, f in holes:
        r = w / 2; u0, u1 = u - r, u + r; arch = k in 'WDGPS'; n = 6 if hi() and w > .8 else 4
        if k == 'P': top = v + hh - r * 1.5; arc = [(u0 + r * i / (n // 2) if i <= n // 2 else u + r * (i - n // 2) / (n // 2), top + 1.5 * r * math.sin(math.pi / 2 * min(i, n - i) / (n // 2)) ** .8) for i in range(n + 1)]
        elif arch: top = v + hh - r; arc = [(u - r * math.cos(math.pi * i / n), top + r * math.sin(math.pi * i / n)) for i in range(n + 1)]
        else: arc = [(u0, v + hh), (u1, v + hh)]
        path = [(u0, v)] + arc + [(u1, v)]
        if arch:
            for i in range(n): c = u0 if i < n / 2 else u1; m.poly((P(*arc[i]), P(*arc[i + 1]), P(c, v + hh)), lay, tint, o)
            m.poly((P(u0, v + hh), P(arc[n // 2][0], arc[n // 2][1]), P(u1, v + hh)), lay, tint, o)
        cen = P(u, v + hh / 2, -depth / 2)
        for p0, p1 in zip(path, path[1:]):
            q = (P(*p0), P(*p1), P(*p1, -depth), P(*p0, -depth)); m.poly(q, lay, tint, cen - sum(q, Vec((0, 0, 0))) / 4, .55)
        m.poly((P(u0, v), P(u1, v), P(u1, v, -depth), P(u0, v, -depth)), lay, tint, up, .7); bl, bt, bm = BACK[k]; m.poly([P(*p, -depth) for p in path], bl, bt, o, bm)
        if f and hi():
            cx, cy = u, v + hh / 2; e = []
            for i, p in enumerate(path):
                a0 = path[max(0, i - 1)]; a1 = path[min(len(path) - 1, i + 1)]; tx, ty = a1[0] - a0[0], a1[1] - a0[1]; l = math.hypot(tx, ty) or 1; nx, ny = -ty / l, tx / l; s = f * (1.35 if not arch and i in (1, 2) else 1)
                if (p[0] - cx) * nx + (p[1] - cy) * ny < 0: nx, ny = -nx, -ny
                if i in (0, len(path) - 1): nx, ny = (1 if p[0] > cx else -1), 0
                e.append((p[0] + nx * s, p[1] + ny * s))
            for i in range(len(path) - 1): m.poly((P(*path[i], .04), P(*path[i + 1], .04), P(*e[i + 1], .04), P(*e[i], .04)), fl, ft, o); m.poly((P(*e[i], .04), P(*e[i + 1], .04), P(*e[i + 1]), P(*e[i])), fl, ft, P(*e[i]) - P(cx, cy), .8)
            if k in 'wdW': m.box(P(u, v - .07, .06), V(abs(d.x) * (w + 2.4 * f) + abs(o.x) * .2, .14, abs(d.z) * (w + 2.4 * f) + abs(o.z) * .2), fl, ft)
def bld(m, x0, z0, x1, z1, y, h, lay, tint=W, F=(), B=(), L=(), R=(), depth=.3, low=1.0, top=None, ft=W, fl=9):
    for a, b, k in (((x1, z1), (x0, z1), F), ((x0, z0), (x1, z0), B), ((x0, z1), (x0, z0), L), ((x1, z0), (x1, z1), R)): face(m, a, b, h, lay, tint, k, y, depth, low, ft, fl)
    if top is not None: m.box(((x0 + x1) / 2, y + h - .05, (z0 + z1) / 2), (x1 - x0, .1, z1 - z0), top[0], top[1], 'Y')
def band(m, x0, z0, x1, z1, y, h=.35, o=.25, lay=9, tint=W): m.box(((x0 + x1) / 2, y + h / 2, (z0 + z1) / 2), (x1 - x0 + 2 * o, h, z1 - z0 + 2 * o), lay, tint)
def crenels(m, x0, z0, x1, z1, y, lay=8, tint=W, w=1.0, g=.8, h=.9, base=.9, t=.5, o=0, sides='FBLR', peak=0):
    """Parapet with merlons around a rectangle, standing on y. o = overhang."""
    x0 -= o; z0 -= o; x1 += o; z1 += o; hb = base if hi() else base + h * .6
    for s, a, b, ax in (('F', x0, x1, z1 - t / 2), ('B', x0, x1, z0 + t / 2), ('L', z0, z1, x0 + t / 2), ('R', z0, z1, x1 - t / 2)):
        if s not in sides: continue
        L = b - a; X = s in 'FB'; c = lambda u, yy: (u, yy, ax) if X else (ax, yy, u); z = lambda l, hh: (l, hh, t) if X else (t, hh, l)
        m.box(c((a + b) / 2, y + hb / 2), z(L, hb), lay, tint)
        if not hi(): continue
        n = max(2, round((L + g) / (w + g))); p = (L - w) / (n - 1)
        for i in range(n):
            u = a + w / 2 + i * p; m.box(c(u, y + base + h / 2), z(w, h), lay, tint, 'xXzZY')
            if peak:
                q = [c(u - w / 2, 0), c(u + w / 2, 0)]; yy = y + base + h; A0, B0 = V(q[0]), V(q[1]); f = V(z(0, 0)) / 2; mid = (A0 + B0) / 2 + Vec((0, yy + peak, 0)); A0.y = B0.y = yy; m.poly((A0 + f, B0 + f, mid + f), lay, tint, f); m.poly((A0 - f, B0 - f, mid - f), lay, tint, -f); m.poly((A0 - f, A0 + f, mid + f, mid - f), lay, tint, (A0 - B0) + Vec((0, 1, 0))); m.poly((B0 - f, B0 + f, mid + f, mid - f), lay, tint, (B0 - A0) + Vec((0, 1, 0)))
def crenr(m, cx, cz, r, y, lay=8, tint=W, h=.9, base=.9, t=.5, n=16, a0=0, a1=360):
    n = sg(n); hb = base if hi() else base + h * .6; full = a1 - a0 >= 360; k = n if full else n + 1
    R = [[(cx + q * math.cos(math.radians(a0 + (a1 - a0) * i / n)), yy, cz + q * math.sin(math.radians(a0 + (a1 - a0) * i / n))) for i in range(n + 1)] for q, yy in ((r, y), (r, y + hb), (r - t, y + hb), (r - t, y))]
    for i in range(n):
        c = Vec((cx, y, cz)); mid = (V(R[0][i]) + V(R[0][i + 1])) / 2; o = mid - c; m.quad(R[0][i], R[0][i + 1], R[1][i + 1], R[1][i], lay, tint, o); m.quad(R[1][i], R[1][i + 1], R[2][i + 1], R[2][i], lay, tint, (0, 1, 0)); m.quad(R[2][i], R[2][i + 1], R[3][i + 1], R[3][i], lay, tint, -o, .8)
    if hi():
        L = math.radians(a1 - a0) * r; q = max(3, round(L / 1.9))
        for i in range(q):
            a = a0 + (a1 - a0) * (i + .5) / q
            with m.at(move(cx, y + base + h / 2, cz) @ rotY(90 - a)): m.box((0, 0, r - t / 2 - .02), (1.0, h, t), lay, tint, 'xXzZY')
def corbels(m, x0, z0, x1, z1, y, o=.6, h=.8, lay=8, tint=W, step=1.3):
    """Row of brackets that carries an overhanging parapet; the slab above them is included."""
    if hi():
        for a, b, f in ((x0, x1, lambda u: (u, z1, 0)), (x0, x1, lambda u: (u, z0, 180)), (z0, z1, lambda u: (x1, u, 90)), (z0, z1, lambda u: (x0, u, 270))):
            n = max(2, int((b - a) / step))
            for i in range(n):
                x, z, yaw = f(a + (b - a) * (i + .5) / n)
                with m.at(move(x, y, z) @ rotY(yaw)): m.poly(((-.2, 0, 0), (.2, 0, 0), (.2, h, o), (-.2, h, o)), lay, tint, (0, -1, 1), .6); [m.poly(((s, 0, 0), (s, h, 0), (s, h, o)), lay, tint, (s, 0, 0), .7) for s in (-.2, .2)]
    band(m, x0, z0, x1, z1, y + h, .3, o, lay, tint)
def rtower(m, cx, cz, r0, r1, y, h, lay=8, tint=W, n=16, floor=True, bands=()):
    n = sg(n); m.lathe([(r0, y), (r1, y + h)], n, lay, tint, (cx, 0, cz)); [m.lathe([(r0 + (r1 - r0) * (b - y) / h + .02, b), (r1 + .22, b + .08), (r1 + .22, b + .32), (r1, b + .4)], n, 9, W, (cx, 0, cz)) for b in bands]
def ngon(m, cx, cz, r, n, y, h, lay, tint=W, holes=None, depth=.3, turn=.5, **k):
    """Prism with flat walls; holes(i) -> openings of side i. Side 0 looks to +z when turn=.5."""
    P = [(cx + r * math.sin(2 * math.pi * (i + turn) / n), cz + r * math.cos(2 * math.pi * (i + turn) / n)) for i in range(n)]
    for i in range(n): face(m, P[i], P[i - 1], h, lay, tint, holes(i) if holes else (), y, depth, **k)
    return P
def spire(m, cx, cz, r, y, h, n=8, lay=1, tint=SLATE, turn=.5, tip=.06, prof=None):
    R = [[(cx + q * math.sin(2 * math.pi * (i + turn) / n), yy, cz + q * math.cos(2 * math.pi * (i + turn) / n)) for i in range(n)] for q, yy in (prof or [(r, y), (tip, y + h)])]; m.loft(R, lay, tint, smooth=False, caps=True)
def cross(m, x, y, z, h=1.6, lay=26, tint=W): m.box((x, y + h / 2, z), (.1, h, .1), lay, tint); m.box((x, y + h * .68, z), (h * .6, .1, .1), lay, tint)
def ball(m, x, y, z, r, lay=27, tint=W, n=8): m.lathe([(0, -r), (r * .7, -r * .7), (r, 0), (r * .7, r * .7), (0, r)], sg(n), lay, tint, (x, y, z))
def dome(m, cx, cz, r, y, h=None, lay=1, tint=LEAD, n=20, fin=1.6, k=6):
    h = h or r; k = k if hi() else 4; n = sg(n); m.lathe([(r * math.cos(math.pi / 2 * i / k), y + h * math.sin(math.pi / 2 * i / k)) for i in range(k + 1)], n, lay, tint, (cx, 0, cz))
    if fin and hi(): m.lathe([(.05 * fin, 0), (.16 * fin, .2 * fin), (.05 * fin, .4 * fin), (.1 * fin, .55 * fin), (.02, fin)], 6, 27, W, (cx, y + h - .05, cz))
def slot(m, x, y, z, yaw, w=.3, h=1.4, k=25, tint=DARK, fr=9, ft=W):
    """Flat dark opening with a frame, for round or tilted walls."""
    with m.at(move(x, y, z) @ rotY(yaw)):
        m.box((0, 0, 0), (w, h, .12), k, tint, 'xXYyZ', .3 if k == 25 else 1)
        if hi() and fr is not None: m.box((0, h / 2 + .1, .02), (w + .3, .2, .2), fr, ft); m.box((0, -h / 2 - .08, .02), (w + .3, .14, .2), fr, ft)
def rslots(m, cx, cz, r, y, n, w=.35, h=1.3, a0=0, **k): [slot(m, cx + r * math.sin(math.radians(a0 + 360 * i / n)), y, cz + r * math.cos(math.radians(a0 + 360 * i / n)), a0 + 360 * i / n, w, h, **k) for i in range(n)]
def flag(m, x, y, z, h=4, c=RED, c2=None, w=1.6):
    m.cyl((x, y, z), .06, .03, h, 5, 12); t = C(22, c); patch(m, lambda u, v: (x + .05 + u * w, y + h - .1 - v * w * .62 - u * .12, z + math.sin(u * 5) * .13), 4 if hi() else 2, 2, 22, t, (0, 0, 1), True, (lambda i, k: C(22, c2) if c2 and k == 1 else t))
def gabler(m, x0, z0, x1, z1, y, h, lay=0, tint=W, wl=3, wt=W, over=.4, axis='x', ends=True): m.gable(x0, z0, x1, z1, y, h, over, lay, tint, wl, wt, .16, axis, ends)
def stepgable(m, a, b, y, h, t=.6, lay=10, tint=W, n=5, cap=9, ct=W, holes=()):
    """Stepped gable standing on y between (x,z) a and b (outside right hand), thickness t inwards."""
    A, B = Vec((a[0], 0, a[1])), Vec((b[0], 0, b[1])); d = (B - A); L = d.length; d.normalize(); o = Vec((d.z, 0, -d.x)); n = n if hi() else 3; sw = L / 2 / (n + .5)
    for i in range(n + 1):
        w = L - 2 * sw * i; hh = h / n if i < n else h / n * .9; c = A + d * (L / 2) - o * (t / 2); yy = y + h * i / n; X = abs(d.x) > .5; m.box((c.x, yy + hh / 2, c.z), (w if X else t, hh, t if X else w), lay, tint, 'xXzZ' if hi() else 'xXzZY')
        if hi(): [m.box((c.x + d.x * s * (w / 2 - (sw if i < n else w / 2) / 2), yy + hh + .05, c.z + d.z * s * (w / 2 - (sw if i < n else w / 2) / 2)), ((sw if i < n else w) + .1 if X else t + .14, .12, t + .14 if X else (sw if i < n else w) + .1), cap, ct) for s in ((-1, 1) if i < n else (1,))]
def cells(m, x0, z0, x1, z1, y, lay, tint=W, s=4): m.box(((x0 + x1) / 2, y - .1, (z0 + z1) / 2), (x1 - x0, .2, z1 - z0), lay, tint, 'Y')
# ---------------------------------------------------------------- goods
def barrel(m, x=0, y=0, z=0, r=.33, h=.92, lie=None, tint=None, open=None, n=10):
    """Standing barrel (y = bottom) or lying (lie = yaw of its axis, y = ground)."""
    n = n if hi() else 6; t = tint or jt(C(12, '#8a6440'), .15); q = move(x, y, z) if lie is None else move(x, y + r, z) @ rotY(lie) @ Matrix.Rotation(math.radians(90), 4, 'X') @ move(0, -h / 2, 0)
    with m.at(q):
        P = [(r * .82, 0), (r * .96, h * .25), (r, h * .5), (r * .96, h * .75), (r * .82, h)] if hi() else [(r * .84, 0), (r, h * .5), (r * .84, h)]; R = [[(rr * math.cos(2 * math.pi * i / n), yy, rr * math.sin(2 * math.pi * i / n)) for i in range(n)] for rr, yy in P]; m.loft(R, 12, t)
        for yy, s in ((h - .012, 1), (.012, -1)): m.poly([(r * .822 * math.cos(2 * math.pi * i / n), yy, r * .822 * math.sin(2 * math.pi * i / n)) for i in range(n)], 25 if open and s > 0 else 12, open if open and s > 0 else t, (0, s, 0), .75)
        if hi():
            for yy, rr in ((.03, .85), (h * .27, .985), (h * .67, .985), (h - .1, .87)): m.loft([[((r * rr + .012) * math.cos(2 * math.pi * i / n), yy + a, (r * rr + .012) * math.sin(2 * math.pi * i / n)) for i in range(n)] for a in (0, .06)], 26, C(26, '#4a4540'))
def crate(m, x=0, y=0, z=0, w=.9, h=.7, d=.7, yaw=0, tint=None):
    t = tint or jt(C(13, '#9a7a52'), .18)
    with m.at(move(x, y, z) @ rotY(yaw)):
        m.box((0, h / 2, 0), (w, h, d), 13, t, 'xXYzZ')
        if hi():
            k = .07; f = jt(C(12, '#86653f'), .1)
            for a, b in ((-1, -1), (-1, 1), (1, -1), (1, 1)): m.box((a * (w / 2 - k / 2 + .015), h / 2, b * (d / 2 - k / 2 + .015)), (k, h, k), 12, f, 'xXzZY')
            for yy in (k / 2, h - k / 2): [m.box((0, yy, s * (d / 2 + .008)), (w - .1, k, .025), 12, f, 'YyZz') for s in (-1, 1)]; [m.box((s * (w / 2 + .008), yy, 0), (.025, k, d - .1), 12, f, 'YyXx') for s in (-1, 1)]
def sack(m, x=0, y=0, z=0, yaw=0, w=.75, h=.28, d=.46, tint=None, stand=False):
    t = tint or jt(C(22, '#b39a6e'), .15); n = 8 if hi() else 6
    if stand:
        m.lathe([(.2, 0), (.27, .12), (.26, .38), (.17, .56), (.07, .62), (.12, .72)], n, 22, t, (x, y, z)); return
    with m.at(move(x, y, z) @ rotY(yaw)):
        S = [(-.5, .25), (-.44, .75), (-.18, 1.0), (.18, .98), (.44, .78), (.5, .22)] if hi() else [(-.5, .35), (-.2, 1), (.2, 1), (.5, .35)]
        m.loft([[(u * w, h * .48 + math.sin(2 * math.pi * i / n) * h * .5 * q, math.cos(2 * math.pi * i / n) * d * .5 * (q ** .6)) for i in range(n)] for u, q in S], 22, t, caps=True)
def bale(m, x=0, y=0, z=0, w=1.0, h=.65, d=.65, yaw=0, tint=None, lay=22):
    t = tint or jt(C(22, '#b8a882'), .15)
    with m.at(move(x, y, z) @ rotY(yaw)):
        k = .1; m.loft([[(s * (w / 2 - e), h / 2 + a * (h / 2 - e), b * (d / 2 - e)) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for s, e in ((-1, k * .8), (-.8, 0), (.8, 0), (1, k * .8))], lay, t, caps=True, smooth=True)
        if hi():
            for u in (-.3, .3): m.loft([[(u * w + q, h / 2 + a * (h / 2 + .015), b * (d / 2 + .015)) for a, b in ((-1, -1), (-1, 1), (1, 1), (1, -1))] for q in (-.02, .02)], 28, ROPE, smooth=False)
def amphora(m, x=0, y=0, z=0, h=.95, lean=0, yaw=0, tint=None):
    t = tint or jt(C(5, '#b4724a'), .12)
    with m.at(move(x, y, z) @ rotY(yaw) @ Matrix.Rotation(math.radians(lean), 4, 'X') @ scale(h, h, h)):
        m.lathe([(.04, 0), (.16, .22), (.21, .45), (.17, .66), (.07, .76), (.065, .92), (.1, .96), (.1, 1), (.07, 1)], 9 if hi() else 6, 5, t)
        if hi(): [m.tube([(s * .07, .92, 0), (s * .19, .9, 0), (s * .17, .68, 0)], .02, 4, 5, t) for s in (-1, 1)]
def jar(m, x=0, y=0, z=0, r=.25, h=.55, tint=None, lay=5): t = tint or jt(C(5, '#a8643e'), .15); m.lathe([(r * .55, 0), (r, h * .4), (r * .95, h * .65), (r * .5, h * .88), (r * .6, h), (r * .45, h), (r * .4, h * .85)], 9 if hi() else 6, lay, t, (x, y, z))
def heap(m, x, y, z, w, d, h, lay=25, tint=W, n=9): m.lathe([(1, 0), (.8, .55), (.4, .9), (0, 1)], n if hi() else 6, lay, tint, (0, 0, 0)) if False else None; q = MK(); q.lathe([(1, 0), (.82, .5), (.42, .88), (0, 1)], n if hi() else 6, lay, tint); m.add(q, move(x, y, z) @ scale(w / 2, h, d / 2))
def basket(m, x=0, y=0, z=0, r=.28, h=.32, fill=None, tint=None, lay=28):
    t = tint or jt(C(28, '#a5834f'), .15); n = 9 if hi() else 6; m.lathe([(r * .75, 0), (r, h), (r * 1.06, h + .03), (r * .92, h), (r * .9, h * .7)], n, lay, t, (x, y, z))
    if fill: bumps(m, x, y + h * .75, z, r * .86, fill) if isinstance(fill, tuple) and len(fill) == 2 else heap(m, x, y + h * .7, z, r * 1.8, r * 1.8, h * .5, 25, fill)
def bumps(m, x, y, z, r, f):
    """Round fruit on a heap: f = (tint, size)."""
    t, s = f; heap(m, x, y - s * .3, z, r * 2, r * 2, r * .55, 25, tuple(c * .6 for c in t))
    if not hi(): return
    n = max(3, int((r / s) ** 2 * .75))
    for i in range(n): a = i * 2.4; q = r * .92 * math.sqrt((i + .3) / n); yy = y + r * .5 * (1 - (q / r) ** 2) ; m.lathe([(s * .42, -s * .3), (s * .5, 0), (s * .34, s * .34), (0, s * .46)], 5, 25, jt(t, .2), (x + q * math.cos(a), yy + s * .15, z + q * math.sin(a)))
def fish(m, x, y, z, L=.45, yaw=0, tint=None, up=False, roll=90):
    t = tint or jt(C(25, '#9fb0b8'), .15)
    with m.at(move(x, y, z) @ rotY(yaw) @ (Matrix.Rotation(math.radians(90), 4, 'X') if up else Matrix.Identity(4))):
        m.loft([[(L * .16 * q * math.cos(a) * .5, L * .3 * q * math.sin(a) * (.5 if not up else 1) * .5, L * u) for a in (0, math.pi / 2, math.pi, 3 * math.pi / 2)] for u, q in ((-.5, .15), (-.25, 1), (.15, .8), (.36, .2))], 25, t, caps=True); m.poly(((0, 0, L * .34), (L * .1, 0, L * .5), (-L * .1, 0, L * .5)), 25, t, (0, 1, 0)); m.poly(((0, -.004, L * .34), (L * .1, -.004, L * .5), (-L * .1, -.004, L * .5)), 25, t, (0, -1, 0))
def coil(m, x=0, y=0, z=0, r=.4, turns=4, t=.045, tint=None):
    c = tint or jt(ROPE, .15); n = 12 if hi() else 7
    for i in range(turns if hi() else 2):
        rr = r * (1 - .05 * (i % 2)); k = 4; tt = t if hi() else t * turns / 2; yy = y + tt + i * tt * 1.75; m.loft([[(x + (rr + tt * math.cos(2 * math.pi * j / k)) * math.cos(2 * math.pi * i2 / n), yy + tt * math.sin(2 * math.pi * j / k), z + (rr + tt * math.cos(2 * math.pi * j / k)) * math.sin(2 * math.pi * i2 / n)) for j in range(k)] for i2 in range(n + 1)], 28, c)
def rock(m, x, y, z, r, sq=.7, lay=19, tint=W, sub=0, yaw=None):
    g = (1 + 5 ** .5) / 2; vs = [Vec(p).normalized() for p in ((-1, g, 0), (1, g, 0), (-1, -g, 0), (1, -g, 0), (0, -1, g), (0, 1, g), (0, -1, -g), (0, 1, -g), (g, 0, -1), (g, 0, 1), (-g, 0, -1), (-g, 0, 1))]; fs = [(0, 11, 5), (0, 5, 1), (0, 1, 7), (0, 7, 10), (0, 10, 11), (1, 5, 9), (5, 11, 4), (11, 10, 2), (10, 7, 6), (7, 1, 8), (3, 9, 4), (3, 4, 2), (3, 2, 6), (3, 6, 8), (3, 8, 9), (4, 9, 5), (2, 4, 11), (6, 2, 10), (8, 6, 7), (9, 8, 1)]
    for _ in range(sub):
        n = []; mid = {}
        def md(a, b):
            k = (min(a, b), max(a, b))
            if k not in mid: vs.append(((vs[a] + vs[b]) / 2).normalized()); mid[k] = len(vs) - 1
            return mid[k]
        for a, b, c in fs: ab, bc, ca = md(a, b), md(b, c), md(c, a); n += [(a, ab, ca), (b, bc, ab), (c, ca, bc), (ab, bc, ca)]
        fs = n
    s = ru(0, 99); sx, sz = ru(.8, 1.25), ru(.8, 1.25); a = ru(0, 6.28); ca, sa = math.cos(a), math.sin(a); P = []
    for v in vs: k = r * (1 + .55 * noise.noise(v * 1.3 + Vec((s, s, s))) + (.12 * noise.noise(v * 4 + Vec((s, 0, 0))) if sub else 0)); q = Vec((v.x * sx, v.y * sq, v.z * sz)) * k; q.y = max(q.y, -r * sq * .75); P.append(Vec((x + q.x * ca - q.z * sa, y + q.y, z + q.x * sa + q.z * ca)))
    c = Vec((x, y, z)); t = jt(tint, .15)
    for f in fs: p = [P[i] for i in f]; m.poly(p, lay, t, (p[0] + p[1] + p[2]) / 3 - c)
def rocks(m, x0, z0, x1, z1, y0, y1, n, r=(.8, 1.8), tint=W, taper=True, sub=0, lay=19):
    """Heap of stones: high in the middle of z, low at the sides."""
    if not hi(): n = max(5, n // 3); r = (r[0] * 1.6, r[1] * 1.5)
    for i in range(n): u = ru(-1, 1); x = ru(x0, x1); z = (z0 + z1) / 2 + u * (z1 - z0) / 2; top = y0 + (y1 - y0) * (1 - abs(u)) if taper else y1; k = ru(*r); rock(m, x, top - k * .45, z, k, .75, lay, tint, sub)
def chain(m, pts, s=.09, lay=26, tint=W, n=None):
    """Links along a path, alternately turned."""
    P = [V(p) for p in pts]; L = [0]
    for a, b in zip(P, P[1:]): L.append(L[-1] + (b - a).length)
    n = n or int(L[-1] / (s * 2.1)); n = max(2, n if hi() else n // 2)
    def at(q):
        for i in range(len(P) - 1):
            if q <= L[i + 1] or i == len(P) - 2: k = (q - L[i]) / max(1e-6, L[i + 1] - L[i]); return P[i].lerp(P[i + 1], k)
    for i in range(n):
        a, b = at(L[-1] * i / n), at(L[-1] * (i + 1) / n); d = (b - a); l = d.length; d.normalize(); r = d.orthogonal() if abs(d.y) > .9 else Vec((0, 1, 0)).cross(d); r.normalize(); u = d.cross(r); w = r if i % 2 else u; k = u if i % 2 else r; c = (a + b) / 2; e = l * .68; t = s * .3
        out = [c + d * q * e + w * p * s * .62 for q, p in ((-1, 0), (-.6, 1), (.6, 1), (1, 0), (.6, -1), (-.6, -1))]; m.tube(out + [out[0]], t, 3 if hi() else 3, lay, tint)
def wheel(m, x, y, z, r=.55, w=.1, spokes=8, tint=None, axis='x'):
    t = tint or C(12, '#6d5136'); n = 14 if hi() else 8; Rm = [[(x + s * w / 2, y + q * math.cos(2 * math.pi * i / n), z + q * math.sin(2 * math.pi * i / n)) for i in range(n)] for s, q in ((-1, r - .09), (-1, r), (1, r), (1, r - .09), (-1, r - .09))]
    for k in range(4):
        for i in range(n): j = (i + 1) % n; q = (Rm[k][i], Rm[k][j], Rm[k + 1][j], Rm[k + 1][i]); c = Vec((x, y, z)); mid = sum((V(p) for p in q), Vec((0, 0, 0))) / 4; o = [(-1, 0, 0), mid - c, (1, 0, 0), c - mid][k]; m.poly(q, 26 if k == 1 else 12, W if k == 1 else t, o, 1, None, k in (1, 3))
    m.cyl((x - w * .9, y, z), .09, .09, w * 1.8, 8 if hi() else 6, 12, t, True, (1, 0, 0))
    for i in range(spokes if hi() else 4): a = 2 * math.pi * i / (spokes if hi() else 4); m.beam((x, y + .06 * math.cos(a), z + .06 * math.sin(a)), (x, y + (r - .05) * math.cos(a), z + (r - .05) * math.sin(a)), .045, .06, 12, t, (1, 0, 0))
def post(m, x, z, y0, y1, r=.12, lay=23, tint=W, n=7): m.cyl((x, y0, z), r, r * .92, y1 - y0, n if hi() else 5, lay, tint)
def planks(m, x0, z0, x1, z1, y, t=.06, along='x', w=.25, lay=13, tint=None, gap=.02, rag=0):
    """Deck of single boards (top at y)."""
    tt = tint or C(13, '#8b7355'); L = (z1 - z0) if along == 'x' else (x1 - x0); n = max(1, round(L / w)) if hi() else max(1, round(L / w / 3)); p = L / n
    for i in range(n):
        c = (z0 if along == 'x' else x0) + p * (i + .5); a, b = (x0, x1) if along == 'x' else (z0, z1); a -= ru(0, rag); b += ru(0, rag); yy = y - (ru(0, .012) if hi() else 0); g = p - gap; f = jt(tt, .16); s = i * .37
        A = [(a, yy, c - g / 2), (b, yy, c - g / 2), (b, yy, c + g / 2), (a, yy, c + g / 2)] if along == 'x' else [(c - g / 2, yy, a), (c - g / 2, yy, b), (c + g / 2, yy, b), (c + g / 2, yy, a)]; m.poly(A, lay, f, (0, 1, 0), 1, [(s, a), (s, b), (s + g, b), (s + g, a)])
        if hi() or i in (0, n - 1): m.box(((a + b) / 2, yy - t / 2, c) if along == 'x' else (c, yy - t / 2, (a + b) / 2), (b - a, t, g) if along == 'x' else (g, t, b - a), lay, f, 'xXzZ', .7)
    m.poly([(x0, y - t, z0), (x1, y - t, z0), (x1, y - t, z1), (x0, y - t, z1)], lay, tt, (0, -1, 0), .3)
def lantern(m, x, y, z, s=1.0):
    """Iron and glass lantern hanging from y."""
    with m.at(move(x, y, z) @ scale(s, s, s)):
        m.box((0, -.3, 0), (.2, .3, .2), 24, W, 'xXzZ'); m.box((0, -.47, 0), (.27, .04, .27), 26); m.loft([[(a * q, yy, b * q) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for q, yy in ((.17, -.15), (.04, 0))], 26, W, caps=True, smooth=False)
        if hi(): [m.box((a * .11, -.3, b * .11), (.03, .32, .03), 26, W, 'xXzZ') for a in (-1, 1) for b in (-1, 1)]
def firebasket(m, x, y, z, r=.28, h=.4):
    for i in range(8 if hi() else 4): a = 2 * math.pi * i / (8 if hi() else 4); m.beam((x + r * .6 * math.cos(a), y, z + r * .6 * math.sin(a)), (x + r * math.cos(a), y + h, z + r * math.sin(a)), .03, .03, 26)
    [m.lathe([(q, 0), (q + .015, .02), (q, .04)], 8, 26, W, (x, y + yy, z)) for q, yy in ((r * .75, h * .3), (r, h * .95))]; m.lathe([(r * .55, 0), (r * .7, h * .25), (r * .5, h * .6), (0, h * .8)], 7, 24, W, (x, y + .03, z)); [m.beam((x - r * .5, y + h * .5, z + s * .06), (x + r * .5, y + h * .75, z - s * .1), .09, .09, 23, (.2, .17, .15)) for s in (-1, 1)]
# ---------------------------------------------------------------- hulls and sails
def hull(m, L, B, D, y=0, n=10, k=5, lay=12, tint=None, sheer=(.35, .25), rise=(.3, .15), transom=.0, pw=(2.2, 2.6), rake=(.3, .1), thick=.06, full=1.0, itint=None, floor=None, rim=None, open=True, strake=None, sm=1.0):
    """Boat body, bow at +z. y = keel bottom. Returns at(t) -> (half beam, keel y, rail y, z), t -1 stern .. 1 bow."""
    n = n if hi() else 6; k = k if hi() else 3; tint = tint or WOOD; itint = itint or tuple(c * .85 for c in tint)
    def at(t):
        w = 1 - abs(t) ** pw[0] if t >= 0 else 1 - (1 - transom) * abs(t) ** pw[1]; return max(.02, B / 2 * w), y + (rise[0] * max(0, (t - .45) / .55) ** 2 if t > 0 else rise[1] * max(0, (-t - .5) / .5) ** 2), y + D + (sheer[0] * t * t if t > 0 else sheer[1] * t * t), t * L / 2
    def P(t, s, q=0.0):
        hb, yk, yg, z = at(t); a = s * math.pi / 2; ex = 1 / full; r = (rake[0] * max(0, t) ** 3 - rake[1] * max(0, -t) ** 3) * (s - .4); x = max(0, hb - q) * math.sin(a) ** ex; yy = yk + q + (yg - yk - q) * (1 - math.cos(a) ** (1 / ex if ex else 1)) if s < 1 else yg; return Vec((x, yy, z + r - (q * (1 if t > .9 else -1 if t < -.9 else 0))))
    tt = [-1 + 2 * i / n for i in range(n + 1)]
    for sx in (-1, 1):
        S = lambda p: Vec((p.x * sx, p.y, p.z))
        for i in range(n):
            for j in range(k):
                s0, s1 = sm * j / k, sm * (j + 1) / k; q = [P(tt[i], s0), P(tt[i + 1], s0), P(tt[i + 1], s1), P(tt[i], s1)]; a = (s0 + s1) * math.pi / 4; uv = [(s0 * B * .8, q[0].z), (s0 * B * .8, q[1].z), (s1 * B * .8, q[2].z), (s1 * B * .8, q[3].z)]; g = strake[1] if strake and j >= k - strake[0] else tint
                nz = .5 * (tt[i] + tt[i + 1]) / 2; m.poly([S(p) for p in q], lay, g, (sx * math.sin(a), -math.cos(a) * .7, nz), 1, uv, True)
                if open: q = [P(tt[i], s0, thick), P(tt[i + 1], s0, thick), P(tt[i + 1], s1, thick), P(tt[i], s1, thick)]; m.poly([S(p) for p in q], lay, itint, (-sx * math.sin(a), math.cos(a) * .7 + .05, -nz), (.55, .55, .85, .85) if j == k - 1 else .55, uv, True)
            if open: a, b = P(tt[i], sm), P(tt[i + 1], sm); c, d = P(tt[i + 1], sm, thick), P(tt[i], sm, thick); m.poly([S(p) for p in (a, b, c, d)], lay, rim or itint, (0, 1, 0))
        if hi(): m.tube([S(P(t, sm) + Vec((.015, -.04, 0))) for t in tt], .035, 4, 12, rim or itint)
    if transom > .02:
        R = [P(-1, sm * j / k) for j in range(k + 1)]; F = R + [Vec((-p.x, p.y, p.z)) for p in R[::-1]]; m.poly(F, lay, strake[1] if strake else tint, (0, 0, -1))
        if open: m.poly([p + Vec((0, 0, thick)) for p in F], lay, itint, (0, 0, 1), .7)
    if floor is not None:
        for i in range(n):
            def hw(t): hb, yk, yg, z = at(t); c = 1 - min(1, max(0, (y + floor - yk) / max(.01, yg - yk))); return Vec((max(0, hb - thick) * math.sqrt(max(0, 1 - c * c)) ** (1 / full), y + floor, z))
            a, b = hw(tt[i]), hw(tt[i + 1]); m.poly((Vec((-a.x, a.y, a.z)), a, b, Vec((-b.x, b.y, b.z))), 13, C(13, '#8f7650'), (0, 1, 0), .7, [(-a.x, a.z), (a.x, a.z), (b.x, b.z), (-b.x, b.z)])
    if hi(): m.beam((0, y - .03, -L / 2 * .97), (0, y - .03, L / 2 * .55), .07, .12, 12, rim or itint); m.tube([P(t, s) + Vec((0, 0, .02)) for t, s in ((.55, 0), (.8, 0), (1, 0), (1, .35), (1, .7), (1, 1))] + [P(1, 1) + Vec((0, .16, .03))], .05, 5, 12, rim or itint)
    return at, P
def thwart(m, at, t, y, w=.24, th=.05): hb, yk, yg, z = at(t); c = 1 - min(1, (y - yk) / max(.01, yg - yk)); x = hb * math.sqrt(max(0, 1 - c * c)) - .03; m.box((0, y, z), (2 * x, th, w), 13, C(13, '#a08258'))
def oar(m, a, b, w=.13, tint=None):
    a, b = V(a), V(b); t = tint or C(12, '#a5835a'); d = (b - a).normalized(); m.tube([a, a.lerp(b, .72)], .028, 5, 12, t); r = Vec((0, 1, 0)).cross(d); r = r.normalized() if r.length > .1 else Vec((1, 0, 0)); c = a.lerp(b, .7); m.loft([[p + r * s * q + d.cross(r) * h * .012 for s, h in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p, q in ((c, .03), (c.lerp(b, .35), w / 2), (b, w / 2))], 12, t, caps=True, smooth=False)
def sail(m, c, bulge, tint=None, nu=6, nv=5, seams=True):
    """c = 4 corners (tack, clew, peak, throat); bulge = vector at the middle."""
    P = [V(p) for p in c]; b = V(bulge); nu = nu if hi() else 3; nv = nv if hi() else 3; t = tint or C(22, '#d9cdb0')
    def f(u, v): e = P[0].lerp(P[1], u).lerp(P[3].lerp(P[2], u), v); return e + b * (4 * u * (1 - u)) ** .7 * (.25 + .75 * math.sin(math.pi * min(1, v * .9 + .12)))
    patch(m, f, nu, nv, 22, t, b, True, (lambda i, k: tuple(min(1, x * (1 if i % 2 else .9)) for x in t)) if seams else None)
# ---------------------------------------------------------------- figures
def quadruped(m, L=1.3, h=1.15, tint=None, z=0, ears=.2, mane=None, tail=.5, horns=False, bulk=1.0):
    """Simple standing animal: withers height h, body length L, looking to +z, middle of the body at z."""
    t = tint or C(29, '#8a7f74'); n = 8 if hi() else 6; r = h * .23 * bulk; R = lambda x, y, zz, a, b, tilt=0: [(x + a * math.cos(2 * math.pi * i / n), y + b * math.sin(2 * math.pi * i / n), zz + tilt * math.sin(2 * math.pi * i / n)) for i in range(n)]
    by = h - r * 1.05
    with m.at(move(0, 0, z)):
        m.loft([R(0, by - r * .1, -L / 2, r * .45, r * .6), R(0, by, -L * .4, r * .85, r * .95), R(0, by - r * .12, -.05 * L, r, r * 1.08), R(0, by, L * .3, r * .85, r * 1.02), R(0, by + r * .1, L * .46, r * .5, r * .75)], 29, t, caps=True)
        hy = h * (1.02 if horns else 1.28); hz = L * (.78 if horns else .72); m.loft([R(0, by + r * .15, L * .34, r * .5, r * .8, -.05), R(0, (by + hy) / 2 + .06 * h, L * .55, r * .34, r * .52, -.06), R(0, hy, hz - .05, r * .3, r * .4, -.04)], 29, t, caps=True)
        m.loft([R(0, hy + .02, hz - .1, r * .36, r * .42), R(0, hy - .02, hz + .05, r * .4, r * .42), R(0, hy - .12 * h, hz + .24 * h, r * .27, r * .28), R(0, hy - .16 * h, hz + .3 * h, r * .22, r * .2)], 29, t, caps=True)
        for s in (-1, 1):
            if horns: m.tube([(s * r * .3, hy + r * .35, hz - .02), (s * r * 1.1, hy + r * .55, hz), (s * r * 1.35, hy + r * 1.2, hz + .05)], .03, 5, 3, C(3, '#cfc3a6'), .008); m.loft([R(s * r * .5, hy + .1 * r, hz - .06, .03, .05), R(s * r * .95, hy, hz - .08, .01, .03)], 29, t, caps=True)
            else: m.loft([R(s * r * .22, hy + r * .3, hz - .06, .035, .03), R(s * r * .32, hy + r * .3 + ears * .6, hz - .08, .045, .025), R(s * r * .36, hy + r * .3 + ears, hz - .08, .006, .006)], 29, t, caps=True)
            for zz, k in ((L * .33, 0), (-L * .38, 1)): x = s * r * .55; m.loft([R(x, by - r * .3, zz, r * .34, r * .3) if False else [(x + a * r * .38, by - r * .35, zz + b * r * .5) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(x + a * r * .2, h * .32, zz + b * r * .22 - k * .05) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(x + a * r * .15, h * .07, zz + b * r * .16) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))], [(x + a * r * .22, 0, zz + .02 + b * r * .25) for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1))]], 29, t, caps=True)
        m.tube([(0, by + r * .5, -L * .5), (0, by, -L * .56), (0, by - tail * h * .5, -L * .55)], .035, 5, 29, mane or t, .02)
        if mane and hi(): m.poly(((.012, by + r * .9, L * .36), (.012, hy + r * .5, hz - .12), (.012, hy + r * .15, hz - .22), (.012, by + r * .6, L * .3)), 29, mane, (1, 0, 0)); m.poly(((-.012, by + r * .9, L * .36), (-.012, hy + r * .5, hz - .12), (-.012, hy + r * .15, hz - .22), (-.012, by + r * .6, L * .3)), 29, mane, (-1, 0, 0))
def statue(m, x, y, z, h=1.9, arm=1, lay=9, tint=W, staff=True):
    with m.at(move(x, y, z) @ scale(h, h, h)):
        n = 9 if hi() else 6; m.lathe([(.17, 0), (.15, .3), (.12, .55), (.16, .72), (.13, .82), (.05, .85)], n, lay, tint); m.lathe([(.045, .84), (.075, .9), (.07, .97), (.02, 1.0)], n, lay, tint); m.tube([(-.15, .78, 0), (-.2, .62, .05), (-.08, .55, .13)], .04, 5, lay, tint, .03, caps=True); m.tube([(.15, .78, 0), (.24, .68 + .12 * arm, .08), (.27, .62 + .4 * arm, .14)], .04, 5, lay, tint, .03, caps=True)
        if staff: m.cyl((.27, 0, .14), .012, .012, 1.05, 5, 26)
def person(m, x=0, z=0, y=0): m.lathe([(.17, 0), (.2, .8), (.25, 1.35), (.1, 1.5)], 8, 25, C(25, '#b03030'), (x, y, z)); m.lathe([(.05, 1.48), (.11, 1.62), (.02, 1.75)], 8, 30, W, (x, y, z))
# ---------------------------------------------------------------- check
def seen(m, rays=1500, seed=3, front=False):
    """Share of outside rays that hit the BACK of a face first (flipped face or hole), with places."""
    T = bvhtree.BVHTree.FromPolygons([tuple(p) for p in m.v], m.f); rnd = random.Random(seed); lo, hi_ = m.bounds(); c = (V(lo) + V(hi_)) / 2; r = (V(hi_) - V(lo)).length; bad = {}; hit = 0; N = []
    for f in m.f:
        P = [m.v[i] for i in f]; n = Vec((0, 0, 0))
        for i in range(len(P)): n -= (P[i] - P[0]).cross(P[(i + 1) % len(P)] - P[0])
        N.append(n)
    for _ in range(rays):
        d = Vec((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))).normalized(); d.y = -abs(d.y) * .6 - .03; d.z = -abs(d.z) if front else d.z; t = Vec((rnd.uniform(lo[0], hi_[0]), rnd.uniform(lo[1], hi_[1]), rnd.uniform(lo[2], hi_[2]))); q = T.ray_cast(t - d.normalized() * r * 1.2, d.normalized())
        if q[0] is None or q[0].y < lo[1] + .05: continue
        hit += 1
        if N[q[2]].dot(d) > 1e-9: k = m.lay[q[2]]; bad.setdefault(k, []).append(tuple(round(x, 1) for x in q[0]))
    return sum(len(v) for v in bad.values()) / max(1, hit), {k: (len(v), v[:3]) for k, v in bad.items()}
