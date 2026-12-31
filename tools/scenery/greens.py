"""Small plants for the crawler park, thinned out from the scans. Writes raw/greens.npz."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from common import *
KINDS = {'fern_a': ('fern_02', 'fern_02_a', 1), 'fern_b': ('fern_02', 'fern_02_d', 1), 'anth_a': ('anthurium_botany_01', 'anthurium_botany_05_e', .14), 'anth_b': ('anthurium_botany_01', 'anthurium_botany_01_c', .14), 'cala': ('calathea_orbifolia_01', 'calathea_orbifolia_01_d', .5),
         'weed': ('weed_plant_02', 'weed_plant_02_c_LOD0', .5), 'nettle': ('nettle_plant', 'nettle_plant_medium_b_LOD0', .22), 'peri': ('periwinkle_plant', 'periwinkle_plant_06_LOD0', 1), 'shrub': ('shrub_03', 'shrub_03_c', .7), 'dry_a': ('wild_rooibos_bush', 'wild_rooibos_bush_d', .9), 'dry_b': ('wild_rooibos_bush', 'wild_rooibos_bush_e', 1)}
out = {}; rnd = np.random.default_rng(3)
def take(o, ratio):
    if ratio < 1: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = ratio
    me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); v, t, _, uv = arrays(me); n = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('normal', n); return v[t].reshape(-1, 3), n.reshape(-1, 3)[t].reshape(-1, 3), uv.reshape(-1, 2)
for k, (scan, part, ratio) in KINDS.items():
    reset(); o = next(o for o in load_model(scan) if o.name == part); p, n, u = take(o, ratio); c = (p.min(0) + p.max(0)) / 2; p = p - [c[0], c[1], p[:, 2].min()]; h = p[:, 2].max(); n = n * .4 + np.c_[p[:, :2] / h, np.full(len(p), .6)]; n /= np.linalg.norm(n, axis=1, keepdims=True); out.update({f'{k}_p': p / h, f'{k}_n': n, f'{k}_u': u}); print('G', k, len(p) // 3)
reset(); blades = [take(o, 1) for o in load_model('moss_01')]
def clump(n, place):
    P, N, U = [], [], []
    for i in range(n):
        at, d, s = place(i); p, q, u = blades[rnd.integers(len(blades))]; p = p - [*(p.min(0) + p.max(0))[:2] / 2, p[:, 2].min()]; p = p / np.ptp(p[:, 2]); d = Vector(d).normalized(); R = np.array((Vector((0, 0, 1)).rotation_difference(d) @ Matrix.Rotation(rnd.uniform(0, 6.3), 3, 'Z').to_quaternion()).to_matrix()); P.append(p * s @ R.T + at); N.append(np.tile(np.array(d) * .8 + [0, 0, .3], (len(p), 1))); U.append(u)
    return np.concatenate(P), np.concatenate(N), np.concatenate(U)
def ball(i, flat=.75):
    d = rnd.normal(0, 1, 3); d /= np.linalg.norm(d); return d * [.72, .72, .72 * flat] * rnd.uniform(.75, 1.05), d + rnd.normal(0, .35, 3), rnd.uniform(.35, .55)
def cushion(i):
    d = rnd.normal(0, 1, 3); d[2] = abs(d[2]); d /= np.linalg.norm(d); return d * [.75, .75, .38], d + rnd.normal(0, .3, 3), rnd.uniform(.3, .5)
def vine(i): f = (i + rnd.uniform()) / 34; return np.array([math.sin(f * 7) * .03, math.cos(f * 5) * .03, -f]), np.array([*rnd.normal(0, 1, 2), -.6]), rnd.uniform(.1, .17) * (1.1 - f * .5)
for k, n, f in (('crown', 120, ball), ('moss', 46, cushion), ('vine', 34, vine)):
    p, q, u = clump(n, f); q /= np.linalg.norm(q, axis=1, keepdims=True); out.update({f'{k}_p': p, f'{k}_n': q, f'{k}_u': u}); print('G', k, len(p) // 3)
np.savez(f'{OUT}/raw/greens.npz', **out)
