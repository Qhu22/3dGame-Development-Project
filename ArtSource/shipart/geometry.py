"""Joins geo/*.json into Data/ship_geometry.json and checks it against ships.json. usage: python geometry.py <Voyage folder>"""
import json, sys, os; H = os.path.dirname(os.path.abspath(__file__)); V = sys.argv[1] if len(sys.argv) > 1 else H + '/../../Game/Assets/Voyage'; S = json.load(open(V + '/Resources/Voyage/Data/ships.json', encoding='utf-8-sig')); out = []
for s in S:
    g = json.load(open(f'{H}/geo/{s["id"]}.json', encoding='utf-8')); out.append(g); h = g['hull']; full = s['hullMass'] + s['ballastMass'] + s['cargoMax'] + s['gunMass'] * s['gunsMax'] + s['crewMax'] * .1; d = json.load(open(f'{V}/Resources/Voyage/Ships/{s["id"]}.json', encoding='utf-8'))['draft']; vol = 0
    for i in range(len(h['stations']) - 1):
        for j in range(len(h['heights']) - 1):
            a, b = h['heights'][j], min(h['heights'][j + 1], d)
            if b <= a: continue
            t = (b - a) / (h['heights'][j + 1] - a); q = lambda k: (h['halfBreadth'][k][j] + (h['halfBreadth'][k][j] + (h['halfBreadth'][k][j + 1] - h['halfBreadth'][k][j]) * t)) / 2; vol += 2 * (q(i) + q(i + 1)) / 2 * (b - a) * (h['stations'][i + 1] - h['stations'][i])
    print(f"{s['id']:8} draft {d:.2f} of {s['depth']}  table displacement {vol*1.025:6.0f} t  masses {full:5.0f} t  ratio {vol*1.025/full:.2f}  guns {len(g['guns'])}/{s['gunsMax']}  sails " + ' '.join(f"{a['node']}:y{a['y']:.1f}({b['y']}) z{a['z']:.1f}({b['z']})" for a, b in zip(g['sails'], s['sails'])))
json.dump(out, open(V + '/Resources/Voyage/Data/ship_geometry.json', 'w', encoding='utf-8'), separators=(',', ':'))
