#!/usr/bin/env python3
"""Makes the shapes with fewer triangles for a map, for the graphics setting "Shapes". From the way the Miyoo version does it.
usage: thin.py [map ...]      reads assets/sites/<map>.bin, writes native/thin/<map>_thin.bin and <map>_plants<n>.webp
Needs Python with numpy and pillow, and Node. Run it again after a map has changed.

Ground, buildings and roofs keep their corners and only get other lists of triangles, per square or piece from fine to coarse;
rocks and props the same. Plants get two forms with fewer, bigger leaves, and pictures from all sides for far away."""
import gzip, json, math, os, struct, subprocess, sys, tempfile
from pathlib import Path
import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent; SITES = HERE.parent.parent / 'assets/sites'; OUT = HERE.parent / 'thin'
# Largest errors in metres. For pieces of buildings also from where on the map itself leaves small things out, and how much light and lean count.
GROUND = (.001, .003, .010, .035)
PIECES = ((0, .0008, .012), (1, .003, .02), (2, .012, .03), (2, .02, 0), (2, .03, 0))
STONES = (.004, .018, .05, .16)      # in sizes of the thing


class Thin:
    """Collects meshes to thin out, and does them all in one run of Node."""
    def __init__(self): self.jobs, self.count = [], 0

    def add(self, pos, idx, levels, look=None):
        """levels: (share of triangles to stop at, largest error, 1 may cross seams, 3 and keeps loose pieces). `look`: what else has to stay as it is,
        per corner, as numbers that count like metres. Returns the number of its first answer."""
        wide = 0 if look is None else look.shape[1]; pos = np.asarray(pos, '<f4') if look is None else np.hstack([pos, look]).astype('<f4')
        self.jobs.append(struct.pack('<4I', len(pos), len(idx), len(levels), wide) + pos.tobytes() + np.asarray(idx, '<u4').tobytes() + b''.join(struct.pack('<2fI', *l) for l in levels))
        self.count += len(levels); return self.count - len(levels)

    def run(self):
        with tempfile.TemporaryDirectory() as d:
            Path(f'{d}/in').write_bytes(struct.pack('<I', len(self.jobs)) + b''.join(self.jobs)); subprocess.run(['node', str(HERE / 'simplify.mjs'), f'{d}/in', f'{d}/out'], check=True); a = np.fromfile(f'{d}/out', '<u4')
        r, o = [], 0
        for _ in range(self.count): r.append(a[o + 1:o + 1 + a[o]].astype(np.int64)); o += 1 + int(a[o])
        return r


def pieces(idx, n):
    """Which leaf every triangle belongs to."""
    up = np.arange(n); t = idx.reshape(-1, 3)
    while True:
        m = up[t].min(1); new = up.copy(); np.minimum.at(new, t.reshape(-1), np.repeat(m, 3)); new = new[new]
        if (new == up).all(): return up[t[:, 0]]
        up = new


def kept(coarse, fine, source, p, idx, error, least=.65):
    """A plank or a palm leaf thinner than the error folds into nothing, and wickerwork into sheets. Parts whose surface changed too much stay
    as they were one list before."""
    own = np.arange(len(p)); own[idx] = np.repeat(pieces(idx, len(p)), 3); n = len(p)
    def surface(i): t = p[i.reshape(-1, 3)]; return np.bincount(own[i[::3]], np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2, n)
    was = surface(source); now = surface(coarse); lost = ((now < was * least) | (now > was * 1.2)) & (was > error * error * .5)
    return np.concatenate([coarse[np.repeat(~lost[own[coarse[::3]]], 3)], fine[np.repeat(lost[own[fine[::3]]], 3)]])


def width(points): return math.sqrt(max(np.linalg.eigvalsh(np.cov(points.T))[1], 0)) * 3.4 if len(points) > 2 else 0


# ---- A picture of a plant from eight sides and three heights -----------------------------------------------------------------
SIDE, MORE, HEIGHTS = 128, 3, (math.radians(8), math.radians(36), math.radians(64))
def linear(a): return np.where(a <= .04045, a / 12.92, ((a + .055) / 1.055) ** 2.4)

def sprite(pos, normal, uv, tri, leaf, sun_up):
    """pos in the plant's own unit, uv in pictures, leaf an RGBA picture. Returns the sheet of 4 by 6 pictures, the middle and reach
    of the plant, and how squarely its leaves face the sun on average."""
    p = pos[tri.reshape(-1)]; mid = (p.min(0) + p.max(0)) / 2; reach = float(np.linalg.norm(p - mid, axis=1).max()) * 1.03
    # Copies stand turned every way, so a leaf gets the sun's average over all of them.
    turn = np.arange(16) * math.pi / 8; flat = math.sqrt(max(1 - sun_up ** 2, 0)); lean = np.hypot(normal[:, 0], normal[:, 2]); nl = normal[:, 1:2] * sun_up + lean[:, None] * flat * np.cos(turn)[None]
    front, through = np.maximum(nl, 0).mean(1), np.maximum(-nl, 0).mean(1); usual = float(front[tri].mean() + .25 * through[tri].mean()); bright = np.clip((front + .25 * through) / usual, .4, 1.8) ** .7 * (.62 + .5 * np.clip(pos[:, 1], 0, 1))
    n = SIDE * MORE; sheet = np.zeros((6 * SIDE, 4 * SIDE, 4), np.float32); small = np.asarray(leaf.resize((256, 256), Image.LANCZOS), np.float32) / 255; small = np.dstack([linear(small[..., :3]), small[..., 3]])
    for f in range(24):
        az, el = (f % 8) * math.pi / 4, HEIGHTS[f // 8]; to = np.array([math.cos(el) * math.sin(az), math.sin(el), math.cos(el) * math.cos(az)]); right = np.array([math.cos(az), 0, -math.sin(az)]); up = np.cross(to, right)
        q = (pos - mid) / reach; sx, sy, sz = (q @ right * .5 + .5) * n, (.5 - q @ up * .5) * n, q @ to; deep = np.full((n, n), -9., np.float32); out = np.zeros((n, n, 4), np.float32)
        for a, b, c in tri:
            x0, x1 = max(int(min(sx[a], sx[b], sx[c])), 0), min(int(max(sx[a], sx[b], sx[c])) + 2, n); y0, y1 = max(int(min(sy[a], sy[b], sy[c])), 0), min(int(max(sy[a], sy[b], sy[c])) + 2, n)
            area = (sx[b] - sx[a]) * (sy[c] - sy[a]) - (sx[c] - sx[a]) * (sy[b] - sy[a])
            if abs(area) < 1e-6 or x0 >= x1 or y0 >= y1: continue
            gx, gy = np.arange(x0, x1) + .5, (np.arange(y0, y1) + .5)[:, None]
            wb = ((gx - sx[a]) * (sy[c] - sy[a]) - (sx[c] - sx[a]) * (gy - sy[a])) / area; wc = ((sx[b] - sx[a]) * (gy - sy[a]) - (gx - sx[a]) * (sy[b] - sy[a])) / area; wa = 1 - wb - wc
            z = wa * sz[a] + wb * sz[b] + wc * sz[c]; hit = (wa >= 0) & (wb >= 0) & (wc >= 0) & (z > deep[y0:y1, x0:x1])
            if not hit.any(): continue
            wa, wb, wc = wa[hit], wb[hit], wc[hit]; u, v = (wa * uv[a, i] + wb * uv[b, i] + wc * uv[c, i] for i in (0, 1)); t = small[(v * 256).astype(int) % 256, (u * 256).astype(int) % 256]; ok = t[:, 3] >= .4
            if not ok.any(): continue
            yy, xx = np.nonzero(hit); yy, xx = yy[ok] + y0, xx[ok] + x0; deep[yy, xx] = z[hit][ok]; out[yy, xx, :3] = t[ok, :3] * (wa * bright[a] + wb * bright[b] + wc * bright[c])[ok, None]; out[yy, xx, 3] = 1
        s = out.reshape(SIDE, MORE, SIDE, MORE, 4).mean((1, 3)); y, x = f // 4 * SIDE, f % 4 * SIDE; sheet[y:y + SIDE, x:x + SIDE] = s
    # Thin blades never cover much of a dot. As much gets drawn as there is, taken where the most of it is.
    for y in range(0, 6 * SIDE, SIDE):
        for x in range(0, 4 * SIDE, SIDE):
            a = sheet[y:y + SIDE, x:x + SIDE]; share = a[..., 3].mean(); q = float(np.quantile(a[..., 3], 1 - share)); k = .42 / max(q, .05)
            if k > 1: a *= np.minimum(k, 1 / np.maximum(a[..., 3:], 1e-6))
    # Colour runs on past the edges, so that none of the dark around it shows.
    color, cover = sheet[..., :3].copy(), sheet[..., 3:].copy(); fill, w = color.copy(), cover.copy()
    for _ in range(24):
        for axis in (0, 1): fill = fill + np.roll(fill, 1, axis) + np.roll(fill, -1, axis); w = w + np.roll(w, 1, axis) + np.roll(w, -1, axis)
        q = np.maximum(w, 1e-9); known = cover > .02; fill = np.where(known, color / np.maximum(cover, 1e-6), fill / q); w = np.where(known | (w > 0), 1., 0.); fill = fill * w
    c = np.clip(np.where(cover > .02, color / np.maximum(cover, 1e-6), fill), 0, 1); c = np.where(c <= .0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - .055)
    return Image.fromarray((np.clip(np.dstack([c, cover]), 0, 1) * 255 + .5).astype(np.uint8), 'RGBA'), [*(float(v) for v in mid), reach, usual]


# ---- The ground ------------------------------------------------------------------------------------------------------------------
S = 51; LOW = {}
for i_ in range(S):
    for j_ in (i_, (S - 1) * S + i_, i_ * S, i_ * S + S - 1):
        if j_ not in LOW: LOW[j_] = S * S + len(LOW)      # the same numbers as Land.squares gives them
FULL = np.array([x for b in range(S - 1) for a in range(S - 1) for p in [b * S + a] for x in (p, p + S, p + S + 1, p, p + S + 1, p + 1)], np.int64)
LOWER = np.zeros(S * S, np.int64); LOWER[list(LOW)] = list(LOW.values())

def skirt(idx):
    """A list of ground triangles with the edge once more, 5 cm lower, which hides the cracks to its neighbours."""
    t = idx.reshape(-1, 3); e = np.concatenate([t[:, [0, 1]], t[:, [1, 2]], t[:, [2, 0]]]); have = {(a, b) for a, b in e.tolist()}; rim = [(a, b) for a, b in e.tolist() if (b, a) not in have and a in LOW and b in LOW]
    return np.concatenate([idx, np.array([x for a, b in rim for x in (a, LOW[a], b, b, LOW[a], LOW[b])], np.int64)])


def make(name):
    raw = gzip.open(SITES / f'{name}.bin').read(); n = struct.unpack('<I', raw[:4])[0]; H = json.loads(raw[4:4 + n]); base = 4 + n; L = H['land']; U = L['unit']; rng = np.random.default_rng(7); job = Thin()
    def take(at, T): return np.frombuffer(raw, T, at[1], base + at[0])
    def columns(at, T, k): return np.cumsum(take(at, T).reshape(k, -1), 1, dtype=np.int64).astype(T).T
    out, at = [], 0
    def put(a):
        nonlocal at; b = a.tobytes(); out.append(b); at += len(b); return at - len(b)
    def lists(all_, corners):
        """Several lists of triangles one after the other, as steps: where they start, how many numbers each has, whether they are wide."""
        wide = corners > 65535; k = np.concatenate([np.asarray(x, np.int64) for x in all_]) if all_ else np.zeros(0, np.int64); d = np.diff(k, prepend=0); return [put(d.astype('<i4') if wide else (d & 0xffff).astype('<u2')), [len(x) for x in all_], int(wide)]
    def steps(a, T): return [put(np.diff(a.T.astype(np.int64), prepend=0, axis=1).astype(T)), a.size]
    w2, h2 = L['w2'], L['h2']; g = np.cumsum(take(L['ground'], np.int16).reshape(-1, w2), 0, dtype=np.int64).astype(np.int16)
    ground = []
    for z in range(0, h2 - 1, S - 1):
        for x in range(0, w2 - 1, S - 1):
            y = g[z:z + S, x:x + S].astype(np.float64) * U; assert y.shape == (S, S); zz, xx = np.mgrid[0:S, 0:S] * .02; ground.append(job.add(np.stack([xx, y - y.mean(), zz], -1).reshape(-1, 3), FULL, [(0, e, 0) for e in GROUND]))
    tiles = []
    for s in H['shapes']:
        if s['k'] == 'paint:coast_foam': continue
        for t in s['tiles']:
            p = columns(t['p'], np.int16, 3) / 32767 * H['span']; N = len(p); idx = np.cumsum(take(t['i'], np.int32 if t['wide'] else np.int16).astype(np.int64)); tri = idx.reshape(-1, 3)
            if s.get('glow') or s['k'] == 'paint:stream' or len(tri) < 8: tiles.append((N, None)); continue
            far = np.zeros(len(tri), int)
            for v in t['keep']: far[:v] += 1
            look = np.hstack([columns(t['c'], np.uint8, 3) / 255., columns(t['d'], np.int8, 3) / 127. * .25]); asked = []
            # Blades of grass are a few triangles each: thinning those out would leave none.
            _, part, count = np.unique(pieces(idx, N), return_inverse=True, return_counts=True); part = part.reshape(-1); small = count[part] <= 12; order = np.argsort(part, kind='stable'); ends = np.cumsum(count)
            for x in np.unique(part[small]): r = order[ends[x] - count[x]:ends[x]]; small[r] = width(p[np.unique(tri[r])]) < .007
            for keep, error, much in PIECES:
                fine = error < .02; mine = tri[(far >= keep) & ~small if fine else far >= keep].reshape(-1); as_is = tri[small & (far >= (0, 0, 2)[keep])].reshape(-1) if fine else tri[:0].reshape(-1)
                asked.append((job.add(p - p.mean(0), mine, [(.01, error, 1 if error < .02 else 3)], look * much if much else None) if len(mine) else None, as_is, mine, error))
            tiles.append((N, (p, idx, asked)))
    herds, sheets, whole = [], [], {}   # whole: the stones and props with all their triangles
    for f in H['flock']:
        p = columns(f['p'], np.int16, 3); N = len(p); z = p / 32767.; d = columns(f['d'], np.int8, 3); uv = columns(f['u'], np.int16, 2); green = bool(f.get('green')); more = [(p, d, uv)]; base_n = N; groups = []
        for q in f['groups']:
            near = take(q['near'][0], np.uint32 if q['near'][1] else np.uint16).astype(np.int64); asked = []; about = None
            if len(near) == 0: groups.append((asked, about)); continue
            if green:
                which = pieces(near, N); names, count = np.unique(which, return_counts=True); names = names[rng.permutation(len(names))]; tri = near.reshape(-1, 3)
                # A blade of grass must not lose its width: how wide the leaves are says how much may change.
                wide = np.median([width(z[np.unique(tri[which == k])]) for k in names[:60]]); thin = lambda e: min(e, .12 * wide); asked.append((job.add(z, near, [(.05, thin(.004), 1)]), 0))
                # Further away: fewer leaves, each one bigger, so that the plant stays as full, and each a bit simpler.
                for share, error in ((.36, .012), (.12, .03)):
                    keep = names[:max(min(3, len(names)), int(len(names) * share))]; grow = min(math.sqrt(len(names) / len(keep)), 2.4); mine = np.isin(which, keep); t = tri[mine]; used, inner = np.unique(t, return_inverse=True); inner = inner.reshape(-1); P = p[used].astype(np.float64)
                    own = np.zeros(N, int); own[t.reshape(-1)] = np.repeat(which[mine], 3); own = own[used]
                    for k in np.unique(own): m = own == k; c = P[m].mean(0); P[m] = c + (P[m] - c) * grow
                    P = np.clip(P, -32767, 32767).astype(np.int16); more.append((P, d[used], uv[used])); asked.append((job.add(P / 32767., inner, [(.05, thin(error), 1)]), base_n)); base_n += len(used)
                leaf = Image.open(SITES / f"{q['tex']}.webp").convert('RGBA').resize((512, 512), Image.LANCZOS).transpose(Image.FLIP_TOP_BOTTOM); up = H['dir'][1] / np.linalg.norm(H['dir'])
                sheet, about = sprite(z, d / 127., uv * f.get('uu', 1.), tri, leaf, up); about = dict(about=about, sheet=f'{name}_plants{len(sheets)}'); sheets.append(sheet)
            elif len(np.unique(pieces(near, N))) > 40:
                # A tree and the like: its needles must not get lost. From further away the map has one with fewer of them, too rough for things that stand there once or twice.
                far = take(q['far'][0], np.uint32 if q['far'][1] else np.uint16).astype(np.int64); far = far if len(far) and f['count'] > 4 else near; asked = [(job.add(z - z.mean(0), t, [(.01, e, 3)]), 0) for t, e in ((near, .003), (near, .006), (far, .006), (far, .010))]
            else: asked = [(job.add(z - z.mean(0), near, [(.01, e, 1)]), 0) for e in STONES]; whole[len(herds), len(groups)] = z, near
            groups.append((asked, about))
        herds.append((base_n, more, groups, green))
    done = job.run(); told = {'squares': [], 'tiles': [], 'herds': []}
    for a in ground: told['squares'].append(lists([skirt(done[a + k]) for k in range(len(GROUND))], 99))
    for N, all_ in tiles:
        if all_ is None: told['tiles'].append(None); continue
        p, idx, asked = all_; rows, last = [], None
        for a, as_is, mine, error in asked:
            new = done[a] if a is not None else np.zeros(0, np.int64)
            if last is not None and len(mine): new = kept(new, last, mine, p, idx, error)
            last = new; rows.append(np.concatenate([new, as_is]))
        told['tiles'].append(lists(rows, N))
    for (h, g), (z, near) in whole.items():
        a = [k for k, _ in herds[h][2][g][0]]; last = near
        for k, e in zip(a, STONES): done[k] = last = kept(done[k], last, near, z, near, e, .7)
    for N, more, groups, green in herds:
        h = {'groups': []}
        if green: P, D, V = (np.concatenate([m[i] for m in more]) for i in range(3)); h.update(p=steps(P, '<i2'), d=steps(D, 'i1'), u=steps(V, '<i2'))
        for asked, about in groups: h['groups'].append({'lists': lists([done[a] + b for a, b in asked], N), **(about or {})})
        told['herds'].append(h)
    head = json.dumps(told, separators=(',', ':')).encode(); OUT.mkdir(exist_ok=True)
    for old in OUT.glob(f'{name}_*'): old.unlink()
    (OUT / f'{name}_thin.bin').write_bytes(gzip.compress(struct.pack('<I', len(head)) + head + b''.join(out), 9, mtime=0))
    for i, s in enumerate(sheets): s.save(OUT / f'{name}_plants{i}.webp', quality=88, method=6, exact=True)
    def total(rows): r = [x[1] for x in rows if x]; return (np.array(r).sum(0) // 3).tolist() if r else []
    print(name, 'ground', len(FULL) // 3 * len(ground), '->', total(told['squares']), '| pieces', sum(t['t'] for s in H['shapes'] for t in s['tiles']), '->', total(told['tiles']), '|', len(sheets), 'plants |', sum(x.stat().st_size for x in OUT.glob(f'{name}_*')) // 1000, 'kB')
    for f, h in zip(H['flock'], told['herds']): print('   copies', f['count'], 'green' if f.get('green') else '', [q['near'][0][1] // 3 for q in f['groups']], '->', [[k // 3 for k in q['lists'][1]] for q in h['groups']])


for name in sys.argv[1:] or [p.name[:-4] for p in sorted(SITES.glob('*.bin')) if gzip.open(p).read(16)[4:].startswith(b'{"world":')]: make(name)
