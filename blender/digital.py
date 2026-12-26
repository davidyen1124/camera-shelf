"""2003 pocket digital camera, 105 x 62 mm, bead-blasted aluminium. blender/blender.sh -P blender/digital.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
fresh()
YB, YF = -15., 12.          # back and front faces
SB = sheet('digital_back', 'back', (0, YB, 0), (105, 62), 3.); ST = sheet('digital_top', 'top', (0, 0, 31), (105, 34), 7., facing=.7); SF_ = sheet('digital_front', 'front', (0, YF, 0), (105, 62), 2.); SS = sheet('digital_side', 'right', (52.5, 0, 0), (30, 62), 1.5); SL = sheet('digital_left', 'left', (-52.5, 0, 0), (30, 62), 1.5)
HOT = [((52, -14, -30), 15, .85), ((-52, -14, -30), 13, .8), ((52, 11, -30), 14, .8), ((-52, 11, -30), 12, .7), ((-52, -14, 30), 11, .6), ((52, -13, 30), 12, .55), ((40, -14, 31), 14, .4), ((52, 0, 12), 9, .6)]
BR = dict(col='#e4e2dc', rough=.2, metal=1., r=1.1, amt=.42, soft=.3, chip=.55)
alu = skin('alu', '#c9c6bd', .39, 1., vary=.03, tone=('#bdb9ae', .5), grain=('vdi', .11, .0035), wear=BR, dirt=.36, dirtcol='#2b2620', dist=1.1, dust=.05, grease=.12, scratch=.45, scratchcol='#e9e7e2', rnd=.28, decals=(SB, ST, SF_, SS, SL), hot=HOT)
brush = skin('brush', '#cbc9c3', .30, 1., vary=.03, grain=('brush', .11, .006, (1, 0, 0)), wear=dict(BR, amt=.35), dirt=.5, dirtcol='#2b2620', dust=.04, grease=.22, scratch=.55, scratchcol='#efeeea', rnd=.18, decals=(SB, SF_))
brushv = skin('brushv', '#cbc9c3', .30, 1., vary=.03, grain=('brush', .11, .005, (0, 0, 1)), wear=dict(BR, amt=.35), dirt=.4, dirtcol='#2b2620', dust=.04, grease=.2, scratch=.5, scratchcol='#efeeea', rnd=.18)
chrome = skin('chrome', '#cfcdc8', .13, 1., vary=.02, dirt=.45, dirtcol='#2b2620', dist=.9, dust=.05, grease=.2, scratch=.45, scratchcol='#f4f3f0', rnd=.2, decals=(SB, ST))
btn = skin('btn', '#cfcdc7', .24, 1., vary=.03, wear=dict(BR, rough=.14), dirt=.5, dirtcol='#2b2620', dist=.8, dust=.03, grease=.25, scratch=.4, scratchcol='#f4f3f0', rnd=.18, decals=(SB,))
band = skin('band', '#6d6d6f', .24, 1., vary=.03, wear=dict(BR, amt=.4), dirt=.6, dirtcol='#241f1a', dust=.06, grease=.2, scratch=.5, rnd=.2, decals=(SS,))
black = skin('black', '#121214', .46, 0., grain=('vdi', .2, .006), dirt=.15, dust=.1, grease=.12, scratch=.2, rnd=.15, decals=())
gloss = skin('gloss', '#09090a', .16, 0., vary=.02, dirt=.12, dust=.06, grease=.2, scratch=.25, rnd=.15)
rubber = skin('rubber', '#2b2b2d', .72, 0., grain=('vdi', .3, .012), dirt=.35, dirtcol='#6e675a', dust=.2, grease=.05, scratch=.1, rnd=.3, decals=(SL,))
lensblk = skin('lensblk', '#17171a', .38, .0, dirt=.15, dust=.08, grease=.08, scratch=.15, rnd=.15, decals=(sheet('digital_lens', 'front', (-8, 27.4, -3), (36, 36), 6.),))
inner = skin('inner', '#0b0b0c', .7, 0., dirt=0, dust=0, grease=0, scratch=0, rnd=0)
# ---------------------------------------------------------------- shells
O = rrect(105, 62, 8.5, 12); I = rrect(104.3, 61.3, 8.2, 12)
back = obj('back', xf(prism(O, 0, 12.6, .35, 3.6, 7, crown=.18), at('back', 0, -2.4 - 0, 0)), alu)         # w0 at y = -2.4, top at y = -15
front = obj('front', xf(prism(O, 0, 11.0, .35, 3.6, 7, crown=.12), at('front', 0, 1.0, 0)), alu)
mid = obj('mid', xf(prism(I, 0, 4.4, .2, .2, 2), at('back', 0, 1.6, 0)), band, dens=.8)
def B(x, z, y=YB): return at('back', x, y, z)
# LCD bezel: a raised frame, dished in to the window
cx, cz = -21.2, -6.6
bez = obj('bezel', xf(prism(rrect(52.6, 42.4, 4.6, 8), -1.2, .75, 0, .62, 4), B(cx, cz)), brush, dens=1.1)
cut(bez, xf(rr(47.2, 37.0, 2.2, [(0, -3), (0, .15), (.75, .95)], 6), B(cx, cz))); cut(back, xf(prism(rrect(47.2, 37, 2.2, 6), -2.6, 3), B(cx, cz)))
mask = obj('lcd_mask', xf(prism(rrect(47.1, 36.9, 2.1, 5), -2.6, -1.05), B(cx, cz)), gloss); SX, SZ = cx, cz + .9
cut(mask, xf(rr(40.6, 30.5, .3, [(-.02, -4), (-.02, -1.35), (.32, -.95)], 3), B(SX, SZ)))
scr = quad('screen', 'back', SX, YB + 1.55, SZ, 40.6, 30.5, plain('screen_mat', '#0a0d12', .3), 'screen')
quad('glass_lcd', 'back', cx, YB + .35, cz, 47.1, 36.9, glass('glass_lcd', '#050505', .06, .14), 'glass_lcd', outline=rrect(47.1, 36.9, 2.1, 5))
# finder: a chrome-ringed eyepiece block with an open tunnel
fx, fz = cx, 22.6
cut(back, xf(prism(rrect(13.2, 9.6, 3.4, 6), -9.5, 3), B(fx, fz)))
fr = obj('finder_ring', xf(prism(rrect(13.0, 9.4, 3.3, 8), -1.5, 1.0, 0, .55, 4), B(fx, fz)), chrome, dens=1.5); cut(fr, xf(rr(9.6, 6.6, 1.6, [(0, -4), (0, -.1), (.8, 1.2)], 6), B(fx, fz)))
tun = obj('finder_tunnel', xf(prism(rrect(12.8, 9.2, 3.2, 6), -9.4, -.5), B(fx, fz)), inner, dens=.5); cut(tun, xf(rr(9.0, 6.2, 1.2, [(-1.6, -9.0), (0, 1)], 6), B(fx, fz)))
quad('eyeglass', 'back', fx, YB + .75, fz, 9.4, 6.4, glass('eyeglass', '#0a0a0c', .04, .25), 'eyeglass', curve=.25, n=8, outline=None)
PARTS[-1]['quad'] = 1; empty('eye', (fx, YB + .75 - 17, fz))
# lamps beside the finder
for z, c, nm in ((24.6, '#1f8a45', 'led'), (20.7, '#8f4a12', 'lamp2')):
    cut(back, xf(prism(circ(1.12, 24), -1.4, 2), B(fx + 10.2, z))); m = plain(nm, c, .12, emit=(c, .35 if nm == 'led' else .02)); o = obj(nm, xf(lathe([(.98, -1.2), (.98, -.12, .1), (.6, .06), (0, .12)], 20), B(fx + 10.2, z)), m, 'led' if nm == 'led' else 'body', glass=True); PIV['led'] = Matrix.Translation((fx + 10.2, YB, 24.6))
# speaker holes
for i in range(3):
    for j in range(5 - (i % 2)): cut(back, xf(prism(circ(.52, 14), -1.6, 2), B(9.5 + j * 2.0 + (i % 2) * 1.0, 24.6 - i * 1.75)))
# zoom rocker in its dished stadium
rx, rz = 38, 21.6
cut(back, xf(rr(18.6, 7.6, 3.79, [(0, -3), (0, -.35), (.9, .6)], 10), B(rx, rz)))
rk = obj('rocker', xf(prism(rrect(18.2, 7.2, 3.59, 10), -2.6, .85, 0, .6, 4), B(rx, rz)), btn, dens=1.3)
cut(rk, xf(sweep([(0, -6, 0), (0, 6, 0)], [(9.0 * math.sin(a), -9.0 * math.cos(a)) for a in (2 * math.pi * k / 64 for k in range(64))], up=(0, 0, 1)), B(rx, rz) @ Matrix.Translation((0, 0, 9.45))))
for s in (-1, 1): [obj('rib', xf(prism(rrect(.42, 2.6, .2, 3), 0, 1.02, 0, .16, 2), B(rx + s * 8.0 - s * i * .85, rz)), btn, dens=.8) for i in range(1)]
# four-way pad with its set button
px, pz = 30, -6
cut(back, xf(loft([[(p.x + n.x * o, p.y + n.y * o, w) for p, n in circ(11.35, 72)] for o, w in ((0, -3.2), (0, -.3), (.8, .5))]), B(px, pz)))
pad = obj('pad', xf(lathe([(11.1, -3), (11.1, .75, .5), (9.4, 1.0, 1.5), (6.2, .35, .8), (5.25, .42, .25), (5.25, -3)], 72), B(px, pz)), btn, dens=1.3)
obj('set', xf(lathe([(5.0, -3), (5.0, .75, .4), (3.2, .62), (0, .5)], 48), B(px, pz)), btn, dens=1.4)
# four round buttons
for x, z in ((15, 9), (45, 9), (15, -21), (45, -21)):
    cut(back, xf(loft([[(p.x + n.x * o, p.y + n.y * o, w) for p, n in circ(3.3, 36)] for o, w in ((0, -2.4), (0, -.2), (.55, .4))]), B(x, z))); obj('button', xf(lathe([(3.12, -2.2), (3.12, .62, .35), (1.8, .72), (0, .74)], 40), B(x, z)), btn, dens=1.4)
# ---------------------------------------------------------------- top
def T(x, y=0., z=31.): return at('top', x, y, z)
dx = 5
cut(back, xf(prism(circ(8.9, 64), -2, 6), T(dx))); cut(front, xf(prism(circ(8.9, 64), -2, 6), T(dx))); cut(mid, xf(prism(circ(8.9, 64), -2, 6), T(dx)))
obj('dial_seat', xf(lathe([(8.8, -4), (8.8, -1.1), (0, -1.1)], 48), T(dx)), black, dens=.4)
dia = obj('dial', xf(prism(gear(8.35, .28, 44, .55), -1.0, 2.6, .2, .35, 2), T(dx)), chrome, dens=1.2); obj('dial_face', xf(lathe([(7.4, 2.0), (7.4, 2.78, .12), (0, 2.78)], 64), T(dx)), skin('dialface', '#c6c4bf', .28, 1., grain=('vdi', .14, .004), dirt=.4, dust=.06, grease=.2, scratch=.45, scratchcol='#f4f3f0', rnd=.15, decals=(ST,)), dens=1.6)
sx = 30
for s in (back, front, mid): cut(s, xf(prism(circ(8.0, 64), -2.2, 6), T(sx)))
obj('sh_seat', xf(lathe([(7.95, -4), (7.95, .35, .25), (7.2, .5), (6.35, .05, .2), (6.35, -2.0), (0, -2.0)], 64), T(sx)), chrome, dens=1.1)
obj('shutter', xf(lathe([(6.1, -1.8), (6.1, 1.35, .7), (4.4, 1.55, 2), (2.2, 1.28), (0, 1.2)], 56), T(sx)), btn, 'shutter', dens=1.5); pivot('shutter', (sx, 0, 31 + 1.2))
for s in (back, front, mid): cut(s, xf(prism(rrect(9.4, 3.4, 1.69, 8), -1.3, 3), T(-15.2, -.6)))
obj('onoff', xf(prism(rrect(9.1, 3.1, 1.54, 8), -2, -.25, 0, .4, 3, crown=.2), T(-15.2, -.6)), btn)
# ---------------------------------------------------------------- front
def F(x, z, y=YF): return at('front', x, y, z)
lx, lz = -8, -3
plate = obj('plate', xf(prism(rrect(66.5, 55.5, 6.2, 10), -.6, .55, 0, .4, 3), F(-15.8, 0)), brushv, dens=.9)
for s in (front, plate): cut(s, xf(prism(circ(19.4, 96), -8, 3), F(lx, lz)))
obj('lens_base', xf(lathe([(19.2, -6), (19.2, 1.4, .3), (18.4, 2.2, .5), (17.3, 2.2, .3), (16.9, .2), (16.6, -5), (0, -5)], 96), F(lx, lz)), chrome, dens=.9)
obj('barrel1', xf(lathe([(16.2, -5), (16.2, 8.6, .35), (14.6, 8.6, .2), (14.4, 4)], 96), F(lx, lz)), skin('barrel', '#a9a7a1', .3, 1., grain=('vdi', .14, .004), wear=BR, dirt=.55, dust=.06, grease=.15, scratch=.4, rnd=.2), dens=.8)
obj('barrel2', xf(lathe([(14.0, 2), (14.0, 15.6, .4), (12.6, 15.9, .25), (12.45, 14.9), (12.45, 3)], 96), F(lx, lz)), MATS['barrel'], dens=.9)
obj('lens_face', xf(lathe([(12.4, 7), (12.4, 15.2, .2), (8.2, 14.9, .3), (7.6, 13.4, .2), (6.6, 13.2, .1), (6.1, 11.6), (5.9, 8), (0, 8)], 80), F(lx, lz)), lensblk, dens=1.1)
g = glass('glass_lens', '#0a0714', .02, .3); obj('glass_lens', xf(lathe([(6.0, 11.7), (5.2, 12.3), (4.1, 12.8), (2.8, 13.15), (1.4, 13.35), (0, 13.4)], 40), F(lx, lz)), g, 'glass_lens', glass=True); empty('lens', (lx, YF + 13.4, lz))
obj('iris', xf(lathe([(5.8, 8.2), (5.8, 10.6), (3.4, 10.1, .2), (2.4, 9.0), (0, 9.0)], 40), F(lx, lz)), gloss, dens=.5)
# finder window, flash, lamp at the front
[cut(s, xf(prism(rrect(10.4, 7.6, 1.6, 6), -6, 3), F(fx, fz))) for s in (front, plate)]; o = obj('fw', xf(prism(rrect(10.3, 7.5, 1.55, 6), -5, .4, 0, .2, 2), F(fx, fz)), black); cut(o, xf(rr(8.2, 5.4, .8, [(-1, -4.4), (0, 1)], 4), F(fx, fz))); quad('glass_finder', 'front', fx, YF, fz, 8.4, 5.6, glass('glass_clear', '#0b0c10', .03, .3), 'glass_front')
hx, hz = -38.4, 21.6
[cut(s, xf(prism(rrect(16.6, 8.6, 1.8, 6), -5, 3), F(hx, hz))) for s in (front, plate)]; o = obj('flash_well', xf(prism(rrect(16.5, 8.5, 1.75, 6), -4.6, .45, 0, .3, 2), F(hx, hz)), chrome, dens=.7); cut(o, xf(rr(14.6, 6.6, .9, [(-1.4, -4), (0, 1)], 5), F(hx, hz)))
fm = skin('flashmat', '#d9dbdc', .12, .0, vary=.03, grain=None, dirt=.2, dust=.05, grease=.12, scratch=.2, rnd=0, height=lambda q: q.m('MULTIPLY', q.m('PINGPONG', q.n('ShaderNodeSeparateXYZ') and (lambda s: (q.set(s.inputs[0], q.pos), s.outputs[0])[1])(q.n('ShaderNodeSeparateXYZ')), .35), .5))
obj('flash', xf(prism(rrect(14.5, 6.5, .9, 5), -1.4, .1, 0, .15, 2), F(hx, hz)), fm, 'flash', dens=.9); pivot('flash', (hx, YF + .1, hz))
[cut(s, xf(prism(circ(2.3, 28), -2, 3), F(4.5, 21.6))) for s in (front, plate)]; obj('aflamp', xf(lathe([(2.2, -1.6), (2.2, .5, .2), (1.6, .75), (0, .9)], 32), F(4.5, 21.6)), skin('amber', '#7a2a10', .12, 0., dirt=.2, dust=.04, rnd=.1))
# grip: a polished bar on the photographer's right
obj('grip', xf(prism(rrect(4.6, 33, 2.2, 8), -.6, 2.1, 0, 1.2, 5, crown=.25), F(39.5, -8.5)), chrome, dens=.8)
# ---------------------------------------------------------------- sides, lug, door, screws, tripod
R_ = lambda y, z: at('right', 52.5, y, z); L_ = lambda y, z: at('left', -52.5, y, z)
lug = obj('lug', merge(xf(prism(rrect(5.4, 9.6, 2.4, 6), -.5, .7, 0, .4, 3), R_(-.6, 13)), xf(sweep([(3.0 * math.sin(a), 0, .4 + 3.4 * math.cos(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 15)], [(.75 * math.cos(b), .75 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 12, endpoint=False)], up=(0, 1, 0)), R_(-.6, 13) @ Matrix.Rotation(rad(90), 4, 'Z'))), chrome)
flap = [xf(prism(rrect(9.6, 25, 1.6, 6), -.9, 3), L_(-.4, 1))]
for s in (back, front, mid): cut(s, xf(prism(rrect(9.6, 25, 1.6, 6), -.9, 3), L_(-.4, 1)))
fl = obj('flap', xf(prism(rrect(9.2, 24.6, 1.4, 6), -1.5, .12, 0, .3, 2), L_(-.4, 1)), rubber, dens=.9); cut(fl, xf(prism(rrect(4, 1.0, .5, 4), -.4, 2), L_(-.4, 11.6)))
for y, z in ((-7.2, 24), (-7.2, -23)): screw('screw', 'right', 52.45, y, z, 2.6, btn, rot=25 + z); screw('screw', 'left', -52.45, y, z, 2.6, btn, rot=70 - z)
for x in (-38, 41): screw('screw', 'bottom', x, -7.4, -30.95, 2.6, btn, rot=x)
for s in (back, front, mid): cut(s, xf(prism(circ(3.6, 32), -5, 3), at('bottom', -30, 2.5, -31)))
obj('tripod', xf(lathe([(3.55, -4.8), (3.55, -.1, .15), (2.95, -.25)] + [(2.75 + .2 * (k % 2), -.5 - k * .3) for k in range(14)] + [(0, -4.7)], 32), at('bottom', -30, 2.5, -31)), chrome, dens=.6)
# battery door seam on the right, a real slot in the shells
for s in (back, front):
    c = xf(prism(rrect(20.5, 33, 1.5, 5), -.5, 3), R_(-.2, -12.5)); q = obj('t', c, None, keep=False); cut(q, xf(prism(rrect(20.1, 32.6, 1.3, 5), -2, 5), R_(-.2, -12.5))); cut(s, q)
save('digital', dict(id='digital', wind=None, shutter=dict(travel=.9), fine=[((fx, YB, fz), 9, 1.25)]))
