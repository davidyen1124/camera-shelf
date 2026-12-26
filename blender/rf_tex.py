"""Camera_01 (Poly Haven, CC0): takes every real name, number and place name out of its colour, roughness and normal maps, then engraves ours in the same way.
blender/build/venv/bin/python blender/rf_tex.py -> blender/build/tex/rf_{body,lens}_{diff,arm,nor}.png   (rectangles are in a 1600 px view of the 4k maps)"""
import os, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from scipy import ndimage as nd
from sheetart import FONTS
H = os.path.dirname(os.path.abspath(__file__)); T = f'{H}/build/phm/Camera_01/4k/textures/Camera_01_'; O = f'{H}/build/tex/rf_'; K = 4096 / 1600; r = np.random.default_rng(2)
def load(n): return {k: np.asarray(Image.open(f'{T}{n}_{f}_4k.jpg').convert('RGB'), 'f4') for k, f in (('diff', 'diff'), ('arm', 'arm'), ('nor', 'nor_gl'))}
def wipe(M, R, thr=42, grow=9, pad=30, strip=False, ann=None):
    if strip: pad = 130
    x0, y0, x1, y1 = [int(v * K) for v in R]; q = (slice(max(0, y0 - pad), y1 + pad), slice(max(0, x0 - pad), x1 + pad)); d = M['diff'][q]; m = d.max(-1) > thr; keep = np.zeros_like(m); oy, ox = y0 - q[0].start, x0 - q[1].start; keep[oy:oy + y1 - y0, ox:ox + x1 - x0] = 1
    if ann: yy, xx = np.mgrid[q[0], q[1]]; e = np.hypot(xx - ann[0] * K, yy - ann[1] * K) / K; keep &= (e > ann[2]) & (e < ann[3])
    m = nd.binary_dilation(m & keep, iterations=grow) & nd.binary_dilation(keep, iterations=4); pt = ~m & (nd.maximum_filter(d.max(-1), 5) < 62); w = (pt if ann else ~m).astype('f4')
    for k in M:
        a = M[k][q].copy(); o = a.copy(); hp = a - nd.gaussian_filter(a, (3, 3, 0)); sd = np.array([hp[..., i][pt].std() if pt.any() else 0 for i in range(3)])
        if strip: q = q; g = nd.gaussian_filter(w, (.8, 45)); f = np.stack([nd.gaussian_filter(a[..., i] * w, (.8, 45)) for i in range(3)], -1) / np.maximum(g, 1e-6)[..., None]; o = np.where(m[..., None], f, o)
        for s in () if strip else (7, 16, 40):            # small gaps from near by, the middle of wide ones from further off
            g = nd.gaussian_filter(w, s); f = np.stack([nd.gaussian_filter(a[..., i] * w, s) for i in range(3)], -1) / np.maximum(g, 1e-5)[..., None]; k_ = np.clip(g / .04, 0, 1)[..., None]
            o = np.where(m[..., None], (f * k_ + (o if s != 7 else f) * (1 - k_)) if s == 7 else np.where((nd.gaussian_filter(w, 7) < .04)[..., None], f, o), o)
        n = nd.gaussian_filter(r.normal(0, 1, a.shape[:2]), .8); n /= n.std(); o = np.where(m[..., None], o + n[..., None] * np.minimum(sd, 2.2), o); M[k][q] = o
    print('wiped', R, int(m.sum()), 'px')
def mask(shape, items):
    """items: (text, x, y, cap px at 4k, font, rot, track)"""
    S = np.zeros(shape, 'f4')
    for t, x, y, cap, font, rot, tr in items:
        p, i = FONTS[font]; h = ImageFont.truetype(p, 1000, index=i).getbbox('H'); f = ImageFont.truetype(p, round(cap * 3000 / (h[3] - h[1])), index=i); L = [f.getlength(c) + tr * 3 for c in t]; W = int(sum(L)) + 60; q = max(W, 600); im = Image.new('L', (q, q)); d = ImageDraw.Draw(im); X = (q - sum(L) + tr * 3) / 2; b = f.getbbox('H')
        for c, l in zip(t, L): d.text((X, q / 2 - (b[1] + b[3]) / 2), c, fill=255, font=f); X += l
        im = im.rotate(rot, Image.BICUBIC).resize((q // 3, q // 3), Image.BOX); a = np.asarray(im, 'f4') / 255; y0, x0 = int(y * K - q / 6), int(x * K - q / 6); Y0, X0 = max(0, y0), max(0, x0); a = a[Y0 - y0:, X0 - x0:]; e = S[Y0:Y0 + a.shape[0], X0:X0 + a.shape[1]]; np.maximum(e, a[:e.shape[0], :e.shape[1]], out=e)
    return S
def engrave(M, items, rough, col=(226, 226, 220), depth=3.2):
    m = mask(M['diff'].shape[:2], items); ys, xs = np.nonzero(m > .01); q = (slice(ys.min() - 12, ys.max() + 12), slice(max(0, xs.min() - 12), xs.max() + 12)); m = m[q]; n1 = nd.gaussian_filter(r.random(m.shape), 1.1); n1 = (n1 - n1.mean()) / n1.std(); n2 = nd.gaussian_filter(r.random(m.shape), 9); n2 = (n2 - n2.mean()) / n2.std(); fill = m * np.clip(1.6 + n1 * .28 + n2 * .35, 0, 1)
    M['diff'][q] = M['diff'][q] * (1 - fill[..., None]) + np.array(col) * (1 - .06 * np.clip(n1, 0, 2))[..., None] * fill[..., None]; M['arm'][q][..., 1] += (rough - M['arm'][q][..., 1]) * m; h = -nd.gaussian_filter(m, 1.6) * depth; gy, gx = np.gradient(h); v = M['nor'][q] / 127.5 - 1; v[..., 0] -= gx; v[..., 1] += gy; v /= np.linalg.norm(v, axis=-1, keepdims=True); M['nor'][q] = (v + 1) * 127.5
def ring(t, cx, cy, rad, mid, cap, font, tr=0):
    p, i = FONTS[font]; f = ImageFont.truetype(p, 1000, index=i); h = f.getbbox('H'); L = [f.getlength(c) / (h[3] - h[1]) * cap / K + tr for c in t]; at = -sum(L) / 2; o = []
    for c, l in zip(t, L): a = mid - math.degrees((at + l / 2) / rad); at += l; o.append((c, cx + rad * math.cos(math.radians(a)), cy - rad * math.sin(math.radians(a)), cap, font, a - 90, 0))
    return o
def save(M, n):
    for k in M: Image.fromarray(np.clip(M[k] + .5, 0, 255).astype('u1')).save(f'{O}{n}_{k}.png', compress_level=2)
def body():
    B = load('body'); tx = B['arm'][int(1036 * K) - 8:int(1036 * K) + 8, int(1003 * K):int(1125 * K), 1]; print('letter roughness', np.percentile(tx, (10, 50, 90)))
    for R in ((1180, 910, 1358, 968), (1244, 980, 1292, 1006), (992, 1020, 1138, 1052), ): wipe(B, R)
    for R in ((1347, 664, 1434, 730), (1347, 796, 1436, 862)): wipe(B, R, ann=(1360, 762, 71, 97))
    engrave(B, [('POMELO', 1262, 938, 60, 'din', 180, 16), ('No 1225', 1262, 984, 28, 'din', 180, 7)] + ring('CLOSE', 1360, 762, 81, 62, 27, 'din', 1.6) + ring('OPEN', 1360, 762, 81, 298, 27, 'din', 1.6), 128); save(B, 'body')
def lens():
    L = load('lens_body'); [wipe(L, R, 60, strip=True) for R in ((26, 335, 126, 359), (190, 335, 570, 359), (640, 335, 722, 359), (796, 335, 930, 359), (366, 252, 410, 278))]
    for (x0, x1), (c0, c1) in (((0, 112), (114, 149)), ((1181, 1320), (1146, 1179))):      # black on black, only in the relief: "lens made / in ..." and a serial number. Clean metal beside it, there and back again
        x0, x1, c0, c1, y0, y1 = [int(v * K) for v in (x0, x1, c0, c1, 162, 212)]; n = c1 - c0; t = np.arange(x1 - x0) % (2 * n); t = np.where(t < n, t, 2 * n - 1 - t); t = c0 + (t if x0 > c0 or x0 == 0 else t); t = np.where(x0 > c0, c0 + c1 - 1 - t, t)
        t = t[::-1] if x0 == 0 else t
        for k in L: L[k][y0:y1, x0:x1] = L[k][y0:y1, t]
    engrave(L, [('POMELO', 378, 346.6, 46, 'din', 0, 14), ('50 mm  1:2', 862, 346.6, 46, 'din', 0, 10)], 90); save(L, 'lens')
if __name__ == '__main__':
    import multiprocessing as mp; c = mp.get_context('fork'); P = [c.Process(target=f) for f in (body, lens)]; [p.start() for p in P]; [p.join() for p in P]; assert not any(p.exitcode for p in P)
