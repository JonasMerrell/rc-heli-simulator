"""Packs the renders and shapes into assets/sites for the page. Runs in plain Python with numpy and Pillow."""
import os, sys, json, gzip, glob
import numpy as np
from PIL import Image, ImageFilter
SRC, OUT = os.environ['SRC'], os.environ['OUT']; HERE = os.path.dirname(os.path.abspath(__file__)); DST = os.path.join(HERE, '../../assets/sites'); os.makedirs(DST, exist_ok=True)
MATS = json.load(open(f'{HERE}/materials.json')); SUN = json.load(open(f'{OUT}/raw/sun.json')); raw = lambda n: np.load(f'{OUT}/raw/{n}.npy').astype(np.float32)
def srgb(a): a = np.clip(a, 0, 1); return np.where(a <= .0031308, a * 12.92, 1.055 * a ** (1 / 2.4) - .055)
def film(c):  # the same curve as the page's tone mapping
    m = np.maximum(c.max(-1, keepdims=True), 1e-6); t = np.where(m < .5, m, .5 + .5 * (1 - np.exp(-(m - .5) / .5))); return c * t / m
def save(name, a, q=82, **k): Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1')).save(f'{DST}/{name}.webp', quality=q, method=6, **k)
def photo(path, name, size, q=80, grey=False, channel=None):
    im = Image.open(path)
    if channel is not None: im = im.convert('RGB').split()[channel]
    else: im = im.convert('L' if grey else 'RGB')
    if im.width > size: im = im.resize((size, size * im.height // im.width), Image.LANCZOS)
    im.save(f'{DST}/{name}.webp', quality=q, method=6)
for f in glob.glob(f'{DST}/*'): os.remove(f)

def scan_file(folder, material, kind):
    # Looked up in the scan's own file list, since materials and pictures are not always named alike.
    for g in glob.glob(f'{SRC}/m/{folder}/*.gltf'):
        d = json.load(open(g))
        for m in d['materials']:
            if m['name'] != material: continue
            t = m.get('normalTexture') if kind == 'nor' else m['pbrMetallicRoughness'].get('baseColorTexture')
            if t: return os.path.join(os.path.dirname(g), d['images'][d['textures'][t['index']]['source']]['uri'])

class Bin:
    def __init__(s): s.b = bytearray(); s.d = {}
    def add(s, a):
        while len(s.b) % 4: s.b += b'\0'
        at = len(s.b); s.b += a.tobytes(); return [at, int(a.size)]
    def mesh(s, name, p, n, u, extra=None, kind=None):
        cols = [np.round(p, 4), np.round(n * 127) / 127, np.round(u, 5)] + ([np.round(extra, 5)] if extra is not None else [])
        _, first, idx = np.unique(np.concatenate(cols, 1), axis=0, return_index=True, return_inverse=True); idx = idx.ravel(); k = len(first)
        # Keep the order of first use, so cards can be dropped from the end.
        order = np.argsort(first); rank = np.empty(k, int); rank[order] = np.arange(k); first = first[order]; idx = rank[idx]
        m = {'p': s.add(p[first].astype('<f4')), 'n': s.add(np.c_[np.round(n[first] * 127), np.zeros(k)].astype('i1')), 'u': s.add(u[first].astype('<f4')), 'i': s.add(idx.astype('<u4'))}
        if kind == 'light': m['l'] = s.add(np.round(np.clip(extra[first], 0, 1) * 65535).astype('<u2'))
        if kind == 'color': m['c'] = s.add(np.round(np.clip(np.c_[extra[first], np.ones(k)], 0, 1) * 255).astype('u1'))
        s.d.setdefault(name, []).append(m); return m
    def write(s, name, **more):
        head = json.dumps({**s.d, **more}, separators=(',', ':')).encode(); head += b' ' * (-(len(head) + 4) % 4)
        open(f'{DST}/{name}.bin', 'wb').write(gzip.compress(len(head).to_bytes(4, 'little') + head + bytes(s.b), 9))

# Sky.
sky = np.load(f'{OUT}/raw/sky.npz')['sky'][::-1].astype(np.float32); H = sky.shape[0]; top = sky[:int(H * (95 / 180))] * [1.38, 1.5, 1.52]; save('sky', srgb(film(top)), 88)
horizon = (sky[int(H * .47):int(H * .495)]).mean((0, 1)) * [1.13, 1.2, 1.24]

# Lawn and tiled surfaces.
save('lawn', srgb(raw('lawn')[..., :3]), 80); n = raw('lawn_n')[..., :3]; Image.fromarray((np.clip(n, 0, 1) * 255).astype('u1')).resize((1024, 1024), Image.LANCZOS).save(f'{DST}/lawn_n.webp', quality=78, method=6)
for name, m in MATS.items():
    if 'tex' in m:
        t = f"{SRC}/t/{m['tex']}"; photo(f'{t}_diff.jpg', f'{name}', 1024 if name in ('white', 'soil', 'asphalt', 'plaster') else 1536, 80, m.get('grey')); photo(f'{t}_nor.jpg', f'{name}_n', 1024, 80)
        if os.path.exists(f'{t}_arm.jpg'): photo(f'{t}_arm.jpg', f'{name}_r', 512, 75, channel=1)

# Trees.
def bleed(c, a):
    """Spreads leaf colour into the empty parts, so edges do not go dark in the distance."""
    C, W = c * (a > .5), (a > .5).astype(np.float32); base = C.sum((0, 1)) / W.sum()
    for r in (1, 1, 2, 2, 4, 8, 16, 32):
        S, V = C.copy(), W.copy()
        for ax in (0, 1):
            for d in (-r, r): S += np.roll(C, d, ax); V += np.roll(W, d, ax)
        C = np.where(W > 0, C, S / np.maximum(V, 1e-6)); W = np.maximum(W, (V > 0).astype(np.float32))
    return np.where(W > 0, C, base)
trees = Bin(); masks = {'jacaranda_tree': 'leaves_alpha', 'tree_small_02': 'leaves_alpha', 'island_tree_02': 'leaves_alpha', 'searsia_lucida': 'Alpha'}
SCANS = {'broad': 'jacaranda_tree', 'light': 'tree_small_02', 'old': 'island_tree_02', 'bush_a': 'searsia_lucida', 'bush_b': 'searsia_lucida'}
for t, scan in SCANS.items():
    k = np.load(f'{OUT}/raw/{t}_cards.npz'); lm = str(k['mat']); f = Image.open(scan_file(scan, lm, 'diff')).convert('RGB'); al = Image.open(f'{SRC}/m/{scan}/{masks[scan]}.png')
    if not os.path.exists(f'{DST}/{lm}.webp'):
        al = np.asarray(al).astype(np.float32); al = al[..., 0] if al.ndim == 3 else al; al = (al / (65535 if al.max() > 255 else 255))[..., None]; c = bleed(np.asarray(f).astype(np.float32) / 255, al); save(lm, np.concatenate([c, al], 2), 84, alpha_quality=85, exact=True)
    Q = lambda v: np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)
    trees.mesh(t, Q(k['P']), Q(k['N']), k['U'], np.repeat(k['A'][:, None], 3, 1), 'color')['m'] = lm
    w = np.load(f'{OUT}/raw/{t}_wood.npz')
    for i, nm in enumerate(w['names']):
        i3 = w[f't{i}'].ravel(); m = trees.mesh(t, Q(w[f'v{i}'][i3]), Q(w[f'n{i}'][i3]), w[f'u{i}'].reshape(-1, 2)); nm = str(nm).split('.')[0]; m['m'] = nm
        for s, z in (('diff', 1024), ('nor', 512)): photo(scan_file(scan, nm, s), nm + ('' if s == 'diff' else '_n'), z, 76)
trees.write('trees')

# Sites.
def rgbe(a, path):
    m = np.maximum(a.max(-1), 1e-9); e = np.floor(np.log2(m)).astype(int) + 1; out = np.concatenate([np.clip(a / (2. ** e)[..., None] * 256, 0, 255), (e + 128)[..., None]], 2).astype('u1'); out[m < 1e-8] = 0
    open(path, 'wb').write(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y %d +X %d\n' % a.shape[:2] + out.tobytes())
def depth(s, k): z = raw(f'{s}_z{k}_0001')[..., 0]; return z
sites = {}
for site in ('field', 'garden', 'hangar'):
    d = np.load(f'{OUT}/raw/{site}.npz'); j = json.load(open(f'{OUT}/raw/{site}.json')); b = Bin()
    light = d['light'][::-1]; peak = float(np.percentile(light.max(-1), 99.7)); save(f'{site}_light', np.sqrt(np.clip(light / peak, 0, 1)), 90)
    for i, m in enumerate(d['arch']): b.mesh('arch', d[f'a{i}p'], d[f'a{i}n'], d[f'a{i}u'], d[f'a{i}l'], 'light')['m'] = str(m)
    pk = 0
    if 'props' in d:
        pk = max(float(np.percentile(d[f'p{i}c'], 99.5)) for i in range(len(d['props'])))
        for i, m in enumerate(d['props']):
            # Corners that share a point and a direction share their light too.
            nm = str(m).split('.')[0]; P, N, C = d[f'p{i}p'], np.round(d[f'p{i}n'] * 24) / 24, d[f'p{i}c']; g = np.unique(np.concatenate([np.round(P, 3), N], 1), axis=0, return_inverse=True)[1].ravel(); w = np.bincount(g); C = np.stack([np.bincount(g, C[:, k]) / w for k in range(3)], 1)[g]
            b.mesh('props', np.round(P, 3), N, np.round(d[f'p{i}u'], 4), np.round(np.sqrt(np.clip(C / pk, 0, 1)) * 255) / 255, 'color')['m'] = nm
            if not os.path.exists(f'{DST}/{nm}.webp'):
                for s, z in (('diff', 1024), ('nor', 512)):
                    f = scan_file('*', nm, s)
                    if f: photo(f, nm + ('' if s == 'diff' else '_n'), z, 78)
                    else: print('no', s, 'for', nm); Image.new('RGB', (4, 4), (128, 128, 255) if s == 'nor' else (120, 120, 120)).save(f"{DST}/{nm}{'' if s == 'diff' else '_n'}.webp")
    if 'lawn' in d: l = d['lawn'][::-1]; j['lawnPeak'] = float(l.max()); save(f'{site}_lawn', np.sqrt(l / l.max()), 88)
    # Straight ahead sits a quarter of the way across in the page's convention.
    rgbe(np.roll(raw(f'{site}_env')[..., :3], -128, 1), f'{DST}/{site}.hdr')
    if site != 'hangar':
        for k in range(4):
            a = raw(f'{site}_far{k}'); al = np.clip(a[..., 3:], 0, 1); z = depth(site, k); z = np.where(z > 4000, 4000, z)
            zz = z.copy()
            for ax in (0, 1):
                for s in (-1, 1): zz = np.minimum(zz, np.roll(z, s, ax))
            h = (1 - np.exp(-np.maximum(zz - 60, 0) / 2600))[..., None]; c = np.where(al > .004, a[..., :3] / np.maximum(al, .004), 0) * (1 - h) + horizon * h; c = srgb(film(c * 1.22)); c = np.where(al > .02, c, c[al[..., 0] > .5].mean(0) if (al > .5).any() else .3)
            save(f'{site}_far{k}', np.concatenate([c, al], 2), 80, alpha_quality=85, exact=False)
    b.write(site, light=peak, props_light=pk, **j); sites[site] = {'verts': sum(m['p'][1] // 3 for g in b.d.values() for m in g)}
json.dump({'sun': SUN['sun'], 'dir': [SUN['dir'][0], SUN['dir'][2], -SUN['dir'][1]], 'up': SUN['up'], 'horizon': horizon.tolist(), 'mats': MATS}, open(f'{DST}/world.json', 'w'))
tot = sum(os.path.getsize(f) for f in glob.glob(f'{DST}/*')); print(sites, 'total MB', round(tot / 1e6, 1))
for f in sorted(glob.glob(f'{DST}/*'), key=os.path.getsize)[-14:]: print(os.path.basename(f), os.path.getsize(f) // 1000)
