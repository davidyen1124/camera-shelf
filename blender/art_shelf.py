"""Labels and covers for the things on the shelf, and the plaster of the wall. blender/build/venv/bin/python blender/art_shelf.py"""
from sheetart import *
FONTS['hand'] = (SU + 'Bradley Hand Bold.ttf', 0)
L25 = 2 * math.pi * 12.5
def film(name, iso, a, b, c, base='#e9e3d0', word='COLOUR FILM 135', n='36'):
    def f():
        s = Sheet(name, L25, 40, 22); s.rrect(0, 0, L25, 40, .1, col=base); s.rrect(0, 14, L25, 12, .1, col=a); s.rrect(0, 5.6, L25, 4.8, .1, col=b); s.rrect(0, 1.9, L25, 2.6, .1, col=c); K = '#23201b'
        for x in (-26, 0, 26): s.text('POMELO', x, 14, 4.3, 'futurab', track=.4, col='#f3ecd8', sx=.72); s.text(iso, x - 5.2, -7.5, 6.6, 'helvcb', col=K); s.text(n, x + 5.8, -6.1, 3.9, 'helvcb', col=a); s.text('EXP', x + 5.8, -10.6, 1.7, 'helvb', col=K); s.text(word, x, -15.6, 1.45, 'helvb', track=.12, col=K)
        s.save(h=False)
    return f
def roll():
    s = Sheet('shelf_roll', 2 * math.pi * 11.6, 61, 20); s.rrect(0, 0, s.w, 61, .1, col='#2b2a28'); s.c *= (.9 + .2 * s.noise(1.2, 3))[..., None]; s.rrect(0, 0, s.w, 24, .1, col='#e6d9b4'); s.rrect(0, 10.6, s.w, 2.8, .1, col='#b5382a'); s.rrect(0, -10.6, s.w, 2.8, .1, col='#b5382a')
    for x in (-18, 18): s.text('POMELO', x, 4.0, 4.0, 'futurab', col='#2a2622', sx=.84); s.text('120  ·  ISO 100', x, -1.9, 1.9, 'helvb', track=.2, col='#2a2622'); s.text('12 PICTURES 6 × 6', x, -5.6, 1.4, 'helvb', track=.16, col='#b5382a')
    s.save(h=False)
def spine(name, w, h, t, sub, col='#c9a558'):
    def f():
        s = Sheet(name, w, h, 24)
        for x in (-w / 2 + 9, w / 2 - 9): s.rrect(x, 0, .5, h - 5, .1, col=col, h=-.05); s.rrect(x + (1.6 if x < 0 else -1.6), 0, .22, h - 5, .1, col=col, h=-.04)
        s.text(t, 0, 0, h * .235, 'gill', track=h * .09, col=col, h=-.08); s.disc(-w / 2 + 16.5, 0, 1.5, .9, col=col, h=-.05); s.disc(w / 2 - 16.5, 0, 1.5, .9, col=col, h=-.05); m = s.noise(1.1, 4); m = (m - m.mean()) / m.std(); s.a *= .35 + .65 * np.clip((m + 1.5) * 1.2, 0, 1); s.save(.03)
    return f
def envelope():
    s = Sheet('shelf_env', 132, 92, 18); K = '#5a4a3a'; s.text('NEGATIVES', -57, 34.5, 3.0, 'gillb', track=.9, col=K, anchor='l')
    for y, t in ((24.5, 'DATE'), (15.5, 'PLACE'), (6.5, 'FILM')): s.text(t, -57, y, 1.5, 'gill', track=.35, col=K, anchor='l'); s.line([(-43, y - 1.6), (30, y - 1.6)], .16, col=K)
    I = '#27375c'; s.text("Aug. '94", -39, 25.4, 3.1, 'hand', col=I, anchor='l', rot=1.2); s.text('lake house, day two', -39, 16.2, 2.9, 'hand', col=I, anchor='l', rot=.8); s.text('200, last roll', -39, 7.4, 2.9, 'hand', col=I, anchor='l', rot=1.6); s.text('POMELO PHOTO SERVICE', -57, -38.5, 1.5, 'gill', track=.5, col=K, anchor='l'); s.a *= np.clip((s.noise(.35, 3) - .2) * 6, .35, 1); s.save(h=False)
def strip():
    """a strip of colour negatives, 35 x 266 mm: seven frames of blurred summer, inverted and orange"""
    w, h = 35, 266; s = Sheet('shelf_strip', w, h, 9); s.rrect(0, 0, w, h, .01, col='#a8562a'); r = np.random.default_rng(5); k = s.k; Y, X = np.mgrid[0:s.H, 0:s.W]
    for i in range(7):
        cy = 114 - i * 38; x0, y0 = s.px(-12, cy + 18); x1, y1 = s.px(12, cy - 18); q = (slice(int(y0), int(y1)), slice(int(x0), int(x1))); a, b = q[0].stop - q[0].start, q[1].stop - q[1].start; v = np.linspace(0, 1, b)[None].repeat(a, 0); n = nd.gaussian_filter(r.random((a, b)), 14); n = (n - n.min()) / np.ptp(n); m = nd.gaussian_filter(r.random((a, b)), 4); m = (m - m.min()) / np.ptp(m); hz = .42 + .18 * r.random()
        sky = v < hz; pos = np.where(sky[..., None], np.array([.55, .7, .92]) + (n[..., None] - .5) * .5, np.array([.42, .5, .3]) * (.5 + m[..., None])); 
        for _ in range(3): cx, cz, rr_ = r.random() * a, (hz + .22 * r.random()) * b, (8 + 16 * r.random()); d = np.hypot((np.arange(a)[:, None] - cx) * 1.0, (np.arange(b)[None] - cz) * .55); pos = np.where((d < rr_)[..., None], np.array([r.random() * .7 + .2, .3, .25]), pos)
        neg = (1 - np.clip(nd.gaussian_filter(pos, (2, 2, 0)), 0, 1)) * np.array([.75, .42, .24]) + np.array([.12, .05, .02]); s.c[q] = neg; s.text(str(i + 1), -15.3, cy, 1.4, 'helvb', col='#e8b46a', rot=90)
    s.text('POMELO 200', 15.3, 60, 1.3, 'helvb', track=.4, col='#e8b46a', rot=90); s.text('POMELO 200', 15.3, -60, 1.3, 'helvb', track=.4, col='#e8b46a', rot=90); s.save(h=False)
def cap():
    s = Sheet('shelf_cap', 56, 56, 22); s.text('POMELO', 0, 0, 5.0, 'futurac', track=1.4, col='#c9c6bd', h=-.12); s.save()
def wall():
    """plaster tile, 900 mm, 2048 px: warm off-white, with the relief already lit from the window side (the page's light is flat there)"""
    P = f'{HERE}/build/pht/'; d = np.asarray(Image.open(P + 'painted_plaster_wall/2k/diff.jpg').convert('RGB'), 'f4') / 255; n = np.asarray(Image.open(P + 'painted_plaster_wall/2k/nor.jpg').convert('RGB'), 'f4') / 127.5 - 1; l = d.mean(-1); l = l / nd.gaussian_filter(l, 260, mode='wrap'); c = d / d.mean(-1, keepdims=True); c = 1 + (c / c.mean((0, 1)) - 1) * .5
    L = np.array([-.93, .12, .34]); L /= np.linalg.norm(L); sh = (n @ L) / L[2]; sh = 1 + np.clip(sh / nd.gaussian_filter(sh, 200, mode='wrap') - 1, -.5, .5) * .34; o = np.array([.865, .825, .755]) * (1 + (l - 1) * .55)[..., None] * c * sh[..., None]; im = np.clip(np.where(o <= .0031308, o * 12.92, 1.055 * np.maximum(o, 1e-6) ** (1 / 2.4) - .055), 0, 1) if 0 else np.clip(o ** 1.0, 0, 1)
    Image.fromarray((im * 255 + .5).astype('u1')).resize((1536, 1536), Image.LANCZOS).save(f'{OUT}/shelf_wall.png'); print('wall', im.mean((0, 1)), im.std((0, 1)))
if __name__ == '__main__': run(film('film_teal', '400', '#1f6f73', '#e0a83a', '#b8412b'), film('film_grey', '125', '#2c2b29', '#8c8778', '#c9c2ae', '#dcd7c8', 'BLACK & WHITE 135', '24'), roll, spine('shelf_spine_a', 140, 25, 'NOTES ON LIGHT', ''), spine('shelf_spine_b', 128, 19, 'A YEAR OF SUNDAYS', '', '#d8cba6'), envelope, strip, cap, wall)
