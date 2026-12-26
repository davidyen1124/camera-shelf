"""The shelf's own things. blender/blender.sh -P blender/shelf.py -- part=props|board  -> build/shelfprops.blend / build/shelfboard.blend, then bake.py id=shelfprops / shelfboard"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from shelfkit import *
A = args(); part = A.get('part', 'props'); fresh(); RN = np.random.default_rng(7)
LA_, SW_ = lathe, sweep
def lathe(P, n=64, **k): return LA_(P, max(14, round(n * .6 / 2) * 2), **{'fn': 2, **k})            # small on the page: half the sides do
LAT = RN.random((64, 64, 64)).astype('f4')
def vn(X, Y, Z, s, o=0.):
    """smooth value noise, -1 to 1, features about s mm"""
    P = [np.asarray(a, 'f4') / s + o + 100 for a in (X, Y, Z)]; I = [np.floor(p).astype(int) for p in P]; F = [p - i for p, i in zip(P, I)]; F = [f * f * (3 - 2 * f) for f in F]; g = lambda a, b, c: LAT[(I[0] + a) & 63, (I[1] + b) & 63, (I[2] + c) & 63]; r = 0
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1): r = r + g(a, b, c) * (F[0] if a else 1 - F[0]) * (F[1] if b else 1 - F[1]) * (F[2] if c else 1 - F[2])
    return r * 2 - 1
def thick(bm, th):
    """an open sheet made solid: its faces stay the front, a second skin th behind, a rim round it"""
    bm.normal_update(); F, VS = list(bm.faces), list(bm.verts); B = [(e.link_loops[0].vert, e.link_loops[0].link_loop_next.vert) for e in bm.edges if e.is_boundary]; W = {v: bm.verts.new(v.co - v.normal * th) for v in VS}
    for f in F: bm.faces.new([W[v] for v in reversed(f.verts)])
    for a, b in B: bm.faces.new((b, a, W[a], W[b]))
    bm.normal_update(); return bm
def lie(x, y, z, turn, roll=0): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(rad(turn), 4, 'Z') @ Matrix.Rotation(rad(90), 4, 'Y') @ Matrix.Rotation(rad(roll), 4, 'Z')     # a cylinder built along w, lying on its side
def stand(x, y, z=0, turn=0): return Matrix.Translation((x, y, z)) @ Matrix.Rotation(rad(turn), 4, 'Z')
# ================================================================ the board
if part == 'board':
    HT = T / 2
    r = random.Random(12); DN = []           # knocks along the front edge, a few big, many small
    for i in range(46): big = i < 7; x = r.uniform(-840, 840); DN.append((x, -D / 2 + r.uniform(-1.5, 1.) - (4 if big else 1.6), (0 if r.random() < .75 else -T) + (r.uniform(-1, 3) if big else r.uniform(-.5, 1.5)), r.uniform(5, 9) if big else r.uniform(2, 4.4), r.uniform(.5, 1.0)))
    def f(X, Y, Z):
        d = rbox3(X, Y, Z, (0, 0, -HT), (L / 2, D / 2, HT), 3.2 + 0); top = np.clip((Z + 6) / 6, 0, 1)
        d = d + (vn(X, Y, Z, 210) * .9 + vn(X, Y * 2, Z * 2, 46) * .28 + vn(X * .25, Y * 2, Z * 2, 6.5) * .13) * (1 - .72 * top * np.clip((Y + 112) / 10, 0, 1))                                      # a board planed by hand, a little wavy along its length
        e = np.maximum(0, 1 - np.hypot(Y + D / 2, Z) / 9); d = d + e * e * (1.1 + .9 * vn(X, 0 * Y, 0 * Z, 60) + .5 * vn(X, Y, Z, 13))              # the front edge worn round by hands
        for x, y, z, q, k in DN:
            m = np.abs(X[:, 0, 0] - x) < q + 6
            if m.any(): i = np.where(m)[0]; s = slice(i[0], i[-1] + 1); w = np.sqrt(((X[s] - x) * k) ** 2 + (Y[s] - y) ** 2 + (Z[s] - z) ** 2) - q; d[s] = smax(d[s], -w, 1.6)
        c = np.abs(Y - 18 - 3.5 * vn(X, 0 * Y, 0 * Z, 30)) - np.clip((X - 690) / 160, 0, 1) * 1.5 + .05; d = np.where(X > 690, smax(d, -c, .5), d)            # a drying crack at the right end
        c = np.abs(Y + 52 - 2.5 * vn(X, 0 * Y, 0 * Z, 26, 3)) - np.clip((-X - 760) / 90, 0, 1) * 1.1 + .05; return np.where(X < -760, smax(d, -c, .5), d)
    P1 = f'{BUILD}/pht/oak_veneer_01/2k/'; P2 = f'{BUILD}/pht/wood_table_worn/2k/'; P3 = f'{BUILD}/pht/wood_cabinet_worn_long/2k/'
    m = bpy.data.materials.new('oak'); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; q = N(t); MATS['oak'] = m; G = q.grime(1.); sp = q.n('ShaderNodeSeparateXYZ'); q.set(sp.inputs[0], q.pos); gn = q.n('ShaderNodeNewGeometry'); ns = q.n('ShaderNodeSeparateXYZ'); q.set(ns.inputs[0], gn.outputs['Normal'])
    # grain runs along x on every side; the front shows its own cut of the tree. The end grain is darker, with rings
    side = q.m('ABSOLUTE', ns.outputs[1]); fr = q.map(side, .55, .85); warp = q.m('MULTIPLY', q.m('SUBTRACT', q.noise(160, 2, seed=21), .5), 26); across = q.m('ADD', q.fmix(fr, sp.outputs[1], q.m('ADD', sp.outputs[2], 310)), warp)
    def wood(p, mm, along=1., off=(0, 0), data=False):
        cv = q.n('ShaderNodeCombineXYZ'); q.set(cv.inputs[0], q.m('ADD', q.m('DIVIDE', across, mm), off[0])); q.set(cv.inputs[1], q.m('ADD', q.m('DIVIDE', sp.outputs[0], mm * along), off[1])); i = q.n('ShaderNodeTexImage', interpolation='Cubic'); i.image = img(p, data); q.set(i.inputs[0], cv.outputs[0]); return i.outputs[0]
    def wood2(p, mm, data=False):
        cv = q.n('ShaderNodeCombineXYZ'); q.set(cv.inputs[0], q.m('DIVIDE', sp.outputs[0], mm)); q.set(cv.inputs[1], q.m('DIVIDE', across, mm)); i = q.n('ShaderNodeTexImage', interpolation='Cubic'); i.image = img(p, data); q.set(i.inputs[0], cv.outputs[0]); return i.outputs[0]
    def grey(c): s = q.n('ShaderNodeRGBToBW'); q.set(s.inputs[0], c); return s.outputs[0]
    g1 = q.m('DIVIDE', grey(wood(P1 + 'diff.jpg', 980)), .31); g2 = q.m('DIVIDE', grey(wood2(P2 + 'diff.jpg', 560)), .043); fine = q.noise(.75, 4, .65, stretch=(.018, 1, 1), seed=5); pore = q.map(q.noise(.5, 2, .5, stretch=(.035, 1, 1), seed=9), .62, .72)
    lum = q.m('MULTIPLY', q.m('POWER', g1, .95), q.m('ADD', .80, q.m('MULTIPLY', q.m('MINIMUM', g2, 2.2), .20))); lum = q.m('MULTIPLY', lum, q.map(fine, .2, .8, .82, 1.14)); big = q.noise(120, 3, seed=31); mid = q.noise(9, 4, seed=32); lum = q.m('MULTIPLY', lum, q.map(big, .3, .7, .86, 1.12)); lum = q.m('MULTIPLY', lum, q.m('SUBTRACT', 1., q.m('MULTIPLY', pore, .55)))
    base = q.mix(q.map(lum, .35, 1.5), (*lin('#472b16'), 1), (*lin('#a97d4e'), 1)); R = q.m('ADD', .43, q.m('MULTIPLY', q.m('SUBTRACT', mid, .5), .16)); R = q.m('ADD', R, q.m('MULTIPLY', pore, .2))
    # worn places: wax rubbed off the front edge, pale wood showing; dirt pushed into dents, seams, along the wall
    e = q.map(q.ao(7, True, True), .9, .45); wm = q.map(q.m('ADD', q.m('MULTIPLY', e, .8), q.m('MULTIPLY', q.m('SUBTRACT', q.noise(14, 5, .65, stretch=(.35, 1, 1), seed=41), .5), 1.1)), .42, .8); base = q.mix(q.m('MULTIPLY', wm, .72), base, q.vm('SCALE', (*lin('#c59a63'), 1)[:3], k=q.m('ADD', .55, q.m('MULTIPLY', lum, .5)))); R = q.fmix(wm, R, .6)
    c = q.map(q.ao(5), .8, .3); base = q.mix(q.m('MULTIPLY', c, .75), base, (*lin('#1c110a'), 1)); back = q.map(sp.outputs[1], 70, 118, 0., .5); base = q.mix(q.m('MULTIPLY', back, q.map(q.noise(24, 4, seed=43), .3, .7)), base, (*lin('#2a1a0e'), 1))
    # rings of old cups, scratches along and across, ink spots
    for cx, cy, r0, k in ((-505, -62, 39, .5), (-522, -48, 38, .28), (468, -40, 34, .42), (18, 48, 41, .3)): dd = q.vm('DISTANCE', q.pos, (cx, cy, 0)); rg = q.m('MULTIPLY', q.map(q.m('ABSOLUTE', q.m('SUBTRACT', dd, r0)), 1.9, .5), q.map(q.noise(11, 3, seed=cx * .01), .36, .6)); base = q.mix(q.m('MULTIPLY', rg, k), base, (*lin('#24140a'), 1)); R = q.m('ADD', R, q.m('MULTIPLY', rg, .12))
    s_ = q.m('MULTIPLY', G[0], .75, clamp=True); base = q.mix(q.m('MULTIPLY', s_, .5), base, (*lin('#d2a672'), 1)); R = q.m('ADD', R, q.m('MULTIPLY', s_, .15)); ink = q.map(q.noise(16, 2, seed=77), .765, .79); base = q.mix(q.m('MULTIPLY', ink, .55), base, (*lin('#15121a'), 1))
    du = q.m('MULTIPLY', q.m('MULTIPLY', q.map(ns.outputs[2], .6, .97), q.map(q.m('ADD', G[2], q.m('MULTIPLY', mid, .4)), .35, 1.)), q.map(sp.outputs[1], -60, 110, .04, .3)); base = q.mix(du, base, (*lin('#a59880'), 1)); R = q.fmix(du, R, .85); R = q.m('SUBTRACT', R, q.m('MULTIPLY', q.m('MULTIPLY', q.map(ns.outputs[2], .5, .9), q.map(big, .4, .65)), .1))
    endk = q.map(q.m('ABSOLUTE', ns.outputs[0]), .6, .85); wv = q.n('ShaderNodeTexWave', wave_type='RINGS', rings_direction='X'); q.set(wv.inputs['Vector'], q.vm('ADD', q.pos, (0, 30, 190))); wv.inputs['Scale'].default_value = .045; wv.inputs['Distortion'].default_value = 2.; base = q.mix(endk, base, q.mix(wv.outputs[1], (*lin('#3a2313'), 1), (*lin('#6d4726'), 1)))
    h = q.m('ADD', q.m('MULTIPLY', fine, .22), q.m('ADD', q.m('MULTIPLY', pore, -.16), q.m('ADD', q.m('MULTIPLY', G[0], -.07), q.m('MULTIPLY', g1, .10)))); bu = q.n('ShaderNodeBump'); bu.inputs['Strength'].default_value = 1; bu.inputs['Distance'].default_value = 1.; q.set(bu.inputs['Height'], h)
    q.set(b.inputs['Base Color'], base); q.set(b.inputs['Roughness'], q.m('MAXIMUM', q.m('MINIMUM', R, .95), .2)); b.inputs['Metallic'].default_value = 0; q.set(b.inputs['Normal'], bu.outputs[0])
    o = sdf('board', f, (-L / 2 - 6, -D / 2 - 6, -T - 6), (L / 2 + 6, D / 2 + 6, 6), 2.0, m, node='board', tris=22000); SDFS.pop('board'); bm = bmesh.new(); bm.from_mesh(o.data); K = L / 6
    for x in (-K, K): bmesh.ops.bisect_plane(bm, geom=bm.verts[:] + bm.edges[:] + bm.faces[:], plane_co=(x, 0, 0), plane_no=(1, 0, 0))
    bm.to_mesh(o.data); bm.free(); fin(o, 60); me = o.data; uv = me.uv_layers.new(name='src').data; SG = [[None] * 6 for _ in range(3)]
    for p in me.polygons:                       # six sides in three lengths, laid out flat
        c, n = p.center, p.normal; s = 0 if c.x < -K else 2 if c.x > K else 1; side = 4 if n.x < -.8 else 5 if n.x > .8 else (0 if n.y < 0 else 1) if abs(n.y) > abs(n.z) * 1.02 else (2 if n.z > 0 else 3)
        for li in p.loop_indices: v = me.vertices[me.loops[li].vertex_index].co; a, w = (v.y, v.z) if side > 3 else (v.x, v.z if side < 2 else v.y); uv[li].uv = (a / 1000 + s * 3, w / 1000 + side * 2)
    o['quad'] = 2; o['nocull'] = 1; save('shelfboard', dict(id='shelfboard', wind=None, weights=dict(back=1.05, top=.8, front=.06, bottom=.3, left=.8, right=.8), ao=40))
# ================================================================ the things
if part == 'props':
    def weave(p, h): return lambda q: (lambda s: q.m('MULTIPLY', q.m('ADD', q.m('ABSOLUTE', q.m('SINE', q.m('MULTIPLY', s.outputs[0], math.pi / p))), q.m('ABSOLUTE', q.m('SINE', q.m('MULTIPLY', q.m('ADD', s.outputs[1], s.outputs[2]), math.pi / p)))), h))((lambda s: (q.set(s.inputs[0], q.pos), s)[1])(q.n('ShaderNodeSeparateXYZ')))
    iron = skin('iron', '#1d1b1a', .62, .55, vary=.16, tone=('#3a2418', .65), grain=('peel', 2.6, .22), wear=dict(col='#6f6a63', rough=.42, metal=1., r=1.6, amt=.42, soft=.4, chip=.8), dirt=.5, dirtcol='#5a3a22', dist=3, dust=.25, grease=.1, scratch=.4, scratchcol='#8a7f74', rnd=.7)
    brass = skin('brass', '#b08a45', .32, 1., vary=.06, wear=dict(col='#d8b978', rough=.2, metal=1., r=.7, amt=.4), dirt=.7, dirtcol='#2d2414', dust=.1, grease=.25, scratch=.4, rnd=.2)
    paper = skin('pages', '#d9c9a4', .85, 0., vary=.08, tone=('#b99a68', .5), grain=('brush', .5, .12, (1, 1, 0)), dirt=.5, dirtcol='#5d4527', dist=2.5, dust=.12, grease=0, scratch=0, rnd=0)
    steel = skin('steel', '#c4c2bc', .3, 1., vary=.04, grain=('brush', .2, .006, (0, 0, 1)), wear=dict(col='#eeece6', rough=.18, metal=1., r=.5, amt=.35), dirt=.4, dust=.08, grease=.2, scratch=.5, rnd=.15)
    blk = skin('blkp', '#151517', .42, 0., vary=.05, grain=('vdi', .4, .012), wear=dict(col='#4a4a4d', rough=.28, metal=0., r=.8, amt=.35, soft=.5), dirt=.4, dirtcol='#857a68', dust=.28, grease=.15, scratch=.3, rnd=.25)
    felt = skin('felt', '#0c0c0d', .95, 0., grain=('vdi', .3, .05), dirt=0, dust=.12, grease=0, scratch=0, rnd=0)
    kraft = skin('kraft', '#c9b48c', .8, 0., vary=.05, tone=('#b3986b', .5), grain=('vdi', .5, .02), wear=dict(col='#e2d4b4', rough=.85, metal=0., r=.8, amt=.4, soft=.4), dirt=.35, dirtcol='#6e5836', dist=2, dust=.05, grease=.15, scratch=.15, rnd=0, decals=())
    leather = skin('leath', '#5a3219', .5, 0., vary=.16, tone=('#33190c', .7), grain=('leather', 1.1, .07), wear=dict(col='#a5713f', rough=.6, metal=0., r=1.1, amt=.45, soft=.4, chip=.6), dirt=.5, dist=1.6, dust=.12, grease=.3, scratch=.5, scratchcol='#96683c', rnd=.4)
    thread = skin('thr', '#cbb184', .8, 0., vary=.2, dirt=.5, dust=.05, grease=0, scratch=0, rnd=0)
    film_b = skin('filmb', '#4d3a2e', .22, 0., vary=.04, dirt=.1, dust=.1, grease=.3, scratch=.3, rnd=0)
    # ---------------------------------------------------- 35 mm cassettes: label shell, crimped caps, spool, felt lips, a tongue of film
    def cassette(nm, M, tex, turn, tail=0, node='props', lipa=None):
        """built upright: axis = local z, its middle at 0; turn = where the label looks, lipa = where the film comes out"""
        lipa = turn + 118 if lipa is None else lipa
        c = M @ Vector((0, 0, 0)); R3 = M.to_3x3(); ax = R3 @ Vector((0, 0, 1)); zero = R3 @ Vector((math.cos(rad(turn)), math.sin(rad(turn)), 0)); lab = skin('lab_' + nm, '#e9e3d0', .34, .0, vary=.02, wear=dict(col='#c8c6c0', rough=.3, metal=1., r=.5, amt=.3), dirt=.25, dust=.12, grease=.25, scratch=.5, scratchcol='#d8d6cf', rnd=0, decals=(dict(wrap(tex, ax, c, 12.5, zero, (2 * math.pi * 12.5, 40)), h=False, fade=.2),))
        lip = [(12.4, -2.2), (17.4, -2.0), (17.8, -.9), (17.8, .9), (17.4, 2.0), (12.4, 2.2)]; o = obj('cas', xf(lathe([(12.0, -20.6), (12.5, -20.6), (12.5, 20.6), (12.0, 20.6), (0, 20.6)], 56), M), lab, node)
        obj('caslip', xf(prism([(Vector(p), Vector((0, 0))) for p in lip], -20.4, 20.4), M @ Matrix.Rotation(rad(lipa), 4, 'Z')), lab, node, dens=.8); obj('casfelt', xf(box(2.2, 2.0, 39.6), M @ Matrix.Rotation(rad(lipa), 4, 'Z') @ Matrix.Translation((17.4, 0, 0))), felt, node, dens=.5)
        for s in (1, -1): k = 0 if s > 0 else 180; obj('cascap', xf(lathe([(12.0, 19.4), (13.1, 19.5, .2), (13.1, 21.0, .5), (12.2, 21.4, .3), (11.2, 20.9, .3), (5.2, 20.9, .3), (4.6, 21.6, .2), (4.3, 21.6, .1), (4.2, 20), (0, 20)], 56), M @ Matrix.Rotation(rad(k), 4, 'X')), steel, node, dens=.9)
        obj('spool', xf(lathe([(3.9, 18), (3.9, 25.6, .5), (2.7, 25.6, .3), (2.5, 21), (0, 21)], 28), M), blk, node, dens=.7); obj('spool2', xf(lathe([(3.9, 18), (3.9, 21.8, .4), (2.7, 21.8, .3), (2.5, 20.5), (0, 20.5)], 24), M @ Matrix.Rotation(rad(180), 4, 'X')), blk, node, dens=.5)
        if tail:
            pts = [Vector((18 + s, 1.2 - 12.5 * (s / tail) ** 1.7 * (tail / 30), 0)) for s in np.linspace(0, tail, 12)]; w = 35.; bm = bmesh.new(); Mt = M @ Matrix.Rotation(rad(lipa), 4, 'Z'); V = [[bm.verts.new((p.x, p.y, z)) for z in np.linspace(-w / 2, w / 2 - (15 if p.x > 18 + tail * .45 else 0), 5)] for p in pts]; [bm.faces.new((V[i][j], V[i + 1][j], V[i + 1][j + 1], V[i][j + 1])) for i in range(11) for j in range(4)]; thick(bm, .16); obj('tail', xf(bm, Mt), film_b, node, dens=.8)
    R12 = 13.1
    # ---------------------------------------------------- two cloth books, spines to the viewer
    def book(nm, x, y, z, w, d, h, turn, col, col2, art):
        M = stand(x, y, z, turn); c = M @ Vector((0, -d / 2 - 2.2, h / 2)); th = 2.3
        cl = skin('cloth_' + nm, col, .82, 0., vary=.1, tone=(col2, .6), wear=dict(col='#a89878', rough=.9, metal=0., r=1.8, amt=.42, soft=.45, chip=.7), dirt=.45, dirtcol='#2c2118', dist=2.5, dust=.22, grease=.25, scratch=.2, scratchcol='#8d7e62', rnd=.6, height=weave(.62, .07), decals=(dict(sheet(art, 'back', tuple(c), (w, h), 6., rough=.42, metal=.5, facing=.55, h=True), fade=1.),))
        def f(X, Y, Z):
            cov = np.minimum(rbox3(X, Y, Z, (0, 1, th / 2), (w / 2, d / 2 + 1, th / 2), 1.1), rbox3(X, Y, Z, (0, 1, h - th / 2), (w / 2, d / 2 + 1, th / 2), 1.1)); rx = 30.; back = np.maximum(np.maximum(np.hypot(Y + d / 2 - rx + 3.2, (Z - h / 2) * 1.0) - rx, -(np.hypot(Y + d / 2 - rx + 3.2 - 2.4, Z - h / 2) - rx)), np.maximum(np.abs(Z - h / 2) - h / 2 + .4, np.abs(X) - w / 2)); back = np.maximum(back, Y + d / 2 - 4); jt = np.minimum(np.hypot(Y + d / 2 - 5.2, Z), np.hypot(Y + d / 2 - 5.2, Z - h)) - 2.1; return smax(smin(cov, back, 1.6), -jt, 1.2) + vn(X, Y, Z, 26) * .22
        lo, hi = (-w / 2 - 3, -d / 2 - 6, -2), (w / 2 + 3, d / 2 + 5, h + 2); o = sdf('book_' + nm, f, lo, hi, .75, cl, node='props', tris=3600, dens=1.05); SDFS.pop(o.name); o.data.transform(M)
        obj('pages_' + nm, xf(prism(rrect(w - 5, d - 6, 1.2, 3), th * .7, h - th * .7, 0, 0), M @ Matrix.Translation((0, -.5, 0))), paper, 'props', dens=.55)
    book('a', -777, 48, 0, 140, 104, 25, 3, '#2f4a3a', '#22372c', 'shelf_spine_a'); book('b', -782, 52, 25.2, 128, 95, 19, -6, '#7a2f27', '#5c221d', 'shelf_spine_b')
    cassette('a', lie(-770, 34, 44.3 + R12, 24), 'film_teal', 222, lipa=97)
    # ---------------------------------------------------- a jar with lens caps
    JX, JY = -520, 44; jar = glass('glass_jar', '#dfe9e4', .03, .1); obj('jar', xf(lathe([(33, 0), (37.5, 2, 3), (38.5, 8, 6), (38.5, 78, 8), (33.5, 87, 3), (33.5, 93, .6), (35, 94.5, .8), (33.6, 96, .6), (32, 94.5, .5), (32, 87, 3), (36.6, 78, 8), (36.6, 8, 5), (30, 5.5, 3), (0, 5.5)], 72), stand(JX, JY)), jar, 'glass_jar', glass=True)
    def lcap(nm, M, r, art=True): obj(nm, xf(lathe([(r, 0), (r, 6.4, .8), (r - 2.2, 7.4, .5), (r - 3.2, 6.8, .3), (0, 6.8)], 56), M), skin('capm_' + nm, '#161618', .4, 0., vary=.05, grain=('vdi', .35, .01), wear=dict(col='#55555a', rough=.26, metal=0., r=.8, amt=.35, soft=.5), dirt=.45, dirtcol='#857a68', dust=.2, grease=.25, scratch=.5, rnd=.3, decals=(dict(sheet('shelf_cap', 'top', tuple(M @ Vector((0, 0, 6.8))), (r * 1.6, r * 1.6), 1.2)),) if art else ()), 'props', dens=.9); obj(nm + 'k', xf(prism(gear(r + .35, .5, 72, .5), .8, 5.6, .2, .2, 1), M), blk, 'props', dens=.5)
    for i, (r, dx, dy, z, tx, ty) in enumerate(((27, -3, 2, 6, 3, -2), (24, 5, -3, 14.5, -5, 6), (29, -2, 1, 23, 4, 9), (22, 7, 4, 32.5, -8, -14), (26, -4, -2, 43, 21, -17))): lcap(f'cap{i}', stand(JX + dx, JY + dy, z, i * 47) @ Matrix.Rotation(rad(tx), 4, 'X') @ Matrix.Rotation(rad(ty), 4, 'Y'), r, False)
    lcap('capz', stand(-497, -48, 0, 14), 25)
    # ---------------------------------------------------- 120 roll standing, cassettes
    M = stand(-268, 26, 0, 20); rl = skin('rollp', '#2b2a28', .6, 0., vary=.04, wear=dict(col='#a59a86', rough=.8, metal=0., r=.6, amt=.4, soft=.4), dirt=.3, dust=.12, grease=.15, scratch=.25, rnd=0, decals=(dict(wrap('shelf_roll', (0, 0, 1), tuple(M @ Vector((0, 0, 32))), 11.6, (-.25, -1, 0), (2 * math.pi * 11.6, 61)), h=False, fade=.3),)); obj('roll', xf(lathe([(11.2, 1.8), (11.6, 2.2), (11.6, 61.8), (11.2, 62.2), (0, 62.2)], 60), M), rl, 'props')
    for z in (0, 62): obj('flange', xf(lathe([(12.6, 0), (12.6, 2, .5), (6.6, 2.2, .3), (5.4, 1.2), (5.2, .4), (0, .4)] if z else [(12.6, 0), (12.6, 2, .5), (0, 2)], 52), M @ Matrix.Translation((0, 0, z))), blk, 'props', dens=.9)
    for a in (0, 90): obj('key', xf(box(10, 1.6, 1.4), M @ Matrix.Translation((0, 0, 63.4)) @ Matrix.Rotation(rad(a + 20), 4, 'Z')), blk, 'props', dens=.4) if a == 0 else None
    cassette('b', lie(-226, -34, R12, -28), 'film_wrap', 215, lipa=98); cassette('c', stand(-22, 22, 21.9, 0), 'film_grey', -80); cassette('d', lie(26, -30, R12, 34), 'film_wrap', 205, tail=27, lipa=262); cassette('e', lie(522, -34, R12, -17), 'film_teal', 208, tail=34, lipa=260); cassette('f', stand(545, 34, 21.9, 0), 'film_wrap', -105)
    # ---------------------------------------------------- envelope of negatives, leaning on the wall
    lean = math.atan2(30, 88); ME = Matrix.Translation((262, 84, 1)) @ Matrix.Rotation(rad(-3), 4, 'Z') @ Matrix.Rotation(-lean, 4, 'X') @ at('back', 0, 0, 0); cE = ME @ Vector((0, 46, 1.4))
    en = skin('env', '#cdb88f', .78, 0., vary=.04, tone=('#b99e70', .45), grain=('vdi', .5, .02), wear=dict(col='#e6dabd', rough=.85, metal=0., r=.14, amt=.42, soft=.4), dirt=.35, dirtcol='#6e5836', dist=2, dust=.05, grease=.2, scratch=.15, rnd=0, decals=(dict(sheet('shelf_env', 'back', tuple(cE), (132, 92 * math.cos(lean)), 26., h=False, facing=.5), fade=.4),))
    def sheet3(w, h, n, m, f, th=.35):
        bm = bmesh.new(); V = [[bm.verts.new((*(lambda p: p[:2])(f((i / n - .5) * w, j / m * h)), f((i / n - .5) * w, j / m * h)[2])) for i in range(n + 1)] for j in range(m + 1)]; [bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i])) for i in range(n) for j in range(m)]; return thick(bm, th)
    from mathutils import noise as mn
    wob = lambda u, v, k, s: k * mn.noise(Vector((u / 38, v / 34, s))) + k * .3 * mn.noise(Vector((u / 11, v / 11, s + 4)))
    obj('env_f', xf(sheet3(132, 90, 16, 12, lambda u, v: (u + .4 * mn.noise(Vector((v / 9, 1, 2))), v - (2.6 if abs(u) < 14 else 0) * (v > 88) * (1 - (u / 14) ** 2), 4.4 * (1 - (u / 66) ** 4) * min(1, max(v, 0) / 6) ** .5 + wob(u, v, .8, 1))), ME), en, 'props'); obj('env_b', xf(sheet3(132, 94, 16, 12, lambda u, v: (u, v, wob(u, v, .8, 7) * .5)), ME), en, 'props', dens=.7)
    sp_ = f'{TEX}/shelf_strip_c.png'
    def strip_mat(nm):
        """the strip's picture through its own UVs"""
        m = bpy.data.materials.new(nm); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; i = m.node_tree.nodes.new('ShaderNodeTexImage'); i.image = img(sp_); u = m.node_tree.nodes.new('ShaderNodeUVMap'); u.uv_map = 'src'; m.node_tree.links.new(u.outputs[0], i.inputs[0]); m.node_tree.links.new(i.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .16; b.inputs['Metallic'].default_value = 0; MATS[nm] = m; return m
    sm = strip_mat('strip')
    def strip(nm, M, n, bend, start=0, dens=.9):
        """35 mm film with real sprocket holes: n holes long, running along +v"""
        X = [-17.5, -15.5, -12.7, 0, 12.7, 15.5, 17.5]; bm = bmesh.new(); uv = bm.loops.layers.uv.new('src'); VV = {}
        def vt(i, y): k = (i, round(y, 3)); VV.setdefault(k, None); VV[k] = VV[k] or bm.verts.new(bend(X[i], y)); return VV[k]
        for k in range(n):
            y0 = k * 4.75; Y = [y0, y0 + 1.38, y0 + 3.37, y0 + 4.75]
            for i in range(6):
                for j in range(3):
                    if i in (1, 4) and j == 1: continue
                    q = [(i, Y[j]), (i + 1, Y[j]), (i + 1, Y[j + 1]), (i, Y[j + 1])]; f = bm.faces.new([vt(a, y) for a, y in q])
                    for l, (a, y) in zip(f.loops, q): l[uv].uv = (X[a] / 35 + .5, (start + y) / 266)
        o = obj(nm, xf(bm, M), sm, 'props', dens=dens); o['quad'] = 2; o['nocull'] = 1; o['srcmm'] = [.035, .266]
        for p in o.data.polygons: p.use_smooth = True
        return o
    strip('neg1', ME @ Matrix.Translation((-14, 12, .8)) @ Matrix.Rotation(rad(4), 4, 'Z'), 21, lambda u, v: (u, v, 1.0 + 3.5 * max(0, (v - 84) / 20) ** 2 - .0025 * u * u), 40); strip('neg2', ME @ Matrix.Translation((25, 11, .5)) @ Matrix.Rotation(rad(-5), 4, 'Z'), 20, lambda u, v: (u, v, .8 - 2.0 * max(0, (v - 82) / 20) ** 2 + .0025 * u * u), 100)
    # ---------------------------------------------------- iron brackets: strap up the wall, arm under the board, a forged brace, screws
    for bx in (-540, 540):
        arm = [(WALL - 3, -T - 3), (-92, -T - 3), (-101, -T - 4.5), (-107, -T - 10), (-106, -T - 16), (-100, -T - 18.5), (-95.5, -T - 16)]; w = 26.
        def bar(nm, P, w, th, d=.9):
            Q = []; P = [Vector((0, y, z)) for y, z in P]
            for i in range(len(P) - 1):
                p0, p1, p2, p3 = P[max(i - 1, 0)], P[i], P[i + 1], P[min(i + 2, len(P) - 1)]; k = max(2, int((p2 - p1).length / 9))
                for t in np.linspace(0, 1, k, endpoint=False): Q.append(.5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3))
            Q.append(P[-1]); return obj(nm, xf(sweep(Q, [(p.x, p.y) for p, _ in rrect(th, w, 1.0, 2)], up=(1, 0, 0)), Matrix.Translation((bx, 0, 0))), iron, 'props', dens=d)
        def flat(nm, P, w, th): return obj(nm, xf(prism(P, 0, th, .8, .8, 2), at('back', bx, WALL - .2, 0)), iron, 'props', dens=.9)
        bar('arm', arm, w, 5.); flat('back', shift(poly_round([(-w / 2, -T - 196), (0, -T - 212), (w / 2, -T - 196), (w / 2, -T), (-w / 2, -T)], [5, 9, 5, 1, 1], 4), 0, 0), w, 5.); bar('brace', [(WALL - 7, -T - 172), (WALL - 14, -T - 150), (78, -T - 104), (30, -T - 52), (-20, -T - 22), (-58, -T - 8.5), (-72, -T - 7.5)], 15., 6., .85)
        for z in (-T - 24, -T - 188): screw('bscrew', 'back', bx + (0), WALL - 5.0, z, 9.5, iron, 'slot', rot=30 + z, node='props')
        for y in (WALL - 8, -66): obj('rivet', xf(lathe([(5, -2), (5, .4, .4), (3.6, 2.4, 1.2), (0, 3.2)], 24), at('bottom', bx, y if y < 0 else -20, -T - (11.3 if y < 0 else 24.6))), iron, 'props', dens=.6) if y < 0 else None
    # ---------------------------------------------------- hanging under the board: a neck strap over the left bracket's end, a strip of negatives on a hook
    sx = -540; O = []
    top = Vector((sx, -101, -T - 12)); prof = lambda w, t: [(p.x, p.y) for p, _ in rrect(t, w, t * .4, 3)]
    P = [(4.5, 0), (6.5, -12), (13, -60), (17, -130), (14, -200), (3, -262), (-9, -286), (-21, -262), (-24, -200), (-17, -120), (-9, -55), (-6.5, -12), (-4.5, 0), (0, 4.6)]; Q = []
    for i in range(len(P)):
        p0, p1, p2, p3 = [Vector(P[(i + k) % len(P)]) for k in (-1, 0, 1, 2)]
        for t in np.linspace(0, 1, 5, endpoint=False): v = .5 * ((2 * p1) + (p2 - p0) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t * t + (3 * p1 - p0 - 3 * p2 + p3) * t ** 3); Q.append(Vector((v.x * 1.7, -3.0 * math.sin(v.y / 50) + (v.x > 0) * 3.0, v.y)) + top)
    pf = prof(14, 2.2); bm = sweep(Q, pf, up=(0, 1, 0), closed=True); m_, n_ = len(pf), len(Q); bm.verts.ensure_lookup_table(); bm.faces.ensure_lookup_table(); bm.verts.index_update(); uv = bm.loops.layers.uv.new('src'); PS = [0]; LS = [0]
    for j in range(m_): PS.append(PS[-1] + math.dist(pf[j], pf[(j + 1) % m_]))
    for i in range(n_): LS.append(LS[-1] + (Q[(i + 1) % n_] - Q[i]).length)
    for fi, f in enumerate(bm.faces):                       # unrolled, in four lengths
        i, j = divmod(fi, m_); sg = min(3, i * 4 // n_)
        for l in f.loops: a, b = divmod(l.vert.index, m_); a = n_ if a == 0 and i == n_ - 1 else a; b = m_ if b == 0 and j == m_ - 1 else b; l[uv].uv = (LS[a] / 1000 + sg, PS[b] / 1000 + sg * .1)
    for v in bm.verts: d = min(1, max(0, (top.z - 6 - v.co.z) / 200)); a = rad(58) * d * d * (3 - 2 * d); q = v.co - top; v.co = top + Vector((q.x * math.cos(a) - q.y * math.sin(a), q.x * math.sin(a) + q.y * math.cos(a), q.z))      # it hangs turned, so its flat side shows
    o = obj('strap', bm, leather, 'props', dens=.95)
    HX, HY = 300, -84; hk = [(0, 4), (0, -10), (0, -14)] + [(8 - 8 * math.cos(a), -16 - 8 * math.sin(a)) for a in np.linspace(0, math.pi * 1.12, 12)]; obj('hook', sweep([Vector((HX + x, HY, -T + z)) for x, z in hk], [(1.5 * math.cos(b), 1.5 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 10, endpoint=False)], up=(0, 1, 0)), brass, 'props', dens=.7); obj('hookc', xf(lathe([(4.6, -.5), (4.6, 1.2, .5), (1.8, 2.2, .3), (0, 2.2)], 24), at('bottom', HX, HY, -T)), brass, 'props', dens=.6)
    zc = -T - 24.5; obj('clip', xf(prism(poly_round([(-11, -15), (11, -15), (9, 0), (3.5, 5), (-3.5, 5), (-9, 0)], [1.4, 1.4, 3, 2.4, 2.4, 3], 4), -1.7, 1.7, .5, .5, 2), at('back', HX + 8, HY, zc - 5.5)), steel, 'props'); obj('clipring', xf(sweep([(5 * math.cos(a), 5 * math.sin(a), 0) for a in np.linspace(0, 2 * math.pi, 24, endpoint=False)], [(.8 * math.cos(b), .8 * math.sin(b)) for b in np.linspace(0, 2 * math.pi, 8, endpoint=False)], closed=True), at('back', HX + 8, HY, zc + 3.2)), steel, 'props', dens=.5)
    strip('neg3', Matrix.Translation((HX + 8, HY, zc - 18)) @ Matrix.Rotation(rad(-14), 4, 'Z'), 48, lambda u, v: (u, 7 * math.sin(v / 120) * (v / 228) + .004 * u * u * math.cos(v / 70), -v), 10)
    for o in bpy.data.objects:          # thin things keep their backs: the wear is read through them
        if o.name.split('.')[0] in ('env_f', 'env_b', 'strap', 'tail'): o['nocull'] = 1
    save('shelfprops', dict(id='shelfprops', wind=None, weights=dict(back=1., top=.75, front=.22, bottom=.2, left=.7, right=.6), ao=26))
