"""Leaf atlas for Voyage/Foliage: 4 x 4 tiles of 512 px, colour + alpha. python leaves.py out.png   (needs Pillow, numpy)
0 oak 1 beech 2 birch 3 olive 4 long pine needles 5 spruce branch 6 cypress 7 palm frond 8 poplar 9 maquis 10 reed 11 grass 12 meadow flowers 13 dry grass 14 heather/fern 15 bare twigs"""
import sys, os, math, random
if os.environ.get('VSCRATCH'): sys.path.insert(0, os.environ['VSCRATCH'] + '/pylib')
import numpy as np
from PIL import Image, ImageDraw, ImageFilter
N = 1024; rnd = random.Random(7)
def mix(a, b, t): return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))
def sh(c, k): return tuple(max(0, min(255, int(v * k))) for v in c)
def leaf(d, x, y, a, L, w, c, lobes=0, rib=True):
    ca, sa = math.cos(a), math.sin(a); n = 9 if not lobes else 15; P = []; Q = []
    for i in range(n + 1):
        t = i / n; r = w * math.sin(math.pi * min(1, t ** 0.8)) * (1 + (0.28 * math.sin(t * lobes * 2 * math.pi) if lobes else 0)); P.append((x + ca * L * t - sa * r, y + sa * L * t + ca * r)); Q.append((x + ca * L * t + sa * r, y + sa * L * t - ca * r))
    d.polygon(P + Q[::-1], fill=c + (255,)); d.polygon(P + [(x + ca * L, y + sa * L), (x, y)], fill=sh(c, 1.13) + (255,))
    if rib: d.line([(x, y), (x + ca * L * .92, y + sa * L * .92)], fill=sh(c, .72) + (255,), width=3)
def broad(cols, n, L, w, lobes=0, R=430, twig=(74, 58, 40)):
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im); tw = []
    for k in range(17):
        a = k / 17 * 2 * math.pi + rnd.uniform(-.25, .25); x = y = N / 2; r = 0; b = a; RR = R * rnd.uniform(.72, 1.0)
        while r < RR: nx, ny = x + math.cos(b) * 42, y + math.sin(b) * 42; d.line([(x, y), (nx, ny)], fill=twig + (255,), width=int(9 - 6 * r / R)); x, y = nx, ny; r = math.hypot(x - N / 2, y - N / 2); b += rnd.uniform(-.28, .28); tw.append((x, y, b, r / R))
    for i in range(n):
        x, y, b, r = rnd.choice(tw); s = rnd.choice((-1, 1)); t = i / n; c = mix(cols[0], cols[1], min(1, max(0, t * .75 + rnd.uniform(-.18, .3)))); leaf(d, x + rnd.uniform(-20, 20), y + rnd.uniform(-20, 20), b + s * rnd.uniform(.2, 1.25), L * rnd.uniform(.7, 1.1), w * rnd.uniform(.75, 1.1), sh(c, .62 + .45 * t), lobes)
    return im
def needles(cols, L, tufts, n, R=440, w=4):
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im); P = []
    for i in range(tufts): a = rnd.uniform(0, 2 * math.pi); r = R * math.sqrt(rnd.random()) * .82; P.append((N / 2 + r * math.cos(a), N / 2 + r * math.sin(a), a)); d.line([(N / 2, N / 2), P[-1][:2]], fill=(70, 52, 38, 255), width=5)
    for i, (x, y, a) in enumerate(P):
        t = i / tufts
        for k in range(n): b = a + rnd.gauss(0, .95); q = L * rnd.uniform(.6, 1.05); c = sh(mix(cols[0], cols[1], rnd.random()), .55 + .55 * t); d.line([(x, y), (x + math.cos(b) * q, y + math.sin(b) * q)], fill=c + (255,), width=w)
    return im
def spruce(cols):
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im)  # branch grows from the left middle to the right, twigs hang a little
    def br(x, y, a, L, lv):
        ex, ey = x + math.cos(a) * L, y + math.sin(a) * L; k = int(L / 7)
        d.line([(x, y), (ex, ey)], fill=(66, 50, 36, 255), width=10 - 3 * lv)
        for i in range(k):
            t = (i + .5) / k; px, py = x + (ex - x) * t, y + (ey - y) * t
            for s in (-1, 1): q = 34 * rnd.uniform(.8, 1.15); b = a + s * rnd.uniform(.55, 1.05); d.line([(px, py), (px + math.cos(b) * q, py + math.sin(b) * q)], fill=sh(mix(cols[0], cols[1], rnd.random()), .7 + .35 * t) + (255,), width=6)
        if lv < 2:
            m = 11 if lv == 0 else 5
            for i in range(m):
                t = (i + .7) / m
                for s in (-1, 1): br(x + (ex - x) * t, y + (ey - y) * t, a + s * rnd.uniform(.55, .85), L * (.52 if lv == 0 else .42) * (1.08 - t) * rnd.uniform(.85, 1.1), lv + 1)
    br(20, N / 2, 0, N * .93, 0); return im
def cypress(cols):
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i in range(1500):
        t = i / 1500; a = rnd.gauss(-math.pi / 2, .5); r = rnd.random() ** .5; b = rnd.uniform(0, 2 * math.pi); x, y = N / 2 + r * math.cos(b) * N * .36, N / 2 + r * math.sin(b) * N * .44 + 20; L = rnd.uniform(40, 85); c = sh(mix(cols[0], cols[1], rnd.random()), .5 + .6 * t); d.line([(x, y), (x + math.cos(a) * L, y + math.sin(a) * L)], fill=c + (255,), width=rnd.choice((7, 9, 12)))
    return im
def palm(cols):
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im); y0 = N / 2
    for s in (-1, 1):
        for i in range(74):
            t = i / 74; x = 40 + t * (N - 110); L = 430 * math.sin(math.pi * (.10 + .82 * t)) ** .7 * rnd.uniform(.88, 1.05); a = s * (1.12 - .62 * t); leaf(d, x, y0, a, L, 10, sh(mix(cols[0], cols[1], rnd.random()), .75 + .3 * rnd.random()), 0, False)
    d.line([(0, y0), (N - 60, y0)], fill=(128, 118, 70, 255), width=13); return im
def blades(cols, n, h, lean, w, extra=None):
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i in range(n):
        t = i / n; x = N / 2 + rnd.gauss(0, N * .17); H = N * h * rnd.uniform(.55, 1); k = rnd.gauss((x - N / 2) / N * .8, lean) * H; c0 = sh(mix(cols[0], cols[1], rnd.random()), .6 + .45 * t); P = []; Q = []
        for j in range(9): u = j / 8; px = x + k * u * u; py = N - 2 - H * u * (1 - .16 * abs(k) / H * u); ww = w * (1 - u ** 1.5) * .5 + .6; P.append((px - ww, py)); Q.append((px + ww, py))
        d.polygon(P + Q[::-1], fill=c0 + (255,)); extra and extra(d, P[-1][0], P[-1][1], t)
    return im
def flowers(d, x, y, t):
    if rnd.random() < .3:
        c = rnd.choice(((214, 52, 36), (236, 226, 214), (240, 200, 60), (122, 92, 176), (236, 226, 214))); r = rnd.uniform(13, 22)
        for k in range(6): a = k * math.pi / 3; d.ellipse([x + math.cos(a) * r * .8 - r * .6, y + math.sin(a) * r * .5 - r * .45, x + math.cos(a) * r * .8 + r * .6, y + math.sin(a) * r * .5 + r * .45], fill=c + (255,))
        d.ellipse([x - r * .35, y - r * .3, x + r * .35, y + r * .3], fill=(230, 180, 50, 255))
def plume(d, x, y, t):
    if rnd.random() < .5:
        for k in range(16): d.line([(x, y + k * 5), (x + rnd.uniform(-16, 16), y + k * 5 + 22)], fill=sh((146, 118, 86), rnd.uniform(.8, 1.15)) + (255,), width=4)
def heather(cols):
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    for i in range(70):
        x = N / 2 + rnd.gauss(0, N * .15); a = -math.pi / 2 + rnd.gauss((x - N / 2) / N * 1.4, .25); L = N * rnd.uniform(.35, .82); t = i / 70
        for j in range(26): u = j / 26; px, py = x + math.cos(a) * L * u, N - 4 + math.sin(a) * L * u; c = mix(cols[0], cols[1], rnd.random()) if u < .62 or rnd.random() < .4 else (150, 84, 128); [d.line([(px, py), (px + s * 30 * (1.1 - u), py - 24)], fill=sh(c, .55 + .55 * t) + (255,), width=8) for s in (-1, 1)]
    return im
def twigs():
    im = Image.new('RGBA', (N, N), (0, 0, 0, 0)); d = ImageDraw.Draw(im)
    def b(x, y, a, L, w):
        if L < 26: return
        ex, ey = x + math.cos(a) * L, y + math.sin(a) * L; d.line([(x, y), (ex, ey)], fill=sh((112, 94, 76), rnd.uniform(.75, 1.1)) + (255,), width=max(3, int(w)))
        for s in (-1, 1, rnd.choice((-1, 1))): b(ex, ey, a + s * rnd.uniform(.2, .6), L * rnd.uniform(.66, .86), w * .7)
    for k in range(9): b(N / 2, N / 2, k / 9 * 2 * math.pi + rnd.uniform(-.2, .2), 118, 9)
    return im
T = [broad(((52, 74, 26), (104, 130, 44)), 620, 100, 27, 3), broad(((58, 88, 26), (122, 150, 52)), 760, 82, 24), broad(((84, 110, 40), (156, 170, 74)), 640, 58, 19), broad(((84, 98, 70), (158, 166, 130)), 760, 84, 11), needles(((40, 62, 30), (96, 118, 56)), 118, 80, 46), spruce(((26, 50, 32), (64, 92, 52))), cypress(((26, 46, 26), (66, 88, 44))), palm(((70, 92, 38), (136, 150, 70))),
     broad(((66, 92, 30), (134, 156, 60)), 720, 66, 27), broad(((58, 74, 34), (116, 126, 62)), 900, 50, 15), blades(((86, 104, 46), (156, 156, 84)), 60, .97, .12, 20, plume), blades(((62, 94, 28), (132, 156, 58)), 120, .8, .30, 15), blades(((66, 100, 30), (126, 152, 58)), 100, .82, .22, 11, flowers), blades(((150, 124, 66), (206, 178, 108)), 120, .85, .28, 11), heather(((66, 78, 38), (112, 116, 58))), twigs()]
A = Image.new('RGBA', (2048, 2048))
for i, t in enumerate(T):
    a = np.asarray(t.resize((512, 512), Image.BOX)).astype('f4'); al = a[..., 3:] / 255; col = np.where(al > 0, a[..., :3], 0); w = al.copy(); base = (col * w).sum((0, 1)) / max(1, w.sum()); f = Image.fromarray(np.uint8(np.clip(col * w, 0, 255))); g = Image.fromarray(np.uint8(w[..., 0] * 255)); B = np.asarray(f.filter(ImageFilter.GaussianBlur(9))).astype('f4'); G = np.asarray(g.filter(ImageFilter.GaussianBlur(9))).astype('f4')[..., None] / 255
    fill = np.where(G > .02, B / np.maximum(G, .02), base); rgb = np.where(al > .5, col, np.clip(fill, 0, 255)); al[:4] = 0; al[:, :4] = 0; al[:, -4:] = 0; 
    if i not in (10, 11, 12, 13, 14): al[-4:] = 0
    A.paste(Image.fromarray(np.uint8(np.concatenate([rgb, al * 255], 2)), 'RGBA'), ((i % 4) * 512, (i // 4) * 512))
A.save(sys.argv[1]); C = Image.new('RGB', A.size, (150, 170, 190)); C.paste(A, (0, 0), A); len(sys.argv) > 2 and C.resize((1100, 1100)).save(sys.argv[2])
