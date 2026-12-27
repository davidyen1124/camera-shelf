"""Judge a camera like a photo. blender/blender.sh -P blender/look.py -- id=digital [src=blend|glb] [views=back,q,front,finder,top] [hdr=workshop|studio] [s=.5] [spp=96] [spin=0]
Renders build/look/<id>_<view>_<hdr>.png from build/<id>.blend (procedural) or public/m/<id>.glb (what the page gets); sheet.py glues them."""
import bpy, sys, os, math, json, time
from mathutils import Vector, Matrix
A = dict(s.split('=', 1) for s in sys.argv[sys.argv.index('--') + 1:] if '=' in s); HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); BUILD = f'{HERE}/build'; sys.path.insert(0, HERE)
HDR = f'{ROOT}/research/hdr/'; HD = dict(workshop=('artist_workshop_4k.hdr', 1.), studio=('christmas_photo_studio_01_4k.hdr', 1.), street=('urban_street_04_4k.hdr', .6))
id_ = A['id']; src = A.get('src', 'blend'); t0 = time.time()
# view: azimuth from the back (deg, + = from the photographer's right), elevation, distance mm, target mm, focal mm, w, h
W = dict(digital=105, compact=123, twin=100, instant=118, rangefinder=140, oneuse=110).get(id_, 200); HH = dict(digital=62, compact=67, twin=170, instant=122, rangefinder=82, oneuse=58).get(id_, 200)
VIEWS = dict(back=(0, 4, W * 3.6, (0, 0, 0), 120, 1170, int(1170 * HH / W * 1.16)), q=(-32, 24, W * 4.2, (0, 0, 0), 118, 1170, 900), qr=(34, 20, W * 4.2, (0, 0, 0), 118, 1170, 900), front=(152, 16, W * 4.2, (0, 0, 0), 118, 1170, 900), frontl=(204, 10, W * 4.2, (0, 0, 0), 118, 1170, 900), top=(0, 62, W * 4, (0, 0, 0), 110, 1170, 800), finder=(-14, 12, 150, None, 85, 1170, 900))
try: VIEWS.update(json.load(open(f'{HERE}/views.json')).get(id_, {}))
except FileNotFoundError: pass
if src == 'blend': bpy.ops.wm.open_mainfile(filepath=A.get('blend') or f'{BUILD}/{id_}.blend'); k = 1.
else:
    bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=A.get('file') or f'{ROOT}/public/m/{id_}.glb'); k = 1000.
    bpy.context.view_layer.update(); r = bpy.data.objects.new('k', None); bpy.context.scene.collection.objects.link(r); r.scale = (k,) * 3; [setattr(o, 'parent', r) for o in list(bpy.data.objects) if o.parent is None and o is not r]
sc = bpy.context.scene; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
for d in p.devices: d.use = d.type == 'METAL'
sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'GPU'; c.samples = int(A.get('spp', 96)); c.adaptive_threshold = .02; c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 10; c.transparent_max_bounces = 16; c.sample_clamp_indirect = 8; c.use_denoising = A.get('dn', '1') == '1'
sc.render.use_persistent_data = True; sc.view_settings.view_transform = 'AgX'; sc.view_settings.look = 'AgX - Medium High Contrast' if A.get('punch') else 'None'
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; nt = w.node_tree; e = nt.nodes.new('ShaderNodeTexEnvironment'); m = nt.nodes.new('ShaderNodeMapping'); tc = nt.nodes.new('ShaderNodeTexCoord'); nt.links.new(tc.outputs['Generated'], m.inputs[0]); nt.links.new(m.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], nt.nodes['Background'].inputs[0]); lp = nt.nodes.new('ShaderNodeLightPath'); bg2 = nt.nodes.new('ShaderNodeBackground'); bg2.inputs[0].default_value = (.16, .15, .14, 1); mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(lp.outputs['Is Camera Ray'], mx.inputs[0]); nt.links.new(nt.nodes['Background'].outputs[0], mx.inputs[1]); nt.links.new(bg2.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], nt.nodes['World Output'].inputs[0])
bpy.context.view_layer.update(); eg = bpy.data.objects.get('eyeglass'); ft = Vector((0, 0, 0))
if eg:
    P = [eg.matrix_world @ Vector(b) for b in eg.bound_box] if eg.type == 'MESH' else [q.matrix_world @ Vector(b) for q in eg.children_recursive if q.type == 'MESH' for b in q.bound_box]
    if P: ft = sum(P, Vector()) / len(P)
for gm in bpy.data.materials:        # glass as the page should draw it: a full-strength reflection over a thin tint
    if gm.name.startswith(('glass', 'eyeglass')) and gm.use_nodes:
        b = gm.node_tree.nodes['Principled BSDF']; t = gm.node_tree; al = b.inputs['Alpha'].default_value; tr = t.nodes.new('ShaderNodeBsdfTransparent'); gl = t.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = b.inputs['Roughness'].default_value; lw = t.nodes.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .5; pw = t.nodes.new('ShaderNodeMath'); pw.operation = 'POWER'; pw.inputs[1].default_value = 5; t.links.new(lw.outputs['Facing'], pw.inputs[0]); fr = t.nodes.new('ShaderNodeMath'); fr.operation = 'MULTIPLY_ADD'; fr.inputs[1].default_value = .95; fr.inputs[2].default_value = .045; t.links.new(pw.outputs[0], fr.inputs[0]); mx = t.nodes.new('ShaderNodeMixShader'); c_ = [1 - al * (1 - v) for v in b.inputs['Base Color'].default_value[:3]]; tr.inputs[0].default_value = (*c_, 1); t.links.new(fr.outputs[0], mx.inputs[0]); t.links.new(tr.outputs[0], mx.inputs[1]); t.links.new(gl.outputs[0], mx.inputs[2]); t.links.new(mx.outputs[0], next(n for n in t.nodes if n.type == 'OUTPUT_MATERIAL').inputs[0])
for o in bpy.data.objects:        # the page's live picture, stood in for by a photo
    if o.type == 'MESH' and (o.name.startswith('screen') or (o.parent and o.parent.name == 'screen')):
        m_ = bpy.data.materials.new('pic'); m_.use_nodes = True; t_ = m_.node_tree; i_ = t_.nodes.new('ShaderNodeTexImage'); i_.image = bpy.data.images.load(f'{BUILD}/look/pic.jpg', check_existing=True); b_ = t_.nodes['Principled BSDF']; b_.inputs['Base Color'].default_value = (.01, .01, .01, 1); b_.inputs['Roughness'].default_value = .4; t_.links.new(i_.outputs[0], b_.inputs['Emission Color']); b_.inputs['Emission Strength'].default_value = .55; o.data.materials.clear(); o.data.materials.append(m_)
cam = bpy.data.cameras.new('c'); co = bpy.data.objects.new('c', cam); sc.collection.objects.link(co); sc.camera = co; cam.clip_end = 1e5; cam.clip_start = 1; S = float(A.get('s', .5)); os.makedirs(f'{BUILD}/look', exist_ok=True)
for h in A.get('hdr', 'workshop').split(','):
    e.image = bpy.data.images.load(HDR + HD[h][0], check_existing=True); nt.nodes['Background'].inputs[1].default_value = HD[h][1] * float(A.get('ev', 1)); m.inputs['Rotation'].default_value[2] = math.radians(float(A.get('spin', 0)))
    for v in A.get('views', 'back,q,front,finder').split(','):
        az, el, dist, tgt, f, rw, rh = VIEWS[v]; tgt = Vector(tgt) if tgt is not None else ft; a, b = math.radians(az), math.radians(el)
        co.location = tgt + Vector((math.sin(a) * math.cos(b), -math.cos(a) * math.cos(b), math.sin(b))) * dist; co.rotation_euler = (tgt - co.location).to_track_quat('-Z', 'Y').to_euler(); cam.lens = f; cam.sensor_width = 36; cam.sensor_fit = 'HORIZONTAL'
        cam.dof.use_dof = True; cam.dof.focus_distance = dist - (12 if v != 'finder' else 0); cam.dof.aperture_fstop = f / 1000 * 1000 / (dist * .012)
        sc.render.resolution_x, sc.render.resolution_y = int(rw * S), int(rh * S); sc.render.filepath = f'{BUILD}/look/{id_}_{v}_{h}{"_glb" if src != "blend" else ""}{A.get("tag", "")}.png'; bpy.ops.render.render(write_still=True); print('LOOK', v, h, round(time.time() - t0, 1), flush=True)
