"""What regions build with. Every function takes metres in the frame of frame.py (x right, y away, z up).
`hit` says how tyres feel a shape: 'solid' stands on the ground and fills everything below it, 'deck' has
room underneath (bridges, roofs, lintels: things you can drive over and under), None is only seen.
Up to four levels can lie over each other; a gap lower than 13 cm counts as closed."""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__)))); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import frame as C
from frame import *
HERO = .24  # rocks from this size up get their own baked light; smaller ones are drawn as copies
# Plants, by their height: ferns, anthurium, calathea, weeds, nettles, periwinkle, a leafy shrub, two dry bushes, moss cushion, ball of leaves for tree crowns, hanging vine.
PLANTS = 'fern_a fern_b anth_a anth_b cala weed nettle peri shrub dry_a dry_b moss crown vine'.split()
# Surfaces for box, rod and the rest. Others: any texture set in SRC/t by its name, e.g. 'clay_roof_tiles_02', and 'paint:NAME' for a picture that regions/<region>_paint.py draws.
PLAIN = {'black': (.018, .018, .019), 'white': (.7, .7, .68), 'rope': (.3, .24, .15), 'red': (.45, .05, .035), 'yellow': (.7, .45, .05), 'green': (.08, .2, .07), 'blue': (.05, .12, .3), 'steel': (.45, .46, .48), 'rust': (.22, .09, .04)}
WOVEN = {'stone': 'worn_rock_natural_01', 'plank': 'weathered_brown_planks', 'bark': 'bark_willow', 'stick': 'bark_willow', 'rockrod': 'rock_boulder_dry', 'iron': 'corrugated_iron', 'cloth': 'dirty_carpet'}
GLOW = {'lamp': ((1, .84, .62), 60), 'bulb': ((1, .7, .36), 24), 'fairy_r': ((1, .06, .03), 14), 'fairy_b': ((.08, .2, 1), 14), 'fire': ((1, .32, .06), 30)}

class Bag:
    def __init__(s): s.v, s.t, s.u, s.c, s.n = [], [], [], [], 0
    def add(s, v, t, u, c):
        v = np.asarray(v, float).reshape(-1, 3); s.v.append(v); s.t.append(np.asarray(t, int).reshape(-1, 3) + s.n); s.u.append(np.asarray(u, float).reshape(-1, 2)); s.c.append(np.broadcast_to(np.asarray(c, float), (len(v), 3))); s.n += len(v)
    def get(s): return (np.concatenate(s.v), np.concatenate(s.t), np.concatenate(s.u), np.concatenate(s.c)) if s.v else (np.zeros((0, 3)), np.zeros((0, 3), int), np.zeros((0, 2)), np.zeros((0, 3)))
def frame(d, roll=0.):
    z = Vector(d).normalized(); x = Vector((0, 0, 1)).cross(z); x = x.normalized() if x.length > 1e-4 else Vector((1, 0, 0)); y = z.cross(x); c, s = math.cos(roll), math.sin(roll); return np.array(x * c + y * s), np.array(y * c - x * s), np.array(z)

class Kit:
    def __init__(k, world, seed=5):
        k.w, k.rnd = world, np.random.default_rng(seed); k.bags, k.solid, k.deck = {}, Bag(), Bag(); k.roofs, k.rocks, k.small, k.greens, k.lights, k.roads, k.props = [], [], {}, {}, [], [], []; k.scans = {}; k.region = ''
    # ---- Asking about the ground -------------------------------------------------------------------
    def ground(k, x, y):
        """Height of the bare ground."""
        H = k.w.h; i, j = (x - C.X0) / C.CELL, (y - C.Y0) / C.CELL; a, b = int(np.clip(i, 0, C.W - 2)), int(np.clip(j, 0, C.D - 2)); f, g = np.clip(i - a, 0, 1), np.clip(j - b, 0, 1); return float(mix(mix(H[b, a], H[b, a + 1], f), mix(H[b + 1, a], H[b + 1, a + 1], f), g))
    def at(k, field, x, y): return getattr(k.w, field)[int(np.clip(round((y - C.Y0) / C.CELL), 0, C.D - 1)), int(np.clip(round((x - C.X0) / C.CELL), 0, C.W - 1))]
    def off(k, x, y, pts): return float(along(pts, np.array([x]), np.array([y]))[0][0])
    # ---- Shapes ----------------------------------------------------------------------------------------
    def put(k, mat, v, t, u, c=(1, 1, 1), hit=None):
        """Any triangles: corners, triangles (seen from the side where they run anticlockwise), texture spots, tint."""
        if mat != 'none': k.bags.setdefault(mat, Bag()).add(v, t, u, c)
        if hit: (k.solid if hit == 'solid' else k.deck).add(v, t, u, c)
    def box(k, c, half, mat, yaw=0., pitch=0., roll=0., tint=(1, 1, 1), m=.5, hit=None, grid=0, faces='xXyYzZ'):
        """A box round c with half sizes. m: metres one repeat of the texture covers. grid: cuts big faces up so they catch baked light. mat 'none' is felt but not seen."""
        R = np.array(Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(pitch, 3, 'X') @ Matrix.Rotation(roll, 3, 'Y')); V, T, U = [], [], []; off = k.rnd.uniform(0, 1, 2); n = 0
        for ax in range(3):
            for sg in (-1, 1):
                if ('xyz'[ax].upper() if sg > 0 else 'xyz'[ax]) not in faces: continue
                a, b = [i for i in range(3) if i != ax]; na, nb = (max(1, round(2 * half[a] / grid)), max(1, round(2 * half[b] / grid))) if grid else (1, 1)
                if half[a] > half[b]: a, b, na, nb = b, a, nb, na
                g = np.array([[i / na * 2 - 1, j / nb * 2 - 1] for j in range(nb + 1) for i in range(na + 1)]); p = np.zeros((len(g), 3)); p[:, ax] = sg; p[:, a], p[:, b] = g[:, 0], g[:, 1]; p *= half
                q = np.array([[j * (na + 1) + i, j * (na + 1) + i + 1, (j + 1) * (na + 1) + i + 1, (j + 1) * (na + 1) + i] for j in range(nb) for i in range(na)]); e1, e2 = np.zeros(3), np.zeros(3); e1[a] = 1; e2[b] = 1
                if np.cross(e1, e2)[ax] * sg < 0: q = q[:, ::-1]
                V.append(p); T.append(np.concatenate([q[:, [0, 1, 2]], q[:, [0, 2, 3]]]) + n); U.append(p[:, [a, b]] / m + off); n += len(p)
        k.put(mat, np.concatenate(V) @ R.T + np.array(c), np.concatenate(T), np.concatenate(U), tint, hit)
    def rod(k, a, b, r, mat, r2=None, n=7, tint=(1, 1, 1), m=.25, hit=None, rough=0.):
        """A round bar from a to b, radius r to r2, n sides. rough bends it like a branch (metres)."""
        a, b = np.array(a, float), np.array(b, float); r2 = r if r2 is None else r2; x, y, z = frame(b - a); L = np.linalg.norm(b - a); K = max(2, int(L / .05) + 1) if rough else 2; V, T, U = [], [], []; off = k.rnd.uniform(0, 1)
        for j in range(K):
            f = j / (K - 1); bend = (x * math.sin(f * 5 + off * 6) + y * math.sin(f * 7 + off * 9)) * rough * math.sin(f * PI)
            for i in range(n + 1): w = i / n * 2 * PI; V.append(a + z * L * f + bend + (x * math.cos(w) + y * math.sin(w)) * mix(r, r2, f) * (1 + (.12 * math.sin(i % n * 2.3 + j * 1.7) if rough else 0))); U.append((i / n * max(1, round(2 * PI * r / m)), L * f / m + off))
        for j in range(K - 1):
            for i in range(n): p = j * (n + 1) + i; T += [[p, p + 1, p + n + 2], [p, p + n + 2, p + n + 1]]
        for j, s in ((0, 1), (K - 1, -1)):
            o = len(V); V += [V[j * (n + 1) + i] for i in range(n)]; U += [(.5 + .4 * math.cos(i / n * 2 * PI), .5 + .4 * math.sin(i / n * 2 * PI)) for i in range(n)]; T += [[o, o + i + 1, o + i][::s] for i in range(1, n - 1)]
        k.put(mat, V, T, U, tint, hit)
    def pipe(k, pts, r, mat, n=7, tint=(1, 1, 1), hit=None, taper=1.):
        """A bent bar through points: roots, cables, rails, creepers."""
        N = len(pts) - 1; [k.rod(a, b, r * mix(1, taper, i / N), mat, r * mix(1, taper, (i + 1) / N), n, tint, .25, hit) for i, (a, b) in enumerate(zip(pts, pts[1:]))]
    def sheet(k, p, nu, nv, mat, tint=(1, 1, 1), m=1., hit=None, fit=False):
        """A flat quad p0 p1 p2 p3 (anticlockwise as seen) cut into nu x nv. fit: the picture covers it once."""
        p = [np.array(x, float) for x in p]; V = [mix(mix(p[0], p[1], i / nu), mix(p[3], p[2], i / nu), j / nv) for j in range(nv + 1) for i in range(nu + 1)]; T = [t for j in range(nv) for i in range(nu) for q in (j * (nu + 1) + i,) for t in ([q, q + 1, q + nu + 2], [q, q + nu + 2, q + nu + 1])]; lu, lv = (1, 1) if fit else (np.linalg.norm(p[1] - p[0]) / m, np.linalg.norm(p[3] - p[0]) / m); k.put(mat, V, T, [(i / nu * lu, j / nv * lv) for j in range(nv + 1) for i in range(nu + 1)], tint, hit)
    # ---- Rock ------------------------------------------------------------------------------------------------
    def roof(k, line, half, thick, tone=GREY, mossy=.3, step=.025, spread=0., gravel=.4):
        """A natural slab along a line (x, y, height of its top): an arch, a cave roof, a rock bridge. Drivable on top, open below."""
        seed = int(k.rnd.integers(1000)); P = np.array(line); x0, y0 = P[:, :2].min(0) - half * 1.5 - .05; x1, y1 = P[:, :2].max(0) + half * 1.5 + .05; X, Y = np.meshgrid(np.arange(x0, x1, step), np.arange(y0, y1, step)); d, v = along(line, X, Y)
        nn = fbm(X * 5, Y * 5, seed); w = half * (1 + .22 * nn); inn = d < w + .5 * step; e = np.clip(d / w, 0, 1); top = v + .005 * fbm(X * 9, Y * 9, seed + 1) - .05 * smooth(.72, 1.05, e) + spread * nn * smooth(.5, .8, e); bot = v - thick * np.sqrt(np.clip(1.02 - e ** 2.6, .02, 1)) + .02 * nn
        c = np.array(tone) * (1 + .35 * fbm(X * 8, Y * 8, seed + 2))[..., None]; m = np.zeros((*X.shape, 4)); m[..., 3] = mossy * smooth(0, .5, fbm(X * 4, Y * 4, seed + 3)) * smooth(.45, .7, e); m[..., 2] = gravel * smooth(.6, .3, e); k.shell(X, Y, inn, top, np.minimum(bot, top - .012), c, m)
    def shell(k, X, Y, inn, top, bot, c, m):
        """A closed skin over the cells `inn` of a grid: heights of its top and bottom, colour and cover of its top."""
        n = np.full(X.shape, -1); n[inn] = np.arange(inn.sum()); N = int(inn.sum())
        if N < 4: return
        V = np.concatenate([np.stack([X[inn], Y[inn], z[inn]], -1) for z in (top, bot)]); A, B, Cc, D = n[:-1, :-1], n[:-1, 1:], n[1:, 1:], n[1:, :-1]; q = (A >= 0) & (B >= 0) & (Cc >= 0) & (D >= 0)
        if not q.any(): return
        t = np.concatenate([np.stack([A[q], B[q], Cc[q]], -1), np.stack([A[q], Cc[q], D[q]], -1)]); T = np.concatenate([t, t[:, ::-1] + N]); e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); key = e[:, 0] * (N + 1) + e[:, 1]; back = e[:, 1] * (N + 1) + e[:, 0]; rim = e[~np.isin(key, back)]; T = np.concatenate([T, np.stack([rim[:, 1], rim[:, 0], rim[:, 0] + N], -1), np.stack([rim[:, 1], rim[:, 0] + N, rim[:, 1] + N], -1)])
        used, inv = np.unique(T, return_inverse=True); C_ = np.clip(np.concatenate([c[inn], c[inn] * .85]), .03, 1); M = np.concatenate([m[inn], np.zeros((N, 4))]); V, T, C_, M = V[used], inv.reshape(-1, 3), C_[used], M[used]; k.roofs.append((V, T, C_, M)); k.deck.add(V, T, V[:, :2], C_)
    def scan(k, name):
        if name not in k.scans:
            src, part, tris = ROCKS[name]; ms = sorted(load_model(src), key=lambda o: o.name); o = ms[part]
            for m in ms:
                if m != o: bpy.data.objects.remove(m)
            d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tris / len(o.data.polygons)); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); bpy.data.objects.remove(o); v = np.array([p.co for p in me.vertices]); me.transform(Matrix.Translation(-Vector((v.min(0) + v.max(0)) / 2)))
            for p in me.polygons: p.use_smooth = True
            k.scans[name] = (me, v.max(0) - v.min(0))
        return k.scans[name]
    def rock(k, name, x, y, size, top, rot=None, tilt=(0., 0.), tone=(1, 1, 1), z=None):
        """A scanned rock (ROCKS). size: its longest side. top: how high it stands above the ground there; at least a
        sixth of it is buried. z: height of the ground to stand on instead, e.g. on a deck."""
        if z is None and top > .03:
            for _ in range(20):  # steps aside for the trunk trails
                d = k.at('trunk', x, y)
                if d >= C.TRUNK_W * .8 + size * .4: break
                gx, gy = k.at('trunk', x + .03, y) - k.at('trunk', x - .03, y), k.at('trunk', x, y + .03) - k.at('trunk', x, y - .03); l = max(math.hypot(gx, gy), 1e-6); x += gx / l * .02; y += gy / l * .02
        rot = k.rnd.uniform(0, 6.3) if rot is None else rot; me, dim = k.scan(name); s = size / max(dim); R = Matrix.Rotation(rot, 4, 'Z') @ Matrix.Rotation(tilt[0], 4, 'X') @ Matrix.Rotation(tilt[1], 4, 'Y') @ Matrix.Scale(s, 4); q = np.array([v.co for v in me.vertices]) @ np.array(R)[:3, :3].T; hi = q[:, 2].max(); g = k.ground(x, y) if z is None else z
        if z is None: low = min(k.ground(x + a, y + b) for a, b in q[::max(1, len(q) // 40), :2]) - g; top = min(top, low + (hi - q[:, 2].min()) * .84)
        o = bpy.data.objects.new(name, me); o.matrix_world = Matrix.Translation((x, y, g + top - hi)) @ R; o['tone'] = tone; o['name'] = name; bpy.context.collection.objects.link(o); (k.rocks if size >= HERO else k.small.setdefault(name, [])).append(o)
    def scatter(k, n, where, kinds, size, top, gap=.7, tone=(1, 1, 1), clear=(), steep=.9, trunk=True):
        """Strews up to n rocks over the box where = (x0, x1, y0, y1). size and top are ranges. gap: 1 keeps them from
        touching. clear: [(line, half width), ...] to keep free. trunk: keeps the trunk trails free (stones under 3 cm high are fine there)."""
        x0, x1, y0, y1 = where; done = []; rnd = k.rnd
        for _ in range(n * 30):
            if len(done) >= n: break
            x, y, s = rnd.uniform(x0, x1), rnd.uniform(y0, y1), rnd.uniform(*size)
            if not (C.X0 < x < C.X1 and C.Y0 < y < C.Y1) or k.at('road', x, y) < s * .5 or k.at('steep', x, y) > steep or (trunk and k.at('trunk', x, y) < C.TRUNK_W * .8 + s * .4) or any(k.off(x, y, p) < w + s * .4 for p, w in clear) or any(math.hypot(x - a, y - b) < gap * (s + c) / 2 for a, b, c in done): continue
            done.append((x, y, s)); k.rock(kinds[rnd.integers(len(kinds))], x, y, s, rnd.uniform(*top), None, (rnd.uniform(-.2, .2), rnd.uniform(-.2, .2)), tone)
    # ---- Ways -------------------------------------------------------------------------------------------------
    def _run(k, line): P = np.array(line, float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; return P, L, lambda s: np.array([np.interp(s, L, P[:, c]) for c in range(3)])
    def deckway(k, line, half, over=.004, ribs=0.):
        """What tyres feel of a bridge, unseen: a smooth strip `over` the line. Every bridge needs one. ribs: height of rungs."""
        P, L, at = k._run(line); n = max(2, int(L[-1] / .02)); V, T = [], []
        for i in range(n + 1): s = L[-1] * i / n; p = at(s); j = min(np.searchsorted(L, s, 'right'), len(P) - 1); d = P[j] - P[j - 1]; o = np.array([-d[1], d[0], 0]) / max(math.hypot(d[0], d[1]), 1e-6) * half; z = np.array([0, 0, over + (ribs if i % 2 else 0)]); V += [p - o + z, p + o + z, p - o - [0, 0, .02], p + o - [0, 0, .02]]
        for i in range(n): a = i * 4; T += [[a, a + 4, a + 5], [a, a + 5, a + 1], [a + 2, a + 3, a + 7], [a + 2, a + 7, a + 6]]
        k.deck.add(V, T, np.zeros((len(V), 2)), (1, 1, 1))
    def sag(k, a, b, dip=.02, n=14): return [tuple(mix(np.array(a, float), np.array(b, float), t) - [0, 0, dip * math.sin(PI * t)]) for t in np.linspace(0, 1, n)]
    def bridge(k, line, half=.09, kind='twig', rail=True, tint=(1, .9, .78)):
        """A whole bridge along points (use sag for a hanging one): 'twig' round sticks, 'plank' sawn boards. Rails of posts and rope on both sides."""
        P, L, at = k._run(line); rnd = k.rnd; gap = .019 if kind == 'twig' else .031
        for s in np.arange(0, L[-1], gap):
            p = at(s); d = at(min(s + .02, L[-1])) - at(max(s - .02, 0)); d /= np.linalg.norm(d); o = np.array([-d[1], d[0], 0]) / max(math.hypot(d[0], d[1]), 1e-6); w = half + rnd.uniform(0, .02); t = np.array(tint) * rnd.uniform(.65, 1.12)
            if kind == 'twig': r = .0055 * rnd.uniform(.75, 1.1); a = d * rnd.uniform(-.004, .004); k.rod(p - o * w - a - [0, 0, r], p + o * w + a - [0, 0, r], r, 'stick', None, 5, t, .12)
            else: k.box(p - [0, 0, .004], (.0135, w, .004), 'plank', math.atan2(d[1], d[0]) + rnd.uniform(-.03, .03), 0, -math.asin(np.clip(d[2], -1, 1)), t, .3)
        def side(f, z): return [tuple(at(L[-1] * i / 12) + np.array([-(e := at(min(L[-1] * i / 12 + .02, L[-1])) - at(max(L[-1] * i / 12 - .02, 0)))[1], e[0], 0]) / max(math.hypot(e[0], e[1]), 1e-6) * f + [0, 0, z]) for i in range(13)]
        for s in (-1, 1):
            k.pipe(side(s * half * .8, -.016), .006, 'stick', 5, (.6, .5, .4))
            if rail:
                n = max(1, int(L[-1] / .16)); Q = []
                for i in range(n + 1): p = at(L[-1] * i / n); e = at(min(L[-1] * i / n + .02, L[-1])) - at(max(L[-1] * i / n - .02, 0)); q = p + np.array([-e[1], e[0], 0]) / max(math.hypot(e[0], e[1]), 1e-6) * s * (half + .012); t = q + [0, 0, .055 + .012 * (-1) ** i]; k.rod(q - [0, 0, .015], t, .003, 'stick', None, 5, (.7, .6, .5), .1); Q.append(t)
                k.pipe(Q, .0022, 'rope', 4)
        k.deckway(line, half)
    def ladder(k, a, b, half=.085):
        """A steel ladder lying on a slope, to climb (up to 40 degrees)."""
        a, b = np.array(a, float), np.array(b, float); d = b - a; o = np.array([-d[1], d[0], 0]) / math.hypot(d[0], d[1]); [k.rod(a + o * s * (half - .01) + [0, 0, .004], b + o * s * (half - .01) + [0, 0, .004], .006, 'rust', None, 6) for s in (-1, 1)]; [k.rod(p - o * (half - .005) + [0, 0, .004], p + o * (half - .005) + [0, 0, .004], .0045, 'rust', None, 5) for f in np.arange(.01, 1, .026 / np.linalg.norm(d)) for p in (mix(a, b, f),)]; k.deckway([tuple(a), tuple(b)], half, .007, -.004)
    def logs(k, a, b, r=.02, half=.08, n=5, tone=(.75, .6, .45)):
        """Logs side by side from a to b: a ramp or a bridge. a and b are on top of them."""
        a, b = np.array(a, float), np.array(b, float); d = b - a; o = np.array([-d[1], d[0], 0]) / math.hypot(d[0], d[1]); u = d / np.linalg.norm(d)
        for i in range(n): f = i / (n - 1) * 2 - 1 if n > 1 else 0; k.rod(a - u * .05 + o * half * f - [0, 0, r], b + u * .05 + o * half * f - [0, 0, r], r * k.rnd.uniform(.92, 1.08), 'bark', None, 10, np.array(tone) * k.rnd.uniform(.8, 1.15), .3, None, .004)
        k.deckway([tuple(a), tuple(b)], half + r * .8, 0.)
    def road(k, pts, half, kind='road', z=.004):
        """The tarmac itself along points (after w.pave): 'road' with dashes and white edges, 'curb' red and white stripes, 'plain'. The picture repeats every 0.6 m."""
        P, L, at = k._run([(*p[:2], p[2] if len(p) > 2 else 0) for p in pts]); n = max(2, int(L[-1] / .04)); V, U, T = [], [], []
        for i in range(n + 1): s = L[-1] * i / n; p = at(s); e = at(min(s + .03, L[-1])) - at(max(s - .03, 0)); o = np.array([-e[1], e[0], 0]) / math.hypot(e[0], e[1]) * half; [(V.append(p - o + o * 2 * q / 4 + [0, 0, z]), U.append((q / 4, s / .6))) for q in range(5)]
        for i in range(n): [T.extend([[a, a + 6, a + 5], [a, a + 1, a + 6]]) for q in range(4) for a in (i * 5 + q,)]
        T = [t[::-1] for t in T]; k.put(kind, V, T, U, (1, 1, 1), 'solid')
    def pad(k, x, y, a, b, z=0., mat='plain'):
        """An oval of tarmac (after w.pave_oval). mat may be a 'paint:' picture that covers it once."""
        V, U, T = [(x, y, z + .004)], [(.5, .5)], []; N = 72
        for r in range(1, 9):
            for i in range(N): c, s = math.cos(i / N * 2 * PI) * r / 8, math.sin(i / N * 2 * PI) * r / 8; V.append((x + a * c, y + b * s, z + .004)); U.append((.5 + c / 2, .5 + s / 2))
        for i in range(N): T.append([0, 1 + i, 1 + (i + 1) % N])
        for r in range(7):
            for i in range(N): p, q = 1 + r * N + i, 1 + r * N + (i + 1) % N; T += [[p, p + N, q + N], [p, q + N, q]]
        k.put(mat, V, T, U, (1, 1, 1), 'solid')
    def light(k, p, at, watts=6, color=(1, .8, .55), angle=1.4):
        """A lamp whose light is baked in: from p towards at. 3 W makes a pool of light in a cave, 30 W is a stage spot."""
        k.lights.append((tuple(p), tuple(at), watts, color, angle))
    def bulb(k, p, r=.008, mat='bulb'): k.rod(np.array(p) - [0, 0, r], np.array(p) + [0, 0, r], r, mat, r * .7, 7)
    # ---- Buildings and props --------------------------------------------------------------------------------
    def stone(k, c, half, yaw=0., tint=(.95, .74, .45), hit='solid', j=.03):
        """A hewn block, a little askew."""
        k.box(c, half, 'stone', yaw + k.rnd.uniform(-j, j), k.rnd.uniform(-j, j) * .6, k.rnd.uniform(-j, j) * .6, np.array(tint) * k.rnd.uniform(.68, 1.08), .45, hit)
    def shack(k, x, y, yaw, w=.17, d=.13, h=.2, z=None, roofmat='iron', stilts=0.):
        """A plank hut with a pitched roof, half width w, half depth d, wall height h; z of its floor, or on stilts above the ground."""
        rnd = k.rnd; base = k.ground(x, y); z = (base if z is None else z) + stilts; c, s = math.cos(yaw), math.sin(yaw); P = lambda a, b, e: (x + c * a - s * b, y + s * a + c * b, z + e); tone = lambda: np.array([.75, .7, .62]) * rnd.uniform(.6, 1.1)
        for sg in (-1, 1):
            n = int(2 * w / .022)
            for i in range(n):
                a = -w + (i + .5) * 2 * w / n
                if sg < 0 and abs(a - .03) < .05: continue
                k.box(P(a, sg * d, h / 2), (w / n * .9, .004, h / 2 + rnd.uniform(-.004, .004)), 'plank', yaw, tint=tone())
            n = int(2 * d / .022)
            for i in range(n): b = -d + (i + .5) * 2 * d / n; k.box(P(sg * w, b, h / 2 + .03 * (1 - abs(b) / d)), (.004, d / n * .9, h / 2 + .05 * (1 - abs(b) / d)), 'plank', yaw, tint=tone())
            sl = math.atan2(.085, d); k.box(P(0, sg * (d + .02) / 2, h + .05), (w + .03, (d + .035) / 2 / math.cos(sl), .004), roofmat, yaw, -sg * sl, tint=(.8, .55, .42) if roofmat == 'iron' else (.7, .6, .45), m=.22)
        hit = 'deck' if stilts > .12 else 'solid'; k.box(P(0, 0, .004), (w, d, .006), 'plank', yaw); k.box(P(0, 0, h * .4), (w * .98, d * .98, h * .4), 'black', yaw, tint=(.2, .2, .2), faces='xXY'); k.box(P(0, 0, h / 2), (w, d, h / 2), 'none', yaw, hit=hit)
        if stilts: [k.rod((*P(a * w * .9, b * d * .9, 0)[:2], k.ground(*P(a * w * .9, b * d * .9, 0)[:2]) - .03), P(a * w * .9, b * d * .9, 0), .008, 'stick', None, 6, (.6, .5, .4), .15, 'solid') for a in (-1, 1) for b in (-1, 1)]
    def branch(k, p, d, r, L, n, tint=(.45, .36, .3)):
        """A dead tree or branch that forks n times: from p in direction d, first piece L long and r thick. Returns its tips, for crowns."""
        p, d = np.array(p, float), np.array(d, float) / np.linalg.norm(d); q = p + d * L; k.rod(p, q, r, 'bark', r * .7, 7, tint, .2, 'solid' if r > .01 and d[2] > .7 else None, .004)
        return [tuple(q)] if not n else [t for _ in range(3 if n > 1 else 2) for t in k.branch(q, d + k.rnd.normal(0, .5, 3) + [0, 0, .12], r * .62, L * k.rnd.uniform(.6, .85), n - 1, tint)]
    def model(k, name, x, y, size, yaw=0., z=None, tris=3000, part=None, hit='solid', tilt=(0., 0.), tint=(1, 1, 1)):
        """Any other scan in SRC/m as a prop, scaled so that its longest side is `size`: Barrel_01, wooden_crate_02, street_lamp_01, dead_tree_trunk, fir_tree_01 ... Each new scan costs about 0.4 MB of pictures. hit: 'solid', 'deck' or None."""
        key = (name, part, tris)
        if key not in k.scans:
            ms = [o for o in sorted(load_model(name), key=lambda o: o.name)]; keep = [o for o in ms if part is None or part in o.name]; total = sum(len(o.data.polygons) for o in keep); lo, hi = np.min([np.array([v.co for v in o.data.vertices]).min(0) for o in keep], 0), np.max([np.array([v.co for v in o.data.vertices]).max(0) for o in keep], 0); L = []
            for o in ms:
                if o in keep: d = o.modifiers.new('d', 'DECIMATE'); d.ratio = min(1, tris / total); me = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); me.transform(Matrix.Translation((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2]))); L.append(me)
                bpy.data.objects.remove(o)
            k.scans[key] = (L, hi - lo)
        L, dim = k.scans[key]; M = Matrix.Translation((x, y, k.ground(x, y) if z is None else z)) @ Matrix.Rotation(yaw, 4, 'Z') @ Matrix.Rotation(tilt[0], 4, 'X') @ Matrix.Rotation(tilt[1], 4, 'Y') @ Matrix.Scale(size / max(dim), 4)
        for me in L: o = bpy.data.objects.new(name, me); o.matrix_world = M; o['tone'] = tint; o['hit'] = hit or ''; bpy.context.collection.objects.link(o); k.props.append(o)
    # ---- Plants ------------------------------------------------------------------------------------------------
    def plant(k, kind, x, y, size, z=None, lean=.12, hue=(1, 1, 1)):
        """One plant of PLANTS, `size` tall. hue multiplies its colour: (1.6, 1.25, .85) is dry, (.8, 1.5, .5) fresh."""
        r = k.rnd; k.greens.setdefault(kind, []).append((x, y, k.ground(x, y) - .004 if z is None else z, r.uniform(0, 6.28), size * r.uniform(.85, 1.15), r.uniform(-lean, lean), r.uniform(-lean, lean), *(np.array(hue) * r.uniform(.85, 1.15))))
    def strew(k, kind, n, where, size, gap=.06, clear=(), hue=(1, 1, 1), on=None, steep=1.1, wet=False, trunk=.04):
        """Up to n plants over a box, away from water, roads, trails and `clear` lines. on: a field (or 1 - field with '-field') that makes them likelier, e.g. 'moss'."""
        x0, x1, y0, y1 = where; done = []; r = k.rnd
        for _ in range(n * 12):
            if len(done) >= n: break
            x, y = r.uniform(x0, x1), r.uniform(y0, y1)
            if not (C.X0 < x < C.X1 and C.Y0 < y < C.Y1) or k.at('steep', x, y) > steep or k.at('road', x, y) < .03 or k.at('trunk', x, y) < C.TRUNK_W + trunk or (not wet and k.at('level', x, y) > k.at('h', x, y)) or any(k.off(x, y, p) < w for p, w in clear) or any(abs(x - a) < gap and abs(y - b) < gap for a, b in done): continue
            if on: f = k.at(on.lstrip('-'), x, y); f = 1 - f if on[0] == '-' else f
            if on and r.random() > f: continue
            done.append((x, y)); k.plant(kind, x, y, r.uniform(*size), hue=hue)
    def crown(k, x, y, z, r, n=8, hue=(1, 1, .75)):
        """A tree's leaves: n balls round a point."""
        for _ in range(n): k.plant('crown', x + k.rnd.normal(0, r * .7), y + k.rnd.normal(0, r * .7), r * k.rnd.uniform(.5, .85), z + k.rnd.normal(0, r * .3), .3, hue)
    def hang(k, x, y, z, n, w, L=(.08, .2), hue=(1, 1, .75)):
        """n vines hanging from height z, spread w to both sides, L long."""
        for _ in range(n): k.plant('vine', x + k.rnd.uniform(-w, w), y + k.rnd.uniform(-.03, .03), k.rnd.uniform(*L), z, .06, hue)
