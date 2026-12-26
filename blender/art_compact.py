from sheetart import *
W = '#d8d6cf'; G = '#a9a8a2'
SEG = {'0': 'abcdef', '1': 'bc', '2': 'abged', '3': 'abgcd', '4': 'fgbc', '5': 'afgcd', '6': 'afgedc', '7': 'abc', '8': 'abcdefg', '9': 'abcdfg'}
def digits(s, t, x, y, h, col='#14180f', a=.92, sl=.1):
    """seven-segment figures"""
    w = h * .52; g = h * .035; k = h * .115
    def P(u, v): return x + u + (v) * sl, y + v
    for ch in t:
        if ch == ' ': x += w * .7; continue
        X0, X1, Y0, Y1 = 0, w, -h / 2, h / 2; S = dict(a=(X0, Y1, X1, Y1), d=(X0, Y0, X1, Y0), g=(X0, 0, X1, 0), f=(X0, 0, X0, Y1), b=(X1, 0, X1, Y1), e=(X0, Y0, X0, 0), c=(X1, Y0, X1, 0))
        for q in SEG[ch]:
            a0, b0, a1, b1 = S[q]
            if q in 'adg': L = [(a0 + g + k / 2, b0 + k / 2 * (q != 'a')), (a0 + g, b0), (a0 + g + k / 2, b0 - k / 2 * (q != 'd'))]; s.poly([P(a0 + g, b0 - (k / 2 if q == 'a' else 0) + (k / 2 if q == 'd' else 0) - (0)), P(a0 + g + k * .6, b0 + (0 if q == 'a' else k if q == 'd' else k / 2)), P(a1 - g - k * .6, b0 + (0 if q == 'a' else k if q == 'd' else k / 2)), P(a1 - g, b0 - (k / 2 if q == 'a' else 0) + (k / 2 if q == 'd' else 0)), P(a1 - g - k * .6, b0 - (k if q == 'a' else 0 if q == 'd' else k / 2)), P(a0 + g + k * .6, b0 - (k if q == 'a' else 0 if q == 'd' else k / 2))], col=col, a=a)
            else: sg = 1 if q in 'fe' else -1; s.poly([P(a0, b0 + g), P(a0, b1 - g), P(a0 + sg * k * .5, b1 - g), P(a0 + sg * k, b1 - g - k * .6), P(a0 + sg * k, b0 + g + k * .6), P(a0 + sg * k * .5, b0 + g)], col=col, a=a)
        x += w * 1.36
    return x
def back():
    s = Sheet('compact_back', 124, 68, 32); s.text('AUTO DATE', 6.0, -1.0, 1.5, 'helvb', track=.32, col=W, h=0.); 
    for x, t in ((-3.4, 'MODE'), (6.0, 'SELECT'), (15.4, 'SET')): s.text(t, x, -19.2, 1.12, 'helvb', track=.14, col=W)
    s.text('POMELO 35 AF', 6.0, -27.2, 1.5, 'helvb', track=.55, col=G, h=-.06); s.save()
def lcd():
    s = Sheet('compact_lcd', 19, 8.4, 60, 1); s.rrect(0, 0, 19, 8.4, .1, col='#8f9a84'); n = s.noise(3, 1); s.c *= (.93 + .1 * n)[..., None]
    for o, a, c in ((.12, .22, '#4c553f'), (0, .95, '#11150d')): x = digits(s, '94', -7.9 + o, -.3 - o, 3.55, c, a); x = digits(s, '12', x + .95, -.3 - o, 3.55, c, a); digits(s, '25', x + .95, -.3 - o, 3.55, c, a)
    s.text("'", -8.6, 1.4, 1.5, 'helvb', col='#11150d', a=.9); s.line([(-2.95, 3.35), (0.6, 3.35)], .0001 + .22, col='#11150d', a=.0); s.text('M', .6, 2.75, .95, 'helvb', col='#11150d', a=.9); s.save(h=False)
def top():
    s = Sheet('compact_top', 124, 44, 30); s.text('AUTO', 17.2, -7.3, 1.2, 'helvb', track=.14, col=W); s.text('OFF', 25.0, -7.3, 1.2, 'helvb', track=.14, col=W) if 0 else None
    bolt(s, 26.6, .3, 3.2, col='#e8a33a', h=-.05); s.text('POMELO', -36, .5, 3.0, 'futurac', track=1.05, col=W, h=-.06); s.text('AUTO FOCUS · MOTOR WIND', -36, -4.1, 1.05, 'helvm', track=.24, col=G, h=-.03); s.text('FRAME', 11.3, -7.3, 1.1, 'helvb', track=.14, col=W) if 0 else None; s.save()
def front():
    s = Sheet('compact_front', 124, 68, 30); s.text('POMELO', 43.8, 3.0, 3.3, 'futurac', track=1.0, col=W, h=-.05); s.text('35 AF', 43.8, -3.2, 2.5, 'helvcb', track=.3, col='#e8a33a'); s.text('AUTO DATE', 43.8, -7.6, 1.2, 'helvb', track=.3, col=W); s.save()
def lens():
    s = Sheet('compact_lens', 40, 40, 34); s.ring('POMELO LENS', 0, 0, 12.6, 90, 1.45, 'helvb', track=.45, col=W, h=-.04); s.ring('35 mm  1:3.5', 0, 0, 12.6, 270, 1.45, 'helvb', track=.4, col=W, h=-.04); s.save()
def side():
    s = Sheet('compact_left', 44, 68, 28); s.text('OPEN', -7.4, 9.5, 1.3, 'helvb', track=.2, col=W, rot=90, h=-.04); s.poly([(-8.1, 13.0), (-6.7, 13.0), (-7.4, 14.8)], col='#e8a33a'); s.save()
def film():
    L = 2 * math.pi * 12.5; s = Sheet('film_wrap', L, 40, 22); r = np.random.default_rng(3); s.rrect(0, 0, L, 40, .1, col='#e9e3d0'); s.rrect(0, 14, L, 12, .1, col='#d8532a'); s.rrect(0, 5.6, L, 4.8, .1, col='#e9a23a'); s.rrect(0, 1.9, L, 2.6, .1, col='#3f7a5a')
    for x in (-26, 0, 26): s.text('POMELO', x, 14, 4.3, 'futurab', track=.4, col='#f3ecd8', sx=.72); s.text('200', x - 5.2, -7.5, 6.6, 'helvcb', col='#23201b'); s.text('36', x + 5.8, -6.1, 3.9, 'helvcb', col='#d8532a'); s.text('EXP', x + 5.8, -10.6, 1.7, 'helvb', col='#23201b'); s.text('COLOUR FILM 135', x, -15.6, 1.45, 'helvb', track=.12, col='#23201b')
    s.save(h=False)
if __name__ == '__main__': run(back, lcd, top, front, lens, side, film)
