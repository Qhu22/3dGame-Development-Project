"""Hull shape and ship parts. Ship frame = Unity frame: x starboard, y up, z bow, origin at the keel amidships.
The hull is a warped grid (s = 0 stern .. 1 bow, y = height): every height line runs from the raked sternpost to the curved stem, so the ends always close."""
import os, sys; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'lib'))
from meshkit import *
rnd = random.Random(7)
def cl(x, a=0.0, b=1.0): return a if x < a else b if x > b else x
def lerp(a, b, t): return a + (b - a) * t
def ss(a, b, x): t = cl((x - a) / (b - a)); return t * t * (3 - 2 * t)
def lin(n, a=0.0, b=1.0): return [lerp(a, b, i / (n - 1)) for i in range(n)]
def mul(c, k): return tuple(cl(v * k) for v in c)
TAR = (.74, .66, .56); OAK = (.98, .90, .76); BLACK = (.16, .145, .13); DECK = (.80, .80, .76); RED = (.62, .10, .055); OCHRE = (.88, .56, .16); GREEN = (.12, .30, .17); WHITE = (.90, .86, .74); TALLOW = (.74, .66, .47); SPAR = (.95, .78, .52); BLUE = (.10, .19, .36); GOLD = (1, .78, .30)
PLK, PNT, DK, IRON, BRASS, ROPE, LINEN, GLASS, FLAT = 11, 12, 13, 26, 27, 28, 22, 24, 25

class SK(MK):
    def gf(s, P, layer, tint, out, uv=None, mask=1.0, smooth=True):
        """Quad with its own tint per corner."""
        n = len(s.f); s.poly(P, layer, W, out, mask, uv, smooth)
        if len(s.f) == n: return
        c = s.col[-1]; q = s.v[s.f[-1][0]]; t = list(tint) if isinstance(tint[0], (tuple, list)) else [tint] * len(c)
        if (q - s.M[-1] @ V(P[0])).length > 1e-7: t = t[::-1]
        s.col[-1] = [(*t[i], c[i][3]) for i in range(len(c))]

class Hull:
    def __init__(h, L, B, D, **k):
        h.L, h.B, h.D = L, B, D
        d = dict(hm=.72, p1=2.5, p2=1.9, th=.35, sm=.53, fl=1.75, fh=2.6, ml=1.0, mh=.62, al=1.7, ah=2.5, tw=.55, t0=.62, t1=1.05, rk=.16, ra=.06, round=True, sa=.9, sf=.6, bul=.9, wl=.55, keelw=.13, stemh=.5, ex=2.0)
        d.update(k); h.__dict__.update(d); h.rk *= L; h.ra *= L; h.wl *= D
    def zs(h, y):
        t = y / (h.D * 1.12)
        if h.round: return h.L / 2 - h.rk * (1 - math.sqrt(max(0, 1 - (1 - min(t, 1)) ** 2))) + max(0, t - 1) * h.D * .10
        return h.L / 2 - h.rk * (1 - t)
    def za(h, y): return -h.L / 2 + h.ra * (1 - y / h.D)
    def deck(h, s): return h.D + h.sa * max(0, (.5 - s) / .5) ** h.ex + h.sf * max(0, (s - .5) / .5) ** h.ex
    def rail(h, s): return h.deck(s) + h.bul
    def half(h, s, y):
        q0 = y / h.D
        q = (1 - (1 - max(0, q0) / h.hm) ** h.p1) ** (1 / h.p2) if q0 < h.hm else max(.55, 1 - h.th * min(q0 - h.hm, 1.1) ** 2)
        e = cl(q0)
        if s >= h.sm: x = (s - h.sm) / (1 - h.sm); f = max(0, 1 - x ** lerp(h.fl, h.fh, e)) ** lerp(h.ml, h.mh, e)
        else: x = (h.sm - s) / h.sm; tr = h.tw * ss(h.t0, h.t1, q0); f = tr + (1 - tr) * max(0, 1 - x ** lerp(h.al, h.ah, e)) ** lerp(1.0, .8, e)
        return max(h.B / 2 * q * f, h.keelw * .5)
    def pos(h, s, y, sd=1): return V(sd * h.half(s, y), y, lerp(h.za(y), h.zs(y), s))
    def nrm(h, s, y, sd=1):
        e = .004; a = h.pos(min(1, s + e), y) - h.pos(max(0, s - e), y); b = h.pos(s, y + .03) - h.pos(s, max(0, y - .03)); n = b.cross(a); n.normalize()
        if n.x < 0: n = -n
        n.x *= sd; return n
    def off(h, s, y, sd, d): return h.pos(s, y, sd) + h.nrm(s, y, sd) * d
    def s_at(h, z, y): return cl((z - h.za(y)) / (h.zs(y) - h.za(y)))
    def table(h, n=25, m=17):
        """HullTable for the physics: half breadth at fixed z and y."""
        top = h.D + max(h.sa, h.sf) + h.bul; zz = lin(n, h.za(h.D) + .02, h.zs(h.D) - .02); yy = [h.D * 1.15 * (i / (m - 1)) ** 1.25 for i in range(m)]; H = []; K = []; S = []
        for z in zz:
            r = []
            for y in yy: a, b = h.za(y), h.zs(y); r.append(round(h.half((z - a) / (b - a), y), 3) if a <= z <= b and y < h.rail(cl((z - a) / (b - a))) else 0.0)
            H.append(r); lo = 0.0
            while lo < h.D and not (h.za(lo) <= z <= h.zs(lo)): lo += .02
            K.append(round(lo, 3)); s = h.s_at(z, h.D); S.append(round(h.rail(s), 3))
        return dict(stations=[round(z, 3) for z in zz], heights=[round(y, 3) for y in yy], halfBreadth=H, keelY=K, sheerY=S)
    def volume(h, d, n=80, m=30):
        v = 0; dy = d / m
        for j in range(m):
            y = (j + .5) * dy; a, b = h.za(y), h.zs(y)
            for i in range(n): v += 2 * h.half((i + .5) / n, y) * (b - a) / n * dy
        return v
    # ---- building
    def rows(h, q):
        lo = [0, .12, .3, .52, .76, 1] if q == 0 else [0, .3, .7, 1] if q == 1 else [0, .5, 1]; up = 9 if q == 0 else 4 if q == 1 else 2
        return [(0, v) for v in lo] + [(1, (i + 1) / up) for i in range(up)]
    def yrow(h, r, s): return r[1] * h.wl if r[0] == 0 else lerp(h.wl, h.rail(s), r[1])
    def shell(h, m, q, col, bands):
        """Outer skin. bands: list of (from, to, layer, tint) by share of the height between waterline and rail."""
        n = 41 if q == 0 else 19 if q == 1 else 9; S = lin(n); S = [lerp(s, .5 - .5 * math.cos(math.pi * s), .45) for s in S]; R = h.rows(q); G = [[h.pos(s, h.yrow(r, s)) for r in R] for s in S]; gir = [0.0]
        for j in range(1, len(R)): gir.append(gir[-1] + (G[n // 2][j] - G[n // 2][j - 1]).length)
        for j in range(len(R) - 1):
            mid = (R[j][1] + R[j + 1][1]) / 2; lay, tint = (PNT, TALLOW) if R[j + 1][0] == 0 else (PLK, col)
            if R[j + 1][0]:
                for a, b, l, t in bands:
                    if a <= mid <= b: lay, tint = l, t
            for i in range(n - 1):
                P = [G[i][j], G[i + 1][j], G[i + 1][j + 1], G[i][j + 1]]; zz = [p.z for p in P]; vv = [gir[j], gir[j], gir[j + 1], gir[j + 1]]; uv = [(z * .8, v * .8) for z, v in zip(zz, vv)] if lay == PLK else [(v * .8, z * .8) for z, v in zip(zz, vv)]; T = []
                for p, r, s in ((P[0], R[j], S[i]), (P[1], R[j], S[i + 1]), (P[2], R[j + 1], S[i + 1]), (P[3], R[j + 1], S[i])):
                    k = 1 + .10 * math.sin(p.z * 1.7 + p.y * 3.1) + .07 * math.sin(p.z * 4.3 - p.y * 2.2); d = p.y - h.wl; k *= 1 - .32 * math.exp(-(d / .35) ** 2); g = math.exp(-((d + .1) / .3) ** 2) * .35; t = mul(tint, k); T.append((t[0] * (1 - g), t[1] * (1 - g * .4), t[2] * (1 - g)))
                for sd in (1, -1): Q = [V(sd * p.x, p.y, p.z) for p in P]; c = sum(Q, Vec((0, 0, 0))) / 4; m.gf(Q, lay, T, h.nrm((S[i] + S[i + 1]) / 2, max(.05, c.y), sd), uv)
        h.close(m, R, q, col, bands)
        for sd in (1,): # keel, stem, sternpost
            w = h.keelw * 1.6; zk = lerp(h.za(0), h.zs(0), .5); ys = lin(4 if q else 9, 0, 1); top = h.rail(1) + h.stemh
            m.loft([[V(-w, .02, z), V(w, .02, z), V(w * .8, -.18, z), V(-w * .8, -.18, z)] for z in (h.za(0) - .1, h.zs(0) + .12)], PLK, BLACK, caps=True, smooth=False)
            stem = [V(0, y, h.zs(y)) for y in [top * t for t in ys]]; m.loft([[p + V(-w, 0, -.1), p + V(w, 0, -.1), p + V(w * .7, -.10, .22), p + V(-w * .7, -.10, .22)] for p in stem], PLK, BLACK, caps=True, smooth=False)
            post = [V(0, y, h.za(y)) for y in (0, h.D * h.t0, h.deck(0) * .99)]; m.loft([[p + V(-w, 0, .06), p + V(w, 0, .06), p + V(w, 0, -.2), p + V(-w, 0, -.2)] for p in post], PLK, BLACK, caps=True, smooth=False)
    def close(h, m, R, q, col, bands):
        for j in range(len(R) - 1):
            a, b = h.pos(0, h.yrow(R[j], 0)), h.pos(0, h.yrow(R[j + 1], 0))
            if max(a.x, b.x) < h.keelw: continue
            lay, tint = PLK, col
            for c, d, l, t in bands:
                if c <= (R[j][1] + R[j + 1][1]) / 2 <= d and R[j + 1][0]: lay, tint = l, t
            m.gf([V(-a.x, a.y, a.z), V(a.x, a.y, a.z), V(b.x, b.y, b.z), V(-b.x, b.y, b.z)], PLK if lay == PLK else PNT, tint, (0, -.1, -1), None, .9, False)
    def strip(h, m, yf, s0, s1, w, t, layer=PLK, tint=BLACK, n=24, sides=(1, -1), off0=-.02):
        """Timber along the hull side (wale, rail, rubbing strake). yf(s) = height of its middle."""
        S = lin(n, s0, s1)
        for sd in sides:
            r = [[h.off(s, yf(s) - w / 2, sd, off0), h.off(s, yf(s) - w * .42, sd, t), h.off(s, yf(s) + w * .42, sd, t), h.off(s, yf(s) + w / 2, sd, off0)] for s in S]; m.loft(r, layer, tint, closed=False, smooth=False)
            for k in (0, -1): m.poly(r[k], layer, tint, (0, 0, -1 if k == 0 else 1))
    def rib(h, m, s, y0, y1, w=.14, t=.14, tint=BLACK, layer=PLK, n=6):
        """Vertical timber on the outside."""
        for sd in (1, -1):
            r = []
            for y in lin(n, y0, y1): p, o = h.pos(s, y, sd), h.nrm(s, y, sd); a = V(0, 0, w / 2); r.append([p - a - o * .02, p - a + o * t, p + a + o * t, p + a - o * .02])
            m.loft(r, layer, tint, caps=True, smooth=False)
    def inner(h, m, s0, s1, y0, y1, th, layer=PNT, tint=OAK, n=16, cap=True, captint=BLACK, capw=None, rows=1, sides=(1, -1)):
        """Inside skin of a bulwark plus its cap rail. y0, y1: functions of s."""
        S = lin(n, s0, s1); cw = capw or th + .14; I = lambda s, y, sd: V(sd * max(.02, h.half(s, y) - th * (1 if s < .97 else .5)), y, lerp(h.za(y), h.zs(y), s) - (th if s > .985 else -th if s < .015 else 0))
        for sd in sides:
            for i in range(n - 1):
                for j in range(rows):
                    a = [lerp(y0(S[i]), y1(S[i]), j / rows), lerp(y0(S[i + 1]), y1(S[i + 1]), j / rows)]; b = [lerp(y0(S[i]), y1(S[i]), (j + 1) / rows), lerp(y0(S[i + 1]), y1(S[i + 1]), (j + 1) / rows)]
                    P = [I(S[i], a[0], sd), I(S[i + 1], a[1], sd), I(S[i + 1], b[1], sd), I(S[i], b[0], sd)]; m.gf(P, layer, tint, (-sd, 0, 0), [(p.y * .8, p.z * .8) if layer != PLK else (p.z * .8, p.y * .8) for p in P], (.7, .7, 1, 1))
            if cap: m.loft([[p + o * (.07) + V(0, .0, 0), p + o * .07 + V(0, .075, 0), p - o * (cw - .07) + V(0, .075, 0), p - o * (cw - .07) + V(0, 0, 0)] for p, o in ((h.pos(s, y1(s), sd), V(sd, 0, 0)) for s in S)], PLK, captint, caps=True, smooth=False)
    def upper(h, m, s0, s1, yb, yt, th, col, q, bands=(), floor=None, rows=3, n=None):
        """Side of a castle above the bulwark: outer skin, inner skin, cap rail, end faces."""
        n = n or (12 if q == 0 else 6 if q == 1 else 3); S = lin(n, s0, s1); rows = rows if q == 0 else 1
        for sd in (1, -1):
            for j in range(rows):
                lay, tint = PNT, col
                for a, b, l, t in bands:
                    if a <= (j + .5) / rows <= b: lay, tint = l, t
                for i in range(n - 1):
                    P = [h.pos(S[k], lerp(yb(S[k]), yt(S[k]), v / rows), sd) for k, v in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1))]; T = [mul(tint, 1 + .1 * math.sin(p.z * 2.1 + p.y * 2.7)) for p in P]; m.gf(P, lay, T, (sd, 0, .1), [(p.y * .8, p.z * .8) if lay != PLK else (p.z * .8, p.y * .8) for p in P])
            for s, o in ((s0, -1), (s1, 1)):
                a, b = h.pos(s, yb(s) - .05, sd), h.pos(s, yt(s), sd); m.poly((a, a - V(sd * th, 0, 0), b - V(sd * th, 0, 0), b), PNT, col, (0, 0, o), .9)
        h.inner(m, s0, s1, floor or yb, yt, th, PNT, col, n)
        if s0 < .01: # across the stern
            for j in range(rows):
                a, b = h.pos(0, lerp(yb(0), yt(0), j / rows)), h.pos(0, lerp(yb(0), yt(0), (j + 1) / rows)); lay, tint = PNT, col
                for c, d, l, t in bands:
                    if c <= (j + .5) / rows <= d: lay, tint = l, t
                m.gf([V(-a.x, a.y, a.z), V(a.x, a.y, a.z), V(b.x, b.y, b.z), V(-b.x, b.y, b.z)], lay, tint, (0, 0, -1), None, 1, False)
            f = (floor or yb)(0); a, b = h.pos(0, f), h.pos(0, yt(0)); m.poly((V(-a.x, a.y, a.z + th), V(a.x, a.y, a.z + th), V(b.x, b.y, b.z + th), V(-b.x, b.y, b.z + th)), PNT, col, (0, 0, 1), .8); m.beam(V(-b.x - .05, b.y + .04, b.z + .03), V(b.x + .05, b.y + .04, b.z + .03), .3, .08, PLK, BLACK)
    def floor(h, m, s0, s1, yf, inset=.1, q=0, tint=DECK, camber=.02, n=None, under=False, xmax=None):
        n = n or (15 if q == 0 else 8 if q == 1 else 4); S = lin(n, s0, s1); X = (-1, -.5, 0, .5, 1) if q == 0 else (-1, 0, 1)
        def P(s, x):
            y = yf(s); w = max(.03, h.half(s, y) - inset); w = min(w, xmax) if xmax else w; return V(x * w, y + camber * w * (1 - x * x), cl(lerp(h.za(y), h.zs(y), s), h.za(y) + .1, h.zs(y) - .1))
        for i in range(n - 1):
            for a, b in zip(X, X[1:]):
                p = [P(S[i], a), P(S[i], b), P(S[i + 1], b), P(S[i + 1], a)]; T = [mul(tint, .93 + .1 * math.sin(k.z * 1.3 + k.x * 2) + (.1 if abs(k.x) < 1 else 0)) for k in p]; m.gf(p, DK, T, (0, 1, 0), [(k.x, k.z) for k in p])
                if under: m.poly([k - V(0, .12, 0) for k in p], DK, mul(DECK, .7), (0, -1, 0), .5)
    def bulkhead(h, m, s, y0, y1, face=1, inset=.1, col=OAK, door=True, wins=True, doorx=0.0, q=0, trim=RED):
        """Wall across the ship at station s, looking forward (face=1) or aft."""
        z = lerp(h.za(y0), h.zs(y0), s); a, b = h.half(h.s_at(z, y0), y0) - inset, h.half(h.s_at(z, y1), y1) - inset; o = V(0, 0, face); m.poly((V(-a, y0 - .05, z), V(a, y0 - .05, z), V(b, y1, z), V(-b, y1, z)), PNT, col, o, (.7, .7, .9, .9))
        if q: return z
        H = y1 - y0
        for x in lin(max(3, int(a * 2 / .9)), -a * .97, a * .97): m.beam(V(x * 1, y0, z + face * .03), V(x * b / a, y1, z + face * .03), .09, .06, PLK, BLACK)
        m.beam(V(-b, y1 - .06, z + face * .05), V(b, y1 - .06, z + face * .05), .12, .14, PNT, trim)
        if door: dh = min(1.75, H - .22); m.box((doorx, y0 + dh / 2, z + face * .06), (.78, dh, .05), PNT, mul(TAR, .8)); [m.beam(V(doorx + k * .44, y0, z + face * .08), V(doorx + k * .44, y0 + dh + .05, z + face * .08), .09, .09, PLK, BLACK) for k in (-1, 1)]; m.beam(V(doorx - .5, y0 + dh + .05, z + face * .08), V(doorx + .5, y0 + dh + .05, z + face * .08), .1, .1, PLK, BLACK); [m.box((doorx, y0 + dh * k, z + face * .095), (.7, .06, .02), IRON, W) for k in (.25, .8)]
        if wins:
            for x in (-a * .62, a * .62): window(m, move(x, y0 + H * .58, z) @ (Matrix.Identity(4) if face > 0 else rotY(180)), .5, .42)
        return z

# ---- parts; local frame: x right, y up, z out of the wall
def window(m, T, w, hh, arch=False, trim=WHITE, layer=GLASS):
    with m.at(T):
        m.box((0, 0, .02), (w, hh, .04), layer, W, 'Zz'); t = .07
        for a, b in (((-w / 2, -hh / 2 - t / 2, .03), (-w / 2, hh / 2, .03)), ((w / 2, -hh / 2 - t / 2, .03), (w / 2, hh / 2, .03)), ((-w / 2 - .05, hh / 2, .03), (w / 2 + .05, hh / 2, .03)), ((-w / 2 - .08, -hh / 2, .05), (w / 2 + .08, -hh / 2, .05))): m.beam(a, b, t, .1, FLAT, trim)
        m.beam((0, -hh / 2, .045), (0, hh / 2, .045), .03, .02, FLAT, mul(BLACK, 1)); m.beam((-w / 2, 0, .045), (w / 2, 0, .045), .03, .02, FLAT, mul(BLACK, 1))
def hullT(h, s, y, sd):
    n = h.nrm(s, y, sd); f = (h.pos(min(1, s + .01), y, sd) - h.pos(max(0, s - .01), y, sd)).normalized(); u = n.cross(f).normalized(); u = u if u.y > 0 else -u; p = h.pos(s, y, sd); M = Matrix.Identity(4)
    for i in range(3): M[i][0], M[i][1], M[i][2], M[i][3] = f[i], u[i], n[i], p[i]
    return M
def port(m, h, s, y, sd, w=.62, hh=.58, lid=True, gun=True, lidtint=RED, frame=BLACK, k=1.0):
    with m.at(hullT(h, s, y, sd)):
        m.box((0, 0, .012), (w, hh, .024), FLAT, (.012, .01, .009), 'Z', .25)
        for a, b in (((-w / 2, -hh / 2, .02), (-w / 2, hh / 2, .02)), ((w / 2, -hh / 2, .02), (w / 2, hh / 2, .02)), ((-w / 2 - .06, hh / 2, .02), (w / 2 + .06, hh / 2, .02)), ((-w / 2 - .06, -hh / 2, .02), (w / 2 + .06, -hh / 2, .02))): m.beam(a, b, .1, .09, PLK, frame, (0, 0, 1))
        if lid:
            with m.at(move(0, hh / 2 + .05, .05) @ Matrix.Rotation(math.radians(-14), 4, 'X')): m.box((0, .03, hh / 2 + .02), (w * .96, .06, hh), PNT, lidtint); m.box((-w * .25, .065, hh / 2), (.05, .02, hh * .9), IRON, W); m.box((w * .25, .065, hh / 2), (.05, .02, hh * .9), IRON, W)
        if gun:
            r = .115 * k; m.loft([[(q * math.cos(i * math.pi / 4), -.03 + q * math.sin(i * math.pi / 4), z) for i in range(8)] for z, q in ((-.0, r * 1.1), (.42 * k, r * .92), (.46 * k, r * 1.25), (.56 * k, r * 1.2), (.56 * k, r * .55), (.35 * k, r * .5))], BRASS, (.42, .40, .34))
def cannon(m, T, k=1.0, layer=BRASS, tint=(.42, .40, .34)):
    """Gun on a small truck carriage, muzzle towards +z, wheels at y 0."""
    with m.at(T @ scale(k, k, k)):
        for x in (-.2, .2): m.loft([[(x - .04, y, z), (x + .04, y, z)] for y, z in ((.12, .55), (.5, .5), (.5, .1), (.34, -.2), (.3, -.55), (.12, -.55))] + [[(x - .04, .12, .55), (x + .04, .12, .55)]], PLK, TAR, closed=False, smooth=False); m.poly([(x + math.copysign(.04, x), y, z) for y, z in ((.12, .55), (.5, .5), (.5, .1), (.34, -.2), (.3, -.55), (.12, -.55))], PLK, TAR, (x, 0, 0)); m.poly([(x - math.copysign(.04, x), y, z) for y, z in ((.12, .55), (.5, .5), (.5, .1), (.34, -.2), (.3, -.55), (.12, -.55))], PLK, TAR, (-x, 0, 0))
        m.box((0, .16, 0), (.34, .08, 1.0), PLK, TAR)
        for z in (-.4, .4):
            m.beam((-.36, .13, z), (.36, .13, z), .08, .08, PLK, BLACK)
            for x in (-.33, .33): m.cyl((x - .04, .13, z), .13, .13, .08, 8, PLK, TAR, True, (1, 0, 0))
        m.loft([[(r * math.cos(i * math.pi / 4), .56 + r * math.sin(i * math.pi / 4) + (z - .1) * .03, z) for i in range(8)] for z, r in ((-.72, .02), (-.70, .06), (-.62, .06), (-.6, .17), (-.5, .175), (-.48, .15), (.1, .135), (.12, .15), (.17, .15), (.2, .125), (.92, .095), (.95, .13), (1.04, .125), (1.05, .055), (.8, .05))], layer, tint)
def barrel(m, x, y, z, k=1.0, lying=False, tint=None):
    T = move(x, y, z) @ (Matrix.Rotation(math.pi / 2, 4, 'X') @ move(0, -.38, 0) if lying else Matrix.Identity(4)) @ scale(k, k, k)
    with m.at(T):
        m.lathe([(.24, 0), (.24, .02), (.30, .22), (.32, .4), (.30, .58), (.24, .78), (.24, .8), (.21, .8), (.21, .76)], 10, PNT, tint or OAK)
        for yy, r in ((.1, .275), (.24, .312), (.54, .315), (.69, .28)): m.loft([[(r * math.cos(i * .6283), yy + d, r * math.sin(i * .6283)) for i in range(10)] for d in (0, .05)], IRON, W)
def crate(m, x, y, z, w=.7, hh=.55, d=.6, yaw=0, tint=OAK):
    with m.at(move(x, y, z) @ rotY(yaw)):
        m.box((0, hh / 2, 0), (w, hh, d), PNT, tint, 'xXYzZ')
        for i in (-1, 1): m.box((i * w * .36, hh / 2, 0), (.07, hh + .03, d + .04), PNT, mul(tint, .8), 'xXYzZ')
def sack(m, x, y, z, yaw=0, k=1.0):
    with m.at(move(x, y, z) @ rotY(yaw) @ scale(k, k, k)): m.loft([[(a * r * .52, .17 + b * r * .17, z2) for a, b in ((-1, -1), (0, -1.05), (1, -1), (1.1, 0), (.8, .9), (0, 1.1), (-.8, .9), (-1.1, 0))] for z2, r in ((-.42, .35), (-.36, .8), (0, 1), (.36, .8), (.42, .35))], LINEN, (.75, .55, .28), caps=True)
def coil(m, x, y, z, r=.28):
    for i in range(3): R0 = r - i * .02; m.loft([[(x + R0 * math.cos(a) * k, y + .03 + i * .055 + d, z + R0 * math.sin(a) * k) for k, d in ((1.12, 0), (1, .035), (.86, 0))] for a in [j * math.pi / 5 for j in range(11)]], ROPE, W, closed=False)
def hatch(m, x, y, z, w, l, hh=.22, grate=True):
    for a, b in (((-1, -1), (1, -1)), ((-1, 1), (1, 1)), ((-1, -1), (-1, 1)), ((1, -1), (1, 1))): m.beam((x + a[0] * w / 2, y + hh / 2, z + a[1] * l / 2), (x + b[0] * w / 2, y + hh / 2, z + b[1] * l / 2), .12, hh + .06, PLK, TAR)
    m.box((x, y + hh * .5, z), (w, .02, l), FLAT, (.012, .01, .008), 'Y', .3)
    if grate:
        for i in range(1, int(w / .2)): m.box((x - w / 2 + i * .2, y + hh * .8, z), (.07, .06, l), PNT, OAK, 'xXY')
        for i in range(1, int(l / .2)): m.box((x, y + hh * .86, z - l / 2 + i * .2), (w, .05, .07), PNT, OAK, 'zZY')
def ladder(m, x, y0, z0, y1, z1, w=.75, q=0):
    n = max(2, int((y1 - y0) / .27))
    for k in (-1, 1): m.beam((x + k * w / 2, y0, z0), (x + k * w / 2, y1 + .04, z1), .06, .2, PLK, TAR)
    for i in range(1, n + 1): t = i / (n + .3); m.box((x, lerp(y0, y1, t), lerp(z0, z1, t)), (w, .045, .22), DK, DECK)
def rail(m, pts, hh=.85, step=.42, tint=BLACK, post=OCHRE, turned=True):
    """Balustrade along points on a deck."""
    for a, b in zip(pts, pts[1:]):
        a, b = V(a), V(b); L = (b - a).length; n = max(1, int(L / step)); u = V(0, hh, 0); m.beam(a + u, b + u, .16, .09, PLK, tint); m.beam(a + V(0, .06, 0), b + V(0, .06, 0), .1, .09, PLK, tint)
        for i in range(n + 1):
            p = a.lerp(b, i / n)
            if turned: m.lathe([(.03, 0), (.055, hh * .3), (.03, hh * .5), (.045, hh * .72), (.03, hh)], 5, FLAT, post, p)
            else: m.beam(p, p + u, .08, .08, PLK, post)
def lantern(m, x, y, z, k=1.0, arm=None):
    if arm: m.tube([arm, (arm[0], y - .5 * k, z), (x, y - .3 * k, z), (x, y, z)], .03, 5, IRON, W)
    a = lambda r, n=8: r * k
    m.lathe([(a(.05), -.02 * k), (a(.17), .0), (a(.17), .06 * k)], 8, BRASS, W, (x, y, z)); m.lathe([(a(.145), .06 * k), (a(.2), .5 * k)], 8, GLASS, W, (x, y, z), False); m.lathe([(a(.24), .5 * k), (a(.2), .6 * k), (a(.08), .74 * k), (a(.05), .86 * k), (a(.01), .95 * k)], 8, BRASS, W, (x, y, z))
    for i in range(8): c, s_ = math.cos(i * math.pi / 4), math.sin(i * math.pi / 4); m.beam((x + c * .15 * k, y + .06 * k, z + s_ * .15 * k), (x + c * .205 * k, y + .5 * k, z + s_ * .205 * k), .02 * k, .02 * k, BRASS, W)
def bell(m, x, y, z):
    for k in (-1, 1): m.beam((x + k * .28, y, z), (x + k * .28, y + 1.1, z), .09, .09, PLK, TAR)
    m.beam((x - .4, y + 1.1, z), (x + .4, y + 1.1, z), .12, .12, PLK, RED); m.lathe([(.19, .62), (.14, .7), (.11, .88), (.05, .96), (.02, 1.02)], 10, BRASS, W, (x, y, z))
def pump(m, x, y, z): m.cyl((x, y, z), .13, .11, .95, 8, PLK, TAR); m.beam((x, y + .9, z - .1), (x, y + 1.15, z + .75), .05, .07, PLK, BLACK); m.beam((x, y + .55, z), (x + .3, y + .5, z), .09, .09, PLK, BLACK)
def binnacle(m, x, y, z): m.box((x, y + .5, z), (.7, 1.0, .45), PNT, OAK, 'xXYzZ'); m.box((x, y + 1.02, z), (.8, .05, .55), PLK, BLACK); m.box((x, y + .7, z - .235), (.42, .3, .02), GLASS, W, 'z'); m.box((x, y + 1.1, z), (.2, .12, .2), BRASS, W)
def coop(m, x, y, z, L=1.4):
    m.box((x, y + .62, z), (.62, .05, L), PNT, OAK); m.box((x, y + .08, z), (.6, .08, L), PNT, OAK); m.box((x, y + .35, z), (.5, .5, L - .08), FLAT, (.03, .022, .015), 'xXzZ')
    for i in range(int(L / .14) + 1): [m.beam((x + k * .29, y + .1, z - L / 2 + .03 + i * .14), (x + k * .29, y + .6, z - L / 2 + .03 + i * .14), .035, .035, PNT, SPAR) for k in (-1, 1)]
def anchor(m, T, k=1.0):
    with m.at(T @ scale(k, k, k)):
        m.tube([(0, 0, 0), (0, 2.1, 0)], .055, 6, IRON, W, .045, caps=True); m.tube([(-.75, .42, 0), (-.5, .12, 0), (0, -.02, 0), (.5, .12, 0), (.75, .42, 0)], .06, 6, IRON, W, caps=True); m.beam((0, 1.95, -.95), (0, 1.95, .95), .15, .16, PLK, TAR)
        for x in (-1, 1): m.poly([(x * .75, .55, 0), (x * .52, .3, -.16), (x * .60, .18, 0), (x * .52, .3, .16)], IRON, W, (-x, .5, 0)); m.poly([(x * .75, .55, 0), (x * .52, .3, -.16), (x * .60, .18, 0), (x * .52, .3, .16)], IRON, W, (x, -.5, 0))
        m.loft([[(.13 * math.cos(a) * r, 2.24 + .13 * math.sin(a) * r, d) for r, d in ((1.2, 0), (1, .03), (.8, 0), (1, -.03))] for a in [i * math.pi / 5 for i in range(11)]], IRON, W)
def capstan(m, h0=0):
    m.lathe([(.42, 0), (.42, .08), (.26, .12), (.2, .5), (.24, .78), (.36, .82), (.36, 1.02), (.3, 1.06), (.01, 1.06)], 12, PLK, TAR)
    for i in range(6): a = i * math.pi / 3; c, s = math.cos(a), math.sin(a); m.beam((c * .2, .92, s * .2), (c * 1.55, .92, s * 1.55), .07, .07, PNT, SPAR); m.beam((c * .24, .14, s * .24), (c * .24, .74, s * .24), .06, .06, PLK, BLACK)
def spar(m, a, b, r0, r1=None, n=10, tint=SPAR, bands=0, caps=True):
    """Tapered round timber, thickest in the middle when r1 is None (yard)."""
    a, b = V(a), V(b); d = (b - a).normalized(); x = d.orthogonal().normalized(); y = d.cross(x); R = [(0, r0 * .45), (.25, r0 * .85), (.5, r0), (.75, r0 * .85), (1, r0 * .45)] if r1 is None else [(0, r0), (.5, (r0 + r1) * .52), (1, r1)]
    m.loft([[a.lerp(b, t) + (x * math.cos(2 * math.pi * i / n) + y * math.sin(2 * math.pi * i / n)) * r for i in range(n)] for t, r in R], PNT, tint, caps=caps)
    for k in range(bands): t = (k + .7) / (bands + .4); r = (lerp(r0, r1, t) if r1 is not None else r0 * (1 - 1.6 * abs(t - .5) ** 1.6)) + .025; L = (b - a).length; m.loft([[a.lerp(b, t + e) + (x * math.cos(2 * math.pi * i / 8) + y * math.sin(2 * math.pi * i / 8)) * r for i in range(8)] for e in (-.12 / L, .12 / L)], ROPE, W, caps=True)
def block(m, p, k=1.0): m.lathe([(.02, -.12 * k), (.08 * k, -.07 * k), (.095 * k, 0), (.08 * k, .07 * k), (.02, .12 * k)], 6, PLK, TAR, p)
def bundle(m, a, b, r, tint=(.86, .80, .68)):
    """Furled sail lashed to a spar."""
    a, b = V(a), V(b); n = 15; R = []
    for i in range(n): t = i / (n - 1); q = r * (.35 + .65 * math.sin(math.pi * cl(t * .96 + .02)) ** .5) * (.72 if i % 2 else 1.08); p = a.lerp(b, t); R.append([p + V(0, math.cos(j * math.pi / 4) * q - r * .9, math.sin(j * math.pi / 4) * q * .8) for j in range(8)])
    m.loft(R, LINEN, tint, caps=True)
    for i in range(1, n - 1, 2): t = i / (n - 1); p = a.lerp(b, t); m.loft([[p + V(d, math.cos(j * math.pi / 3) * r * .78 - r * .7, math.sin(j * math.pi / 3) * r * .7) for j in range(6)] for d in (-.03, .03)], ROPE, W)
def top(m, y, z, r, tint=OAK):
    """Crow's nest: round basket with an open floor and a painted rim."""
    n = 14; m.lathe([(r * .28, y - .55), (r * .82, y), (r * 1.02, y + 1.0), (r * 1.06, y + 1.0)], n, PNT, tint, (0, 0, z)); m.loft([[((r * k) * math.cos(2 * math.pi * i / n), yy, z + (r * k) * math.sin(2 * math.pi * i / n)) for i in range(n)] for k, yy in ((.95, y + 1.0), (.78, y + .06), (.05, y + .06))], PNT, tint, inside=True, mask=.8)
    for yy, k, c in ((y + 1.0, 1.05, RED), (y + .06, .86, BLACK)): m.loft([[(r * (k + e) * math.cos(2 * math.pi * i / n), yy + d, z + r * (k + e) * math.sin(2 * math.pi * i / n)) for e, d in ((-.1, 0), (0, .07), (.07, 0), (0, -.07))] for i in range(n + 1)], PLK, c, smooth=False)
    for i in range(n): a = 2 * math.pi * i / n; c, s = math.cos(a), math.sin(a); m.beam((c * r * .84, y + .05, z + s * r * .84), (c * r * 1.05, y + 1.0, z + s * r * 1.05), .06, .05, PLK, BLACK, (c, 0, s))
def shield(m, T, col, col2, r=.3):
    with m.at(T):
        P = [(-.26, .3), (.26, .3), (.27, -.02), (.16, -.25), (0, -.36), (-.16, -.25), (-.27, -.02)]; P = [(a * r / .3, b * r / .3, 0) for a, b in P]; m.poly([V(*p) + V(0, 0, .05) for p in P], FLAT, col, (0, 0, 1)); m.loft([P + [], [V(*p) + V(0, 0, .05) for p in P]], FLAT, mul(col, .6), smooth=False)
        m.box((0, -.01, .055), (.09, .5 * r / .3, .012), FLAT, col2, 'Z'); m.box((0, .06, .056), (.42 * r / .3, .09, .012), FLAT, col2, 'Z')
