"""Tiling wear picture for every camera, 60 mm square: R hairline scratches, G finger grease with ridges, B blotches. blender/build/venv/bin/python blender/grime.py"""
import numpy as np, math
from PIL import Image, ImageDraw
from scipy import ndimage as nd
from sheetart import OUT
N, MMS = 2048, 60.; K = N / MMS; r = np.random.default_rng(7)
def fbm(oct0, n, g=.55):
    o = np.zeros((N, N), 'f4'); a = 1
    for i in range(n):
        f = oct0 * 2 ** i
        if f > N // 2: break
        q = r.random((f, f)).astype('f4'); o += a * nd.zoom(np.pad(q, 3, mode='wrap'), N / f, order=3)[int(3 * N / f):int(3 * N / f) + N, int(3 * N / f):int(3 * N / f) + N]; a *= g
    o -= o.min(); return o / o.max()
S = np.zeros((N, N), 'f4')
for pas, (cnt, lo, hi, w, amp) in enumerate(((700, 1, 9, 1, .5), (150, 6, 38, 1, .75), (26, 3, 20, 2, 1.), (900, .15, .8, 2, .6))):
    im = Image.new('L', (N, N)); d = ImageDraw.Draw(im)
    for _ in range(cnt):
        L = lo * (hi / lo) ** r.random() * K; a = r.normal(.35, .7) if pas < 2 else r.random() * 6.3; x, y = r.random(2) * N; b = r.normal(0, .35) / max(L, 1); P = []
        for t in np.linspace(0, L, max(2, int(L / 24))): P.append((x, y)); a += b * 24; x += math.cos(a) * 24 if L > 24 else math.cos(a) * L; y += math.sin(a) * 24 if L > 24 else math.sin(a) * L
        v = int(255 * amp * r.uniform(.15, 1) ** 1.6)
        for ox in (-N, 0, N):
            for oy in (-N, 0, N):
                Q = [(p + ox, q + oy) for p, q in P]
                if max(q[0] for q in Q) < 0 or min(q[0] for q in Q) > N or max(q[1] for q in Q) < 0 or min(q[1] for q in Q) > N: continue
                d.line(Q, fill=v, width=w)
    S = np.maximum(S, np.asarray(im, 'f4') / 255 * (.35 + .65 * (fbm(24, 3) > .42)))
S = nd.gaussian_filter(S, .55, mode='wrap') * 1.5
G = np.zeros((N, N), 'f4'); Y, X = np.mgrid[:N, :N] / K; wob = fbm(10, 4) - .5; blot = fbm(20, 5)
for _ in range(13):
    cx, cy, th, w, h = r.random() * MMS, r.random() * MMS, r.random() * 6.3, r.uniform(5, 7), r.uniform(7, 10); dx = (X - cx + MMS / 2) % MMS - MMS / 2; dy = (Y - cy + MMS / 2) % MMS - MMS / 2; u = dx * math.cos(th) + dy * math.sin(th); v = -dx * math.sin(th) + dy * math.cos(th)
    e = np.sqrt((u / w) ** 2 + (v / h) ** 2); k = np.clip((1.02 - e) / .25, 0, 1); f = np.where(v < 0, np.sqrt(u * u + (v * 1.0) ** 2), np.sqrt(np.maximum(u * u * (1 + v * .06), 0) + (v * .55) ** 2)) + wob * 2.4 + u * r.uniform(-.25, .25)
    q = (.5 + .5 * np.cos(2 * np.pi * f / .46)) ** .8; sm = r.uniform(.2, .6); G = np.maximum(G, k * (q * (1 - sm) + sm * .7) * np.clip((blot - r.uniform(.3, .42)) * 5, 0, 1) * r.uniform(.45, 1))
B = np.clip((fbm(6, 7, .6) - .3) * 1.8, 0, 1)
Image.fromarray((np.clip(np.dstack([S, G, B]), 0, 1) * 255).astype('u1')).save(f'{OUT}/grime.png'); print('grime', S.mean(), G.mean(), B.mean())
