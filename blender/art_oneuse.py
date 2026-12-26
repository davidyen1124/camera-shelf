from sheetart import *
Y, P, T, V, W, K = '#f5c02a', '#e63e73', '#12a19b', '#553a94', '#fbf6e8', '#1c1a1d'
def press(s, k=.11):
    """printed sheet: colour plates a little out of register under a sharp black plate, a trace of mottle"""
    c = s.c; kk = np.clip((.3 - c.max(-1)) / .12, 0, 1); i = nd.distance_transform_edt(c.max(-1) < .42, return_indices=True, return_distances=False); f = c[i[0], i[1]]; d = [(k, .02), (-.05, k * .7), (.0, 0)]
    o = np.stack([nd.shift(f[..., j], (d[j][1] * s.k, d[j][0] * s.k), order=1, mode='nearest') for j in range(3)], -1); s.c = o * (1 - kk[..., None]) + c * kk[..., None]; s.c *= (.985 + .03 * s.noise(.4, 4))[..., None]
def blob(s, x, y, z, n=9, seed=0, **kw): r = np.random.default_rng(seed); a = np.linspace(0, 2 * math.pi, 60, endpoint=False); q = 1 + .18 * np.sin(3 * a + r.random() * 6) + .1 * np.sin(5 * a + r.random() * 6); s.poly([(x + z * q_ * math.cos(b), y + z * q_ * math.sin(b)) for b, q_ in zip(a, q)], **kw)
def zig(s, x, y, w, h, n, t, rot=0, **kw): c, d = math.cos(math.radians(rot)), math.sin(math.radians(rot)); L = [(i * w / n - w / 2, h / 2 * (-1) ** i) for i in range(n + 1)]; s.line([(x + a * c - b * d, y + a * d + b * c) for a, b in L], t, **kw)
def wave(s, x, y, w, h, n, t, rot=0, **kw): c, d = math.cos(math.radians(rot)), math.sin(math.radians(rot)); L = [(u * w - w / 2, h / 2 * math.sin(u * n * 2 * math.pi)) for u in np.linspace(0, 1, 60)]; s.line([(x + a * c - b * d, y + a * d + b * c) for a, b in L], t, **kw)
def tri(s, x, y, z, rot, **kw): s.poly([(x + z * math.cos(math.radians(rot + a)), y + z * math.sin(math.radians(rot + a))) for a in (0, 120, 240)], **kw)
def dots(s, x, y, w, h, st, r, **kw):
    for i in range(int(w / st) + 1):
        for j in range(int(h / st) + 1): s.disc(x + (i + (j % 2) / 2) * st, y + j * st, r, **kw)
def ground(s, seed):
    s.rrect(0, 0, s.w, s.h, .001, col=Y)
def camicon(s, x, y, z, flash=False):
    s.rrect(x, y, z * 1.75, z, z * .14, col=K); s.disc(x - z * .05, y - z * .08, z * .29, col=W); s.disc(x - z * .05, y - z * .08, z * .19, col=K); s.rrect(x - z * .05, y + z * .32, z * .3, z * .18, .1, col=W); s.rrect(x + z * .58, y + z * .28, z * .4, z * .24, .1, col=W if flash else '#8d8a84')
def back():
    s = Sheet('oneuse_back', 112, 62, 26); ground(s, 1)
    s.poly([(-56, -31), (-56, -14), (-30, -17.5), (0, -14.5), (28, -18.5), (56, -15), (56, -31)], col=T); s.poly([(-56, 31), (-56, 9), (-44, 12), (-33, 21), (-29, 31)], col=P); dots(s, -56, 12, 20, 19, 2.6, .55, col=Y); zig(s, -25.5, 24.5, 9, 2.6, 6, .9, 20, col=V); tri(s, 13.5, 26, 2.6, 15, col=T); wave(s, 23, 12.5, 10, 2.2, 2, .9, -25, col=P); s.disc(-22, 14, 1.7, 1.0, col=T)
    s.text('POMELO', -43, 25.4, 3.8, 'futurab', col=W, track=.15, sx=.82) if 0 else None
    s.rrect(-2, 16.2, 19.6, 15.6, 2.2, col=K)
    for i, (x, h1, h2) in enumerate(((-41, 'WIND', 'until it stops'), (-16.5, 'FLASH', 'press, wait for light'), (8, 'SHOOT', '1 m or further'))):
        s.rrect(x, -4.4, 22.4, 17.4, 1.4, col=W); s.disc(x - 8.6, 1.9, 1.85, col=P); s.text(str(i + 1), x - 8.6, 1.9, 2.1, 'helvb', col=W); s.text(h1, x - 5.7, 1.9, 1.9, 'helvb', track=.1, col=K, anchor='l'); s.text(h2, x, -11.4, 1.15, 'helvm', col=K); camicon(s, x - .6, -4.7, 7.0, i != 1)
        if i == 0: s.arc(x + 7.4, -3.4, 3.2, 150, -40, .75, col=P); tri(s, x + 9.95, -5.6, 1.5, 230, col=P)
        if i == 1: s.disc(x + 4.2, -7.0, 1.25, col=P); bolt(s, x + 8.0, -2.0, 4.8, col=P); s.line([(x + 6.6, -9.0), (x + 4.7, -7.4)], .6, col=P)
        if i == 2:
            for a in range(0, 360, 45): s.line([(x + 3.9 + 1.5 * math.cos(math.radians(a)), -2.8 + 1.5 * math.sin(math.radians(a))), (x + 3.9 + 2.7 * math.cos(math.radians(a)), -2.8 + 2.7 * math.sin(math.radians(a)))], .42, col=P)
            tri(s, x - 5.4, .3 - .2, 1.2, 270, col=P)
    s.text('27 PICTURES', -42.6, -20.0, 3.0, 'futurab', col=W, anchor='l') if 0 else None
    s.text('SINGLE-USE CAMERA WITH FLASH · 27 PICTURES', -52.2, -19.6, 1.9, 'helvb', track=.08, col=W, anchor='l'); s.text('Hand in the whole camera for developing. Do not open: high voltage inside. Keep dry and out of', -52.2, -23.0, 1.0, 'helvm', track=.03, col=W, anchor='l'); s.text('the glove box in summer. Colour film ISO 400, 35 mm. Develop before 12 / 95.', -52.2, -24.8, 1.0, 'helvm', track=.03, col=W, anchor='l')
    s.text('WIND', 21.6, 20.2, 1.7, 'helvb', track=.15, col=K); s.rrect(20.6, 16.4, 4.6, 1.1, .1, col=K); s.poly([(22.6, 18.0), (25.4, 16.4), (22.6, 14.8)], col=K)
    press(s); s.save(h=False)
def front():
    s = Sheet('oneuse_front', 112, 62, 24); ground(s, 2)         # seen from the front: x runs to the viewer's right
    s.poly([(-56, 31), (-56, -6), (-32, 3), (-20, 8), (-10, 31)], col=P); dots(s, -55, 11, 36, 20, 2.8, .6, col=Y); s.poly([(-56, -31), (-56, -17), (-30, -20), (-6, -16), (20, -20), (56, -12), (56, -31)], col=T); zig(s, 27, 26.6, 14, 2.8, 7, 1.0, -6, col=V) if 0 else None; blob(s, 40, -8, 9.8, seed=4, col=V)
    tri(s, -17.6, 24.6, 3.0, 40, col=T); zig(s, -24.5, -6.5, 9, 2.4, 5, .9, 70, col=V); s.disc(22, -10.5, 1.8, 1.0, col=T); wave(s, 22.4, 4, 9, 2.2, 1.6, 1., 80, col=P)
    s.text('POMELO', -10.5, -23.4, 5.4, 'futurab', col=W, sx=.86); s.text('27', 18.5, -23.4, 7.0, 'futurab', col=Y, sx=.85); s.text('PICTURES', 25.6, -21.6, 2.3, 'helvb', track=.1, col=W, anchor='l'); s.text('WITH FLASH', 25.6, -25.4, 2.3, 'helvb', track=.1, col=W, anchor='l'); s.text('ISO', 18.2, 21.2, 1.9, 'helvb', track=.1, col=K); s.text('400', 18.2, 17.2, 3.4, 'helvcb', col=P)
    press(s); s.save(h=False)
def top():
    s = Sheet('oneuse_top', 112, 32, 24); ground(s, 3); s.poly([(-56, 16), (-56, -16), (-38, -16), (-44, 16)], col=P); dots(s, -56, -15, 13, 30, 2.6, .55, col=Y); s.text('POMELO', -26, 1.4, 4.0, 'futurab', col=K, sx=.86); s.text('27 PICTURES WITH FLASH', -26, -4.6, 1.35, 'helvb', track=.12, col=K); s.text('PICTURES LEFT', 13.6, -6.2, 1.05, 'helvb', track=.06, col=K); zig(s, -4.5, 5.5, 9, 2.2, 5, .8, 12, col=T); tri(s, 26, 7, 2.0, 100, col=P); press(s); s.save(h=False)
def bottom():
    s = Sheet('oneuse_bottom', 112, 32, 16); s.rrect(0, 0, 112, 32, .001, col=T); s.text('POMELO SINGLE-USE CAMERA', -10, 0, 1.6, 'helvb', track=.2, col=W); press(s); s.save(h=False)
def end():
    s = Sheet('oneuse_end', 32, 62, 20); s.rrect(0, 0, 32, 62, .001, col=P); dots(s, -15, -30, 30, 60, 2.6, .55, col=Y); s.rrect(0, 0, 17, 26, 1.5, col=W); s.text('27', 0, 4, 7.5, 'futurab', col=K, sx=.85); s.text('PICTURES', 0, -3.6, 1.7, 'helvb', col=K); s.text('ISO 400', 0, -7.4, 1.7, 'helvb', col=P); press(s); s.save(h=False)
if __name__ == '__main__': run(back, front, top, bottom, end)
