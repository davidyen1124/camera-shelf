"""Makes the film colour maps from published film datasheets (spectral_film_lut, MIT).
Two maps per film, so grain can sit on the negative like in real life:
  a: scene light (log2, -10..+8 stops round 18 % grey) -> dye density in each layer
  b: dye density -> the finished print, slide or instant picture (sRGB)
Usage: make_luts.py <out dir> [film id ...]   (run ids in parallel to go faster)"""
import sys, json, numpy as np, colour
import spectral_film_lut as S
from spectral_film_lut.film_spectral import FilmSpectral
from spectral_film_lut.core.utils import film_conversion
from spectral_film_lut.core.color_space import srgb_encoding
N, LO, HI = 33, -10.0, 8.0
F = dict(  # id: (film, print, options)
 warm200=(S.KODAK_GOLD_200, S.KODAK_ENDURA_PREMIER, {}),
 everyday400=(S.KODAK_ULTRAMAX_400, S.KODAK_ENDURA_PREMIER, {}),
 green400=(S.FUJI_SUPERIA_XTRA_400, S.FUJI_CA_MAXIMA, {}),
 portrait400=(S.KODAK_PORTRA_400, S.KODAK_ENDURA_PREMIER, {}),
 vivid100=(S.KODAK_EKTAR_100, S.KODAK_ENDURA_PREMIER, {}),
 night800=(S.KODAK_PORTRA_800, S.KODAK_ENDURA_PREMIER, {}),
 cinema500=(S.KODAK_5219, S.KODAK_2383, {}),
 mono400=(S.KODAK_TRI_X_400, S.KODAK_POLYMAX_GRADE_2, {}),
 slide64=(S.KODACHROME_64, None, {}),
 slide100=(S.KODAK_EKTACHROME_100D, None, {}),
 slide50=(S.FUJI_VELVIA_50, None, {}),
 instant=(S.FUJI_INSTAX_COLOR, None, {}),
 peel100=(S.FUJI_FP100C, None, {}),
)
def build(k):
    neg, pr, opt = F[k]; opt = dict(opt)
    neg = FilmSpectral(neg); pr = FilmSpectral(pr) if pr else None
    g = np.linspace(LO, HI, N); lin = 0.18 * 2 ** g
    r, gg, b = np.meshgrid(lin, lin, lin, indexing='ij')
    M = colour.RGB_COLOURSPACES['sRGB'].matrix_RGB_to_XYZ
    xyz = (np.stack([r, gg, b], -1) @ M.T).astype(np.float32)
    kw = dict(adx_coding=False, color_masking=opt.pop('mask', None), dye_inhibition=opt.pop('dir', None))
    D = film_conversion(xyz, neg, pr, mode='negative', exp_kelvin=opt.pop('kelvin', 6500), **kw)
    d0, d1 = float(D.min()), float(D.max()); ch = D.shape[-1]
    d = np.linspace(d0, d1, N, dtype=np.float32)
    if ch == 1:
        grid = np.repeat(d[:, None, None, None], N, 1).repeat(N, 2)
    else:
        grid = np.stack(np.meshgrid(d, d, d, indexing='ij'), -1)
    P = film_conversion(np.ascontiguousarray(grid), neg, pr, mode='print', gamma_func='Linear', **kw, **opt)
    if D.shape[-1] == 1: D = D.repeat(3, -1)
    if P.shape[-1] == 1: P = P.repeat(3, -1)
    P = srgb_encoding(np.clip(P, 0, 1))
    gc = getattr(neg, 'grain_curve', None)  # instant films publish none
    x = np.linspace(d0, d1, 64)
    gr = [np.interp(x, gc[0], gc[1 + min(i, len(gc) - 2)]).tolist() for i in range(3)] if gc is not None else None
    return dict(D=(D - d0) / (d1 - d0), P=P, d0=d0, d1=d1, grain=gr, rms=getattr(neg, 'rms', None), iso=neg.iso, res=getattr(neg, 'resolution', None))
if __name__ == '__main__':
    out = sys.argv[1]
    for k in sys.argv[2:] or F:
        r = build(k)
        # data order: blue slowest, red fastest (what a WebGL 3D texture wants)
        for n in 'DP': np.clip(r[n], 0, 1).transpose(2, 1, 0, 3).astype(np.float32).tofile(f'{out}/{k}.{n}.f32')
        json.dump({q: (float(r[q]) if isinstance(r[q], (int, float, np.floating)) else r[q]) for q in ('d0', 'd1', 'grain', 'rms', 'iso', 'res')}, open(f'{out}/{k}.json', 'w'))
        print(k, 'density %.2f..%.2f' % (r['d0'], r['d1']), 'rms', r['rms'], 'res', r['res'])
