from sheetart import *
K = '#26272a'; ENG = -.10
def e(**k): return dict(col=K, h=ENG, **k)
b = Sheet('digital_back', 105, 62, 32)
b.text('POMELO', -44.5, 22.6, 2.3, 'futurac', track=.62, anchor='l', col='#3a3b3e', h=-.12)
# rocker
b.text('W', 32.2, 21.6, 2.1, 'helvb', **e()); b.text('T', 43.8, 21.6, 2.1, 'helvb', **e())
for x, sg in ((29.2, 1), (47.6, 0)):
    b.rrect(x, 26.85, 1.4, 1.4, .1, ring=.2, col=K, h=-.05)
    if sg: [b.rrect(x + i * .38, 26.85 + j * .38, .24, .24, .02, col=K) for i in (-1, 0, 1) for j in (-1, 0, 1)]
b.disc(46.3, 26.95, .8, .56, col=K, h=-.05); b.line([(46.85, 27.55), (47.6, 26.8)], .28, col=K, h=-.05) if 0 else None
# round pad: arrows + symbols outside it
cx, cz = 30, -6
for a in range(4): t = math.radians(90 * a); u, v = math.cos(t), math.sin(t); b.poly([(cx + u * 9.4, cz + v * 9.4), (cx + u * 7.9 - v * 1.05, cz + v * 7.9 + u * 1.05), (cx + u * 7.9 + v * 1.05, cz + v * 7.9 - u * 1.05)], **e())
b.text('SET', cx, cz, 1.75, 'helvb', track=.1, **e())
bolt(b, cx, cz + 14.0, 2.7, col=K, h=-.06); flower(b, cx, cz - 14.2, 2.7, col=K, h=-.06); timer(b, cx + 14.6, cz, 2.6, col=K, h=-.06)
b.text('+/−', cx - 14.7, cz, 1.7, 'helvb', col=K, h=-.06)
for x, z, t, ic in ((15, 9, 'MENU', None), (45, 9, 'DISP.', None), (15, -21, None, trash), (45, -21, None, play)):
    if t: b.text(t, x, z + 5.0, 1.45, 'helvb', track=.08, col=K, h=-.06)
    else: ic(b, x, z, 2.7, **e())
b.rrect(45, 9, 3.1, 2.3, .35, ring=.32, **e())
for i in (-1, 0, 1): b.line([(13.65, 9 + i * .95), (16.35, 9 + i * .95)], .34, **e())
b.save()
t = Sheet('digital_top', 105, 34, 32)
t.text('4.0', -47.2, -6.3, 3.1, 'helvcb', col='#3a3b3e', h=-.06, anchor='l'); t.text('MEGA', -40.6, -5.55, 1.25, 'helvb', track=.22, col='#3a3b3e', h=-.05, anchor='l'); t.text('PIXELS', -40.6, -7.5, 1.25, 'helvb', track=.22, col='#3a3b3e', h=-.05, anchor='l')
t.text('3x OPTICAL ZOOM', -40, 5.2, 1.05, 'helvm', track=.24, col='#3a3b3e', h=-.05)
t.text('ON/OFF', -15.2, -4.6, 1.25, 'helvb', track=.1, col=K, h=-.05)
for i in range(3): t.disc(-26.5 + i * 1.6, -5.5, .36, col='#050505', h=-.45)
t.line([(5.0, -9.55), (5.0, -8.35)], .5, col='#d8482c', h=-.06)
# dial face at 5, 0
D = 5, 0; I = [('AUTO', None), ('P', None), (None, face), (None, mount), (None, moon), (None, movie), (None, play), ('SCN', None)]
for i, (x, f) in enumerate(I):
    a = 270 - i * 45; r = 5.55; px, py = D[0] + r * math.cos(math.radians(a)), D[1] + r * math.sin(math.radians(a)); c = '#d8482c' if x == 'AUTO' else '#1d1e20'
    if x: t.text(x, px, py, 1.15 if len(x) > 1 else 1.7, 'helvb', rot=a + 90, col=c, h=-.07)
    else: f(t, px, py, 1.75, col=c, h=-.07)
t.disc(*D, 3.6, 3.42, h=-.05)
t.save()
f = Sheet('digital_front', 105, 62, 28)
f.text('POMELO', -37.5, 21.6, 3.4, 'futurac', track=1.0, col='#2d2e31', h=-.14); f.text('4.0 MEGA PIXELS', -37.5, 16.4, 1.35, 'helvb', track=.2, col='#2d2e31', h=-.05)
f.text('AF', 14.6 - 3, 26.6, 1.1, 'helvb', col='#2d2e31') if 0 else None
f.save()
l = Sheet('digital_lens', 36, 36, 36); w = '#e9e8e2'
l.ring('POMELO ZOOM LENS', 0, 0, 9.55, 90, 1.25, 'helvm', track=.42, col=w, h=-.04); l.ring('5.8 – 17.4 mm  1:2.8 – 4.9', 0, 0, 9.55, 270, 1.25, 'helvm', track=.3, col=w, h=-.04); l.disc(0, 0, 11.35, 11.2, col='#9a9a96')
l.save()
s = Sheet('digital_side', 30, 62, 28)       # right side: door seam, OPEN; left side uses the other half through its own sheet
s.text('OPEN', 4.6, -9.5, 1.4, 'helvb', track=.15, rot=90, col=K, h=-.05); s.poly([(4.1, -14.2), (5.1, -14.2), (4.6, -15.8)], col=K, h=-.05)
s.save()
q = Sheet('digital_left', 30, 62, 28)
q.text('DIGITAL', 0, 4, 1.35, 'helvb', track=.15, rot=90, col='#8c8c88', h=.0); q.text('DC IN 3V', 0, -8, 1.35, 'helvb', track=.1, rot=90, col='#8c8c88')
q.save()
