"""1950s rangefinder from Poly Haven's Camera_01 (CC0) with its real names cleaned off (rf_tex.py). No strap; lever, release and counter are their own parts; the eyepiece is open.
blender/blender.sh -P blender/rangefinder.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
fresh()
D = f'{BUILD}/phm/Camera_01/4k/'; C0 = Vector((0, .5, 39))
bpy.ops.import_scene.gltf(filepath=D + 'Camera_01.gltf')
def src(name, d, a, n):
    """the source maps, read through the source UVs"""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; uv = t.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'src'; I = []
    for p, col in ((d, 0), (a, 1), (n, 1)): i = t.nodes.new('ShaderNodeTexImage'); i.image = img(p, bool(col)); i.interpolation = 'Cubic'; t.links.new(uv.outputs[0], i.inputs[0]); I.append(i)
    t.links.new(I[0].outputs[0], b.inputs['Base Color']); s = t.nodes.new('ShaderNodeSeparateColor'); t.links.new(I[1].outputs[0], s.inputs[0]); t.links.new(s.outputs[1], b.inputs['Roughness']); t.links.new(s.outputs[2], b.inputs['Metallic']); s.name = 'SRCAO'
    q = t.nodes.new('ShaderNodeNormalMap'); q.uv_map = 'src'; t.links.new(I[2].outputs[0], q.inputs['Color']); t.links.new(q.outputs[0], b.inputs['Normal']); MATS[name] = m; return m
R = f'{BUILD}/tex/rf_'; X = D + 'textures/Camera_01_strap_'
M = dict(body=src('rf_body', R + 'body_diff.png', R + 'body_arm.png', R + 'body_nor.png'), lens_body=src('rf_lens', R + 'lens_diff.png', R + 'lens_arm.png', R + 'lens_nor.png'), strap=src('rf_ring', X + 'diff_4k.jpg', X + 'arm_4k.jpg', X + 'nor_gl_4k.jpg'))
inner = skin('inner', '#0a0a0b', .8, 0., dirt=0, dust=.05, grease=0, scratch=0, rnd=0)
G1, G2 = glass('glass_lens', '#0d0716', .01, .22), glass('glass_lens_in', '#1c1006', .01, .14)
HUB = (43.7, 5.8); T = Matrix.Translation(-C0) @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Scale(1000, 4)
def take(o, name, faces, mat, node, dens, vis=True, uvs=True, gl=False):
    """some of the source's faces as a part of ours, with its own normals and UVs"""
    me = o.data; W = T @ o.matrix_world; Q = W.to_3x3().normalized(); used = {}; V, F, U, NN = [], [], [], []; uv = me.uv_layers[0].data; cn = me.corner_normals
    for p in (me.polygons[i] for i in faces):
        f = []
        for li in p.loop_indices:
            v = me.loops[li].vertex_index
            if v not in used: used[v] = len(V); V.append(W @ me.vertices[v].co)
            f.append(used[v]); U.append(uv[li].uv.copy()); NN.append(Q @ cn[li].vector)
        F.append(f)
    m2 = bpy.data.meshes.new(name); m2.from_pydata(V, [], F); m2.materials.append(mat); m2.polygons.foreach_set('use_smooth', [True] * len(F))
    if uvs: m2.uv_layers.new(name='src').data.foreach_set('uv', np.array(U, 'f4').ravel())
    m2.normals_split_custom_set(NN); q = bpy.data.objects.new(name, m2); bpy.context.scene.collection.objects.link(q); q['node'] = node; q['dens'] = dens; q['nocull'] = 1; q['keep'] = 1; PARTS.append(q)
    if gl: q['glass'] = 1
    return q
def comps(o):
    """loose parts, corners at the same place counted as one: [(face indices, low, high, material)]"""
    me = o.data; P = np.array([T @ o.matrix_world @ v.co + C0 for v in me.vertices]); key = {}; ix = [key.setdefault(tuple(np.round(p, 2)), len(key)) for p in P]; R_ = list(range(len(key)))
    def f(i):
        while R_[i] != i: R_[i] = R_[R_[i]]; i = R_[i]
        return i
    for p in me.polygons:
        a = f(ix[p.vertices[0]])
        for v in p.vertices[1:]: R_[f(ix[v])] = a
    G = {}
    for p in me.polygons: G.setdefault((f(ix[p.vertices[0]]), p.material_index), []).append(p.index)
    out = []
    for (k, mi), L in G.items(): v = P[sorted({v for i in L for v in me.polygons[i].vertices})]; out.append((L, v.min(0), v.max(0), me.materials[mi].name.replace('Camera_01_', '').split('.')[0], P))
    return out
cam, strap = bpy.data.objects['Camera_01'], bpy.data.objects['Camera_01_strap']; H = {}
for L, lo, hi, m, P in comps(cam):
    c = (lo + hi) / 2; me = cam.data
    if m == 'lens':
        if len(L) == 720 or lo[1] > 58: take(cam, 'el_front', L, G1, 'glass_lens', 1, uvs=False, gl=True)
        elif 52 < lo[1] < 53 or (39 < lo[1] < 40 and hi[1] < 44): take(cam, 'el_in', L, G2, 'glass_lens', 1, uvs=False, gl=True)
        continue
    if m == 'body' and abs(c[0] - HUB[0]) < 1 and lo[2] > 71 and hi[2] > 77.5:          # the release sits in the lever's hub
        r = lambda i: max(math.hypot(P[v][0] - HUB[0], P[v][1] - HUB[1]) for v in me.polygons[i].vertices); z = lambda i: min(P[v][2] for v in me.polygons[i].vertices); A = [i for i in L if r(i) < 3.95 and z(i) > 75.5]; take(cam, 'release', A, M['body'], 'shutter', 1.6); take(cam, 'hub', [i for i in L if i not in set(A)], M['body'], 'body', 1.2); continue
    if m == 'body' and abs(lo[0] - 11.6) < .3 and lo[2] > 73 and hi[2] < 77: take(cam, 'lever', L, M['body'], 'wind', 1.15); continue
    d = 1. if m == 'body' else .62 if m == 'lens_body' else .4
    if m == 'body' and abs(c[0] + 45.65) < .5 and hi[1] < -13: d = 1.5; H['eye'] = c
    if m == 'body' and abs(c[0]) < 1 and hi[1] < -16.9 and hi[0] - lo[0] > 25: d = 1.25                      # the film dial
    take(cam, m, L, M[m], 'body', d)
for L, lo, hi, m, _ in comps(strap):
    if hi[2] - lo[2] < 20 and hi[0] - lo[0] < 12: take(strap, 'ring', L, M['strap'], 'body', .45)
bpy.data.objects.remove(cam, do_unlink=True); bpy.data.objects.remove(strap, do_unlink=True)
p3 = lambda x, y, z: tuple(Vector((x, y, z)) - C0); ex, ez = -45.65, 67.35
quad('eyeglass', 'back', *p3(ex, -16.5, ez), 10.6, 10.6, glass('eyeglass', '#0a0a0c', .03, .25), 'eyeglass', curve=.3, outline=circ(5.3, 48)); empty('eye', p3(ex, -16.5 - 17, ez))
obj('tunnel', xf(lathe([(5.35, 0), (5.35, 11.5), (0, 11.5)], 40), Matrix.Translation(p3(ex, -15.9, ez)) @ Matrix.Rotation(rad(-90), 4, 'X')), inner, dens=.3)
o = PARTS[-1]; bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.delete(bm, geom=[f for f in bm.faces if len(f.verts) > 4 and f.calc_center_median().y < p3(0, -15.8, 0)[1]], context='FACES'); bmesh.ops.reverse_faces(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free(); o['nocull'] = 1
pivot('shutter', p3(*HUB, 78.1)); pivot('wind', p3(*HUB, 74.6)); empty('lens', p3(-10, 70, 33.8))
quad('counter', 'top', *p3(58.35, 5.45, 72.35), 8.2, 8.2, plain('counter_mat', '#ddd8c9', .45), 'counter', outline=circ(4.1, 40)); quad('glass_counter', 'top', *p3(58.35, 5.45, 72.9), 8.6, 8.6, glass('glass_clear', '#101010', .03, .08), 'glass_counter', outline=circ(4.3, 40))
gf = glass('glass_front', '#0c0b14', .02, .25)
for i, (x0, x1, z0, z1, y) in enumerate(((-54.4, -37.6, 61.6, 74.2, 12.2), (-26.8, -12.9, 61.9, 73.0, 14.6), (19.2, 26.8, 64.7, 70.4, 15.6))): quad(f'glass_f{i}', 'front', *p3((x0 + x1) / 2, y, (z0 + z1) / 2), x1 - x0, z1 - z0, gf, 'glass_front')
KEEP = [o for o in PARTS if o.get('keep')]; [PARTS.remove(o) for o in KEEP]; FIN = list(PARTS); [fin(o) for o in FIN if not o.get('quad') and o.name != 'tunnel']; PARTS.extend(KEEP)
[o.__setitem__('quad', o.get('quad', 0) or 2) for o in PARTS]                 # save() must not touch the source's normals
save('rangefinder', dict(id='rangefinder', wind=dict(axis=(0, 0, 1), angle=140, note='the thumb pushes the lever from the left round the back to the right, then it springs back'), shutter=dict(travel=1.0), weights=dict(back=1., top=.95, front=.6, bottom=.35, left=.6, right=.6), fine=[(p3(ex, -16, ez), 11, 1.15)], ao=14))
