"""Shared Blender helpers. SRC is the folder with the downloaded Poly Haven files, OUT the results."""
import bpy, os, sys, math, json
import numpy as np
from mathutils import Vector, Matrix

SRC = os.environ['SRC']
OUT = os.environ['OUT']

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)

def gpu(samples=64):
    s = bpy.context.scene
    s.render.engine = 'CYCLES'; s.cycles.device = 'GPU'; s.cycles.samples = samples
    p = bpy.context.preferences.addons['cycles'].preferences
    p.compute_device_type = 'OPTIX'; p.get_devices()
    for d in p.devices: d.use = d.type != 'CPU'
    s.view_settings.view_transform = 'Raw'; s.view_settings.look = 'None'
    return s

def load_model(name):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=f'{SRC}/m/{name}/{name}.gltf')
    new = [o for o in bpy.data.objects if o not in before]
    for o in new:
        if o.type == 'MESH':
            m = o.matrix_world.copy(); o.parent = None; o.data.transform(m); o.matrix_world = Matrix()
    ms = [o for o in new if o.type == 'MESH']
    for o in new:
        if o.type != 'MESH': bpy.data.objects.remove(o)
    return ms

def arrays(me):
    """Vertices, triangles, triangle material, corner uv of a mesh."""
    me.calc_loop_triangles()
    v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v)
    n = len(me.loop_triangles)
    t = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get('vertices', t)
    l = np.empty(n * 3, np.int32); me.loop_triangles.foreach_get('loops', l)
    m = np.empty(n, np.int32); me.loop_triangles.foreach_get('material_index', m)
    uv = np.zeros(len(me.loops) * 2, np.float32)
    if me.uv_layers: me.uv_layers[0].data.foreach_get('uv', uv)
    return v.reshape(-1, 3), t.reshape(-1, 3), m, uv.reshape(-1, 2)[l].reshape(-1, 3, 2)

def mesh_from(name, v, t, uv=None, mats=(), mi=None):
    me = bpy.data.meshes.new(name)
    me.vertices.add(len(v)); me.vertices.foreach_set('co', np.asarray(v, np.float32).ravel())
    me.loops.add(len(t) * 3); me.loops.foreach_set('vertex_index', np.asarray(t, np.int32).ravel())
    me.polygons.add(len(t)); me.polygons.foreach_set('loop_start', np.arange(len(t), dtype=np.int32) * 3)
    if uv is not None: me.uv_layers.new(name='uv').data.foreach_set('uv', np.asarray(uv, np.float32).ravel())
    for m in mats: me.materials.append(m)
    if mi is not None: me.polygons.foreach_set('material_index', np.asarray(mi, np.int32))
    me.update(); me.validate()
    o = bpy.data.objects.new(name, me); bpy.context.collection.objects.link(o)
    return o

def subset(v, t, uv, keep):
    t = t[keep]; used, inv = np.unique(t, return_inverse=True)
    return v[used], inv.reshape(-1, 3), uv[keep]

def islands(nv, t):
    """Connected-piece number of every triangle."""
    lab = np.arange(nv)
    while True:
        low = lab[t].min(1); new = lab.copy()
        for k in range(3): np.minimum.at(new, t[:, k], low)
        new = new[new]
        if (new == lab).all(): break
        lab = new
    return np.unique(lab[t[:, 0]], return_inverse=True)[1]

def kmeans(p, k, w=None, rounds=12, seed=1):
    r = np.random.default_rng(seed); c = p[r.choice(len(p), k, replace=False)].astype(np.float64)
    from mathutils.kdtree import KDTree
    for _ in range(rounds):
        kd = KDTree(k)
        for i, x in enumerate(c): kd.insert(x, i)
        kd.balance(); a = np.array([kd.find(x)[1] for x in p])
        n = np.bincount(a, minlength=k).astype(float); n[n == 0] = 1
        c = np.stack([np.bincount(a, p[:, i], k) for i in range(3)], 1) / n[:, None]
    return c, a

def leaf_mask(mat, scan):
    """Wires a scan material plainly: base colour straight from the photo, and the leaf cut-out."""
    nt = mat.node_tree; b = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED')
    tex = next((n for n in nt.nodes if n.type == 'TEX_IMAGE' and n.image and '_diff' in n.image.name), None)
    if tex: nt.links.new(tex.outputs[0], b.inputs['Base Color'])
    f = next((f'{SRC}/m/{scan}/{x}' for x in ('leaves_alpha.png', 'Alpha.png') if os.path.exists(f'{SRC}/m/{scan}/{x}')), None)
    if f and tex and ('leaves' in mat.name or f.endswith('Alpha.png')):
        a = nt.nodes.new('ShaderNodeTexImage'); a.image = bpy.data.images.load(f, check_existing=True); a.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(a.outputs[0], b.inputs['Alpha'])
    return b
