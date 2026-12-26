"""finds bad numbers in a build: normals or corners that are not finite, faces without area. blender/run.sh chk.py id=twin"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
A = args(); id_ = A['id']; bpy.ops.wm.open_mainfile(filepath=f'{BUILD}/{id_}.blend')
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    me = o.data; n = np.empty(len(me.loops) * 3, 'f4'); me.corner_normals.foreach_get('vector', n); n = n.reshape(-1, 3); v = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', v); l = np.linalg.norm(n, axis=1); a = np.array([p.area for p in me.polygons]); bad = (~np.isfinite(n)).any() or (~np.isfinite(v)).any() or (l < .5).any()
    if bad or (a < 1e-7).any(): print('LOOK bad' if bad else 'LOOK thin', id_, o.name, 'nan n', int((~np.isfinite(n)).sum()), 'nan v', int((~np.isfinite(v)).sum()), 'short n', int((l < .5).sum()), 'zero faces', int((a < 1e-7).sum()), 'of', len(a), flush=True)
print('LOOK checked', id_, len(bpy.data.objects))
