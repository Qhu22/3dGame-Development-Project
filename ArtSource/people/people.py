"""People of 1530: bodies, clothes, hats, tools. Writes ONE packed file Resources/Voyage/People/people.bytes (zlib) read by PeopleMesh.cs.
Run: vt.py blend people people.py <out dir> [preview.png]   Unity frame: x right (the person's right hand is +x), y up, z = front. Metres, adult of 1.72 m.
Every vertex: position, normal, colour(rgb tint, a = open sky), uv metres (face: x,y from the head centre), bone0, bone1, weight*255, slot."""
import sys, os, math, struct, zlib, json
import numpy as np
from mathutils import Vector, bvhtree
HIPS, CHEST, HEAD, UAL, FAL, HAL, UAR, FAR, HAR, THL, SHL, FOL, THR, SHR, FOR, CLOAK, TOOL, LOAD, TOOLL, SKIRT = range(20)
SKIN, HAIR, A, B, C, LEATHER, METAL, LINEN, GOLD, DARK, FACE, WOOD, FUR, STRAW, ROPE, PAPER = range(16)
HC = np.array([0, 1.600, 0.0]); SH = np.array([.168, 1.388, -.008]); L1, L2 = .27, .245; AANG = math.radians(35); PI = math.pi
def sm(a, b, x): t = np.clip((np.asarray(x, float) - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def g(x, s): return np.exp(-(np.asarray(x, float) / s) ** 2)
def ipl(keys, n):
    """Catmull-Rom through key rows, n rows out."""
    K = np.array(keys, float); m = len(K)
    if n == m: return K
    t = np.linspace(0, m - 1, n); i = np.clip(t.astype(int), 0, m - 2); f = (t - i)[:, None]; P = lambda j: K[np.clip(j, 0, m - 1)]
    a, b, c, d = P(i - 1), P(i), P(i + 1), P(i + 2); return .5 * (2 * b + (c - a) * f + (2 * a - 5 * b + 4 * c - d) * f ** 2 + (3 * b - a - 3 * c + d) * f ** 3)
def one(b): return lambda p: (np.full(len(p), b), np.full(len(p), b), np.zeros(len(p)))
def b_torso(p):
    y = p[:, 1]; up = y > 1.3; return np.where(up, CHEST, HIPS), np.where(up, HEAD, CHEST), np.where(up, sm(1.45, 1.53, y), sm(.97, 1.15, y))
def b_robe(p):
    y = p[:, 1]; up = y > 1.3; return np.where(up, CHEST, SKIRT), np.where(up, HEAD, CHEST), np.where(up, sm(1.45, 1.53, y), sm(.97, 1.15, y))
def b_arm(s):
    j = SH * [s, 1, 1]; d = np.array([s * math.sin(AANG), -math.cos(AANG), 0]); u, f, h = (UAL, FAL, HAL) if s < 0 else (UAR, FAR, HAR)
    def fn(p):
        k = (p - j) @ d; a = k < .12; b = k > L1 + .12
        return np.where(a, CHEST, np.where(b, f, u)), np.where(a, u, np.where(b, h, f)), np.where(a, sm(-.055, .05, k), np.where(b, sm(L1 + L2 - .02, L1 + L2 + .012, k), sm(L1 - .045, L1 + .045, k)))
    return fn
def b_leg(s):
    t, k, f = (THL, SHL, FOL) if s < 0 else (THR, SHR, FOR)
    def fn(p):
        y = p[:, 1]; a = y > .7; b = y < .27
        return np.where(a, HIPS, np.where(b, k, t)), np.where(a, t, np.where(b, f, k)), np.where(a, sm(.95, .84, y), np.where(b, sm(.115, .07, y), sm(.55, .43, y)))
    return fn
def b_cloak(p): y = p[:, 1]; return np.full(len(p), CHEST), np.full(len(p), CLOAK), sm(1.42, 1.15, y)
class M:
    """Collects patches of one level of detail. q: 0 close-up, 1 near, 2 middle, 3 far."""
    def __init__(s, q): s.q = q; s.P = []; s.N = []; s.U = []; s.C = []; s.B = []; s.F = []; s.n = 0
    def seg(s, n): return max(3, int(round((1.7 * n, max(5 if n > 5 else 4, n * .82), max(4, n * .5), max(3, min(5, n * .34)))[s.q])))
    def row(s, n): return max(2, int((2 * n - 1, n, math.ceil(n * .55) + 0, 2 if n < 5 else 3)[s.q]))
    def grid(s, X, slot, bind, tint=1.0, closed=True, uv=None, cap0=False, cap1=False, inside=False, flat=False):
        """X: (rows, cols, 3); closed: the last column repeats the first."""
        X = np.asarray(X, float); R, S = X.shape[:2]; idx = np.arange(R * S).reshape(R, S); a, b, c, d = idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]
        T = np.concatenate([np.stack([a, b, c], -1).reshape(-1, 3), np.stack([a, c, d], -1).reshape(-1, 3)]); P = X.reshape(-1, 3)
        if uv is None:
            du = np.linalg.norm(np.diff(X, axis=1), axis=2); dv = np.linalg.norm(np.diff(X, axis=0), axis=2); uu = np.concatenate([np.zeros((R, 1)), np.cumsum(du, 1)], 1); vv = np.concatenate([np.zeros((1, S)), np.cumsum(dv, 0)], 0); uv = np.stack([uu - uu[:, -1:] / 2, vv], -1)
        uv = np.asarray(uv, float).reshape(-1, 2)
        for on, r, e in ((cap0, 0, 1), (cap1, R - 1, R - 2)):
            if on:
                k = len(P); P = np.vstack([P, X[r].mean(0) + (X[r].mean(0) - X[e].mean(0)) * (on if on is not True else 0)]); uv = np.vstack([uv, uv[idx[r]].mean(0)]); q = idx[r]; T = np.vstack([T, [(k, q[i], q[i + 1]) if r else (k, q[i + 1], q[i]) for i in range(S - 1)]])
        cr = np.cross(P[T[:, 1]] - P[T[:, 0]], P[T[:, 2]] - P[T[:, 0]]); ok = np.linalg.norm(cr, axis=1) > 1e-9; T = T[ok]; cr = cr[ok]
        if not len(T): return
        ax = X.mean(1); r0 = np.repeat(ax[:-1], S - 1, 0) + np.repeat(ax[1:], S - 1, 0); mid = P[T].mean(1)
        cen = ax[np.argmin(((mid[:, None] - ax[None]) ** 2).sum(-1), 1)] if closed else (P.mean(0) if not hasattr(s, 'cen') or s.cen is None else s.cen); o = (cr * (mid - cen)).sum()
        if (o < 0) != inside: T = T[:, ::-1]; cr = -cr
        if flat: P = P[T.reshape(-1)]; uv = uv[T.reshape(-1)]; N = np.repeat(cr, 3, 0); T = np.arange(len(P)).reshape(-1, 3)
        else:
            key = np.round(P, 4) + 0.0; _, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.reshape(-1); acc = np.zeros((inv.max() + 1, 3)); [np.add.at(acc, inv[T[:, i]], cr) for i in range(3)]; N = acc[inv]
        N = N / np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); t = np.asarray(tint, float); t = np.broadcast_to(t if t.ndim else np.full(3, t), (len(P), 3)); b0, b1, w = bind(P)
        s.P.append(P); s.N.append(N); s.U.append(uv); s.C.append(t); s.B.append(np.stack([b0, b1, w, np.full(len(P), slot)], 1)); s.F.append(T + s.n); s.n += len(P)
    def body(s, keys, slot, bind, n=12, az=None, pw=2.3, fold=None, out=0.0, tint=1.0, cap0=False, cap1=False, at=(0, 0, 0), rows=None, tilt=0, noise=None):
        """Loft up the body: keys (y, half width, front depth, back depth[, z shift]). az: opening range in degrees, 0 = front. fold: (count, amount at the first row, at the last)."""
        K = ipl([list(k) + [0] * (5 - len(k)) for k in keys], rows or s.row(len(keys))); TT = []; a = np.linspace(-PI, PI, s.seg(n) + 1) if az is None else np.radians(np.linspace(az[0], az[1], max(3, s.seg(n * abs(az[1] - az[0]) / 360) + 1))); sn, cs = np.sin(a), np.cos(a); e = 2 / pw; X = []
        for i, (y, w, f, b, z) in enumerate(K):
            k = i / max(1, len(K) - 1); m = 1 + (0 if fold is None or s.q > 1 else (fold[1] + (fold[2] - fold[1]) * k) * np.sin(a * fold[0] + .7 * np.sin(3 * a) + (fold[3] * k if len(fold) > 3 else 0)))
            x = np.sign(sn) * np.abs(sn) ** e * (w + out) * m; zz = np.sign(cs) * np.abs(cs) ** e * np.where(cs > 0, f + out, b + out) * m + z; yy = np.full_like(x, y) + tilt * zz; X.append(np.stack([x + at[0], yy + at[1], zz + at[2]], -1)); TT.append(1 + np.clip((np.asarray(m) - 1) * 5, -.30, .10) * np.ones(len(a)))
        if not cap0 and not cap1 and not isinstance(tint, tuple): tint = tint * np.repeat(np.array(TT).reshape(-1, 1), 3, 1)
        s.cen = None if az is None else np.array([at[0], K[:, 0].mean() + at[1], at[2]]) ; s.grid(X, slot, bind, tint, az is None, cap0=cap0, cap1=cap1); s.cen = None
    def tube(s, path, ru, rv, u, slot, bind, n=8, tint=1.0, cap0=False, cap1=False, floor=None, rows=None, pw=2, flat=False):
        """Pipe along points; u = fixed side axis with radius ru, the other axis has radius rv."""
        m = len(path); K = ipl([[*p, a, b] for p, a, b in zip(path, np.broadcast_to(ru, m), np.broadcast_to(rv, m))], rows or s.row(m)); P = K[:, :3]; u = np.array(u, float); a = np.linspace(-PI, PI, s.seg(n) + 1) + PI / 4; X = []; e = 2 / pw
        for i in range(len(P)):
            t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; t /= np.linalg.norm(t); uu = u - t * (t @ u); uu /= np.linalg.norm(uu); v = np.cross(t, uu); c, d = np.cos(a), np.sin(a); X.append(P[i] + np.outer(np.sign(c) * np.abs(c) ** e * max(K[i, 3], 1e-4), uu) + np.outer(np.sign(d) * np.abs(d) ** e * max(K[i, 4], 1e-4), v))
        X = np.array(X)
        if floor is not None: X[..., 1] = np.maximum(X[..., 1], floor)
        s.grid(X, slot, bind, tint, cap0=cap0, cap1=cap1, flat=flat)
    def lathe(s, prof, slot, bind, n=12, at=(0, 0, 0), sq=(1, 1), tint=1.0, tilt=(0, 0), wave=None, rows=None, cap0=False, cap1=False, flat=False):
        """prof (radius, y). tilt: slope of the height along x and z (a hat worn at an angle). wave (count, amount)."""
        K = ipl(prof, rows or s.row(len(prof))); a = np.linspace(-PI, PI, s.seg(n) + 1); X = []
        for r, y in K:
            q = r * (1 + (wave[1] * np.sin(a * wave[0]) if wave and s.q < 2 else 0)); x = q * np.sin(a) * sq[0]; z = q * np.cos(a) * sq[1]; X.append(np.stack([x + at[0], y + tilt[0] * x + tilt[1] * z + at[1], z + at[2]], -1))
        s.grid(X, slot, bind, tint, cap0=cap0, cap1=cap1, flat=flat)
    def box(s, c, size, slot, bind, tint=1.0, ry=0):
        c = np.array(c); x, y, z = np.array(size) / 2; cs, sn = math.cos(ry), math.sin(ry); r = lambda i, j, k: c + np.array([i * x * cs + k * z * sn, j * y, -i * x * sn + k * z * cs])
        for q in ([(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], [(1, -1, -1), (-1, -1, -1), (-1, 1, -1), (1, 1, -1)], [(1, -1, 1), (1, -1, -1), (1, 1, -1), (1, 1, 1)], [(-1, -1, -1), (-1, -1, 1), (-1, 1, 1), (-1, 1, -1)], [(-1, 1, 1), (1, 1, 1), (1, 1, -1), (-1, 1, -1)], [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)]):
            p = [r(*k) for k in q]; s.cen = c; s.grid([[p[0], p[1]], [p[3], p[2]]], slot, bind, tint, False); s.cen = None
    def ao(s, rays, tri=None):
        P, F = np.vstack(s.P), np.vstack(s.F); N = np.vstack(s.N); C = np.vstack(s.C); T = tri or bvhtree.BVHTree.FromPolygons([tuple(p) for p in P], F.tolist()); rng = np.random.default_rng(3); D = rng.normal(size=(rays, 3)); D /= np.linalg.norm(D, axis=1, keepdims=True); o = []; memo = {}
        for p, n in zip(P, N):
            k = (round(p[0], 3), round(p[1], 3), round(p[2], 3), round(n[0], 1), round(n[1], 1), round(n[2], 1))
            if k not in memo:
                st = Vector(p + n * .006); h = 0; tot = 0
                for d in D:
                    dn = d @ n; d = d if dn > 0 else -d; w = abs(dn); tot += w; r = T.ray_cast(st, Vector(d), .35)
                    if r[0] is not None: h += w * (1 - .6 * r[3] / .35)
                memo[k] = 1 - .72 * h / tot
            o.append(memo[k])
        return P, N, C, np.vstack(s.U), np.vstack(s.B), F, np.array(o), T
# ---------------------------------------------------------------- head
YK = np.array([-.118, -.108, -.092, -.075, -.052, -.030, 0, .02, .045, .07, .09, .105, .114, .118])
FK = np.array([.030, .064, .081, .077, .082, .081, .080, .084, .085, .077, .058, .036, .016, .0]); WK = np.array([.026, .040, .051, .059, .0665, .0705, .0735, .0755, .0765, .071, .056, .036, .016, .0]); BK = np.array([.010, .030, .045, .058, .074, .086, .099, .104, .104, .094, .075, .049, .022, .0])
def face_at(y, az, h, out=0.0, feat=1.0):
    """Point on the head at height y (from the head centre) and angle az (0 = front). h: head shape numbers."""
    y = np.asarray(y, float); jaw, nose, chin, cheek, soft = h; f = np.interp(y, YK, FK); w = np.interp(y, YK, WK); b = np.interp(y, YK, BK); lo = sm(-.02, -.1, y); w = w * (1 + (jaw - 1) * lo); f = f + (chin - 1) * .012 * g(y + .094, .018); sn, cs = np.sin(az), np.cos(az); e = 2 / 2.35
    x = np.sign(sn) * np.abs(sn) ** e * (w + out); z = np.where(cs > 0, np.abs(cs) ** e * (f + out), -np.abs(cs) ** .95 * (b + out)); fr = np.where(cs > 0, 1.0, 0.0) * feat; ax = np.abs(x)
    n = np.interp(y, [-.040, -.031, -.022, -.010, .004, .022, .034], [0, .35, 1, .80, .50, .16, 0]); z = z + fr * nose * (.0245 * n * g(x, .0098) + .0075 * g(ax - .0115, .0065) * g(y + .0275, .0075))
    z = z - fr * (.0075 * g(ax - .031, .0135) * g(y - .005, .0105)) + fr * soft * .0042 * g(ax - .028, .02) * g(y - .025, .007) + fr * cheek * .0055 * g(ax - .044, .016) * g(y + .022, .017) + fr * (.0048 * g(x, .021) * g(y + .0475, .0052) + .0052 * g(x, .018) * g(y + .0595, .006) - .004 * g(x, .026) * g(y + .0535, .0026) - .003 * g(x, .02) * g(y + .072, .006))
    return np.stack([x, y, z], -1)
HEADS = {'man': (1.04, 1.0, 1.0, 1.0, 1.0), 'lean': (.94, 1.18, 1.1, 1.35, 1.2), 'broad': (1.16, 1.08, 1.15, .8, 1.15), 'old': (1.0, 1.2, 1.05, 1.5, 1.3), 'woman': (.90, .80, .85, .9, .45), 'woman2': (.96, .9, .8, 1.1, .5), 'child': (.92, .6, .6, .35, .2)}
def azs(n, half=PI, k=.62): t = np.linspace(-1, 1, n + 1); return half * (t - k * np.sin(PI * t) / PI) if half == PI else half * t
def head(m, h):
    q = m.q; Y = (sorted({*np.linspace(-.118, -.08, 6), *np.linspace(-.075, .03, 25), *np.linspace(.04, .1, 7), .108, .114, .118}), [-.118, -.102, -.080, -.0595, -.0475, -.034, -.022, -.002, .022, .046, .074, .1, .118], [-.118, -.09, -.05, -.022, .02, .075, .118], [-.118, -.07, .03, .118])[q]
    a = azs((44, 18, 10, 5)[q]); X = np.array([face_at(np.full_like(a, y), a, h, feat=1 if q < 3 else 0) for y in Y]); uv = np.stack([np.where(X[..., 2] > .0, X[..., 0], .2), X[..., 1]], -1); m.grid(X + HC, FACE, one(HEAD), uv=uv, cap0=True)
    if q < 2:
        for s in (-1, 1):
            t = np.array([[0, -.028, .004], [.004, -.02, .005], [.010, 0, -.002], [.012, .018, -.006], [.006, .028, -.004], [0, .031, 0]]) if q == 0 else np.array([[0, -.028, .004], [.010, -.004, 0], [.010, .018, -.005], [0, .031, 0]]); m.tube(HC + [s * .070, -.004, -.012] + t * [s, 1, 1], [.002, .010, .013, .014, .010, .002] if q == 0 else [.002, .012, .013, .002], [.002, .005, .006, .006, .004, .002] if q == 0 else [.002, .005, .006, .002], (0, 0, 1), SKIN, one(HEAD), 5, tint=(.96, .9, .88))
    m.body([(1.42, .075, .06, .066, -.004), (1.46, .058, .053, .060, -.006), (1.50, .052, .050, .056, -.004), (1.535, .050, .046, .058, -.004)], SKIN, b_torso, 8, pw=2, rows=(5, 3, 2, 2)[q], tint=.94)
def hair(m, h, st, cover=None):
    """Shell from the crown down to a hair line that depends on the angle."""
    if st == 'bald' or (m.q == 3 and st == 'short'): return
    a = azs((34, 15, 9, 6)[m.q], k=.3); ad = np.abs(np.degrees(a)); R = (15, 7, 4, 3)[m.q]
    line = {'short': np.interp(ad, [0, 25, 48, 62, 78, 100, 180], [.066, .064, .045, .012, -.012, -.030, -.072]), 'bob': np.interp(ad, [0, 25, 45, 58, 70, 95, 180], [.062, .058, .035, -.03, -.078, -.088, -.105]), 'long': np.interp(ad, [0, 25, 45, 58, 72, 100, 180], [.066, .062, .035, -.05, -.12, -.17, -.20]), 'ring': np.interp(ad, [0, 40, 55, 70, 100, 180], [.052, .045, .02, -.01, -.035, -.06]), 'bun': np.interp(ad, [0, 25, 50, 65, 90, 180], [.070, .066, .042, .015, -.02, -.07])}[st]
    thick = {'short': .011, 'bob': .016, 'long': .017, 'ring': .012, 'bun': .012}[st]; top = .118 + .01 if st != 'ring' else .072; X = []
    for i in range(R):
        k = i / (R - 1); y = top + (line - top) * (1 - math.cos(k * PI / 2) if k < 1 else 1) if st != 'ring' else top + (line - top) * k; yy = np.clip(y, -.03, .1179) if st in ('bob', 'long') else np.clip(y, -.118, .1179); o = thick * (1 - .72 * k ** 5) * (.75 + .25 * k); fl = .010 * sm(-.03, -.1, y) if st in ('bob', 'long') else 0
        p = face_at(yy, a, h, 0, 0); r = np.linalg.norm(p[:, [0, 2]], axis=1, keepdims=True) + 1e-6; d = p[:, [0, 2]] / r; wv = 1 + (.09 * np.sin(a * 17 + k * 5) if m.q < 2 else 0); q = np.zeros_like(p); q[:, [0, 2]] = p[:, [0, 2]] + d * ((o + fl) * wv)[:, None] if np.ndim(o + fl) else p[:, [0, 2]] + d * ((o + fl) * np.asarray(wv) * np.ones(len(a)))[:, None]; q[:, 1] = np.where(y > .1179, .118 + o, y + thick * .5 * (1 - k)); X.append(q)
    m.grid(np.array(X) + HC, HAIR, one(HEAD), tint=1.0)
    if st == 'bun' and m.q < 3: m.lathe([(.002, -.030), (.028, -.018), (.034, 0), (.026, .02), (.002, .03)], HAIR if cover is None else cover, one(HEAD), 8, HC + [0, .02, -.118], sq=(1.25, .9) if cover is None else (1.4, 1.1))
def beard(m, h, st):
    if m.q == 3 and st != 'long': return
    if st in ('full', 'long', 'mous', 'goat') and m.q < 2:
        for s in (-1, 1): m.tube(HC + np.array([[s * .000, -.0405, .0875], [s * .012, -.0410, .0855], [s * .024, -.0445, .0770], [s * .033, -.0515, .0675]]), [.0036, .0050, .0046, .0015], [.0045, .0055, .005, .0015], (0, 1, 0), HAIR, one(HEAD), 5, cap0=True)
    if st == 'mous': return
    half = {'full': 100, 'long': 100, 'goat': 26}[st]; a = np.radians(np.linspace(-half, half, (26, 11, 7, 5)[m.q])); ad = np.abs(np.degrees(a)); top = np.interp(ad, [0, 14, 24, 34, 60, 100], [-.0665, -.0655, -.050, -.038, -.026, -.004]) if st != 'goat' else np.interp(ad, [0, 26], [-.067, -.075]); hang = {'full': .012, 'long': .085, 'goat': .028}[st] * g(a, .85); R = (9, 5, 3, 2)[m.q]; X = []
    for i in range(R):
        k = i / (R - 1); y = top + (-.116 - top) * min(1, k * 1.35); p = face_at(np.maximum(y, -.108), a, h, 0, .3); r = np.linalg.norm(p[:, [0, 2]], axis=1, keepdims=True); o = .009 * np.sin(PI * min(1, k * .8 + .06)) ** .6 * (1 + (.12 * np.sin(a * 31) if m.q < 2 else 0)); p[:, [0, 2]] *= 1 + (o * np.ones(len(a)))[:, None] / r; p[:, 1] = y - hang * max(0, k - .25) / .75 - .004 * k; kk = sm(.72, 1, k); p[:, [0, 2]] *= 1 - .30 * kk; X.append(p)
    m.cen = HC + [0, -.04, 0]; m.grid(np.array(X) + HC, HAIR, one(HEAD), closed=False); m.cen = None
# ---------------------------------------------------------------- hats (coordinates from the head centre)
def crown(p, k):
    if k == 0: return p * [.03, 1, .03]
    return p
def hat(m, st):
    H = one(HEAD); q = m.q; sq = (.79, 1.0); c = HC + [0, 0, -.010]
    if st == 'cap': m.lathe([(.113, .040), (.119, .050), (.117, .066), (.112, .064), (.110, .085), (.094, .117), (.055, .140), (.003, .147)], A, H, 14, c, sq, tilt=(0, .22), wave=(24, .012)); q < 2 and m.lathe([(.001, .152), (.010, .148), (.010, .138), (.001, .134)], A, H, 6, c, tint=.85)
    elif st == 'flat': m.lathe([(.108, .058), (.112, .066), (.142, .072), (.158, .082), (.150, .096), (.105, .110), (.05, .114), (.003, .115)], B, H, 16, c, (.85, 1), tilt=(.10, .16), wave=(9, .02)); m.lathe([(.106, .046), (.110, .064)], B, H, 14, c, (.8, 1), tint=.6, tilt=(.08, .18), rows=2)
    elif st == 'beret':
        m.lathe([(.108, .050), (.113, .066), (.150, .076), (.168, .092), (.158, .112), (.11, .128), (.05, .133), (.003, .134)], B, H, 16, c + [.012, 0, 0], (.88, 1), tilt=(-.16, .14), wave=(11, .025)); m.lathe([(.107, .046), (.112, .066)], GOLD, H, 14, c, (.8, 1), tint=.7, tilt=(-.12, .16), rows=2)
        if q < 3: plume(m, c + [.075, .075, .04], .23, LINEN, H)
    elif st == 'captain':
        m.lathe([(.110, .056), (.150, .058), (.196, .068), (.205, .071), (.196, .075), (.150, .066), (.104, .068), (.106, .100), (.100, .135), (.072, .155), (.003, .158)], B, H, 18, c, (.90, 1.02), tilt=(-.10, .10), wave=(3, .045)); m.lathe([(.108, .066), (.1095, .076), (.109, .088)], GOLD, H, 14, c, (.90, 1.02), tilt=(-.10, .10), rows=2 if q else 3)
        if q < 3: plume(m, c + [.082, .072, -.01], .33, LINEN, H)
    elif st == 'wide': m.lathe([(.108, .052), (.170, .046), (.215, .040), (.222, .043), (.170, .053), (.104, .066), (.102, .10), (.088, .135), (.05, .150), (.003, .153)], STRAW, H, 16, c, (.9, 1), tilt=(0, .10), wave=(5, .02)); q < 3 and m.lathe([(.106, .064), (.107, .084)], C, H, 14, c, (.9, 1), tilt=(0, .10), rows=2)
    elif st == 'felt': m.lathe([(.108, .052), (.150, .055), (.180, .066), (.184, .070), (.150, .064), (.104, .066), (.104, .100), (.092, .130), (.05, .143), (.003, .145)], B, H, 16, c, (.88, 1), tilt=(.06, .12), wave=(4, .03))
    elif st == 'coif':
        a = np.radians(np.linspace(-180, 180, (31, 14, 8, 6)[q])); ad = np.abs(np.degrees(a)); line = np.interp(ad, [0, 30, 55, 75, 100, 180], [.074, .068, .040, -.02, -.055, -.085]); X = []
        for i in range((9, 5, 4, 3)[q]): k = i / ((9, 5, 4, 3)[q] - 1); y = .132 + (line - .132) * (1 - math.cos(k * PI / 2)); p = face_at(y - .014 * sm(.05, .132, y), a, HEADS['woman'], .019, 0); p[:, 1] = y; X.append(crown(p, k))
        m.grid(np.array(X) + HC, LINEN, H)
        if q < 2: m.tube([HC + [math.sin(t) * .084, np.interp(abs(math.degrees(t)), [0, 30, 55, 75, 100], [.074, .068, .040, -.02, -.055]), math.cos(t) * (.099 if abs(t) < .6 else .094) - .002] for t in np.radians(np.linspace(-96, 96, 9))], .007, .005, (0, 1, 0), LINEN, H, 5, tint=1.05, rows=9 if q else 17)
    elif st in ('scarf', 'veil'):
        sl = A if st == 'veil' else B; a = np.radians(np.linspace(-180, 180, (37, 17, 9, 7)[q])); ad = np.abs(np.degrees(a)); lo = -.20 if st == 'veil' else -.135; line = np.interp(ad, [0, 24, 44, 58, 66, 180], [.076, .072, .045, -.03, lo * .8, lo]); X = []; R = (13, 7, 5, 3)[q]
        for i in range(R): k = i / (R - 1); y = .131 + (line - .131) * (1 - math.cos(k * PI / 2)); p = face_at(np.maximum(y - .013 * sm(.05, .131, y), -.05), a, HEADS['woman'], .015 + .02 * sm(-.05, lo, y), 0); p[:, 1] = y; p[:, 2] -= .012 * k; X.append(crown(p, k))
        m.grid(np.array(X) + HC, sl, H if st == 'scarf' else (lambda p: (np.full(len(p), HEAD), np.full(len(p), CHEST), sm(1.52, 1.40, p[:, 1]) * .8)))
        m.body([(1.425, .100, .088, .095, .0), (1.455, .082, .082, .082, .004), (1.485, .068, .074, .070, .008), (1.512, .066, .078, .072, .008)], sl, b_torso, 10, pw=2, fold=(7, .05, .02, 2), rows=(6, 4, 2, 2)[q], tint=.93)
    elif st == 'morion':
        a = np.linspace(-PI, PI, m.seg(18) + 1); br = lambda r, y0, up: np.stack([np.sin(a) * r * .74, y0 + up * np.cos(a) ** 2 * np.abs(np.cos(a)), np.cos(a) * r * 1.08], -1); X = [br(.112, .040, .004), br(.150, .036, .030), br(.178, .040, .062), br(.174, .046, .064), br(.110, .056, .012), br(.110, .085, .006), br(.092, .125, .002), br(.05, .152, 0), br(.003, .158, 0)]
        X = X if q < 2 else [X[i] for i in ((0, 2, 4, 6, 8) if q == 2 else (0, 2, 5, 8))]; m.grid(np.array(X) + c, METAL, H)
        if q < 3: m.tube(c + np.array([[0, .06, .118], [0, .120, .098], [0, .172, .05], [0, .190, 0], [0, .172, -.05], [0, .120, -.098], [0, .06, -.115]]), .004, [.004, .016, .024, .028, .024, .016, .004], (1, 0, 0), METAL, H, 4)
    elif st == 'turban':
        m.lathe([(.100, .05), (.102, .10), (.075, .150), (.035, .172), (.003, .176)], C, H, 10, c, (.86, 1), rows=(9, 5, 3, 2)[q]); rng = ((.030, .00), (.050, .10), (.071, -.10), (.091, .06)) if q < 2 else ((.045, 0), (.080, 0)); rr = .021 if q < 2 else .032
        for i, (y, tl) in enumerate(rng if q < 3 else ()):
            t = np.linspace(-PI, PI, m.seg(16) + 1); n2 = m.seg(6) + 1; b = np.linspace(-PI, PI, n2); R0 = (.110, .117, .114, .100)[i] if q < 2 else .108; X = [np.stack([np.sin(t) * (R0 + rr * .8 * math.cos(k)) * .87, y + math.sin(k) * rr * .9 + tl * np.sin(t) * .1 + .012 * np.cos(t), np.cos(t) * (R0 + rr * .8 * math.cos(k))], -1) for k in b]; P = np.array(X); cn = np.stack([np.sin(t) * R0 * .87, np.full_like(t, y), np.cos(t) * R0], -1); ring(m, P + c, cn + c, LINEN, H)
        if q == 3: m.lathe([(.105, .03), (.135, .055), (.125, .10), (.05, .14)], LINEN, H, 14, c, (.87, 1), rows=4)
    elif st == 'fez': m.lathe([(.108, .050), (.106, .08), (.100, .125), (.092, .148), (.05, .152), (.003, .153)], C, H, 14, c, (.84, 1), tilt=(0, .10)); q < 3 and m.lathe([(.111, .044), (.120, .056), (.119, .074), (.109, .084)], LINEN, H, 14, c, (.84, 1), tilt=(0, .10))
    elif st == 'skull': m.lathe([(.107, .058), (.106, .08), (.090, .115), (.05, .135), (.003, .139)], C, H, 14, c, (.80, 1), tilt=(0, .22))
    elif st == 'fur': m.lathe([(.108, .034), (.132, .042), (.138, .064), (.130, .084), (.112, .088)], FUR, H, 14, c, (.84, 1), tilt=(0, .14), wave=(16, .03)); m.lathe([(.112, .080), (.104, .115), (.07, .148), (.003, .160)], B, H, 14, c, (.84, 1), tilt=(0, .10))
    elif st == 'biretta': m.lathe([(.106, .052), (.108, .075), (.114, .135)], B, H, 12, c, (.84, 1), tilt=(0, .12)); m.lathe([(.114, .135), (.05, .128), (.003, .130)], B, H, 12, c, (.84, 1), tilt=(0, .12)); q < 2 and [m.box(c + [math.sin(r) * .045, .142, math.cos(r) * .05], (.006, .026, .09), B, H, .9, r) for r in (0, 2.09, 4.19)]
    elif st == 'band':
        m.lathe([(.106, .044), (.109, .062), (.106, .085), (.088, .118), (.05, .133), (.003, .137)], C, H, 14, c, (.79, 1), tilt=(0, .22))
        if q < 3: m.tube(c + np.array([[0, .02, -.105], [.012, -.01, -.13], [.02, -.06, -.13], [.022, -.10, -.12]]), [.012, .018, .022, .016], .004, (1, 0, 0), C, H, 5, cap1=True)
    elif st == 'hood': # monk: cowl lying on the shoulders
        m.body([(1.385, .195, .115, .130, 0), (1.44, .135, .105, .135, -.01), (1.48, .092, .082, .125, -.012), (1.50, .080, .070, .100, -.012), (1.485, .070, .062, .080, -.01)], A, b_torso, 14, fold=(9, .02, .01), tint=.92)
def ring(m, P, C0, slot, bind):
    """Torus: P (around the tube, along the ring), C0 centres along the ring."""
    n = P.shape[0]; s = P.shape[1]; a = P.reshape(-1, 3); T = []
    for i in range(n - 1):
        for j in range(s - 1): p, q, r, t = i * s + j, i * s + j + 1, (i + 1) * s + j + 1, (i + 1) * s + j; T += [(p, q, r), (p, r, t)]
    T = np.array(T); cr = np.cross(a[T[:, 1]] - a[T[:, 0]], a[T[:, 2]] - a[T[:, 0]]); o = ((a[T].mean(1) - C0[T % s].mean(1)) * cr).sum()
    if o < 0: T = T[:, ::-1]
    N = a - np.tile(C0, (n, 1)); N /= np.linalg.norm(N, axis=1, keepdims=True); uv = np.stack([np.tile(np.linspace(0, .7, s), n), np.repeat(np.linspace(0, .12, n), s)], 1); b0, b1, w = bind(a)
    m.P.append(a); m.N.append(N); m.U.append(uv); m.C.append(np.repeat(np.repeat(.86 + .14 * np.abs(np.sin(np.linspace(0, PI, n))), s)[:, None], 3, 1)); m.B.append(np.stack([b0, b1, w, np.full(len(a), slot)], 1)); m.F.append(T + m.n); m.n += len(a)
def plume(m, at, L, slot, bind):
    n = (9, 5, 3)[m.q]; t = np.linspace(0, 1, n); s = np.stack([.02 * t + .035 * t ** 2, .075 * np.sin(t * PI * .8), -L * t], 1); w = .034 * np.sin(PI * (t * .86 + .1)) ** .7; u = np.array([.75, .62, 0]); X = np.stack([s - u * w[:, None] + [0, -.012, 0], s - u * w[:, None] * .5, s + [0, .009, 0], s + u * w[:, None] * .5, s + u * w[:, None] + [0, -.012, 0]], 1); m.cen = np.array(at) + [0, -.05, -L / 2]; m.grid(X + at, slot, bind, closed=False); m.cen = None
# ---------------------------------------------------------------- limbs
def armpt(s, k, z=0, i=0):
    """k along the arm from the shoulder, i towards the body."""
    d = np.array([s * math.sin(AANG), -math.cos(AANG), 0]); n = np.array([-s * math.cos(AANG), -math.sin(AANG), 0]); return SH * [s, 1, 1] + d * k + n * i + np.array([0, 0, z])
def hand(m, s, h=(HAL, HAR)):
    q = m.q; bd = b_arm(s); w = L1 + L2; Z = (0, 0, 1); P = lambda k, z, i: armpt(s, w + k, z, i); fin = one(h[s > 0])
    if q == 3: return m.tube([P(-.02, 0, 0), P(.13, 0, .015)], [.028, .03], [.022, .015], Z, SKIN, bd, 6, cap1=True)
    m.tube([P(-.03, 0, 0), P(-.005, 0, 0), P(.03, 0, .002), P(.062, 0, .004), P(.088, 0, .006)], [.0245, .0245, .034, .0415, .038], [.019, .017, .0165, .0155, .012], Z, SKIN, bd, 8, cap1=.12)
    def finger(z0, L, r0, wd, n):
        k, i, p, an = .078, .006, [P(.074, z0, .004)], 14
        for st in (.036, .026, .022): k += st * L * math.cos(math.radians(an)); i += st * L * math.sin(math.radians(an)); p.append(P(k, z0 * (.96), i)); an += 27
        m.tube(p, [wd, wd * .98, wd * .92, wd * .7], [r0, r0 * .98, r0 * .9, r0 * .62], Z, SKIN, fin, n, cap1=.35)
    if q == 0: [finger(z, L, .0092, .0090, 4) for z, L in ((-.030, .82), (-.0105, .97), (.0095, 1.05), (.0290, .97))]
    else: finger(0, 1.0, .0105, .0375, 6)
    if q < 2: m.tube([P(.012, .018, .006), P(.035, .040, .014), P(.058, .050, .020), P(.080, .050, .025)], [.013, .0125, .011, .007], [.012, .0118, .0105, .007], (1, 0, 0), SKIN, fin, 5, cap1=.4)
def sleeve(m, st, s, slot):
    bd = b_arm(s); Z = (0, 0, 1); w = L1 + L2; T = lambda ks, sl=slot, n=9, tint=1.0, **k: m.tube([armpt(s, a[0], a[3] if len(a) > 3 else 0) for a in ks], [a[1] for a in ks], [a[2] for a in ks], Z, sl, bd, n, tint, **k); top = [(-.074, .006, .006, .046), (-.055, .032, .028, .036), (-.022, .056, .050, .012), (.025, .066, .060, .002)]
    if st == 'skin': T([(-.07, .006, .006, .044), (-.05, .030, .026, .034), (-.015, .050, .045, .010), (.08, .050, .044), (.17, .044, .040), (.25, .038, .035), (.31, .040, .036), (.40, .034, .030), (w - .01, .0245, .019)], SKIN)
    elif st == 'tight': T(top + [(.12, .056, .050), (.22, .049, .044), (.29, .047, .043), (.39, .042, .037), (w - .015, .033, .028)]); m.q < 2 and T([(w - .03, .034, .029), (w - .008, .037, .032), (w + .004, .035, .029)], LINEN, 9, rows=2 + (m.q == 0))
    elif st == 'loose': T(top + [(.12, .066, .060), (.23, .064, .058), (.31, .066, .060), (.41, .062, .056), (w - .045, .052, .046), (w - .022, .032, .027)]); m.q < 3 and T([(w - .03, .0325, .0275), (w + .002, .034, .028)], slot, 9, .86, rows=2)
    elif st == 'rolled': T(top + [(.11, .064, .058), (.19, .060, .055), (.225, .060, .054)]); m.q < 3 and T([(.205, .058, .053), (.215, .066, .061), (.245, .066, .061), (.255, .052, .048)], slot, 9, .86); T([(.20, .043, .038), (.26, .039, .036), (.32, .041, .037), (.41, .034, .030), (w - .01, .0245, .019)], SKIN, 8)
    elif st == 'puff': # big upper sleeve, tight lower
        T([(-.078, .006, .006, .046), (-.055, .034, .030, .036), (-.02, .072, .066, .012), (.04, .100, .092), (.12, .098, .090), (.20, .076, .070), (.235, .050, .046)], slot, 11); T([(.20, .050, .046), (.29, .047, .043), (.39, .041, .037), (w - .015, .034, .029)], B, 9); m.q < 2 and T([(w - .03, .035, .030), (w - .006, .043, .037), (w + .004, .036, .030)], LINEN, 9, rows=2 + (m.q == 0))
        if m.q < 2:
            for i in range(5): # slashes: pale linen shows through
                an = -1.9 + i * .95; c0, s0 = math.cos(an), math.sin(an); pt = lambda k, r: armpt(s, k, c0 * r, -s0 * r * .93); m.tube([pt(-.01, .088), pt(.045, .1015), (pt(.11, .1005)), pt(.175, .086)], [.001, .009, .009, .001], .004, armpt(s, 0, -s0, -c0) - armpt(s, 0), LINEN, bd, 4)
    elif st == 'wide': T(top + [(.12, .070, .062), (.22, .078, .066, -.006), (.32, .092, .072, -.014), (.41, .110, .078, -.024), (w - .03, .124, .080, -.034)]); m.q < 3 and T([(.25, .040, .036), (.39, .038, .033), (w - .012, .031, .026)], B, 8)
    elif st == 'plate': # mail sleeve with a steel shoulder
        T(top + [(.12, .060, .054), (.22, .054, .049), (.29, .051, .046), (.39, .046, .040), (w - .02, .038, .032)], slot); m.q < 3 and T([(-.07, .006, .006, .044), (-.048, .032, .030, .034), (-.02, .070, .064, .012), (.02, .086, .080), (.08, .080, .072), (.115, .072, .066)], METAL, 10); m.q < 2 and T([(w - .11, .046, .041), (w - .02, .043, .037), (w + .005, .046, .040)], LEATHER, 9)
def leg(m, st, s, slot):
    bd = b_leg(s); X = (1, 0, 0); T = lambda ks, sl, n=9, tint=1.0, **k: m.tube([(s * a[3] if len(a) > 3 else s * .096, a[0], a[4] if len(a) > 4 else 0) for a in ks], [a[1] for a in ks], [a[2] for a in ks], X, sl, bd, n, tint, **k); calf = [(.47, .052, .056, .097, .008), (.41, .052, .057, .098, -.004), (.33, .054, .060, .099, -.014), (.22, .042, .046, .1, -.012), (.12, .034, .038, .1, -.010), (.07, .034, .040, .1, -.006)]; th = [(.93, .070, .080, .080), (.86, .084, .092, .088), (.74, .080, .088, .093), (.62, .068, .074, .095), (.52, .057, .061, .096, .006)]
    if st == 'hose': T(th + calf, slot); shoe(m, s, LEATHER)
    elif st == 'bare': T(th[:1] + [(.80, .098, .106, .094), (.62, .108, .114, .100), (.47, .104, .108, .102), (.40, .088, .092, .102), (.375, .078, .082, .1)], slot, 10); T(calf, SKIN, 8); shoe(m, s, SKIN)
    elif st == 'slops': T(th[:1] + [(.80, .096, .104, .094), (.62, .102, .108, .099), (.50, .092, .096, .1), (.43, .064, .068, .099), (.415, .058, .062, .098)], slot, 10); T([(a[0], a[1] + .002, *a[2:]) for a in calf], LINEN, 8, .92); shoe(m, s, LEATHER)
    elif st == 'trunk': T(th[:1] + [(.84, .112, .118, .096), (.74, .118, .124, .1), (.65, .096, .102, .098), (.60, .066, .072, .096)], slot, 11); T(th[3:] + calf, B, 9); shoe(m, s, LEATHER)
    elif st == 'boots': T(th, slot, 9); T([(.60, .084, .090, .097, .004), (.55, .080, .086, .098, .002), (.545, .066, .072, .098, .002), (.44, .060, .066, .098, 0), (.33, .061, .068, .099, -.012), (.20, .049, .055, .1, -.012), (.10, .043, .050, .1, -.008), (.06, .042, .052, .1, -.004)], LEATHER, 10); shoe(m, s, LEATHER, 1.10)
    elif st == 'baggy': T(th[:1] + [(.80, .108, .118, .096), (.62, .122, .130, .104), (.45, .124, .130, .108), (.28, .104, .110, .106), (.19, .060, .064, .102), (.165, .044, .048, .1)], slot, 11); T(calf[3:], SKIN, 7); shoe(m, s, LEATHER)
def shoe(m, s, slot, k=1.0):
    f = one(FOL if s < 0 else FOR); x = s * .1; sk = slot == SKIN; h = .9 if sk else 1.0
    if m.q == 3: return m.tube([(x, .035, -.05), (x, .02, .16)], [.034, .036], [.04, .018], (1, 0, 0), slot, f, 6, cap0=True, cap1=True, floor=.003)
    m.tube([(x, .036 * h, -.064 * k), (x, .045 * h, -.050 * k), (x, .052 * h, -.010), (x + s * .002, .044 * h, .050), (x + s * .004, .030 * h, .105 * k), (x + s * .002, .021 * h, .155 * k), (x, .016 * h, .182 * k)], np.array([.016, .031, .036, .039, .046, .040, .017]) * k * (.94 if sk else 1), np.array([.018, .042, .052, .042, .027, .018, .010]) * k, (1, 0, 0), slot, f, 9, cap0=True, cap1=True, floor=.003)
# ---------------------------------------------------------------- clothes
MAN = [(.84, .125, .085, .105), (.90, .160, .105, .125), (.97, .165, .106, .120), (1.06, .152, .102, .102), (1.16, .161, .112, .106), (1.27, .180, .126, .118), (1.35, .187, .118, .120), (1.405, .172, .095, .106), (1.44, .118, .073, .084), (1.468, .070, .058, .066)]
WOMAN = [(.84, .125, .085, .105), (.90, .165, .105, .125), (.97, .160, .102, .118), (1.06, .126, .090, .088), (1.15, .138, .106, .092), (1.235, .156, .144, .098), (1.31, .163, .122, .102), (1.385, .158, .088, .096), (1.43, .108, .068, .076), (1.46, .068, .056, .064)]
def torso(m, o, slot, out, y0, y1, az=None, n=14, fold=None, tint=1.0, bind=b_torso, belly=0, **k):
    K = [r for r in (WOMAN if o.get('sex') == 'f' else MAN)]; ys = [r[0] for r in K]; use = sorted({y0, y1, *[y for y in ys if y0 + .02 < y < y1 - .02]}); R = [(y, *[float(np.interp(y, ys, [r[i] for r in K])) for i in (1, 2, 3)]) for y in use]; R = [(y, w + belly * .35 * g(y - 1.08, .13), f + belly * g(y - 1.08, .13), b) for y, w, f, b in R]; m.body(R, slot, bind, n, az, 2.4, fold, out, tint, **k)
def skirt(m, slot, hem, w, y0=1.04, w0=.165, az=None, n=16, folds=(7, .012, .06, .8), tint=1.0, deep=.9, out=0.0, keys=None):
    r = lambda k: w0 + (w - w0) * k ** .8; ys = np.linspace(0, 1, keys or 7); K = [(y0 + (hem - y0) * k, r(k) + out, r(k) * (.70 + (deep - .70) * k) + out, r(k) * (.74 + (deep - .74) * k) + out) for k in ys]; m.body(K, slot, b_robe, n, az, 2.15, folds, 0, tint)
def belt(m, o, slot, y, out, h=.035, tint=1.0, belly=0):
    if m.q < 3: torso(m, o, slot, out, y - h / 2, y + h / 2, n=14, tint=tint, belly=belly, rows=2 if m.q else 3)
def build(o, q):
    m = M(q); h = HEADS[o.get('head', 'man')]; f = o.get('sex') == 'f'; head(m, h); o.get('hair') and hair(m, h, o['hair'], LINEN if o.get('hat') == 'coif' else None); o.get('beard') and beard(m, h, o['beard']); o.get('hat') and hat(m, o['hat']); bl = o.get('belly', 0)
    for s in (-1, 1): sleeve(m, o.get('sl', 'loose'), s, o.get('slc', A)); hand(m, s)
    lg = o.get('legs')
    if lg:
        for s in (-1, 1): leg(m, lg, s, o.get('lgc', B))
        if not o.get('nopelvis'): torso(m, o, o.get('lgc', B), .004, .84, 1.06, n=12, bind=b_torso, cap0=True)
    top = o.get('top')
    if top == 'shirt': torso(m, o, A, .016, 1.0, 1.468, fold=(5, .028, .004), belly=bl); skirt(m, A, o.get('hem', .79), .222, 1.03, .170 + bl * .35, n=16, folds=(6, .012, .055, 1), keys=4); o.get('sash') or o.get('apron') or belt(m, o, o.get('blt', ROPE), 1.035, .022, .022, belly=bl); q < 2 and m.body([(1.452, .082, .070, .076), (1.478, .066, .060, .064), (1.488, .070, .064, .068)], A, b_torso, 10, tint=.92, pw=2)
    elif top == 'doublet':
        torso(m, o, A, .020, 1.0, 1.462, belly=bl, n=16); skirt(m, A, o.get('hem', .80), .235, 1.03, .176 + bl * .35, n=18, folds=(8, .01, .05), tint=.94, keys=4); belt(m, o, LEATHER, 1.03, .026 + bl * .3, belly=bl)
        if q < 2: m.body([(1.450, .084, .073, .078), (1.482, .068, .064, .066), (1.492, .080, .074, .078)], LINEN, b_torso, 14, pw=2, fold=(16, .0, .07)); front(m, o, bl, GOLD if o.get('rich') else DARK)
    elif top == 'jerkin': torso(m, o, A, .013, 1.0, 1.462, fold=(9, .02, .0), belly=bl); skirt(m, A, .80, .205, 1.03, .166, n=14, folds=(6, .01, .05), keys=3); torso(m, o, C, .026, .99, 1.43, (24, 336), belly=bl, n=16); skirt(m, C, .82, .225, 1.02, .180, (24, 336), n=15, folds=(8, 0, .03), tint=.95, keys=3); belt(m, o, LEATHER, 1.03, .028, belly=bl)
    elif top == 'plate':
        torso(m, o, A, .014, .95, 1.462); torso(m, o, METAL, .030, 1.03, 1.425, n=16); skirt(m, METAL, .84, .222, 1.045, .188, n=16, folds=None, keys=4); skirt(m, A, .74, .235, 1.0, .175, n=18, folds=(8, .01, .06), keys=3); belt(m, o, LEATHER, 1.05, .034)
        if q < 2: m.body([(1.418, .118, .092, .100), (1.455, .082, .078, .080), (1.492, .076, .074, .076)], METAL, b_torso, 12, pw=2); m.tube([(.0, 1.41, .128), (0, 1.27, .165), (0, 1.13, .152), (0, 1.04, .134)], .005, .006, (1, 0, 0), METAL, b_torso, 4, tint=.8)
    elif top == 'bodice':
        torso(m, o, A, .012, 1.0, 1.385, n=16); torso(m, o, LINEN, .004, 1.34, 1.462, n=14)
        if q < 2: torso(m, o, B, .0165, 1.03, 1.375, (-20, 20), n=30); [m.tube([(-.030 - .0 * i, 1.10 + i * .045, z), (0, 1.115 + i * .045, z + .004), (.030, 1.10 + i * .045, z)], .003, .003, (0, 1, 0), LINEN, b_torso, 4) for i, z in enumerate((.113, .124, .142, .157, .160, .150))]
        skirt(m, A, o.get('hem', .065), o.get('w', .36), 1.05, .138, n=24, folds=(8, .02, .085, .9))
        if q < 3 and not o.get('apron'): skirt(m, A, .93, .19, 1.075, .134, n=20, folds=(8, 0, .05), tint=.92, keys=3)
    elif top == 'robe':
        torso(m, o, A, .020, 1.0, 1.465, fold=(5, .03, .004), belly=bl, bind=b_robe); skirt(m, A, o.get('hem', .07), o.get('w', .31), 1.03, .176 + bl * .4, n=22, folds=(7, .022, .085, .8))
    if o.get('coat'): # open over-garment, one piece from the shoulders down
        c = o['coat']; sl = c.get('c', C); a = c.get('open', 26); ou = c.get('out', .032); az = (a, 360 - a); hem = c.get('hem', .42); w = c.get('w', .29); K = [(y, float(np.interp(y, [r[0] for r in MAN], [r[1] for r in MAN])) + ou, float(np.interp(y, [r[0] for r in MAN], [r[2] for r in MAN])) + ou + bl * g(y - 1.08, .13), float(np.interp(y, [r[0] for r in MAN], [r[3] for r in MAN])) + ou) for y in (1.45, 1.40, 1.32, 1.20, 1.08)]; k = np.linspace(.18, 1, 5); K += [(1.05 + (hem - 1.05) * t, .188 + (w - .188) * t ** .8, (.145 + bl * .5) + (w * .9 - .145) * t ** .8, .145 + (w * .92 - .145) * t ** .8) for t in k]; m.body(K, sl, b_robe, 20, az, 2.25, (7, .0, .055, .5), tint=1.0)
        if q < 3: # facing / fur along the opening and the collar
            t = c.get('trim', FUR); nz = m.row(10); KK = ipl([list(r) for r in K], nz)
            for s in (-1, 1):
                aa = math.radians(a); e = 2 / 2.25; pt = [(s * math.sin(aa) ** e * r[1], r[0], math.cos(aa) ** e * r[2] + .004) for r in KK]; wd = c.get('tw', .030); m.tube(pt, [wd] * len(pt), .008, (1, 0, -.25 * s), t, b_robe, 5, rows=len(pt))
            m.body([(1.425, .150, .098, .118, 0), (1.468, .096, .070, .094, -.004), (1.488, .082, .058, .084, -.006), (1.474, .104, .074, .108, -.008)] if c.get('collar', 1) else [(1.44, .115, .08, .1), (1.47, .08, .06, .08)], t, b_torso, 14, (40, 320), pw=2)
    if o.get('sash'): torso(m, o, o['sash'], (.034 if not o.get('coat') else .025), .985, 1.095, fold=(5, .02, .02, 3), belly=bl, n=16, rows=(6, 4, 2, 2)[q]) if o['top'] != 'robe' else m.body([(.985, (.200 if not o.get('coat') else .184) + bl * .4, .152 + bl, .142), (1.03, (.202 if not o.get('coat') else .186) + bl * .4, .153 + bl, .144), (1.09, (.188 if not o.get('coat') else .176) + bl * .35, .140 + bl, .130)], o['sash'], b_torso, 16, fold=(5, .02, .02, 3)); q < 2 and m.tube([(.10, 1.03, .165), (.115, .96, .178), (.12, .88, .185), (.12, .80, .190)], [.012, .026, .030, .034], .005, (1, 0, 0), o['sash'], b_robe, 5)
    if o.get('rope') and q < 3: m.body([(1.012, .192, .144, .144), (1.03, .200, .152, .152), (1.048, .190, .142, .142)], ROPE, b_torso, 14); m.tube([(-.07, 1.03, .155), (-.075, .90, .172), (-.08, .72, .196), (-.082, .55, .215)], .009, .009, (1, 0, 0), ROPE, b_robe, 5)
    if o.get('apron'):
        hem = o.get('ahem', .50); wide = o.get('aw', .30); bib = o.get('bib', 1); bib and torso(m, o, o['apron'], .030, 1.06, 1.33, (-38, 38), n=30, belly=bl, tint=1.0, rows=(5, 3, 2, 2)[q]); full = o['top'] in ('bodice', 'robe'); w1 = o.get('w', .36) if full else .24; K = []
        for t in np.linspace(0, 1, 5): y = 1.07 + (hem - 1.07) * t; T = (1.05 - y) / (1.05 - .065); wr = (.146 + (w1 - .146) * max(0, T) ** .8) if full else .186 + .055 * min(1, t * 1.7); K.append((y, wr + .014, wr * (.70 + .20 * max(0, T)) + .020 if full else .150 + bl * .5 + .070 * min(1, t * 1.7), .1))
        m.body(K, o['apron'], b_robe, 30, (-52, 52), 2.15, (8, .02, .085, .9)); belt(m, o, o['apron'], 1.06, .024 if f else .032, .03, .9, bl)
    if o.get('cloak'):
        c = o['cloak']; sl = c.get('c', C); m.body([(1.455, .105, .080, .100, -.01), (1.42, .172, .100, .130, -.01), (1.36, .230, .112, .150, -.01), (1.20, .262, .120, .172, -.012), (.95, .285, .120, .200, -.02), (c.get('hem', .45), .32, .120, .250, -.03)], sl, b_cloak, 18, (c.get('open', 62), 360 - c.get('open', 62)), 2.1, (8, .01, .075, .6), rows=(13, 7, 4, 3)[q]); q < 3 and m.body([(1.44, .118, .086, .108), (1.485, .085, .068, .094), (1.468, .112, .085, .118)], sl, b_torso, 12, (30, 330), 2, tint=.88)
    if o.get('sword') and q < 3: S = np.array([-.205, .93, .02]); d = np.array([-.10, -.52, -.62]); d /= np.linalg.norm(d); m.tube([S - d * .02, S + d * .40, S + d * .80], [.013, .012, .006], [.018, .017, .008], (1, 0, 0), LEATHER, one(HIPS), 6, cap1=True, tint=.7); m.tube([S - d * .04, S - d * .16], .011, .011, (1, 0, 0), ROPE, one(HIPS), 6); m.tube([S - d * .035 + [0, -.07, .06], S - d * .035, S - d * .035 + [0, .07, -.06]], .008, .008, (1, 0, 0), METAL, one(HIPS), 5, cap0=True, cap1=True); m.lathe([(.001, -.018), (.017, 0), (.001, .018)], GOLD, one(HIPS), 7, S - d * .175)
    if o.get('chain') and q < 2: m.tube([(math.sin(a) * .118, 1.30 - .10 * math.cos(a) + (.07 if abs(a) > 1.9 else 0), .150 - .05 * abs(math.sin(a)) + bl * .6 * (math.cos(a) > 0)) for a in np.linspace(-2.1, 2.1, 9)], .006, .005, (0, 1, 0), GOLD, b_torso, 5); m.lathe([(.001, -.006), (.020, -.002), (.020, .002), (.001, .006)], GOLD, one(CHEST), 8, (0, 1.19, .165 + bl))
    if o.get('stole') and q < 3: [m.tube([(s * .062, 1.455, .072), (s * .072, 1.36, .152), (s * .070, 1.20, .152), (s * .072, .98, .160), (s * .076, .62, .222)], .026, .004, (1, 0, 0), o['stole'], b_robe, 4) for s in (-1, 1)]
    if o.get('cross') and q < 2: m.box((0, 1.20, .152), (.012, .075, .008), GOLD, one(CHEST)); m.box((0, 1.213, .152), (.046, .012, .008), GOLD, one(CHEST))
    if o.get('scap') and q < 3: [m.body([(1.462, .085, .068, .075), (1.40, .13, .118, .128), (1.25, .15, .150, .142), (1.05, .15, .160, .152), (.70, .18, .205, .205), (.32, .22, .262, .262)], o['scap'], b_robe, 30, az, 2.1, rows=(9, 6, 3, 2)[q]) for az in ((-42, 42), (138, 222))]
    if o.get('kerchief') and q < 3: m.body([(1.40, .13, .108, .112), (1.45, .094, .084, .090), (1.485, .068, .064, .068)], o['kerchief'], b_torso, 12, pw=2, fold=(6, .05, .02, 2)); q < 2 and m.tube([(.0, 1.445, .092), (.025, 1.40, .125), (.03, 1.355, .143)], [.012, .02, .006], .008, (1, 0, 0), o['kerchief'], b_torso, 5)
    if o.get('eyepatch') and q < 2: m.lathe([(.021, 0), (.019, .005), (.001, .008)], DARK, one(HEAD), 9, (0, 0, 0)) if False else m.tube(HC + np.array([[.031, .021, .0815], [.031, .006, .0835], [.031, -.010, .0805]]), [.010, .018, .009], .004, (1, 0, 0), DARK, one(HEAD), 6, cap0=True, cap1=True)
    return m
def front(m, o, bl, slot):
    m.tube([(0, y, float(np.interp(y, [r[0] for r in MAN], [r[2] for r in MAN])) + .020 + bl * g(y - 1.08, .13)) for y in (1.43, 1.36, 1.27, 1.16, 1.08)], .004, .004, (1, 0, 0), A, b_torso, 4, tint=.6)
    for i in range(7): y = 1.10 + i * .05; z = float(np.interp(y, [r[0] for r in MAN], [r[2] for r in MAN])) + .024 + bl * g(y - 1.08, .13); m.lathe([(.001, -.007), (.0075, 0), (.001, .007)], slot, b_torso, 5, (.0, y, z), rows=3)
# ---------------------------------------------------------------- tools: origin = grip, z = long axis upwards out of the thumb side
def prop(n, q):
    m = M(q); T = one(TOOL); X = (1, 0, 0); rod = lambda a, b, r, sl=WOOD, r2=None, n=6, bd=T, tint=1.0: m.tube([a, b], [r, r if r2 is None else r2], [r, r if r2 is None else r2], X if abs(np.array(b) - np.array(a))[0] < .7 * np.linalg.norm(np.array(b) - np.array(a)) else (0, 1, 0), sl, bd, n, tint, cap0=True, cap1=True)
    if n == 'halberd': rod((0, 0, -1.12), (0, 0, .96), .015); m.tube([(0, 0, .92), (0, 0, 1.02), (0, 0, 1.30)], [.014, .018, .001], [.008, .010, .001], X, METAL, T, 4); m.cen = np.array([0, -.09, .84]); [m.grid([[(k * .004, .012, .74), (k * .004, .012, .94)], [(k * .003, .10, .72), (k * .003, .10, .95)], [(0, .17, .67), (0, .175, .985)]], METAL, T, closed=False, inside=k < 0) for k in (-1, 1)]; m.cen = None; m.tube([(0, -.012, .85), (0, -.09, .84), (0, -.14, .80)], [.006, .005, .001], [.03, .02, .002], X, METAL, T, 4)
    elif n == 'sword': rod((0, 0, -.075), (0, 0, .055), .012, LEATHER); m.lathe([(.001, -.018), (.018, 0), (.001, .018)], GOLD, T, 7, (0, 0, -.09)); rod((0, -.095, .06), (0, .095, .06), .008, METAL); m.tube([(0, 0, .06), (0, 0, .5), (0, 0, .80), (0, 0, .90)], [.004, .0035, .003, .0005], [.021, .018, .014, .001], X, METAL, T, 4)
    elif n == 'hammer': rod((0, 0, -.08), (0, 0, .24), .012); m.tube([(0, .055, .235), (0, -.055, .235)], .019, .019, X, METAL, T, 4, cap0=True, cap1=True, pw=8)
    elif n == 'broom': rod((0, 0, .45), (0, 0, -.78), .012); m.tube([(0, 0, -.72), (0, 0, -.80), (0, 0, -.95), (0, 0, -1.08)], [.018, .035, .075, .10], [.018, .026, .035, .035], X, STRAW, T, 9, cap1=True); q < 3 and m.tube([(0, 0, -.79), (0, 0, -.82)], .037, .028, X, ROPE, T, 9)
    elif n == 'oar': rod((0, 0, -.45), (0, 0, 2.3), .022); m.tube([(0, 0, 2.2), (0, 0, 2.4), (0, 0, 2.95), (0, 0, 3.0)], [.02, .075, .085, .06], [.02, .014, .010, .006], X, WOOD, T, 6, cap1=True)
    elif n == 'rod': rod((0, 0, -.45), (0, 0, 2.5), .012, WOOD, .003); q < 3 and m.tube([(0, 0, 2.5), (0, .55, 2.35), (0, 1.55, 1.75)], .0015, .0015, X, LINEN, T, 3)
    elif n == 'mug': m.lathe([(.001, -.052), (.036, -.05), (.040, 0), (.037, .055), (.032, .055), (.030, .03), (.001, .03)], WOOD, T, 10, (0, 0, 0), tint=1.0) if False else m.tube([(0, .052, -.052), (0, .052, 0), (0, .052, .055)], [.038, .041, .037], [.038, .041, .037], X, WOOD, T, 9, cap0=True); m.tube([(0, .052, .056), (0, .052, .040)], [.037, .031], [.037, .031], X, DARK, T, 9, cap1=True); q < 2 and m.tube([(0, .014, .035), (0, -.012, .025), (0, -.012, -.025), (0, .014, -.035)], .006, .006, X, WOOD, T, 5)
    elif n == 'staff': rod((0, 0, -1.10), (0, 0, .55), .016)
    elif n == 'rope': m.tube([(0, 0, -.9), (0, 0, -.3), (0, 0, .5), (0, 0, 1.7)], .013, .013, X, ROPE, T, 6)
    elif n == 'ropel': pass
    elif n == 'saw': pass
    elif n == 'book': bd = one(TOOLL); m.box((0, .0, 0), (.16, .045, .21), LEATHER, bd); m.box((.004, .0, 0), (.158, .034, .200), PAPER, bd)
    elif n == 'basket': # hangs on the left forearm, y up, origin = handle top
        bd = one(TOOLL); m.lathe([(.10, -.30), (.128, -.29), (.150, -.20), (.158, -.155), (.150, -.155), (.142, -.20)], STRAW, bd, 12, (0, 0, 0), (.85, 1.1), cap0=True, wave=(12, .02)); m.lathe([(.142, -.185), (.09, -.150), (.003, -.135)], C, bd, 10, (0, 0, 0), (.85, 1.1), wave=(5, .12)); q < 3 and m.tube([(0, -.16, -.168), (0, -.05, -.125), (0, .0, 0), (0, -.05, .125), (0, -.16, .168)], .009, .007, X, STRAW, bd, 5, tint=.85)
    elif n == 'fishbasket': bd = one(LOAD); m.lathe([(.14, -.10), (.19, -.09), (.225, .06), (.235, .10), (.22, .10), (.21, .05)], STRAW, bd, 14, (0, 0, 0), (1, .72), cap0=True, wave=(16, .02)); m.lathe([(.21, .06), (.12, .115), (.003, .125)], METAL, bd, 12, (0, 0, 0), (1, .72), wave=(7, .16), tint=.9)
    elif n == 'crate': bd = one(LOAD); m.box((0, .02, 0), (.40, .24, .28), WOOD, bd); [m.box((k * .15, .02, 0), (.045, .26, .30), WOOD, bd, .75) for k in (-1, 1)] if q < 3 else None
    elif n == 'barrel': bd = one(LOAD); [m.tube([(k, 0, 0) for k in (-.24, -.12, 0, .12, .24)], [.125, .152, .160, .152, .125], [.125, .152, .160, .152, .125], (0, 1, 0), WOOD, bd, 12, cap0=True, cap1=True)]; [m.tube([(k - .012, 0, 0), (k + .012, 0, 0)], r, r, (0, 1, 0), METAL, bd, 12, tint=.6, rows=2) for k, r in ((-.17, .147), (.17, .147), (-.07, .160), (.07, .160)) if q < 2]
    elif n == 'sack': bd = one(CHEST); m.tube([(.02, 1.44, -.36), (.06, 1.52, -.27), (.13, 1.585, -.05), (.15, 1.56, .14), (.15, 1.47, .26), (.15, 1.43, .30)], [.05, .13, .150, .145, .10, .03], [.04, .10, .118, .110, .08, .03], X, STRAW, bd, 10, tint=(1.0, .95, .86), cap0=.3, cap1=.3)
    return m
PROPS = ['halberd', 'sword', 'hammer', 'broom', 'oar', 'rod', 'mug', 'staff', 'rope', 'book', 'basket', 'fishbasket', 'crate', 'barrel', 'sack']
S1 = dict(top='shirt', legs='bare', sl='loose')
OUT = {
 'sailor': [dict(S1, hat='cap', hair='short', beard='full', head='man', sl='rolled', belt=1), dict(S1, hat='band', hair='bob', head='lean', kerchief=C), dict(S1, top='jerkin', hat='cap', hair='bob', beard='mous', head='broad'), dict(S1, hair='short', beard='goat', head='lean', sash=C, sl='rolled')],
 'captain': [dict(top='doublet', sl='puff', legs='boots', hat='captain', hair='bob', beard='full', head='man', sword=1, rich=1, coat=dict(c=C, hem=.52, w=.27, trim=GOLD, tw=.012, open=30))],
 'captain_f': [dict(sex='f', top='doublet', sl='puff', legs='boots', hat='captain', hair='long', head='woman', sword=1, rich=1, coat=dict(c=C, hem=.52, w=.27, trim=GOLD, tw=.012, open=30))],
 'merchant': [dict(top='robe', w=.27, hem=.10, belly=.045, sl='wide', slc=C, coat=dict(c=C, hem=.12, w=.33, open=24, tw=.036), hat='flat', hair='bob', beard='full', head='broad', chain=1), dict(top='doublet', sl='wide', slc=C, legs='hose', coat=dict(c=C, hem=.40, w=.29, open=28, tw=.034), hat='flat', hair='bob', head='man'), dict(top='robe', w=.27, hem=.10, belly=.02, sl='wide', slc=C, coat=dict(c=C, hem=.12, w=.32, open=22, tw=.034), hat='flat', hair='ring', beard='long', head='old')],
 'noble': [dict(top='doublet', sl='puff', legs='trunk', hat='beret', hair='bob', beard='full', head='lean', chain=1, sword=1, rich=1, cloak=dict(c=C, hem=.62, open=70)), dict(top='doublet', sl='puff', legs='trunk', hat='beret', hair='bob', beard='goat', head='man', chain=1, rich=1, coat=dict(c=C, hem=.55, w=.30, open=30, tw=.04))],
 'lady': [dict(sex='f', top='bodice', sl='puff', hat='coif', hair='bun', head='woman', chain=1, w=.42), dict(sex='f', top='bodice', sl='wide', slc=A, hat='beret', hair='bun', head='woman2', chain=1, w=.42)],
 'guard': [dict(top='plate', sl='plate', legs='hose', hat='morion', hair='short', beard='mous', head='man'), dict(top='plate', sl='plate', legs='boots', hat='morion', hair='short', beard='full', head='broad'), dict(top='plate', sl='puff', legs='trunk', hat='morion', head='lean')],
 'priest': [dict(top='robe', sl='wide', hat='biretta', hair='short', head='old', cross=1, w=.30), dict(top='robe', sl='tight', hair='ring', beard='mous', head='man', stole=GOLD, cross=1, w=.30)],
 'monk': [dict(top='robe', sl='wide', hat='hood', hair='ring', head='man', rope=1), dict(top='robe', sl='wide', hat='hood', hair='ring', beard='long', head='old', rope=1, scap=B, belly=.03)],
 'imam': [dict(top='robe', sl='wide', slc=C, coat=dict(c=C, hem=.10, w=.32, open=20, trim=C, tw=.014, collar=0), hat='turban', beard='long', head='old', sash=B, w=.28), dict(top='robe', sl='wide', slc=C, coat=dict(c=C, hem=.10, w=.32, open=20, trim=C, tw=.014, collar=0), hat='turban', beard='full', head='man', sash=B, w=.28)],
 'scholar': [dict(top='robe', sl='wide', slc=C, coat=dict(c=C, hem=.10, w=.31, open=22, trim=B, tw=.03), hat='skull', hair='bob', beard='long', head='old', w=.27), dict(top='robe', sl='wide', slc=C, coat=dict(c=C, hem=.10, w=.31, open=22, trim=B, tw=.03), hat='flat', hair='bob', head='lean', w=.27)],
 'woman': [dict(sex='f', top='bodice', sl='loose', slc=LINEN, hat='coif', hair='bun', head='woman', apron=LINEN, bib=0, ahem=.25), dict(sex='f', top='bodice', sl='rolled', slc=LINEN, hat='scarf', head='woman2', apron=C, bib=0, ahem=.30), dict(sex='f', top='bodice', sl='tight', slc=A, hat='scarf', head='woman', kerchief=LINEN), dict(sex='f', top='bodice', sl='loose', slc=LINEN, hair='long', head='woman2')],
 'worker': [dict(top='shirt', sl='rolled', legs='slops', apron=LEATHER, hat='band', hair='short', beard='full', head='broad', ahem=.55), dict(top='shirt', sl='rolled', legs='slops', apron=C, hat='felt', hair='short', head='man', ahem=.58), dict(top='shirt', sl='rolled', legs='hose', apron=LINEN, hair='short', beard='mous', head='man', bib=0, belly=.04, ahem=.55)],
 'porter': [dict(top='shirt', sl='rolled', legs='slops', hat='band', hair='short', beard='goat', head='broad', sash=C), dict(top='jerkin', sl='skin', legs='bare', hat='skull', hair='short', head='man')],
 'fisherman': [dict(top='shirt', sl='rolled', legs='bare', hat='wide', hair='short', beard='full', head='old'), dict(top='jerkin', sl='loose', legs='bare', hat='cap', beard='long', hair='bob', head='old')],
 'carpenter': [dict(top='jerkin', sl='rolled', legs='slops', hat='felt', hair='bob', beard='full', head='man', apron=LEATHER, bib=0, ahem=.62), dict(top='shirt', sl='rolled', legs='hose', hat='skull', hair='bob', head='lean', apron=LEATHER, ahem=.60)],
 'maghrebi': [dict(top='robe', sl='wide', w=.28, hem=.16, hat='turban', beard='full', head='lean', cloak=dict(c=C, hem=.25, open=52)), dict(top='robe', sl='wide', w=.27, hem=.22, hat='skull', beard='goat', head='man', sash=C, hair='short'), dict(top='shirt', sl='loose', legs='baggy', hat='turban', beard='mous', head='broad', sash=C)],
 'maghrebi_f': [dict(sex='f', top='robe', sl='wide', w=.33, hem=.08, hat='veil', head='woman', sash=C), dict(sex='f', top='robe', sl='wide', w=.33, hem=.10, hat='scarf', head='woman2', sash=B)],
 'ottoman': [dict(top='shirt', sl='loose', legs='baggy', hat='fez', beard='mous', head='man', sash=C, coat=dict(c=C, hem=.50, w=.27, open=34, trim=GOLD, tw=.010, collar=0)), dict(top='robe', sl='tight', w=.28, hem=.12, hat='turban', beard='full', head='broad', sash=B, coat=dict(c=C, hem=.12, w=.32, open=24, trim=FUR, tw=.026)), dict(top='shirt', sl='loose', legs='baggy', hat='turban', beard='goat', head='lean', sash=B)],
 'northern': [dict(top='doublet', sl='tight', legs='boots', hat='fur', hair='bob', beard='full', head='broad', cloak=dict(c=C, hem=.42, open=58)), dict(top='robe', sl='wide', slc=C, w=.28, hem=.30, legs='boots', nopelvis=1, hat='fur', hair='bob', beard='long', head='old', coat=dict(c=C, hem=.34, w=.31, open=24, tw=.045)), dict(top='jerkin', sl='tight', legs='boots', hat='cap', hair='bob', beard='mous', head='man', kerchief=B)],
 'northern_f': [dict(sex='f', top='bodice', sl='tight', slc=A, hat='scarf', head='woman', apron=LINEN, bib=0, ahem=.22, cloak=dict(c=C, hem=.45, open=72)), dict(sex='f', top='bodice', sl='tight', slc=A, hat='coif', hair='bun', head='woman2', kerchief=C, apron=C, bib=0, ahem=.25)],
 'child': [dict(top='shirt', sl='rolled', legs='bare', hair='short', head='child'), dict(top='jerkin', sl='loose', legs='hose', hair='bob', hat='cap', head='child'), dict(top='shirt', sl='loose', legs='slops', hair='bob', head='child')],
 'girl': [dict(sex='f', top='bodice', sl='loose', slc=LINEN, hat='coif', hair='bun', head='child', hem=.16, w=.33), dict(sex='f', top='bodice', sl='loose', slc=LINEN, hair='long', head='child', hem=.18, w=.33, apron=LINEN, bib=0, ahem=.35)],
 'pirate': [dict(top='shirt', sl='loose', legs='boots', hat='band', hair='bob', beard='full', head='lean', sash=C, eyepatch=1), dict(top='jerkin', sl='rolled', legs='bare', hat='band', hair='short', beard='goat', head='broad', sword=1), dict(top='shirt', sl='rolled', legs='boots', hat='felt', hair='long', beard='mous', head='man', sash=C, sword=1, coat=dict(c=C, hem=.55, w=.27, open=38, trim=DARK, tw=.012))]}
CLR = {SKIN: (.78, .56, .43), HAIR: (.20, .12, .07), A: (.62, .55, .42), B: (.35, .22, .18), C: (.20, .28, .38), LEATHER: (.30, .19, .11), METAL: (.6, .62, .65), LINEN: (.85, .81, .72), GOLD: (.75, .55, .2), DARK: (.06, .05, .05), FACE: (.78, .56, .43), WOOD: (.45, .31, .19), FUR: (.33, .24, .17), STRAW: (.72, .58, .32), ROPE: (.55, .45, .30), PAPER: (.9, .85, .7)}
def main():
    a = sys.argv[sys.argv.index('--') + 1:]; only = a[2].split(',') if len(a) > 2 else None; items = [(f'{k}#{i}', o, None) for k, v in OUT.items() for i, o in enumerate(v)] + [('@' + p, None, p) for p in PROPS]; items = [t for t in items if not only or t[0].split('#')[0] in only]; VB = []; IB = []; base = 0; start = 0; info = []; show = []
    for name, o, p in items:
        ranges = []; rep = []
        for q in range(4):
            m = build(o, q) if o else prop(p, q); P, N, Cc, U, Bn, F, ao, _ = m.ao((40, 32, 20, 12)[q]); n = len(P); d = np.zeros(n, dtype=[('p', '<u2', 4), ('n', 'i1', 4), ('c', 'u1', 4), ('u', '<f2', 2), ('b', 'u1', 4)]); d['p'][:, :3] = np.round((P + 2) / 6 * 65535); d['n'][:, :3] = np.round(N * 127); d['c'][:, :3] = np.clip(np.round(Cc * 128), 0, 255); d['c'][:, 3] = np.clip(np.round(ao * 255), 0, 255); d['u'] = U; d['b'][:, :2] = Bn[:, :2]; d['b'][:, 2] = np.round(Bn[:, 2] * 255); d['b'][:, 3] = Bn[:, 3]
            VB.append(d.tobytes()); IB.append((F + 0).astype('<u4').tobytes()); ranges += [start, F.size, base]; start += F.size; base += n; rep.append(len(F)); q == int(os.environ.get('SHOWQ', '1')) and show.append((name, P, F, Cc, ao, Bn[:, 3]))
        info.append({'name': name, 'r': ranges}); print(name, rep)
    if not only:
        J = json.dumps({'items': info}).encode(); raw = struct.pack('<4sIII', b'PPL1', base, start, len(J)) + J + b''.join(VB) + b''.join(IB); co = zlib.compressobj(9, zlib.DEFLATED, -15); open(a[0] + '/people.bytes', 'wb').write(co.compress(raw) + co.flush()); print('verts', base, 'tris', start // 3, 'raw MB', len(raw) / 1e6, 'file MB', os.path.getsize(a[0] + '/people.bytes') / 1e6)
    if len(a) > 1 and a[1] != '-': preview(a[1], show)
def preview(path, show):
    import bpy
    for ob in list(bpy.data.objects): bpy.data.objects.remove(ob, do_unlink=True)
    per = int(os.environ.get('PER', '12'))
    for i, (n, P, F, c, ao, sl) in enumerate(show):
        for back in (0, 1) if os.environ.get('BACK') else (0,):
            q = P.copy(); s = -1 if back else 1; x = (i % per) * 1.0 * (2 if os.environ.get('BACK') else 1) + back; z = -(i // per) * 2.2; me = bpy.data.meshes.new(n); me.from_pydata([(-(p[0] * s + x), -(p[2] * s), p[1] + z) for p in q], [], F[:, ::1].tolist()); ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); rgb = np.array([CLR[int(k)] for k in sl]) * c * ao[:, None]; ca.data.foreach_set('color', np.hstack([np.clip(rgb, 0, 1), np.ones((len(rgb), 1))]).ravel()); me.shade_smooth(); ob = bpy.data.objects.new(n, me); bpy.context.scene.collection.objects.link(ob)
    k = min(per, len(show)) * (2 if os.environ.get('BACK') else 1); R = (len(show) - 1) // per + 1; W = k * 1.0 + .3; Hh = R * 2.2; sc = bpy.context.scene; cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); sc.collection.objects.link(cam); cam.data.type = 'ORTHO'; e = [float(t) for t in os.environ.get('ZOOM', '0,0,0,1').split(',')]; cam.location = (-((k - 1) / 2.0 + e[0]), -20, 1.95 - Hh / 2 + e[1]); cam.rotation_euler = (PI / 2, 0, 0)
    if os.environ.get('SIDE'): cam.location = (-20, 0, .9 + e[1]); cam.rotation_euler = (PI / 2, 0, -PI / 2)
    px = 1700; cam.data.ortho_scale = max(W, Hh) * e[3]; sc.camera = cam; sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'VERTEX'; sh.show_shadows = False; sh.show_cavity = False; sc.render.resolution_x = px if W >= Hh else int(px * W / Hh); sc.render.resolution_y = int(px * Hh / W) if W >= Hh else px; sc.render.filepath = path; sc.view_settings.view_transform = 'Standard'; bpy.ops.render.render(write_still=True)
main()
