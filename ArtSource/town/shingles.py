"""Layer 31: split wooden shingles, 1024 px = 2 m. python shingles.py <Art/Textures/Surface folder>"""
import sys, numpy as np
from PIL import Image, ImageFilter
N = 1024; r = np.random.default_rng(5); rows = 10; h = np.zeros((N, N)); col = np.zeros((N, N, 3)); rh = N / rows
grain = r.random((N, N)); g = np.asarray(Image.fromarray((grain * 255).astype('u1')).resize((N, N // 24)).resize((N, N), 2), float) / 255   # long vertical fibres
fine = np.asarray(Image.fromarray((r.random((N // 40, N)) * 255).astype('u1')).resize((N, N), 2), float) / 255
yy, xx = np.mgrid[0:N, 0:N]
for k in range(rows):
    e = [0]
    while e[-1] < N - 50: e.append(e[-1] + int(r.integers(48, 120)))
    e[-1] = N; off = int(r.integers(0, N))
    for a, b in zip(e, e[1:]):
        x = (np.arange(a, b) + off) % N; low = int(r.integers(-9, 10)); y0, y1 = int(k * rh), int((k + 1) * rh) + low; ys = np.arange(y0 - 12, y1) % N; q = r.random(); t = np.linspace(.35, 1, len(ys))[:, None]; m = np.minimum(np.arange(len(x)), np.arange(len(x))[::-1]) / 5.0; m = np.clip(m, 0, 1)[None, :]; ix = np.ix_(ys, x)
        h[ix] = (t * .8 + .2 * q) * (.35 + .65 * m); base = np.array([.47, .43, .38]) * (.78 + .44 * q) + np.array([.05, .02, -.02]) * (r.random() - .4); col[ix] = base * (.45 + .55 * m[..., None]) * (.72 + .28 * t[..., None])
v = .72 + .3 * fine + .16 * (g - .5); col *= v[..., None]; h += .1 * fine
blur = np.asarray(Image.fromarray((np.clip(h, 0, 1) * 255).astype('u1')).filter(ImageFilter.GaussianBlur(1.2)), float) / 255; dx = np.roll(blur, -1, 1) - np.roll(blur, 1, 1); dy = np.roll(blur, -1, 0) - np.roll(blur, 1, 0); n = np.dstack([-dx * 4, dy * 4, np.ones_like(dx)]); n /= np.linalg.norm(n, axis=2, keepdims=True)
S = lambda a, f: Image.fromarray((np.clip(a, 0, 1) * 255).astype('u1')).save(f'{sys.argv[1]}/31_wood_shingles_{f}.jpg', quality=92)
S(col, 'diff'); S(n * .5 + .5, 'nor'); S(np.dstack([.55 + .45 * np.clip(blur * 1.3, 0, 1), np.full((N, N), .86), np.zeros((N, N))]), 'arm'); c = np.where(col <= .04045, col / 12.92, ((col + .055) / 1.055) ** 2.4); print(c.reshape(-1, 3).mean(0))
