"""Shared modelling kit for the cameras. Everything is built in MILLIMETRES (1 Blender unit = 1 mm) in the camera's own frame:
x right, z up, the back faces -y, the lens points +y. Parts stay separate objects with identity transforms until bake.py joins them.
Each part carries: o['node'] (which GLB node it lands in), o['dens'] (texel weight), o['glass'] (own material, not in the atlas)."""
import bpy, bmesh, math, os, sys, json, random, numpy as np
from mathutils import Vector, Matrix, Euler
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE); BUILD = f'{HERE}/build'; TEX = f'{ROOT}/art/tex'; HM = .5
def args(): return dict(s.split('=', 1) for s in sys.argv[sys.argv.index('--') + 1:] if '=' in s) if '--' in sys.argv else {}
def gpu(sc, spp=64, thr=.02, dn=True):
    p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices()
    for d in p.devices: d.use = d.type == 'METAL'
    sc.render.engine = 'CYCLES'; c = sc.cycles; c.device = 'GPU'; c.samples = spp; c.use_adaptive_sampling = thr > 0; c.adaptive_threshold = max(thr, .001); c.use_denoising = dn; c.denoiser = 'OPENIMAGEDENOISE'; sc.render.use_persistent_data = True
def fresh(): bpy.ops.wm.read_factory_settings(use_empty=True); PARTS.clear(); MATS.clear(); PIV.clear(); SDFS.clear()
def rad(a): return math.radians(a)
def lin(c):
    if isinstance(c, str): c = [int(c[i:i + 2], 16) / 255 for i in (1, 3, 5)]; return tuple(v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4 for v in c)
    return tuple(c)
# ------------------------------------------------------------------ frames: local u, v in the face, w outward
FACE = dict(back=((1, 0, 0), (0, 0, 1), (0, -1, 0)), front=((-1, 0, 0), (0, 0, 1), (0, 1, 0)), top=((1, 0, 0), (0, 1, 0), (0, 0, 1)), bottom=((1, 0, 0), (0, -1, 0), (0, 0, -1)), right=((0, 1, 0), (0, 0, 1), (1, 0, 0)), left=((0, -1, 0), (0, 0, 1), (-1, 0, 0)))
def at(face, x, y, z, rot=0, tilt=None):
    """matrix that puts a shape built in (u, v, w) at the world point x, y, z on a face; rot turns it about its own normal"""
    u, v, w = FACE[face]; M = Matrix((u, v, w)).transposed().to_4x4()
    if tilt: M = tilt.to_4x4() @ M
    return Matrix.Translation((x, y, z)) @ M @ Matrix.Rotation(rad(rot), 4, 'Z')
# ------------------------------------------------------------------ outlines: lists of (point, normal), counter-clockwise
def poly_round(P, R, n=6):
    P = [Vector(p) for p in P]; R = [R] * len(P) if not hasattr(R, '__len__') else R; o = []
    for i, p in enumerate(P):
        a, b = (P[i - 1] - p).normalized(), (P[(i + 1) % len(P)] - p).normalized(); r = R[i]
        if r <= 0:
            m = -(a + b); m = m.normalized() if m.length > 1e-6 else Vector((a.y, -a.x)); s = 1 / max(.3, math.sqrt((1 - a.dot(b)) / 2)); s = 1 / max(.3, math.sin(math.acos(max(-1, min(1, a.dot(b)))) / 2)); o.append((p, m * s * (1 if (P[(i + 1) % len(P)] - P[i - 1]).cross(p - P[i - 1]) < 0 else -1))); continue
        ang = math.acos(max(-1, min(1, a.dot(b)))); t = r / math.tan(ang / 2); c = p + (a + b).normalized() * r / math.sin(ang / 2); s = p + a * t - c; e = p + b * t - c; a0, a1 = math.atan2(s.y, s.x), math.atan2(e.y, e.x); d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi; sg = 1 if d > 0 else -1
        for k in range(n + 1): q = a0 + d * k / n; v = Vector((math.cos(q), math.sin(q))); o.append((c + v * r, v * sg))
    return o
def rrect(w, h, r, n=6): return poly_round([(-w / 2, -h / 2), (w / 2, -h / 2), (w / 2, h / 2), (-w / 2, h / 2)], min(r, w / 2 - 1e-4, h / 2 - 1e-4) if not hasattr(r, '__len__') else r, n)
def circ(r, n=48): return [(Vector((r * math.cos(a), r * math.sin(a))), Vector((math.cos(a), math.sin(a)))) for a in (2 * math.pi * k / n for k in range(n))]
def oval(a, b, n=64, p=2.):
    o = []
    for k in range(n): t = 2 * math.pi * k / n; c, s = math.cos(t), math.sin(t); q = Vector((a * math.copysign(abs(c) ** (2 / p), c), b * math.copysign(abs(s) ** (2 / p), s))); m = Vector((math.copysign(abs(q.x / a) ** (p - 1), q.x) / a, math.copysign(abs(q.y / b) ** (p - 1), q.y) / b)).normalized(); o.append((q, m))
    return o
def rr(w, h, r, L, n=6):
    """solid through rounded rectangles grown by o at height z: L = [(o, z), ...]; corners never fold"""
    return loft([[(p.x, p.y, z) for p, _ in rrect(w + 2 * o, h + 2 * o, max(r + o, .06), n)] for o, z in L])
def shift(O, x, y): return [(p + Vector((x, y)), n) for p, n in O]
def gear(r, d, n, duty=.5, ch=.25):
    """toothed outline: n teeth of depth d"""
    o = []
    for k in range(n):
        a = 2 * math.pi / n
        for f, q in ((0, r - d), (duty * ch, r), (duty * (1 + ch), r), (duty * (1 + 2 * ch), r - d)): t = a * (k + f); v = Vector((math.cos(t), math.sin(t))); o.append((v * q, v))
    return o
# ------------------------------------------------------------------ solids
PARTS = []
def obj(name, bm, mat, node='body', M=None, dens=1., keep=True, glass=False):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if M is not None:
        me.transform(M)
        if M.determinant() < 0: me.flip_normals()
    if mat is not None: me.materials.append(mat)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o['node'] = node; o['dens'] = dens
    if glass: o['glass'] = 1
    if keep: PARTS.append(o)
    return o
def rings(bm, L, close=True, cap0=True, cap1=True):
    R = [[bm.verts.new(p) for p in l] for l in L]; n = len(R[0])
    for a, b in zip(R, R[1:]):
        for i in range(n if close else n - 1): j = (i + 1) % n; bm.faces.new((a[i], a[j], b[j], b[i]))
    if cap0: bm.faces.new(R[0][::-1])
    if cap1: bm.faces.new(R[-1])
    return R
def prism(O, w0, w1, e0=0., e1=0., seg=3, crown=0., rows=0, waist=None):
    """outline O pulled from w0 to w1, edges rounded by e0 / e1; crown: the top (w1) domes up this much over its middle"""
    L = []
    if e0: L += [[(p.x - n.x * e0 * (1 - math.sin(t)), p.y - n.y * e0 * (1 - math.sin(t)), w0 + e0 * (1 - math.cos(t))) for p, n in O] for t in (math.pi / 2 * k / seg for k in range(seg + 1))]
    else: L.append([(p.x, p.y, w0) for p, n in O])
    if e1: L += [[(p.x - n.x * e1 * (1 - math.cos(t)), p.y - n.y * e1 * (1 - math.cos(t)), w1 - e1 + e1 * math.sin(t)) for p, n in O] for t in (math.pi / 2 * k / seg for k in range(seg + 1))]
    else: L.append([(p.x, p.y, w1) for p, n in O])
    bm = bmesh.new()
    if not crown: rings(bm, L); return bm
    top = L[-1]; cx = sum(p[0] for p in top) / len(top); cy = sum(p[1] for p in top) / len(top)
    for s in (.94, .84, .7, .52, .32, .14): L.append([(cx + (p[0] - cx) * s, cy + (p[1] - cy) * s, w1 + crown * (1 - s * s)) for p in top])
    R = rings(bm, L, cap1=False); c = bm.verts.new((cx, cy, w1 + crown)); n = len(R[-1]); [bm.faces.new((R[-1][i], R[-1][(i + 1) % n], c)) for i in range(n)]
    return bm
def fillet(P, n=4):
    """profile of (r, w) or (r, w, radius): rounds the marked corners"""
    o = []
    for i, p in enumerate(P):
        r = p[2] if len(p) > 2 else 0; q = Vector(p[:2])
        if not r or i in (0, len(P) - 1): o.append(tuple(q)); continue
        a, b = (Vector(P[i - 1][:2]) - q), (Vector(P[i + 1][:2]) - q); la, lb = a.length, b.length; a.normalize(); b.normalize(); ang = math.acos(max(-1, min(1, a.dot(b))))
        if ang > 3.1: o.append(tuple(q)); continue
        t = min(r / math.tan(ang / 2), la * .49, lb * .49); r = t * math.tan(ang / 2); c = q + (a + b).normalized() * r / math.sin(ang / 2); s, e = q + a * t - c, q + b * t - c; a0 = math.atan2(s.y, s.x); d = (math.atan2(e.y, e.x) - a0 + math.pi) % (2 * math.pi) - math.pi
        o += [tuple(c + Vector((math.cos(a0 + d * k / n), math.sin(a0 + d * k / n))) * r) for k in range(n + 1)]
    return o
def lathe(P, n=64, closed=False, fn=4, a0=0., a1=360.):
    """profile (r, w[, corner radius]) from the outside bottom, going round with the solid on its left; r = 0 ends close to a point"""
    P = fillet(P, fn); bm = bmesh.new(); full = abs(a1 - a0) >= 360; m = n if full else n + 1; V = []
    for r, w in P: V.append([bm.verts.new((0, 0, w))] if r < 1e-6 else [bm.verts.new((r * math.cos(a), r * math.sin(a), w)) for a in (rad(a0 + (a1 - a0) * k / n) for k in range(m))])
    pairs = list(zip(V, V[1:])) + ([(V[-1], V[0])] if closed else [])
    for a, b in pairs:
        for i in range(n):
            j = (i + 1) % m
            if len(a) == 1 and len(b) == 1: continue
            if len(a) == 1: bm.faces.new((a[0], b[j], b[i]))
            elif len(b) == 1: bm.faces.new((a[i], a[j], b[0]))
            else: bm.faces.new((a[i], a[j], b[j], b[i]))
    if not closed:
        if len(V[0]) > 1: bm.faces.new(V[0][::-1])
        if len(V[-1]) > 1: bm.faces.new(V[-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
def box(w, h, d, e=0., seg=2):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
    for v in bm.verts: v.co = Vector((v.co.x * w, v.co.y * h, v.co.z * d))
    if e: bmesh.ops.bevel(bm, geom=bm.edges[:], offset=e, segments=seg, affect='EDGES', profile=.5)
    return bm
def sweep(path, prof, closed=False, up=(0, 0, 1), scale=None, twist=None):
    """profile [(a, b)] carried along 3D points (parallel transport from up)"""
    P = [Vector(p) for p in path]; n = len(P); U = Vector(up); L = []
    for i, p in enumerate(P):
        t = (P[(i + 1) % n] - P[i - 1]) if closed or 0 < i < n - 1 else (P[1] - P[0] if i == 0 else P[-1] - P[-2]); t.normalize(); U = (U - t * U.dot(t)).normalized(); S = t.cross(U); k = scale[i] if scale else 1.; a = twist[i] if twist else 0; u, s = U * math.cos(a) + S * math.sin(a), S * math.cos(a) - U * math.sin(a); L.append([p + s * q[0] * k + u * q[1] * k for q in prof])
    bm = bmesh.new()
    if closed:
        R = [[bm.verts.new(q) for q in l] for l in L]; m = len(prof)
        for i in range(n):
            for j in range(m): k = (j + 1) % m; bm.faces.new((R[i][j], R[i][k], R[(i + 1) % n][k], R[(i + 1) % n][j]))
    else: rings(bm, L)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
def loft(L): bm = bmesh.new(); rings(bm, L); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return bm
def xf(bm, M): bm.transform(M); (M.determinant() < 0) and bmesh.ops.reverse_faces(bm, faces=bm.faces); return bm
def merge(*B):
    o = bmesh.new()
    for b in B: me = bpy.data.meshes.new('t'); b.to_mesh(me); b.free(); o.from_mesh(me); bpy.data.meshes.remove(me)
    return o
def sdf(name, f, lo, hi, vox, mat, tris=20000, node='body', dens=1., adapt=.0, keep=True):
    """solid from a signed distance function f(X, Y, Z) in mm; normals come from the function itself in fin()"""
    import openvdb as vdb
    lo, hi = np.array(lo, 'f8'), np.array(hi, 'f8'); n = np.ceil((hi - lo) / vox).astype(int) + 1; X, Y, Z = np.meshgrid(*[(lo[i] + np.arange(n[i]) * vox).astype('f4') for i in range(3)], indexing='ij'); d = f(X, Y, Z).astype('f4'); g = vdb.FloatGrid(4. * vox); g.copyFromArray(np.clip(d, -4 * vox, 4 * vox)); T, Tr, Q = None, None, None
    P, T, Q = g.convertToPolygons(isovalue=0., adaptivity=adapt); P = P * vox + lo; bm = bmesh.new(); V = [bm.verts.new(p) for p in P]
    for q in list(Q) + list(T):
        try: bm.faces.new([V[i] for i in q][::-1])
        except ValueError: pass
    o = obj(name, bm, mat, node, dens=dens, keep=keep); bm = bmesh.new(); bm.from_mesh(o.data); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); bm.to_mesh(o.data); bm.free()
    if ntri(o) > tris: decimate(o, tris)
    SDFS[o.name] = f; return o
SDFS = {}
def rbox3(X, Y, Z, c, h, r):
    """rounded box distance: centre c, half size h, radius r"""
    q = [np.abs(a - b) - k + r for a, b, k in zip((X, Y, Z), c, h)]; return np.sqrt(sum(np.maximum(v, 0) ** 2 for v in q)) + np.minimum(np.maximum(np.maximum(q[0], q[1]), q[2]), 0) - r
def smin(a, b, k): h = np.maximum(k - np.abs(a - b), 0) / k; return np.minimum(a, b) - h * h * k * .25
def smax(a, b, k): return -smin(-a, -b, k)
# ------------------------------------------------------------------ mesh work
def ntri(o): return sum(len(p.vertices) - 2 for p in o.data.polygons)
def evald(o):
    dg = bpy.context.evaluated_depsgraph_get(); dg.update(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); old = o.data; o.data = me; me.name = o.name; bpy.data.meshes.remove(old); return o
def decimate(o, n): m = o.modifiers.new('d', 'DECIMATE'); m.ratio = min(1, n / ntri(o)); return evald(o)
def vol(o): bm = bmesh.new(); bm.from_mesh(o.data); v = bm.calc_volume(); bm.free(); return v
def cut(o, *C, op='DIFFERENCE', solver='MANIFOLD', mat=None):
    """subtract cutters (bmesh or objects). mat: faces made by the cutter get this material"""
    for c in C:
        if isinstance(c, bmesh.types.BMesh): c = obj('cut', c, mat, keep=False)
        elif mat: c.data.materials.clear(); c.data.materials.append(mat)
        v = vol(o)
        for s in ('EXACT',) if mat else (solver, 'EXACT'):
            me0 = o.data.copy(); m = o.modifiers.new('b', 'BOOLEAN'); m.operation = op; m.solver = s; m.object = c
            if s == 'EXACT': m.material_mode = 'TRANSFER' if mat else 'INDEX'
            evald(o); w = vol(o); good = len(o.data.polygons) > 0 and (abs(w) < abs(v) + 1e-6 if op == 'DIFFERENCE' else True) and abs(w - v) > 1e-7
            if good: bpy.data.meshes.remove(me0); break
            old = o.data; o.data = me0; bpy.data.meshes.remove(old)
        else: print('!! boolean did nothing:', o.name, 'volume', round(v, 2), flush=True)
        if mat and mat.name not in [q.name for q in o.data.materials if q]: o.data.materials.append(mat)
        bpy.data.objects.remove(c, do_unlink=True)
    return o
def fin(o, ang=32, weld=2e-4):
    """clean up, mark hard edges, face-weighted normals (flat faces stay flat); SDF parts take their normals from the function"""
    me = o.data; L = list(me.materials); keep = [m for i, m in enumerate(L) if m and m not in L[:i]]; ix = [keep.index(L[p.material_index]) if p.material_index < len(L) and L[p.material_index] else 0 for p in me.polygons]; me.materials.clear(); [me.materials.append(m) for m in keep]; me.polygons.foreach_set('material_index', ix)
    bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=weld); bmesh.ops.dissolve_degenerate(bm, edges=bm.edges, dist=weld)
    bad = [e for e in bm.edges if len(e.link_faces) != 2]
    for f in bm.faces: f.smooth = True
    for e in bm.edges: e.smooth = len(e.link_faces) == 2 and e.calc_face_angle(0) < rad(ang)
    bm.to_mesh(me); bm.free(); m = o.modifiers.new('w', 'WEIGHTED_NORMAL'); m.keep_sharp = True; m.weight = 90; m.mode = 'FACE_AREA_WITH_ANGLE'; evald(o); me = o.data
    f = SDFS.get(o.name)
    if f:
        n = len(me.loops); V = np.empty(len(me.vertices) * 3, 'f4'); me.vertices.foreach_get('co', V); V = V.reshape(-1, 3); g = np.stack([f(*(V + np.eye(3)[i] * .05).T) - f(*(V - np.eye(3)[i] * .05).T) for i in range(3)], -1); g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-9); d = np.abs(f(*V.T)); li = np.empty(n, 'i4'); me.loops.foreach_get('vertex_index', li); N = np.empty(n * 3, 'f4'); me.corner_normals.foreach_get('vector', N); N = N.reshape(-1, 3); fn = np.empty((n, 3), 'f4')
        for p in me.polygons: fn[p.loop_start:p.loop_start + p.loop_total] = p.normal
        ok = (d[li] < .06) & ((g[li] * fn).sum(1) > .9); N[ok] = g[li][ok]; me.normals_split_custom_set(N)
    return len(bad)
def ray_cull(P, keep=(), n=48, far=400):
    """drop faces no eye can reach: from a face's corners and middle no ray gets out of the camera"""
    solid = [o for o in P if not o.get('glass')]; V, F, k = [], [], 0
    for o in solid:
        for v in o.data.vertices: V.append(v.co)
        for p in o.data.polygons: F.append([i + k for i in p.vertices])
        k += len(o.data.vertices)
    T = BVHTree.FromPolygons(V, F, epsilon=0.); rnd = random.Random(3); D = []
    for i in range(n): z = 1 - (i + .5) / n; a = i * 2.39996; s = math.sqrt(1 - z * z); D.append(Vector((s * math.cos(a), s * math.sin(a), z)))
    tot = 0
    for o in solid:
        if o['node'] not in ('body', 'props') or o.get('nocull'): continue
        bm = bmesh.new(); bm.from_mesh(o.data, vertex_normals=False); dead = []
        for f in bm.faces:
            q = f.normal.to_track_quat('Z', 'Y'); c = f.calc_center_median(); S = [c] + [c.lerp(v.co, .93) for v in f.verts[:]][::max(1, len(f.verts) // 8)]; S = S[:9]; vis = False; ar = f.calc_area()
            if ar > 2:           # a big face may show only in one corner
                W = f.verts[:]; tri = [(W[0].co, W[i].co, W[i + 1].co) for i in range(1, len(W) - 1)]; wt = [max(1e-9, (b_ - a_).cross(c_ - a_).length) for a_, b_, c_ in tri]
                for a_, b_, c_ in rnd.choices(tri, wt, k=min(90, int(ar * 1.5) + 10)): r1, r2 = math.sqrt(rnd.random()), rnd.random(); S.append(a_ * (1 - r1) + b_ * (r1 * (1 - r2)) + c_ * (r1 * r2))
            for s in S:
                s = s + f.normal * .004
                for d in D:
                    if T.ray_cast(s, q @ d, far)[0] is None: vis = True; break
                if vis: break
            if not vis: dead.append(f)
        if dead: tot += len(dead); me = o.data; bmesh.ops.delete(bm, geom=dead, context='FACES'); bm.to_mesh(me)
        bm.free()
    print('culled', tot, 'hidden faces', flush=True)
def trim_covered(P, step=2.4, least=140., n=40, far=400):
    """big flat faces lying under a panel or facing the closed inside: cut the covered middle out (their corner normals stay), so the texture goes to what is seen"""
    from mathutils.geometry import tessellate_polygon
    solid = [o for o in P if not o.get('glass') and len(o.data.polygons)]; V, F, k = [], [], 0
    for o in solid: V += [v.co for v in o.data.vertices]; F += [[i + k for i in p.vertices] for p in o.data.polygons]; k += len(o.data.vertices)
    T = BVHTree.FromPolygons(V, F, epsilon=0.); D = []; gone = total = cuts = 0
    for i in range(n): z = 1 - (i + .5) / n; a = i * 2.39996; r = math.sqrt(1 - z * z); D.append(Vector((r * math.cos(a), r * math.sin(a), z)))
    def biggest(M):
        """largest all-true rectangle: rows and columns, ends excluded"""
        best = (0,); H = np.zeros(M.shape[1], int)
        for y in range(M.shape[0]):
            H = np.where(M[y], H + 1, 0); st = []
            for x in range(len(H) + 1):
                h = H[x] if x < len(H) else 0; s0 = x
                while st and st[-1][1] >= h:
                    s0, hh = st.pop(); best = max(best, (hh * (x - s0), y - hh + 1, y + 1, s0, x))
                st.append((s0, h))
        return best
    for o in solid:
        if o['node'] not in ('body', 'props') or o.get('nocull') or 'src' in o.data.uv_layers: continue
        me = o.data; CN = [c.vector.copy() for c in me.corner_normals]; new = {}
        for p in me.polygons:
            total += p.area
            if p.area < 2 * least: continue
            nz = p.normal.copy(); E = max(((me.vertices[p.vertices[i]].co - me.vertices[p.vertices[i - 1]].co) for i in range(len(p.vertices))), key=lambda e: e.length); ax = (E - nz * E.dot(nz)).normalized(); ay = nz.cross(ax); c0 = p.center.copy(); W = [me.vertices[i].co for i in p.vertices]
            if max(abs((w - c0).dot(nz)) for w in W) > .02: continue
            Q = np.array([((w - c0).dot(ax), (w - c0).dot(ay)) for w in W]); lo, hi = Q.min(0), Q.max(0); nx, ny = [max(3, int((h - l) / step)) for l, h in zip(lo, hi)]; X = np.linspace(lo[0], hi[0], nx + 1); Y = np.linspace(lo[1], hi[1], ny + 1); gx, gy = np.meshgrid(X, Y); ins = np.zeros(gx.shape, bool)
            for i in range(len(Q)):
                (x0, y0), (x1, y1) = Q[i - 1], Q[i]; c = (y0 > gy) != (y1 > gy); ins ^= c & (gx < (x1 - x0) * (gy - y0) / ((y1 - y0) or 1e-12) + x0)
            q = nz.to_track_quat('Z', 'Y'); R = [q @ d for d in D]; hid = ins.copy()
            for j, i in zip(*np.where(ins)):
                s0 = c0 + ax * gx[j, i] + ay * gy[j, i] + nz * .004
                for d in R:
                    if T.ray_cast(s0, d, far)[0] is None: hid[j, i] = False; break
            e = hid.copy(); e[1:] &= hid[:-1]; e[:-1] &= hid[1:]; e[:, 1:] &= e[:, :-1].copy(); e[:, :-1] &= e[:, 1:].copy(); e[0] = e[-1] = False; e[:, 0] = e[:, -1] = False; holes = []
            for _ in range(3):
                b = biggest(e)
                if b[0] < 4: break
                _, y0, y1, x0, x1 = b; A_ = (X[x1 - 1] - X[x0]) * (Y[y1 - 1] - Y[y0])
                if A_ < least: break
                holes.append((X[x0], Y[y0], X[x1 - 1], Y[y1 - 1])); gone += A_; e[max(0, y0 - 2):y1 + 2, max(0, x0 - 2):x1 + 2] = False
            if holes: new[p.index] = (holes, c0, ax, ay, nz)
        if not new: continue
        VV = [v.co.copy() for v in me.vertices]; FF, NN, MI, SM, SH = [], [], [], [], {tuple(sorted(e.vertices)) for e in me.edges if e.use_edge_sharp}
        for p in me.polygons:
            vi = list(p.vertices); ln = [CN[l] for l in p.loop_indices]
            if p.index not in new: FF.append(vi); NN += ln; MI.append(p.material_index); continue
            holes, c0, ax, ay, nz = new[p.index]; idx = vi[:]; nr = ln[:]; pl = [[Vector(((VV[i] - c0).dot(ax), (VV[i] - c0).dot(ay), 0)) for i in vi]]
            for x0, y0, x1, y1 in holes:
                h = [(x0, y0), (x0, y1), (x1, y1), (x1, y0)]; pl.append([Vector((*u, 0)) for u in h]); idx += range(len(VV), len(VV) + 4); VV += [c0 + ax * u[0] + ay * u[1] for u in h]; nr += [nz] * 4
            flat = [v for l in pl for v in l]; tri = tessellate_polygon(pl); ar = 0
            for t in tri:
                a, b, c = [flat[i] for i in t]; cr = (b - a).cross(c - a).z; ar += abs(cr) / 2
                if abs(cr) < 1e-7: continue
                t = t if cr > 0 else (t[0], t[2], t[1]); FF.append([idx[i] for i in t]); NN += [nr[i] for i in t]; MI.append(p.material_index)
            want = p.area - sum((x1 - x0) * (y1 - y0) for x0, y0, x1, y1 in holes)
            if abs(ar - want) > .02 * want + .5: print('!! trim', o.name, 'area', round(ar, 1), 'wanted', round(want, 1), flush=True)
            cuts += len(holes)
        m2 = bpy.data.meshes.new(me.name + '_t'); m2.from_pydata(VV, [], FF); [m2.materials.append(m) for m in me.materials]; m2.polygons.foreach_set('material_index', MI); m2.polygons.foreach_set('use_smooth', [True] * len(FF))
        for e in m2.edges: e.use_edge_sharp = tuple(sorted(e.vertices)) in SH
        m2.normals_split_custom_set([tuple(v) for v in NN]); o.data = m2
    print('culled', cuts, 'covered middles,', round(gone), 'of', round(total), 'mm2', flush=True)
# ------------------------------------------------------------------ materials
MATS = {}
class N:
    """small node writer"""
    def __init__(s, nt): s.t = nt; s.pos = s.n('ShaderNodeNewGeometry').outputs['Position']; s.g = {}
    def n(s, k, **kw):
        q = s.t.nodes.new(k)
        for a, v in kw.items(): setattr(q, a, v)
        return q
    def set(s, i, v):
        if hasattr(v, 'is_output'): s.t.links.new(v, i)
        elif v is not None: i.default_value = v
    def m(s, op, a, b=None, c=None, clamp=False):
        q = s.n('ShaderNodeMath', operation=op, use_clamp=clamp)
        for i, v in zip(q.inputs, (a, b, c)): s.set(i, v)
        return q.outputs[0]
    def vm(s, op, a, b=None, k=None):
        q = s.n('ShaderNodeVectorMath', operation=op); s.set(q.inputs[0], a); s.set(q.inputs[1], b)
        if k is not None: s.set(q.inputs[3], k)
        return q.outputs[1 if op in ('DOT_PRODUCT', 'LENGTH', 'DISTANCE') else 0]
    def map(s, v, a, b, c=0., d=1., smooth=True):
        q = s.n('ShaderNodeMapRange', interpolation_type='SMOOTHSTEP' if smooth else 'LINEAR', clamp=True)
        for i, x in zip(q.inputs[:5], (v, a, b, c, d)): s.set(i, x)
        return q.outputs[0]
    def mix(s, f, a, b):
        q = s.n('ShaderNodeMix', data_type='RGBA'); s.set(q.inputs[0], f)
        for i, x in ((6, a), (7, b)): s.set(q.inputs[i], (*x, 1) if isinstance(x, tuple) and len(x) == 3 else x)
        return q.outputs[2]
    def fmix(s, f, a, b): q = s.n('ShaderNodeMix', data_type='FLOAT'); s.set(q.inputs[0], f); s.set(q.inputs[2], a); s.set(q.inputs[3], b); return q.outputs[0]
    def noise(s, size, det=3, rough=.55, stretch=None, seed=0., dist=0.):
        """0-1 noise with features about size mm"""
        v = s.pos
        if stretch or seed: v = s.vm('MULTIPLY', v, stretch or (1, 1, 1)); v = s.vm('ADD', v, (seed * 17.3, seed * 9.1, seed * 31.7))
        q = s.n('ShaderNodeTexNoise', noise_dimensions='3D'); s.set(q.inputs['Vector'], v); s.set(q.inputs['Scale'], 1 / size); s.set(q.inputs['Detail'], det); s.set(q.inputs['Roughness'], rough); s.set(q.inputs['Distortion'], dist); return q.outputs[0]
    def grime(s, k=1.):
        if k not in s.g:
            q = s.n('ShaderNodeTexImage', projection='BOX', projection_blend=.25); q.image = img(f'{TEX}/grime.png', True); s.set(q.inputs[0], s.vm('SCALE', s.pos, k=k / 60)); p = s.n('ShaderNodeSeparateColor'); s.set(p.inputs[0], q.outputs[0]); s.g[k] = p.outputs
        return s.g[k]
    def ao(s, dist, inside=False, local=False, smp=8):
        q = s.n('ShaderNodeAmbientOcclusion', samples=smp, inside=inside, only_local=local); s.set(q.inputs['Distance'], dist); return q.outputs[1]
def img(p, data=False):
    im = bpy.data.images.load(p, check_existing=True)
    if data: im.colorspace_settings.name = 'Non-Color'
    return im
def decal(name, face, c, size, at_, near=2., h=True, rough=None, metal=0., paint=True, facing=.5, fade=1.):
    """a sheetart picture laid on a face: c = centre in the face's own u, v world axes given as x, y, z of the sheet centre; at_ is unused depth"""
    return dict(name=name, face=face, c=c, size=size, near=near, h=h, rough=rough, metal=metal, paint=paint, facing=facing, fade=fade)
def sheet(name, face, c, size, near=2., **kw): return decal(name, face, c, size, None, near, **kw)
def wrap(name, axis, c, r, zero, size, near=.6, **kw):
    """a sheet wrapped round a cylinder: axis (outward = up of the picture), c = a point on it at the middle of the band, zero = direction of the middle of the picture"""
    return dict(decal(name, 'cyl', c, size, None, near, **kw), axis=Vector(axis), r=r, zero=Vector(zero))
def skin(name, col, rough=.5, metal=0., vary=.05, tone=None, grain=None, wear=None, dirt=.35, dirtcol='#17130f', dist=1.2, dust=.12, dustcol='#8d8578', grease=.12, scratch=.25, scratchcol=None, scratchmetal=None, rnd=.22, decals=(), hot=(), spec=.5, height=None, emit=None, grimek=1., low=0.):
    """layered surface: base + tone drift + grain + prints + edge wear + scratches + dirt in the seams + dust on top + grease.
    grain: (kind, size mm, height mm); wear: dict(col, rough, metal, r, amt, soft); hot: [((x, y, z), radius, strength)] places hands polish"""
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']; q = N(t); MATS[name] = m; col = lin(col); G = q.grime(grimek)
    big = q.noise(16, 4, seed=1); mid = q.noise(3.2, 4, seed=2); fine = q.noise(.55, 3, seed=3)
    v = q.m('ADD', q.m('MULTIPLY', q.m('SUBTRACT', big, .5), vary * 2.2), q.m('MULTIPLY', q.m('SUBTRACT', mid, .5), vary)); base = q.mix(q.m('MULTIPLY', q.map(big, .35, .7), tone[1]) if tone else 0., (*col, 1), (*lin(tone[0]), 1) if tone else (*col, 1)); base = q.vm('SCALE', base, k=q.m('ADD', v, 1.))
    R = q.m('ADD', rough, q.m('MULTIPLY', q.m('SUBTRACT', mid, .5), .1)); M = metal; H = []; hotm = None
    for c, r, k in hot: d = q.map(q.vm('DISTANCE', q.pos, c), r, r * .25, 0., k); hotm = d if hotm is None else q.m('MAXIMUM', hotm, d)
    if grain:
        k, sz, hh = grain[:3]
        if k == 'vdi': g = q.noise(sz, 2, .6, seed=5); g = q.map(g, .3, .7)
        elif k == 'brush': ax = grain[3] if len(grain) > 3 else (1, 0, 0); g = q.noise(sz, 4, .7, stretch=tuple(.02 if a else 1. for a in ax), seed=5)
        elif k == 'leather':
            w = q.n('ShaderNodeTexVoronoi', feature='DISTANCE_TO_EDGE'); jit = q.n('ShaderNodeTexNoise'); q.set(jit.inputs['Vector'], q.pos); q.set(jit.inputs['Scale'], .9 / sz); pp = q.vm('ADD', q.pos, q.vm('SCALE', q.vm('SUBTRACT', jit.outputs[1], (.5, .5, .5)), k=sz * .9)); q.set(w.inputs['Vector'], pp); q.set(w.inputs['Scale'], 1 / sz); g = q.map(w.outputs[0], .0, .42); g = q.m('ADD', q.m('MULTIPLY', g, .85), q.m('MULTIPLY', q.noise(sz * .3, 3, seed=6), .15)); base = q.mix(q.map(g, .5, .05), base, q.vm('SCALE', base, k=.35)); R = q.m('ADD', R, q.map(g, .75, .1, 0., .3))
        elif k == 'peel': g = q.noise(sz, 1, .5, seed=5)
        if hotm is not None: g = q.m('MULTIPLY', g, q.m('SUBTRACT', 1., q.m('MULTIPLY', hotm, .8, clamp=True)))
        H.append(q.m('MULTIPLY', g, hh))
        if k == 'vdi': R = q.m('ADD', R, q.map(g, .8, .2, -.04, .05)); base = q.vm('SCALE', base, k=q.map(g, 0., 1., .93, 1.04))
        if k == 'brush': R = q.m('ADD', R, q.map(g, .3, .7, -.07, .07)); base = q.vm('SCALE', base, k=q.map(g, .25, .75, .9, 1.06))
    if height: H.append(height(q))
    # ---- wear of the finish itself: hard edges (rays inside the solid) and handled places
    if wear:
        w = dict(col='#b9b6ae', rough=.35, metal=1., r=.7, amt=.5, soft=.25, chip=.6); w.update(wear); e = q.map(q.ao(w['r'], True, True), .93, .52); br = q.m('ADD', q.m('MULTIPLY', q.noise(1.6, 5, .65, seed=8), .6), q.m('MULTIPLY', big, .4)); e = q.m('MULTIPLY', e, q.m('ADD', .55, q.m('MULTIPLY', br, .9))) if w['chip'] else e
        if hotm is not None: e = q.m('ADD', e, q.m('MULTIPLY', hotm, q.m('ADD', .35, q.m('MULTIPLY', e, .9))))
        wm = q.map(q.m('ADD', e, q.m('MULTIPLY', q.m('SUBTRACT', br, .5), w['chip'])), 1 - w['amt'], 1 - w['amt'] + w['soft'])
        if scratch: wm = q.m('MAXIMUM', wm, q.m('MULTIPLY', q.map(G[0], .5, .85), q.map(e, .15, .6)))
    # ---- prints and engravings
    for d in decals:
        c = Vector(d['c']); r = q.vm('SUBTRACT', q.pos, tuple(c)); gn = q.n('ShaderNodeNewGeometry'); cv = q.n('ShaderNodeCombineXYZ')
        if d['face'] == 'cyl':
            vv, z0 = d['axis'], d['zero']; s0 = vv.cross(z0); X, Y = q.vm('DOT_PRODUCT', r, tuple(z0)), q.vm('DOT_PRODUCT', r, tuple(s0)); U = q.m('ADD', q.m('DIVIDE', q.m('MULTIPLY', q.m('ARCTAN2', Y, X), d['r']), d['size'][0]), .5); W = q.m('SUBTRACT', q.m('SQRT', q.m('ADD', q.m('MULTIPLY', X, X), q.m('MULTIPLY', Y, Y))), d['r']); fc = q.m('LESS_THAN', q.m('ABSOLUTE', q.vm('DOT_PRODUCT', gn.outputs['True Normal'], tuple(vv))), .5)
        else: u, vv, ww = [Vector(a) for a in FACE[d['face']]]; U = q.m('ADD', q.m('DIVIDE', q.vm('DOT_PRODUCT', r, tuple(u)), d['size'][0]), .5); W = q.vm('DOT_PRODUCT', r, tuple(ww)); fc = q.m('GREATER_THAN', q.vm('DOT_PRODUCT', gn.outputs['True Normal'], tuple(ww)), d['facing'])
        V = q.m('ADD', q.m('DIVIDE', q.vm('DOT_PRODUCT', r, tuple(vv)), d['size'][1]), .5); q.set(cv.inputs[0], U); q.set(cv.inputs[1], V); k = q.m('MULTIPLY', q.m('LESS_THAN', q.m('ABSOLUTE', W), d['near']), fc); k = q.m('MULTIPLY', k, q.m('MULTIPLY', q.m('LESS_THAN', q.m('ABSOLUTE', q.m('SUBTRACT', U, .5)), .497), q.m('LESS_THAN', q.m('ABSOLUTE', q.m('SUBTRACT', V, .5)), .497)))
        if d['paint']:
            i = q.n('ShaderNodeTexImage', extension='CLIP', interpolation='Cubic'); i.image = img(f"{TEX}/{d['name']}_c.png"); q.set(i.inputs[0], cv.outputs[0]); a = q.m('MULTIPLY', i.outputs[1], k); worn = q.m('SUBTRACT', 1., q.m('MULTIPLY', q.map(q.m('ADD', fine, q.m('MULTIPLY', mid, .5)), .98, .8 , 0., .0), 1.)); a = q.m('MULTIPLY', a, q.map(fine, .22, .3, 1 - d['fade'] * .35, 1.)); base = q.mix(a, base, i.outputs[0]); R = q.fmix(a, R, d['rough'] if d['rough'] is not None else R); M = q.fmix(a, M, d['metal'])
        if d['h'] and os.path.exists(f"{TEX}/{d['name']}_h.png"): i = q.n('ShaderNodeTexImage', extension='CLIP', interpolation='Cubic'); i.image = img(f"{TEX}/{d['name']}_h.png", True); q.set(i.inputs[0], cv.outputs[0]); H.append(q.m('MULTIPLY', q.m('MULTIPLY', q.m('SUBTRACT', i.outputs[0], .5), 2 * HM), k)); d['cav'] = q.map(q.m('MULTIPLY', q.m('SUBTRACT', i.outputs[0], .5), k), -.02, -.12)
    if wear: base = q.mix(wm, base, (*lin(w['col']), 1)); R = q.fmix(wm, R, q.m('ADD', w['rough'], q.m('MULTIPLY', q.m('SUBTRACT', mid, .5), .2))); M = q.fmix(wm, M, w['metal'])
    # ---- handling
    if hotm is not None: R = q.m('SUBTRACT', R, q.m('MULTIPLY', hotm, .14))
    if scratch: s_ = q.m('MULTIPLY', G[0], scratch, clamp=True); base = q.mix(s_, base, (*lin(scratchcol), 1) if scratchcol else q.vm('ADD', q.vm('SCALE', base, k=1.25), (.05, .05, .05))); R = q.m('ADD', R, q.m('MULTIPLY', s_, .25 if rough < .45 else -.08)); H.append(q.m('MULTIPLY', G[0], -.012 * scratch))
    if grease: gr = q.m('MULTIPLY', q.m('ADD', q.m('MULTIPLY', G[1], .8), q.map(big, .42, .8, 0., .35)), grease); R = q.m('ADD', R, q.m('MULTIPLY', gr, .7) if rough < .36 else q.m('MULTIPLY', gr, -.8)); base = q.vm('SCALE', base, k=q.m('SUBTRACT', 1., q.m('MULTIPLY', gr, .06 if metal else .16)))
    if dirt:
        c = q.map(q.ao(dist, False, False), .78, .3); dm = q.m('MULTIPLY', q.m('MULTIPLY', c, q.map(q.m('ADD', G[2], q.m('MULTIPLY', fine, .5)), .15, .75)), dirt * 1.6, clamp=True)
        for d in decals:
            if 'cav' in d: dm = q.m('MAXIMUM', dm, q.m('MULTIPLY', d.pop('cav'), min(1, dirt * 1.3)))
        base = q.mix(dm, base, (*lin(dirtcol), 1)); R = q.fmix(dm, R, .85); M = q.fmix(q.m('MULTIPLY', dm, .9), M, 0.)
    if dust: gn = q.n('ShaderNodeNewGeometry'); z = q.n('ShaderNodeSeparateXYZ'); q.set(z.inputs[0], gn.outputs['Normal']); du = q.m('MULTIPLY', q.m('MULTIPLY', q.map(z.outputs[2], .35, .95, .12, 1.), q.map(q.m('ADD', G[2], q.m('MULTIPLY', fine, .55)), .35, 1.05)), dust); base = q.mix(du, base, (*lin(dustcol), 1)); R = q.fmix(du, R, .8); M = q.fmix(du, M, 0.)
    if low: base = q.vm('SCALE', base, k=1 - low)
    nrm = None
    if rnd: bv = q.n('ShaderNodeBevel', samples=8); bv.inputs[0].default_value = rnd; nrm = bv.outputs[0]
    if H:
        h = H[0]
        for x in H[1:]: h = q.m('ADD', h, x)
        bu = q.n('ShaderNodeBump'); bu.inputs['Strength'].default_value = 1.; bu.inputs['Distance'].default_value = 1.; q.set(bu.inputs['Height'], h); (nrm is not None) and q.set(bu.inputs['Normal'], nrm); nrm = bu.outputs[0]
    q.set(b.inputs['Base Color'], base); q.set(b.inputs['Roughness'], q.m('MAXIMUM', q.m('MINIMUM', R, .97), .06)); q.set(b.inputs['Metallic'], M); (nrm is not None) and q.set(b.inputs['Normal'], nrm); b.inputs['Specular IOR Level'].default_value = spec
    if emit: b.inputs['Emission Color'].default_value = (*lin(emit[0]), 1); b.inputs['Emission Strength'].default_value = emit[1]
    return m
def glass(name, tint=(1, 1, 1), rough=.03, alpha=.12, coat=None, ior=1.5):
    """thin window: see-through black film with a reflection. The page swaps in its own glass by this name"""
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin(tint), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Alpha'].default_value = alpha; b.inputs['Metallic'].default_value = 0; b.inputs['IOR'].default_value = ior; m['glass'] = 1; MATS[name] = m
    try: m.surface_render_method = 'BLENDED'
    except Exception: pass
    return m
def plain(name, col, rough=.5, metal=0., emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*lin(col), 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; MATS[name] = m
    if emit: b.inputs['Emission Color'].default_value = (*lin(emit[0]), 1); b.inputs['Emission Strength'].default_value = emit[1]
    return m
def picture(name, tex, rough=.4, emit=0., alpha=False):
    """flat picture material for planes with 0-1 UVs"""
    m = plain(name, '#808080', rough); t = m.node_tree; b = t.nodes['Principled BSDF']; i = t.nodes.new('ShaderNodeTexImage'); i.image = img(tex); t.links.new(i.outputs[0], b.inputs['Base Color'])
    if alpha: t.links.new(i.outputs[1], b.inputs['Alpha'])
    if emit: t.links.new(i.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = emit
    return m
# ------------------------------------------------------------------ ready parts
def quad(name, face, x, y, z, w, h, mat, node=None, rot=0, curve=0., n=1, outline=None):
    """flat picture surface with UV 0-1, upright; node = its GLB node. outline: cut to this shape (UVs stay those of the full rectangle)"""
    bm = bmesh.new(); uv = bm.loops.layers.uv.new('UVMap')
    if outline: c = bm.verts.new((0, 0, 0)); V = [bm.verts.new((p.x, p.y, 0)) for p, _ in outline]; [bm.faces.new((c, V[i], V[(i + 1) % len(V)])) for i in range(len(V))]
    else:
        V = [[bm.verts.new(((i / n - .5) * w, (j / n - .5) * h, 0)) for i in range(n + 1)] for j in range(n + 1)]; [bm.faces.new((V[j][i], V[j][i + 1], V[j + 1][i + 1], V[j + 1][i])) for i in range(n) for j in range(n)]
    for f in bm.faces:
        for l in f.loops: l[uv].uv = (l.vert.co.x / w + .5, l.vert.co.y / h + .5)
    if curve:
        for v in bm.verts: v.co.z = curve * (1 - min(1, (2 * v.co.x / w) ** 2 * .5 + (2 * v.co.y / h) ** 2 * .5))
    o = obj(name, bm, mat, node or name, at(face, x, y, z, rot), glass=True); o['quad'] = 1
    for p in o.data.polygons: p.use_smooth = True
    return o
def empty(name, loc, M=None): e = bpy.data.objects.new(name, None); bpy.context.scene.collection.objects.link(e); e.matrix_world = Matrix.Translation(loc) @ (M.to_4x4() if M else Matrix.Identity(4)); e.empty_display_size = 3; e['node'] = name; return e
def pivot(name, loc, M=None): PIV[name] = Matrix.Translation(loc) @ (M.to_4x4() if M else Matrix.Identity(4))
PIV = {}
def screw(name, face, x, y, z, d, mat, kind='phil', rot=20, h=None, node='body', sink=True):
    """a small screw, its head h above the face, in its own dished seat when sink"""
    h = d * .16 if h is None else h; r = d / 2; bm = lathe([(r * .7, -d * .5), (r, -.02), (r, h * .45, .06), (r * .8, h, .1), (0, h * 1.12)], 22); o = obj(name, bm, mat, node, at(face, x, y, z, rot), dens=1.2); W = at(face, x, y, z, rot)
    if kind == 'slot': cut(o, xf(box(d * 1.2, d * .15, d * .3), W @ Matrix.Translation((0, 0, h))))
    else:
        for a in (0, 90): cut(o, xf(loft([[(-d * .3, -d * .07, 0), (d * .3, -d * .07, 0), (d * .3, d * .07, 0), (-d * .3, d * .07, 0)][::1], [(-d * .33, -d * .08, d * .3), (d * .33, -d * .08, d * .3), (d * .33, d * .08, d * .3), (-d * .33, d * .08, d * .3)]]), W @ Matrix.Translation((0, 0, h - d * .22)) @ Matrix.Rotation(rad(a), 4, 'Z')))
    return o
def save(id_, meta):
    bad = {o.name: b for o in PARTS if not o.get('quad') and (b := fin(o))}; tr = {}
    for o in PARTS: tr[o['node']] = tr.get(o['node'], 0) + ntri(o)
    sc = bpy.context.scene; sc['meta'] = json.dumps(dict(meta, piv={k: [list(r) for r in m] for k, m in PIV.items()})); [o.__setitem__('part', 1) for o in PARTS]; bpy.ops.wm.save_as_mainfile(filepath=f'{BUILD}/{id_}.blend')
    lo = [min(v.co[i] for o in PARTS for v in o.data.vertices) for i in range(3)]; hi = [max(v.co[i] for o in PARTS for v in o.data.vertices) for i in range(3)]; print('BUILT', id_, len(PARTS), 'parts', sum(tr.values()), 'tris', tr, '\n  size', [round(b - a, 1) for a, b in zip(lo, hi)], 'from', [round(v, 1) for v in lo], '\n  open edges', bad, flush=True)
