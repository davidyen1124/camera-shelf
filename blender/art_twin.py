from sheetart import *
W = '#e6e2d6'
def top():
    s = Sheet('twin_top', 76, 14, 40); s.text('POMELO', 0, 0, 3.5, 'futura', track=1.9, col='#d9d6cc', h=.09); s.save(.03)
def front():
    s = Sheet('twin_front', 76, 130, 24); s.text('POMELO', 0, 48.3, 3.0, 'futura', track=1.5, col='#d9d6cc', h=.1)
    s.text('MADE BY POMELO CAMERA WORKS', 0, -59.6, 1.15, 'futura', track=.35, col='#a8a498'); s.save()
def lens(n, t1, t2, r):
    s = Sheet(n, 44, 44, 34); s.ring(t1, 0, 0, r, 90, 1.35, 'futura', track=.42, col=W, h=-.05); s.ring(t2, 0, 0, r, 270, 1.35, 'futura', track=.42, col=W, h=-.05); s.save()
def speeds():
    s = Sheet('twin_speeds', 60, 60, 30); L = ['500', '250', '100', '50', '25', '10', '5', '2', '1', 'B']
    for i, t in enumerate(L): a = 38 + i * 11.6; s.text(t, 18.55 * math.cos(math.radians(a)), 18.55 * math.sin(math.radians(a)), 1.25, 'futura', rot=a - 90, col=W, h=-.06); s.line([(17.2 * math.cos(math.radians(a)), 17.2 * math.sin(math.radians(a))), (17.6 * math.cos(math.radians(a)), 17.6 * math.sin(math.radians(a)))], .18, col=W)
    for i, t in enumerate(['3.5', '4', '5.6', '8', '11', '16', '22']): a = 218 + i * 17.3; s.text(t, 18.55 * math.cos(math.radians(a)), 18.55 * math.sin(math.radians(a)), 1.25, 'futura', rot=a + 90, col='#d8b13c', h=-.06)
    s.save()
def knob():
    L = 2 * math.pi * 14.4; s = Sheet('twin_knob', L, 7.4, 34); F = ['∞', '60', '30', '20', '15', '12', '10', '8', '7', '6', '5', '4½', '4', '3½', '3.3']; m = len(F)
    for i, t in enumerate(F): x = (i - 5) * L / 17.5; s.text(t, x, .8, 2.0, 'futura' if t != '∞' else 'helvb', col='#151515', h=-.09); s.line([(x, -2.0), (x, -3.6)], .2, col='#151515', h=-.09)
    for i in range(-20, 41): x = i * L / 17.5 / 4; s.line([(x, -2.9), (x, -3.6)], .12, col='#151515', h=-.07)
    s.text('FEET', (m - 4.1) * L / 17.5, .8, 1.3, 'futura', track=.2, col='#a03020', h=-.07); s.save()
def index():
    s = Sheet('twin_index', 10, 12, 34); s.poly([(-1, 3), (1, 3), (0, .6)], col='#b8301c', h=-.08); s.save()
def plate():
    s = Sheet('twin_plate', 48, 34, 40); K = '#17140f'; s.rrect(0, 0, 48, 34, 1.2, col='#d7d2c2'); s.rrect(0, 0, 46.4, 32.4, .8, ring=.25, col=K); s.rrect(0, 13.1, 45.9, 5.2, .2, col=K); s.text('EXPOSURE GUIDE', 0, 13.1, 1.7, 'futura', track=.7, col='#d7d2c2')
    C = ['', 'SUN', 'HAZE', 'CLOUD', 'SHADE']; R = [('BEACH · SNOW', '22', '16', '11', '8'), ('LANDSCAPE', '16', '11', '8', '5.6'), ('STREET', '11', '8', '5.6', '4'), ('PEOPLE', '8', '5.6', '4', '3.5')]; X = [-15.2, -2.8, 5.0, 12.8, 20.0]
    for x, t in zip(X, C): t and s.text(t, x, 8.6, 1.25, 'futura', track=.12, col='#8c2a18')
    for j, r in enumerate(R):
        y = 5.0 - j * 4.1; s.line([(-22.8, y + 2.05), (22.8, y + 2.05)], .13, col=K)
        for i, (x, t) in enumerate(zip(X, r)): s.text(t, x if i else -22, y, 1.3 if i == 0 else 1.7, 'futura', anchor='m' if i else 'l', track=.1, col=K)
    for x in (-6.9, 1.2, 8.9, 16.4): s.line([(x, 10), (x, -9.4)], .13, col=K)
    s.line([(-22.8, -9.4), (22.8, -9.4)], .13, col=K); s.text('SHUTTER 1/100   ·   FILM 120   ·   12 PICTURES 6 × 6', 0, -12.8, 1.2, 'futura', track=.1, col=K); s.save(h=False)
def grid():
    s = Sheet('twin_grid', 56, 56, 32, 1); k = '#050505'; n = s.noise(9, 3)
    for i in range(1, 6): v = -28 + i * 56 / 6; s.line([(v, -28), (v, 28)], .13, col=k, a=.62); s.line([(-28, v), (28, v)], .13, col=k, a=.62)
    r = np.random.default_rng(5)
    for _ in range(170): x, y = r.random(2) * 55 - 27.5; q = .04 + .16 * r.random() ** 3; s.disc(x, y, q, col='#0a0806', a=.25 + .4 * r.random())
    for _ in range(16):
        x, y = r.random(2) * 50 - 25; a = r.random() * 6.3; P = []
        for i in range(14): P.append((x, y)); a += r.normal(0, .5); x += .22 * math.cos(a); y += .22 * math.sin(a)
        s.line(P, .06, col='#1a1510', a=.5)
    e = np.minimum(np.minimum(*np.mgrid[:s.H, :s.W]), np.minimum(*np.mgrid[:s.H, :s.W][:, ::-1, ::-1])) / s.k; e = np.clip(1 - e / 1.3, 0, 1) ** 2 * (.3 + .7 * n); s.a = np.maximum(s.a, e.astype('f4') * .75); s.save(h=False)
def rear():
    s = Sheet('twin_rear', 62, 44, 30)
    for sg in (-1, 1):
        s.rrect(sg * 15.5, -1, 21, 30, 1.4, ring=.7, h=.45)
        for i in range(-3, 9): x0 = sg * 15.5 - 9; y0 = -15 + i * 4.2; P = [(x0 + t, y0 + t * .62) for t in np.linspace(0, 18, 24)]; P = [(x, y) for x, y in P if -14 < y < 12]; len(P) > 2 and s.line(P, 1.1, h=.4)
    s.save(.09)
if __name__ == '__main__': run(top, front, lambda: lens('twin_lens_v', 'POMELO VIEWING LENS', '75 mm  1:3.2', 12.2), lambda: lens('twin_lens_t', 'POMELO ANASTIGMAT', '75 mm  1:3.5', 12.2), speeds, knob, index, plate, grid, rear)
