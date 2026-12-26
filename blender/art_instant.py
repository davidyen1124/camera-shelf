from sheetart import *
B = '#4a3d31'; O = '#c4552f'
def back():
    s = Sheet('instant_back', 120, 124, 26); s.text('OPEN', 0, 33.9, 1.7, 'helvb', track=.35, col=B, h=-.05); s.poly([(-1.1, 36.1), (1.1, 36.1), (0, 37.7)], col=O, h=-.05)
    s.text('POMELO', -12, -39.6, 4.6, 'futurac', track=1.5, h=.22); s.text('INSTANT', -12, -45.4, 1.7, 'helvb', track=.95, h=.16)
    s.text('PICTURES LEFT', 38, 34.0, 1.15, 'helvb', track=.12, col=B)
    for i in range(6):
        for j in range(2): s.disc(47.6 + j * 3.4, 10 - i * 5.0, .9, h=.35)
    s.save(.05)
def label():
    s = Sheet('instant_label', 34, 25, 44); r = np.random.default_rng(8); K = '#3b352c'; s.rrect(0, 0, 34, 25, .8, col='#ece6d4'); s.rrect(0, 9.7, 34, 5.6, .0001, col='#d9893b'); s.text('INSERT FILM PACK', -15.4, 9.8, 1.55, 'helvb', track=.12, col='#fff6e4', anchor='l')
    # step 1: door open, 2: pack in, 3: yellow marks meet
    for i, x in enumerate((-11.2, 0, 11.2)):
        s.rrect(x, 1.0, 9.6, 9.4, .7, ring=.2, col=K); s.disc(x - 3.6, 4.6, .95, col=K); s.text(str(i + 1), x - 3.6, 4.6, 1.1, 'helvb', col='#ece6d4'); s.rrect(x + .7, .2, 5.6, 6.4, .8, ring=.28, col=K)
        if i == 0: s.poly([(x - 2.1, -3), (x - 4.2, -2.2), (x - 4.2, 3.6), (x - 2.1, 3.4)], col='#b9ad94')
        if i == 1: s.rrect(x + .7, -.1, 3.6, 4.6, .3, col='#8f8672'); s.line([(x - 3.9, .2), (x - 1.6, .2)], .45, col=O); s.poly([(x - 1.9, .95), (x - .7, .2), (x - 1.9, -.55)], col=O)
        if i == 2: s.rrect(x + .7, -.1, 3.6, 4.6, .3, col='#8f8672'); s.rrect(x + .7, 2.0, 2.6, .5, .1, col='#e2b63a'); s.line([(x - 2.6, 2.0), (x - 1.0, 2.0)], .4, col='#e2b63a')
    s.text('54 × 86 mm film only.  Do not open the back', -15.4, -6.1, 1.0, 'helvm', track=.05, col=K, anchor='l'); s.text('until the counter shows 0.', -15.4, -7.8, 1.0, 'helvm', track=.05, col=K, anchor='l'); s.text('No 0412 1225', -15.4, -10.4, 1.15, 'helvb', track=.12, col=K, anchor='l'); x = 3.2
    while x < 15.4: w = r.choice([.18, .3, .45]); s.rrect(x + w / 2, -9.4, w, 3.6, .01, col=K); x += w + r.choice([.2, .32])
    s.save(h=False)
def front():
    s = Sheet('instant_front', 120, 124, 24); s.text('POMELO', -31, 43.4, 4.2, 'futurac', track=1.3, col=B, h=-.08); s.text('INSTANT', -31, 37.7, 1.6, 'helvb', track=.86, col=O, h=-.05); s.save()
def lens():
    s = Sheet('instant_lens', 72, 72, 26); s.ring('POMELO LENS  60 mm  1:12.7', 0, 0, 24.6, 90, 1.7, 'helvb', track=.55, col='#d8cfb8', h=-.05); s.ring('0.6 m – ∞', 0, 0, 24.6, 270, 1.7, 'helvb', track=.55, col='#d8cfb8', h=-.05); s.save()
def top():
    s = Sheet('instant_top', 120, 52, 26)
    for x in (-39.4, 39.4): s.poly([(x - 1.2, -1.2), (x + 1.2, -1.2), (x, 1.0)], col=B, h=-.06)
    s.text('FILM OUT', 0, -9.2, 1.4, 'helvb', track=.5, col=B, h=-.05); s.save()
if __name__ == '__main__': run(back, label, front, lens, top)
