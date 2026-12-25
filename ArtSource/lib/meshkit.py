"""Mesh building helper for every model of the game (Blender 5, headless).
FRAME: you write coordinates in the UNITY model frame: x right, y up, z towards the front. The export converts them. Metres.
FACES: list the corners COUNTER-CLOCKWISE as seen from outside. Pass out=(x,y,z) (a rough outward direction) and the order is fixed for you.
UV0 = metres (computed for you), UV1.x = texture layer, vertex colour rgb = tint in linear 0..1 (0.5 = unchanged), alpha = openness (1 open, 0 dark corner).
Layers: 0 roof tiles 1 slate 2 thatch 3 rough white plaster 4 plastered stone 5 painted plaster 6 cobble 7 medieval blocks 8 castle stone 9 white sandstone 10 brick 11 weathered brown planks 12 brown planks
13 old planks 14 grey planks 15 sand 16 grass rock 17 grass 18 dry grass 19 rock 20 snow 21 forest floor 22 linen 23 bark 24 window glass(glows at night) 25 plain paint 26 iron 27 brass 28 rope 29 leather 30 skin
usage:  import sys; sys.path.insert(0, '<repo>/ArtSource/lib'); from meshkit import *
        m = MK(); m.box((0,1,0),(4,2,6),3); m.export('C:/.../name.fbx', 'name')      # several objects: export_all(path, {'name': m, 'name_lod1': m2})"""
import bpy, math, random
from mathutils import Vector as Vec, Matrix, bvhtree
W = (0.5, 0.5, 0.5)
def V(*a): return Vec(a[0]) if len(a) == 1 else Vec(a)
def rotY(deg, at=(0, 0, 0)):
    """Turn around the vertical axis like Unity's yaw: +90 turns the front (z) to the right (x)."""
    a = math.radians(deg); c, s = math.cos(a), math.sin(a); return Matrix.Translation(V(at)) @ Matrix(((c, 0, s, 0), (0, 1, 0, 0), (-s, 0, c, 0), (0, 0, 0, 1)))
def move(x, y, z): return Matrix.Translation((x, y, z))
def scale(x, y, z): return Matrix.Diagonal((x, y, z, 1))
class MK:
    def __init__(s): s.v = []; s.f = []; s.uv = []; s.lay = []; s.col = []; s.sm = []; s.M = [Matrix.Identity(4)]
    # --- transform stack: with m.at(move(1,0,0) @ rotY(90)): ...
    class _T:
        def __init__(s, m, t): s.m = m; s.t = t
        def __enter__(s): s.m.M.append(s.m.M[-1] @ s.t); return s.m
        def __exit__(s, *a): s.m.M.pop()
    def at(s, t): return MK._T(s, t)
    # --- faces
    def poly(s, pts, layer=3, tint=W, out=None, mask=1.0, uv=None, smooth=False, flip=False):
        """One flat polygon. mask: number or one per corner. uv: list of (u,v) in metres or None for automatic."""
        P = [s.M[-1] @ V(p) for p in pts]; mk = list(mask) if hasattr(mask, '__len__') else [mask] * len(P); n = Vec((0, 0, 0))
        for i in range(len(P)): n += (P[i] - P[0]).cross(P[(i + 1) % len(P)] - P[0])
        n = -n  # left-handed numbers: counter-clockwise from outside gives the outward side with a minus
        if n.length < 1e-9: return
        n.normalize(); turn = flip
        if out is not None and n.dot(s.M[-1].to_3x3() @ V(out)) < 0: turn = not turn; n = -n
        if uv is None:
            up = Vec((0, 1, 0)) if abs(n.y) < 0.92 else Vec((0, 0, 1)); r = up.cross(n); r.normalize(); q = n.cross(r); uv = [(p.dot(r), p.dot(q)) for p in P]
        if turn: P = P[::-1]; uv = list(uv)[::-1]; mk = mk[::-1]
        a = len(s.v); s.v += P; s.f.append(list(range(a, a + len(P)))); s.uv.append(list(uv)); s.lay.append(layer); s.col.append([(*tint, k) for k in mk]); s.sm.append(smooth)
    def quad(s, a, b, c, d, layer=3, tint=W, out=None, mask=1.0, uv=None, smooth=False): s.poly((a, b, c, d), layer, tint, out, mask, uv, smooth)
    def box(s, c, size, layer=3, tint=W, faces='xXyYzZ', mask=1.0, low=None):
        """Box by centre and size. faces: which sides (small letter = negative side). low = mask of the lower corners (dirt near the ground)."""
        x, y, z = (V(size) / 2); cx, cy, cz = c; lo = mask if low is None else low
        def p(i, j, k): return (cx + i * x, cy + j * y, cz + k * z)
        for f, q, o in (('x', (p(-1, -1, 1), p(-1, -1, -1), p(-1, 1, -1), p(-1, 1, 1)), (-1, 0, 0)), ('X', (p(1, -1, -1), p(1, -1, 1), p(1, 1, 1), p(1, 1, -1)), (1, 0, 0)), ('z', (p(1, -1, -1), p(-1, -1, -1), p(-1, 1, -1), p(1, 1, -1)), (0, 0, -1)), ('Z', (p(-1, -1, 1), p(1, -1, 1), p(1, 1, 1), p(-1, 1, 1)), (0, 0, 1))):
            if f in faces: s.poly(q, layer, tint, o, (lo, lo, mask, mask))
        if 'Y' in faces: s.poly((p(-1, 1, -1), p(1, 1, -1), p(1, 1, 1), p(-1, 1, 1)), layer, tint, (0, 1, 0), mask)
        if 'y' in faces: s.poly((p(-1, -1, -1), p(1, -1, -1), p(1, -1, 1), p(-1, -1, 1)), layer, tint, (0, -1, 0), lo)
    def beam(s, a, b, w=0.2, h=None, layer=12, tint=W, up=(0, 1, 0), mask=1.0):
        """Square timber from a to b."""
        a, b = V(a), V(b); d = b - a; L = d.length
        if L < 1e-6: return
        d.normalize(); r = V(up).cross(d)
        if r.length < 1e-3: r = Vec((1, 0, 0)).cross(d)
        r.normalize(); u = d.cross(r); s.loft([[p + r * (i * w / 2) + u * (j * (h or w) / 2) for i, j in ((-1, -1), (1, -1), (1, 1), (-1, 1))] for p in (a, b)], layer, tint, caps=True, smooth=False, mask=mask)
    def loft(s, rings, layer=3, tint=W, closed=True, caps=False, smooth=True, mask=1.0, inside=False, tint_fn=None):
        """Skin over rings of equal length (each a list of points). Faces point away from the middle unless inside=True. tint_fn(ring, i) -> (r,g,b)."""
        n = len(rings[0]); R = [[V(p) for p in r] for r in rings]; vl = [0.0]
        for k in range(1, len(R)): vl.append(vl[-1] + max(1e-4, sum((R[k][i] - R[k - 1][i]).length for i in range(n)) / n))
        ul = []
        for r in R:
            q = [0.0]
            for i in range(n if closed else n - 1): q.append(q[-1] + (r[(i + 1) % n] - r[i]).length)
            ul.append(q)
        cen = [sum(r, Vec((0, 0, 0))) / n for r in R]
        for k in range(len(R) - 1):
            for i in range(n if closed else n - 1):
                j = (i + 1) % n; c = (cen[k] + cen[k + 1]) / 2; m = (R[k][i] + R[k][j] + R[k + 1][i] + R[k + 1][j]) / 4; o = m - c; o = -o if inside else o; t = tint_fn(k, i) if tint_fn else tint
                s.poly((R[k][i], R[k][j], R[k + 1][j], R[k + 1][i]), layer, t, o if o.length > 1e-5 else None, mask, [(ul[k][i], vl[k]), (ul[k][i + 1], vl[k]), (ul[k + 1][i + 1], vl[k + 1]), (ul[k + 1][i], vl[k + 1])], smooth)
        if caps:
            for r, q in ((R[0], R[1]), (R[-1], R[-2])): s.poly(r, layer, tint, (sum(r, Vec((0, 0, 0))) - sum(q, Vec((0, 0, 0)))) / n, mask)
    def cyl(s, base, r0, r1, h, n=10, layer=12, tint=W, caps=True, axis=(0, 1, 0), smooth=True, mask=1.0):
        a = V(axis).normalized(); r = a.orthogonal().normalized(); u = a.cross(r); b = V(base); s.loft([[b + a * y + (r * math.cos(2 * math.pi * i / n) + u * math.sin(2 * math.pi * i / n)) * max(q, 1e-3) for i in range(n)] for y, q in ((0, r0), (h, r1))], layer, tint, caps=caps, smooth=smooth, mask=mask)
    def lathe(s, prof, n=12, layer=3, tint=W, at=(0, 0, 0), smooth=True, mask=1.0):
        """Turned shape: prof = [(radius, y), ...] from bottom to top (domes, barrels, balusters)."""
        b = V(at); s.loft([[b + Vec((max(r, 1e-3) * math.cos(2 * math.pi * i / n), y, max(r, 1e-3) * math.sin(2 * math.pi * i / n))) for i in range(n)] for r, y in prof], layer, tint, smooth=smooth, mask=mask, caps=True)
    def tube(s, path, r=0.03, n=5, layer=28, tint=W, r_end=None, smooth=True, mask=1.0, caps=False):
        """Rope, spar or pipe along points."""
        P = [V(p) for p in path]; rings = []; prev = None
        for i, p in enumerate(P):
            d = (P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]).normalized(); x = prev - d * prev.dot(d) if prev else d.orthogonal(); x.normalize(); prev = x; y = d.cross(x); q = r if r_end is None else r + (r_end - r) * i / max(1, len(P) - 1)
            rings.append([p + (x * math.cos(2 * math.pi * k / n) + y * math.sin(2 * math.pi * k / n)) * q for k in range(n)])
        s.loft(rings, layer, tint, smooth=smooth, mask=mask, caps=caps)
    # --- buildings
    def wall(s, a, b, h, layer=3, tint=W, holes=(), y=0.0, depth=0.18, trim=9, trim_tint=W, low=0.55):
        """Wall from a=(x,z) to b=(x,z); outside is on the RIGHT hand when walking from a to b, seen from above with x right and z up on the paper. holes: dicts
        u (centre along the wall, m), v (bottom above y), w, h, kind: 'window' 'door' 'arch' 'open' 'shutter', optional: trim (bool), door_tint, shutter_tint, balcony (bool), lit (0..1)."""
        A, B = Vec((a[0], y, a[1])), Vec((b[0], y, b[1])); d = B - A; L = d.length; d.normalize(); up = Vec((0, 1, 0)); o = Vec((d.z, 0, -d.x)); H = sorted(holes, key=lambda k: k['u'])
        us = sorted({0.0, L, *[max(0, k['u'] - k['w'] / 2) for k in H], *[min(L, k['u'] + k['w'] / 2) for k in H]}); vs = sorted({0.0, h, *[k['v'] for k in H], *[min(h, k['v'] + k['h']) for k in H]}); P = lambda u, v, q=0.0: A + d * u + up * v + o * q; mk = lambda v: min(1, low + v / 1.6 * (1 - low))
        for i in range(len(us) - 1):
            for j in range(len(vs) - 1):
                u0, u1, v0, v1 = us[i], us[i + 1], vs[j], vs[j + 1]; cu, cv = (u0 + u1) / 2, (v0 + v1) / 2
                if any(abs(cu - k['u']) < k['w'] / 2 and k['v'] < cv < k['v'] + k['h'] for k in H): continue
                s.quad(P(u0, v0), P(u1, v0), P(u1, v1), P(u0, v1), layer, tint, o, (mk(v0), mk(v0), mk(v1), mk(v1)), [(u0, v0 + y), (u1, v0 + y), (u1, v1 + y), (u0, v1 + y)])
        for k in H:
            u0, u1, v0, v1 = k['u'] - k['w'] / 2, k['u'] + k['w'] / 2, k['v'], k['v'] + k['h']; kind = k.get('kind', 'window'); D = -depth
            for q, n in (((P(u0, v0), P(u0, v0, D), P(u0, v1, D), P(u0, v1)), d), ((P(u1, v0), P(u1, v0, D), P(u1, v1, D), P(u1, v1)), -d), ((P(u0, v1), P(u1, v1), P(u1, v1, D), P(u0, v1, D)), -up), ((P(u0, v0), P(u1, v0), P(u1, v0, D), P(u0, v0, D)), up)): s.poly(q, layer, tint, n, 0.6)
            if kind in ('window', 'shutter'):
                lit = 1.0 if k.get('lit', 1) else 0.2; s.quad(P(u0, v0, D), P(u1, v0, D), P(u1, v1, D), P(u0, v1, D), 24, W, o, lit); c = k.get('frame_tint', (0.35, 0.27, 0.2)); t = 0.05
                s.beam(P((u0 + u1) / 2, v0, D + .03), P((u0 + u1) / 2, v1, D + .03), t, t, 25, c); s.beam(P(u0, (v0 + v1) / 2, D + .03), P(u1, (v0 + v1) / 2, D + .03), t, t, 25, c)
                if kind == 'shutter':
                    st = k.get('shutter_tint', (0.2, 0.33, 0.25)); w = (u1 - u0) / 2
                    for q in (u0 - w / 2 - .02, u1 + w / 2 + .02): s.poly((P(q - w / 2, v0, .05), P(q + w / 2, v0, .05), P(q + w / 2, v1, .05), P(q - w / 2, v1, .05)), 12, st, o); s.poly((P(q - w / 2, v0, .05), P(q - w / 2, v0), P(q - w / 2, v1), P(q - w / 2, v1, .05)), 12, st, -d); s.poly((P(q + w / 2, v0, .05), P(q + w / 2, v0), P(q + w / 2, v1), P(q + w / 2, v1, .05)), 12, st, d)
            elif kind == 'door': s.quad(P(u0, v0, D), P(u1, v0, D), P(u1, v1, D), P(u0, v1, D), 12, k.get('door_tint', (0.42, 0.33, 0.25)), o, 0.85)
            elif kind == 'arch':
                n = 6; r = (u1 - u0) / 2; top = v1 - r
                for i in range(n):
                    a0, a1 = math.pi * i / n, math.pi * (i + 1) / n; q0, q1 = P(k['u'] - r * math.cos(a0), top + r * math.sin(a0)), P(k['u'] - r * math.cos(a1), top + r * math.sin(a1)); side = u0 if i < n / 2 else u1; s.poly((q0, q1, P(side, v1)), layer, tint, o, 0.9); s.quad(q0, q1, q1 + o * D, q0 + o * D, layer, tint, (P(k['u'], top) - (q0 + q1) / 2), 0.5)
                    if i == n // 2 - 1: s.poly((q1, P(u1, v1), P(u0, v1)), layer, tint, o, 0.9)
                if k.get('back', True): s.quad(P(u0, v0, D), P(u1, v0, D), P(u1, v1, D), P(u0, v1, D), 12, k.get('door_tint', (0.30, 0.24, 0.19)), o, 0.45)
            if trim is not None and k.get('trim', kind != 'open'):
                t = 0.13; z = 0.045
                for q0, q1 in ((P(u0 - t / 2, v0, z / 2), P(u0 - t / 2, v1, z / 2)), (P(u1 + t / 2, v0, z / 2), P(u1 + t / 2, v1, z / 2)), (P(u0 - t, v1 + t / 2, z / 2), P(u1 + t, v1 + t / 2, z / 2))) if kind != 'arch' else (): s.beam(q0, q1, t, z, trim, trim_tint, o)
                if kind in ('window', 'shutter'): s.beam(P(u0 - .18, v0 - .05, .06), P(u1 + .18, v0 - .05, .06), .1, .16, trim, trim_tint, up)
            if k.get('balcony'):
                w2 = (u1 - u0) / 2 + .45; s.box(P(k['u'], v0 - .08, .42), V(abs(d.x) * w2 * 2 + abs(o.x) * .85, .14, abs(d.z) * w2 * 2 + abs(o.z) * .85), 9, W)
                for i in range(int(w2 * 2 / .22) + 1): u = k['u'] - w2 + .05 + i * .22; s.beam(P(u, v0, .8), P(u, v0 + .95, .8), .03, .03, 26)
                s.beam(P(k['u'] - w2, v0 + .97, .8), P(k['u'] + w2, v0 + .97, .8), .06, .06, 26)
    def gable(s, x0, z0, x1, z1, y, h, over=0.35, layer=0, tint=W, wall_layer=3, wall_tint=W, thick=0.14, axis='x', ends=True):
        """Gable roof over a rectangle. axis = direction of the ridge."""
        if axis == 'z':
            with s.at(rotY(90)): s.gable(-z1, x0, -z0, x1, y, h, over, layer, tint, wall_layer, wall_tint, thick, 'x', ends)
            return
        zm = (z0 + z1) / 2; k = h / (zm - z0); a, b = x0 - over, x1 + over; e = y - over * k
        for sg, z in ((-1, z0 - over), (1, z1 + over)):
            s.quad((a, e, z), (b, e, z), (b, y + h, zm), (a, y + h, zm), layer, tint, (0, 1, sg)); s.quad((a, e - thick, z), (b, e - thick, z), (b, e, z), (a, e, z), layer, tint, (0, 0, sg), 0.6); s.quad((a, e - thick, z), (b, e - thick, z), (b, y + h - thick, zm), (a, y + h - thick, zm), 13, W, (0, -1, -sg), 0.35)
            for x, q in ((a, -1), (b, 1)): s.quad((x, e - thick, z), (x, e, z), (x, y + h, zm), (x, y + h - thick, zm), 13, W, (q, 0, 0), 0.7)
        s.beam((a, y + h + .03, zm), (b, y + h + .03, zm), .24, .14, layer, tint)
        if ends:
            for x, q in ((x0, -1), (x1, 1)): s.poly(((x, y, z0), (x, y, z1), (x, y + h, zm)), wall_layer, wall_tint, (q, 0, 0), 0.9)
    def hip(s, x0, z0, x1, z1, y, h, over=0.4, layer=0, tint=W, thick=0.14):
        x0 -= over; z0 -= over; x1 += over; z1 += over; w, d = x1 - x0, z1 - z0; i = min(w, d) / 2; xm, zm = (x0 + x1) / 2, (z0 + z1) / 2; r0, r1 = ((x0 + i, zm), (x1 - i, zm)) if w >= d else ((xm, z0 + i), (xm, z1 - i)); y0 = y - over * h / i; T = lambda p: (p[0], y + h, p[1])
        for q, o in ((((x0, y0, z0), (x1, y0, z0), T(r1), T(r0)) if w >= d else ((x0, y0, z0), (x1, y0, z0), T(r0)), (0, 1, -1)), (((x0, y0, z1), (x1, y0, z1), T(r1), T(r0)) if w >= d else ((x0, y0, z1), (x1, y0, z1), T(r1)), (0, 1, 1)), (((x0, y0, z0), (x0, y0, z1), T(r0)) if w >= d else ((x0, y0, z0), (x0, y0, z1), T(r1), T(r0)), (-1, 1, 0)), (((x1, y0, z0), (x1, y0, z1), T(r1)) if w >= d else ((x1, y0, z0), (x1, y0, z1), T(r1), T(r0)), (1, 1, 0))): s.poly(q, layer, tint, o)
        s.box((xm, y0 - thick / 2, zm), (w, thick, d), 13, W, 'xXyzZ', 0.6)
    # --- finishing
    def add(s, other, t=None):
        """Copies another MK in, moved by matrix t."""
        t = s.M[-1] @ (t or Matrix.Identity(4)); a = len(s.v); s.v += [t @ p for p in other.v]; s.f += [[i + a for i in f] for f in other.f]; s.uv += other.uv; s.lay += other.lay; s.col += other.col; s.sm += other.sm
    def ao(s, dist=3.0, rays=20, strength=0.75, ground=True, seed=1):
        """Darkens corners: multiplies the mask by the share of open sky around every corner. Slow above 60k corners."""
        T = bvhtree.BVHTree.FromPolygons([tuple(p) for p in s.v], s.f); rnd = random.Random(seed); dirs = []
        while len(dirs) < rays:
            d = Vec((rnd.gauss(0, 1), rnd.gauss(0, 1), rnd.gauss(0, 1))); d.length > .1 and dirs.append(d.normalized())
        for k, f in enumerate(s.f):
            n = Vec((0, 0, 0)); P = [s.v[i] for i in f]; c = sum(P, Vec((0, 0, 0))) / len(P)
            for i in range(len(P)): n -= (P[i] - P[0]).cross(P[(i + 1) % len(P)] - P[0])
            if n.length < 1e-9: continue
            n.normalize(); out = []
            for i, p in enumerate(P):
                o = p + (c - p) * 0.08 + n * 0.03; hit = 0
                for d in dirs:
                    d = d if d.dot(n) > 0 else -d; r = T.ray_cast(o, d, dist); g = ground and d.y < 0 and o.y + d.y * dist < 0
                    if r[0] is not None or g: hit += 1
                q = s.col[k][i]; out.append((q[0], q[1], q[2], q[3] * (1 - strength * hit / rays)))
            s.col[k] = out
    def tris(s): return sum(len(f) - 2 for f in s.f)
    def bounds(s): return tuple(min(p[i] for p in s.v) for i in range(3)), tuple(max(p[i] for p in s.v) for i in range(3))
    def build(s, name, angle=38):
        me = bpy.data.meshes.new(name); me.from_pydata([(-p.x, -p.z, p.y) for p in s.v], [], s.f); u0 = me.uv_layers.new(name='UVMap'); u1 = me.uv_layers.new(name='Layer'); ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'CORNER'); i = 0
        for k, f in enumerate(s.f):
            for j in range(len(f)): u0.data[i].uv = s.uv[k][j]; u1.data[i].uv = (s.lay[k], 0); ca.data[i].color = s.col[k][j]; i += 1
        me.polygons.foreach_set('use_smooth', s.sm); import bmesh; b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=0.0008); bmesh.ops.triangulate(b, faces=[f for f in b.faces if len(f.verts) > 4]); b.to_mesh(me); b.free()
        me.set_sharp_from_angle(angle=math.radians(angle)); o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); return o
    def export(s, path, name=None): export_all(path, {name or 'mesh': s})
def clear():
    for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)
    for m in list(bpy.data.meshes): bpy.data.meshes.remove(m)
def empty(name, p, yaw=0):
    """Named point in the Unity frame (exported as an empty transform)."""
    o = bpy.data.objects.new(name, None); o.location = (-p[0], -p[2], p[1]); o.rotation_euler = (0, 0, -math.radians(yaw)); bpy.context.scene.collection.objects.link(o); return o
def export_all(path, parts, points=None):
    """parts: {object name: MK}; points: {name: (x,y,z) or (x,y,z,yaw)}"""
    clear(); [m.build(n) for n, m in parts.items()]; [empty(n, p[:3], p[3] if len(p) > 3 else 0) for n, p in (points or {}).items()]
    bpy.ops.export_scene.fbx(filepath=path, use_selection=False, apply_scale_options='FBX_SCALE_ALL', axis_forward='-Z', axis_up='Y', bake_space_transform=True, object_types={'MESH', 'EMPTY'}, mesh_smooth_type='OFF', colors_type='LINEAR', add_leaf_bones=False, bake_anim=False)
LAYER_RGB = {0: (.55, .27, .18), 1: (.3, .32, .36), 2: (.55, .45, .25), 3: (.82, .79, .72), 4: (.66, .6, .52), 5: (.8, .72, .55), 6: (.4, .38, .35), 7: (.5, .47, .42), 8: (.48, .45, .4), 9: (.78, .72, .6), 10: (.5, .25, .18), 11: (.36, .26, .18), 12: (.4, .27, .17), 13: (.42, .33, .24), 14: (.45, .43, .4), 15: (.76, .66, .48), 16: (.35, .38, .22), 17: (.22, .35, .12), 18: (.5, .45, .25), 19: (.4, .37, .34), 20: (.9, .92, .95), 21: (.25, .2, .12), 22: (.82, .77, .66), 23: (.3, .22, .15), 24: (.1, .14, .2), 26: (.15, .15, .16), 27: (.7, .5, .2), 28: (.5, .4, .25), 29: (.35, .2, .12), 30: (.75, .52, .4)}
def preview(path, parts, eye=None, look=None, size=(960, 640), spread=True):
    """Quick picture of models side by side (no textures, layer colours). parts: {name: MK}. eye/look in the Unity frame."""
    clear(); sc = bpy.context.scene; x = 0.0; hi = Vec((0, 0, 0)); lo = Vec((0, 0, 0))
    for n, m in parts.items():
        a, b = m.bounds(); q = MK(); dx = x - a[0] if spread else 0; q.add(m, move(dx, 0, 0)); q.col = [[(*[min(1, c[i] * 2 * LAYER_RGB.get(l, (.6, .6, .6))[i]) * (.35 + .65 * c[3]) for i in range(3)], 1) for c in cc] for cc, l in zip(q.col, q.lay)]; q.build(n); hi = Vec((max(hi.x, b[0] + dx), max(hi.y, b[1]), max(hi.z, b[2]))); lo = Vec((min(lo.x, a[0] + dx), min(lo.y, a[1]), min(lo.z, a[2]))); x += (b[0] - a[0]) * 1.12 + 1
    c = (hi + lo) / 2; r = (hi - lo).length; L = V(look) if look else c; E = V(eye) if eye else c + Vec((-.25, .42, 1.0)).normalized() * r * 1.05
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); sc.collection.objects.link(cam); T = lambda p: Vec((-p.x, -p.z, p.y)); cam.location = T(E); cam.rotation_euler = (T(L) - T(E)).to_track_quat('-Z', 'Y').to_euler(); cam.data.lens = 40; cam.data.clip_end = 5000; sc.camera = cam
    sc.render.engine = 'BLENDER_WORKBENCH'; sh = sc.display.shading; sh.light = 'STUDIO'; sh.color_type = 'VERTEX'; sh.show_shadows = True; sh.show_cavity = True; sc.display.shadow_shift = .1; sc.render.resolution_x, sc.render.resolution_y = size; sc.render.resolution_percentage = 100; sc.render.filepath = path; sc.render.image_settings.file_format = 'PNG'; sc.view_settings.view_transform = 'Standard'; bpy.ops.render.render(write_still=True)
def args(): import sys; return sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []
