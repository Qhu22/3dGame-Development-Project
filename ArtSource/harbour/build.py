"""vt.py blend harbour build.py <shots folder> <filter> [noexport]    filter: comma list of id prefixes. Writes fbx, meta.json, preview sheets."""
import sys, os, json, time, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from hk import *
import p_quay, p_props, p_big, p_land
import defs
OUT = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/').split('/ArtSource')[0] + '/Game/Assets/Voyage/Resources/Voyage/Harbour'; os.makedirs(OUT, exist_ok=True)
A = args(); shots = A[0]; flt = A[1].split(','); exp = 'noexport' not in A; ids = [r for r in defs.ROWS if any(r[0].startswith(f) for f in flt)]; metaf = os.path.dirname(os.path.abspath(__file__)) + '/meta.json'; done = {}; sheet = []
def make(id, l, land):
    Q.l = l; random.seed(zlib.crc32(id.encode())); m = MK(); REG[id](m) if REG[id].__code__.co_argcount == 1 else REG[id](m, id); return m
for r in ids:
    id = r[0]
    if id not in REG: print('MISSING', id); continue
    t0 = time.time(); land = r[1] == 'landmark'
    try: m = make(id, 0, land)
    except Exception as e: import traceback; print(traceback.format_exc()[-420:]); print('FAIL', id, e); continue
    tr = m.tris(); fr = r[1] in ('quay', 'steps', 'corner', 'ladder', 'lampwall') or r[6].get('place') == 'wall'; bad, where = seen(m, 1500, 3, fr); low = r[1] in ('boat', 'chain', 'pier', 'pierhead', 'quay', 'corner', 'steps', 'ladder', 'breakwater', 'mole', 'molehead') or r[6].get('place') in ('water', 'edge', 'wall')
    if exp: m.ao(7 if land else 1.6 if r[1] in ('prop', 'stall', 'cart', 'boat') else 3, 14 if land else 18, .7, not low)
    parts = {id: m}; t1 = 0
    if tr > 800:
        q = make(id, 1, land); t1 = q.tris(); bad1, w1 = seen(q, 600, 3, fr)
        if bad1 > .03: print('   lod1 back faces', id, round(bad1, 3), w1)
        if exp: q.ao(7 if land else 2.5, 8, .7, not low)
        parts[id + '_lod1'] = q
    b = m.bounds(); w, d, h = max(-b[0][0], b[1][0]) * 2, max(-b[0][2], b[1][2]) * 2, b[1][1]
    if r[1] in ('quay', 'corner', 'steps', 'pier', 'pierhead', 'ladder') : w, d, h = r[3], r[4], r[5]
    done[id] = dict(w=round(w, 2), d=round(d, 2), h=round(h, 2), low=round(b[0][1], 2), tris=tr, lod1=t1, back=round(bad, 4))
    if exp: export_all(f'{OUT}/{id}.fbx', parts)
    sheet.append((id, m)); print(f'{id:24s} tris {tr:6d} lod1 {t1:5d} size {w:.1f} x {d:.1f} x {h:.1f}  low {b[0][1]:.1f}  back {bad:.3f} {where if bad > .004 else ""}  {time.time() - t0:.1f}s', flush=True)
if exp:
    M = json.load(open(metaf, encoding='utf-8')) if os.path.exists(metaf) else {}; M.update(done); open(metaf, 'w', encoding='utf-8').write(json.dumps(M, indent=0))
def grid(name, items, cols):
    parts = {}; z = 0; i = 0
    while i < len(items):
        row = items[i:i + cols]; x = 0; dep = 0
        for id, m in row: a, b = m.bounds(); q = MK(); q.add(m, move(x - a[0], 0, z - a[2] if False else z - b[2])); x += b[0] - a[0] + max(.5, (b[0] - a[0]) * .1); person(q, x - .3, z - .3); x += .4; dep = max(dep, b[2] - a[2]); parts[id] = q
        z -= dep + max(1, dep * .25); i += cols
    preview(f'{shots}/{name}.png', parts, spread=False, size=(1500, 1000))
if 'nosheet' not in A:
    big = [s for s in sheet if s[0].startswith('landmark')]; small = [s for s in sheet if not s[0].startswith('landmark')]
    for k in range(0, len(small), 15): grid(f'h_{flt[0]}_{k // 15}', small[k:k + 15], 5)
    for k in range(0, len(big), 2): preview(f'{shots}/h_{big[k][0]}.png', dict(big[k:k + 2]), size=(1500, 900))
