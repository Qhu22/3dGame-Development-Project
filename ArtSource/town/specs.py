"""Ids and sizes of every building. The generator (build.py) replaces doors, signs, lamps and heights by the exact values of the models."""
import json, sys
STYLES = 'iberian italian french english hanse nordic maghreb ottoman aegean'.split()
W = [4.5, 5, 5.5, 6, 6.5, 7.5, 8, 9]                       # row houses 1..8
FL = dict(iberian=[3, 2, 4, 3, 2, 3, 2, 3], italian=[4, 3, 4, 5, 3, 4, 3, 4], french=[3, 3, 4, 3, 2, 3, 3, 3], english=[3, 2, 3, 3, 2, 3, 2, 3], hanse=[3, 3, 3, 4, 3, 3, 4, 3],
          nordic=[2, 2, 3, 2, 3, 2, 2, 3], maghreb=[2, 3, 2, 3, 2, 2, 3, 2], ottoman=[2, 3, 2, 3, 2, 2, 3, 3], aegean=[2, 2, 2, 1, 2, 2, 3, 2])
ROOF = dict(iberian=2.3, italian=1.8, french=5, english=4.4, hanse=5.5, nordic=4, maghreb=1.1, ottoman=1.8, aegean=1.0)
BIG = dict(market=('market', 16, 10, 9, 0), shipyard=('shipyard', 16, 24, 11, 0), tavern=('tavern', 9, 10, 11, 0), harbor=('harbor', 12, 10, 14, 0), guild=('guild', 11, 12, 15, 0), church=('church', 12, 22, 24, 0), cathedral=('landmark', 24, 38, 48, 3), palace=('palace', 26, 18, 16, 2),
           warehouse_1=('warehouse', 9, 16, 12, 0), warehouse_2=('warehouse', 14, 16, 12, 0), wall=('wall', 8, 2.4, 7, 0), tower=('tower', 7, 7, 12, 0), gate=('gate', 10, 7, 12, 0), far_1=('far', 32, 11, 11, 0), far_2=('far', 38, 11, 12, 0), far_3=('far', 28, 11, 10, 0))
TOWER = dict(iberian=46, italian=54, french=50, english=52, hanse=60, nordic=32, maghreb=36, ottoman=44, aegean=28)
MILLS = dict(aegean=(7, 7, 10), iberian=(7, 7, 10), hanse=(9, 9, 17), english=(7, 8, 13))
WEIGHT = [1, 1, 1, 1, .9, .7, .6, .5]
def items():
    r = []
    def add(id, cat, st, w, d, h, wt=1, mn=0): r.append(dict(id=id, category=cat, style=st, model='Voyage/Kit/' + id, w=w, d=d, h=round(h, 2), weight=wt, minSize=mn, door=[0, .15, d / 2], sign=[1.2, 3.2, d / 2 + .5], lights=[[1.0, 2.6, d / 2 + .3]], spots=[], solid=True))
    for s in STYLES:
        for i in range(8): add(f'{s}_house_{i+1}', 'house', s, W[i], 10 if i % 3 else 9, 3.4 + 2.9 * (FL[s][i] - 1) + ROOF[s], WEIGHT[i])
        add(f'{s}_farm_1', 'farm', s, 9, 7, 6.5); add(f'{s}_farm_2', 'farm', s, 11, 8, 8)
        for k, (c, w, d, h, mn) in BIG.items(): add(f'{s}_{k}', c, s, w, d, TOWER[s] if k == 'cathedral' else h, 1, mn)
        if s in MILLS: add(f'{s}_windmill', 'windmill', s, *MILLS[s])
    return r
def dump(r): return '[\n' + ',\n'.join(json.dumps(i, ensure_ascii=False, separators=(',', ':')) for i in r) + '\n]\n'
def merged():
    import os, glob
    m = {}; [m.update(json.load(open(f, encoding='utf-8'))) for f in glob.glob(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'meta', '*.json'))]; r = items()
    for i in r: i.update({k: v for k, v in m.get(i['id'], {}).items() if k not in ('tris', 'lod')})
    return r, m
if __name__ == '__main__':
    r, m = merged(); open(sys.argv[1], 'w', encoding='utf-8').write(dump(r)); print(len(r), 'items,', len(m), 'models')
