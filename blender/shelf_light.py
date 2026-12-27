"""Puts the shelf together from its baked parts and bakes its light. blender/blender.sh -P blender/shelf_light.py -- stage=look|bake|env|shadow|export [spp=] [n=]
Metres here. Light: a tall window at the left, in front of the wall; the rest of the room is a picture (Poly Haven artist_workshop, CC0), so the cameras get a real room to reflect."""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
import shelfkit as K
A = args(); ST = A.get('stage', 'look').split(','); t0 = time.time(); BK = f'{BUILD}/bake'; HDR = f'{BUILD}/../../research/hdr/artist_workshop_4k.hdr'; WEB = f'{BUILD}/web/'
def log(*a): print('SHELF', *a, f'{time.time() - t0:.1f}s', flush=True)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; col = sc.collection
def glb(p):
    b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=p); return [o for o in bpy.data.objects if o not in b]
def mesh(name, V, F, mat, uv=None, uv1=None):
    me = bpy.data.meshes.new(name); me.from_pydata(V, [], F); me.materials.append(mat); o = bpy.data.objects.new(name, me); col.objects.link(o)
    for n, U in (('UVMap', uv), ('LM', uv1)):
        if U: l = me.uv_layers.new(name=n).data; [setattr(l[i], 'uv', U[me.loops[i].vertex_index]) for i in range(len(l))]
    return o
def mat(name, c=(.8, .8, .8), tex=None, emit=None, rough=.9):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = rough
    if tex: i = m.node_tree.nodes.new('ShaderNodeTexImage'); i.image = img(tex); m.node_tree.links.new(i.outputs[0], b.inputs['Base Color'])
    if emit: b.inputs['Emission Color'].default_value = (*emit[0], 1); b.inputs['Emission Strength'].default_value = emit[1]
    return m
bo, pr = glb(f'{BUILD}/shelfboard_raw.glb'), glb(f'{BUILD}/shelfprops_raw.glb'); ME = {}
for o in bo + pr:
    if o.type == 'MESH': n = o.parent.name if o.parent else o.name; ME[n] = o
print('SHELF nodes', list(ME))
X0, X1, Z0, Z1, WY = -1.5, 1.5, -.64, .74, K.WALL / 1000; TL = .9
wm = mat('shelf_wall', tex=f'{TEX}/shelf_wall.png', rough=.95); q = [(X0, WY, Z0), (X1, WY, Z0), (X1, WY, Z1), (X0, WY, Z1)]; ME['wall'] = mesh('wall_m', q, [(0, 1, 2, 3)], wm, [((x - X0) / TL, (z - Z0) / TL) for x, _, z in q], [(0, 0), (1, 0), (1, 1), (0, 1)])
for n in ('board', 'props'): me = ME[n].data; l = me.uv_layers.new(name='LM').data; a = np.empty(len(me.loops) * 2, 'f4'); me.uv_layers[0].data.foreach_get('uv', a); l.foreach_set('uv', a)
# ---------------------------------------------------------------- the room: more wall round ours, floor, the window
EXT = []
def ext(name, V, c): o = mesh(name, V, [(0, 1, 2, 3)], mat(name, c)); EXT.append(o); return o
wc = (.80, .75, .67); y = WY + .002; ext('wall_big', [(-6, y, -2), (6, y, -2), (6, y, 2.2), (-6, y, 2.2)], wc); ext('floor', [(-6, y, -1.35), (6, y, -1.35), (6, -5, -1.35), (-6, -5, -1.35)], (.30, .17, .085))
WC, WN = Vector((-2.75, -1.35, .52)), (Vector((.05, .1, .02)) - Vector((-2.75, -1.35, .52))).normalized(); QW = WN.to_track_quat('Z', 'Y').to_matrix().to_4x4(); MW = Matrix.Translation(WC) @ QW; WW, WH = 1.5, 1.9
def win(name, x0, x1, y0, y1, d, m): o = mesh(name, [MW @ Vector(p) for p in ((x0, y0, d), (x1, y0, d), (x1, y1, d), (x0, y1, d))], [(0, 1, 2, 3)], m); EXT.append(o); return o
P_ = float(A.get('win', 33)); wmat = bpy.data.materials.new('sky'); wmat.use_nodes = True; t = wmat.node_tree; t.nodes.clear(); e = t.nodes.new('ShaderNodeEmission'); u = t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0], u.inputs[0]); g = t.nodes.new('ShaderNodeNewGeometry'); s = t.nodes.new('ShaderNodeSeparateXYZ'); t.links.new(g.outputs['Position'], s.inputs[0]); r = t.nodes.new('ShaderNodeMapRange'); t.links.new(s.outputs[2], r.inputs[0]); r.inputs[1].default_value = -.4; r.inputs[2].default_value = 1.4; r.inputs[3].default_value = .45; r.inputs[4].default_value = 1.15; mu = t.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.inputs[1].default_value = P_; t.links.new(r.outputs[0], mu.inputs[0]); t.links.new(mu.outputs[0], e.inputs[1]); e.inputs[0].default_value = (*[float(v) for v in A.get('sky', '1,.97,.92').split(',')], 1)
win('sky', -WW / 2, WW / 2, -WH / 2, WH / 2, 0, wmat); fm = mat('frame', (.72, .69, .62))
for x in (-WW / 2, -WW / 6, WW / 6, WW / 2): win('bar', x - .028, x + .028, -WH / 2 - .03, WH / 2 + .03, .045, fm)
for yy in (-WH / 2, -WH / 6, WH / 6, WH / 2): win('bar', -WW / 2 - .03, WW / 2 + .03, yy - .022, yy + .022, .046, fm)
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(HDR); mp = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Generated'], mp.inputs[0]); nt.links.new(mp.outputs[0], e.inputs[0]); mp.inputs['Rotation'].default_value[2] = rad(104); tn = nt.nodes.new('ShaderNodeMix'); tn.data_type = 'RGBA'; tn.blend_type = 'MULTIPLY'; tn.inputs[0].default_value = 1; nt.links.new(e.outputs[0], tn.inputs[6]); tn.inputs[7].default_value = (1.08, .98, .84, 1); nt.links.new(tn.outputs[2], nt.nodes['Background'].inputs[0]); nt.nodes['Background'].inputs[1].default_value = float(A.get('room', .2))
# ---------------------------------------------------------------- the cameras' places
AT = {}
for k, (x, yy, a) in K.CAMS.items(): AT[k] = Matrix.Translation((x / 1000, yy / 1000, 0)) @ Matrix.Rotation(rad(a), 4, 'Z')
def camera(k):
    p = f'{WEB}{k}.glb'
    if not os.path.exists(p): return None
    L = glb(p); bpy.context.view_layer.update(); z = min((o.matrix_world @ Vector(c)).z for o in L if o.type == 'MESH' for c in o.bound_box); M = AT[k] @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((0, 0, -z)); R = [o for o in L if o.parent is None or o.parent not in L]
    for o in R: o.matrix_world = M @ o.matrix_world
    bpy.context.view_layer.update(); return L
def gl(o_): return any(m and m.name.startswith(('glass', 'eyeglass')) for m in o_.data.materials) if o_.type == 'MESH' else False
def glassfix():
    for gm in bpy.data.materials:
        if gm.name.startswith(('glass', 'eyeglass')) and gm.use_nodes and not gm.get('ok'):
            gm['ok'] = 1; b = gm.node_tree.nodes['Principled BSDF']; t = gm.node_tree; al = b.inputs['Alpha'].default_value; tr = t.nodes.new('ShaderNodeBsdfTransparent'); g_ = t.nodes.new('ShaderNodeBsdfGlossy'); g_.inputs['Roughness'].default_value = b.inputs['Roughness'].default_value; lw = t.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; pw = t.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 5; t.links.new(lw.outputs['Facing'], pw.inputs[0]); fr = t.nodes.new('ShaderNodeMath'); fr.operation = 'MULTIPLY_ADD'; fr.inputs[1].default_value = .95; fr.inputs[2].default_value = .045; t.links.new(pw.outputs[0], fr.inputs[0]); mx = t.nodes.new('ShaderNodeMixShader'); tr.inputs[0].default_value = (*[1 - al * (1 - v) for v in b.inputs['Base Color'].default_value[:3]], 1); t.links.new(fr.outputs[0], mx.inputs[0]); t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(g_.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
VIEW = dict(phone=((0, -1.05, .16), 45.5, 390, 844), laptop=((0, -1.05, .16), None, 1512, 860))
def shot(name, x, asp, W, out, dist=1.05, zc=.16):
    """the page's own camera: up .16, 1.05 away, looking down .105 rad, .45 (phone) to 1.25 m wide"""
    wide = min(1.25, max(.45, .34 * asp / .62)); tanY = min(.42, wide / 2 / dist / asp); c = bpy.data.cameras.new(name); c.sensor_fit = 'VERTICAL'; c.sensor_width = c.sensor_height = 36; c.lens = 18 / tanY; c.clip_start = .05; o = bpy.data.objects.new(name, c); col.objects.link(o); o.matrix_world = Matrix.Translation((x, -dist, zc)) @ Matrix.Rotation(rad(90) - .105, 4, 'X'); sc.camera = o; sc.render.resolution_x, sc.render.resolution_y = W, round(W / asp); sc.render.filepath = out; bpy.ops.render.render(write_still=True); log('shot', name)
def view(ev=0.): sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = ev; sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93
if 'look' in ST:         # what the light does, straight from Cycles, cameras in their places
    gpu(sc, int(A.get('spp', 48)), .03); view(float(A.get('ev', 0))); glassfix()
    for k in AT: camera(k)
    glassfix(); S = float(A.get('s', 1)); P = dict(phone=(-.13, 390 / 844, 585), phone2=(.52, 390 / 844, 585), laptop=(0, 1512 / 860, 1512), left=(-.55, 1512 / 860, 1512), right=(.5, 1512 / 860, 1512), near=(.26, 1512 / 860, 1512, .3, .09), nearl=(-.56, 1512 / 860, 1512, .32, .07))
    for n in A.get('shots', 'phone,phone2,laptop,left,near,nearl').split(','): x, asp, W_, *q = P[n]; shot(n, x, asp, round(W_ * S), f"{BUILD}/look/shelf_{n}{A.get('tag', '')}.jpg", *q)
if 'env' in ST:
    gpu(sc, int(A.get('spp', 256)), .01); glassfix(); c = bpy.data.cameras.new('e'); c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; c.clip_start = .01; o = bpy.data.objects.new('e', c); col.objects.link(o); sc.camera = o; o.matrix_world = Matrix.Translation((0, -.075, .085)) @ Matrix.Rotation(rad(-90), 4, 'Z') @ Matrix.Rotation(rad(90), 4, 'X'); ME['props'].hide_render = True
    sc.render.resolution_x, sc.render.resolution_y = 512, 256; sc.view_settings.view_transform = 'Standard'; sc.render.image_settings.file_format = 'HDR'; sc.render.filepath = f'{WEB}shelf_env.hdr'; bpy.ops.render.render(write_still=True); view(); bpy.data.images['Render Result'].save_render(f'{BUILD}/look/shelf_env.jpg'); ME['props'].hide_render = False; log('env', os.path.getsize(f'{WEB}shelf_env.hdr'))
def sel(L): bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; bpy.context.view_layer.objects.active = L[0]
def plain_light():
    """light only: no metal, no glow, never a pure black that the bake would divide by"""
    for m in bpy.data.materials:
        b = m.node_tree.nodes.get('Principled BSDF') if m.node_tree else None
        if not b: continue
        [m.node_tree.links.remove(l) for l in list(b.inputs['Metallic'].links)]; b.inputs['Metallic'].default_value = 0; c = b.inputs['Base Color']
        if c.links: x = m.node_tree.nodes.new('ShaderNodeVectorMath'); x.operation = 'MAXIMUM'; x.inputs[1].default_value = (.02,) * 3; m.node_tree.links.new(c.links[0].from_socket, x.inputs[0]); m.node_tree.links.new(x.outputs[0], c)
        else: c.default_value = [max(v, .02) for v in c.default_value]
XS = (-.55, 0, .55)
def eye(x):
    """the page's own place to look from: 1.05 in front, .16 up"""
    c = bpy.data.objects.get('page_eye') or bpy.data.objects.new('page_eye', bpy.data.cameras.new('page_eye')); (c.name in col.objects) or col.objects.link(c); c.matrix_world = Matrix.Translation((x, -1.05, .16)) @ Matrix.Rotation(rad(90) - .105, 4, 'X'); sc.camera = c; sc.render.bake.view_from = 'ACTIVE_CAMERA'; bpy.context.view_layer.update()
def bake(o, uvn, W, H, out, spp, kind='DIFFUSE'):
    im = bpy.data.images.new('bk', W, H, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'; o.data.uv_layers.active = o.data.uv_layers[uvn]
    for m in o.data.materials: n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = im; m.node_tree.nodes.active = n
    sc.cycles.samples = spp; sel([o]); sc.render.bake.margin_type = 'EXTEND'; bpy.ops.object.bake(type=kind, margin=6, use_clear=True, **dict(DIFFUSE=dict(pass_filter={'DIRECT', 'INDIRECT'}), COMBINED=dict(pass_filter={'DIRECT', 'INDIRECT', 'DIFFUSE', 'GLOSSY', 'TRANSMISSION', 'EMIT'}), NORMAL=dict(normal_space='OBJECT')).get(kind, {}))
    if out: im.filepath_raw = out; im.file_format = 'OPEN_EXR'; im.save()
    a = np.empty(W * H * 4, 'f4'); im.pixels.foreach_get(a); a = a.reshape(H, W, 4)[..., :3]; bpy.data.images.remove(im); return a
if 'bake' in ST or 'shadow' in ST or 'view' in ST: gpu(sc, 256, 0, False); sc.cycles.diffuse_bounces = 6; sc.cycles.glossy_bounces = 1; plain_light() if 'bake' in ST else glassfix(); [setattr(ME[n], 'visible_shadow', False) for n in ME if n == 'glass_jar']
if 'bake' in ST:
    os.makedirs(BK, exist_ok=True); Sx = int(A.get('spp', 768))
    for n, W, H in (('wall', 1024, 472), ('board', 1536, 1536), ('props', 1536, 1536)): a = bake(ME[n], 'LM', W, H, f'{BK}/shelf_{n}.exr', Sx); log('light', n, 'mean', round(float(a.mean()), 3), 'max', round(float(a.max()), 2))
if 'view' in ST:           # the board as it truly looks from the page's place, sheen and all; lm.py fits the light picture to it
    for i, x in enumerate(XS): eye(x); a = bake(ME['board'], 'LM', 1536, 1536, f'{BK}/view_board_{i}.exr', int(A.get('spp', 160)), 'COMBINED'); log('view', i, 'mean', round(float(a.mean()), 3))
    for n in ('POSITION', 'NORMAL'): a = bake(ME['board'], 'LM', 1536, 1536, f'{BK}/view_{n.lower()}.exr', 1, n); log(n, a.reshape(-1, 3).min(0).round(3), a.reshape(-1, 3).max(0).round(3))
if 'shadow' in ST:         # how much darker each camera makes the board and the wall behind it, seen from the page's place: light and sheen together
    def med(n): a = np.empty(2048 * 2048 * 4, 'f4'); im = bpy.data.images.load(f'{BK}/{n}.png'); im.colorspace_settings.name = 'Non-Color'; im.pixels.foreach_get(a); a = a.reshape(-1, 4)[::7, :3]; return np.median(a[a[:, 1] > .02], 0)
    bc = med('shelfboard_base'); bc = np.where(bc < .04045, bc / 12.92, ((bc + .055) / 1.055) ** 2.4); ro = float(med('shelfboard_orm')[1]); log('board colour', bc.round(3), 'rough', round(ro, 2)); wh, ww = mat('like_board', [float(v) for v in bc], rough=ro), mat('like_wall', wc, rough=.95); OUT = {}
    for k in AT:
        L = camera(k)
        if not L: log('no camera yet:', k); continue
        eye(AT[k].translation.x); V = [o.matrix_world @ Vector(c) for o in L if o.type == 'MESH' for c in o.bound_box]; lo = [min(v[i] for v in V) for i in range(3)]; hi = [max(v[i] for v in V) for i in range(3)]; bx = (max(-.846, lo[0] - .075), min(.846, hi[0] + .15), -.1155, .1185); wx = (max(-1.4, lo[0] - .06), min(1.4, hi[0] + .27), .001, hi[2] + .10); R = {}
        Pb = mesh(f'pb_{k}', [(bx[0], bx[2], .0009), (bx[1], bx[2], .0009), (bx[1], bx[3], .0009), (bx[0], bx[3], .0009)], [(0, 1, 2, 3)], wh, [(0, 0), (1, 0), (1, 1), (0, 1)]); Pw = mesh(f'pw_{k}', [(wx[0], WY - .0008, wx[2]), (wx[1], WY - .0008, wx[2]), (wx[1], WY - .0008, wx[3]), (wx[0], WY - .0008, wx[3])], [(0, 1, 2, 3)], ww, [(0, 0), (1, 0), (1, 1), (0, 1)])
        for nm, p in (('b', Pb), ('w', Pw)):
            p.visible_shadow = False
            for on in (1, 0):
                for o in L: o.hide_render = not on or gl(o)
                R[nm, on] = bake(p, 'UVMap', 256, 256, None, int(A.get('spp', 768)), 'COMBINED')
            p.hide_render = True
        for o in L: bpy.data.objects.remove(o, do_unlink=True)
        for nm, rc in (('b', bx), ('w', wx)): r = (R[nm, 1].mean(-1) + 1e-4) / (R[nm, 0].mean(-1) + 1e-4); np.save(f'{BK}/sh_{k}_{nm}.npy', r.astype('f4')); OUT[f'{k}_{nm}'] = rc; log('shadow', k, nm, 'darkest', round(float(r.min()), 3), 'mean', round(float(r.mean()), 3))
        json.dump(OUT, open(f'{BK}/sh.json', 'w'))
if 'export' in ST:
    SHR = json.load(open(f'{BK}/sh.json')) if os.path.exists(f'{BK}/sh.json') else {}; TI = json.load(open(f'{BK}/sh_tiles.json')) if os.path.exists(f'{BK}/sh_tiles.json') else {}; EX = []
    for o in EXT: bpy.data.objects.remove(o, do_unlink=True)
    def node(n, M=Matrix.Identity(4)): old = bpy.data.objects.get(n); (old and setattr(old, 'name', n + '_old')); e = bpy.data.objects.new(n, None); col.objects.link(e); e.name = n; e.matrix_world = M; EX.append(e); return e
    for n in ('wall', 'board', 'props', 'glass_jar'): o = ME[n]; M = o.matrix_world.copy(); o.name = n + '_m'; o.parent = None; o.data.transform(M); o.matrix_world = Matrix.Identity(4); e = node(n); o.parent = e; EX.append(o)
    for k, M in AT.items(): node(f'at_{k}', M)
    if TI:
        sm = bpy.data.materials.new('shelf_shadow'); sm.use_nodes = True; b = sm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Roughness'].default_value = 1; b.inputs['Specular IOR Level'].default_value = 0; i = sm.node_tree.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(f'{BK}/sh_atlas.png'); sm.node_tree.links.new(i.outputs[1], b.inputs['Alpha']); sm.node_tree.links.new(i.outputs[0], b.inputs['Base Color']); sm.surface_render_method = 'BLENDED'
        for ki, k in enumerate(AT):            # every camera's own depth: neighbours overlap
            if f'{k}_b' not in TI: continue
            V, F, U = [], [], []; zb, yw = .0009 + ki * .00015, WY - .0007 - ki * .00015
            for nm in 'bw':
                x0, x1, a0, a1 = SHR[f'{k}_{nm}']; u0, v0, u1, v1 = TI[f'{k}_{nm}']; j = len(V); V += [(x0, a0, zb), (x1, a0, zb), (x1, a1, zb), (x0, a1, zb)] if nm == 'b' else [(x0, yw, a0), (x1, yw, a0), (x1, yw, a1), (x0, yw, a1)]; F.append((j, j + 1, j + 2, j + 3)); U += [(u0, v0), (u1, v0), (u1, v1), (u0, v1)]
            o = mesh(f'sh_{k}_m', V, F, sm, U); o.parent = node(f'sh_{k}'); EX.append(o)
    jm = ME['glass_jar'].data; jm.materials.clear()          # drawn as a thin mirror: plain see-through paint would look like milk
    for n, al, c in (('glass_jar', .1, (.82, .9, .86)), ('glass_jar_rim', .34, (.7, .84, .78))):
        m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Metallic'].default_value = 1; b.inputs['Roughness'].default_value = .05; b.inputs['Alpha'].default_value = al; m.surface_render_method = 'BLENDED'; m.use_backface_culling = n == 'glass_jar'; jm.materials.append(m)
    for p in jm.polygons: p.material_index = int(p.center.z > .086 or p.center.z < .006)
    for n in ('board', 'props'):       # colour, roughness/metal and normals as baked; the light sits in the second UVs
        ME[n].data.materials[0].name = f'shelf_{n}'
    bpy.context.view_layer.update(); sel([o for o in EX]); bpy.ops.export_scene.gltf(filepath=f'{BUILD}/shelf_raw.glb', use_selection=True, export_yup=True, export_apply=False, export_animations=False, export_normals=True, export_tangents=False, export_image_format='AUTO', export_cameras=False, export_lights=False); log('EXPORTED', sum(ntri(o) for o in EX if o.type == 'MESH'), 'tris', os.path.getsize(f'{BUILD}/shelf_raw.glb') >> 10, 'KB')
