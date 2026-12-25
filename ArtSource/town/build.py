"""vt.py blend town build.py <styles,comma> <what: all|house|civic|id,id> <mode: export|preview:file.png>"""
import sys, os, json, time, traceback
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from townlib import *
import specs, houses, meshkit
try: import civic
except ImportError: civic = None
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', '..', 'Game', 'Assets', 'Voyage', 'Resources', 'Voyage', 'Kit')
def make(it, lod):
    s = it['style']; k = it['id'][len(s) + 1:]; b = B(lod, it['id'], k in ('harbor', 'guild', 'church', 'cathedral', 'palace', 'market', 'warehouse_2'))
    if k.startswith('house_'): i = int(k[6:]) - 1; houses.HOUSE[s](b, i, it['w'], it['d'], specs.FL[s][i])
    elif k.startswith('farm_'): i = int(k[5:]); houses.HOUSE[s](b, i + 2, it['w'], it['d'], i, True)
    else: civic.build(b, s, k, it['w'], it['d'], it['h'])
    return b
def main():
    a = args(); styles = a[0].split(','); what = a[1]; mode = a[2]; pre = {}; t0 = time.time()
    for s in styles:
        meta = {}; mf = os.path.join(HERE, 'meta', s + '.json')
        if os.path.exists(mf): meta = json.load(open(mf, encoding='utf-8'))
        for it in specs.items():
            k = it['id'][len(s) + 1:]
            if it['style'] != s: continue
            hs = k.startswith(('house', 'farm'))
            if not (what == 'all' or (what == 'house' and hs) or (what == 'civic' and not hs) or it['id'] in what.split(',') or k in what.split(',')): continue
            try: b = make(it, False); l = make(it, True)
            except Exception: print('FAIL', it['id'], traceback.format_exc()[-700:]); continue
            lo, hi = b.bounds(); print(it['id'], 'tris', b.tris(), 'lod', l.tris(), 'h %.1f' % hi.y if hasattr(hi, 'y') else 'h %.1f w %.1f..%.1f d %.1f..%.1f' % (hi[1], lo[0], hi[0], lo[2], hi[2]))
            if mode.startswith('preview'): pre[it['id']] = l if 'lod' in mode.split(':')[0] else b; continue
            far = k.startswith('far'); b.ao(3.0, 14 if b.tris() < 4000 else 9, .7); l.ao(3.0, 10, .7); name = it['id']
            export_all(os.path.join(OUT, name + '.fbx'), {name: b, name + '_lod1': l})
            it.update(h=round(hi[1], 2)); it['door'] = b.door or it['door']; it['sign'] = b.sign or [round(it['door'][0] + 1.3, 2), 3.1, it['door'][2] + .5]; it['lights'] = b.lights[:6]; it['spots'] = b.spots; it['tris'] = b.tris(); it['lod'] = l.tris(); meta[name] = {q: it[q] for q in ('h', 'door', 'sign', 'lights', 'spots', 'tris', 'lod')}
            json.dump(meta, open(mf, 'w', encoding='utf-8'), indent=0)
    if pre:
        size = (1600, 620) if len(pre) > 4 else (1400, 900); x = 0; eye = None
        a, b_ = mode.split(':', 1)[1], None; meshkit.preview(a, pre, size=size)
    print('done %.0f s' % (time.time() - t0))
main()
