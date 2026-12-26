"""1950s twin-lens reflex, 75 mm wide, 130 mm tall, hood open. blender/blender.sh -P blender/twin.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
fresh()
GY, GZ, ZD = -10.5, 54., 51.          # middle and height of the ground glass, height of the top deck
BRASS = dict(col='#b39355', rough=.3, metal=1., r=1.5, amt=.6, soft=.2, chip=.8); STEEL = dict(col='#a9a79f', rough=.34, metal=1., r=.55, amt=.78, soft=.3, chip=.75)
T_ = sheet('twin_top', 'top', (0, 38.7, 51.6), (76, 14), 2., metal=1., rough=.25); FR = sheet('twin_front', 'front', (0, 39, 0), (76, 130), 13., metal=1., rough=.28); RE = sheet('twin_rear', 'back', (0, GY - 32, 77.2), (62, 44), 3., paint=False, facing=.6)
HOT = [((37, -44, 50), 13, .8), ((-37, -44, 50), 13, .8), ((35, 44, 50), 10, .8), ((-35, 44, 50), 10, .8), ((0, 45, 51), 9, .35), ((36, -44, -64), 14, .9), ((-36, -44, -64), 14, .9), ((28, 38, 51), 9, .5)]
enam = skin('enam', '#0d0d0e', .27, 0., vary=.08, grain=('peel', .7, .006), wear=BRASS, dirt=.6, dirtcol='#4a4034', dist=1.3, dust=.2, grease=.2, scratch=.4, scratchcol='#6d655a', rnd=.35, decals=(T_, FR), hot=HOT)
hood = skin('hood', '#101011', .43, 0., vary=.1, grain=('vdi', .35, .012), wear=STEEL, dirt=.55, dirtcol='#5a4f40', dist=1.6, dust=.26, grease=.16, scratch=.7, scratchcol='#8d8a83', rnd=.12, decals=(RE,), hot=[((0, 22, 108), 16, .5), ((30, 21, 105), 13, .75), ((-30, 21, 105), 13, .75), ((29, -41, 92), 9, .65), ((-29, -41, 92), 9, .65)])
leather = skin('leather', '#131110', .5, 0., vary=.12, tone=('#231c17', .5), grain=('leather', 1.45, .34), wear=None, dirt=.6, dirtcol='#4f463a', dist=1.5, dust=.2, grease=.25, scratch=.12, rnd=0, hot=[((35, -30, -20), 26, .5), ((-35, -30, -20), 26, .5)])
chrome = skin('chrome', '#d2cfc8', .12, 1., vary=.03, wear=dict(BRASS, amt=.3, r=.6, chip=.75), dirt=.65, dirtcol='#2a2118', dist=.9, dust=.08, grease=.25, scratch=.5, scratchcol='#8d867a', rnd=.2)
satin = skin('satin', '#c9c6be', .31, 1., vary=.03, grain=('vdi', .1, .003), wear=dict(BRASS, amt=.32, r=.6), dirt=.6, dirtcol='#2a2118', dist=.9, dust=.08, grease=.2, scratch=.45, scratchcol='#8d867a', rnd=.2, decals=(wrap('twin_knob', (-1, 0, 0), (-39.7, -8, 20), 14.4, (0, 0, 1), (2 * math.pi * 14.4, 7.4)),))
blk = skin('blk', '#111112', .33, 0., vary=.05, wear=dict(BRASS, r=.5, amt=.42), dirt=.45, dirtcol='#4a4034', dust=.12, grease=.12, scratch=.25, rnd=.15, decals=(sheet('twin_lens_v', 'front', (0, 45, 25), (44, 44), 5.), sheet('twin_lens_t', 'front', (0, 45, -17), (44, 44), 5.), sheet('twin_speeds', 'front', (0, 38, -17), (60, 60), 3.)))
inner = skin('inner', '#0a0a0a', .75, 0., dirt=0, dust=.05, grease=0, scratch=0, rnd=0)
strap = skin('strap', '#3f2415', .55, 0., vary=.16, tone=('#24140c', .7), grain=('leather', .7, .05), wear=dict(col='#8a6440', rough=.75, metal=0., r=.7, amt=.5, soft=.4, chip=.5), dirt=.5, dist=1., dust=.08, grease=.3, scratch=.4, scratchcol='#7d5a3c', rnd=.3)
thread = skin('thread', '#b79a6c', .8, 0., vary=.2, dirt=.6, dust=.05, grease=0, scratch=0, rnd=0)
red = skin('red', '#a02a18', .35, 0., dirt=.4, dust=.05, rnd=.1)
def B(x, z, y=-45.): return at('back', x, y, z)
def F(x, z, y=33.): return at('front', x, y, z)
def T(x, y, z=ZD): return at('top', x, y, z)
R_ = lambda y, z, x=35.: at('right', x, y, z); L_ = lambda y, z, x=-35.: at('left', x, y, z)
# ---------------------------------------------------------------- box, door, leather
zc, zh = -8.5, 113.
main = obj('main', xf(prism(rrect(70, zh, 4.5, 8), 0, 61.4, .4, .3, 3), B(0, zc, 23)), enam, dens=.9)
door = obj('door', xf(prism(rrect(70, zh, 4.5, 8), 0, 6.2, .25, 2.2, 5), B(0, zc, -38.8)), enam)
obj('gap', xf(prism(rrect(69, zh - 1, 4, 8), 0, 1.2), B(0, zc, -38)), inner, dens=.2)
obj('lb', xf(prism(rrect(61, 96, 3.2, 6), -.3, .75, 0, .45, 3), B(0, zc - 1)), leather, dens=.85)
for f, y0 in ((R_, -8), (L_, -8)): obj('ls', xf(prism(rrect(55, 97, 3.2, 6), -.3, .75, 0, .45, 3), f(y0, zc - 2)), leather, dens=.9)
pl = obj('plate', xf(prism(rrect(48, 34, 1.4, 5), 0, 1.15, 0, .2, 2), B(0, -20)), skin('plate', '#b9b4a4', .36, .9, vary=.05, dirt=.5, dirtcol='#3a3024', dust=.06, grease=.25, scratch=.8, scratchcol='#e6e0d0', rnd=.12, decals=(sheet('twin_plate', 'back', (0, -46.1, -20), (48, 34), .6, rough=.42, metal=.35, fade=.7),)), dens=1.1)
for x in (-21.8, 21.8):
    for z in (-34.8, -5.2): obj('rivet', xf(lathe([(.75, -.1), (.75, .1, .08), (0, .42)], 14), B(x, z, -46.15)), satin, dens=.7)
# hinge and catch of the back
for x in (-22, 0, 22): obj('hinge', xf(lathe([(1.7, -7), (1.7, 7)], 20), at('right', x, -42.2, 49.1)), satin, dens=.7)
obj('catch', xf(prism(rrect(20, 7, 2, 6), -.2, 1.8, 0, .7, 3), B(0, -58)), satin, dens=.8); [obj('crib', xf(prism(rrect(14, .7, .34, 3), 1.6, 2.3, 0, .25, 2), B(0, -58 + i * 1.6)), satin, dens=.6) for i in (-1, 0, 1)]
# ---------------------------------------------------------------- top deck, name ledge, hood seat
obj('deck', xf(prism(rrect(72.5, 69, 4.2, 8), -2.8, 0, .4, .7, 3), T(0, GY - .3)), enam, dens=.9)
LYc = 38.7; ledge = obj('ledge', xf(prism(shift(poly_round([(-35.5, -10.6), (35.5, -10.6), (35.5, 10.6), (-35.5, 10.6)], [3, 3, 5.5, 5.5], 9), 0, -5.1), -6.2, .6, .5, 1.3, 4, crown=.1), T(0, LYc)), enam, dens=1.25)
obj('fascia', xf(prism(shift(rrect(70, 11, 2, 5), 0, 0), -17, -5, 0, 0), T(0, 28)), enam, dens=.7)
obj('nameline', xf(prism([(p, n) for p, n in rrect(41, 7.6, 1.2, 5)], .3, .78, 0, .1, 1), T(0, LYc)), chrome, dens=.7); PARTS[-1]; cut(PARTS[-1], xf(prism(rrect(40.2, 6.8, .9, 5), -1, 3), T(0, LYc)))
seat = obj('seat', xf(prism(rrect(68.5, 67, 3.6, 7), -.5, 8.2, .3, .8, 3), T(0, GY)), hood, dens=1.1); cut(seat, xf(prism(rrect(61.2, 61.2, 1.2, 4), .5, 20), T(0, GY)))
rim = obj('rim', xf(prism(rrect(61.0, 61.0, 1.1, 4), .5, 3.7, 0, .5, 3), T(0, GY)), chrome, dens=1.3); cut(rim, xf(rr(56, 56, .5, [(0, -2), (0, 3.0), (.7, 3.9)], 3), T(0, GY)))
obj('floor', xf(prism(rrect(57, 57, .6, 3), .4, 1.6), T(0, GY)), inner, dens=.15)
quad('screen', 'top', 0, GY, ZD + 2.55, 56, 56, plain('screen_mat', '#0c0d0e', .55)); gm = picture('grid', f'{TEX}/twin_grid_c.png', .08, alpha=True); gm['glass'] = 1; quad('grid', 'top', 0, GY, ZD + 3.05, 56, 56, gm)
for sx in (-1, 1):
    for sy in (-1, 1): obj('clip', xf(prism(rrect(6.4, 3.2, .8, 4), 3.5, 4.1, 0, .2, 2), T(sx * 27.8, GY + sy * 28.6, ZD) @ Matrix.Rotation(rad(-45 * sx * sy), 4, 'Z')), satin); screw('clipscrew', 'top', sx * 28.3, GY + sy * 28.8, ZD + 4.05, 2.1, satin, 'slot', rot=40 * sx + 25 * sy)
# ---------------------------------------------------------------- hood: four sheets on their hinges
H0 = ZD + 8.6; G = 30.6; HL = 49.
def leaf(name, M, bm, d=1.35): return obj(name, xf(bm, M), hood, dens=d)
# front lid: a pan with a folded lip, leaning a little forward; the magnifier folded against it
MF = Matrix.Translation((0, GY + G, H0)) @ Matrix.Rotation(rad(-2.5), 4, 'X') @ at('back', 0, 0, 0)
lid = leaf('lid', MF, prism(shift(rrect(62.6, HL, 4.5, 7), 0, HL / 2 + .1), -.7, 5.2, 0, .3, 2)); cut(lid, xf(prism(shift(rrect(61.2, HL - 1.4, 3.8, 7), 0, HL / 2 + .1), 0, 9), MF))
for x, w in ((-13, 14), (13, 14)): obj('stiff', xf(prism(shift(rrect(w, 2.2, 1.05, 5), x, HL - 5), -.2, .55, 0, .5, 3), MF), hood, dens=.9)
LM = MF @ Matrix.Translation((0, 19.6, 2.6)); obj('loupe', xf(lathe([(15.8, -1.2, .4), (15.8, 1.3, .5), (13.4, 1.3, .3), (12.9, .5), (12.9, -.6), (13.4, -1.2)], 64, closed=True), LM), hood, dens=1.2)
obj('loupearm', xf(prism(shift(rrect(11, 13, 2.2, 5), 0, 20), -.5, .5, .1, .15, 2), LM), hood); obj('loupepin', xf(lathe([(1.2, -9.5), (1.2, 9.5)], 16), LM @ Matrix.Translation((0, 25.4, .2)) @ Matrix.Rotation(rad(90), 4, 'Y')), chrome, dens=.8); obj('spring', xf(sweep([(1.75 * math.cos(a), 1.75 * math.sin(a), -5 + a * .52) for a in np.linspace(0, 2 * math.pi * 3, 40)], [(.28 * math.cos(b), .28 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 6, endpoint=False)]), LM @ Matrix.Translation((4, 25.4, .2)) @ Matrix.Rotation(rad(90), 4, 'Y')), satin, dens=.5)
obj('loupeglass', xf(lathe([(12.95, -.5), (9, .35), (5, .75), (0, .9)], 40), LM), glass('glass_loupe', '#dfe6e2', .03, .1), 'glass_loupe', glass=True)
# side sheets with their curved top edge
def side(sx):
    P = [(-29.6, 0), (29.6, 0), (29.6, 43)]; P += [(29.6 - t * 46 - 1, 43 - 13 * (3 * t * t - 2 * t ** 3) + .0) for t in np.linspace(.04, 1, 16)] + [(-29.6, 30)]
    M = Matrix.Translation((sx * G, GY, H0)) @ Matrix.Rotation(rad(2.2 * sx), 4, 'Y') @ at('right', 0, 0, 0); o = leaf('side', M, prism(poly_round(P, [.6, .6, 2.5] + [0] * 16 + [2.5], 4), -.35, .35, .1, .1, 1)); return o
side(1); side(-1)
MB = Matrix.Translation((0, GY - G, H0)) @ Matrix.Rotation(rad(1.8), 4, 'X') @ at('back', 0, 0, 0); rear = leaf('rear', MB, prism(shift(rrect(60, 33, 1.8, 5), 0, 16.5), -.35, .35, .1, .1, 1)); cut(rear, xf(prism(shift(rrect(8, 8, .8, 4), 0, 21), -3, 3), MB))
for a, y, x, l in (('right', GY + G + .4, 0, 27), ('right', GY - G - .3, 0, 27), ('front', GY, G + .3, 26), ('front', GY, -G - .3, 26)):
    for k in (-1, 0, 1): obj('knuckle', xf(lathe([(1.15, -l / 3.4), (1.15, l / 3.4)], 14), at(a, k * l * .72 if a == 'right' else x, y + (k * l * .72 if a == 'front' else 0), H0 + .1)), hood, dens=.6)
for sx in (-1, 1): screw('seatscrew', 'left' if sx < 0 else 'right', sx * 34.2, GY + 12, ZD + 4.2, 2.4, satin, 'slot', rot=30); screw('seatscrew', 'left' if sx < 0 else 'right', sx * 34.2, GY - 20, ZD + 4.2, 2.4, satin, 'slot', rot=105)
# ---------------------------------------------------------------- release and counter on the ledge
sx = 27.4; cut(ledge, xf(prism(circ(4.9, 40), -5, 4), T(sx, LYc)))
obj('relring', xf(lathe([(4.8, -4), (4.8, 1.5, .35), (4.1, 1.5, .25), (3.75, .5), (3.75, -3.8), (0, -3.8)], 38), T(sx, LYc)), chrome, dens=1.1)
obj('shutter', xf(lathe([(3.55, -3), (3.55, 2.6, .6), (1.9, 2.9, .2), (1.35, 2.2), (1.2, .4), (0, .3)], 40), T(sx, LYc)), chrome, 'shutter', dens=1.8); pivot('shutter', (sx, LYc, ZD + 2.8))
cut(ledge, xf(prism(rrect(8.4, 6.2, 1.2, 5), -4, 4), T(-27.4, LYc))); o = obj('ctrim', xf(prism(rrect(8.2, 6.0, 1.1, 5), -3, 1.0, 0, .3, 3), T(-27.4, LYc)), chrome, dens=1.1); cut(o, xf(rr(6.2, 4.2, .5, [(-.1, -2.2), (0, .5), (.35, 1.2)], 4), T(-27.4, LYc)))
quad('counter', 'top', -27.4, LYc, ZD - 1.2, 6.1, 4.1, plain('counter_mat', '#e4dfd0', .5)); quad('glass_counter', 'top', -27.4, LYc, ZD + .55, 6.3, 4.3, glass('glass_clear', '#101010', .04, .08), 'glass_counter')
# ---------------------------------------------------------------- front standard and lenses
obj('panel', xf(prism(rrect(64, 87, 9, 10), -10, 0, 0, 1.4, 4), F(0, -10)), enam, dens=.9); obj('pleather', xf(prism(rrect(57, 79, 7, 8), -.3, .65, 0, .4, 3), F(0, -10)), leather, dens=.85)
for x in (-25.6, 25.6):
    for z in (27.5, -46.5): screw('pscrew', 'front', x, 33.6, z, 3.4, satin, 'slot', rot=x * 3 + z)
cg = glass('glass_lens', '#140a1c', .015, .3)
for z, t in ((25, 0), (-17, 1)):
    obj('flange', xf(lathe([(20.6 if t else 17.6, 0), (20.6 if t else 17.6, 5.0 if t else 3.6, .6), (17 if t else 15.5, 5.0 if t else 3.8, .2), (16, -.5)], 60), F(0, z)), blk, dens=.9)
    obj('bayonet', xf(lathe([(16.4, 3), (16.4, 8.4, .4), (15.7, 8.8, .3), (15.7, 11.4, .4), (14.1, 11.4, .35), (14.05, 7), (14.05, 1)], 60), F(0, z)), chrome, dens=1.)
    for a in (20, 140, 260): obj('blug', xf(prism([(Vector((r * math.cos(b), r * math.sin(b))), Vector((math.cos(b), math.sin(b))) * s) for r, s, L in ((17.3, 1, np.linspace(-.22, .22, 7)), (15.4, -1, np.linspace(.22, -.22, 7))) for b in L], 9.4, 11.2, .1, .2, 2), F(0, z) @ Matrix.Rotation(rad(a), 4, 'Z')), chrome, dens=.6)
    obj('barrel', xf(lathe([(14.0, 4), (14.0, 11.9, .3), (13.2, 12.1, .15), (11.3, 11.9, .1), (10.3, 9.8, .15), (9.9, 9.4), (9.6, 2), (0, 2)], 46), F(0, z)), blk, dens=1.1)
    obj('glass_lens', xf(lathe([(9.8, 8.6), (8.6, 9.6), (6.6, 10.6), (4.4, 11.25), (2.2, 11.6), (0, 11.7)], 38), F(0, z)), cg, 'glass_lens', glass=True)
    if t: obj('irisring', xf(lathe([(9.5, 3), (9.5, 6.4), (5.2, 5.2, .3), (4.4, 3.0), (0, 3)], 40), F(0, z)), blk, dens=.5)
empty('lens', (0, 33 + 11.7, -17))
for a, L, z in ((205, 25.5, 4.6), (-22, 25, 4.6)): obj('lever', xf(prism(poly_round([(17, -1.6), (L, -1.1), (L + 2.2, -2.2), (L + 3, 2.2), (L, 1.1), (17, 1.6)], [.2, .3, .9, .9, .3, .2], 4), z - 1.2, z, .1, .25, 2), F(0, -17) @ Matrix.Rotation(rad(a), 4, 'Z')), chrome, dens=.8)
obj('sync', xf(lathe([(2.6, -1), (2.6, 3.4, .3), (1.9, 3.4, .2), (1.7, 1.2), (.5, 1.2), (.5, 2.4), (0, 2.4)], 28), F(22, -44, 33.4)), chrome, dens=.7)
# ---------------------------------------------------------------- focus knob, left
KY, KZ = -8, 20
obj('kbase', xf(lathe([(17.5, -.4), (17.5, 1.0, .5), (0, 1.0)], 52), L_(KY, KZ, -35.6)), enam, dens=.7)
obj('kdrum', xf(lathe([(14.4, .5), (14.4, 8.2, .25), (0, 8.2)], 60), L_(KY, KZ)), satin, dens=1.25)
obj('kgrip', xf(prism(gear(17, .75, 50, .5), 8.2, 15.2, .4, .5, 1), L_(KY, KZ)), blk, dens=.9)
obj('kcap', xf(lathe([(14.6, 14), (14.6, 15.8, .4), (13.4, 16.1, .2), (13.1, 15.5), (0, 15.5)], 52), L_(KY, KZ)), chrome, dens=.8); obj('kdisc', xf(lathe([(12.9, 15), (12.9, 15.9, .3), (0, 15.9)], 40), L_(KY, KZ)), leather, dens=.6)
ix = obj('kindex', xf(prism(poly_round([(-3, 0), (3, 0), (1.6, 7.4), (-1.6, 7.4)], [.8, .8, .8, .8], 4), 0, .9, .1, .25, 2), at('top', -35.4, KY, KZ + 15.4, 90)), chrome, dens=1.); obj('kmark', xf(prism(poly_round([(-.8, 3), (.8, 3), (0, 6.6)], [.1, .1, .1], 2), .85, 1.02), at('top', -35.4, KY, KZ + 15.4, 90)), red)
# ---------------------------------------------------------------- film crank, right
CY, CZ = -8, 12
obj('cbase', xf(lathe([(15, -.4), (15, 2.2, .6), (12.6, 2.6, .4), (0, 2.6)], 52), R_(CY, CZ, 35.6)), enam, dens=.8); obj('cring', xf(lathe([(12.2, 2), (12.2, 4.2, .5), (8.2, 4.2, .3), (7.9, 2)], 46), R_(CY, CZ, 35.6)), chrome, dens=.8)
MC = R_(CY, CZ, 35.6) @ Matrix.Rotation(rad(190), 4, 'Z')
arm = [(math.cos(a) * 7.2, math.sin(a) * 7.2) for a in np.linspace(rad(60), rad(300), 22)] + [(31 + 4.4 * math.cos(a), 4.4 * math.sin(a)) for a in np.linspace(rad(-90), rad(90), 14)]
def nrm(P): n = len(P); return [(Vector(p), Vector((P[(i + 1) % n][1] - P[i - 1][1], P[i - 1][0] - P[(i + 1) % n][0])).normalized()) for i, p in enumerate(P)]
obj('arm', xf(prism(nrm(arm), 4.4, 7.2, .4, .8, 3), MC), chrome, 'wind', dens=1.1); obj('hub', xf(lathe([(6.2, 3), (6.2, 8.4, .5), (4.6, 8.8, .3), (0, 8.8)], 34), MC), chrome, 'wind', dens=1.); screw('hubscrew', 'right', 35.6 + 8.75, CY, CZ, 5.2, satin, 'slot', rot=35, node='wind')
obj('handle', xf(lathe([(2.0, 7), (2.0, 8.0), (4.4, 8.4, .6), (3.5, 13, 3), (4.7, 18.6, 1.4), (3, 19.6, .8), (0, 19.8)], 34), MC @ Matrix.Translation((31, 0, 0))), blk, 'wind', dens=1.); pivot('wind', (35.6 + 4, CY, CZ))
# ---------------------------------------------------------------- lugs with a short leather tab and its ring
for s, f in ((1, R_), (-1, L_)):
    M = f(-36 * 1, 38, s * 35.0); obj('lugplate', xf(prism(rrect(9, 13, 3.2, 6), -.3, 1.2, 0, .5, 3), M), chrome, dens=.8); [screw('lugscrew', 'right' if s > 0 else 'left', s * 36.1, -36, 38 + dz, 2.3, satin, 'slot', rot=dz * 30) for dz in (-4.6, 4.6)]
    pp = [(0, 6 * math.cos(a) * 0 + 5.2 * math.cos(a), 1 + 4.6 * math.sin(a)) for a in np.linspace(0, math.pi, 16)]
    obj('lugbow', xf(sweep([(p[1], 0, p[2]) for p in pp], [(1.0 * math.cos(b), 1.0 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 12, endpoint=False)], up=(0, 1, 0)), M), chrome, dens=.7)
    def tab(o, th): return [(1.0 + 4.6 + o * 0 + 0, 0)]
    path = [(-.2, 4.6 - 1.9, 0)]; C = [(3.4, -26), (3.5, -20), (3.4, -12), (3.6, -5), (3.9, -1.2), (4.7, 1.5), (6.2, 1.9), (7.6, .6), (8.2, -1.8), (7.9, -6), (7.4, -12), (7.6, -20), (8.6, -28), (10.2, -36), (11.2, -41)]
    pts = [Vector((0, z, w)) for w, z in C]; dense = []
    for i in range(len(pts) - 1):
        p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
        for t in np.linspace(0, 1, 4, endpoint=False): dense.append(.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
    dense.append(pts[-1]); obj('tab', xf(sweep(dense, [(p.x, p.y) for p, _ in rrect(8.4, 1.7, .5, 3)], up=(0, 0, 1)), M), strap, dens=.9)
    end = [(11.2, -41), (12.1, -44.5), (13.4, -45.6), (14.6, -44.0), (14.2, -40.5), (12.6, -34), (11, -28)]; pe = [Vector((0, z, w)) for w, z in end]; obj('tabback', xf(sweep(pe, [(p.x, p.y) for p, _ in rrect(8.4, 1.5, .5, 3)], up=(0, 0, 1)), M), strap, dens=.8)
    obj('dring', xf(sweep([(7.4 * math.cos(a), 5.2 * math.sin(a) + (0 if math.sin(a) < 0 else -5.2 * math.sin(a)), 0) for a in np.linspace(0, 2 * math.pi, 30, endpoint=False)], [(.75 * math.cos(b), .75 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 8, endpoint=False)], closed=True), M @ Matrix.Translation((0, -43.8, 13.0)) @ Matrix.Rotation(rad(20), 4, 'X')), chrome, dens=.6)
    for sd in (-3.2, 3.2):
        for i in range(9): z = -19.5 - i * 1.55; w = np.interp(-z, [12, 20, 28, 36], [7.4, 7.6, 8.6, 10.2]) + .85; obj('st', xf(prism(rrect(.34, 1.05, .16, 2), -.1, .16, 0, .1, 1), M @ Matrix.Translation((sd, z, w)) @ Matrix.Rotation(rad(-8 if z < -24 else 0), 4, 'X')), thread, dens=.4)
# bottom
obj('tripod', xf(lathe([(11, 0), (11, 1.6, .4), (4.2, 1.6, .2), (3.9, .2), (0, .2)], 40), at('bottom', 0, -5, -65)), chrome, dens=.4)
for x in (-28, 28):
    for y in (-36, 15): obj('foot', xf(lathe([(3, 0), (3, 1.4, .5), (0, 1.5)], 20), at('bottom', x, y, -65)), blk, dens=.3)
empty('look', (0, GY - 12, GZ + 260))
save('twin', dict(id='twin', wind=dict(axis=(1, 0, 0), angle=-360, note='one turn of the crank; negative = over the top, away from you'), shutter=dict(travel=1.4), weights=dict(top=1.15, back=.8, front=.72, left=.7, right=.7, bottom=.25), ao=22, extra=dict(knob='focus knob is part of body')))
