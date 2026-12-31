"""Turns scanned trees into light ones: thinned wood, a share of the scan's own leaves with each one
flattened to a quad, and collision shapes fitted to the same trunk and leaves."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from common import *

# name: (scan, mesh name part, wood faces, leaves kept, how much bigger to make up for the rest, crown balls, scale)
TREES = {
    'broad': ('jacaranda_tree', '', 9000, 13000, 1.95, 90, .8),
    'light': ('tree_small_02', '', 6000, 9500, 1.6, 48, 2.0),
    'old': ('island_tree_02', '', 7000, 9500, 1.6, 44, 1.6),
    'bush_a': ('searsia_lucida', '_a_', 1500, 3000, 1.3, 14, 1.0),
    'bush_b': ('searsia_lucida', '_c_', 1200, 2400, 1.25, 12, 1.0),
}
info = {}
os.makedirs(f"{OUT}/raw", exist_ok=True)

if __name__ == "__main__":
  for name in (sys.argv[sys.argv.index('--') + 1:] or TREES):
      scan, part, wood_n, keep_n, bigger, balls, scale = TREES[name]
      reset(); o = next(x for x in load_model(scan) if part in x.name)
      mats = [s.material for s in o.material_slots]
      v, t, mi, uv = arrays(o.data); bpy.data.objects.remove(o)
      base = v[v[:, 2] < v[:, 2].min() + .25]; v = v - np.array([base[:, 0].mean(), base[:, 1].mean(), 0])
      leaf = np.array(['leaves' in m.name for m in mats])[mi]
      lv, lt, luv = subset(v, t, uv, leaf); isl = islands(len(lv), lt); n = isl.max() + 1
      cen = np.stack([np.bincount(isl, lv[lt].mean(1)[:, i], n) for i in range(3)], 1) / np.bincount(isl, minlength=n)[:, None]
      e = lv[lt]; area = np.bincount(isl, np.linalg.norm(np.cross(e[:, 1] - e[:, 0], e[:, 2] - e[:, 0]), axis=1) / 2, n)
      print('TREE', name, 'leaves', n, 'leaf faces', len(lt), 'area', area.sum(), 'box', v.min(0), v.max(0), flush=True)
      r = np.random.default_rng(5)
      # The flat piece that fits each leaf best: position as a straight-line function of its texture spot.
      who = np.repeat(isl, 3); X = np.c_[luv.reshape(-1, 2), np.ones(len(who))].astype(np.float64); Y = lv[lt].reshape(-1, 3).astype(np.float64)
      add = lambda w: np.bincount(who, w, n)
      NN = np.stack([np.stack([add(X[:, a] * X[:, b]) for b in range(3)], 1) for a in range(3)], 1) + np.eye(3) * 1e-7; MM = np.stack([np.stack([add(X[:, a] * Y[:, b]) for b in range(3)], 1) for a in range(3)], 1)
      fitp = np.linalg.solve(NN, MM); lo = np.full((n, 2), 9.); hi = np.full((n, 2), -9.)
      for a in range(2): np.minimum.at(lo[:, a], who, X[:, a]); np.maximum.at(hi[:, a], who, X[:, a])
      ok = (area > np.percentile(area, 15)) & ((hi - lo).max(1) < .9); pick = r.choice(np.flatnonzero(ok), min(keep_n, ok.sum()), replace=False)
      # How much sky each leaf sees through the rest of the crown, by marching through a coarse grid.
      g0, g1 = cen.min(0) - .01, cen.max(0) + .01; G = 40; cell = (g1 - g0).max() / G; grid = np.zeros((G + 1,) * 3); np.add.at(grid, tuple(((cen - g0) / cell).astype(int).T), area / cell ** 2)
      sky = np.zeros(len(pick)); w = 0
      for a in range(24):
          z = (a + .5) / 24; t0 = a * 2.39996; d = np.array([math.sqrt(1 - z * z) * math.cos(t0), math.sqrt(1 - z * z) * math.sin(t0), z]); tau = 0
          for step in range(1, 26):
              q = np.floor((cen[pick] + d * cell * step - g0) / cell).astype(int); inside = ((q >= 0) & (q <= G)).all(1); q = np.clip(q, 0, G); tau = tau + grid[tuple(q.T)] * inside
          dens = .5; sky += (z + .3) * np.exp(-tau * dens); w += z + .3
      A = np.clip(.12 + .95 * (sky / w) ** .8, .12, 1); print('  open', np.percentile(A, [5, 25, 50, 75, 95]).round(2))
      mid = np.array([np.median(cen[:, 0]), np.median(cen[:, 1]), np.percentile(cen[:, 2], 30)]); ext = np.percentile(np.abs(cen - mid), 95, axis=0)
      c4 = np.array([[0, 0], [1, 0], [1, 1], [0, 0], [1, 1], [0, 1]]); u4 = lo[pick][:, None] + (hi - lo)[pick][:, None] * c4[None]
      P = np.einsum('nki,nij->nkj', np.concatenate([u4, np.ones((*u4.shape[:2], 1))], 2), fitp[pick]); m4 = P.mean(1, keepdims=True); P = m4 + (P - m4) * bigger
      nr = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]); nr /= np.maximum(np.linalg.norm(nr, axis=1, keepdims=True), 1e-9); out = (m4[:, 0] - mid) / ext; out /= np.maximum(np.linalg.norm(out, axis=1, keepdims=True), 1e-6)
      nr *= np.where((nr * (out + [0, 0, .5])).sum(1, keepdims=True) < 0, -1, 1); N = nr * .75 + out * .6 + np.array([0, 0, .35]); N /= np.linalg.norm(N, axis=1, keepdims=True)
      leaf_mat = next(m.name for m in mats if 'leaves' in m.name)
      np.savez(f'{OUT}/raw/{name}_cards.npz', P=(P.reshape(-1, 3) * scale).astype(np.float32), N=np.repeat(N, 6, 0).astype(np.float32), U=u4.reshape(-1, 2).astype(np.float32), A=np.repeat(A, 6).astype(np.float32), mat=leaf_mat)
      s = r.choice(n, min(n, 60000), replace=False); c = kmeans(cen[s], min(400, len(s) // 8))[0]; size = np.full(len(c), np.median(np.linalg.norm(cen[s][:4000] - kmeans(cen[s][:4000], 200)[0][kmeans(cen[s][:4000], 200)[1]], axis=1)))

      # Wood, thinned: big pieces first, twigs hidden by the cards are dropped.
      wood = []
      wm = [i for i, m in enumerate(mats) if 'leaves' not in m.name and 'twig' not in m.name]
      for i in wm:
          x = subset(v, t, uv, mi == i); isw = islands(len(x[0]), x[1]); ex = x[0][x[1]]
          ar = np.bincount(isw, np.linalg.norm(np.cross(ex[:, 1] - ex[:, 0], ex[:, 2] - ex[:, 0]), axis=1) / 2)
          order = np.argsort(-ar); cum = np.cumsum(ar[order]) / ar.sum(); keep = np.zeros(len(ar), bool); keep[order[:max(1, min(int((cum < .85).sum()) + 1, 160))]] = True
          x = subset(*x, keep[isw]); ob = mesh_from('w', *x, [mats[i]]); me = ob.data
          import bmesh
          bm = bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5); bm.to_mesh(me); bm.free()
          goal = wood_n / len(wm); md = ob.modifiers.new('d', 'DECIMATE'); md.ratio = min(1, goal / len(me.polygons)); bpy.context.view_layer.objects.active = ob; bpy.ops.object.modifier_apply(modifier='d')
          for p in ob.data.polygons: p.use_smooth = True
          w = arrays(ob.data); nrm = np.empty(len(ob.data.vertices) * 3, np.float32); ob.data.vertices.foreach_get('normal', nrm)
          wood.append((mats[i].name, w[0] * scale, w[1], nrm.reshape(-1, 3), w[3])); print('  wood', mats[i].name, len(x[1]), '->', len(w[1]), flush=True)
      np.savez(f'{OUT}/raw/{name}_wood.npz', names=[w[0] for w in wood], **{f'{k2}{i}': w[j] for i, w in enumerate(wood) for k2, j in (('v', 1), ('t', 2), ('n', 3), ('u', 4))})

      # Collision: balls around groups of leaf clusters, and rods along the trunk.
      from mathutils.kdtree import KDTree
      kd = KDTree(len(m4)); [kd.insert(x[0], i) for i, x in enumerate(m4)]; kd.balance(); shapes = []
      sub = m4[:, 0]; bc, ba = kmeans(sub, balls, seed=3); near = .2 / scale + np.median(np.linalg.norm(P - m4, axis=2).max(1)); empty = total = 0
      for i in range(balls):
          pts = sub[ba == i]
          if len(pts) < 12: continue
          # The biggest ball that is still mostly leaves: shrink it until little of it is open air.
          rad = np.percentile(np.linalg.norm(pts - bc[i], axis=1), 88); d = r.normal(size=(300, 3)); d *= (r.random(300) ** (1 / 3) / np.linalg.norm(d, axis=1))[:, None]
          while (air := np.mean([kd.find(bc[i] + x * rad)[2] > near for x in d])) > .06 and rad * scale > .15: rad *= .93
          if air > .3: continue
          shapes.append(['leaf', *(bc[i] * scale), rad * scale]); empty += air * rad ** 3; total += rad ** 3
      inside = np.zeros(len(sub), bool)
      for h in shapes: inside |= np.linalg.norm(sub * scale - h[1:4], axis=1) < h[4]
      print(f'  leaf balls {len(shapes)}, {empty / total:.1%} open air (over {near * scale:.2f} m from a leaf centre), {inside.mean():.1%} of the leaves inside')
      low = np.percentile(c[:, 2], 12); trunk = np.concatenate([w[1] for w in wood]) / scale; step = max(low / 5, .15); z = 0; prev = None
      from collections import defaultdict
      top = low * 1.35
      while z < top:
          ring = trunk[(trunk[:, 2] >= z) & (trunk[:, 2] < z + step)]
          if len(ring) >= 6:
              g = 1
              for g in (1, 2, 3, 4):
                  if len(ring) < g * 6: g -= 1; break
                  gc, ga = kmeans(ring, g, seed=2); rr = [np.percentile(np.linalg.norm((ring[ga == q] - gc[q])[:, :2], axis=1), 75) if (ga == q).any() else 0 for q in range(g)]
                  if max(rr) < .05 * (trunk[:, 2].max()): break
              for q in range(len(gc)):
                  if (ga == q).sum() > 3: shapes.append(['trunk', gc[q][0] * scale, gc[q][1] * scale, z * scale, (z + step) * scale, max(rr[q], .02) * scale])
          z += step
      info[name] = {'shapes': [[s[0], *[round(float(x), 3) for x in s[1:]]] for s in shapes], 'height': float(v[:, 2].max() * scale), 'spread': float(np.percentile(np.hypot(c[:, 0], c[:, 1]), 97) * scale), 'leaves': len(P)}
      json.dump(info[name], open(f'{OUT}/raw/{name}.json', 'w')); print('DONE', name, info[name]['leaves'], 'leaves', len(shapes), 'shapes', flush=True)
