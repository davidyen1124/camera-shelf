"""Packs the maps for the page: two 33^3 RGB tables per film, 16 bit, delta coded, gzip. pack.py <luts dir> <public/film>"""
import sys, json, glob, os, gzip, numpy as np
L, O = sys.argv[1:3]; os.makedirs(O, exist_ok=True); N = 33; meta = {}
SAT = dict(slide50=1.22, slide64=1.1, slide100=1.08, vivid100=1.08, warm200=1.06, green400=1.05)  # our own taste, on top of the data
for j in sorted(glob.glob(L + '/*.json')):
    k = os.path.basename(j)[:-5]; m = json.load(open(j)); buf = b''
    for n in 'DP':
        t = np.fromfile(f'{L}/{k}.{n}.f32', np.float32).reshape(N, N, N, 3)
        if n == 'P' and k in SAT:
            y = (t * [.2126, .7152, .0722]).sum(-1, keepdims=True); t = np.clip(y + (t - y) * SAT[k], 0, 1)
        q = np.round(np.clip(t, 0, 1) * 4095).astype(np.int32).transpose(3, 0, 1, 2)
        d = np.diff(q, axis=3, prepend=0) & 0xffff
        a = d.astype('<u2').reshape(-1); buf += (a & 255).astype(np.uint8).tobytes() + (a >> 8).astype(np.uint8).tobytes()
    z = gzip.compress(buf, 9, mtime=0); open(f'{O}/{k}.bin', 'wb').write(z)
    span = m['d1'] - m['d0']; g = m['grain'] or [np.interp(np.linspace(0, 1, 64), [0, .2, .6, 1], [.010, .016, .013, .006]).tolist()] * 3
    # grain curve sampled at 16 densities, already divided by the density span (the map works in 0..1)
    meta[k] = dict(grain=[[round(float(c[int(i * 63 / 15)]) / span, 5) for i in range(16)] for c in g], iso=m['iso'], res=m['res'] or 25)
    print(k, len(z))
json.dump(meta, open(O + '/films.json', 'w'), separators=(',', ':'))
