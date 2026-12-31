"""Things for the winter pass: firs with snow on their branches, blocks of snow, plates of ice, icicles, buildings of logs,
a cable car, and snowfall(), which lays snow on everything that has been built."""
import math
import numpy as np
import frame as C
from frame import *
from regions.village import rot
SNOW, SHADE, LOG, BOARD, OLDW = (1.86, 1.92, 2.0), (1.5, 1.62, 1.8), (1.25, .98, .74), (1.05, .86, .66), (.72, .68, .62)  # tints: snow_02 is a grey picture, so snow is about twice as bright
ICE = ((.62, 1.0, 1.2), (.85, 1.15, 1.3), (.45, .85, 1.1))

# ==== Shapes that are used many times ==============================================================================
def shape(k, name, V, T, mat, uv=.35, soft=True):
    """Makes a mesh once and keeps it. Its material is called like a picture in SRC/t, or 'needles' for a plain grey that the tone colours."""
    import bpy, os
    if name in k.scans: return k.scans[name]
    V, T = np.array(V, float), np.array(T, int); me = bpy.data.meshes.new(name); me.from_pydata(V.tolist(), [], T.tolist()); L = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', L); n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); ax = np.abs(n).argmax(1).repeat(3); P = V[L]; q = np.where(ax == 0, 1, 0), np.where(ax == 2, 1, 2)
    U = np.stack([P[np.arange(len(P)), q[0]], P[np.arange(len(P)), q[1]]], 1) / uv; me.uv_layers.new(name='uv').data.foreach_set('uv', U.astype(np.float32).ravel()); mt = bpy.data.materials.get(mat) or bpy.data.materials.new(mat); me.materials.append(mt)
    if not mt.use_nodes or 'winter' not in mt:
        mt.use_nodes = True; mt['winter'] = 1; b = mt.node_tree.nodes['Principled BSDF']; b.inputs['Roughness'].default_value = .8; f = f"{os.environ['SRC']}/t/{mat}_diff.jpg"
        if os.path.exists(f): g = mt.node_tree.nodes.new('ShaderNodeTexImage'); g.image = bpy.data.images.load(f, check_existing=True); mt.node_tree.links.new(g.outputs[0], b.inputs['Base Color'])
        else: b.inputs['Base Color'].default_value = (.4, .4, .4, 1)
    me.polygons.foreach_set('use_smooth', np.full(len(T), bool(soft))); me.update(); k.scans[name] = me; return me
def place(k, me, x, y, z, size, yaw=0., tilt=(0., 0.), tone=(1, 1, 1), hit=None, stretch=(1, 1, 1), snowy=False):
    """Puts a copy of a shape somewhere; each gets its own baked light."""
    import bpy; from mathutils import Matrix
    o = bpy.data.objects.new(me.name, me); o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(tilt[0], 4, 'X') @ Matrix.Rotation(tilt[1], 4, 'Y') @ Matrix.Diagonal((*(size * np.array(stretch, float)), 1)); o['tone'] = tuple(map(float, tone)); o['hit'] = hit or ''; o['snowy'] = int(snowy); bpy.context.collection.objects.link(o); k.props.append(o); return o

def fir_shape(seed, slim=1., load=1., levels=13):
    """A fir one metre high: needles, snow and trunk as three lists of corners and triangles."""
    r = np.random.default_rng(seed); N, Nt, S, St = [], [], [], []
    def tri(V, T, a, t): n = len(V); V.extend(a); T.extend([[i + n for i in q] for q in t])
    def pad(a, e, L, w, h):
        """A small cushion of snow from a along e."""
        s = np.array([-e[1], e[0], 0]) / max(math.hypot(e[0], e[1]), 1e-6); c = [a - [0, 0, .001]]
        for f, q in ((.3, .85), (.68, 1.)): p = a + e * L * f; c += [p - s * w * q - [0, 0, w * .55], p + [0, 0, h * q] , p + s * w * q - [0, 0, w * .55]]
        c += [a + e * L - [0, 0, .002]]; tri(S, St, c, [[0, 1, 2], [0, 2, 3], [1, 4, 5], [1, 5, 2], [2, 5, 6], [2, 6, 3], [4, 7, 5], [5, 7, 6]])
    for l in range(levels):
        f = l / (levels - 1); z = .08 + .87 * f ** .95; L = slim * (.25 * (1 - f) ** .85 + .026); m = 7 if f < .4 else 6 if f < .75 else 5; o = r.uniform(0, 6)
        for j in range(m):
            t = o + j / m * 2 * PI + r.normal(0, .16); ln = L * r.uniform(.72, 1.14); d = np.array([math.cos(t), math.sin(t), 0]); s = np.array([-d[1], d[0], 0]); zz = z + r.normal(0, .014); sag = r.uniform(.30, .52) * (1.15 - .75 * f); snowy = r.random() < .95 * load
            at = lambda u: np.array([0, 0, zz]) + d * ln * u + [0, 0, ln * (.3 * u * (f > .6) + .06 * u - sag * u ** 1.6)]
            tri(N, Nt, [at(.0) - s * ln * .02, at(.0) + s * ln * .02, at(1.05)], [[0, 1, 2]])
            for i, u in enumerate((.10, .24, .38, .51, .63, .74, .84, .93)):
                for g in (-1, 1):
                    a = at(u); q = ln * (.46 * (1 - u) ** .8 + .10) * r.uniform(.75, 1.2); e = d * .78 + s * g * .74 - [0, 0, r.uniform(.2, .5)]; w = np.array([-e[1], e[0], 0]) * q * .125; dn = np.array([0, 0, q * .06]); n3 = a + e * q
                    # A twig is a leaf with one pair of teeth and a point: there are thousands of them, and each corner stores its light.
                    m1 = a + e * q * .5; tri(N, Nt, [a, m1 + w * 1.35 - dn * 1.3, m1 + w * .5, n3, m1 - w * .5, m1 - w * 1.35 - dn * 1.3], [[0, 1, 2], [0, 2, 4], [0, 4, 5], [2, 3, 4]])
                    if snowy and i % 2 == (g > 0) and r.random() < .93: pad(a + e * q * .02 + [0, 0, .002], e, q * r.uniform(.6, .92), q * r.uniform(.13, .19) + .002, (.007 + .032 * ln) * r.uniform(.6, 1.25))
            if snowy: pad(at(.16) + [0, 0, .003], at(.62) - at(.16), 1., ln * r.uniform(.085, .13), (.008 + .045 * ln) * r.uniform(.7, 1.2)); pad(at(.52) + [0, 0, .003], at(1.0) - at(.52), 1., ln * r.uniform(.07, .10), (.007 + .04 * ln) * r.uniform(.7, 1.2))
    for i in range(3): t = np.arange(5) * 1.257 + i; q = .034 - .009 * i; z = .925 + .028 * i; tri(N, Nt, [[0, 0, z + .03]] + [[q * math.cos(a), q * math.sin(a), z - .006] for a in t] + [[.3 * q * math.cos(a + .63), .3 * q * math.sin(a + .63), z + .012] for a in t], [[0, 1 + n, 6 + n] for n in range(5)] + [[0, 6 + n, 1 + (n + 1) % 5] for n in range(5)]); tri(S, St, [[0, 0, z + .026]] + [[.55 * q * math.cos(a), .55 * q * math.sin(a), z + .008] for a in t], [[0, 1 + n, 1 + (n + 1) % 5] for n in range(5)])
    tri(N, Nt, [[.005 * math.cos(t), .005 * math.sin(t), .96] for t in (0, 2.1, 4.2)] + [[0, 0, 1.04]], [[0, 1, 3], [1, 2, 3], [2, 0, 3]])
    W = [[.018 * (1 - .96 * z) * math.cos(t), .018 * (1 - .96 * z) * math.sin(t), z] for z in (-.05, .3, .97) for t in np.arange(6) * PI / 3]; Wt = [q for j in range(2) for i in range(6) for a, b in ((j * 6 + i, j * 6 + (i + 1) % 6),) for q in ([a, b, b + 6], [a, b + 6, a + 6])]
    return (N, Nt), (S, St), (W, Wt)
FIRS = {'big': (5, .95, 1., 15), 'full': (8, 1.15, 1., 14), 'slim': (3, .74, .95, 15), 'young': (11, 1.3, .9, 9)}
def fir(k, x, y, h, kind=None, lean=.03):
    kind = kind or ('big', 'full', 'slim')[k.rnd.integers(3)] if h > .4 else kind or 'young'; r = k.rnd; g = k.ground(x, y); yaw = r.uniform(0, 6.3); tilt = tuple(r.normal(0, lean, 2)); wide = h * r.uniform(.9, 1.1); s = (wide, wide, h)
    for part, (V, T), mat, tone, soft in zip('nsw', fir_shape(*FIRS[kind]) if f'fir_{kind}_n' not in k.scans else [((), ())] * 3, ('needles', 'snow_02', 'bark_willow'), (np.array([.16, .27, .19]) * r.uniform(.75, 1.25), np.array(SNOW) * .98, (.6, .5, .45)), (False, True, True)):
        me = k.scans.get(f'fir_{kind}_{part}') or shape(k, f'fir_{kind}_{part}', V, T, mat, .4, soft); place(k, me, x, y, g - .012, 1., yaw, tilt, tone, stretch=s, snowy=True)
    k.rod((x, y, g - .03), (x, y, g + h * .3), .016 * h + .003, 'none', None, 5, hit='solid')

def lump(seed, cuts=9, rough=.05, sub=9, flat=1.):
    """A broken block about one unit across: a ball cut flat on several sides, with crumbly faces."""
    r = np.random.default_rng(seed); V, T = [], []; idx = {}
    def key(p): q = tuple(np.round(p, 5)); idx.setdefault(q, len(idx)); (len(V) < len(idx)) and V.append(np.array(p, float)); return idx[q]
    for ax in range(3):
        for sg in (-1, 1):
            G = np.zeros((sub + 1, sub + 1), int)
            for i in range(sub + 1):
                for j in range(sub + 1): p = np.zeros(3); p[ax] = sg; p[(ax + 1) % 3], p[(ax + 2) % 3] = i / sub * 2 - 1, j / sub * 2 - 1; G[i, j] = key(p)
            for i in range(sub):
                for j in range(sub): a, b, c, d = G[i, j], G[i + 1, j], G[i + 1, j + 1], G[i, j + 1]; T += [[a, b, c], [a, c, d]] if sg > 0 else [[a, c, b], [a, d, c]]
    V = np.array(V); V /= np.linalg.norm(V, axis=1)[:, None]; dist = np.full(len(V), 1.); n = r.normal(size=(cuts, 3)); n /= np.linalg.norm(n, axis=1)[:, None]; n = np.vstack([n, np.eye(3), -np.eye(3)]); c = np.r_[r.uniform(.42, .72, cuts), r.uniform(.45, .62, 6)]
    for a, b in zip(n, c): q = V @ a; dist = np.where(q > 1e-6, np.minimum(dist, b / np.maximum(q, 1e-6)), dist)
    P = V * dist[:, None]; P *= (1 + rough * (fbm(P[:, 0] * 5 + P[:, 2] * 3, P[:, 1] * 5 - P[:, 2] * 4, seed) + .6 * fbm(P[:, 0] * 13 + 9, P[:, 1] * 13 + P[:, 2] * 11, seed + 1)))[:, None]; P[:, 2] *= flat; return P, T
def block(k, x, y, size, top=.6, tone=None, z=None, hit='solid', tilt=.5, stretch=None):
    """A block of broken snow. top: how much of its height stands out."""
    r = k.rnd; i = int(r.integers(6)); me = k.scans.get(f'block{i}') or shape(k, f'block{i}', *lump(40 + i), 'snow_02', 3.5); st = stretch or (1, r.uniform(.6, 1), r.uniform(.5, .85)); h = size * st[2] * .5; g = k.ground(x, y) if z is None else z
    place(k, me, x, y, g + h * (2 * top - 1), size, r.uniform(0, 6.3), (r.uniform(-tilt, tilt), r.uniform(-tilt, tilt)), np.array(SNOW) * r.uniform(.88, 1.02) if tone is None else tone, hit, st, True)
def serac(k, x, y, w, h, yaw=0., tone=None, sink=.1, z=None):
    """A tower of glacier ice."""
    r = k.rnd; i = int(r.integers(4)); me = k.scans.get(f'serac{i}') or shape(k, f'serac{i}', *lump(70 + i, 15, .06, 11), 'rock_boulder_dry', .8); t = np.array((.80, 1.26, 1.72)) * r.uniform(.8, 1.1) if tone is None else tone; q = [k.ground(x + a * w * .4, y + b * w * .4) for a in (-1, 0, 1) for b in (-1, 0, 1)]; g = min(q) if z is None else z; h = min(h + .5 * (max(q) - g), .5)
    if max(q) - g > .22: return
    place(k, me, x, y, g - sink + h / 2, 1., yaw, (r.normal(0, .16), r.normal(0, .16)), t, 'solid', (w, w * r.uniform(.6, 1), h * 1.1))

def plate(k, x, y, z, r0, thick=.006, tilt=(0, 0), yaw=None, tone=None, hit='solid', n=11):
    """A plate of ice with broken edges."""
    r = k.rnd; yaw = r.uniform(0, 6.3) if yaw is None else yaw; R = rot(yaw, *tilt); a = np.sort((np.arange(n) + r.uniform(-.3, .3, n)) / n * 2 * PI); q = r0 * (.82 + .26 * np.sin(a * 2 + yaw * 3) * r.uniform(.4, 1.) + .12 * np.sin(a * 5 + yaw)) * r.uniform(.9, 1.08, n); P = np.stack([q * np.cos(a), q * .72 * np.sin(a), 0 * a], 1); top = P @ R.T + [x, y, z] + R[:, 2] * thick; bot = P @ R.T * .98 + np.array([x, y, z]) * 1 + (P @ R.T) * .0; V = np.concatenate([top, bot]); T = [[0, i, i + 1] for i in range(1, n - 1)] + [[n, n + i + 1, n + i] for i in range(1, n - 1)] + [t for i in range(n) for j in ((i + 1) % n,) for t in ([i, n + i, n + j], [i, n + j, j])]
    # Every face gets its own corners, so that the edges are sharp.
    T = np.array(T); W = V[T.ravel()]; k.put('white', W, np.arange(len(W)).reshape(-1, 3), W[:, :2] * 4, np.array(tone if tone is not None else ICE[r.integers(3)]) * r.uniform(.75, 1.05), hit)
def icicles(k, a, b, n, L=(.015, .06), jitter=.004, tone=ICE):
    """A row of icicles from a to b."""
    r = k.rnd; a, b = np.array(a, float), np.array(b, float)
    for f in r.uniform(0, 1, n): p = mix(a, b, f) + [*r.normal(0, jitter, 2), .003]; l = r.uniform(*L) * r.uniform(.4, 1); w = .0011 + .027 * l; k.rod(p, p - [0, 0, l * .45], w, 'white', w * .62, 5, np.array(tone[r.integers(len(tone))]) * .95); k.rod(p - [0, 0, l * .45], p - [r.normal(0, .001), 0, l], w * .62, 'white', .0003, 5, np.array(tone[r.integers(len(tone))]) * .95)
def lip_ice(k, x, y, d, n, wide, L):
    """Icicles on the edge of a rock at (x, y) that drops away in direction d: each hangs from the edge right behind it."""
    r = k.rnd; t = np.array([-d[1], d[0]])
    for _ in range(n):
        p = np.array([x, y]) + t * r.normal(0, wide * .5); hs = np.array([k.ground(*(p + d * u)) for u in np.arange(-.05, .06, .01)]); st = -np.diff(hs); j = int(np.argmax(st > .014))
        if j < 2 or hs[j] - hs[min(j + 4, len(hs) - 1)] < .055: continue
        q = p + d * (-.05 + .01 * j + .003); l = min(r.uniform(*L) * r.uniform(.2, 1) ** 1.6, .9 * (hs[j] - hs[-1])); w = .0013 + .027 * l; c = np.array(ICE[r.integers(3)]) * .95; a = np.array([*q, hs[j] + .003]); k.rod(a, a - [0, 0, l * .45], w, 'white', w * .6, 5, c); k.rod(a - [0, 0, l * .45], a - [0, 0, l], w * .6, 'white', .0003, 5, c)
def ceiling(k, x, y):
    """Height of the roof of a tunnel over a spot, or None."""
    for c in k.w.covers:
        i, j = round((x - C.X0) / C.CELL) - c['i0'], round((y - C.Y0) / C.CELL) - c['j0']
        if 1 < j < c['on'].shape[0] - 2 and 1 < i < c['on'].shape[1] - 2 and c['on'][j - 2:j + 3, i - 2:i + 3].all(): return float(c['bot'][j, i])
def dripping(k, line, wide, n, L):
    """Icicles under the roof of a cave, in clusters, more of them at its sides."""
    r = k.rnd; P = np.array(line)
    for _ in range(n // 5):
        i = r.integers(len(P) - 1); e = P[i + 1] - P[i]; o = np.array([-e[1], e[0]]) / max(np.hypot(e[0], e[1]), 1e-6); c = P[i][:2] + o * wide * r.choice([-1, 1]) * r.uniform(.3, 1) ** .6
        for _ in range(int(r.integers(4, 9))):
            x, y = c + r.normal(0, .022, 2); z = ceiling(k, x, y)
            if z is None: continue
            l = r.uniform(*L) * r.uniform(.3, 1); l = min(l, max(.012, z - P[i][2] - .15)) if k.off(x, y, line) < .1 else l; w = .0016 + .05 * l; q = np.array([x, y, z + .02]); t = np.array(ICE[r.integers(3)]) * r.uniform(.8, 1.05); k.rod(q, q - [0, 0, .02 + l * .4], w * 1.3, 'white', w * .7, 6, t); k.rod(q - [0, 0, .02 + l * .4], q - [0, 0, .02 + l], w * .7, 'white', .0003, 6, t)
def frozen_fall(k, x0, y0, dx, wide):
    # Straight down the wall as it lies here: u runs down it, v along it.
    s = [(a, sum(k.ground(x0 + .02 * dx + q * math.cos(a), y0 + q * math.sin(a)) for q in (.06, .12, .18))) for a in np.arange(0, 2 * PI, PI / 18)]; s = [q for q in s if math.cos(q[0]) * dx > .1]; h = min(q[1] for q in s); a = np.mean([q[0] if dx < 0 else (q[0] + PI) % (2 * PI) - PI for q in s if q[1] < h + .06]); D, E = np.array([math.cos(a), math.sin(a)]), np.array([-math.sin(a), math.cos(a)]); O = np.array([x0, y0]); print('fall', x0, y0, round(math.degrees(a)))
    # One skin of ice with ribs, thinner tongues at its sides, thick at its foot.
    r = k.rnd; n = int(wide / .011); M = 26; rows = []; o = r.uniform(0, 9)
    for i in range(n):
        y = (i / (n - 1) - .5) * wide; xs = np.arange(-.14, .46, .01); hs = np.array([max(k.ground(*(O + D * x + E * (y + q))) for q in (-.012, 0, .012)) for x in xs]); st = hs[:-3] - hs[3:]; hot = np.nonzero(st > .045)[0]
        if not len(hot): rows.append(None); continue
        a = max(hot[0] - 1, 0); b = hot[0]
        while b < len(xs) - 5 and hs[a] - hs[b] < .85 and st[b] > .025: b += 1
        rows.append(None if hs[a] - hs[b] < .09 else (xs[a:b + 3], hs[a:b + 3], y))
    good = [i for i, q in enumerate(rows) if q is not None]
    if len(good) < 5: return
    # The biggest run of columns side by side.
    runs = np.split(np.array(good), np.nonzero(np.diff(good) > 1)[0] + 1); run = max(runs, key=len)
    if len(run) < 5: return
    V = np.zeros((len(run), M, 3))
    for c, i in enumerate(run):
        xs, hs, y = rows[i]; L = np.r_[0, np.cumsum(np.hypot(np.diff(xs), np.diff(hs)))]; u = min(c, len(run) - 1 - c) / (.5 * len(run)); t = np.linspace(0, L[-1] * min(1, .62 + .6 * u ** .7 + .30 * float(noise(c * .33, o, 77))), M); V[c] = np.stack([np.interp(t, L, xs), np.full(M, y), np.interp(t, L, hs)], 1)
    for _ in range(4): V[1:-1] = .5 * V[1:-1] + .25 * (V[:-2] + V[2:]); V[:, 1:-1] = .5 * V[:, 1:-1] + .25 * (V[:, :-2] + V[:, 2:])
    c, f = np.meshgrid(np.arange(len(run)), np.linspace(0, 1, M), indexing='ij'); e = np.minimum(np.minimum(c, len(run) - 1 - c) / 2.5, 1); rib = .6 + .75 * np.sin(c * 1.25 + 1.6 * np.sin(c * .43 + o) + .8 * np.sin(f * 5 + o)) + .35 * np.sin(c * .37 + o) + .16 * np.sin(f * 21 + c * .9); th = np.sqrt(e) * (.010 + .024 * np.clip(rib, 0, 2.2)) * smooth(-.03, .16, f) * (1 + .5 * smooth(.6, .9, f)) * (1 - .9 * smooth(.93, 1., f)) - .035 * (e < .1) - .012 * (f > .99); V[..., 0] += th * .95; V[..., 2] += .3 * th; V = np.concatenate([O + V[..., :1] * D + V[..., 1:2] * E, V[..., 2:]], -1)
    T = [q for i in range(len(run) - 1) for j in range(M - 1) for a in (i * M + j,) for q in ([a, a + 1, a + M + 1], [a, a + M + 1, a + M])]; T = [q[::-1] for q in T]; me = shape(k, f'fall{x0:.2f}{y0:.2f}', V.reshape(-1, 3), T, 'snow_02', 2.5); place(k, me, 0, 0, 0, 1., tone=(.62, .93, 1.12), snowy=True)
    for i in range(1, len(run) - 1):
        for j in r.integers(4, M - 3, 3): r.random() < .55 and icicles(k, V[i, j] - [0, .004, 0], V[i, j] + [0, .004, 0], 2, (.02, .09), .002)
def pole(k, x, y, h=.2, side=0.):
    """A marker for the snow plough: orange-red and black bands, a cap of snow."""
    r = k.rnd; g = k.ground(x, y); l = np.array([*r.normal(0, .035, 2), 1.]); q = np.array([x, y, g - .03]); cols = ('stick', 'red', 'black', 'red', 'black', 'red'); e = np.linspace(0, h + .03, 7)
    for i, c in enumerate(cols): k.rod(q + l * e[i], q + l * e[i + 1], .0036, c, None, 6, (.75, .62, .5) if c == 'stick' else (1.3, .9, .6) if c == 'red' else (1.4, 1.4, 1.4), .1)
    cap(k, *(q + l * e[-1]), .0062, .008)
def cap(k, x, y, z, r, h):
    """A little hat of snow on a post."""
    n = 7; o = k.rnd.uniform(0, 1); V = [(x + r * a * math.cos(t), y + r * a * math.sin(t), z + h * b) for a, b in ((.95, -.15), (1.08, .25), (.7, .8)) for t in np.arange(n) / n * 2 * PI + o] + [(x, y, z + h)]; T = [t for j in range(2) for i in range(n) for a, b in ((j * n + i, j * n + (i + 1) % n),) for t in ([a, b, b + n], [a, b + n, a + n])] + [[2 * n + i, 2 * n + (i + 1) % n, 3 * n] for i in range(n)]; k.put('snow_02', V, T, [(v[0] * 3, v[1] * 3) for v in V], SNOW)

# ==== Buildings ====================================================================================================
class Spot:
    """Places things in the frame of a building."""
    def __init__(s, k, x, y, z, yaw): s.k, s.o, s.R, s.yaw = k, np.array([x, y, z], float), rot(yaw), yaw
    def at(s, u, v, e=0.): return s.o + s.R @ [u, v, 0] + [0, 0, e]
    def box(s, c, half, mat, yaw=0., pitch=0., roll=0., tint=(1, 1, 1), m=.35, **a): s.k.box(s.at(*c), half, mat, s.yaw + yaw, pitch, roll, tint, m, **a)
    def rod(s, a, b, r, mat, r2=None, n=7, tint=(1, 1, 1), **q): s.k.rod(s.at(*a), s.at(*b), r, mat, r2, n, tint, **q)
def slab(k, S, u0, u1, v0, z0, v1, z1, thick=.035, grid=.022, hang=.018):
    """The snow on one side of a roof, from the eaves (v0, z0) to the ridge (v1, z1): thick, soft at the edges, sliding over the eaves."""
    L = math.hypot(v1 - v0, z1 - z0); nu, nv = max(4, round((u1 - u0) / grid)), max(4, round(L / grid)); r = k.rnd; seed = int(abs(S.o[0] * 700 + S.o[1] * 900)); up = np.array([0, -(z1 - z0) / L * np.sign(v1 - v0), abs(v1 - v0) / L]); V, U = [], []
    for j in range(nv + 1):
        for i in range(nu + 1):
            a, b = i / nu, j / nv; u = mix(u0 - .010, u1 + .010, a); e = min(a * nu, (nu - a * nu)) / 2.; f = b * nv / 2.2; t = thick * (min(1, e) * (2 - min(1, e))) ** .5 * (1 if b > .97 else (min(1, f) * (2 - min(1, f))) ** .5) * (1 + .22 * float(noise(u * 9, b * 4, seed))); q = -hang * (1 - b) ** 3 * (1 + .6 * float(noise(u * 8, 3, seed + 1))); p = np.array([u, mix(v0, v1, b), mix(z0, z1, b)]) + up * (t if 0 < i < nu and j > 0 else -.004); p[1] += q * np.sign(v1 - v0) * (1 if j > 0 else .75); p[2] -= hang * .5 * (1 - b) ** 3 if j else 0; V.append(S.at(*p)); U.append((.28 + (u - u0) * .42, .43 + b * L * .4))
    T = [t for j in range(nv) for i in range(nu) for a in (j * (nu + 1) + i,) for t in ([a, a + 1, a + nu + 2], [a, a + nu + 2, a + nu + 1])]; T = T if v1 > v0 else [t[::-1] for t in T]; k.put('snow_02', V, T, U, SNOW)
def window(S, u, v, e, a=.026, b=.026, face='y', lit=True):
    """A window with a cross, a frame, a sill with snow and shutters, in the wall that looks to -y, or in one at x (face 'x' or 'X')."""
    k = S.k; q = {'y': 0., 'Y': PI, 'x': -PI / 2, 'X': PI / 2}[face]; c, s = math.cos(q), math.sin(q); P = lambda x, o, z: (u + c * x + s * o, v + s * x - c * o, e + z); r = k.rnd
    S.box(P(0, .003, 0), (a, .0022, b), 'bulb' if lit else 'black', q); fr = np.array((1.25, 1.1, .9))
    for d in (-a, 0, a): S.box(P(d, .006, 0), (.0022 if d == 0 else .0036, .0036, b + .004), 'plank', q, tint=fr * r.uniform(.85, 1.1))
    for d in (-b, .2 * b, b): S.box(P(0, .006, d), (a + .004, .0036, .0022 if abs(d) < b else .0036), 'plank', q, tint=fr * r.uniform(.85, 1.1))
    for d in (-1, 1): S.box(P(d * (a * 1.55 + .003), .007, 0), (a * .5, .0024, b + .003), 'plank', q + d * .12, tint=(.62, .3, .22), m=.2); [S.box(P(d * (a * 1.55 + .003), .0105, z * b * .6), (a * .46, .0014, .0035), 'plank', q + d * .12, tint=(.5, .24, .18), m=.2) for z in (-1, 1)]
    S.box(P(0, .010, -b - .006), (a + .012, .009, .003), 'plank', q, tint=fr); S.box(P(0, .010, -b - .001), (a + .009, .0075, .0035), 'snow_02', q, tint=SNOW)
    if lit: p = S.at(*P(0, .02, 0)); k.light(p, S.at(*P(0, .3, -.35)), 1.1, (1, .62, .3), 2.4)
def logwalls(S, w, d, h, r=.0135, tone=LOG, gaps=(), out=.03, hit='solid'):
    """Walls of round logs that cross at the corners. gaps: (side, from, to, height) of doors."""
    k = S.k; n = round(h / (r * 1.8)); rd = k.rnd
    for i in range(n):
        for s, side in ((-1, 'y'), (1, 'Y'), (-1, 'x'), (1, 'X')):
            along_x = side in 'yY'; e = r + (i + (0 if along_x else .5)) * r * 1.8; half = (w if along_x else d); cuts = [(a, b) for q, a, b, t in gaps if q == side and e < t]; runs = [(-half - out, half + out)]
            for a, b in cuts: runs = [q for x0, x1 in runs for q in ((x0, a), (b, x1)) if q[1] - q[0] > .01]
            for x0, x1 in runs: c = np.array(tone) * rd.uniform(.72, 1.1) * (1, rd.uniform(.95, 1.02), rd.uniform(.9, 1.02)); p, q = ((x0, s * d, e), (x1, s * d, e)) if along_x else ((s * w, x0, e), (s * w, x1, e)); S.rod(p, q, r * rd.uniform(.94, 1.06), 'weathered_brown_planks', None, 8, c, m=.22)
    if hit: k.box(S.at(0, 0, h / 2), (w, d, h / 2), 'none', S.yaw, hit=hit)
def pitched(S, w, d, h, up, over=.05, tone=OLDW, snow=.04, ends=True, front=0.):
    """A roof of boards with rafters and deep snow. The ridge runs along x; front lengthens the side at -y over a porch."""
    k = S.k; rd = k.rnd; sl = up / d
    for sg in (-1, 1):
        D = d + over + (front if sg < 0 else 0); a = math.atan2(up, d); z = lambda v: h + up - abs(v) * sl; n = max(3, round((w + over) / .06))
        for i in range(n + 1): u = mix(-w - over * .8, w + over * .8, i / n); S.box((u, sg * D / 2, z(D / 2) - .006), (.0045, D / 2 / math.cos(a), .006), 'plank', 0, -sg * a, tint=np.array(tone) * .8)
        m = max(3, round(D / math.cos(a) / .028))
        for i in range(m): v = (i + .5) / m * D; S.box((0, sg * v, z(v) + .004), (w + over * rd.uniform(.9, 1.05), D / m / math.cos(a) * .52, .003), 'plank', 0, -sg * a - sg * .06, tint=np.array(tone) * rd.uniform(.6, 1.05))
        snow and slab(k, S, -w - over, w + over, sg * D, z(D) + .009, 0, z(0) + .009, snow)
    if ends:
        for s in (-1, 1):
            m = round(2 * d / .024)
            for i in range(m): v = -d + (i + .5) * 2 * d / m; g = up * (1 - abs(v) / d); S.box((s * w, v, h + g / 2), (.005, d / m * .95, g / 2 + .003), 'plank', tint=np.array(BOARD) * rd.uniform(.65, 1.05))
def firewood(k, S, u0, u1, v, h, dep=.035, yaw=0.):
    """A stack of split logs, seen from their ends."""
    r = k.rnd; e = .0
    while e < h:
        u = u0 + r.uniform(0, .008)
        while u < u1:
            q = r.uniform(.0062, .0115); c = r.uniform(.75, 1.2); a = r.uniform(0, 6); S.rod((u + q, v - dep * r.uniform(.9, 1.1), e + .008), (u + q, v + dep, e + .008), q, 'plank', None, 5 if r.random() < .6 else 3, np.array((1.5, 1.22, .86)) * c, m=.12); u += q * 1.9
        e += .0155
def bench(k, S, u, v, yaw=0.):
    S.box((u, v, .035), (.05, .011, .003), 'plank', yaw, tint=LOG); [S.box((u + s * .038, v, .017), (.004, .009, .017), 'plank', yaw, tint=OLDW) for s in (-1, 1)]
def sign(k, x, y, yaw, i, z=None, h=.13, wide=.062, two=None, snow=True):
    """A post with one or two boards from the sheet of signs (winter_paint.py, eight rows)."""
    g = k.ground(x, y) if z is None else z; S = Spot(k, x, y, g, yaw); S.rod((0, .004, -.04), (0, .004, h + .012), .0045, 'stick', None, 6, (.7, .6, .5), m=.1)
    for n, j in enumerate([i] + ([two] if two is not None else [])):
        e = h - .014 - .034 * n; q = k.rnd.uniform(-.06, .06); S.box((0, -.003, e), (wide, .003, wide / 4.05), 'plank', q, 0, .02, tint=OLDW, m=.2); s = 1 / 8; a = [S.at(*p) for p in ((-wide * .98, -.0068, e - wide / 4.2), (wide * .98, -.0068, e - wide / 4.2), (wide * .98, -.0068, e + wide / 4.2), (-wide * .98, -.0068, e + wide / 4.2))]; k.put('paint:winter_signs', a, [[0, 1, 2], [0, 2, 3]], [(.0, 1 - (j + 1) * s), (1, 1 - (j + 1) * s), (1, 1 - j * s), (0, 1 - j * s)])
        if snow: S.box((0, -.002, e + wide / 4 + .003), (wide * .95, .0045, .004), 'snow_02', q, 0, .02, tint=SNOW)
    snow and cap(k, *S.at(0, .004, h + .012), .0065, .008)
def gondola(k, p, d, tone=(1.25, .5, .38), drop=.10):
    """A small cabin that hangs from the rope at p; d is the way the rope runs."""
    yaw = math.atan2(d[1], d[0]); S = Spot(k, *(np.array(p) - [0, 0, drop + .075]), yaw); k.rod(np.array(p), S.at(0, 0, .072), .0022, 'black', None, 5, (2.5, 2.5, 2.6)); S.box((0, 0, drop + .075), (.016, .003, .005), 'black', tint=(2, 2, 2)); [S.rod((s * .012, .003, drop + .079), (s * .012, -.003, drop + .079), .005, 'black', None, 8) for s in (-1, 1)]
    a, b, h = .046, .034, .062; S.box((0, 0, .002), (a, b, .003), 'plank', tint=OLDW)
    for s in (-1, 1): S.box((0, s * b, .016), (a, .002, .014), 'plank', tint=tone, m=.15); S.box((s * a, 0, .016), (.002, b, .014), 'plank', tint=tone, m=.15); S.box((0, s * (b - .001), .044), (a * .92, .001, .013), 'bulb' if s < 0 else 'black', tint=(.5, .5, .5)); S.box((s * (a - .001), 0, .044), (.001, b * .9, .013), 'black')
    for s in (-1, 1):
        for t in (-1, 1): S.box((s * a, t * b, .032), (.0032, .0032, .032), 'plank', tint=(1.1, .95, .8), m=.15)
        S.box((0, s * b, .031), (a, .003, .002), 'plank', tint=(1.1, .95, .8), m=.15); S.box((0, s * b, .06), (a, .003, .003), 'plank', tint=(1.1, .95, .8), m=.15); S.box((0, s * b * 1.0, .045), (.0016, .003, .014), 'plank', tint=(1.1, .95, .8), m=.15)
    S.box((0, 0, .065), (a + .006, b + .006, .003), 'iron', tint=(.6, .6, .62), m=.2); slab(k, S, -a - .004, a + .004, -b - .004, .067, 0, .071, .012, .013, .003); slab(k, S, -a - .004, a + .004, b + .004, .067, 0, .071, .012, .013, .003)
def trestle(k, x, y, h, yaw, wide=.09, tone=OLDW):
    """A timber support of the cable car: four legs, crosses, an arm with rollers. h: height of the rope above the ground."""
    g = min(k.ground(x + a, y + b) for a in (-.08, .08) for b in (-.08, .08)); top = k.ground(x, y) + h; S = Spot(k, x, y, 0, yaw); L = [((s * .085, t * .075, g - .03), (s * .022, t * .022, top - .02)) for s in (-1, 1) for t in (-1, 1)]; f = lambda q, e: tuple(mix(np.array(q[0]), np.array(q[1]), e))
    for q in L: S.rod(*q, .008, 'stick', .0065, 7, np.array((.95, .82, .66)), m=.12, hit='solid')
    for e0, e1 in ((.12, .42), (.42, .70), (.70, .93)):
        for a, b in ((0, 1), (0, 2), (1, 3), (2, 3)): S.rod(f(L[a], e0), f(L[b], e1), .0042, 'stick', None, 5, tone, m=.1); S.rod(f(L[b], e0), f(L[a], e1), .0042, 'stick', None, 5, tone, m=.1); S.rod(f(L[a], e1), f(L[b], e1), .0046, 'stick', None, 5, tone, m=.1)
    S.box((0, 0, top - .012), (.018, wide + .03, .008), 'plank', tint=BOARD); S.box((0, 0, top + .002), (.014, wide + .026, .006), 'snow_02', tint=SNOW)
    for s in (-1, 1): [S.rod((u, s * wide - .004, top + .004), (u, s * wide + .004, top + .004), .011, 'black', None, 9, (1.5, 1.5, 1.6)) for u in (-.014, .014)]
def wheel(k, c, r, yaw, tone=(1.5, .9, .7)):
    """The big wheel that turns the rope round, lying flat."""
    c = np.array(c, float); P = [c + [r * math.cos(t), r * math.sin(t), 0] for t in np.linspace(0, 2 * PI, 25)]; k.pipe(P, .005, 'rust', 6, tone); k.pipe([p + [0, 0, .006] for p in P], .003, 'rust', 5, tone); [k.rod(c + [.01 * math.cos(t), .01 * math.sin(t), 0], c + [r * math.cos(t), r * math.sin(t), 0], .003, 'rust', None, 5, tone) for t in np.arange(6) * PI / 3]; k.rod(c - [0, 0, .02], c + [0, 0, .05], .009, 'steel', None, 8, (.7, .7, .7))
def ruts(k, lines, deep=.007):
    """Two ruts and a slightly hollow way in the trodden snow of the trunk trails, which are laid after the region."""
    w = k.w
    for p in lines:
        d, _ = C.close(p, w, .3); s = w.sand * (np.isnan(w.level) | (w.level < w.h)); w.h -= deep * s * smooth(.026, .008, np.abs(d - .048 + .007 * w.n2 + .004 * w.n1)); w.h += .011 * s * smooth(.13, .16, d) * smooth(.25, .18, d) * (1 + 1.1 * w.n2); w.tint *= (1 - .2 * s * smooth(.15, .09, d + .03 * w.n2))[..., None]

# ==== Snowfall =====================================================================================================
def snowfall(k, step=.0115, thick=.017, free=(), slope=.62, least=5, boxes=()):
    """Lays snow on top of rocks, logs, roofs and props: rays from above find what stands out of the ground; where it
    is not too steep a soft cushion goes on it, thicker away from the edge. free: [(line, half width)] and boxes: [(x0, x1, y0, y1)] stay clear."""
    from mathutils import Vector; from mathutils.bvhtree import BVHTree; import bpy; from common import arrays
    bpy.context.view_layer.update(); P, T, n = [], [], 0
    for b, a in k.bags.items():
        if b in ('snow_02', 'bulb', 'black', 'rope', 'steel', 'white'): continue
        v, t, _, _ = a.get(); P.append(v); T.append(t + n); n += len(v)
    for o in k.rocks + [o for g in k.small.values() for o in g] + [o for o in k.props if not o.get('snowy')]:
        v, t, _, _ = arrays(o.data); m = np.array(o.matrix_world); P.append(v @ m[:3, :3].T + m[:3, 3]); T.append(t + n); n += len(v)
    tree = BVHTree.FromPolygons(np.concatenate(P).tolist(), np.concatenate(T).tolist()); xs, ys = np.arange(C.X0 + .02, C.X1 - .02, step), np.arange(C.Y0 + .02, C.Y1 - .02, step); X, Y = np.meshgrid(xs, ys); i, j = np.clip(np.round((X - C.X0) / C.CELL).astype(int), 0, C.W - 1), np.clip(np.round((Y - C.Y0) / C.CELL).astype(int), 0, C.D - 1); G = k.w.h[j, i]; H, Z = np.full(X.shape, -9.), np.zeros(X.shape); down = Vector((0, 0, -1))
    for a in range(len(ys)):
        for b in range(len(xs)):
            p, q, _, _ = tree.ray_cast(Vector((xs[b], ys[a], 5)), down)
            if p is not None and p.z > G[a, b] + .006: H[a, b] = p.z; Z[a, b] = abs(q.z)
    # Slopes are judged over the neighbours, so that a rough stone still carries snow.
    has = H > -8; Zs = blur(np.where(has, Z, 0), 1) / np.maximum(blur(has * 1., 1), 1e-6); on = has & (Zs > slope) & ~((X > C.X1 - .06) | (Y < .06)); on &= fbm(X * 5, Y * 5, 77) + 1.4 * (Zs - slope) / (1 - slope) > -.25; on &= k.w.trunk[j, i] > C.TRUNK_W * .75
    for line, half in free: on &= C.along(line, X, Y)[0] > half
    for x0, x1, y0, y1 in boxes: on &= ~((X > x0) & (X < x1) & (Y > y0) & (Y < y1))
    on = has & (blur(on * 1., 2) > .5)
    near = lambda A, B: np.abs(A - B) < .021
    # Distance from the edge, in cells; an edge is where the snow, or the thing under it, ends.
    D = np.where(on, 9., 0.)
    for _ in range(7):
        for ax in (0, 1):
            for s in (-1, 1): o = np.roll(D, s, ax); hh = np.roll(H, s, ax); D = np.minimum(D, np.where(near(H, hh), o, 0) + 1)
    D *= on; S = np.where(on, H, 0.)
    for _ in range(5):
        a, c = S * on, on * 1.
        for ax in (0, 1):
            for s in (-1, 1): q = np.roll(on, s, ax) & near(H, np.roll(H, s, ax)); a = a + np.roll(S, s, ax) * q; c = c + q
        S = np.where(on, np.maximum(a / np.maximum(c, 1), H - .006), 0)
    t = np.clip(D / 4.5, 0, 1); t = np.sqrt(t * (2 - t)); top = np.where(D <= 1, np.minimum(S, H) - .004, S + thick * (1 + .35 * fbm(X * 4, Y * 4, 78)) * t); idx = np.full(X.shape, -1); idx[on] = np.arange(on.sum()); q = lambda A: np.stack([A[:-1, :-1], A[:-1, 1:], A[1:, 1:], A[1:, :-1]], -1); I, HH = q(idx), q(H); ok = (I >= 0).all(-1) & (HH.max(-1) - HH.min(-1) < .034); F = I[ok]; T = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]]); V = np.stack([X[on], Y[on], top[on]], -1)
    if not len(T): return
    # Crumbs of a few cells are left out.
    lab = np.arange(len(V))
    while True:
        low = lab[T].min(1); new = lab.copy(); np.minimum.at(new, T.ravel(), np.repeat(low, 3)); new = new[new]
        if (new == lab).all(): break
        lab = new
    size = np.bincount(lab[T[:, 0]], minlength=len(V)); T = T[size[lab[T[:, 0]]] >= least * 2]
    # The edge follows the grid in little steps: run it smooth, then tuck it into what it lies on.
    E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]); key = E[:, 0] * len(V) + E[:, 1]; rim = E[~np.isin(key, E[:, 1] * len(V) + E[:, 0])]; B = np.zeros(len(V), bool); B[rim] = True
    for it in range(10):
        s_, c_ = np.zeros_like(V), np.zeros(len(V)); np.add.at(s_, rim[:, 0], V[rim[:, 1]]); np.add.at(s_, rim[:, 1], V[rim[:, 0]]); np.add.at(c_, rim.ravel(), 1); V[B] = .45 * V[B] + .55 * s_[B] / c_[B][:, None]
        s_, c_ = np.zeros_like(V), np.zeros(len(V)); np.add.at(s_, E[:, 0], V[E[:, 1]]); np.add.at(s_, E[:, 1], V[E[:, 0]]); np.add.at(c_, E.ravel(), 1); I_ = (c_ > 0) & ~B; V[I_] = .7 * V[I_] + .3 * s_[I_] / c_[I_][:, None]
    V[B, 2] -= .003; used, inv = np.unique(T, return_inverse=True); V, T = V[used], inv.reshape(-1, 3); k.roofs.append((V, T, np.tile([.8, .82, .86], (len(V), 1)), np.tile([1., 0, 0, 0], (len(V), 1)))); print('snowfall', len(T), 'triangles', flush=True)
    if k.w is not None: k.solid.add(V, T, V[:, :2], (1, 1, 1))
