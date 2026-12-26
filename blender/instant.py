"""Rounded cream instant camera, 118 x 122 x 62 mm. blender/blender.sh -P blender/instant.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
fresh()
YB, YF = -26., 21.
SB = sheet('instant_back', 'back', (0, YB, 0), (120, 124), 9., facing=.6); SFr = sheet('instant_front', 'front', (0, YF, 0), (120, 124), 9., facing=.6); ST = sheet('instant_top', 'top', (0, -2.5, 60), (120, 52), 7., facing=.7); SLb = dict(sheet('instant_label', 'back', (13.5, YB, -22.5), (34, 25), 5.), rough=.38, fade=.25, h=False)
PL = dict(col='#efe6cc', rough=.2, metal=0., r=.8, amt=.2, soft=.35, chip=.5)
HOT = [((46, 18, -6), 26, .7), ((50, -22, 0), 22, .6), ((0, -24, 33), 12, .5), ((-40, -26, 44), 12, .4), ((-56, 0, -54), 14, .6), ((56, 0, -54), 14, .6)]
cream = skin('cream', '#ddd0ae', .4, 0., vary=.025, tone=('#d3c092', .38), grain=('vdi', .3, .008), wear=PL, dirt=.55, dirtcol='#5a4a35', dist=1.5, dust=.08, dustcol='#8f8570', grease=.2, scratch=.75, scratchcol='#8a775a', rnd=.4, decals=(SB, SFr, ST, SLb), hot=HOT)
brown = skin('brown', '#4b3b2e', .55, 0., vary=.06, grain=('vdi', .32, .014), wear=dict(col='#7b6551', rough=.34, metal=0., r=.8, amt=.4, soft=.5, chip=.5), dirt=.5, dirtcol='#91826a', dist=1.1, dust=.2, grease=.3, scratch=.3, scratchcol='#8d7760', rnd=.3, decals=(ST, SB))
coral = skin('coral', '#bf4a26', .3, 0., vary=.05, tone=('#a53d1f', .5), wear=dict(col='#d97d55', rough=.2, metal=0., r=.8, amt=.35, soft=.5), dirt=.5, dirtcol='#4a2a1c', dust=.08, grease=.35, scratch=.5, scratchcol='#d98d6a', rnd=.3, hot=[((42, 30, 14), 9, .6)])
silver = skin('silver', '#c9c6bd', .28, 1., vary=.03, grain=('brush', .12, .004, (1, 0, 0)), wear=dict(col='#efede7', rough=.16, metal=1., r=.7, amt=.4), dirt=.6, dirtcol='#3a3126', dust=.1, grease=.2, scratch=.5, scratchcol='#f1efea', rnd=.18)
gloss = skin('gloss', '#0b0b0c', .14, 0., dirt=.25, dirtcol='#4c4438', dust=.1, grease=.3, scratch=.4, rnd=.15)
black = skin('black', '#151515', .5, 0., grain=('vdi', .25, .006), dirt=.35, dirtcol='#5a5145', dust=.16, grease=.1, scratch=.2, rnd=.15)
inner = skin('inner', '#0a0a0b', .8, 0., dirt=0, dust=.05, grease=0, scratch=0, rnd=0)
lensd = skin('lensd', '#38302a', .42, 0., vary=.05, wear=dict(col='#7b6551', rough=.3, metal=0., r=.8, amt=.36, soft=.5), dirt=.45, dirtcol='#8b7c64', dust=.14, grease=.16, scratch=.3, rnd=.25, decals=(sheet('instant_lens', 'front', (-9, 33, -17), (72, 72), 8.),))
def body_f(X, Y, Z):
    k = 1 + .022 * np.clip((Z + 20) / 60, -1, 1.4); x = X * k + 0; q = np.stack([np.abs(x) - 59 + 21, np.abs(Z) - 61 + 21]); a = np.sqrt((np.maximum(q, 0) ** 2).sum(0)) + np.minimum(q.max(0), 0) - 21; e = 10.; w = np.stack([a + e, np.abs(Y + 2.5) - 23.5 + e]); d = np.sqrt((np.maximum(w, 0) ** 2).sum(0)) + np.minimum(w.max(0), 0) - e
    R = 330.; d = smax(d, np.sqrt((X * .9) ** 2 + (Y - (YB + R)) ** 2 + (Z * .8) ** 2) - R, 4); d = smax(d, np.sqrt((X * .9) ** 2 + (Y - (YF - R)) ** 2 + (Z * .8) ** 2) - R, 4)
    g = np.sqrt((np.maximum(np.abs(Z + 12) - 20, 0) * .75) ** 2 + ((X - 45.5) * .8) ** 2 + (Y - 14) ** 2) - 13.5; d = smin(d, g, 12.)            # finger grip in front
    t = np.sqrt((np.maximum(np.abs(Z + 8) - 16, 0) * .8) ** 2 + ((X - 52.5) * .95) ** 2 + (Y + 18.5) ** 2) - 9.6; d = smin(d, t, 8.)              # thumb rest behind
    l = np.sqrt((X + 9) ** 2 + (Z + 17) ** 2) - 36.; l = smax(l, np.abs(Y - 12) - 13., 5.); d = smin(d, l, 9.)                              # round lens boss
    return smin(d, rbox3(X, Y, Z, (-39.5, -22, 43.5), (12.8, 6.6, 11.2), 4.), 5.)                                                               # finder housing
base = sdf('base', body_f, (-66, -34, -66), (66, 34, 66), .85, cream, tris=26000, keep=False)
def line_y(fn, x, z, a, b): y = np.linspace(a, b, 1200); d = fn(np.full_like(y, x), y, np.full_like(y, z)); return float(y[np.argmax(d < 0)])
yb = lambda x, z: line_y(body_f, x, z, -36, -12); yf = lambda x, z: line_y(body_f, x, z, 36, 5)
def zt(x, y): z = np.linspace(66, 40, 1000); d = body_f(np.full_like(z, x), np.full_like(z, y), z); return float(z[np.argmax(d < 0)])
def B(x, z, d=0.): return at('back', x, yb(x, z) - d, z)
def F(x, z, d=0.): return at('front', x, yf(x, z) + d, z)
def part(name, mat, region, op='INTERSECT', dens=1.):
    o = bpy.data.objects.new(name, base.data.copy()); bpy.context.scene.collection.objects.link(o); o['node'] = 'body'; o['dens'] = dens; o.data.materials.clear(); o.data.materials.append(mat); PARTS.append(o); SDFS[name] = body_f; cut(o, region, op=op); return o
def slab(O, M, w0, w1): return xf(prism(O, w0, w1), M)
MB = at('back', 0, 0, 0); g_ = .22
# front and back halves with a groove between them; the film door is its own piece in the back half
DO = rrect(87, 80, 9, 9); DC = (-1.5, -15); D0 = shift(DO, *DC); D1 = shift(rrect(87 + 4 * g_, 80 + 4 * g_, 9.4, 9), *DC); YS = -3.
back = part('back', cream, slab(rrect(160, 160, 2, 2), MB, -YS + g_, 60)); front = part('front', cream, slab(rrect(160, 160, 2, 2), at('front', 0, 0, 0), YS + g_, 60)); door = part('door', cream, slab(D0, MB, 9, 60)); cut(back, slab(D1, MB, 8.4, 60))
o = part('fill', inner, slab(rrect(160, 160, 2, 2), MB, 1.5, 4.5), dens=.15); SDFS.pop('fill'); [setattr(v, 'co', Vector((v.co.x * .982, v.co.y, v.co.z * .982))) for v in o.data.vertices]
# door: a stepped field inside, hinge barrels at the foot, catch at the head
FO = shift(rrect(76, 68, 6, 8), -1.5, -15.5); ins = obj('doorstep', None or xf(prism(FO, 0, 60), MB), cream, keep=False)
def step_f(X, Y, Z):
    b = body_f(X, Y, Z); u, v = X + 1.5, Z + 15.5; q = np.stack([np.abs(u) - 38 + 6, np.abs(v) - 34 + 6]); o = np.sqrt((np.maximum(q, 0) ** 2).sum(0)) + np.minimum(q.max(0), 0) - 6; return smax(smax(b - .8, o, 1.4), -(b + .5), .1)
bpy.data.objects.remove(ins, do_unlink=True); step = sdf('step', step_f, (-44, -36, -54), (42, -14, 24), .62, cream, tris=5200)
for x in (-26, 23): obj('hinge', xf(lathe([(1.9, -6), (1.9, 6)], 20), at('right', x, yb(x, -56.4) + .9, -56.2)), brown, dens=.7)
KX, KZ = -1.5, 26.6; mk = B(KX, KZ); cut(back, xf(rr(23, 9, 4.4, [(0, -3), (0, -.5), (.6, .6)], 8), mk)); cut(door, xf(rr(23, 9, 4.4, [(0, -3), (0, -.5), (.6, .6)], 8), mk))
obj('catch', xf(prism(rrect(22.4, 8.4, 4.15, 9), -3, .7, 0, .8, 4, crown=.2), mk), brown, dens=1.1); [obj('crib', xf(prism(rrect(12, .8, .39, 3), .4, 1.35, 0, .3, 2), mk @ Matrix.Translation((0, i * 1.7, 0))), brown, dens=.7) for i in (-1, 0, 1)]
# film window in the door: yellow mark on the pack behind it
WX, WZ = -30, -12; mw = B(WX, WZ, .8)
for q in (door, step): cut(q, xf(prism(rrect(7.4, 21.4, 2.6, 7), -9, 5), mw))
wf = obj('wframe', xf(prism(rrect(7.2, 21.2, 2.5, 7), -8, .2, 0, .45, 3), mw), black, dens=1.1); cut(wf, xf(rr(4.8, 18.6, 1.4, [(0, -12), (0, -1), (.4, .4)], 6), mw))
pk = skin('pack', '#2a2a28', .5, 0., dirt=.1, dust=.05, rnd=0); obj('pack', xf(prism(rrect(10, 26, 1, 3), -7.6, -5.2), mw), pk, dens=.5); obj('packmark', xf(prism(rrect(6, 3.4, .1, 2), -5.3, -5.05), mw @ Matrix.Translation((0, 4.2, 0))), skin('mark', '#d9a92a', .5, 0., dirt=.1, rnd=0), dens=.7); quad('glass_film', 'back', WX, mw.translation.y - .1 + .3, WZ, 5.2, 19, glass('glass_film', '#2a251d', .05, .2), 'glass_film', outline=rrect(5.4, 19.2, 1.5, 5))
# ---------------------------------------------------------------- finder, counter
EX, EZ = -39.5, 43.5; e0 = B(EX, EZ); ey = yb(EX, EZ)
cut(back, xf(prism(rrect(20.6, 18.4, 4.4, 8), -13, 4), e0)); er = obj('eyering', xf(prism(rrect(20.3, 18.1, 4.3, 9), -3, .8, 0, .7, 4), e0), brown, dens=1.4); cut(er, xf(rr(15.2, 13.2, 2.4, [(0, -6), (0, -.6), (1.3, 1.0)], 8), e0))
tn = obj('tunnel', xf(prism(rrect(20.2, 18, 4.2, 7), -12.6, -1.6), e0), inner, dens=.5); cut(tn, xf(rr(14.8, 12.8, 2.1, [(-2.6, -12), (0, 0)], 7), e0))
quad('eyeglass', 'back', EX, ey + .7, EZ, 15, 13, glass('eyeglass', '#0a0a0c', .04, .25), 'eyeglass', curve=.35, n=8); empty('eye', (EX, ey + .7 - 17, EZ))
CX, CZ = 38, 43.5; mc = B(CX, CZ); cut(back, xf(prism(circ(7.4, 48), -4, 5), mc)); obj('cring', xf(lathe([(7.25, -4), (7.25, .45, .4), (5.9, .55, .3), (5.4, -.6), (5.4, -1.9), (0, -1.9)], 56), mc), brown, dens=1.2)
quad('counter', 'back', CX, mc.translation.y + 1.5, CZ, 10.8, 10.8, plain('counter_mat', '#e9e2cf', .5), 'counter', outline=circ(5.4, 48)); quad('glass_counter', 'back', CX, mc.translation.y + .35, CZ, 11, 11, glass('glass_clear', '#141210', .04, .08), 'glass_counter', outline=circ(5.5, 48), curve=0)
ml = B(-23.6, 48.5); cut(back, xf(prism(circ(1.7, 24), -1.5, 4), ml)); obj('led', xf(lathe([(1.6, -1.3), (1.6, 0, .2), (.9, .32), (0, .42)], 24), ml), plain('led', '#b8641a', .12, emit=('#b8641a', .25)), 'led', glass=True); pivot('led', tuple(ml.translation))
# ---------------------------------------------------------------- photo slot on top
TY = -2.5; TZ = zt(0, TY); mt = at('top', 0, TY, TZ); so = rrect(74, 11, 4.6, 9)
for q in (front, back): cut(q, xf(prism(rrect(74.4, 11.4, 4.8, 9), -10, 8), mt))
lip = obj('lip', xf(prism(so, -4, .75, 0, .7, 4), mt), brown, dens=1.2); cut(lip, xf(rr(66, 4.6, 1.2, [(0, -8), (0, -1.0), (1.3, 1)], 6), mt))
obj('slotfloor', xf(prism(rrect(72, 9.6, 3, 5), -10, -9), mt), inner, dens=.2)
for y in (-1, 1): obj('slotwall', xf(box(70, 1.6, 9.4), mt @ Matrix.Translation((0, y * 3.2, -5.4))), inner, dens=.35)
br = skin('bristle', '#1b1a19', .85, 0., vary=.2, grain=('brush', .16, .12, (0, 0, 1)), dirt=.2, dust=.25, grease=0, scratch=0, rnd=0); obj('seal', xf(prism(rrect(65.6, 3.6, .3, 2), -3.2, -1.5, 0, .3, 2), mt @ Matrix.Translation((0, -.75, 0))), br, dens=1.1); ls = obj('seallip', xf(prism(rrect(65.8, .9, .3, 3), -3, -.7, 0, .3, 3), mt @ Matrix.Translation((0, 1.7, 0))), silver, dens=1.2)
empty('slot', (0, TY + .55, TZ))
# ---------------------------------------------------------------- front: lens barrel, flash, release
lx, lz = -9, -17; LY = 25.0
def L(d=0.): return at('front', lx, LY + d, lz)
cut(front, xf(prism(circ(30.4, 96), -14, 12), L()))
obj('lbase', xf(lathe([(30.2, -13), (30.2, .9, .5), (28.8, 1.3, .3), (28.2, -.6), (28, -12)], 96), L()), brown, dens=.8)
obj('lbar', xf(lathe([(27.4, -12), (27.4, 6.8, .8), (26.6, 8.2, .8), (21.6, 8.2, .6), (20.8, 6.0), (20.8, -4)], 96), L()), lensd, dens=.95)
obj('lbar2', xf(lathe([(20.4, 0), (20.4, 11.0, .8), (13.2, 11.6, .8), (11.8, 8.6, .4), (9.6, 7.4, .3), (9.0, 2), (0, 2)], 88), L()), cream, dens=.9); [obj('knurl', xf(prism(gear(27.95, .55, 72, .5), .5, 5.6, .3, .3, 1), L()), lensd, dens=.6)]
obj('glass_lens', xf(lathe([(9.2, 7.0), (7.6, 8.2), (5.4, 9.1), (2.8, 9.6), (0, 9.75)], 44), L()), glass('glass_lens', '#0c0a14', .015, .3), 'glass_lens', glass=True); empty('lens', (lx, LY + 9.75, lz)); obj('iris', xf(lathe([(8.9, 2), (8.9, 5), (3.6, 3.8, .3), (3, 2.6), (0, 2.6)], 40), L()), gloss, dens=.4)
hx, hz = -8, 42.5; mf = F(hx, hz); cut(front, xf(rr(30, 15.4, 6.4, [(0, -5), (0, -.6), (1.0, .8)], 9), mf)); fb = obj('flashframe', xf(prism(rrect(29.6, 15, 6.2, 9), -5, .3, 0, .6, 3), mf), silver, dens=.8); cut(fb, xf(rr(25.6, 11, 4.2, [(-1.6, -4.4), (0, 0), (.5, 1)], 8), mf))
flm = skin('flashmat', '#dcdcd6', .12, 0., vary=.03, dirt=.25, dust=.06, grease=.12, scratch=.2, rnd=0, height=lambda q: q.m('MULTIPLY', q.m('PINGPONG', (lambda s: (q.set(s.inputs[0], q.pos), s.outputs[0])[1])(q.n('ShaderNodeSeparateXYZ')), .55), .5))
obj('flash', xf(prism(rrect(25.4, 10.8, 4.1, 8), -1.6, -.2, 0, .2, 2), mf), flm, 'flash', dens=.9); pivot('flash', tuple((mf @ Matrix.Translation((0, 0, -.2))).translation))
mv = F(EX, EZ); cut(front, xf(prism(rrect(17, 14, 3.2, 7), -7, 5), mv)); o = obj('fw', xf(prism(rrect(16.7, 13.7, 3.1, 7), -6.5, .2, 0, .5, 3), mv), gloss, dens=.8); cut(o, xf(rr(12, 9.4, 1.6, [(-1.4, -6), (0, .1), (.4, 1)], 6), mv)); quad('glass_finder', 'front', EX, mv.translation.y - .15, EZ, 12.3, 9.7, glass('glass_front', '#0c0b12', .03, .3), 'glass_front', outline=rrect(12.3, 9.7, 1.7, 6))
SX, SZ = 42, 17; ms = F(SX, SZ); n = Vector((.10, .985, .12)).normalized(); Q = Matrix.Translation(ms.translation) @ (Vector((0, 1, 0)).rotation_difference(n).to_matrix().to_4x4()) @ at('front', 0, 0, 0)
cut(front, xf(prism(circ(9.4, 56), -5, 8), Q)); obj('shring', xf(lathe([(9.2, -5), (9.2, 1.0, .6), (8.3, 1.2, .3), (7.9, .2), (7.9, -4.6), (0, -4.6)], 64), Q), silver, dens=.8); obj('shutter', xf(lathe([(7.6, -4), (7.6, 2.0, 1.0), (4.8, 2.6, 3), (0, 2.3)], 56), Q), coral, 'shutter', dens=1.2)
R3 = Q.to_3x3().normalized(); PIV['shutter'] = Matrix.Translation(Q @ Vector((0, 0, 2.2))) @ R3.to_4x4()
# ---------------------------------------------------------------- lugs with a cord stub hole, screws, tripod
for s, f in ((1, 'right'), (-1, 'left')):
    xx = np.linspace(66, 40, 1000) * s; d = body_f(xx, np.full_like(xx, -3), np.full_like(xx, 33)); X0 = float(xx[np.argmax(d < 0)]); m = at(f, X0, -3, 33)
    obj('lugplate', xf(prism(rrect(8, 13, 3.4, 6), -2, 1.2, 0, .8, 4), m), brown, dens=.8); obj('lug', xf(sweep([(0, 4.2 * math.sin(a), .6 + 3.9 * math.cos(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 15)], [(1.0 * math.cos(b), 1.0 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 12, endpoint=False)], up=(1, 0, 0)), m), silver, dens=.7)
for x, z in ((-52.2, 22), (50.5, 26), (-49, -50.5), (46.5, -52)):
    m = B(x, z); cut(back, xf(prism(circ(2.9, 28), -2.6, 6), m)); screw('screw', 'back', x, m.translation.y + 2.4, z, 4.2, silver, 'phil', rot=x * 3 + z)
cut(front, xf(prism(circ(3.7, 32), -5, 4), at('bottom', 16, 8, -60.6))) ; obj('tripod', xf(lathe([(3.65, -4.8), (3.65, -.1, .15), (3.0, -.3), (2.9, -4), (0, -4.7)], 32), at('bottom', 16, 8, -60.4)), silver, dens=.3)
bpy.data.objects.remove(base, do_unlink=True)
save('instant', dict(id='instant', wind=None, shutter=dict(travel=1.6), fine=[((EX, ey, EZ), 13, 1.2)], extra=dict(photo=dict(size=[.054, .086], note='slot +Y (three.js) is the way out'))))
