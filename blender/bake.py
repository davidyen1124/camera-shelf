"""build/<id>.blend -> atlas, bake, GLB. blender/blender.sh -P blender/bake.py -- id=digital [n=2048] [spp=24]
1 drops faces no eye can reach  2 unwraps every solid part into one atlas, texels weighted by part (dens) and by which way it faces  3 bakes base colour, ORM, tangent normals (the parts
stay separate, so edge wear and rounded edges see one part at a time)  4 joins the parts per node, millimetres to metres, writes build/<id>_raw.glb and public/m/cameras.json. Then: node blender/pack.mjs <id>"""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
A = args(); id_ = A['id']; N_ = int(A.get('n', 2048)); SPP = int(A.get('spp', 18)); t0 = time.time(); bpy.ops.wm.open_mainfile(filepath=f"{BUILD}/{id_}{'_baked' if A.get('stage') == 'export' else ''}.blend"); sc = bpy.context.scene; meta = json.loads(sc['meta']); gpu(sc, SPP, 0, False); PIV.update({k: Matrix(m) for k, m in meta.pop('piv').items()})
def log(*a): print(*a, f'{time.time() - t0:.1f}s', flush=True)
P = [o for o in bpy.data.objects if o.get('part')]; solid = [o for o in P if not o.get('glass')]; other = [o for o in P if o.get('glass')]
def club(L):
    """fewer objects to bake: parts of one material and node whose boxes stay 1 mm apart become one mesh (edge wear and rounding still see each by itself)"""
    G = []
    for o in L:
        V = np.array([v.co for v in o.data.vertices]); lo, hi = V.min(0) - .5, V.max(0) + .5; key = (tuple(m.name for m in o.data.materials), o['node'])
        for g in G:
            if 'src' not in o.data.uv_layers and g[0] == key and all((lo > h).any() or (hi < l).any() for l, h, _ in g[1]): g[1].append((lo, hi, o)); break
        else: G.append((key, [(lo, hi, o)]))
    out = []
    for _, M in G:
        if len(M) == 1: out.append(M[0][2]); continue
        V, F, U, NN, MI, k = [], [], [], [], [], 0
        for _, _, o in M:
            me = o.data; uv = me.uv_layers['UVMap'].data; V += [v.co.copy() for v in me.vertices]; NN += [c.vector.copy() for c in me.corner_normals]; U += [u.uv.copy() for u in uv]; F += [[i + k for i in p.vertices] for p in me.polygons]; MI += [p.material_index for p in me.polygons]; k += len(me.vertices)
        q = M[0][2]; me = bpy.data.meshes.new(q.name + '_club'); me.from_pydata(V, [], F); [me.materials.append(m) for m in q.data.materials]; me.polygons.foreach_set('material_index', MI); me.polygons.foreach_set('use_smooth', [True] * len(F)); me.uv_layers.new(name='UVMap').data.foreach_set('uv', np.array(U, 'f4').ravel()); me.normals_split_custom_set(NN); q.data = me; out.append(q); [bpy.data.objects.remove(o, do_unlink=True) for _, _, o in M[1:]]
    return out
def atlas_and_bake():
    global solid
    ray_cull(P); trim_covered(P); solid = [o for o in solid if len(o.data.polygons)]; log('parts', len(solid), 'tris', sum(map(ntri, solid)))
    # ------------------------------------------------ atlas
    def sel(L):
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]
    for o in solid:
        [o.data.uv_layers.remove(o.data.uv_layers[n]) for n in [u.name for u in o.data.uv_layers if u.name != 'src']]; o.data.uv_layers.new(name='UVMap'); o.data.uv_layers.active = o.data.uv_layers['UVMap']; o.data.uv_layers['UVMap'].active_render = True
    bpy.context.tool_settings.mesh_select_mode = (False, False, True); own = [o for o in solid if 'src' not in o.data.uv_layers]
    for o in solid:
        if o not in own: n = len(o.data.loops) * 2; u = np.empty(n, 'f4'); o.data.uv_layers['src'].data.foreach_get('uv', u); u = (u.reshape(-1, 2) * np.array(o.get('srcmm', [1., 1.]), 'f4')).ravel(); o.data.uv_layers['UVMap'].data.foreach_set('uv', u)
    if own: sel(own); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=rad(float(A.get('ang', 60))), island_margin=0, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT')
    sel(solid); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale(); bpy.ops.object.mode_set(mode='OBJECT')
    FW = dict(back=1., top=.85, front=.72, bottom=.45, left=.62, right=.62); FW.update(meta.get('weights', {}))
    def islands(me, u):
        q = np.round(u * 1e5).astype('i8').tolist(); ed = {}; R = list(range(len(me.polygons)))
        def f(i):
            while R[i] != i: R[i] = R[R[i]]; i = R[i]
            return i
        for p in me.polygons:
            li, vi = list(p.loop_indices), list(p.vertices)
            for i in range(len(li)):
                j = (i + 1) % len(li); x, y = (vi[i], *q[li[i]]), (vi[j], *q[li[j]]); k = (x, y) if x < y else (y, x); o = ed.setdefault(k, p.index)
                if o != p.index: R[f(p.index)] = f(o)
        return np.array([f(i) for i in range(len(R))])
    # insides seen only through a slit get few texels: how much of the open air each larger island sees
    VT, FT, k0 = [], [], 0
    for o in solid: VT += [v.co for v in o.data.vertices]; FT += [[i + k0 for i in p.vertices] for p in o.data.polygons]; k0 += len(o.data.vertices)
    TR = BVHTree.FromPolygons(VT, FT, epsilon=0.); RV = np.random.default_rng(5); saved = [0., 0.]
    def seen(me, idx, ar):
        w = ar[idx] / ar[idx].sum(); hit = 0; pick = RV.choice(idx, 60, p=w)
        for i in pick:
            p = me.polygons[int(i)]; W = [me.vertices[j].co for j in p.vertices]; t = RV.integers(1, len(W) - 1); r1, r2 = math.sqrt(RV.random()), RV.random(); c = W[0] * (1 - r1) + W[t] * (r1 * (1 - r2)) + W[t + 1] * (r1 * r2) + p.normal * .01; q = p.normal.to_track_quat('Z', 'Y')
            for _ in range(24): z, a = math.sqrt(RV.random()), RV.random() * 6.2832; s_ = math.sqrt(1 - z * z); hit += TR.ray_cast(c, q @ Vector((s_ * math.cos(a), s_ * math.sin(a), z)), 400)[0] is None
        return hit / 1440
    hot = meta.get('fine', [])      # [((x, y, z), radius, gain)]: more texels round the finder
    for o in solid:
        me = o.data; l = me.uv_layers['UVMap'].data; u = np.empty(len(l) * 2, 'f4'); l.foreach_get('uv', u); u = u.reshape(-1, 2); I = islands(me, u); nr = np.array([p.normal for p in me.polygons]); ar = np.array([p.area for p in me.polygons]) + 1e-9; ce = np.array([p.center for p in me.polygons]); li = np.empty(len(l), 'i4')
        for p in me.polygons: li[p.loop_start:p.loop_start + p.loop_total] = p.index
        k = np.ones(len(nr))
        for i in np.unique(I):
            s = I == i; n = (nr[s] * ar[s, None]).sum(0); n /= np.linalg.norm(n) + 1e-9; w = np.maximum(np.array([-n[1], n[1], n[2], -n[2], n[0], -n[0]]), 0) ** 2; k_ = float((w * [FW['back'], FW['front'], FW['top'], FW['bottom'], FW['right'], FW['left']]).sum() / w.sum()); c = (ce[s] * ar[s, None]).sum(0) / ar[s].sum()
            for h, r, g in hot: k_ *= g if np.linalg.norm(c - np.array(h)) < r else 1.
            A_ = ar[s].sum(); saved[0] += A_
            if A_ > 25 and not o.get('nocull'): v_ = seen(me, np.where(s)[0], ar); g_ = .2 if v_ < .004 else .4 if v_ < .012 else 1.; k_ *= g_; saved[1] += A_ if g_ < 1 else 0
            k[s] = k_ * o['dens']
        u *= k[li][:, None]; l.foreach_set('uv', u.ravel())
    log('parts seen only through a slit', round(saved[1]), 'of', round(saved[0]), 'mm2')
    sel(solid); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.pack_islands(rotate=True, scale=True, margin_method='FRACTION', margin=.0016, shape_method=A.get('shape', 'CONCAVE')); bpy.ops.object.mode_set(mode='OBJECT')
    ar = big = 0
    for o in solid:
        me = o.data; l = me.uv_layers['UVMap'].data; u = np.empty(len(l) * 2, 'f4'); l.foreach_get('uv', u); u = u.reshape(-1, 2)
        for p in me.polygons:
            q = u[p.loop_start:p.loop_start + p.loop_total]; a = abs(np.sum(q[:, 0] * np.roll(q[:, 1], -1) - q[:, 1] * np.roll(q[:, 0], -1))) / 2; ar += a
            if p.area > big and p.normal.y < -.9: big = p.area; dens = math.sqrt(a / p.area) * N_
    log('atlas fill', round(float(ar), 3), 'texels per mm on the largest back face', round(dens, 1))
    # ------------------------------------------------ bake
    n0 = len(solid); solid = club(solid); log('objects to bake', len(solid), 'of', n0)
    for o in other: o.hide_render = True
    for k in ('base', 'orm', 'nor'): im[k] = bpy.data.images.new(k, N_, N_, alpha=False, float_buffer=False); im[k].colorspace_settings.name = 'sRGB' if k == 'base' else 'Non-Color'
    MS = {s.material for o in solid for s in o.material_slots if s.material}; R = {}
    for m in MS:
        nt = m.node_tree; b = nt.nodes['Principled BSDF']; out = next(n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'); bk = nt.nodes.new('ShaderNodeTexImage'); em = nt.nodes.new('ShaderNodeEmission'); cc = nt.nodes.new('ShaderNodeCombineColor'); ao = nt.nodes.new('ShaderNodeAmbientOcclusion'); ao.samples = 12; ao.inputs['Distance'].default_value = float(meta.get('ao', 14)); sa = nt.nodes.get('SRCAO'); mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; nt.links.new(ao.outputs[1], mu.inputs[0]); mu.inputs[1].default_value = 1.; nt.links.new(mu.outputs[0], cc.inputs[0])
        if sa: nt.links.new(sa.outputs[0], mu.inputs[1])
        for s, d in (('Roughness', 1), ('Metallic', 2)):
            if b.inputs[s].links: nt.links.new(b.inputs[s].links[0].from_socket, cc.inputs[d])
            else: cc.inputs[d].default_value = b.inputs[s].default_value
        nt.nodes.active = bk; R[m] = (nt, b, out, bk, em, cc)
    sc.render.bake.margin_type = 'EXTEND'; sel(solid)
    for k, ty in (('base', 'EMIT'), ('orm', 'EMIT'), ('nor', 'NORMAL')):
        for m, (nt, b, out, bk, em, cc) in R.items():
            bk.image = im[k]; nt.nodes.active = bk; [nt.links.remove(l) for l in list(em.inputs[0].links)]
            if k == 'base':
                if b.inputs['Base Color'].links: nt.links.new(b.inputs['Base Color'].links[0].from_socket, em.inputs[0])
                else: em.inputs[0].default_value = b.inputs['Base Color'].default_value
            if k == 'orm': nt.links.new(cc.outputs[0], em.inputs[0])
            nt.links.new((b if k == 'nor' else em).outputs[0], out.inputs[0])
        sc.cycles.samples = SPP if k != 'nor' else max(16, SPP // 2); bpy.ops.object.bake(type=ty, margin=5, use_clear=True); im[k].filepath_raw = f'{BUILD}/bake/{id_}_{k}.png'; im[k].file_format = 'PNG'; im[k].save(); log('baked', k)
    bpy.ops.wm.save_as_mainfile(filepath=f'{BUILD}/{id_}_baked.blend')
if A.get('stage') == 'export':        # the maps are there already
    im = {k: next(i for i in bpy.data.images if i.name == k) for k in ('base', 'orm', 'nor')}
else: im = {}; atlas_and_bake()
P = [o for o in bpy.data.objects if o.get('part')]; other = [o for o in P if o.get('glass')]
# ------------------------------------------------ join and export
fm = bpy.data.materials.new(f'{id_}_body'); fm.use_nodes = True; nt = fm.node_tree; b = nt.nodes['Principled BSDF']
def tex(k): n = nt.nodes.new('ShaderNodeTexImage'); n.image = im[k]; return n
nt.links.new(tex('base').outputs[0], b.inputs['Base Color']); s = nt.nodes.new('ShaderNodeSeparateColor'); nt.links.new(tex('orm').outputs[0], s.inputs[0]); nt.links.new(s.outputs[1], b.inputs['Roughness']); nt.links.new(s.outputs[2], b.inputs['Metallic']); nm = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(tex('nor').outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], b.inputs['Normal'])
g = bpy.data.node_groups.new('glTF Material Output', 'ShaderNodeTree'); g.interface.new_socket('Occlusion', in_out='INPUT', socket_type='NodeSocketFloat'); gn = nt.nodes.new('ShaderNodeGroup'); gn.node_tree = g; nt.links.new(s.outputs[0], gn.inputs[0])
def join(name, L, M, mat=None):
    V, F, U, NN, MI, mats, k = [], [], [], [], [], [], 0; I = M.inverted(); Q = I.to_3x3()
    for o in L:
        me = o.data; V += [(I @ v.co) * .001 for v in me.vertices]; NN += [Q @ c.vector for c in me.corner_normals]; uv = (me.uv_layers.get('UVMap') or me.uv_layers[0]).data if me.uv_layers else None; mm = [mat] if mat else list(me.materials)
        for p in me.polygons:
            F.append([i + k for i in p.vertices]); U += [uv[i].uv.copy() if uv else Vector((0, 0)) for i in p.loop_indices]; q = mm[0 if mat else p.material_index]
            if q not in mats: mats.append(q)
            MI.append(mats.index(q))
        k += len(me.vertices)
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index', MI); me.polygons.foreach_set('use_smooth', [True] * len(F)); l = me.uv_layers.new(name='UVMap').data; l.foreach_set('uv', np.array(U, 'f4').ravel()); me.normals_split_custom_set(NN); me.validate(); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
nodes = {}; EX = []; info = {}
for o in P:
    if len(o.data.polygons): nodes.setdefault(o['node'], []).append(o)
for n, L in nodes.items():
    M = PIV.get(n)
    if M is None: M = Matrix.Identity(4)
    if n not in PIV and n != 'body': vs = [v.co for o in L for v in o.data.vertices]; M = Matrix.Translation([(min(v[i] for v in vs) + max(v[i] for v in vs)) / 2 for i in range(3)]); f = L[0].data.polygons[0].normal if L[0].get('quad') else None
    e = bpy.data.objects.get(n)
    if e and e.type == 'MESH': e.name = e.name + '_src'
    e = bpy.data.objects.new(n, None); sc.collection.objects.link(e); e.name = n; M2 = M.copy(); M2.translation *= .001; e.matrix_world = M2; EX.append(e); S = [o for o in L if not o.get('glass')]; G = [o for o in L if o.get('glass')]; tr = 0
    for sfx, LL, mt in (('_m', S, fm), ('_g' if S else '_m', G, None)):
        if LL: c = join(n + sfx, LL, M, mt); c.parent = e; EX.append(c); tr += ntri(c)
    info[n] = dict(tris=tr)
for e in [o for o in bpy.data.objects if o.type == 'EMPTY' and o.get('node') and o not in EX]: e.location = e.matrix_world.translation * .001; EX.append(e); info[e.name] = dict(empty=True)
bpy.context.view_layer.update(); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in EX]
bpy.ops.export_scene.gltf(filepath=f'{BUILD}/{id_}_raw.glb', use_selection=True, export_yup=True, export_apply=False, export_animations=False, export_normals=True, export_tangents=False, export_extras=False, export_image_format='AUTO', export_cameras=False, export_lights=False)
def r3(v): return [round(v[0], 5) + 0., round(v[2], 5) + 0., round(-v[1], 5) + 0.]
for e in EX:
    if e.type == 'EMPTY': info[e.name]['pos'] = r3(e.matrix_world.translation)
for n in ('screen', 'eyeglass', 'counter', 'grid', 'flash'):
    if n in nodes: vs = [v.co for o in nodes[n] for v in o.data.vertices]; d = [(max(v[i] for v in vs) - min(v[i] for v in vs)) / 1000 for i in range(3)]; info[n]['size'] = [round(x, 4) for x in (d[0], d[2] if d[2] > d[1] else d[1])]
tris = sum(v.get('tris', 0) for v in info.values()); vs = [v.co for o in P for v in o.data.vertices]; lo, hi = [min(v[i] for v in vs) for i in range(3)], [max(v[i] for v in vs) for i in range(3)]
W = meta.get('wind'); sh = meta.get('shutter', {}); entry = dict(size=[round((hi[0] - lo[0]) / 1000, 4), round((hi[2] - lo[2]) / 1000, 4), round((hi[1] - lo[1]) / 1000, 4)], min=r3((lo[0] / 1000, hi[1] / 1000, lo[2] / 1000)), tris=tris, wind=dict(axis=r3(W['axis']), angle=W['angle'], **({'note': W['note']} if 'note' in W else {})) if W else None, shutter=dict(axis=[0, -1, 0], travel=round(sh.get('travel', 1) / 1000, 5)), nodes=info, glass=sorted({m.name for o in other for m in o.data.materials if m.get('glass')}))
entry.update(meta.get('extra', {})); json.dump(entry, open(f'{BUILD}/{id_}.json', 'w'), indent=1); log('EXPORTED', id_, tris, 'tris', json.dumps(entry)[:900])
