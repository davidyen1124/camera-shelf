"""The shelf as the page will show it: public shelf GLB, its light pictures, the shadows and the cameras lit by shelf_env.hdr only. blender/blender.sh -P blender/shelf_check.py -- [s=] [spp=] [shots=phone,...]
Everything baked is drawn as plain colour x light, so what comes out is what three.js draws (no light of its own)."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
A = args(); S = float(A.get('s', 1)); WEB = f'{BUILD}/web/'; bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; col = sc.collection; J = json.load(open(f'{WEB}shelf.json')); PUB = f'{ROOT}/public/'
def glb(p): b = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=p); return [o for o in bpy.data.objects if o not in b]
SH = glb(A.get('file') or f'{WEB}shelf.glb'); bpy.context.view_layer.update()
def sock(b, n): i = b.inputs[n]; return i.links[0].from_socket if i.links else None
def ao(m):
    """three.js multiplies all of a room picture's light, and the light pictures, by the red of the rough/metal map"""
    t = m.node_tree; b = t.nodes.get('Principled BSDF'); r = b and b.inputs['Roughness']; n = r and r.links and r.links[0].from_node
    while n and n.type == 'MATH': n = next((i.links[0].from_node for i in n.inputs if i.links), None)
    return n.outputs[0] if n and n.type == 'SEPARATE_COLOR' else None
def times(m, name, f):
    t = m.node_tree; b = t.nodes['Principled BSDF']; i = b.inputs[name]; x = t.nodes.new('ShaderNodeVectorMath' if i.type != 'VALUE' else 'ShaderNodeMath'); x.operation = 'SCALE' if i.type != 'VALUE' else 'MULTIPLY'; src = i.links[0].from_socket if i.links else None
    t.links.new(src, x.inputs[0]) if src else setattr(x.inputs[0], 'default_value', i.default_value if i.type == 'VALUE' else i.default_value[:3]); t.links.new(f, x.inputs['Scale'] if i.type != 'VALUE' else x.inputs[1]); t.links.new(x.outputs[0], i)
for n, L in J['lightmaps'].items():
    o = next(o for o in SH if o.type == 'MESH' and (o.name == n or (o.parent and o.parent.name == n))); print('SHELF', n, 'uv', [u.name for u in o.data.uv_layers])
    for m in o.data.materials:
        t = m.node_tree; b = t.nodes['Principled BSDF']; u = t.nodes.new('ShaderNodeUVMap'); u.uv_map = o.data.uv_layers[min(1, len(o.data.uv_layers) - 1)].name; i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(PUB + L['file']); i.extension = 'EXTEND'; t.links.new(u.outputs[0], i.inputs[0])
        a = t.nodes.new('ShaderNodeVectorMath'); a.operation = 'MULTIPLY'; c = sock(b, 'Base Color'); t.links.new(c, a.inputs[0]) if c else setattr(a.inputs[0], 'default_value', b.inputs['Base Color'].default_value[:3]); t.links.new(i.outputs[0], a.inputs[1]); mt = sock(b, 'Metallic'); d = t.nodes.new('ShaderNodeVectorMath'); d.operation = 'SCALE'; t.links.new(a.outputs[0], d.inputs[0]); s = t.nodes.new('ShaderNodeMath'); s.operation = 'MULTIPLY_ADD'; s.inputs[1].default_value = -L['range']; s.inputs[2].default_value = L['range']; t.links.new(mt, s.inputs[0]) if mt else setattr(s.inputs[0], 'default_value', b.inputs['Metallic'].default_value); t.links.new(s.outputs[0], d.inputs['Scale'])
        t.links.new(d.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1; bk = t.nodes.new('ShaderNodeVectorMath'); bk.operation = 'SCALE'; bk.inputs['Scale'].default_value = 1; mix = t.nodes.new('ShaderNodeMix'); mix.data_type = 'RGBA'; mix.inputs[6].default_value = (0, 0, 0, 1); (t.links.new(c, mix.inputs[7]) if c else None); (t.links.new(mt, mix.inputs[0]) if mt else setattr(mix.inputs[0], 'default_value', 0)); t.links.new(mix.outputs[2], b.inputs['Base Color'])
        # src/shelf.ts lit(): the room's reflection is scaled by the baked light, clamp(light * pi, 0, 1.3) * .6
        g = t.nodes.new('ShaderNodeRGBToBW'); t.links.new(i.outputs[0], g.inputs[0]); q = t.nodes.new('ShaderNodeMath'); q.operation = 'MULTIPLY'; q.inputs[1].default_value = L['range'] * math.pi; t.links.new(g.outputs[0], q.inputs[0]); q2 = t.nodes.new('ShaderNodeMath'); q2.operation = 'MINIMUM'; q2.inputs[1].default_value = 1.3; t.links.new(q.outputs[0], q2.inputs[0]); q3 = t.nodes.new('ShaderNodeMath'); q3.operation = 'MULTIPLY'; q3.inputs[1].default_value = .6 * .5; t.links.new(q2.outputs[0], q3.inputs[0]); t.links.new(q3.outputs[0], b.inputs['Specular IOR Level'])
        f = ao(m); print('SHELF', n, 'occlusion', bool(f)); [times(m, x, f) for x in ('Base Color', 'Specular IOR Level', 'Emission Color') if f]
if A.get('sheen'):         # what the page adds to the board from the room picture, before it is dimmed: lm.py takes it off again
    o = next(o for o in SH if o.type == 'MESH' and o.parent and o.parent.name == 'board'); m = o.data.materials[0]; t = m.node_tree; b = t.nodes['Principled BSDF']; f = ao(m); [t.links.remove(l) for x in ('Base Color', 'Specular IOR Level', 'Emission Color') for l in list(b.inputs[x].links)]; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Emission Strength'].default_value = 0; b.inputs['Specular IOR Level'].default_value = .5
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; e = w.node_tree.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(f'{WEB}shelf_env.hdr'); w.node_tree.links.new(e.outputs[0], w.node_tree.nodes['Background'].inputs[0])
    for q in SH: q.hide_render = q != o
    o.visible_diffuse = o.visible_glossy = o.visible_shadow = False; gpu(sc, 96, 0, False); W = 768; o.data.uv_layers.active = o.data.uv_layers[1]; c = bpy.data.objects.new('e', bpy.data.cameras.new('e')); col.objects.link(c); sc.camera = c; sc.render.bake.view_from = 'ACTIVE_CAMERA'; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o
    for i, x in enumerate((-.55, 0, .55)):
        c.matrix_world = Matrix.Translation((x, -1.05, .16)) @ Matrix.Rotation(rad(90) - .105, 4, 'X'); im = bpy.data.images.new('s', W, W, float_buffer=True, alpha=False); im.colorspace_settings.name = 'Non-Color'; n = t.nodes.new('ShaderNodeTexImage'); n.image = im; t.nodes.active = n; bpy.context.view_layer.update()
        bpy.ops.object.bake(type='COMBINED', pass_filter={'DIRECT', 'INDIRECT', 'DIFFUSE', 'GLOSSY', 'TRANSMISSION', 'EMIT'}, margin=4, use_clear=True); im.filepath_raw = f'{BUILD}/bake/view_sheen_{i}.exr'; im.file_format = 'OPEN_EXR'; im.save(); a = np.empty(W * W * 4, 'f4'); im.pixels.foreach_get(a); print('LOOK sheen', i, 'mean', round(float(a.reshape(-1, 4)[:, :3].mean()), 4), flush=True)
    A['shots'] = ''
for o in SH:
    if o.type == 'MESH': o.visible_diffuse = o.visible_glossy = o.visible_shadow = False
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(f'{WEB}shelf_env.hdr'); nt.links.new(e.outputs[0], nt.nodes['Background'].inputs[0])
import shelfkit as K
for k in K.CAMS:
    p = f'{WEB}{k}.glb'
    if not os.path.exists(p): continue
    L = glb(p); bpy.context.view_layer.update(); z = min((o.matrix_world @ Vector(c)).z for o in L if o.type == 'MESH' for c in o.bound_box); at_ = bpy.data.objects[f'at_{k}'].matrix_world; M = at_ @ Matrix.Rotation(math.pi, 4, 'Z') @ Matrix.Translation((0, 0, -z)); R = [o for o in L if o.parent is None or o.parent not in L]
    for o in R: o.matrix_world = M @ o.matrix_world
    for m in {m for o in L if o.type == 'MESH' for m in o.data.materials if m}:
        f = ao(m); [times(m, x, f) for x in ('Base Color', 'Specular IOR Level') if f]
    for o in L:
        if o.type == 'MESH': o.visible_diffuse = o.visible_shadow = o.visible_glossy = False     # three.js: nothing mirrors anything but the room picture
gpu(sc, int(A.get('spp', 64)), .02); sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = float(A.get('ev', 0)); sc.render.image_settings.file_format = 'JPEG'; sc.render.image_settings.quality = 93; sc.cycles.transparent_max_bounces = 16
def shot(name, x, asp, W, dist=1.05, zc=.16):
    wide = min(1.25, max(.45, .34 * asp / .62)); tanY = min(.42, wide / 2 / dist / asp); c = bpy.data.cameras.new(name); c.sensor_fit = 'VERTICAL'; c.sensor_width = c.sensor_height = 36; c.lens = 18 / tanY; c.clip_start = .05; o = bpy.data.objects.new(name, c); col.objects.link(o); o.matrix_world = Matrix.Translation((x, -dist, zc)) @ Matrix.Rotation(rad(90) - .105, 4, 'X'); sc.camera = o; sc.render.resolution_x, sc.render.resolution_y = int(W * S), int(W * S / asp); sc.render.filepath = f'{BUILD}/look/page_{name}.jpg'; bpy.ops.render.render(write_still=True); print('LOOK', name, flush=True)
P = dict(phone=(-.13, 390 / 844, 780), phone1=(-.52, 390 / 844, 780), phone2=(.52, 390 / 844, 780), laptop=(0, 1512 / 860, 1512), left=(-.4, 1512 / 860, 1512), right=(.4, 1512 / 860, 1512), nearl=(-.56, 1512 / 860, 1512, .4, .09))
for n in [n for n in A.get('shots', 'phone,phone2,laptop').split(',') if n]: x, asp, W_, *q = P[n]; shot(n, x, asp, W_, *q)
