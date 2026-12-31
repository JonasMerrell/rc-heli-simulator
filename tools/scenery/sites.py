"""Builds the three flying sites. Whatever is solid is added through a helper that also writes its
collision shape, so what you see and what you can hit are the same thing.
Blender axes here: x right, y away from the pilot, z up. The page uses x right, y up, -z away."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from common import *
from trees import TREES
MATS = json.load(open(os.path.join(os.path.dirname(__file__), 'materials.json')))
SUN = json.load(open(f'{OUT}/raw/sun.json'))
site = sys.argv[sys.argv.index('--') + 1]; QUICK = 'quick' in sys.argv
rnd = np.random.default_rng({'field': 11, 'garden': 12, 'hangar': 13}[site])
reset()
quads, solids, plants, props, cards = [], [], [], [], []

# ---- Geometry with collision -----------------------------------------------------------------
def r5(x): return round(float(x), 4)
def solid_box(c, half, yaw=0., pitch=0.):  # half: across, up, along
    solids.append([0, r5(c[0]), r5(c[2]), r5(-c[1]), r5(half[0]), r5(half[1]), r5(half[2]), r5(yaw), r5(pitch)])
def solid_rod(c, r, half, yaw=0., pitch=0.):  # along local up
    solids.append([1, r5(c[0]), r5(c[2]), r5(-c[1]), r5(r), r5(half), r5(r), r5(yaw), r5(pitch)])
def turn(yaw, pitch):
    return Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(pitch, 3, 'X')
def quad(p, mat, tri=False, flip=False, off=None, spin=False):
    """Four corners, counter-clockwise from outside. Texture runs in metres along the first edge."""
    p = [Vector(x) for x in p]; u = (p[1] - p[0]); w = u.length; u.normalize(); n = u.cross(p[-1] - p[0]).normalized(); v = n.cross(u)
    m = MATS[mat].get('m', 1); off = off if off is not None else (0, 0)
    loc = [((q - p[0]).dot(u), (q - p[0]).dot(v)) for q in p]
    # Walls line up with each other by using world height and distance.
    o = (p[0].dot(u), p[0].dot(v)); uv = [((a + o[0] + off[0]) / m, (b + o[1] + off[1]) / m) for a, b in loc]
    if spin: uv = [(b, a) for a, b in uv]
    quads.append({'p': p, 'uv': uv, 'loc': loc, 'mat': mat, 'n': n})
def box(c, half, mat, yaw=0., pitch=0., solid=True, skip='', top=None, off=None, spin=False):
    """half: x, along (y), up (z) before turning. skip: faces nobody can see, out of 'x X y Y z Z'."""
    R = turn(yaw, pitch); a, b, h = half; c = Vector(c)
    P = lambda x, y, z: c + R @ Vector((x * a, y * b, z * h))
    F = {'z': [(-1, 1, -1), (1, 1, -1), (1, -1, -1), (-1, -1, -1)], 'Z': [(-1, -1, 1), (1, -1, 1), (1, 1, 1), (-1, 1, 1)], 'y': [(-1, -1, -1), (1, -1, -1), (1, -1, 1), (-1, -1, 1)],
         'Y': [(1, 1, -1), (-1, 1, -1), (-1, 1, 1), (1, 1, 1)], 'x': [(-1, 1, -1), (-1, -1, -1), (-1, -1, 1), (-1, 1, 1)], 'X': [(1, -1, -1), (1, 1, -1), (1, 1, 1), (1, -1, 1)]}
    for k, f in F.items():
        if k not in skip: quad([P(*q) for q in f], top if k == 'Z' and top else mat, off=off, spin=spin)
    if solid: solid_box(c, (a, h, b), yaw, pitch)
def beam(p0, p1, w, h, mat, solid=True, **k):
    p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; yaw = math.atan2(-d.x, d.y); pitch = math.atan2(d.z, math.hypot(d.x, d.y))
    box((p0 + p1) / 2, (w / 2, d.length / 2, h / 2), mat, yaw, pitch, solid, **k)
def gable(cx, cy, hx, hy, base, eave, ridge, wall, roof, over=.4, along='x', solid=True, trim='white', floor=False):
    """A house-shaped building with its ridge along x or y."""
    def T(x, y, z): return (cx + x, cy + y, z) if along == 'x' else (cx - y, cy + x, z)
    a, b = (hx, hy) if along == 'x' else (hy, hx)
    quad([T(-a, -b, base), T(a, -b, base), T(a, -b, eave), T(-a, -b, eave)], wall); quad([T(a, b, base), T(-a, b, base), T(-a, b, eave), T(a, b, eave)], wall)
    quad([T(a, -b, base), T(a, b, base), T(a, b, eave), T(a, -b, eave)], wall); quad([T(-a, b, base), T(-a, -b, base), T(-a, -b, eave), T(-a, b, eave)], wall)
    quad([T(a, -b, eave), T(a, b, eave), T(a, 0, ridge)], wall); quad([T(-a, b, eave), T(-a, -b, eave), T(-a, 0, ridge)], wall)
    if solid:
        solid_box((cx, cy, (base + eave) / 2), (hx, (eave - base) / 2, hy)); n = 10
        for i in range(n):  # the space under the roof, in steps that stay inside it
            z = eave + (ridge - eave) * (i + .5) / n; k = 1 - (i + .5) / n; solid_box((cx, cy, z), (hx, (ridge - eave) / 2 / n, hy * k) if along == 'x' else (hx * k, (ridge - eave) / 2 / n, hy))
    sl = (ridge - eave) / b; q = b + over; t = .09
    for s in (-1, 1):
        lo, hi = Vector(T(0, s * q, eave - sl * over)), Vector(T(0, 0, ridge)); beam(lo + Vector((0, 0, t / 2)), hi + Vector((0, 0, t / 2)), 2 * (a + over), t, trim, solid, top=roof)
def window(x, y, z, w, h, side, frame='white', glass='glass', t=.05):
    """side: which way it faces, one of x X y Y."""
    n = {'x': (-1, 0), 'X': (1, 0), 'y': (0, -1), 'Y': (0, 1)}[side]; u = (-n[1], n[0])
    def Q(a, b, d): return (x + u[0] * a + n[0] * d, y + u[1] * a + n[1] * d, z + b)
    quad([Q(-w / 2, -h / 2, .012), Q(w / 2, -h / 2, .012), Q(w / 2, h / 2, .012), Q(-w / 2, h / 2, .012)], glass)
    for a in ([-w / 2, 0, w / 2] if w > .9 else [-w / 2, w / 2]): beam(Q(a, -h / 2 - t / 2, .02), Q(a, h / 2 + t / 2, .02), t, t, frame, False)
    for b in (-h / 2, h / 2): beam(Q(-w / 2, b, .02), Q(w / 2, b, .02), t, t, frame, False)

# ---- Scans as props, with boxes fitted to their real shape ----------------------------------
def fit(tris, cell):
    """Fills the shape with small cells and merges them into as few boxes as it can."""
    lo = tris.reshape(-1, 3).min(0); e = tris[:, 1] - tris[:, 0], tris[:, 2] - tris[:, 0]; ar = np.linalg.norm(np.cross(*e), axis=1) / 2
    n = np.clip((ar / (cell * cell) * 14).astype(int) + 3, 3, 6000); i = np.repeat(np.arange(len(tris)), n); g = np.random.default_rng(1); a, b = g.random((2, len(i))); f = a + b > 1; a[f], b[f] = 1 - a[f], 1 - b[f]
    p = tris[i, 0] + e[0][i] * a[:, None] + e[1][i] * b[:, None]; k = np.floor((p - lo) / cell).astype(int); grid = np.zeros(k.max(0) + 1, bool); grid[tuple(k.T)] = True
    from itertools import product
    # Close up the inside of closed things.
    solid = np.logical_and.reduce([np.maximum.accumulate(grid, ax) & np.flip(np.maximum.accumulate(np.flip(grid, ax), ax), ax) for ax in range(3)]); out = []
    left = solid.copy()
    while left.any():
        s = np.argwhere(left)[0]; e2 = s + 1; grow = True
        while grow:
            grow = False
            for ax in np.argsort(-np.array(left.shape)):
                if e2[ax] < left.shape[ax]:
                    sl = [slice(s[q], e2[q]) for q in range(3)]; sl[ax] = slice(e2[ax], e2[ax] + 1)
                    if left[tuple(sl)].all(): e2[ax] += 1; grow = True
        left[tuple(slice(s[q], e2[q]) for q in range(3))] = False
        b0, b1 = lo + s * cell, lo + e2 * cell; q = np.all((p >= b0) & (p <= b1), axis=1)
        if q.any(): b0, b1 = np.maximum(b0, p[q].min(0) - .004), np.minimum(b1, p[q].max(0) + .004)
        out.append(((b0 + b1) / 2, (b1 - b0) / 2))
    return out
cache = {}
def prop(name, x, y, yaw=0., z=0., scale=1., cell=.1, solid=True, part=None, split=False):
    if name not in cache:
        ms = load_model(name); got = []
        for o in ms:
            if part and part not in o.name: bpy.data.objects.remove(o); continue
            v, t, mi, uv = arrays(o.data); nr = np.empty(len(t) * 9, np.float32); ln = np.empty(len(o.data.loops) * 3, np.float32); o.data.corner_normals.foreach_get('vector', ln)
            l = np.empty(len(t) * 3, np.int32); o.data.loop_triangles.foreach_get('loops', l); got.append((v[t], ln.reshape(-1, 3)[l].reshape(-1, 3, 3), uv, np.array([o.material_slots[i].material.name for i in mi]))); bpy.data.objects.remove(o)
        p, n, u, m = [np.concatenate(q) for q in zip(*got)]; q = p.reshape(-1, 3); mid = (q.min(0) + q.max(0)) / 2; mid[2] = q[:, 2].min(); cache[name] = (p - mid, n, u, m)
    p, n, u, m = cache[name]; R = np.array(turn(yaw, 0)); w = p * scale @ R.T + [x, y, z]
    props.append((name, w.astype(np.float32), (n @ R.T).astype(np.float32), u, m))
    if solid:
        for c, h in fit(p * scale, cell): solid_box(Vector(R @ c) + Vector((x, y, z)), (h[0], h[2], h[1]), yaw)
    return p.reshape(-1, 3)[:, 2].max() * scale

shapes = {n: json.load(open(f'{OUT}/raw/{n}.json')) for n in TREES}
def plant(kind, x, y, rot=0., s=1., solid=True):
    plants.append([kind, r5(x), r5(-y), r5(rot), r5(s)])
    if not solid: return
    c, q = math.cos(rot), math.sin(rot)
    for h in shapes[kind]['shapes']:
        px, py = h[1] * s, h[2] * s; wx, wy = x + px * c - py * q, y + px * q + py * c
        if h[0] == 'leaf': solids.append([2, r5(wx), r5(h[3] * s), r5(-wy), r5(h[4] * s), 0, 0, 0, 0])
        else: solid_rod((wx, wy, (h[3] + h[4]) / 2 * s), h[5] * s, (h[4] - h[3]) / 2 * s)

# ---- The scan itself, for path-traced views and shade ----------------------------------------
scans = {}
def scan(kind):
    if kind not in scans:
        name, part, *_, scale = TREES[kind]; o = next(x for x in load_model(name) if part in x.name)
        for e in bpy.data.objects:
            if e != o and e.name.startswith(name): bpy.data.objects.remove(e)
        me = o.data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); b = v[v[:, 2] < v[:, 2].min() + .25]
        me.transform(Matrix.Scale(scale, 4) @ Matrix.Translation((-b[:, 0].mean(), -b[:, 1].mean(), 0)))
        for sl in o.material_slots:
            bs = leaf_mask(sl.material, name); nt = sl.material.node_tree; bs.inputs['Roughness'].default_value = .6
            if 'leaves' in sl.material.name or name.startswith('searsia'):
                tr = nt.nodes.new('ShaderNodeBsdfTranslucent'); ms = nt.nodes.new('ShaderNodeMixShader'); ms.inputs[0].default_value = .45; al = nt.nodes.new('ShaderNodeMixShader'); tp = nt.nodes.new('ShaderNodeBsdfTransparent'); src = bs.inputs['Base Color'].links[0].from_socket
                out = next(q for q in nt.nodes if q.type == 'OUTPUT_MATERIAL'); nt.links.new(src, tr.inputs[0]); a = bs.inputs['Alpha'].links[0].from_socket if bs.inputs['Alpha'].links else None
                for l in list(bs.inputs['Alpha'].links): nt.links.remove(l)
                bs.inputs['Alpha'].default_value = 1; nt.links.new(bs.outputs[0], ms.inputs[1]); nt.links.new(tr.outputs[0], ms.inputs[2]); nt.links.new(tp.outputs[0], al.inputs[1]); nt.links.new(ms.outputs[0], al.inputs[2])
                if a: nt.links.new(a, al.inputs[0])
                else: al.inputs[0].default_value = 1
                nt.links.new(al.outputs[0], out.inputs[0])
        bpy.context.collection.objects.unlink(o); scans[kind] = me
    return scans[kind]
def stand(kind, x, y, rot, s):
    o = bpy.data.objects.new(kind, scan(kind)); o.location = (x, y, 0); o.rotation_euler.z = rot; o.scale = (s, s, s); bpy.context.collection.objects.link(o); return o

def material(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; d = MATS[name]; nt = m.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = d.get('rough', .8); b.inputs['Specular IOR Level'].default_value = .3
    if 'tex' in d:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f"{SRC}/t/{d['tex']}_diff.jpg", check_existing=True); s = t.outputs[0]
        if d.get('grey'): g = nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(s, g.inputs[0]); s = g.outputs[0]
        x = nt.nodes.new('ShaderNodeVectorMath'); x.operation = 'MULTIPLY'; nt.links.new(s, x.inputs[0]); k = (4.5 if d.get('grey') else 1); x.inputs[1].default_value = [q * k for q in d.get('tint', [1, 1, 1])]; nt.links.new(x.outputs[0], b.inputs['Base Color'])
        n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(f"{SRC}/t/{d['tex']}_nor.jpg", check_existing=True); n.image.colorspace_settings.name = 'Non-Color'; nm = nt.nodes.new('ShaderNodeNormalMap'); nm.uv_map = 'uv'; nt.links.new(n.outputs[0], nm.inputs[1]); nt.links.new(nm.outputs[0], b.inputs['Normal'])
    elif 'lawn' in d:
        t = nt.nodes.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f'{OUT}/raw/lawn.exr', check_existing=True); nt.links.new(t.outputs[0], b.inputs['Base Color']); b.inputs['Specular IOR Level'].default_value = 0
    else: b.inputs['Base Color'].default_value = (*d['color'], 1)
    if 'emit' in d: b.inputs['Emission Color'].default_value = (*d['emit'], 1); b.inputs['Emission Strength'].default_value = 1
    return m
def surfaces(qs, name):
    names = sorted({q['mat'] for q in qs}); V, T, U, M = [], [], [], []
    for q in qs:
        b = len(V); V += q['p']; f = [(0, 1, 2)] + ([(0, 2, 3)] if len(q['p']) == 4 else [])
        for t in f: T.append([b + i for i in t]); U += [q['uv'][i] for i in t]; M.append(names.index(q['mat']))
    return mesh_from(name, V, T, U, [material(n) for n in names], M)

# ---- The sites -------------------------------------------------------------------------------
far = []; limit = 130; view = (-1.3, 16.2, 16384); lawn_holes = []; pane = 130; lm_size = 1024
if site in ('field', 'hangar'):
    for i in range(620):
        a = rnd.uniform(0, 2 * np.pi); r = 128 * rnd.uniform(1, 6.2) ** .5
        # Two openings let you see out to the hills.
        if min(abs((a - q + np.pi) % (2 * np.pi) - np.pi) for q in (.35, 2.2, 4.4)) < .16 and r < 260: continue
        far.append((rnd.choice(['broad', 'broad', 'light', 'old'], p=[.4, .25, .22, .13]), r * math.sin(a), r * math.cos(a), rnd.uniform(0, 6.3), rnd.uniform(.75, 1.25)))
    for i in range(420): a = rnd.uniform(0, 2 * np.pi); r = 122 * rnd.uniform(1, 3.4) ** .5; far.append((rnd.choice(['bush_a', 'bush_b']), r * math.sin(a), r * math.cos(a), rnd.uniform(0, 6.3), rnd.uniform(1.4, 3.2)))
if site == 'field':
    n = 58
    for i in range(n):
        a = (i + rnd.uniform(-.3, .3)) / n * 2 * np.pi; k = 1 + rnd.uniform(-.06, .2)
        if min(abs((a - q + np.pi) % (2 * np.pi) - np.pi) for q in (.35, 2.2, 4.4)) < .13: continue
        kind = rnd.choice(['broad', 'light', 'old'], p=[.5, .33, .17]); plant(kind, 76 * k * math.sin(a), 24 + 68 * k * math.cos(a), rnd.uniform(0, 6.3), rnd.uniform(.72, 1.12) * (1.25 if kind == 'old' else 1))
    for i in range(90):
        a = rnd.uniform(0, 2 * np.pi); k = rnd.uniform(.97, 1.12); plant(rnd.choice(['bush_a', 'bush_b']), 74 * k * math.sin(a), 24 + 66 * k * math.cos(a), rnd.uniform(0, 6.3), rnd.uniform(.9, 1.9))
    # Post and rail fence along the far side.
    for i in range(-20, 21):
        x = i * 2.6; box((x, 70, .6), (.06, .06, .62), 'greywood', off=(i * .37, 0), skip='z', spin=True, solid=False)
        if i < 20:
            for z in (.45, .82, 1.13): beam((x, 69.92, z), (x + 2.6, 69.92, z + rnd.uniform(-.015, .015)), .035, .11, 'greywood', False, off=(rnd.uniform(0, 2), rnd.uniform(0, 2)), spin=True)
    solid_box((0, 69.95, .6), (52.1, .62, .09))
    # The club shelter and tables, beside and behind the pilot.
    for x in (7.2, 12.8):
        for y in (-6.4, -2.6): box((x, y, 1.15), (.06, .06, 1.15), 'greywood', skip='zZ', spin=True)
    for y in (-6.4, -2.6): beam((6.8, y, 2.33), (13.2, y, 2.33), .08, .16, 'greywood', off=(y, 0), spin=True)
    for s in (-1, 1): beam((10, -4.5 + s * 2.5, 2.3), (10, -4.5, 3.1), 6.8, .05, 'greywood', top='sheet')
    quad([(6.6, -7.1, .02), (13.4, -7.1, .02), (13.4, -1.9, .02), (6.6, -1.9, .02)], 'pavers'); lawn_holes.append([6.6, 1.9, 13.4, 7.1])
    prop('wooden_picnic_table', 10, -4.5, .1, .02); prop('wooden_picnic_table', -9.5, -4.5, 1.3); prop('painted_wooden_bench', 5.2, -3.6, 0)
    solid_rod((-25, 3, 2.5), .035, 2.5)
if site == 'garden':
    view = (-3, 42, 8192); limit = 26; pane = 24; lm_size = 2048
    W, B, F = 11, -9, 14
    def fence(p0, p1, inward):
        p0, p1 = Vector(p0), Vector(p1); d = p1 - p0; n = int(d.length / .137); u = d.normalized(); yaw = math.atan2(u.y, u.x); inw = Vector(inward)
        for i in range(n):
            c = p0 + u * (i + .5) * .137; h = 1.8 + rnd.uniform(-.012, .012); box(c + inw * (.012 if i % 2 else -.012) + Vector((0, 0, h / 2 + .02)), (.07, .009, h / 2), 'wood', yaw + rnd.uniform(-.01, .01), solid=False, skip='z', off=(rnd.uniform(0, 5), rnd.uniform(0, 5)), spin=False)
        for z in (.35, 1.45): beam(p0 - inw * .045 + Vector((0, 0, z)), p1 - inw * .045 + Vector((0, 0, z)), .045, .08, 'greywood', False, spin=True)
        for i in range(int(d.length / 2.4) + 1): box(p0 + u * min(i * 2.4 + .06, d.length - .06) - inw * .1 + Vector((0, 0, .97)), (.05, .05, .97), 'greywood', yaw, solid=False, skip='z', spin=True)
        solid_box((p0 + p1) / 2 + Vector((0, 0, .92)), (d.length / 2, .92, .06), yaw)
    fence((-W, B, 0), (-W, F, 0), (1, 0, 0)); fence((-W, F, 0), (W, F, 0), (0, -1, 0)); fence((W, F, 0), (W, B, 0), (-1, 0, 0))
    gable(0, -7.6, 8.2, 4.2, 0, 2.75, 5.2, 'plaster', 'tiles', .55)
    y = -3.4; window(-5.2, y, 1.5, 1.7, 1.2, 'Y'); window(4.9, y, 1.5, 2.2, 1.2, 'Y'); window(0, y, 1.08, 2.6, 2.1, 'Y')
    beam((-8.6, -2.86, 2.36), (8.6, -2.86, 2.36), .11, .11, 'white', True); beam((8.05, -3.33, 0), (8.05, -3.33, 2.4), .07, .07, 'white', False)
    quad([(-8.2, -3.4, .015), (8.2, -3.4, .015), (8.2, .5, .015), (-8.2, .5, .015)], 'pavers'); lawn_holes.append([-8.2, -.5, 8.2, 3.4])
    for x in (-8.23, 8.23): box((x, -1.45, .03), (.03, 1.98, .035), 'floor', solid=False)
    box((0, .53, .03), (8.26, .03, .035), 'floor', solid=False)
    gable(7.9, 11.6, 1.6, 1.3, 0, 2.0, 2.75, 'greywood', 'slate', .18, along='y', trim='greywood')
    window(6.3, 11.9, 1.35, .7, .55, 'x'); beam((6.27, 11.15, 0), (6.27, 11.15, 1.85), .75, .03, 'wood', False)
    lawn_holes.append([6.2, -13, 9.6, -10.2])
    # Beds along the fences.
    quad([(-W, 1.5, .012), (-9.5, 1.5, .012), (-9.5, F, .012), (-W, F, .012)], 'soil'); quad([(-9.5, 12.9, .012), (5.6, 12.9, .012), (5.6, F, .012), (-9.5, F, .012)], 'soil'); lawn_holes += [[-W, -F, -9.5, -1.5], [-9.5, -F, 5.6, -12.9]]
    beam((-9.48, 1.5, .05), (-9.48, 12.9, .05), .04, .12, 'greywood', False, spin=True); beam((-9.48, 12.88, .05), (5.6, 12.88, .05), .04, .12, 'greywood', False, spin=True)
    for i in range(11): plant(['bush_a', 'bush_b'][i % 2], -10.2 + rnd.uniform(-.1, .1), 2.2 + i * .98, rnd.uniform(0, 6.3), rnd.uniform(.95, 1.15) * (.8 if i % 2 == 0 else 1.1))
    for i in range(8): plant(rnd.choice(['bush_a', 'bush_b']), -8.2 + i * 1.75 + rnd.uniform(-.2, .2), 13.45, rnd.uniform(0, 6.3), rnd.uniform(.6, .95))
    plant('light', -6.9, 10.6, .7, .78); plant('old', 9.0, 4.2, 2.2, .82)
    prop('outdoor_table_chair_set_01', -5.3, -1.5, .3, .02, cell=.08); prop('painted_wooden_bench', 3.0, 12.2, 0, cell=.08)
    for x, y in ((-1.75, -3.0), (1.75, -3.0), (7.6, -.1), (-7.7, -.1)): prop('planter_pot_clay', x, y, x, .02, 1.7, cell=.1)
    prop('WoodenTable_03', 5.4, -2.7, 0, .02); prop('Barrel_02', 6.0, 13.2, 1)
    for k in [('broad', -22, 27, 0, .8), ('broad', 24, 31, 2, .9), ('light', 15, 24, 1, 1.1), ('light', -19, 14, 3, 1.), ('old', 19, 8, 4, 1.4), ('broad', 5, 46, 5, 1.), ('light', -4, 27, 1, 1.05), ('broad', -34, 6, 1, .9), ('light', 21, -12, 1, 1.2), ('broad', -24, -18, 2, .8), ('broad', 10, -34, 3, 1.), ('broad', -50, 40, 1, 1.1), ('broad', 45, 45, 0, 1.1), ('broad', 30, 60, 3, 1.1), ('broad', -20, 62, 4, 1.1)]: far.append(k)
if site == 'hangar':
    lm_size = 2048; X0, X1, Y0, Y1, E, R = -11, 13, -7, 19, 5.6, 7.7; mx = (X0 + X1) / 2; D0, D1, DH = 1.0, 13.0, 4.7
    quad([(X0, Y0, 0), (X1, Y0, 0), (X1, Y1, 0), (X0, Y1, 0)], 'floor'); quad([(X0 - 26, Y0 - 5, .004), (X0, Y0 - 5, .004), (X0, Y1 + 5, .004), (X0 - 26, Y1 + 5, .004)], 'asphalt'); lawn_holes.append([X0 - 26, -(Y1 + 5), X1, -(Y0 - 5)])
    def wall(p0, p1, z0, z1, out):  # brick inside, sheet outside
        p0, p1 = Vector((*p0, 0)), Vector((*p1, 0)); u = (p1 - p0); o = Vector((*out, 0)) * .25; Z = Vector((0, 0, 1))
        quad([p0 + Z * z0, p1 + Z * z0, p1 + Z * z1, p0 + Z * z1], 'brick'); quad([p1 + o + Z * z0, p0 + o + Z * z0, p0 + o + Z * z1, p1 + o + Z * z1], 'sheet')
        c = (p0 + p1) / 2 + o / 2; solid_box((c.x, c.y, (z0 + z1) / 2), (u.length / 2, (z1 - z0) / 2, .125), math.atan2(u.y, u.x))
    wall((X0, Y1), (X1, Y1), 0, E, (0, 1)); wall((X1, Y0), (X0, Y0), 0, E, (0, -1)); wall((X1, Y1), (X1, Y0), 0, E, (1, 0))
    wall((X0, D0), (X0, D1 + 0), DH, E, (-1, 0)) if False else None
    for a, b, z0 in ((Y0, D0, 0), (D0, D1, DH), (D1, Y1, 0)): wall((X0, a), (X0, b), z0, E, (-1, 0))
    for yy in (D0, D1): box((X0 - .12, yy, DH / 2), (.16, .09, DH / 2), 'steel', skip='z')
    box((X0 - .12, (D0 + D1) / 2, DH + .06), (.16, (D1 - D0) / 2 + .1, .1), 'steel')
    beam((X0 - .42, D1 + 3.1, DH / 2), (X0 - .42, D1 + .1, DH / 2), .06, DH, 'sheet')
    for yy, s in ((Y1, 1), (Y0, -1)):
        q = [(X0, yy, E), (X1, yy, E), (mx, yy, R)]; quad(q if s > 0 else [q[1], q[0], q[2]], 'brick'); o = [(a, b + s * .25, c) for a, b, c in q]; quad([o[1], o[0], o[2]] if s > 0 else o, 'sheet')
        for i in range(12): zz = E + (R - E) * (i + .5) / 12; hw = (X1 - X0) / 2 * (1 - (i + .5) / 12); solid_box((mx, yy + s * .125, zz), (hw, (R - E) / 24, .125))
    # Roof in strips so two rows are translucent.
    for s in (-1, 1):
        ex = mx + s * (X1 - X0) / 2; up = lambda f: (ex + (mx - ex) * f, E + (R - E) * f)
        beam((ex, (Y0 + Y1) / 2, E + .06), (mx, (Y0 + Y1) / 2, R + .06), Y1 - Y0 + .8, .07, 'sheet', True, skip='z')
        for f0, f1, m in ((0, .42, 'sheet'), (.42, .62, 'skylight'), (.62, 1, 'sheet')):
            (xa, za), (xb, zb) = up(f0), up(f1)
            n = 9 if m == 'skylight' else 1
            for i in range(n):
                y0, y1 = Y0 + (Y1 - Y0) * i / n, Y0 + (Y1 - Y0) * (i + 1) / n; ps = [(xa, y0, za), (xb, y0, zb), (xb, y1, zb), (xa, y1, za)]
                mm = m if m != 'skylight' or i % 3 != 2 else 'sheet'; quad(ps if s > 0 else ps[::-1], mm)
        for f in (.05, .24, .42, .62, .82, .97): x, z = up(f); beam((x, Y0, z - .06), (x, Y1, z - .06), .07, .11, 'steel', False)
    for y in np.arange(Y0 + 1, Y1, 4.8):
        beam((X0 + .1, y, E - .12), (X1 - .1, y, E - .12), .1, .14, 'steel'); n = 8
        for s in (-1, 1): ex = mx + s * (X1 - X0) / 2; beam((ex, y, E - .02), (mx, y, R - .18), .1, .12, 'steel')
        for i in range(1, n):
            x = X0 + (X1 - X0) * i / n; h = E + (R - E) * (1 - abs(x - mx) / ((X1 - X0) / 2)) - .2; beam((x, y, E - .1), (x, y, h), .05, .05, 'steel')
            x2 = X0 + (X1 - X0) * (i + (1 if i < n / 2 else -1)) / n
            if i != n / 2: h2 = E + (R - E) * (1 - abs(x2 - mx) / ((X1 - X0) / 2)) - .2; beam((x, y, E - .1), (x2, y, h2), .045, .045, 'steel')
        for x, s in ((X0, 1), (X1, -1)):
            if s > 0 and D0 - .3 < y < D1 + .3: continue
            box((x + s * .13, y, E / 2 - .1), (.13, .016, E / 2 - .1), 'steel', skip='zZ', solid=False); [box((x + s * d, y, E / 2 - .1), (.014, .1, E / 2 - .1), 'steel', skip='zZ', solid=False) for d in (.015, .26)]; solid_box((x + s * .13, y, E / 2 - .1), (.145, E / 2 - .1, .1))
    for x in (-7, -2, 4, 9): window(x, Y1, 3.9, 2.0, 1.3, 'y', 'steel', 'skylight', .06)
    for y in (-3.6, 1.2, 6.0, 10.8, 15.6): window(X1, y, 3.9, 2.2, 1.3, 'x', 'steel', 'skylight', .06)
    # Yellow lane lines on the floor.
    for x in (-6.5, 7.5): quad([(x - .05, Y0 + 1, .004), (x + .05, Y0 + 1, .004), (x + .05, 13, .004), (x - .05, 13, .004)], 'yellow')
    quad([(-6.5, 12.9, .004), (7.5, 12.9, .004), (7.5, 13, .004), (-6.5, 13, .004)], 'yellow')
    PI = math.pi
    prop('metal_tool_chest', 4.6, 18.45, 0, cell=.12); prop('drawer_cabinet', 6.3, 18.5, 0, cell=.15); [prop('worn_metal_rack', x, 18.45, 0, cell=.12, scale=1.1) for x in (-8.6, -7.5, -6.4)]
    for x in (-1, 1.45): prop('WoodenTable_03', x, 18.4, 0, scale=1.45, cell=.12)
    prop('wooden_crate_02', -3.6, 17.9, .2, cell=.12); prop('wooden_crate_02', -3.5, 18.0, .05, .5, cell=.12); prop('old_military_crate', -4.0, 16.6, 1.4, cell=.12)
    for x, y in ((11.9, 16.6), (12.2, 15.9), (11.5, 16.0), (12.0, 17.4)): prop('Barrel_01', x, y, x * 3, cell=.15)
    prop('Barrel_02', 12.2, 11.2, 1, cell=.15); prop('industrial_storage_cart', 11.3, 8.6, PI / 2, cell=.12); prop('tool_cart', 11.7, 4.6, PI / 2 + .2, cell=.12); prop('ladder_sectioned_01', 12.6, 2.4, PI / 2, cell=.12, scale=1.4); prop('korean_fire_extinguisher_01', X0 + .4, 14.2, 0, cell=.12)
    prop('wooden_crate_02', 11.9, -1.6, 1.5, cell=.12); prop('wooden_crate_02', 11.8, -3.0, 1.62, cell=.12); prop('Barrel_02', 11.9, -5.6, 1, cell=.15)
    for x in (-5, 7):
        for y in (3.6, 13.2): prop('hanging_industrial_lamp', x, y, 0, 4.15, cell=.15)

def write_shapes(): json.dump({'solids': solids, 'plants': plants, 'holes': lawn_holes, 'limit': limit, 'pane': pane, 'view': view[:2]}, open(f'{OUT}/raw/{site}.json', 'w'))
if 'shapes' in sys.argv: write_shapes(); print('SHAPES', len(solids)); sys.exit()  # collision only, no light

# ---- Pack every quad into the light map -------------------------------------------------------
lit = quads; size = lm_size
def pack(den):
    pad = 4; rects = []
    for i, q in enumerate(lit):
        xs = [a for a, _ in q['loc']]; ys = [b for _, b in q['loc']]; w = max(2, math.ceil((max(xs) - min(xs)) * den)); h = max(2, math.ceil((max(ys) - min(ys)) * den)); rects.append((min(w, size - 8), min(h, size - 8), i, w < h))
    rects.sort(key=lambda r: -min(r[0], r[1])); x = y = 2; row = 0; out = {}
    for w, h, i, tall in rects:
        if tall: w, h = h, w
        if x + w + pad > size: x = 2; y += row + pad; row = 0
        if y + h + pad > size: return None
        out[i] = (x, y, w, h, tall); x += w + pad; row = max(row, h)
    return out
d = 60.
while (spots := pack(d)) is None: d *= .95
print('LIGHTMAP', len(lit), 'surfaces', round(d, 1), 'px/m', flush=True)
uv2 = []
for i, q in enumerate(lit):
    x, y, w, h, tall = spots[i]; xs = [a for a, _ in q['loc']]; ys = [b for _, b in q['loc']]; sx = max(max(xs) - min(xs), 1e-6); sy = max(max(ys) - min(ys), 1e-6); r = []
    for a, b in q['loc']:
        s, t = (a - min(xs)) / sx, (b - min(ys)) / sy
        if tall: s, t = t, s
        r.append(((x + .5 + s * (w - 1)) / size, (y + .5 + t * (h - 1)) / size))
    uv2.append(r)

# ---- Path-traced light ------------------------------------------------------------------------
house = surfaces(lit, 'house'); me = house.data; l2 = me.uv_layers.new(name='light'); flat = []
for r in uv2: flat += [r[0], r[1], r[2]] + ([r[0], r[2], r[3]] if len(r) == 4 else [])
l2.data.foreach_set('uv', np.array(flat, np.float32).ravel()); me.uv_layers['uv'].active_render = True
G = 700 if site != 'garden' else 90
ground = mesh_from('ground', [[-G, -G, -.01], [G, -G, -.01], [G, G, -.01], [-G, G, -.01]], [[0, 1, 2], [0, 2, 3]], np.array([[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]], np.float32) * G * 2 / 1.6, [material('lawn')])
wares = None
if props:
    P = np.concatenate([p[1] for p in props]); U = np.concatenate([p[3] for p in props]); names = sorted({n for p in props for n in p[4]}); M = np.concatenate([np.searchsorted(names, p[4]) for p in props])
    wares = mesh_from('wares', P.reshape(-1, 3), np.arange(len(P) * 3).reshape(-1, 3), U, [bpy.data.materials[n] for n in names], M)
near = [stand(p[0], p[1], -p[2], p[3], p[4]) for p in plants] if site == 'garden' else []
s = gpu(256); wd = bpy.data.worlds.new('w'); s.world = wd; wd.use_nodes = True; nt = wd.node_tree; bg = nt.nodes['Background']; e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(f'{OUT}/raw/sky.exr'); nt.links.new(e.outputs[0], bg.inputs[0]); wd.cycles.sampling_method = 'MANUAL'; wd.cycles.sample_map_resolution = 1024
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); bpy.context.collection.objects.link(sun); peak = max(SUN['sun']); sun.data.color = [x / peak for x in SUN['sun']]; sun.data.energy = peak; sun.data.angle = .012; sun.rotation_euler = Vector(SUN['dir']).to_track_quat('Z', 'Y').to_euler()
s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 10; s.cycles.diffuse_bounces = 8; s.cycles.transparent_max_bounces = 48; s.cycles.caustics_reflective = s.cycles.caustics_refractive = False; s.cycles.sample_clamp_indirect = 8
emits = [(m, m.node_tree.nodes['Principled BSDF']) for m in house.data.materials if 'emit' in MATS[m.name.split('.')[0]]]
def lights(sky, sunny):
    bg.inputs[1].default_value = 1 if sky else 0; sun.hide_render = not sunny
    for m, b in emits: b.inputs['Emission Strength'].default_value = 1 if sky else 0
def bake(ob, target, passes, n):
    for o in bpy.data.objects: o.select_set(False)
    ob.select_set(True); bpy.context.view_layer.objects.active = ob; s.cycles.samples = n
    bpy.ops.object.bake(type='DIFFUSE', pass_filter=passes, target=target, use_clear=True, margin=3, margin_type='EXTEND')
light = bpy.data.images.new('light', size, size, float_buffer=True, alpha=False)
for m in house.data.materials:
    n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = light; uvn = m.node_tree.nodes.new('ShaderNodeUVMap'); uvn.uv_map = 'light'; m.node_tree.links.new(uvn.outputs[0], n.inputs[0]); m.node_tree.nodes.active = n
me.uv_layers.active = l2
if wares: ca = wares.data.color_attributes.new('light', 'FLOAT_COLOR', 'CORNER'); wares.data.color_attributes.active_color = ca
tot = wt = 0
for sky, passes, n in ((True, {'DIRECT', 'INDIRECT'}, 64 if QUICK else 900), (False, {'INDIRECT'}, 32 if QUICK else 500)):
    lights(sky, not sky); bake(house, 'IMAGE_TEXTURES', passes, n); a = np.empty(size * size * 4, np.float32); light.pixels.foreach_get(a); tot = tot + a.reshape(size, size, 4)[..., :3]
    if wares: bake(wares, 'VERTEX_COLORS', passes, 48 if QUICK else 300); a = np.empty(len(wares.data.loops) * 4, np.float32); wares.data.color_attributes['light'].data.foreach_get('color', a); wt = wt + a.reshape(-1, 4)[:, :3]
    print('BAKED', sky, flush=True)
lawn = None
if site == 'garden':
    # Sky light reaching the lawn, darker along the fences and under the trees.
    ob = mesh_from('patch', [[-12, -4, 0], [12, -4, 0], [12, 15, 0], [-12, 15, 0]], [[0, 1, 2], [0, 2, 3]], np.array([[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]], np.float32), [material('white')]); ground.hide_render = True
    li = bpy.data.images.new('lawnlight', 512, 512, float_buffer=True, alpha=False); m = ob.data.materials[0]; n = m.node_tree.nodes.new('ShaderNodeTexImage'); n.image = li; m.node_tree.nodes.active = n; m.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.06, .09, .025, 1); lawn = 0
    for sky, passes, n in ((True, {'DIRECT', 'INDIRECT'}, 700), (False, {'INDIRECT'}, 400)):
        lights(sky, not sky); bake(ob, 'IMAGE_TEXTURES', passes, n); a = np.empty(512 * 512 * 4, np.float32); li.pixels.foreach_get(a); lawn = lawn + a.reshape(512, 512, 4)[..., :3]
    bpy.data.objects.remove(ob); ground.hide_render = False
lights(True, True)

# ---- What the page needs ---------------------------------------------------------------------
Q = lambda v: np.stack([v[..., 0], v[..., 2], -v[..., 1]], -1)
arch = {}
for i, q in enumerate(lit):
    for t in ([(0, 1, 2), (0, 2, 3)] if len(q['p']) == 4 else [(0, 1, 2)]):
        g = arch.setdefault(q['mat'], ([], [], [], [])); g[0].extend(q['p'][k] for k in t); g[1].extend([q['n']] * 3); g[2].extend(q['uv'][k] for k in t); g[3].extend(uv2[i][k] for k in t)
save = {**({'lawn': lawn} if lawn is not None else {}), 'light': tot, 'arch': np.array(list(arch))}
for i, (k, g) in enumerate(arch.items()):
    for nme, x in zip(('p', 'n', 'u', 'l'), g): x = np.array(x, np.float32); save[f'a{i}{nme}'] = Q(x) if nme in 'pn' else x
if wares:
    N = np.concatenate([p[2] for p in props]); P9 = P.reshape(-1, 3); save['props'] = np.array(names)
    for i, n in enumerate(names): k = np.repeat(M == i, 3); save[f'p{i}p'] = Q(P9[k]); save[f'p{i}n'] = Q(N.reshape(-1, 3)[k]); save[f'p{i}u'] = U.reshape(-1, 2)[k]; save[f'p{i}c'] = wt[k]
np.savez(f'{OUT}/raw/{site}.npz', **save)
write_shapes()
print('SITE', site, 'solids', len(solids), 'plants', len(plants), 'props', len(props), flush=True)

# ---- Views --------------------------------------------------------------------------------------
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(cam); s.camera = cam; cam.data.type = 'PANO'; cam.data.panorama_type = 'EQUIRECTANGULAR'; cam.data.clip_end = 5000
cam.rotation_euler = (math.pi / 2, 0, 0); cam.location = (0, 0, 1.7); s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '16'
if site != 'field' or True:
    # Surroundings as seen by the model, for reflections and sky light.
    lights(True, False); cam.location = (0, 5, 1.6); s.render.resolution_x, s.render.resolution_y = 512, 256; s.cycles.samples = 64 if QUICK else 512; s.render.film_transparent = False
    s.render.filepath = f'{OUT}/raw/{site}_env.exr'; bpy.ops.render.render(write_still=True); lights(True, True); cam.location = (0, 0, 1.7)
if site != 'hangar':
    for f in far: near.append(stand(*f)) if False else stand(*f)
    if site == 'garden':
        quads2 = quads; quads = []
        for (cx, cy, hx, hy, al, w, rf, ea, ri) in ((-23, 20, 5, 7, 'y', 'redbrick', 'slate', 2.8, 5.4), (22, 19, 5, 7.5, 'y', 'plaster', 'tiles', 2.8, 5.6), (-7, 36, 8, 5, 'x', 'plaster', 'slate', 5.2, 8.), (14, 40, 6.5, 5, 'x', 'redbrick', 'tiles', 2.8, 5.8), (-24, -6, 5, 7, 'y', 'plaster', 'tiles', 2.8, 5.4), (24, -6, 5, 7, 'y', 'redbrick', 'slate', 2.8, 5.4)):
            gable(cx, cy, hx, hy, 0, ea, ri, w, rf, .5, al, False)
            side = 'X' if cx < -15 else 'x' if cx > 18 else 'y'
            for k in (-.55, .1, .6): x, y = (cx + (hx if side == 'X' else -hx), cy + hy * k) if side in 'xX' else (cx + hx * k, cy - hy); window(x, y, 1.6, 1.4, 1.2, side)
            if ea > 4:
                for k in (-.55, .1, .6): window(cx + hx * k, cy - hy, 4.2, 1.3, 1.1, 'y')
        surfaces(quads, 'neighbours')
        for o in [house, wares, *near]: o.visible_camera = False
        ground.visible_camera = True
    else:
        # Low wooded hills on the horizon.
        n = 720; V = []; T = []
        for k, (rr, hh) in enumerate(((700, 0), (1000, 26), (1500, 60), (2100, 85))):
            for i in range(n):
                a = i / n * 2 * np.pi; h = hh * (.55 + .3 * math.sin(a * 3 + k) + .22 * math.sin(a * 7 + 2 * k) + .1 * math.sin(a * 17 + k * 3)) + (rnd.uniform(0, 7) if hh else -1); V.append([rr * math.sin(a), rr * math.cos(a), h])
        for k in range(3):
            for i in range(n): a, b, c, d2 = k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i; T += [[a, b, c], [a, c, d2]]
        hm = bpy.data.materials.new('hill'); hm.use_nodes = True; hb = hm.node_tree.nodes['Principled BSDF']; hb.inputs['Specular IOR Level'].default_value = 0; nz = hm.node_tree.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = .035; nz.inputs['Detail'].default_value = 8; cr = hm.node_tree.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .4; cr.color_ramp.elements[1].position = .62; cr.color_ramp.elements[0].color = (.016, .032, .01, 1); cr.color_ramp.elements[1].color = (.07, .095, .03, 1)
        gm = hm.node_tree.nodes.new('ShaderNodeNewGeometry'); hm.node_tree.links.new(gm.outputs['Position'], nz.inputs[0]); hm.node_tree.links.new(nz.outputs[0], cr.inputs[0]); hm.node_tree.links.new(cr.outputs[0], hb.inputs['Base Color']); mesh_from('hills', V, T, mats=[hm])
        for o in (house, wares): o.visible_camera = False
    lo, hi, w = view; w = w // 4 if QUICK else w; cam.data.latitude_min = math.radians(lo); cam.data.latitude_max = math.radians(hi); s.render.film_transparent = True; s.render.image_settings.color_mode = 'RGBA'; s.cycles.samples = 48 if QUICK else 160
    vl = bpy.context.view_layer; vl.use_pass_z = True; s.use_nodes = True; ct = s.node_tree; rl = next(n for n in ct.nodes if n.type == 'R_LAYERS'); fo = ct.nodes.new('CompositorNodeOutputFile'); fo.base_path = f'{OUT}/raw'; fo.format.file_format = 'OPEN_EXR'; fo.format.color_depth = '16'
    s.render.resolution_y = max(4, round(w * (hi - lo) / 360)); s.render.resolution_x = w // 4
    for k in range(4):
        cam.data.longitude_min = math.radians(-180 + 90 * k); cam.data.longitude_max = math.radians(-90 + 90 * k); fo.file_slots[0].path = f'{site}_z{k}_'
        for l in list(ct.links):
            if l.to_node == fo: ct.links.remove(l)
        ct.links.new(rl.outputs['Depth'], fo.inputs[0]); s.render.filepath = f'{OUT}/raw/{site}_far{k}.exr'; bpy.ops.render.render(write_still=True); print('VIEW', k, flush=True)
