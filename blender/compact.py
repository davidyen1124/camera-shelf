"""1990s autofocus 35 mm compact, 123 x 67 x 43 mm. blender/blender.sh -P blender/compact.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
fresh()
YB, YF = -17.5, 14.5
SB = sheet('compact_back', 'back', (0, YB, 0), (124, 68), 6., facing=.6); ST = sheet('compact_top', 'top', (0, -1, 32.5), (124, 44), 5., facing=.7); SFr = sheet('compact_front', 'front', (0, 18, 0), (124, 68), 9., facing=.6); SL = sheet('compact_left', 'left', (-61, 0, 0), (44, 68), 8.)
PL = dict(col='#77777a', rough=.24, metal=0., r=1., amt=.34, soft=.5, chip=.5)
HOT = [((50, -20, -4), 24, .8), ((46, 8, 2), 26, .6), ((44, 0, 33), 15, .55), ((-60, -10, -30), 15, .6), ((60, -10, -30), 15, .6), ((-6, -20, 24), 14, .3)]
abs_ = skin('abs', '#232427', .5, 0., vary=.05, grain=('vdi', .34, .016), wear=PL, dirt=.45, dirtcol='#6b6152', dist=1.2, dust=.16, grease=.3, scratch=.3, scratchcol='#8b8b8c', rnd=.32, decals=(SB, SFr, SL), hot=HOT)
topm = skin('topm', '#74767a', .36, .55, vary=.04, grain=('vdi', .12, .003), wear=dict(PL, col='#2b2c30', rough=.35, metal=0., amt=.36, soft=.25), dirt=.4, dirtcol='#4c4438', dist=1.2, dust=.2, grease=.24, scratch=.4, scratchcol='#a5a5a8', rnd=.32, decals=(ST, SB, SFr), hot=HOT)
silver = skin('silver', '#c9c7c1', .27, 1., vary=.03, wear=dict(col='#ecebe6', rough=.16, metal=1., r=.7, amt=.4), dirt=.6, dirtcol='#2c261f', dust=.07, grease=.2, scratch=.45, scratchcol='#f0efec', rnd=.18, decals=(ST,))
gloss = skin('gloss', '#0a0a0c', .13, 0., vary=.02, dirt=.25, dirtcol='#4c4438', dust=.08, grease=.35, scratch=.45, rnd=.16, decals=(SB,))
black = skin('black', '#131315', .48, 0., grain=('vdi', .22, .006), dirt=.3, dirtcol='#5a5145', dust=.14, grease=.12, scratch=.2, rnd=.15, decals=(SB,))
rubber = skin('rubber', '#1b1b1d', .66, 0., grain=('vdi', .28, .012), wear=dict(col='#3c3c3f', rough=.36, metal=0., r=.8, amt=.4, soft=.5, chip=.4), dirt=.6, dirtcol='#77705f', dist=.9, dust=.18, grease=.3, scratch=.15, rnd=0, hot=[((49, -20, -2), 15, .8)])
inner = skin('inner', '#0a0a0b', .75, 0., dirt=0, dust=.04, grease=0, scratch=0, rnd=0)
lensb = skin('lensb', '#151518', .36, 0., dirt=.2, dust=.1, grease=.08, scratch=.2, rnd=.15, decals=(sheet('compact_lens', 'front', (-2, YF + 7, -6), (40, 40), 6.),))
# ---------------------------------------------------------------- the moulded solid, one smooth function
def crown(X, Y, Z):
    d = rbox3(X, Y, Z, (0, -1.5, 0), (61.5, 16, 33.5), 8.5); R = 420.
    d = smax(d, np.sqrt((X * .9) ** 2 + (Y - (YB + R)) ** 2 + (Z * .35) ** 2) - R, 3); d = smax(d, np.sqrt((X * .9) ** 2 + (Y - (YF - R)) ** 2 + (Z * .35) ** 2) - R, 3); d = smax(d, np.sqrt((X * .8) ** 2 + (Z - (33.5 - 700)) ** 2) - 700, 3); return d
def seam(X): return 15.6 + .0017 * X * X - .02 * X
def body_f(X, Y, Z):
    d = crown(X, Y, Z)
    t = np.sqrt((np.maximum(np.abs(Z + 3) - 13, 0) * .8) ** 2 + ((X - 49.5) * .95) ** 2 + (Y + 13.2) ** 2) - 8.6; d = smin(d, t, 7.)                         # thumb bulge
    g = np.sqrt((np.maximum(np.abs(Z + 2) - 13, 0) * .8) ** 2 + ((X - 45.5) * .75) ** 2 + (Y - 11.5) ** 2) - 8.8; d = smin(d, g, 9.)                          # grip
    e = rbox3(X, Y, Z, (-11.5, -16.5, 26.0), (12.4, 5.2, 7.25), 3.6); d = smin(d, e, 2.2)                                                                 # finder housing
    return d
base = sdf('base', body_f, (-66, -28, -38), (66, 25, 38), .7, abs_, tris=19000, keep=False)
def part(name, mat, region, op='INTERSECT', dens=1., node='body'):
    o = bpy.data.objects.new(name, base.data.copy()); bpy.context.scene.collection.objects.link(o); o['node'] = node; o['dens'] = dens; o.data.materials.clear(); o.data.materials.append(mat); PARTS.append(o); SDFS[name] = body_f; cut(o, region, op=op); return o
def band(z0, z1, y0=-40, y1=40, x0=-80, x1=80, n=48):
    """slab between two offsets of the curved seam line"""
    X = np.linspace(x0, x1, n); return loft([[(x, y, float(seam(x)) + z0) for x in X] + [(x, y, float(seam(x)) + z1) for x in X[::-1]] for y in (y0, y1)])
G_ = .16
top = part('top', topm, band(.95 + G_, 60), dens=1.05)
low = part('low', abs_, band(-90, -.95 - G_))
trim = sdf('trim', lambda X, Y, Z: np.maximum(body_f(X, Y, Z) + .26, np.abs(Z - 19) - 6.5), (-66, -28, 11), (66, 25, 27), .6, silver, tris=9000); cut(trim, band(-.95, .95), op='INTERSECT')
# door: the back of the lower body, cut away from the front shell by a real gap; hinge line at the right, catch at the left
DX = 34.5; YD = -7.4
door = bpy.data.objects.new('door', low.data.copy()); bpy.context.scene.collection.objects.link(door); door['node'] = 'body'; door['dens'] = 1.; PARTS.append(door); SDFS['door'] = body_f
def boxat(x0, x1, y0, y1, z0, z1): b = box(x1 - x0, y1 - y0, z1 - z0); b.transform(Matrix.Translation(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))); return b
cut(door, boxat(-90, DX, -60, YD, -60, 60), op='INTERSECT'); cut(low, boxat(-90, DX + 2 * G_, -60, YD + 2 * G_, -60, 60))
gap = o = part('gapfill', inner, boxat(-90, DX + 4, -60, YD + 3, -29, 17), dens=.2); SDFS.pop('gapfill'); [setattr(v, 'co', Vector((v.co.x * .985, (v.co.y + 1.5) * .965 - 1.5, v.co.z * .985))) for v in o.data.vertices]
def yb(x, z):
    """back surface of the moulding at x, z"""
    y = np.linspace(-28, -10, 721); d = body_f(np.full_like(y, x), y, np.full_like(y, z)); i = np.argmax(d < 0); return float(y[i])
def yf(x, z): y = np.linspace(26, 8, 721); d = body_f(np.full_like(y, x), y, np.full_like(y, z)); return float(y[np.argmax(d < 0)])
def zt(x, y): z = np.linspace(38, 24, 561); d = body_f(np.full_like(z, x), np.full_like(z, y), z); return float(z[np.argmax(d < 0)])
def B(x, z, d=0.): return at('back', x, yb(x, z) - d, z)
def F(x, z, d=0.): return at('front', x, yf(x, z) + d, z)
def T(x, y, d=0.): return at('top', x, y, zt(x, y) + d)
# ---------------------------------------------------------------- thumb pad: ribs moulded on the bulge
PX, PZ = 48.6, -3.5
def pad_f(X, Y, Z):
    b = body_f(X, Y, Z); q = np.stack([np.abs(X - PX) - 6.6 + 3, np.abs(Z - PZ) - 15.6 + 3]); o = np.sqrt((np.maximum(q, 0) ** 2).sum(0)) + np.minimum(q.max(0), 0) - 3; rb = np.clip(.5 + .5 * np.cos((X - PX) * 2 * np.pi / 2.35), 0, 1) ** .6 * np.clip((-(o + 1.0)) / 1.0, 0, 1)
    return smax(smax(b - .2 - 1.0 * rb, o, .5), -(b + 1.2), .1)
cut(low, xf(prism(rrect(13.9, 31.9, 3.35, 6), -1.1, 12), at('back', PX, yb(PX, PZ) + 1.2, PZ))) if 0 else None
sdf('pad', pad_f, (PX - 8, -27, PZ - 17.5), (PX + 8, -10, PZ + 17.5), .24, rubber, tris=7000, dens=1.0)
# ---------------------------------------------------------------- film window with the cassette standing behind it
WX, WZ = -46.5, -4.5; w0 = B(WX, WZ)
cut(door, xf(prism(rrect(8.4, 25.4, 2.4, 7), -9, 6), w0)); cut(gap, xf(prism(rrect(8.0, 25.0, 2.3, 5), -30, 6), w0)); wf = obj('wframe', xf(prism(rrect(8.2, 25.2, 2.3, 7), -8.5, .25, 0, .5, 3), w0), black, dens=1.1); cut(wf, xf(rr(5.6, 22.4, 1.5, [(0, -12), (0, -1.0), (.5, .5)], 6), w0))
cas = obj('cassette', xf(lathe([(12.5, -19.5), (12.5, 19.5)], 72), Matrix.Translation((WX - .5, yb(WX, WZ) + 3.4 + 12.5, WZ))), skin('film', '#e9e3d0', .42, 0., vary=.03, dirt=.12, dust=.05, scratch=.3, rnd=0, decals=(dict(wrap('film_wrap', (0, 0, 1), (WX - .5, yb(WX, WZ) + 15.9, WZ), 12.5, (.28, -1, 0), (2 * math.pi * 12.5, 40)), h=False, fade=.2),)), dens=.9); cas['nocull'] = 0
obj('spool', xf(lathe([(3.4, 19), (3.4, 23), (0, 23)], 20), Matrix.Translation((WX - .5, yb(WX, WZ) + 15.9, WZ))), black, dens=.2)
quad('glass_film', 'back', WX, yb(WX, WZ) + .55, WZ, 6.0, 22.8, glass('glass_film', '#2a251d', .05, .22), 'glass_film')
# ---------------------------------------------------------------- date back: recessed gloss panel, LCD, three pin buttons
QX, QZ = 6., -9.2; q0 = B(QX, QZ)
cut(door, xf(prism(rrect(38, 24.5, 3.4, 8), -2.2, 6), q0)); cut(gap, xf(prism(rrect(37.4, 23.9, 3.2, 6), -2.3, 6), q0)); pan = obj('datepanel', xf(prism(rrect(37.7, 24.2, 3.25, 8), -2.4, -.15, 0, .3, 2, crown=.12), q0), gloss, dens=1.25)
LZ = QZ + 1.9 - 1.0; q1 = at('back', QX, yb(QX, QZ), LZ)
cut(pan, xf(rr(21.4, 9.6, 1.2, [(0, -2.0), (0, -.6), (.35, .5)], 5), q1)); obj('lcd', xf(prism(rrect(21, 9.2, 1.0, 5), -2.35, -1.3), q1), skin('lcdm', '#7d8873', .34, 0., vary=.02, dirt=.0, dust=.0, grease=.05, scratch=0, rnd=0, decals=(sheet('compact_lcd', 'back', (QX, yb(QX, QZ) + 1.3, LZ), (19, 8.4), .4, h=False, fade=0.),)), dens=1.6)
quad('glass_lcd', 'back', QX, yb(QX, QZ) + .45, LZ, 21.2, 9.4, glass('glass_lcd', '#101410', .05, .1), 'glass_lcd', outline=rrect(21.2, 9.4, 1.1, 4))
for x in (-3.4, 6., 15.4):
    m = at('back', x, yb(QX, QZ), QZ - 7.4); cut(pan, xf(rr(4.4, 2.6, 1.29, [(0, -1.6), (0, -.4), (.3, .3)], 6), m)); obj('pin', xf(prism(rrect(4.1, 2.3, 1.14, 6), -2, -.05, 0, .35, 3), m), silver, dens=1.1)
# ---------------------------------------------------------------- finder
EX, EZ = -11.5, 26.0; e0 = B(EX, EZ); ey = yb(EX, EZ)
cut(top, xf(prism(rrect(18.6, 13.6, 3.0, 7), -12, 4), e0)); er = obj('eyering', xf(prism(rrect(18.3, 13.3, 2.9, 8), -3, .9, 0, .7, 4), e0), rubber, dens=1.5); cut(er, xf(rr(14.2, 10.2, 1.7, [(0, -6), (0, -.5), (.95, 1.1)], 6), e0)); SDFS.pop('eyering', None)
tn = obj('tunnel', xf(prism(rrect(18.2, 13.2, 2.8, 6), -11.6, -1.5), e0), inner, dens=.5); cut(tn, xf(rr(13.8, 9.8, 1.4, [(-2.2, -11.0), (0, 0)], 6), e0))
quad('eyeglass', 'back', EX, ey + .55, EZ, 14.0, 10.0, glass('eyeglass', '#0a0a0c', .04, .25), 'eyeglass', curve=.3, n=8); empty('eye', (EX, ey + .55 - 17, EZ))
for z, c, nm in ((27.8, '#1f8a45', 'led'), (22.4, '#a4520f', 'lamp2')):
    m = B(4.7, z); cut(top, xf(rr(3.0, 3.0, 1.49, [(0, -1.6), (0, -.2), (.3, .3)], 6), m)); g = plain(nm, c, .1, emit=(c, .3 if nm == 'led' else .03)); obj(nm, xf(lathe([(1.35, -1.4), (1.35, -.1, .15), (.8, .16), (0, .24)], 22), m), g, 'led' if nm == 'led' else 'body', glass=True)
    if nm == 'led': pivot('led', tuple(m.translation))
# ---------------------------------------------------------------- top: release, counter, flash key
SX, SY = 43.5, -1.5; m = T(SX, SY); cut(top, xf(prism(oval(9.6, 6.6, 64, 2.2), -3.6, 6), m)); obj('shseat', xf(prism(oval(9.5, 6.5, 64, 2.2), -5, -2.4), m), black, dens=.4)
r_ = obj('shring', xf(prism(oval(9.5, 6.5, 64, 2.2), -3, .55, 0, .45, 3), m), silver, dens=1.); cut(r_, xf(prism(oval(8.5, 5.5, 64, 2.2), -5, 3), m))
obj('shutter', xf(prism(oval(8.3, 5.3, 64, 2.2), -2.2, .95, 0, .9, 5, crown=.55), m), topm, 'shutter', dens=1.5); pivot('shutter', tuple((m @ Matrix.Translation((0, 0, 1.2))).translation))
CX, CY = 11.5, -1.5; m = T(CX, CY); cut(top, xf(prism(rrect(13, 9.4, 1.8, 6), -3, 5), m)); cp = obj('cpanel', xf(prism(rrect(12.8, 9.2, 1.7, 6), -3.2, -.05, 0, .25, 2), m), gloss, dens=1.); cut(cp, xf(rr(8.6, 5.6, .6, [(0, -2.6), (0, -.7), (.3, .4)], 4), m))
quad('counter', 'top', CX, CY, m.translation.z - 1.6, 8.4, 5.4, plain('counter_mat', '#8f9a84', .35)); quad('glass_counter', 'top', CX, CY, m.translation.z - .35, 8.7, 5.7, glass('glass_clear', '#101410', .05, .1), 'glass_counter'); obj('cfloor', xf(prism(rrect(12, 8.4, 1, 4), -3.1, -1.95), m), inner, dens=.2)
m = T(26.6, -1.0); cut(top, xf(rr(8, 8, 3.99, [(0, -2.2), (0, -.3), (.5, .4)], 10), m)); obj('flashkey', xf(lathe([(3.8, -2), (3.8, .55, .4), (2.4, .62), (0, .5)], 44), m), topm, dens=1.4)
# ---------------------------------------------------------------- front: cover, lens, windows, flash
lx, lz = -2, -6; LY = yf(lx, lz)
def Fm(x, z, d=0.): return at('front', x, LY + d, z)
CO = poly_round([(26.2, -28.5), (54, -28.5), (55, 29), (26.2, 29), (31.5, 8), (32.4, -6)], [4, 10, 9, 4, 30, 30], 10)
def cov_f(X, Y, Z):
    b = body_f(X, Y, Z); u = -X; o = poly_sdf(u, Z, [p for p, _ in CO]); return smax(smax(b - 1.5, o, 1.6), -(b + .3), .1)
def poly_sdf(U, V, P):
    d = np.full(U.shape, 1e9, 'f4'); s = np.ones(U.shape, bool); n = len(P)
    for i in range(n):
        a, b = P[i], P[(i + 1) % n]; ex, ey_ = b.x - a.x, b.y - a.y; wx, wy = U - a.x, V - a.y; t = np.clip((wx * ex + wy * ey_) / (ex * ex + ey_ * ey_), 0, 1); d = np.minimum(d, (wx - ex * t) ** 2 + (wy - ey_ * t) ** 2); c1, c2, c3 = V >= a.y, V < b.y, ex * wy > ey_ * wx; f = (c1 & c2 & c3) | (~c1 & ~c2 & ~c3); s ^= f
    return np.where(s, 1, -1) * np.sqrt(d)
sdf('cover', cov_f, (-62, 5, -33), (-22, 24, 33), .6, topm, tris=5200, dens=.9)
for s in (low, top): cut(s, xf(prism(circ(18.2, 88), -12, 8), Fm(lx, lz)))
obj('lring', xf(lathe([(18.0, -8), (18.0, 1.6, .5), (17.0, 2.2, .4), (15.4, 2.2, .3), (15.0, 1.2), (14.8, -7)], 88), Fm(lx, lz)), silver, dens=.9)
obj('lface', xf(lathe([(14.7, -8), (14.7, 4.6, .5), (13.9, 5.0, .2), (11.4, 4.8, .2), (10.6, 3.2, .2), (9.8, 3.0, .15), (7.6, .4), (7.4, -6), (0, -6)], 88), Fm(lx, lz)), lensb, dens=1.05)
obj('glass_lens', xf(lathe([(7.5, .5), (6.4, 1.5), (4.8, 2.3), (3.2, 2.8), (1.6, 3.05), (0, 3.15)], 44), Fm(lx, lz)), glass('glass_lens', '#120a1a', .015, .3), 'glass_lens', glass=True); empty('lens', (lx, LY + 3.15, lz)); obj('iris', xf(lathe([(7.3, -6), (7.3, -2.2), (3.4, -3.2, .3), (2.8, -4.4), (0, -4.4)], 40), Fm(lx, lz)), gloss, dens=.4)
# dark window strip above the lens and the flash, in the top cover's front
hx, hz = 9.0, 22.4; WM = at('front', hx, yf(hx, hz), hz)
cut(top, xf(prism(rrect(45, 10.2, 2.6, 7), -4, 8), WM)); st = obj('strip', xf(prism(rrect(44.7, 9.9, 2.5, 7), -4.2, .35, 0, .4, 3), WM), gloss, dens=.9)
for x, w, h, nm in ((-20.5, 9.6, 6.6, 'fw'), (-8.2, 5.4, 5.4, 'af1'), (-.6, 5.4, 5.4, 'af2')):
    m = WM @ Matrix.Translation((-(x + 0) if 0 else -x - 0, 0, 0)); cut(st, xf(rr(w, h, 1.0 if nm == 'fw' else 2.69, [(-.6, -3.6), (0, .2), (.3, 1)], 6), m)); quad('glass_' + nm, 'front', hx + x, WM.translation.y - .1, hz, w + .2, h + .2, MATS.get('glass_front') or glass('glass_front', '#0c0b12', .03, .3), 'glass_front', outline=rrect(w + .2, h + .2, 1.1 if nm == 'fw' else 2.7, 6))
fm = WM @ Matrix.Translation((-12.6, 0, 0)); cut(st, xf(rr(17.4, 7.6, 1.2, [(-1.4, -3.4), (0, .3), (.3, 1)], 5), fm)); obj('flashbowl', xf(prism(rrect(16, 6.6, 1, 4), -3.7, -3.2), fm), silver, dens=.5)
flm = skin('flashmat', '#d9dbdc', .12, 0., vary=.03, dirt=.2, dust=.06, grease=.12, scratch=.2, rnd=0, height=lambda q: q.m('MULTIPLY', q.m('PINGPONG', (lambda s: (q.set(s.inputs[0], q.pos), s.outputs[0])[1])(q.n('ShaderNodeSeparateXYZ')), .4), .5))
obj('flash', xf(prism(rrect(17.2, 7.4, 1.15, 5), -1.4, -.1, 0, .15, 2), fm), flm, 'flash', dens=.9); pivot('flash', tuple((fm @ Matrix.Translation((0, 0, -.1))).translation))
# ---------------------------------------------------------------- catch, strap lug, screws, tripod
m = at('left', -60.9, -6.5, 1); obj('catch', xf(prism(rrect(6.4, 13, 2, 6), -2, 1.2, 0, .7, 3), m), topm); [obj('cr', xf(prism(rrect(4.6, .7, .34, 3), .9, 1.65, 0, .25, 2), m @ Matrix.Translation((0, i * 1.6, 0))), topm, dens=.6) for i in (-1.5, -.5, .5, 1.5)]
m = at('right', 61.0, -1, 12.5); obj('lugplate', xf(prism(rrect(7, 11, 2.8, 6), -2, .8, 0, .5, 3), m), silver, dens=.8); obj('lug', xf(sweep([(0, 3.6 * math.sin(a), .2 + 3.6 * math.cos(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 15)], [(.8 * math.cos(b), .8 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 12, endpoint=False)], up=(1, 0, 0)), m), silver, dens=.7)
for x, z in ((-52, 25.0), (54.5, 24.5), (53.5, -26.5)):
    m = B(x, z); tg = top if z > 15 else low; cut(tg, xf(prism(circ(2.15, 24), -1.3, 5), m)); y = m.translation.y; screw('screw', 'back', x, y + 1.25, z, 3.3, black, 'phil', rot=x + z)
cut(low, xf(prism(circ(3.7, 32), -5, 3), at('bottom', 14, -1.5, -33.4))); obj('tripod', xf(lathe([(3.65, -4.8), (3.65, -.1, .15), (3.0, -.3)] + [(2.8 + .2 * (k % 2), -.5 - k * .3) for k in range(14)] + [(0, -4.7)], 32), at('bottom', 14, -1.5, -33.2)), silver, dens=.4)
bpy.data.objects.remove(base, do_unlink=True)
save('compact', dict(id='compact', wind=None, shutter=dict(travel=1.1), fine=[((EX, ey, EZ), 11, 1.2)]))
