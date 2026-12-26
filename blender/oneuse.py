"""Single-use camera, 110 x 58 x 32 mm: black plastic in a printed card sleeve. blender/blender.sh -P blender/oneuse.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils import noise
fresh()
YB, YF = -14.2, 11.6; H = 28.6; YM = (YB + YF) / 2; HD = (YF - YB) / 2
def pr(n, f, c, sz): return dict(sheet(n, f, c, sz, 1.6, facing=.66), h=False, fade=.35, rough=None)
PR = (pr('oneuse_back', 'back', (0, YB, 0), (112, 62)), pr('oneuse_front', 'front', (0, YF, 0), (112, 62)), pr('oneuse_top', 'top', (0, YM, H), (112, 32)), pr('oneuse_bottom', 'bottom', (0, YM, -H), (112, 32)), pr('oneuse_end', 'left', (-55, YM, 0), (32, 62)))
CW = dict(col='#e9e1cf', rough=.85, metal=0., r=.5, amt=.62, soft=.18, chip=1.0)
def fold(q): return q.m('MULTIPLY', q.m('SUBTRACT', q.noise(5, 3, seed=11), .5), .10)
card = skin('card', '#f1b824', .52, 0., vary=.03, grain=('peel', .55, .012), wear=CW, dirt=.4, dirtcol='#5b4a33', dist=1., dust=.05, grease=.22, scratch=.3, scratchcol='#efe3c6', rnd=0, decals=PR, height=fold, hot=[((-55, YB, -28), 6, .8), ((-55, YB, 28), 6, .7), ((-55, YF, -28), 6, .8), ((-55, YF, 28), 6, .7), ((30, YB, -28), 5, .7), ((31, YB, 28), 5, .5), ((30, YF, -28), 6, .7), ((31, YF, 28), 6, .5)])
raw = skin('raw', '#cfc4ad', .9, 0., vary=.12, grain=('peel', .3, .03), dirt=.4, dirtcol='#6b5a42', dust=.05, grease=0, scratch=0, rnd=0)
abs_ = skin('abs', '#141416', .42, 0., vary=.05, grain=('vdi', .4, .016), wear=dict(col='#4a4a4d', rough=.26, metal=0., r=.9, amt=.4, soft=.5, chip=.5), dirt=.5, dirtcol='#857a68', dist=1.1, dust=.22, grease=.3, scratch=.35, scratchcol='#6d6d6e', rnd=.3, hot=[((46, YB, 0), 20, .6), ((44, 0, 28), 12, .5)])
grey = skin('grey', '#8d8f92', .34, 0., vary=.04, grain=('vdi', .3, .006), wear=dict(col='#c4c5c6', rough=.2, metal=0., r=.8, amt=.35, soft=.5), dirt=.5, dirtcol='#4a4238', dust=.12, grease=.3, scratch=.4, rnd=.3)
gloss = skin('gloss', '#0b0b0c', .16, 0., dirt=.25, dirtcol='#5a5145', dust=.12, grease=.25, scratch=.4, rnd=.15)
inner = skin('inner', '#0a0a0b', .8, 0., dirt=0, dust=.05, grease=0, scratch=0, rnd=0)
silver = skin('silver', '#cfcfcb', .2, 1., dirt=.3, dust=.08, rnd=.1)
def B(x, z, d=0.): return at('back', x, YB - d, z)
def F(x, z, d=0.): return at('front', x, YF + d, z)
def T(x, y, d=0.): return at('top', x, y, H + d)
# ---------------------------------------------------------------- plastic body, a hair smaller than the sleeve; its bare right end is the full size
G = .55
core = obj('core', xf(prism(rrect(2 * HD - 2 * G, 2 * H - 2 * G, 1.2, 4), -54.6, 40), Matrix.Translation((0, YM, 0)) @ at('right', 0, 0, 0)), abs_, dens=.9)
def end_f(X, Y, Z):
    q = [np.abs(X - 30) - 25 + 7, np.abs(Z) - H + 7]; a = np.sqrt(np.maximum(q[0], 0) ** 2 + np.maximum(q[1], 0) ** 2) + np.minimum(np.maximum(*q), 0) - 7; w = [a + 3.2, np.abs(Y - YM) - HD + 3.2]; d = np.sqrt(np.maximum(w[0], 0) ** 2 + np.maximum(w[1], 0) ** 2) + np.minimum(np.maximum(*w), 0) - 3.2
    g = np.sqrt((np.maximum(np.abs(Z + 5) - 15, 0) * .8) ** 2 + ((X - 47) * .9) ** 2 + (Y - 8.4) ** 2) - 7.4; d = smin(d, g, 7.); d = d + .95 * np.clip((31.5 + 2.6 * np.sin((Z + 6) / 12.5) + .55 - X) / .8, 0, 1); return smax(d, -(X - 27.5), .3)
end = sdf('end', end_f, (26, -17, -31), (58, 21, 31), .5, abs_, tris=9000, dens=1.05)
def edge(z): return 31.5 + 2.6 * math.sin((z + 6) / 12.5)
def rib_f(X, Y, Z):
    b = end_f(X, Y, Z); u, v = X - 45.2, Z + 9; t = (v - u * .45) / 5.2; k = np.abs(t - np.round(t)) * 5.2; o = np.maximum(np.maximum(np.abs(u) - 6.2, np.abs(np.round(t)) * 5.2 - 11), k - .75); cap = np.sqrt(np.maximum(np.abs(u) - 5.5, 0) ** 2 + k ** 2) - .85; return smax(smax(b - .75, np.maximum(cap, np.abs(np.round(t)) * 5.2 - 11), .6), -(b + .4), .05)
sdf('ribs', lambda X, Y, Z: np.maximum(rib_f(X, Y, Z), Y - YM), (36, -17, -24), (54, -8, 8), .24, abs_, tris=3600, dens=1.)
# ---------------------------------------------------------------- the card sleeve: a folded tube, a little out of true, corners crushed
rnd = random.Random(4); TH = .5
def sleeve():
    O = rrect(2 * HD, 2 * H, .95, 5); P = [p for p, _ in O]; nn = [n for _, n in O]; Q = []
    for i in range(len(P)):                      # more points on the long sides so the board can wave
        a, b = P[i], P[(i + 1) % len(P)]; m = max(1, int((b - a).length / 3.2)); Q += [(a.lerp(b, k / m), (nn[i].lerp(nn[(i + 1) % len(P)], k / m)).normalized()) for k in range(m)]
    X = np.linspace(-55.2, 37, 33); bm = bmesh.new()
    from mathutils import noise
    def pt(x, p, n, off):
        y, z = p.x + YM, p.y; w = Vector((0, n.x, n.y)); d = noise.noise(Vector((x / 21, y / 16, z / 21 + 5))) * .34 + noise.noise(Vector((x / 7, y / 7, z / 7 + 9))) * .07; q = Vector((x, y, z)) + w * (d - off)
        for cx, cy, cz, r, k in ((-55, YB, -H, 7, 1.7), (-55, YF, H, 6, 1.3), (-55, YB, H, 5, .8), (-55, YF, -H, 5, .9), (33, YF, -H, 5, .8)):
            v = q - Vector((cx, cy, cz)); f = max(0, 1 - v.length / r); q -= v.normalized() * 0 + (Vector((cx, cy, cz)) - Vector((0, YM, 0))).normalized() * k * f * f * (1 + .5 * noise.noise(q * .8))
        return q
    L = [[pt(x, p, n, 0) for p, n in Q] for x in X]; I = [[pt(x, p, n, TH) for p, n in Q] for x in X]; R = [[bm.verts.new(q) for q in l] for l in L]; S = [[bm.verts.new(q) for q in l] for l in I]; m = len(Q)
    for i in range(len(X) - 1):
        for j in range(m): k = (j + 1) % m; bm.faces.new((R[i][j], R[i][k], R[i + 1][k], R[i + 1][j])); bm.faces.new((S[i][k], S[i][j], S[i + 1][j], S[i + 1][k]))
    for j in range(m): k = (j + 1) % m; bm.faces.new((R[0][k], R[0][j], S[0][j], S[0][k])); bm.faces.new((R[-1][j], R[-1][k], S[-1][k], S[-1][j]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
sl = obj('sleeve', sleeve(), card, dens=1.05)
Z = np.linspace(-34, 34, 40); cut(sl, loft([[(edge(z), y, z) for z in Z] + [(80, y, z) for z in Z[::-1]] for y in (-40, 40)]), mat=raw)
# end flaps: a tucked lid at the left with its slot of shadow, and the glued seam underneath
fl = obj('flap', xf(prism(rrect(2 * HD - 1.1, 2 * H - 1.0, .6, 3), -.45, 0, 0, 0), at('left', -55.0, YM, 0)), card, dens=.8)
obj('flap2', xf(prism(poly_round([(-HD + .9, -H + .8), (HD - .9, -H + .8), (HD - 1.8, H - 7), (HD - 5, H - 3.5), (-HD + 5, H - 3.5), (-HD + 1.8, H - 7)], [.4, .4, 3, 2, 2, 3], 4), -.02, .42), at('left', -55.0, YM, 0) @ Matrix.Rotation(rad(1.1), 4, 'X')), card, dens=.8)
def window(O, M, d0=-1.6, d1=2.5): cut(sl, xf(prism(O, d0, d1), M), mat=raw)
# ---------------------------------------------------------------- finder
EX, EZ = -2, 16.2; window(rrect(19, 14.6, 2.2, 6), B(EX, EZ)); mb = B(EX, EZ, -G)
cut(core, xf(prism(rrect(17.8, 13.4, 2, 6), -11.5, 5), mb)); fr = obj('eyeframe', xf(prism(rrect(17.7, 13.3, 1.95, 7), -4, .25, 0, .5, 3), mb), abs_, dens=1.4); cut(fr, xf(rr(11, 8, 1.0, [(0, -6), (0, -1.6), (1.6, .4)], 5), mb))
tn = obj('tunnel', xf(prism(rrect(17.6, 13.2, 1.9, 5), -11.2, -2.2), mb), inner, dens=.5); cut(tn, xf(rr(10.8, 7.8, .9, [(-1.6, -10.8), (0, 0)], 5), mb))
quad('eyeglass', 'back', EX, YB + G + 1.7, EZ, 11, 8, glass('eyeglass', '#0a0a0c', .05, .22), 'eyeglass', curve=.2, n=6); empty('eye', (EX, YB + G + 1.7 - 17, EZ))
mlamp = B(EX + 15.4, 21.5); window(circ(1.7, 20), mlamp); obj('led', xf(lathe([(1.3, -2), (1.3, -.35, .2), (.7, -.1), (0, -.02)], 20), mlamp), plain('led', '#a4420f', .15, emit=('#b8501a', .2)), 'led', glass=True); pivot('led', tuple(mlamp.translation))
# ---------------------------------------------------------------- thumb wheel, in a slot at the right
WX, WY, WZ = 43, YB + 8.6, 17.2; ms = B(WX, WZ)
cut(end, xf(rr(18.4, 6.6, 1.2, [(0, -13), (0, -.9), (1.0, .4)], 5), ms)); cut(core, xf(prism(rrect(24, 9, .5, 3), -14, 5), ms))
obj('slotback', xf(box(20, 1, 8.4), Matrix.Translation((WX, WY + 11.6, WZ))), inner, dens=.2)
obj('wheel', xf(prism(gear(11, .75, 46, .52), -2.55, 2.55, .5, .5, 2), Matrix.Translation((WX, WY, WZ))), abs_, 'wind', dens=1.15); obj('wheelhub', xf(lathe([(8.6, -2.9), (8.6, 2.9), (0, 2.9)], 40), Matrix.Translation((WX, WY, WZ))), abs_, 'wind', dens=.5); pivot('wind', (WX, WY, WZ))
# ---------------------------------------------------------------- top: release, counter with its little magnifier
SX, SY = 42.4, YM - .4; mt = T(SX, SY); cut(end, xf(rr(12.4, 12.4, 6.19, [(0, -3), (0, -.7), (.9, .4)], 12), mt)); cut(core, xf(prism(circ(6.4, 40), -4, 3), mt)); obj('shutter', xf(lathe([(5.9, -2.6), (5.9, .5, .8), (3.4, .5, 3), (0, .1)], 48), mt), grey, 'shutter', dens=1.4); pivot('shutter', (SX, SY, H + .3))
CX, CY = 13.6, YM + 1.2; mc = T(CX, CY); window(rrect(11, 7.6, 1.6, 6), mc); m2 = T(CX, CY, -G); cut(core, xf(prism(rrect(9.6, 6.2, 1, 5), -3.2, 3), m2)); cw = obj('cwell', xf(prism(rrect(9.5, 6.1, .95, 5), -3.1, .3, 0, .3, 2), m2), abs_, dens=1.); cut(cw, xf(rr(7.6, 4.6, .8, [(0, -2.4), (0, -.3), (.4, .5)], 5), m2))
quad('counter', 'top', CX, CY, H - G - 2.2, 7.4, 4.4, plain('counter_mat', '#efe9da', .5)); g = glass('glass_magnifier', '#d8dde0', .04, .1); O = rrect(7.8, 4.8, .9, 5); bm = prism(O, -.7, .1, 0, .2, 2, crown=.95); obj('glass_magnifier', xf(bm, m2), g, 'glass_counter', glass=True)
# ---------------------------------------------------------------- front: lens, flash, its button, finder window
lx, lz = 2, -2.5; ml = F(lx, lz); window(circ(15.6, 72), ml)
obj('lensboss', xf(lathe([(15.0, -3), (15.0, 1.2, .5), (13.6, 2.4, 1.2), (9.2, 4.9, 1.4), (6.4, 5.2, .4), (4.6, 2.6, .3), (4.3, 1.0), (4.2, -2), (0, -2)], 72), ml), abs_, dens=.95); [obj('lr', xf(lathe([(r + .28, 0), (r + .28, w), (r - .28, w + .1), (r - .28, 0)], 64, closed=True), ml), abs_, dens=.5) for r, w in ((11.6, 3.75), (10.2, 4.55))]
obj('glass_lens', xf(lathe([(4.25, .2), (3.4, .95), (2.3, 1.45), (1.1, 1.72), (0, 1.78)], 36), ml), glass('glass_lens', '#0c0c12', .03, .25), 'glass_lens', glass=True); empty('lens', (lx, YF + 1.78, lz)); obj('iris', xf(lathe([(4.1, -2), (4.1, -.6), (1.6, -1.0), (1.4, -1.7), (0, -1.7)], 30), ml), gloss, dens=.4)
fx, fz = -38.5, 17.2; mf = F(fx, fz); window(rrect(25, 15, 1.8, 6), mf); m2 = F(fx, fz, -G); cut(core, xf(prism(rrect(23.4, 13.4, 1.6, 5), -6, 3), m2)); fb = obj('flashframe', xf(prism(rrect(23.2, 13.2, 1.5, 5), -5.5, .5, 0, .5, 3), m2), abs_, dens=.8); cut(fb, xf(rr(19.6, 9.8, 1, [(-1.4, -5), (0, -.4), (.8, .8)], 5), m2)); obj('bowl', xf(prism(rrect(18, 8.4, .6, 3), -5, -4), m2), silver, dens=.4)
flm = skin('flashmat', '#dfe0dd', .14, 0., vary=.03, dirt=.25, dust=.08, grease=.12, scratch=.3, rnd=0, height=lambda q: q.m('MULTIPLY', q.m('PINGPONG', (lambda s: (q.set(s.inputs[0], q.pos), s.outputs[0])[1])(q.n('ShaderNodeSeparateXYZ')), .5), .5)); obj('flash', xf(prism(rrect(19.4, 9.6, .95, 5), -2, -.7, 0, .2, 2), m2), flm, 'flash', dens=.9); pivot('flash', tuple((m2 @ Matrix.Translation((0, 0, -.7))).translation))
mv = F(EX, EZ); window(rrect(16, 12.4, 1.8, 6), mv); m2 = F(EX, EZ, -G); cut(core, xf(prism(rrect(14.6, 11, 1.4, 5), -9, 3), m2)); o = obj('fw', xf(prism(rrect(14.4, 10.8, 1.3, 5), -8.5, .3, 0, .4, 2), m2), abs_, dens=.7); cut(o, xf(rr(11.4, 7.8, .8, [(-1.6, -8), (0, -.6), (.8, .6)], 5), m2)); quad('glass_finder', 'front', EX, YF - G - .75, EZ, 11.8, 8.2, glass('glass_front', '#0c0b12', .04, .25), 'glass_front')
bx, bz = -38.5, -10; mb2 = F(bx, bz); window(circ(7.2, 48), mb2); obj('flashbtn', xf(lathe([(6.6, -2), (6.6, .5, .8), (3.2, .9, 3), (0, .5)], 48), mb2), skin('btnred', '#c23324', .34, 0., grain=('vdi', .3, .006), wear=dict(col='#e08a6a', rough=.2, metal=0., r=.8, amt=.35, soft=.5), dirt=.5, dirtcol='#4a2a1c', dust=.1, grease=.3, scratch=.4, rnd=.3), dens=.9)
bpy.data.objects.remove(bpy.data.objects['cut'], do_unlink=True) if 'cut' in bpy.data.objects else None
save('oneuse', dict(id='oneuse', wind=dict(axis=(0, 0, 1), angle=170, note='seen from above anticlockwise: the teeth at the back run to the right'), shutter=dict(travel=1.0), fine=[((EX, YB, EZ), 11, 1.2)]))
