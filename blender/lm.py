"""Baked light of the shelf -> public/l/*.webp (sRGB-coded light / range, dithered) + shelf.json; camera shadows -> one alpha atlas.
blender/build/venv/bin/python blender/lm.py light|shadow|json"""
import os, sys, json, numpy as np, OpenEXR; from PIL import Image; from scipy import ndimage as nd
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.dirname(H); B = f'{H}/build/bake'; W = f'{H}/build/web/'; sys.path.insert(0, H); import shelfkit as K
os.makedirs(f'{R}/public/l', exist_ok=True); rng = np.random.default_rng(1); what = sys.argv[1:] or ['light', 'shadow', 'json']
def rd(p):
    ch = OpenEXR.File(p).channels(); k = [c for c in ch if c in ('RGB', 'RGBA')]; return np.nan_to_num((ch[k[0]].pixels[..., :3] if k else np.stack([ch[c].pixels for c in 'RGB'], -1)).astype('f4')).clip(0)
def fit(L):
    """The board's light, so that what src/shelf.ts draws (colour x light + sheen x min(light x pi, 1.3) x .6, all x occlusion) is what the board truly looks like from the page's place."""
    f = lambda n: rd(f'{B}/{n}.exr'); N = L.shape[0]; Y = lambda a: a @ np.array([.2126, .7152, .0722], 'f4'); up = lambda a: np.asarray(Image.fromarray(a).resize((N, N), Image.BILINEAR)); rs = lambda n: np.asarray(Image.open(f'{B}/shelfboard_{n}.png').convert('RGB').resize((N, N), Image.BOX)).astype('f4') / 255
    ch = lambda n: (lambda c: c['RGB'].pixels if 'RGB' in c else np.stack([c[k].pixels for k in 'RGB'], -1))(OpenEXR.File(f'{B}/{n}.exr').channels()).astype('f4')[..., :3]; P, Q = ch('view_position'), ch('view_normal'); Q = Q * 2 - 1 if Q.min() >= 0 else Q
    m = ((Q[..., 2] > .5) & (P[..., 2] > -.012)) | ((Q[..., 1] < -.5) & (P[..., 2] > -.06) & (P[..., 1] < -.1)); x = np.clip((P[..., 0] + .55) / .55, 0, 2); w = [np.clip(1 - np.abs(x - i), 0, 1) for i in range(3)]
    Tc = [sum(w[i] * f(f'view_board_{i}_dn')[..., c] for i in range(3)) for c in range(3)]; Sc = [sum(w[i] * up(np.ascontiguousarray(f(f'view_sheen_{i}')[..., c])) for i in range(3)) for c in range(3)]; T, S = Y(np.stack(Tc, -1)), Y(np.stack(Sc, -1)); a = rs('base'); a = np.where(a < .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4); O = rs('orm')[..., 0]
    g = lambda v, s: nd.gaussian_filter(v * m, s) / np.maximum(nd.gaussian_filter(m.astype('f4'), s), 1e-3); D = g(Y(a * L), 1.2); S = g(S, 2); T = g(T, 1.2); O = g(O, 1.2); l = g(L.mean(-1), 1.2); lo, hi = np.full(l.shape, .02, 'f4'), np.full(l.shape, 1.6, 'f4')
    for _ in range(18): k = (lo + hi) / 2; big = O * (D * k + S * np.minimum(l * k * np.pi, 1.3) * .6) > T; hi = np.where(big, k, hi); lo = np.where(big, lo, k)
    k = np.where(m, g(k, .9), 1); t = m & (Q[..., 2] > .5); q = m & ~t; print('board fitted: top light x', np.percentile(k[t], (2, 25, 50, 75, 98)).round(2), 'front x', np.percentile(k[q], (2, 50, 98)).round(2), 'sheen/true on top', round(float(np.median(S[t]) * .78 / np.median(T[t])), 2)); Image.fromarray(np.clip(k * 150, 0, 255).astype('u1')).save(f'{B}/fit_board.png'); 
    sh = np.minimum(l * k * np.pi, 1.3) * .6; R = [np.where(m, np.clip(g((g(Tc[c], 2) / np.maximum(O, .05) - g(Sc[c], 2) * sh) / np.maximum(g(a[..., c] * L[..., c], 2) * k, 2e-3), 2), .25, 1.7), 1) for c in range(3)]; print('colour x', [round(float(np.median(r[t])), 2) for r in R])          # then colour by colour: the sheen is greyer than the wood
    return L * k[..., None] * np.stack(R, -1)
if 'light' in what:
    rg = {}
    for n in ('wall', 'board', 'props'):
        p = f'{B}/shelf_{n}_dn.exr'; im = rd(p if os.path.exists(p) else p.replace('_dn', '')); im = fit(im) if n == 'board' and os.path.exists(f'{B}/view_sheen_2.exr') else im; l = im.max(-1); q = l[l > 1e-4]; r = float(np.percentile(q, 99.8)); x = im / np.maximum(r, l)[..., None]; s = np.where(x <= .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055) * 255 + (rng.random(l.shape) - .5)[..., None]
        o = f'{R}/public/l/shelf_{n}.webp'; Image.fromarray(np.clip(s + .5, 0, 255).astype('u1')).save(o, quality=97 if n == 'wall' else 86, method=6, use_sharp_yuv=True); rg[n] = round(r, 4); print(n, im.shape, 'range', round(r, 3), 'median', round(float(np.median(q)), 3), os.path.getsize(o) >> 10, 'KB')
    json.dump(rg, open(f'{B}/shelf_ranges.json', 'w'))
if 'shadow' in what:
    S = json.load(open(f'{B}/sh.json')); ks = list(S); T, C = 256, 4; h = -(-len(ks) // C); A = np.zeros((h * T, C * T), 'f4'); J = {}; yy, xx = np.mgrid[0:T, 0:T] / (T - 1); fe = lambda t: np.clip(t / .11, 0, 1) ** 2 * (3 - 2 * np.clip(t / .11, 0, 1))
    for i, k in enumerate(ks):
        r = nd.gaussian_filter(np.load(f'{B}/sh_{k}.npy'), 1.3, mode='nearest'); a = np.clip(1 - r - .012, 0, 1); f = fe(xx) * fe(1 - xx) * (fe(1 - yy) if k.endswith('_w') else 1)            # bakes come bottom row first
        a = (a * f)[::-1]; x, y = i % C * T, i // C * T; A[y:y + T, x:x + T] = a; p = 1.5; J[k] = [(x + p) / (C * T), 1 - (y + T - p) / (h * T), (x + T - p) / (C * T), 1 - (y + p) / (h * T)]; print(k, 'strongest', round(float(a.max()), 2), 'at the edge', round(float(max(a[:, 0].max(), a[:, -1].max(), a[0].max())), 3))
    im = np.zeros((*A.shape, 4), 'u1'); im[..., 3] = np.clip(A * 255 + rng.random(A.shape), 0, 255); im[A < .004, 3] = 0; Image.fromarray(im).save(f'{B}/sh_atlas.png'); json.dump(J, open(f'{B}/sh_tiles.json', 'w'))
if 'json' in what:
    rg = json.load(open(f'{B}/shelf_ranges.json')); V = lambda x, y, z: [round(x, 4), round(z, 4), round(-y, 4)]
    json.dump(dict(lightmaps={n: dict(file=f'l/shelf_{n}.webp', range=r) for n, r in rg.items()}, uv='second UV set (TEXCOORD_1); light / range, sRGB-coded; lightMapIntensity = range * PI', slots=[f'at_{k}' for k in K.CAMS], shadows={k: f'sh_{k}' for k in K.CAMS}, env='m/shelf_env.hdr', made_for='src/shelf.ts lit(): the board light already allows for its sheen, min(light * PI, 1.3) * .6; change that there and lm.py fit() must follow',
        cameras=dict(phone=dict(position=[0, .16, 1.05], tilt=-.105, width=.52, note='portrait, about two cameras wide; slide x from -.65 to .65'), laptop=dict(position=[0, .16, 1.05], tilt=-.105, width=1.04, note='about four cameras wide'))), open(f'{W}shelf.json', 'w'), indent=1); print('shelf.json')
