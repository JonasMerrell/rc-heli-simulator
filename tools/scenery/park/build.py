"""Builds the crawler park from frame.py and the files in regions/.
  blender -b -P build.py -- shapes [only=canyon,dunes]            height levels for drive.mjs, then stops
  blender -b -P build.py -- look only=canyon [shots=arch,mesa]    pictures of the region's SHOTS in OUT/park/look
  blender -b -P build.py -- [quick]                               everything, with baked light, for pack.py
OUT and SRC are the folders of build.sh. `threads=16` limits the processor cores used for pictures."""
import sys, os, time; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from mathutils.bvhtree import BVHTree
args = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else []; opt = dict(a.split('=') for a in args if '=' in a); QUICK, SHAPES, LOOK = 'quick' in args, 'shapes' in args, 'look' in args
only = opt['only'].split(',') if 'only' in opt else None; DIR = f'{OUT}/park'; os.makedirs(f'{DIR}/look', exist_ok=True); TAG = opt.get('tag', '_'.join(only) if only else 'all'); T0 = time.time()
def say(*a): print(f'[{time.time() - T0:.0f}s]', *a, flush=True)
reset(); w = C.lay(only); k = Kit(w); say('ground', w.h.min().round(2), w.h.max().round(2))
def sky_sun():
    """The sky without its sun, for the light that is baked, and the direction of the sun."""
    i = bpy.data.images.load(f'{SRC}/{C.SKY}.hdr'); i.colorspace_settings.name = 'Non-Color'; W_, H_ = i.size; a = np.empty(W_ * H_ * 4, np.float32); i.pixels.foreach_get(a); a = a.reshape(H_, W_, 4); lum = a[..., :3].mean(-1); el = (np.arange(H_) + .5) / H_ * PI - PI / 2; top = lum * (el[:, None] > .06)
    m = top >= max(np.partition(top.ravel(), -60)[-60], top.max() * .25); y, x = np.nonzero(m); w_ = lum[m]; az = ((x + .5) / W_ - .5) * 2 * PI; e = el[y]; d = np.array([(-np.cos(az) * np.cos(e) * w_).sum(), (np.sin(az) * np.cos(e) * w_).sum(), (np.sin(e) * w_).sum()]); d /= np.linalg.norm(d); d[2] = max(d[2], .22); d /= np.linalg.norm(d)
    soft = float(np.percentile(lum, 98.5)) * 1.6; a[..., :3] *= np.minimum(1, soft / np.maximum(lum, 1e-6))[..., None]; a[..., :3] *= C.SKY_GAIN; i.pixels.foreach_set(a.ravel()); i.update(); np.save(f'{DIR}/sky.npy', a[::-1, :, :3].astype(np.float16)); return i, d
SKY_IMAGE = None
LIGHT = np.array([-.30, -.42, .86]); LIGHT /= np.linalg.norm(LIGHT); KEY = np.array([1., .86, .68]) * 5.2  # the main spots: warm, from behind the door side
if C.OUTDOOR and not SHAPES: SKY_IMAGE, LIGHT = sky_sun(); KEY = np.array(C.SUN, float); say('sun from', LIGHT.round(2))
FLOOR, A0, A1, B0, B1, E, RZ = -.8, C.X0 - .06, C.X1 + .06, -1.7, C.Y1 + .06, 3.3, 5.0

# ---- Covers of tunnels ----------------------------------------------------------------------------------
for c in w.covers:
    s = np.s_[c['j0']:c['j0'] + c['on'].shape[0], c['i0']:c['i0'] + c['on'].shape[1]]; q = np.s_[::2, ::2]; X, Y = w.X[s][q], w.Y[s][q]; n = fbm(X * 9, Y * 9, 7)
    k.shell(X, Y, c['on'][q], c['top'][q], c['bot'][q] + .012 * n, c['tint'][q] * (1 + .25 * n[..., None]), c['m'][q])

# ---- Regions ---------------------------------------------------------------------------------------------------
for m in w.mods:
    k.rnd = np.random.default_rng(sum(map(ord, m.NAME))); k.region = m.NAME; r0, s0 = len(k.rocks), sum(map(len, k.small.values())); t0 = sum(len(t) for b in k.bags.values() for t in b.t); m.build(k)
    say(m.NAME, 'built: big rocks', len(k.rocks) - r0, 'small', sum(map(len, k.small.values())) - s0, 'triangles of buildings', sum(len(t) for b in k.bags.values() for t in b.t) - t0)

# ---- The hall ------------------------------------------------------------------------------------------------------
SPOTS = []
if C.OUTDOOR and not SHAPES:
    # The land beyond the edge: rings that start at the edge and grow coarser. Only seen.
    s_ = np.arange(0, 1, .08); side = lambda a, b: [tuple(mix(np.array(a, float), np.array(b, float), t)) for t in np.arange(0, 1, .08 / np.hypot(b[0] - a[0], b[1] - a[1]))]; c_ = [(C.X0, C.Y0), (C.X1, C.Y0), (C.X1, C.Y1), (C.X0, C.Y1)]; P = np.array(sum((side(c_[i], c_[(i + 1) % 4]) for i in range(4)), [])); n_ = len(P)
    inner = np.clip(P, (C.X0 + 2, C.Y0 + 2), (C.X1 - 2, C.Y1 - 2)); O_ = P - inner; O_ /= np.linalg.norm(O_, axis=1)[:, None]; R_ = [0, .04, .1, .18, .3, .5, .8, 1.2, 1.8, 2.6, 3.6, 5, 7, 9.5, 13]; V_, C_, M_ = [], [], []; gi_ = lambda f: np.array([k.at(f, *p) for p in P]); he, te, me_ = np.array([k.ground(*p) for p in P]), gi_('tint'), np.stack([gi_(f) for f in ('sand', 'mud', 'grav', 'moss')], -1)
    for r in R_:
        q = P + O_ * r; f = smooth(0, 1.6, r); far = C.APRON[0] + C.APRON[1] * fbm(q[:, 0] * .45, q[:, 1] * .45, 21) * (1 + .12 * r) + .04 * fbm(q[:, 0] * 2.5, q[:, 1] * 2.5, 22); V_.append(np.c_[q, mix(he, far, f) - .002]); C_.append(te * (1 + .3 * fbm(q[:, 0] * 2, q[:, 1] * 2, 23))[:, None]); v_ = fbm(q[:, 0] * .8, q[:, 1] * .8, 24)[:, None]; M_.append(np.clip(mix(me_, np.median(me_, 0) + .35 * v_, f), 0, 1))
    T_ = [t for j in range(len(R_) - 1) for i in range(n_) for a, b, c, d in ((j * n_ + i, j * n_ + (i + 1) % n_, (j + 1) * n_ + (i + 1) % n_, (j + 1) * n_ + i),) for t in ((a, c, b), (a, d, c))]; k.roofs.append((np.concatenate(V_), np.array(T_), np.clip(np.concatenate(C_), .03, 1), np.concatenate(M_)))
elif not SHAPES:
    k.rnd = np.random.default_rng(1); sheet, box, rod = k.sheet, k.box, k.rod
    sheet([(A0, B0, FLOOR), (A1, B0, FLOOR), (A1, B1, FLOOR), (A0, B1, FLOOR)], 30, 26, 'cloth', (1.7, 1.55, 1.4), 1)
    for q in ([(A0, B1, FLOOR), (A0, B0, FLOOR), (A0, B0, E), (A0, B1, E)], [(A1, B0, FLOOR), (A1, B1, FLOOR), (A1, B1, E), (A1, B0, E)], [(A1, B1, FLOOR), (A0, B1, FLOOR), (A0, B1, E), (A1, B1, E)], [(A0, B0, FLOOR), (A1, B0, FLOOR), (A1, B0, E), (A0, B0, E)]): sheet(q[::-1], 30, 10, 'black')
    for y, s in ((B1, 1), (B0, -1)): q = [(A0, y, E), (A1, y, E), (.15, y, RZ), (-.15, y, RZ)]; sheet(q if s > 0 else [q[1], q[0], q[3], q[2]], 16, 5, 'black')
    for s in (-1, 1): ex = s * (A1 + .3); q = [(ex, B0, E - .06), (ex, B1, E - .06), (0, B1, RZ), (0, B0, RZ)]; sheet(q if s < 0 else [q[1], q[0], q[3], q[2]], 26, 14, 'iron', (.8, .78, .72), .9)
    for y in np.arange(-.6, 14, 2.35):
        for s in (-1, 1): a_, b_ = np.array((s * (A1 + .05), y, E - .1)), np.array((0, y, RZ - .1)); d = b_ - a_; box((a_ + b_) / 2, (np.linalg.norm(d) / 2, .04, .09), 'plank', 0, 0, -s * math.atan2(d[2], abs(d[0])), tint=(1, .8, .55), m=.6, grid=.5)
        box((0, y, E + .1), (C.X1, .04, .09), 'plank', tint=(1, .8, .55), m=.6, grid=.5)
    for x in (-4.6, 4.6): box((x, 6.3, E + .78), (.035, 7.8, .06), 'plank', tint=(1, .8, .55), m=.6, grid=.6)
    box((0, -.012, .03), (C.X1, .012, .05), 'black', hit='solid', grid=.12, tint=(1, 1, 1)); sheet([(C.X0, -.008, FLOOR), (C.X1, -.008, FLOOR), (C.X1, -.008, .0), (C.X0, -.008, .0)], 60, 5, 'cloth', m=1)
    SPOTS = [(x, y, E + .02) for y in np.arange(-.4, 13.6, 2.35) for x in (-7.4, -4.5, -1.5, 1.5, 4.5, 7.4)]
    for x, y, z in SPOTS: rod((x, y, z + .02), (x, y, z - .07), .04, 'black', .055, 14); rod((x, y, z - .071), (x, y, z - .074), .048, 'lamp', None, 14)
    for q in ([(C.X0, B1 - .02, .3), (C.X1, B1 - .02, .3), (C.X1, B1 - .02, E), (C.X0, B1 - .02, E)],): sheet(q, 60, 12, 'mural', fit=True)
    sheet([(A0 + .02, 3.6, .3), (A0 + .02, B1, .3), (A0 + .02, B1, E), (A0 + .02, 3.6, E)], 40, 12, 'mural', fit=True); sheet([(A1 - .02, B1, .3), (A1 - .02, 3.6, .3), (A1 - .02, 3.6, E), (A1 - .02, B1, E)], 40, 12, 'mural', fit=True)
    sheet([(-1.6, B1 - .06, 2.9), (1.6, B1 - .06, 2.9), (1.6, B1 - .06, 3.47), (-1.6, B1 - .06, 3.47)], 8, 2, 'banner', fit=True)
elif not C.OUTDOOR: k.box((0, -.012, .03), (C.X1, .012, .05), 'black', hit='solid')

# ---- Height levels: the ground with all that stands on it, and up to three decks above it, each with the height of the underside over it ---
bpy.context.view_layer.update()
S_ = 2; ii, jj = np.arange(0, C.W, S_), np.arange(0, C.D, S_); gi, gj = np.meshgrid(ii, jj); idx = np.arange(gi.size).reshape(gi.shape); q = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1); hh = w.h[gj, gi]; alt = np.abs(hh[:-1, :-1] - hh[1:, 1:]) <= np.abs(hh[:-1, 1:] - hh[1:, :-1])  # squares fold along their level corners, so cliffs get no teeth
Vt = np.stack([w.X[gj, gi], w.Y[gj, gi], w.h[gj, gi]], -1).reshape(-1, 3); Tt = np.concatenate([q[alt][:, [0, 1, 2]], q[alt][:, [0, 2, 3]], q[~alt][:, [0, 1, 3]], q[~alt][:, [1, 2, 3]]])
def measure():
    sv, st, _, _ = k.solid.get(); P, T, n = [Vt, sv], [Tt, st + len(Vt)], len(Vt) + len(sv); dv, dt, _, _ = k.deck.get(); DP, DT, dn = [dv], [dt], len(dv)
    for o in k.rocks + [o for g in k.small.values() for o in g] + k.props:
        if o in k.props and not o['hit']: continue
        v, t, _, _ = arrays(o.data); m = np.array(o.matrix_world); v = v @ m[:3, :3].T + m[:3, 3]
        if o in k.props and o['hit'] == 'deck': DP.append(v); DT.append(t + dn); dn += len(v)
        else: P.append(v); T.append(t + n); n += len(v)
    base = BVHTree.FromPolygons(np.concatenate(P).tolist(), np.concatenate(T).tolist()); over = BVHTree.FromPolygons(np.concatenate(DP).tolist(), np.concatenate(DT).tolist()) if dn else None; say('trees of shapes', n, dn)
    surf = np.zeros((4, C.D, C.W), np.float32); ceil = np.full((4, C.D, C.W), 9., np.float32); surf[0] = w.h; up, down = Vector((0, 0, 1)), Vector((0, 0, -1)); boxes = [m.BOUNDS for m in w.mods] if only else [(C.X0, C.X1, C.Y0, C.Y1)]; seen = np.zeros((C.D, C.W), bool)
    for x0, x1, y0, y1 in boxes:
        for j in range(max(0, int((y0 - .4 - C.Y0) / C.CELL)), min(C.D, int((y1 + .4 - C.Y0) / C.CELL) + 1)):
            for i in range(max(0, int((x0 - .4 - C.X0) / C.CELL)), min(C.W, int((x1 + .4 - C.X0) / C.CELL) + 1)):
                if seen[j, i]: continue
                seen[j, i] = True; x, y = C.X0 + i * C.CELL, C.Y0 + j * C.CELL; h = base.ray_cast(Vector((x, y, 6)), down)[0]; z = h.z if h else -.8; surf[0, j, i] = z
                if over is None or over.ray_cast(Vector((x, y, 6)), down)[0] is None: continue
                d, dn_, _, _ = over.ray_cast(Vector((x, y, z + 1e-4)), down); inside = d is not None and dn_.z < 0; spans, count, start, at, last = [], int(inside), z if inside else None, z + 1e-4, z
                for _ in range(40):
                    p, nn, _, _ = over.ray_cast(Vector((x, y, at)), up)
                    if p is None: break
                    at = p.z + 2e-4; last = p.z
                    if nn.z < 0: start = p.z if count == 0 else start; count += 1
                    elif count == 0: spans.append((p.z - .004, p.z))
                    else:
                        count -= 1
                        if count == 0: spans.append((start, p.z))
                if count and last > z: spans.append((start, last))
                lev = [z]; tops = []
                for a, b in spans:
                    if a - lev[-1] < .13: lev[-1] = max(lev[-1], b)
                    elif len(lev) < 4: tops.append(a); lev.append(b)
                for q_, v in enumerate(lev): surf[q_, j, i] = v
                for q_, v in enumerate(tops): ceil[q_, j, i] = v
    return surf, ceil
if not LOOK:
    surf, ceil = measure(); wet = np.nan_to_num(w.level, nan=-9); depth = np.clip(wet - surf[0], 0, 9); kind = np.zeros((C.D, C.W), np.uint8)
    # What lies on top of nothing else: grass, and earth where it is not too steep to stay. A map says in DIRT where: 'flat', 'all' or 'none'.
    gy, gx = np.gradient(C.blur(w.h, 3), C.CELL); own = surf[0] - w.h <= .008; dirt = getattr(C, 'DIRT', 'flat'); kind[own & ((dirt == 'all') | (dirt == 'flat') & (np.hypot(gx, gy) < .4))] = 7
    if dirt != 'none': kind[own & (w.moss > .45)] = 6
    for v, m in ((1, w.sand > .45), (2, w.mud > .45), (3, w.grav > .45), (5, w.road < 0), (4, depth > .003)): kind[m] = v
    surf.tofile(f'{DIR}/{TAG}_surf.f32'); ceil.tofile(f'{DIR}/{TAG}_ceil.f32'); kind.tofile(f'{DIR}/{TAG}_kind.u8'); depth.astype(np.float32).tofile(f'{DIR}/{TAG}_depth.f32')
    json.dump({'kinds': C.KINDS, 'w': C.W, 'h': C.D, 'x0': C.X0, 'y0': C.Y0, 'cell': C.CELL, 'trunk': C.TRUNK, 'trails': {f'{m.NAME}/{n}': t for m in w.mods for n, t in getattr(m, 'TRAILS', {}).items()}}, open(f'{DIR}/{TAG}.json', 'w')); say('LEVELS', [int((ceil[i] < 9).sum()) for i in range(3)], 'highest', surf.max().round(2))
if SHAPES: sys.exit()

# ---- Surfaces ------------------------------------------------------------------------------------------------------------
def image(path, data=False):
    i = bpy.data.images.load(path, check_existing=True); i.colorspace_settings.name = 'Non-Color' if data else 'sRGB'; return i
def paint(name, base=(1, 1, 1), emit=0, tex=None, m=1., gain=1., uv=False):
    mt = bpy.data.materials.new(name); mt.use_nodes = True; nt = mt.node_tree; b = nt.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .85; b.inputs['Specular IOR Level'].default_value = .3
    if emit: b.inputs['Emission Color'].default_value = (*base, 1); b.inputs['Emission Strength'].default_value = emit; b.inputs['Base Color'].default_value = (0, 0, 0, 1); return mt
    a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'tint'; x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; nt.links.new(a.outputs[0], x.inputs[6]); x.inputs[7].default_value = (*base, 1); out = x.outputs[2]
    if LOOK and tex and os.path.exists(tex):
        g = nt.nodes.new('ShaderNodeTexImage'); g.image = image(tex); c = nt.nodes.new('ShaderNodeTexCoord')
        if not uv: g.projection = 'BOX'; g.projection_blend = .3; s_ = nt.nodes.new('ShaderNodeVectorMath'); s_.operation = 'SCALE'; s_.inputs[3].default_value = m; nt.links.new(c.outputs['Object'], s_.inputs[0]); nt.links.new(s_.outputs[0], g.inputs[0])
        y = nt.nodes.new('ShaderNodeMix'); y.data_type = 'RGBA'; y.blend_type = 'MULTIPLY'; y.inputs[0].default_value = 1; y.clamp_result = False; nt.links.new(g.outputs[0], y.inputs[7]); x.inputs[7].default_value = (gain, gain, gain, 1); nt.links.new(x.outputs[2], y.inputs[6]); out = y.outputs[2]
    nt.links.new(out, b.inputs['Base Color']); return mt
objs, glow = {}, set()
def make(name, v, t, u, c, mat, soft=False):
    o = mesh_from(name, v, t, u[t].reshape(-1, 2), [mat]); a = o.data.color_attributes.new('tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.c_[c, np.ones(len(c))].astype(np.float32).ravel()); objs[name] = o
    if soft: o.data.polygons.foreach_set('use_smooth', np.ones(len(t), bool))
    return o
MEANS = {'sand': (.5, .4, .26), 'mud': (.1, .075, .055), 'grav': (.2, .18, .16), 'moss': (.08, .12, .03), **getattr(C, 'MEANS', {})}  # how each cover looks from afar
def cover(c, m, dark=1.):
    c = .5 * c
    for i, f in enumerate(('sand', 'mud', 'grav', 'moss')): c = mix(c, np.array(MEANS[f]), m[:, i:i + 1])
    return c
pick = lambda a: a[gj, gi].reshape(gi.size, -1); Ct, Mt = pick(w.tint), np.concatenate([pick(w.sand), pick(w.mud), pick(w.grav), pick(w.moss)], 1); ROCK = f"{SRC}/t/{C.SOILS.get('rock', 'rock_boulder_dry')}_diff.jpg"
make('land', Vt, Tt, Vt[:, :2], cover(Ct, Mt), paint('land', tex=ROCK, m=1.5, gain=3.1), True)
if k.roofs: off = np.cumsum([0] + [len(r[0]) for r in k.roofs]); rv, rt, rc, rm = (np.concatenate([r[0] for r in k.roofs]), np.concatenate([r[1] + o for r, o in zip(k.roofs, off)]), np.concatenate([r[2] for r in k.roofs]), np.concatenate([r[3] for r in k.roofs])); make('roof', rv, rt, rv[:, :2], cover(rc, rm), paint('roof', tex=ROCK, m=1.5, gain=3.1), True)
MEAN = {'stone': (.42, .33, .2), 'plank': (.25, .17, .11), 'stick': (.28, .19, .12), 'bark': (.12, .085, .06), 'iron': (.4, .4, .38), 'cloth': (.035, .033, .031), 'rockrod': (.3, .3, .3), 'road': (.05, .05, .055), 'curb': (.25, .15, .14), 'plain': (.05, .05, .055), 'banner': (.5, .1, .08), 'mural': (.3, .32, .35)}
for n, b in k.bags.items():
    v, t, u, c = b.get(); tex = f'{SRC}/t/{WOVEN.get(n, n)}_diff.jpg'
    if n in GLOW: glow.add(n); mt = paint(n, *GLOW[n])
    elif n in PLAIN: mt = paint(n, PLAIN[n])
    else: mt = paint(n, MEAN.get(n, (.3, .3, .3)), tex=tex, uv=True, gain=1 if n != 'cloth' else .3)
    make(n, v, t, u, c, mt, n in ('bark', 'rockrod', 'stick', 'rope'))
def tinted(o): o.data = o.data.copy(); a = o.data.color_attributes.new('tint', 'FLOAT_COLOR', 'POINT'); a.data.foreach_set('color', np.tile([*o['tone'], 1], len(o.data.vertices)).astype(np.float32)); return o
herds = {}  # copies of one shape: the objects, in the order of their number `who`
if not LOOK:
    for o in k.rocks + k.props: herds.setdefault(o.data.name, []).append(o)
    count = 0; every = []
    for g in herds.values():
        for o in g:
            tinted(o); n = len(o.data.vertices); a = o.data.attributes.new('who', 'INT', 'POINT'); a.data.foreach_set('value', np.full(n, count, np.int32)); a = o.data.attributes.new('which', 'INT', 'POINT'); a.data.foreach_set('value', np.arange(n, dtype=np.int32)); count += 1; every.append(o)
    plan = {n: dict(m=[np.array(o.matrix_world)[:3].copy() for o in g], tone=[tuple(o['tone']) for o in g], first=every.index(g[0])) for n, g in herds.items()}; shapes = {n: (g[0].data.copy(), len(g[0].data.vertices)) for n, g in herds.items()}
    if every:
        with bpy.context.temp_override(active_object=every[0], object=every[0], selected_objects=every, selected_editable_objects=every): bpy.ops.object.join()
        objs['scans'] = every[0]

# ---- Light ----------------------------------------------------------------------------------------------------------------------
bpy.context.view_layer.update(); s = gpu(64); wd = bpy.data.worlds.new('w'); s.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[1].default_value = 0
if C.OUTDOOR: e_ = wd.node_tree.nodes.new('ShaderNodeTexEnvironment'); e_.image = SKY_IMAGE; wd.node_tree.links.new(e_.outputs[0], wd.node_tree.nodes['Background'].inputs[0]); wd.node_tree.nodes['Background'].inputs[1].default_value = 1
sun = bpy.data.objects.new('sun', bpy.data.lights.new('sun', 'SUN')); bpy.context.collection.objects.link(sun); peak = KEY.max(); sun.data.color = KEY / peak; sun.data.energy = peak; sun.data.angle = .05; sun.rotation_euler = Vector(LIGHT).to_track_quat('Z', 'Y').to_euler()
def spot(p, at, watts, color, ang, blend=.6):
    l = bpy.data.lights.new('spot', 'SPOT'); l.energy = watts; l.color = color; l.spot_size = min(ang, 3.1); l.spot_blend = blend; l.shadow_soft_size = .05; o = bpy.data.objects.new('spot', l); o.location = p; o.rotation_euler = (Vector(at) - Vector(p)).to_track_quat('-Z', 'Y').to_euler(); bpy.context.collection.objects.link(o); return o
WARM, COOL = (1, .82, .6), (.75, .86, 1); lamps = [spot((x, y, z - .08), (x * 1.03, y + .35, 0), 95, WARM if (i + i // 6) % 3 else COOL, 1.75) for i, (x, y, z) in enumerate(SPOTS)] + [spot(*l) for l in k.lights]
store = {}
def shut(on):
    """Takes the hall's roof, beams and walls away (or back), because the main spots hang below them."""
    for n in ('iron', 'black', 'plank', 'lamp', 'mural', 'banner'):
        if n not in objs: continue
        me = objs[n].data; v = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', v)
        if not on: store[n] = v.copy(); a = v.reshape(-1, 3); a[(a[:, 2] > E - .4) | (a[:, 1] < -.1) | (np.abs(a[:, 0]) > C.X1 + .01) | (a[:, 1] > C.Y1 + .01)] = 0, 0, -50; v = a.ravel()
        else: v = store[n]
        me.vertices.foreach_set('co', v); me.update()

# ---- Pictures of one region -------------------------------------------------------------------------------------------------------
if LOOK:
    shut(False); s.cycles.device = 'CPU'; s.render.threads_mode = 'FIXED'; s.render.threads = int(opt.get('threads', 16)); s.cycles.samples = int(opt.get('samples', 24)); s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 4; s.view_settings.view_transform = 'AgX'; s.view_settings.exposure = .35
    if not C.OUTDOOR: wd.node_tree.nodes['Background'].inputs[0].default_value = (.6, .68, .8, 1); wd.node_tree.nodes['Background'].inputs[1].default_value = .35  # stands in for the hall's own light
    for l in lamps[:len(SPOTS)]: l.hide_render = True
    lev = np.where(w.level > w.h - .02, w.level, np.nan)[gj, gi]; ok = ~np.isnan(lev); qq = ok[:-1, :-1] & ok[:-1, 1:] & ok[1:, 1:] & ok[1:, :-1]
    if qq.any():
        wv = np.stack([w.X[gj, gi], w.Y[gj, gi], np.nan_to_num(lev)], -1).reshape(-1, 3); f = np.stack([idx[:-1, :-1], idx[:-1, 1:], idx[1:, 1:], idx[1:, :-1]], -1)[qq]; f = np.concatenate([f[:, [0, 1, 2]], f[:, [0, 2, 3]]]); mt = bpy.data.materials.new('water'); mt.use_nodes = True; b = mt.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (.03, .07, .06, 1); b.inputs['Roughness'].default_value = .06; b.inputs['Alpha'].default_value = .7; mesh_from('water', wv, f, None, [mt])
    for f in w.falls: a, b = f['a'], f['b']; mt = bpy.data.materials.get('fall') or paint('fall', (.8, .85, .87)); mt.node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = .6; mesh_from('fall', [(*a, f['top']), (*b, f['top']), (*b, f['bottom']), (*a, f['bottom'])], [[0, 1, 2], [0, 2, 3]], None, [mt])
    for o in k.props + k.rocks + [o for g in k.small.values() for o in g]:
        for mt in o.data.materials:
            if mt and mt.node_tree and 'toned' not in mt: mt['toned'] = 1
    G = np.load(f'{OUT}/raw/greens.npz'); LEAF = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'leaves.json')))
    for n, at in k.greens.items():
        t = LEAF[n]; p = G[f'{n}_p']; me = mesh_from('g ' + n, p, np.arange(len(p)).reshape(-1, 3), G[f'{n}_u']); mt = bpy.data.materials.new(n); mt.use_nodes = True; nt = mt.node_tree; b = nt.nodes['Principled BSDF']; g = nt.nodes.new('ShaderNodeTexImage'); import glob; g.image = image(next(iter(glob.glob(f'{SRC}/m/{t}/textures/*diff*')))); nt.links.new(g.outputs[0], b.inputs['Base Color']); me.data.materials.append(mt)
        if os.path.exists(f'{SRC}/m/{t}/Alpha.png'): a = nt.nodes.new('ShaderNodeTexImage'); a.image = image(f'{SRC}/m/{t}/Alpha.png', True); nt.links.new(a.outputs[0], b.inputs['Alpha'])
        me.hide_render = True
        for x, y, z, yaw, sz, lx, ly, *_ in at: o = bpy.data.objects.new('g', me.data); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(lx, 4, 'X') @ Matrix.Rotation(ly, 4, 'Y') @ Matrix.Scale(sz, 4); bpy.context.collection.objects.link(o)
    # The truck, as a block of its true size, wherever a trail starts.
    tm, tb = bpy.data.materials.new('truck'), bpy.data.materials.new('tyre'); tm.use_nodes = tb.use_nodes = True; tm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.2, .33, .18, 1); tb.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.02, .02, .02, 1)
    for m in w.mods:
        for n, t in getattr(m, 'TRAILS', {}).items():
            a, b = np.array(t['p'][0], float), np.array(t['p'][1], float); yaw = math.atan2(b[1] - a[1], b[0] - a[0]); R = Matrix.Translation(a) @ Matrix.Rotation(yaw, 4, 'Z')
            for c, h_, mt in (((0, 0, .062), (.085, .035, .02), tm), ((.01, 0, .092), (.035, .033, .017), tm), *(((sx * .07, sy * .048, .032), (.03, .012, .03), tb) for sx in (-1, 1) for sy in (-1, 1))): bpy.ops.mesh.primitive_cube_add(size=2); o = bpy.context.object; o.matrix_world = R @ Matrix.Translation(c) @ Matrix.Diagonal((*h_, 1)); o.data.materials.append(mt)
    cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(cam); s.camera = cam; cam.data.clip_start = .02; s.render.resolution_x, s.render.resolution_y = 1280, 720; want = opt['shots'].split(',') if 'shots' in opt else None
    for m in w.mods:
        x0, x1, y0, y1 = m.BOUNDS; shots = {'above': (((x0 + x1) / 2, y0 - (y1 - y0) * .5, 5.2), ((x0 + x1) / 2, (y0 + y1) / 2 - .1, .2), 50), **getattr(m, 'SHOTS', {})}
        for n, (eye, at, fov) in shots.items():
            if want and n not in want: continue
            cam.location = eye; cam.rotation_euler = (Vector(at) - Vector(eye)).to_track_quat('-Z', 'Y').to_euler(); cam.data.angle = math.radians(fov); s.render.filepath = f'{DIR}/look/{m.NAME}_{n}.png'; bpy.ops.render.render(write_still=True); say('LOOK', s.render.filepath)
    sys.exit()

# ---- Baked light -------------------------------------------------------------------------------------------------------------------------------
s.cycles.max_bounces = 6; s.cycles.sample_clamp_indirect = 6; bake = [o for n, o in objs.items() if n not in glow]; tot = {}
for o in bpy.data.objects: o.select_set(False)
for o in bake: ca = o.data.color_attributes.new('light', 'FLOAT_COLOR', 'POINT'); o.data.color_attributes.active_color = ca; o.select_set(True)
bpy.context.view_layer.objects.active = objs['land']
for main, passes, n in ((False, {'DIRECT', 'INDIRECT'}, 24 if QUICK else int(opt.get('samples', 400))), (True, {'INDIRECT'}, 16 if QUICK else int(opt.get('samples', 400)) * 2 // 3)):
    sun.hide_render = not main
    for l in lamps: l.hide_render = main
    if C.OUTDOOR: wd.node_tree.nodes['Background'].inputs[1].default_value = 0 if main else 1
    if main: shut(False)
    s.cycles.samples = n; bpy.ops.object.bake(type='DIFFUSE', pass_filter=passes, target='VERTEX_COLORS')
    if main: shut(True)
    for o in bake: a = np.empty(len(o.data.vertices) * 4, np.float32); o.data.color_attributes['light'].data.foreach_get('color', a); tot[o.name] = tot.get(o.name, 0) + np.nan_to_num(a.reshape(-1, 4)[:, :3])
    say('BAKED', main)
sun.hide_render = True
for l in lamps: l.hide_render = False
if C.OUTDOOR: wd.node_tree.nodes['Background'].inputs[1].default_value = 1; sun.hide_render = False
cam = bpy.data.objects.new('cam', bpy.data.cameras.new('cam')); bpy.context.collection.objects.link(cam); cam.location = (0, 6.5, 1.2) if not C.OUTDOOR else (0, C.Y1 / 2, k.ground(0, C.Y1 / 2) + 1.2); cam.rotation_euler = (PI / 2, 0, 0); cam.data.type = 'PANO'; cam.data.panorama_type = 'EQUIRECTANGULAR'; s.camera = cam; s.render.resolution_x, s.render.resolution_y = 512, 256; s.cycles.samples = 64 if QUICK else 400; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.filepath = f'{OUT}/raw/{C.KEY_NAME}_env.exr'; bpy.ops.render.render(write_still=True)

# ---- Out -------------------------------------------------------------------------------------------------------------------------------------------------
Q = lambda v: np.stack([v[..., 0], v[..., 2], -v[..., 1]], -1); out = {}
def corners(me):
    v, t, mi, uv = arrays(me); ln = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', ln); l = np.empty(len(t) * 3, np.int32); me.loop_triangles.foreach_get('loops', l); return v, t, mi, uv, ln.reshape(-1, 3)[l]
for n, o in objs.items():
    if n in ('land', 'scans'): continue
    v, t, mi, uv, nn = corners(o.data); tr = t.ravel(); ti = np.empty(len(v) * 4, np.float32); o.data.color_attributes['tint'].data.foreach_get('color', ti); ti = rc if n == 'roof' else ti.reshape(-1, 4)[:, :3]; out[n] = dict(p=Q(v[tr]), n=Q(nn), u=uv.reshape(-1, 2), c=tot[o.name][tr] if o.name in tot else np.ones((len(tr), 3)), t=ti[tr])
    if n == 'roof': out[n]['m'] = rm[tr]
herd = {}
if 'scans' in objs:
    me = objs['scans'].data; who, which = np.empty(len(me.vertices), np.int32), np.empty(len(me.vertices), np.int32); me.attributes['who'].data.foreach_get('value', who); me.attributes['which'].data.foreach_get('value', which); li = tot[objs['scans'].name]
    for q_, (n, g) in enumerate(plan.items()):
        me, N = shapes[n]; v, t, mi, uv, nn = corners(me); L = np.zeros((len(g['m']), N, 3), np.float32); e = (who >= g['first']) & (who < g['first'] + len(g['m'])); L[who[e] - g['first'], which[e]] = li[e]; tr = t.ravel()
        herd.update({f'{q_} name': np.array(n), f'{q_} p': Q(v[tr]), f'{q_} n': Q(nn), f'{q_} u': uv.reshape(-1, 2), f'{q_} v': tr, f'{q_} mat': np.repeat(mi, 3), f'{q_} mats': np.array([m.name.split('.')[0] for m in me.materials]), f'{q_} at': np.array([[*m.ravel(), *c] for m, c in zip(g['m'], g['tone'])]), f'{q_} light': L})
np.savez(f'{DIR}/herds.npz', **herd)
np.savez(f'{DIR}/parts.npz', names=np.array(list(out)), **{f'{i}{c}': a for i, g in enumerate(out.values()) for c, a in g.items()})
small = {}
for i, (n, g) in enumerate(k.small.items()): v, t, _, uv, nn = corners(k.scans[n][0]); small.update({f'{n} p': Q(v[t.ravel()]), f'{n} n': Q(nn), f'{n} u': uv.reshape(-1, 2), f'{n} at': np.array([[*np.array(o.matrix_world)[:3].ravel(), *o['tone']] for o in g]), f'{n} tex': np.array(k.scans[n][0].materials[0].name.split('.')[0])})
np.savez(f'{DIR}/small.npz', **small); np.savez(f'{DIR}/greens_at.npz', **{n: np.array(a, float) for n, a in k.greens.items()})
np.savez(f'{DIR}/ground.npz', h=w.h[gj, gi], light=tot['land'].reshape(*gi.shape, 3), tint=w.tint, sand=w.sand, mud=w.mud, grav=w.grav, moss=w.moss, damp=w.damp, level=w.level, flow=w.flow, road=w.road, key=KEY, dir=LIGHT); json.dump({'falls': w.falls, 'glow': {n: GLOW[n][0] for n in glow}, 'lights': [list(map(lambda v: list(v) if isinstance(v, tuple) else v, l)) for l in k.lights]}, open(f'{DIR}/extra.json', 'w'))
say('PARK', {n: len(g['p']) // 3 for n, g in out.items()}, 'small rocks', {n: len(g) for n, g in k.small.items()}, 'plants', {n: len(a) for n, a in k.greens.items()})
