"""Camera_01: list its loose parts and render its back, top and finder. blender/run.sh rf_inspect.py"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
bpy.ops.wm.read_factory_settings(use_empty=True); bpy.ops.import_scene.gltf(filepath=f'{BUILD}/phm/Camera_01/4k/Camera_01.gltf'); o = bpy.data.objects['Camera_01']; bpy.data.objects.remove(bpy.data.objects['Camera_01_strap'], do_unlink=True)
o.data.transform(Matrix.Scale(1000, 4) @ Matrix.Rotation(math.pi, 4, 'Z') @ o.matrix_world); o.matrix_world = Matrix.Identity(4); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-3); st = [m.name for m in o.data.materials]; k = [i for i, n in enumerate(st) if n == 'Camera_01_strap'][0]; bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.material_index == k], context='FACES'); bm.faces.ensure_lookup_table(); uv = bm.loops.layers.uv.active; seen = set(); C = []
for f in bm.faces:
    if f.index in seen: continue
    S = [f]; seen.add(f.index); L = []
    while S:
        g = S.pop(); L.append(g)
        for e in g.edges:
            for h in e.link_faces:
                if h.index not in seen: seen.add(h.index); S.append(h)
    P = np.array([v.co for g in L for v in g.verts]); U = np.array([l[uv].uv for g in L for l in g.loops]); C.append((len(L), P.min(0), P.max(0), st[L[0].material_index][10:], U.mean(0)))
f = open(f'{BUILD}/rf_parts.txt', 'w')
for i, (n, a, b, m, u) in enumerate(sorted(C, key=lambda c: -c[0])): print(i, n, np.round(a, 1).tolist(), np.round(b, 1).tolist(), m, 'uv1600', np.round([u[0] * 1600, (1 - u[1]) * 1600]).astype(int).tolist(), file=f)
f.close(); bm.to_mesh(o.data); o.name = 'x'; bpy.ops.wm.save_as_mainfile(filepath=f'{BUILD}/rf_in.blend'); print('BUILT inspect', len(C))
