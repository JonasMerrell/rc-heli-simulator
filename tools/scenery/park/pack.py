"""Packs the crawler park that build.py made into assets/sites. Plain Python with numpy and Pillow.
  SRC=... OUT=... python3 pack.py [tag] [where]      tag: 'all' or the regions of a partial build; where: another folder than assets/sites
Numbers are stored column by column as steps from one to the next, which gzip squeezes well; web/park.js undoes it."""
import os, sys, json, gzip, glob, math, importlib, io, base64
import numpy as np
from PIL import Image, ImageDraw, ImageFont
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import frame as C
SRC, OUT = os.environ['SRC'], os.environ['OUT']; TAG = sys.argv[1] if len(sys.argv) > 1 else 'all'; DST = sys.argv[2] if len(sys.argv) > 2 else os.path.join(HERE, '../../../assets/sites'); os.makedirs(DST, exist_ok=True); D = f'{OUT}/park'
KEY = C.KEY_NAME; PRE = 'park' if KEY == 'rocks' else KEY  # pictures of scans are shared between worlds as park_<name>
for f in glob.glob(f'{DST}/{KEY}.*'): os.remove(f)
G = np.load(f'{D}/ground.npz'); EX = json.load(open(f'{D}/extra.json')); N1, N2 = C.D * C.W, G['h'].size; H2, W2 = G['h'].shape
buf = bytearray(); sizes = {}
def add(a, what='rest'):
    while len(buf) % 4: buf.extend(b'\0')
    at = len(buf); buf.extend(np.ascontiguousarray(a).tobytes()); sizes.setdefault(what, []).append((at, len(buf))); return [at, int(a.size)]
def steps(a, what='rest'):
    """Whole numbers as steps down each column, wrapping around like the machine's own."""
    return add(np.diff(a, axis=0, prepend=np.zeros_like(a[:1])).T, what)
b8 = lambda a: np.clip(np.round(np.asarray(a) * 255), 0, 255).astype('u1'); i16 = lambda a: np.clip(np.round(a), -32767, 32767).astype('<i2')
def webp(name, a, q=88, **k): Image.fromarray(a).save(f'{DST}/{name}.webp', quality=q, method=6, **k)

# ---- Pictures ---------------------------------------------------------------------------------------------------
def scan_file(material, kind):
    for g in glob.glob(f'{SRC}/m/*/*.gltf'):
        j = json.load(open(g))
        for m in j['materials']:
            if m['name'].split('.')[0] != material: continue
            t = m.get('normalTexture') if kind == 'nor' else m['pbrMetallicRoughness'].get('baseColorTexture')
            if t: return os.path.join(os.path.dirname(g), j['images'][j['textures'][t['index']]['source']]['uri'])
def photo(path, name, size, q=76):
    im = Image.open(path).convert('RGB'); im = im.resize((size, size * im.height // im.width), Image.LANCZOS) if im.width > size else im; im.save(f'{DST}/{name}.webp', quality=q, method=6)
done = {}
FLAT = {'rock_boulder_dry', 'dense_sand', 'brown_mud', 'ganges_river_pebbles', 'dirty_carpet'}  # their grain is enough
def surface(t, big=1024):
    """The picture of a surface or scan by its name in SRC, with its normals."""
    if t in done: return done[t]
    a, b = (f'{SRC}/t/{t}_diff.jpg', f'{SRC}/t/{t}_nor.jpg') if os.path.exists(f'{SRC}/t/{t}_diff.jpg') else (scan_file(t, 'diff'), scan_file(t, 'nor'))
    if not a: print('no picture for', t); done[t] = None; return None
    photo(a, f'park_{t}', big); n = t not in FLAT and bool(b) and os.path.exists(b)
    if n: photo(b, f'park_{t}_n', big // 2, 74)
    done[t] = dict(tex=f'park_{t}', n=n); return done[t]
SOILS = {'rock': 'rock_boulder_dry', 'sand': 'dense_sand', 'mud': 'brown_mud', 'grav': 'ganges_river_pebbles', 'moss': 'lawn', **C.SOILS}; FLAT |= set(SOILS.values())
for t in SOILS.values():
    if t != 'lawn': surface(t)

FONT = next((f for f in sorted(glob.glob('/usr/share/fonts/**/*.ttf', recursive=True)) if 'Bold' in f and 'Sans' in f and 'Italic' not in f and 'Mono' not in f), None); font = lambda s: ImageFont.truetype(FONT, s) if FONT else ImageFont.load_default(s)
def worn(im, seed=1, dirt=(128, 104, 76), much=.5):
    """Tarmac and paint get grain and dust, and still repeat from end to end."""
    r = np.random.default_rng(seed); A = np.asarray(im).astype(float); h, w = A.shape[:2]; n = np.asarray(Image.fromarray(np.clip(r.normal(128, 26, (h // 2, w // 2)), 0, 255).astype('u1')).resize((w, h))).astype(float) / 128 - 1; g = np.clip(r.normal(.5, .3, (12, 6)), 0, 1); g = np.concatenate([g, g[:1]]); d = np.asarray(Image.fromarray((g * 255).astype('u1')).resize((w, h + h // 12), Image.BICUBIC)).astype(float)[:h] / 255; A = A * (1 + .6 * n[..., None]); return Image.fromarray(np.clip(A + (np.array(dirt) - A) * (np.clip(d - .5, 0, 1) * much)[..., None], 0, 255).astype('u1'))
TAR, PALE, RED = (54, 55, 59), (214, 212, 204), (178, 38, 30)
def strip(kind):  # half a road wide is .14 or so; one picture is .6 m long
    im = Image.new('RGB', (512, 1024), TAR); g = ImageDraw.Draw(im)
    if kind == 'curb': [g.rectangle((0, i * 128, 512, i * 128 + 127), RED if i % 2 else PALE) for i in range(8)]
    if kind == 'road': [g.rectangle((x, 0, x + 13, 1024), PALE) for x in (16, 483)]; [g.rectangle((248, i * 256 + 40, 263, i * 256 + 168), PALE) for i in range(4)]
    return worn(im, len(kind))
def banner():
    im = Image.new('RGB', (1024, 182), (168, 22, 20)); g = ImageDraw.Draw(im); t = 'MICRO CRAWLER PARK'; f = font(96); f = font(int(96 * min(1, 940 / g.textlength(t, font=f)))); g.text((512 - g.textlength(t, font=f) / 2, 34), t, (240, 238, 230), f); return im
def mural():
    mx, my = np.meshgrid(np.linspace(0, 14, 2048), np.linspace(2.4, 0, 352)); puff = C.smooth(-.12, .5, C.fbm(mx * .7, my * 1.4, 71, 5) + .3 * (my - 1.)); sh = C.fbm(mx * .7 + .06, my * 1.4 - .12, 71, 5); a = C.mix(np.array([98, 112, 132.]), np.array([214, 216, 220.]), (puff * np.clip(.85 - .7 * sh, .35, 1))[..., None])
    # Far mountains along its foot.
    for k, (h, c) in enumerate(((.85, (128, 138, 152)), (.6, (104, 114, 122)), (.36, (78, 88, 84)))): top = h + .3 * C.fbm(mx[0] * (.8 + .5 * k), 3. * k, 40 + k, 6); m = C.smooth(-.006, .006, top[None] - my); a = C.mix(a, np.array(c, float) * (1 - .12 * C.fbm(mx * 6, my * 9, 50 + k))[..., None], m[..., None])
    return Image.fromarray(np.clip(a, 0, 255).astype('u1'))
PAINT = {}
for f in glob.glob(f'{HERE}/regions/*_paint.py'): PAINT.update(importlib.import_module(f'regions.{os.path.basename(f)[:-3]}').PAINT)
def painted(n):
    im = {'road': lambda: strip('road'), 'curb': lambda: strip('curb'), 'plain': lambda: strip('plain'), 'banner': banner, 'mural': mural}.get(n) or PAINT.get(n.split(':')[-1])
    if not im: print('no paint for', n); return None
    name = 'park_' + n.replace(':', '_').lower(); im().convert('RGB').save(f'{DST}/{name}.webp', quality=82, method=6); return dict(tex=name, n=False)
WOVEN = {'stone': 'worn_rock_natural_01', 'plank': 'weathered_brown_planks', 'bark': 'bark_willow', 'stick': 'bark_willow', 'rockrod': 'rock_boulder_dry', 'iron': 'corrugated_iron', 'cloth': 'dirty_carpet'}
PLAIN = {'black': (.018, .018, .019), 'white': (.7, .7, .68), 'rope': (.3, .24, .15), 'red': (.45, .05, .035), 'yellow': (.7, .45, .05), 'green': (.08, .2, .07), 'blue': (.05, .12, .3), 'steel': (.45, .46, .48), 'rust': (.22, .09, .04)}

# ---- Ground ------------------------------------------------------------------------------------------------------------
# Rows go from the back wall to the door, as in the page.
raw = lambda n, t: np.fromfile(f'{D}/{TAG}_{n}', t); surf, ceil, kind = raw('surf.f32', '<f4').reshape(4, C.D, C.W)[:, ::-1], raw('ceil.f32', '<f4').reshape(4, C.D, C.W)[:, ::-1], raw('kind.u8', 'u1').reshape(C.D, C.W)[::-1]; UNIT = 1e-4
h2 = np.round(G['h'][::-1] / UNIT).astype(int); full = np.zeros((C.D, C.W)); full[::2, ::2] = h2; full[1::2, ::2] = (full[:-1:2, ::2] + full[2::2, ::2]) / 2; full[:, 1::2] = (full[:, :-1:2] + full[:, 2::2]) / 2
rest = np.round(surf[0] / UNIT).astype(int) - np.floor(full + .5).astype(int); rest[np.abs(rest) < 9] = 0; assert np.abs(h2).max() < 32767 and np.abs(rest).max() < 32767, (h2.max(), np.abs(rest).max())
land = dict(w=C.W, h=C.D, x=C.X0, z=-C.Y1, cell=C.CELL, unit=UNIT, w2=W2, h2=H2, ground=add(np.diff(h2, axis=0, prepend=0).astype('<i2'), 'heights'), rest=add(np.diff(rest.astype('<i2'), axis=0, prepend=np.int16(0)), 'heights'), kind=add(kind[::4, ::4], 'heights'), kw=len(range(0, C.W, 4)), room=[], deck=[])
for l in range(3):
    there = ceil[l] < 9
    if not there.any(): break
    for name, a in (('room', ceil[l]), ('deck', surf[l + 1])): land[name].append(add(np.diff(np.where(there, np.maximum(np.round(a / UNIT), 1), 0).astype('<i2'), axis=0, prepend=np.int16(0)), 'levels'))
level = G['level'][::2, ::2][::-1]; dry = np.isnan(level) | (level < G['h'][::-1] - .15); lev = np.where(dry, -32768, np.round(np.nan_to_num(level) / UNIT)).astype('<i2'); flow = G['flow'][::2, ::2][::-1]; land['level'] = add(lev, 'water'); land['flow'] = add(np.clip(np.round(np.stack([flow[..., 0], -flow[..., 1]]) * np.where(dry, 0, 1) * 60), -127, 127).astype('i1'), 'water')

parts, herds = np.load(f'{D}/parts.npz'), np.load(f'{D}/herds.npz'); names = [str(n) for n in parts['names']]; glow = EX['glow']
LIGHT = G['light'].copy()
# Tarmac shades the ground right under it, but the truck and the plants stand on top: take the light from the tarmac there.
hid = G['road'][::2, ::2] < 0
if hid.any():
    acc, cnt = np.zeros_like(LIGHT), np.zeros(hid.shape)
    for i, k in enumerate(names):
        if k in ('road', 'curb', 'plain') or 'pad' in k or 'oval' in k or 'track' in k: p = parts[f'{i}p']; x, y = np.clip(np.round((p[:, 0] - C.X0) / .02), 0, W2 - 1).astype(int), np.clip(np.round((-p[:, 2] - C.Y0) / .02), 0, H2 - 1).astype(int); np.add.at(acc, (y, x), parts[f'{i}c']); np.add.at(cnt, (y, x), 1)
    for r in (2, 5, 12, 30):
        b = C.blur(cnt, r); m = hid & (b > 1e-9)
        for c in range(3): LIGHT[..., c][m] = (C.blur(acc[..., c], r)[m] / b[m])
        hid &= ~m
peak = float(np.percentile(LIGHT, 99.9)) * 1.15; lit = lambda c: b8(np.sqrt(np.clip(c / peak, 0, 1))); up = lambda a: a[::-1]
webp(f'{PRE}_light', up(lit(LIGHT)), 93); webp(f'{PRE}_cover', up(b8(np.stack([G['sand'], G['mud'], G['grav']], -1))), 86); webp(f'{PRE}_tone', up(b8(np.clip(G['tint'], 0, 2) / 2)), 86)
wet = np.clip(C.smooth(.02, .0, np.where(np.isnan(G['level']), 9, G['h'].repeat(2, 0).repeat(2, 1)[:C.D, :C.W] - np.nan_to_num(G['level']))) + G['damp'] + .6 * G['mud'], 0, 1)
webp(f'{PRE}_moss', up(b8(np.stack([wet, G['moss'], wet], -1))), 86)

# ---- Buildings: small pieces, in squares of 3 m, the biggest pieces first ----------------------------------------------------------
TILE, SPAN = 3., 20. if C.OUTDOOR else 6.
def weld(cols):
    _, first, idx = np.unique(np.concatenate(cols, 1), axis=0, return_index=True, return_inverse=True); return first, idx.ravel()
def pieces(p):
    """Which triangles hang together. p: corners, three per triangle."""
    _, v = np.unique(np.round(p, 4), axis=0, return_inverse=True); v = v.ravel(); t = v.reshape(-1, 3); lab = np.arange(v.max() + 1)
    while True:
        low = lab[t].min(1); new = lab.copy(); np.minimum.at(new, t.ravel(), np.repeat(low, 3)); new = new[new]
        if (new == lab).all(): break
        lab = new
    return np.unique(lab[t[:, 0]], return_inverse=True)[1].ravel()
# What hides the truck from someone standing in the hall, in cubes of 5 cm: how much surface each holds.
VX, V0 = .05, np.array([C.X0, -.4, -C.Y1]); VN = (round((C.X1 - C.X0) / .05), 60, round((C.Y1 - C.Y0) / .05)); veil = np.zeros(VN[0] * VN[1] * VN[2]); dots = np.random.default_rng(2)
def spots(p, most=None):
    """Points spread over triangles, and the area each stands for."""
    t = p.reshape(-1, 3, 3); a = np.linalg.norm(np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), axis=1) / 2; n = most or int(np.clip(a.sum() / .0004, 1, 4e6)); i = dots.choice(len(t), n, p=a / a.sum()); r, s = np.sqrt(dots.random(n)), dots.random(n); t = t[i]
    return t[:, 0] * (1 - r)[:, None] + t[:, 1] * (r * (1 - s))[:, None] + t[:, 2] * (r * s)[:, None], a.sum() / n
def hide(q, area):
    i = np.floor((q - V0) / VX).astype(int); ok = ((i >= 0) & (i < VN)).all(1); i = i[ok]; np.add.at(veil, (i[:, 1] * VN[2] + i[:, 2]) * VN[0] + i[:, 0], np.broadcast_to(area, len(q))[ok])
def hide_all(p, at, most):
    """The same for copies: at holds what turned() returns."""
    q, a = spots(p, most); R, o = at[:, :9].reshape(-1, 3, 3), at[:, 9:]; hide((np.einsum('nij,mj->nmi', R, q) + o[:, None]).reshape(-1, 3), np.repeat(a * np.abs(np.linalg.det(R)) ** (2 / 3), most))
shapes = []; total = 0
for i, k in enumerate(names):
    p, n, u, c, t = (parts[f'{i}{x}'].astype(float) for x in 'pnuct'); m = parts[f'{i}m'] if f'{i}m' in parts else None; T = len(p) // 3
    if not T: continue
    if k not in glow and k not in ('roof', 'road', 'curb', 'plain', 'rope', 'iron') and 'pad' not in k and 'oval' not in k: hide(*spots(p))
    g = pieces(p); area = np.linalg.norm(np.cross(p[1::3] - p[::3], p[2::3] - p[::3]), axis=1) / 2; big = np.sqrt(np.bincount(g, area)); mid = p.reshape(-1, 3, 3).mean(1); cen = np.stack([np.bincount(g, mid[:, a] * area) / np.maximum(np.bincount(g, area), 1e-12) for a in range(3)], 1); lo = np.full((g.max() + 1, 3), 99.); hi = -lo; np.minimum.at(lo, g, p.reshape(-1, 3, 3).min(1)); np.maximum.at(hi, g, p.reshape(-1, 3, 3).max(1)); wide = (hi - lo)[:, [0, 2]].max(1) > 2.5
    home = np.where(wide[g][:, None], mid, cen[g]); tx, tz = np.clip(np.floor((home[:, 0] - C.X0) / TILE), 0, 5).astype(int), np.clip(np.floor((home[:, 2] + C.Y1) / TILE), 0, 5).astype(int)
    # Corners that share a spot and a direction share their light.
    q = weld([np.round(p, 3), np.round(n * 12)])[1]; w = np.bincount(q); c = np.stack([np.bincount(q, c[:, a]) / w for a in range(3)], 1)[q]
    fl = np.floor(np.minimum.reduceat(u, np.arange(0, len(u), 3))); base = np.full((g.max() + 1, 2), 1e9); np.minimum.at(base, g, fl); u = u - base[g].repeat(3, 0); uu = max(np.abs(u).max() / 32000, 1 / 2048)
    if k == 'roof': u = u * 0
    s = dict(k=k, uu=float(uu), tiles=[])
    if k in glow: s['glow'] = glow[k]
    elif k in PLAIN: s['color'] = PLAIN[k]
    elif k != 'roof': s.update((painted(k) if ':' in k or k in ('road', 'curb', 'plain', 'banner', 'mural') else surface(WOVEN.get(k, k))) or {'color': (.3, .3, .3)})
    for z in range(6):
        for x in range(6):
            e = np.nonzero((tx == x) & (tz == z))[0]
            if not len(e): continue
            e = e[np.lexsort((e, g[e], -np.round(big[g[e]], 4)))]; r = (e[:, None] * 3 + np.arange(3)).ravel(); at = np.array([C.X0 + (x + .5) * TILE, 0, -C.Y1 + (z + .5) * TILE]); P = i16((p[r] - at) / SPAN * 32767); col = [P, np.round(n[r] * 60) , i16(u[r] / uu), np.round(lit(c[r]) / 2.), b8(np.clip(t[r], 0, 2) / 2)] + ([b8(m[r])] if m is not None else []); f, idx = weld(col); order = np.argsort(f); rank = np.empty(len(f), int); rank[order] = np.arange(len(f)); f = f[order]; idx = rank[idx].reshape(-1, 3); f = r[f]
            # How many triangles are worth drawing from 4, 7 and 12 m away: pieces that would be smaller than about 2 dots are left out.
            sz = big[g[e]]; keep = [int((sz > d * .0035).sum()) for d in (4, 7, 12)]; sq = p[r]; ce = (sq.min(0) + sq.max(0)) / 2
            o = dict(at=at.tolist(), n=len(f), t=len(idx), keep=keep, ball=[*ce.round(3).tolist(), round(float(np.linalg.norm(sq - ce, axis=1).max()), 3)], p=steps(i16((p[f] - at) / SPAN * 32767), 'building corners'), d=steps(np.round(n[f] * 127).astype('i1'), 'building corners'), u=steps(i16(u[f] / uu), 'building corners'), c=steps(lit(c[f]), 'building light'), h=steps(b8(np.clip(t[f], 0, 2) / 2), 'building light'), i=add(np.diff(idx.ravel(), prepend=0).astype('<i4') if len(f) > 32000 else np.diff(idx.ravel(), prepend=0).astype('<i2'), 'building triangles'), wide=int(len(f) > 32000))
            if m is not None: o['m'] = steps(b8(m[f]), 'building light')
            s['tiles'].append(o); total += len(idx)
    shapes.append(s)

# ---- Copies: rocks, props, plants ----------------------------------------------------------------------------------------------------
def coarse(p, tri, cells):
    """The same corners with fewer triangles: corners that fall into one little cube become one."""
    lo, hi = p.min(0), p.max(0); s = (hi - lo).max() / cells; q = np.floor((p - lo) / s).astype(int); key = q[:, 0] * 10007 ** 2 + q[:, 1] * 10007 + q[:, 2]; _, inv = np.unique(key, return_inverse=True); inv = inv.ravel(); cen = np.stack([np.bincount(inv, p[:, a]) for a in range(3)], 1) / np.bincount(inv)[:, None]; d = np.linalg.norm(p - cen[inv], axis=1); order = np.lexsort((d, inv)); rep = order[np.r_[0, np.nonzero(np.diff(inv[order]))[0] + 1]]; t = rep[inv[tri]]; t = t[(t[:, 0] != t[:, 1]) & (t[:, 1] != t[:, 2]) & (t[:, 0] != t[:, 2])]; return np.unique(np.sort(t, 1), axis=0, return_index=True)[1], t
def crowd(p, n, u, tri_mat=None, mats=(None,), v=None, far=None):
    """One shape for many copies. Returns its description for the page and the number of the corner each stored one came from."""
    size = np.abs(p).max(); f, idx = weld([np.round(p / size * 32767), np.round(n * 40), np.round(u, 4)] + ([v[:, None]] if v is not None else [])); order = np.argsort(f); rank = np.empty(len(f), int); rank[order] = np.arange(len(f)); f = f[order]; idx = rank[idx].reshape(-1, 3); uu = max(np.abs(u).max() / 32000, 1 / 32000); groups = []
    for m in range(len(mats)):
        t = idx if tri_mat is None else idx[tri_mat == m]
        if not len(t): continue
        far_t = np.zeros((0, 3), int)
        if far: keep, tt = coarse(p[f], t, far); far_t = tt[keep]
        groups.append(dict(near=[add(t.astype('<u2' if len(f) < 65536 else '<u4'), 'copies'), len(f) >= 65536], far=[add(far_t.astype('<u2' if len(f) < 65536 else '<u4'), 'copies'), len(f) >= 65536], **(mats[m] or {})))
    return dict(size=float(size), uu=float(uu), n=len(f), p=steps(i16(p[f] / size * 32767), 'copies'), d=steps(np.round(n[f] * 127).astype('i1'), 'copies'), u=steps(i16(u[f] / uu), 'copies'), groups=groups), f
PAGE = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]], float)
def turned(at):
    """Places in the frame of Blender (3 x 4) become places in the page's."""
    M = at[:, :12].reshape(-1, 3, 4); R = PAGE @ M[:, :, :3] @ PAGE.T; p = M[:, :, 3] @ PAGE.T; return np.concatenate([R.reshape(-1, 9), p], 1).astype('<f4')
flock = []
for q in range(sum(k.endswith(' name') for k in herds)):
    p, n, u, v, mat, L, at = (herds[f'{q} {x}'] for x in ('p', 'n', 'u', 'v', 'mat', 'light', 'at')); hide_all(p, turned(at), 260); ms = [surface(str(m)) or {'color': (.4, .4, .4)} for m in herds[f'{q} mats']]; T = len(p) // 3; d, f = crowd(p, n, u, mat[::3], ms, v, 13 if T > 500 else None); used, back = np.unique(v[f], return_inverse=True)
    flock.append(dict(**d, count=len(at), at=add(turned(at), 'copies'), tone=add(b8(np.clip(at[:, 12:], 0, 2) / 2), 'copies'), lw=len(used), who=add(back.ravel().astype('<u2'), 'copies'), light=add(lit(L[:, used]).transpose(2, 0, 1), 'light of rocks'), big=1))
S = np.load(f'{D}/small.npz')
for k in sorted({n.split(' ')[0] for n in S}): p, n, u, at = (S[f'{k} {x}'] for x in ('p', 'n', 'u', 'at')); d, f = crowd(p, n, u, None, [surface(str(S[f'{k} tex']))], None, 6 if len(p) > 900 else None); flock.append(dict(**d, count=len(at), at=add(turned(at), 'copies'), tone=add(b8(np.clip(at[:, 12:], 0, 2) / 2), 'copies')))
LEAF = json.load(open(f'{HERE}/leaves.json')); PL, AT = np.load(f'{OUT}/raw/greens.npz'), np.load(f'{D}/greens_at.npz'); Q = lambda v: np.stack([v[:, 0], v[:, 2], -v[:, 1]], 1)
def leaf(t):
    if t in done: return done[t]
    im = Image.open(scan_file(t, 'diff')).convert('RGB').resize((512, 512), Image.LANCZOS); f = f'{SRC}/m/{t}/Alpha.png'
    if os.path.exists(f):
        a = np.asarray(Image.open(f)).astype(float); a = a[..., 0] if a.ndim == 3 else a; a = a / (65535 if a.max() > 255 else 255); a = np.asarray(Image.fromarray((a * 255).astype('u1')).resize((512, 512), Image.LANCZOS)).astype(float) / 255; c = np.asarray(im).astype(float); W = (a > .5).astype(float); c = c * W[..., None]
        for r in (1, 2, 4, 8, 16):  # spreads the leaves' colour into the empty parts
            s, v = c.copy(), W.copy()
            for ax in (0, 1):
                for o in (-r, r): s += np.roll(c, o, ax); v += np.roll(W, o, ax)
            c = np.where(W[..., None] > 0, c, s / np.maximum(v, 1e-6)[..., None]); W = np.maximum(W, v > 0)
        Image.fromarray(np.dstack([np.clip(c, 0, 255), a * 255]).astype('u1')).save(f'{DST}/park_{t}.webp', quality=80, alpha_quality=80, method=6, exact=True)
    else: im.save(f'{DST}/park_{t}.webp', quality=78, method=6)
    done[t] = dict(tex=f'park_{t}'); return done[t]
for k in AT:
    a = AT[k]
    if not len(a): continue
    d, f = crowd(Q(PL[f'{k}_p']), Q(PL[f'{k}_n']), PL[f'{k}_u'], None, [leaf(LEAF[k])]); x, y, z, yaw, sz, lx, ly = a[:, :7].T; c, s = np.cos, np.sin; o = np.zeros_like(x); I = o + 1
    mul = lambda A, B: np.einsum('nij,njk->nik', A, B); mat = lambda *r: np.stack(r, -1).reshape(-1, 3, 3); R = mul(mul(mat(c(yaw), -s(yaw), o, s(yaw), c(yaw), o, o, o, I), mat(I, o, o, o, c(lx), -s(lx), o, s(lx), c(lx))), mat(c(ly), o, s(ly), o, I, o, -s(ly), o, c(ly))) * sz[:, None, None]; M = np.concatenate([R, np.stack([x, y, z], -1)[..., None]], 2).reshape(-1, 12); hide_all(Q(PL[f'{k}_p']), turned(M), 160)
    flock.append(dict(**d, count=len(a), at=add(turned(M), 'copies'), tone=add(b8(np.clip(a[:, 7:10], 0, 2) / 2), 'copies'), green=k))

# ---- The hall's light for reflections, and the file itself ------------------------------------------------------------------------------------
env = np.load(f'{OUT}/raw/{KEY}_env.npy')[..., :3].astype(np.float32); env = np.minimum(env, 30); env = np.roll(env, -env.shape[1] // 4, 1); m_ = np.maximum(env.max(-1), 1e-9); ex = np.floor(np.log2(m_)).astype(int) + 1; o = np.concatenate([np.clip(env / (2. ** ex)[..., None] * 256, 0, 255), (ex + 128)[..., None]], 2).astype('u1'); o[m_ < 1e-8] = 0; open(f'{DST}/{KEY}.hdr', 'wb').write(b'#?RADIANCE\nFORMAT=32-bit_rle_rgbe\n\n-Y %d +X %d\n' % env.shape[:2] + o.tobytes())
L_ = G['dir']; falls = [dict(a=[f['a'][0], -f['a'][1]], b=[f['b'][0], -f['b'][1]], top=f['top'], bottom=f['bottom'], amount=f['amount']) for f in EX['falls']]
veil = dict(at=V0.tolist(), n=VN, cell=VX, bits=add(np.packbits(veil > .0011, bitorder='little'), 'what hides'))
pic = lambda t: 'lawn' if t == 'lawn' else f'park_{t}'; z_ = lambda b: [b[0], b[1], -b[3], -b[2], b[4]]; bog = C.SOUNDS.get('bog')
world = dict(pre=PRE, title=C.TITLE, about=C.ABOUT, outdoor=C.OUTDOOR, box=[C.X0, C.X1, -C.Y1, -C.Y0], start=[C.START[0], -C.START[1], C.START[2]], soils=[{'tex': pic(SOILS[f])} for f in ('rock', 'sand', 'mud', 'grav', 'moss')], gains=[list(C.GAINS.get(f, (1, 1, 1))) for f in ('rock', 'sand', 'mud', 'grav', 'moss')], kinds=C.KINDS, sounds=dict(green=[z_(b) for b in C.SOUNDS.get('green', [])], open=[z_(b) for b in C.SOUNDS.get('open', [])], bog=[bog[0], -bog[1]] if bog else None, sea=C.SOUNDS.get('sea', 0)))
if C.OUTDOOR:  # the sky, from 20 degrees under the horizon up, as square roots
    a = np.load(f'{D}/sky.npy').astype(np.float32); a = a[:round(a.shape[0] * 110 / 180)]; top = float(np.percentile(a, 99.8)); im = Image.fromarray(b8(np.sqrt(np.clip(a / top, 0, 1)))).resize((4096, round(4096 / 2 * 110 / 180)), Image.LANCZOS); im.save(f'{DST}/{PRE}_sky.webp', quality=86, method=6); world['sky'] = top
doc = json.dumps(dict(world=world, shapes=shapes, veil=veil, flock=flock, land=land, falls=falls, peak=peak, span=SPAN, sun=G['key'].tolist(), dir=[L_[0], L_[2], -L_[1]]), separators=(',', ':')).encode(); doc += b' ' * (-(len(doc) + 4) % 4); out = gzip.compress(len(doc).to_bytes(4, 'little') + doc + bytes(buf), 9); open(f'{DST}/{KEY}.bin', 'wb').write(out)
for k, v in sizes.items(): b = b''.join(buf[x:y] for x, y in v); print(f'{k:20} {len(b) / 1e6:6.1f} MB, packed {len(gzip.compress(b, 6)) / 1e6:5.1f}')
pics = sum(os.path.getsize(f) for f in glob.glob(f'{DST}/park_*') + glob.glob(f'{DST}/{PRE}_*')); print(f'{KEY}: triangles of buildings {total}, copies {sum(f["count"] for f in flock)} of {len(flock)} shapes, head {len(doc) / 1e6:.1f} MB; {KEY}.bin {len(out) / 1e6:.1f} MB, pictures {pics / 1e6:.1f} MB')
