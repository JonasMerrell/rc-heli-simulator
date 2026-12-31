"""The ground of the crawler park: one big height field that nine regions shape together.
Plain numpy, so it can be drawn as a map without Blender:  python3 frame.py map.png [x0 x1 y0 y1]
x right, y away from the door, z up, metres. 1 unit = 1 m on the floor of the hall; the truck is 19 cm
long, 12 cm wide and 11 cm high, on 6.4 cm tyres.

Every region is a file in regions/ with
  NAME, BOUNDS = (x0, x1, y0, y1)
  land(w)     shapes the ground inside its bounds. w is a Window (below).
  build(k)    puts things on it: rocks, bridges, buildings, plants. k is the Kit of kit.py.
  TRAILS      {'name': dict(p=[(x, y, z), ...], w=.13)}: routes that must be drivable, for drive.mjs.
  SHOTS       {'name': ((eye), (target), field of view in degrees)}: pictures for build.py.
Regions meet in soft seams 0.3 m wide, and the TRUNK trails are cut through everything afterwards, so
a region has to leave them in place (they may be decorated, and crossed by decks with 16 cm of room)."""
import sys, os, math, importlib
import numpy as np
PI = math.pi
X0, X1, Y0, Y1, CELL = -9., 9., 0., 14., .01
W, D = round((X1 - X0) / CELL) + 1, round((Y1 - Y0) / CELL) + 1
REGIONS = ['mountain', 'quarry', 'town', 'gorge', 'village', 'forest', 'temple', 'canyon', 'dunes']

GREY, DARK, TERRA, STONE = (.42, .43, .45), (.33, .34, .36), (.6, .39, .26), (.95, .72, .42)  # tones of rock
TAN, COLD, WET, BROWN = (1.1, .92, .68), (.72, .74, .78), (.5, .5, .5), (.8, .6, .45)       # tones of boulders
# Boulders and stones, all scans: name, part, triangles.
ROCKS = {'slab': ('namaqualand_boulder_02', 0, 5000), 'wedge': ('namaqualand_boulder_03', 0, 5000), 'dome': ('namaqualand_boulder_04', 0, 5000), 'loaf': ('namaqualand_boulder_05', 0, 3000), 'long': ('namaqualand_boulder_06', 0, 3500),
         'a': ('namaqualand_boulders_01', 0, 1500), 'b': ('namaqualand_boulders_01', 1, 1500), **{f'r{i}': ('namaqualand_rocks_01', i, 600) for i in range(4)}, **{f's{i}': ('namaqualand_stones_01', i, 160) for i in range(5)}, **{f'm{i}': ('rock_moss_set_02', i, 1000) for i in range(7)}}
BIG = ['a', 'b', 'loaf', 'm0', 'm3', 'm4']; MID = ['r0', 'r1', 'r2', 'r3', 'm1', 'm2', 'm5']; SMALL = ['s0', 's1', 's2', 's3', 's4']; HUGE = ['slab', 'wedge', 'dome', 'long']

def smooth(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): return a + (b - a) * t
def noise(x, y, seed=0):
    """Smooth random hills between -1 and 1, one per metre."""
    x, y = np.broadcast_arrays(np.asarray(x, float), np.asarray(y, float)); i, j = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64); f, g = x - i, y - j
    def r(a, b): h = (a * 374761393 + b * 668265263 + seed * 974634777) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; return ((h ^ (h >> 16)) & 0xffff) / 32767.5 - 1
    f, g = f * f * f * (f * (f * 6 - 15) + 10), g * g * g * (g * (g * 6 - 15) + 10)
    return mix(mix(r(i, j), r(i + 1, j), f), mix(r(i, j + 1), r(i + 1, j + 1), f), g)
def fbm(x, y, seed=0, n=4): return sum(noise(x * 2 ** k, y * 2 ** k, seed + k) * .5 ** k for k in range(n)) / 1.6
def ridged(x, seed=0, y=0.): return 1 - np.abs(noise(x, y, seed)) * 1.6
def along(pts, x, y):
    """Distance to a line through points (x, y, value), and the value interpolated along it."""
    best = np.full(np.shape(x), 99.); val = np.zeros(np.shape(x))
    for a, b in zip(pts, pts[1:]):
        dx, dy = b[0] - a[0], b[1] - a[1]; t = np.clip(((x - a[0]) * dx + (y - a[1]) * dy) / max(dx * dx + dy * dy, 1e-12), 0, 1)
        d = np.hypot(x - a[0] - t * dx, y - a[1] - t * dy); m = d < best; best = np.where(m, d, best); val = np.where(m, mix(a[2], b[2], t), val)
    return best, val
def close(pts, s, reach=.5):
    """Like along, but only right next to the line, for long trails over the whole map."""
    best = np.full(s.X.shape, 99.); val = np.zeros(s.X.shape)
    for a, b in zip(pts, pts[1:]):
        i0, i1 = (int(np.clip(round((v - X0) / CELL), 0, W)) for v in (min(a[0], b[0]) - reach, max(a[0], b[0]) + reach)); j0, j1 = (int(np.clip(round((v - Y0) / CELL), 0, D)) for v in (min(a[1], b[1]) - reach, max(a[1], b[1]) + reach)); q = np.s_[j0:j1, i0:i1]; d, v = along([a, b], s.X[q], s.Y[q]); m = d < best[q]; best[q] = np.where(m, d, best[q]); val[q] = np.where(m, v, val[q])
    return best, val
def curve(pts, n=8):
    """Rounds a line of points (Catmull-Rom)."""
    p = np.array(pts, float); q = np.vstack([2 * p[0] - p[1], p, 2 * p[-1] - p[-2]]); out = []
    for i in range(1, len(q) - 2):
        for t in np.arange(n) / n: a, b, c, d = q[i - 1:i + 3]; out.append(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return [tuple(x) for x in out] + [tuple(p[-1])]
def blur(a, r):
    for ax in (0, 1):
        c = np.cumsum(np.pad(a, [(r + 1, r) if k == ax else (0, 0) for k in (0, 1)], 'edge'), ax); a = (np.take(c, range(2 * r + 1, c.shape[ax]), ax) - np.take(c, range(0, c.shape[ax] - 2 * r - 1), ax)) / (2 * r + 1)
    return a

# ---- What ties the regions together -------------------------------------------------------------
TRUNK = {
    # Once around, anticlockwise from the skid pad.
    'ring': curve([(5.3, 1.6, 0), (4.2, 1.35, .01), (3.0, 1.5, .02), (1.2, 1.9, .03), (-.8, 1.4, .02), (-2.8, 1.9, .02), (-4.0, 2.5, .03), (-4.4, 3.6, .05), (-5.0, 4.6, .06), (-5.6, 6.2, .10), (-5.2, 7.6, .12), (-5.6, 9.0, .15), (-5.5, 10.1, .22), (-4.3, 10.6, .20), (-3.0, 10.2, .10), (-1.6, 9.9, .05), (-.2, 9.7, .01), (1.6, 9.8, .05), (3.2, 9.2, .07), (4.4, 8.6, .08), (5.2, 7.4, .06), (5.0, 6.0, .05), (4.6, 4.6, .03), (5.2, 3.2, 0), (5.3, 1.6, 0)]),
    'west': curve([(-5.2, 7.6, .12), (-4.4, 7.5, .09), (-3.6, 7.2, .05), (-2.2, 6.8, .03)]),
    'east': curve([(2.2, 6.6, .03), (3.0, 6.5, .04), (3.8, 6.3, .05), (5.0, 6.0, .05)]),
    'south': curve([(-.8, 1.4, .02), (-.5, 2.3, .03), (-.4, 3.2, .03), (0., 4.3, .03), (0., 5.0, .03)]),
    'north': curve([(.3, 8.6, .04), (.2, 9.1, .04), (-.2, 9.7, .01)]),
}
TRUNK_W = .16
# High roads: decks and summits of neighbours have to end exactly here (x, y, height, heading of the way across).
LINKS = {
    'mountain-gorge': (3.0, 12.6, 1.35),   # a long suspension bridge from the mountain lands on the gorge's cliff top
    'gorge-temple': (-3.0, 12.5, .95),     # the cliff-top path reaches the temple's upper terrace
    'temple-canyon': (-7.4, 9.0, .62),     # the temple's side terrace meets the northern mesa
    'mountain-quarry': (6.6, 8.0, .10),    # the mine tunnel starts in the quarry and runs under the mountain
    'canyon-dunes': (-7.6, 4.0, .50),      # the southern mesa meets the rock beside the sand oval
    'forest-dunes': (-3.5, .9, .02),       # a second, low way between swamp and oval
    'forest-town': (3.0, 3.0, .04),        # a second way between forest and town
    'village-forest': (-1.9, 4.0, .02),    # the lake's outflow enters the forest here
}

# ---- Other worlds ------------------------------------------------------------------------------------------------
# WORLD=<name> builds worlds/<name>.py instead of the park. That file is read in here, so it may use everything above, and sets
#   TITLE, ABOUT              for the menu
#   X0, X1, Y0, Y1            whole metres, x centred on 0, y from 0
#   REGIONS, TRUNK, LINKS     as above; the regions are files in regions/ too
#   START = (x, y, heading)   where the truck starts; heading 0 looks along +y, positive turns left
#   SKY, SKY_GAIN, SUN        the name of a sky of Poly Haven (its own sun gives the direction), how bright it is, and the strength of the sun as red, green, blue
#   APRON = (height, relief)  the land beyond the edge
#   SOILS, GAINS              pictures for sand, mud, grav and moss, and what their colours are multiplied by
#   KINDS                     {1: 'snow', ...}: what sand (1), mud (2) and gravel (3) are to the tyres: a name in GROUND of web/ground.js
#   DIRT                      where bare ground is earth to the tyres, not rock: 'flat' (the usual), 'all' or 'none'
#   SOUNDS                    {'green': [(x0, x1, y0, y1, 0..1)], 'open': [...], 'bog': (x, y) or None, 'sea': 0..1}: birds and leaves, wind, frogs
#   SCANS, TEXTURES, SKY      each on a line of its own (fetch.py reads them): what fetch.py has to download on top
WORLD, OUTDOOR = os.environ.get('WORLD', 'park'), False
KEY_NAME = 'rocks' if WORLD == 'park' else WORLD
TITLE, ABOUT, START = 'Crawler park', 'Nine regions in one hall', (5.3, 1.1, 0.)
SKY, SKY_GAIN, SUN, APRON, SOILS, GAINS, KINDS, SCANS, TEXTURES = None, 1., (5.2, 4.5, 3.5), (.1, .3), {}, {}, {}, [], []
SOUNDS = {'green': [(-3.5, 3, 0, 4, 1), (-9, -3, 9, 14, 1), (-3.5, 3.5, 4, 9.3, .35), (3, 9, 0, 3.8, .3)], 'open': [(-9, -3.5, 0, 9, 1), (3, 9, 8, 14, .8)], 'bog': (-2.15, .56), 'sea': 0}
if WORLD != 'park':
    OUTDOOR = True; exec(compile(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'worlds', WORLD + '.py')).read(), WORLD, 'exec'))
    W, D = round((X1 - X0) / CELL) + 1, round((Y1 - Y0) / CELL) + 1

class Window:
    """A piece of the ground. Fields are arrays over X, Y (metres):
    h       height                                          sand, mud, grav, moss   0..1, what covers the rock
    tint    colour of the bare rock (.4 grey .. warm: (.98, .74, .43) is sandstone, (.37, .39, .43) grey rock)
    damp    0..1 darkens and shines                         level   height of the water surface, nan where dry
    road    distance outside a road or pad (negative on it)  flow    water speed, m/s, x and y
    n1, n2  ready-made noise: hills of 0.7 m and 0.17 m, about -1..1"""
    FIELDS = 'h sand mud grav moss tint damp level road flow n1 n2'.split()
    def __init__(s, whole, i0, i1, j0, j1):
        s.whole, s.i0, s.j0 = whole, i0, j0; sl = np.s_[j0:j1, i0:i1]; s.X, s.Y = whole.X[sl], whole.Y[sl]
        for f in s.FIELDS: setattr(s, f, getattr(whole, f)[sl].copy())
    def near(s, pts): return along(pts, s.X, s.Y)
    def carve(s, pts, half, soft=.1, bump=.006):
        """Cuts or fills a trail along points (x, y, height)."""
        d, v = s.near(pts); s.h = mix(v + bump * s.n2, s.h, smooth(half, half + soft, d)); s.level = np.where((d < half) & (s.h > s.level), np.nan, s.level); return d
    def plate(s, x, y, a, b, z, soft=.1):
        """A level place, half sizes a and b."""
        r = np.maximum(np.abs(s.X - x) - a, np.abs(s.Y - y) - b); s.h = mix(z + .003 * s.n2, s.h, smooth(0, soft, r))
    def raise_(s, h): s.h = np.maximum(s.h, h)
    def steps(s, a, b, half, n):
        """Stairs from (x, y, height) a to b with n treads. A rise up to 3 cm is fine, 2.5 is comfortable."""
        d, v = s.near([a, b]); t = (v - a[2]) / (b[2] - a[2]); q = np.clip(np.floor(t * n + .5) / n, 0, 1); s.h = np.where(d < half, mix(a[2], b[2], q), mix(v, s.h, smooth(half, half + .06, d)))
    def layers(s, h, thick, sharp=.75, seed=1):
        """Turns smooth heights into the ledges of layered rock, `thick` metres apart."""
        q = h / thick + .25 * noise(s.X * 1.3, s.Y * 1.3, seed); f = np.floor(q); return (f + smooth(sharp - .2, 1, q - f) - .25 * noise(s.X * 1.3, s.Y * 1.3, seed)) * thick
    def river(s, pts, half, depth, speed=.25, soft=.16):
        """A stream along points (x, y, height of the water). Digs its bed and fills it."""
        d, v = s.near(pts); e = d + .05 * s.n2 + .04 * s.n1 - half; bed = v - depth * smooth(.0, -min(half, .16), e) + .006 * s.n2
        s.h = np.where(e < 0, np.minimum(bed, s.h * 0 + bed), mix(bed, s.h, smooth(0, soft, e))); s.h = np.where((e > 0) & (e < soft), np.maximum(s.h, v + .004 + .02 * e / soft), s.h)
        on = e < .05; s.level = np.where(on, v, s.level); g = np.zeros((*d.shape, 2)); best = np.full(d.shape, 99.)
        for a, b in zip(pts, pts[1:]):
            k = along([(*a[:2], 0), (*b[:2], 0)], s.X, s.Y)[0]; m = k < best; best = np.where(m, k, best); u = np.array([b[0] - a[0], b[1] - a[1]]); L = max(np.hypot(*u), 1e-6); g[m] = u / L * (speed * (1 + 4 * max(0, a[2] - b[2]) / L))
        s.flow = np.where(on[..., None], g * smooth(0, -half, e)[..., None], s.flow); s.damp = np.maximum(s.damp, smooth(.16, 0, e)); s.grav = np.maximum(s.grav, .9 * smooth(.05, -.03, e)); return e
    def pool(s, x, y, a, b, level, depth, soft=.18, rough=1.):
        """Still water in an oval of half sizes a and b. Fords are at most 5 cm deep; deeper than 7 cm drowns the truck."""
        e = (np.hypot((s.X - x) / a, (s.Y - y) / b) - 1) * min(a, b) + rough * (.05 * s.n2 + .12 * s.n1); bed = level - depth * smooth(0, -min(a, b) * .7, e) + .006 * s.n2
        s.h = np.where(e < 0, bed, mix(bed, s.h, smooth(0, soft, e))); s.h = np.where((e > 0) & (e < soft), np.maximum(s.h, level + .004 + .02 * e / soft), s.h); on = e < .05; s.level = np.where(on, level, s.level); s.flow = np.where(on[..., None], s.flow * .25, s.flow); s.damp = np.maximum(s.damp, smooth(.16, 0, e)); return e
    def pave(s, pts, half):
        """Flat ground for a road along points (x, y, height); lay the road itself with k.road."""
        d, v = s.near(pts); s.h = mix(v, s.h, smooth(half, half + .1, d)); s.road = np.minimum(s.road, d - half)
    def pave_oval(s, x, y, a, b, z=0.):
        e = (np.hypot((s.X - x) / a, (s.Y - y) / b) - 1) * min(a, b); s.h = mix(z, s.h, smooth(0, .1, e)); s.road = np.minimum(s.road, e)
    def tunnel(s, pts, half, high=.19, soft=.05, crown=None):
        """A tunnel along points (x, y, height of its floor) under the ground as it is now; so call it after shaping
        the hill. Where less than 3 cm of rock would be left on top it becomes an open cutting. What was
        the hill is still drivable. crown: how much lower the ceiling is at the sides (default 40 %)."""
        old = s.h.copy(); d, v = s.near(pts); w = half * (1 + .1 * s.n2); s.h = np.where(d < half + soft + .1, np.minimum(s.h, mix(v + .006 * s.n2, s.h, smooth(w, w + soft, d))), s.h)
        e = np.clip(d / (half + soft), 0, 1); roof = v + high * (1 - (crown if crown is not None else .4) * e ** 2.4) + .012 * s.n2; on = (d < half + soft + .02) & (old - roof > .03) & (s.h < old - .012)
        s.whole.covers.append(dict(i0=s.i0, j0=s.j0, on=on, top=old, bot=np.minimum(roof, old - .03), tint=s.tint.copy(), m=np.stack([s.sand, s.mud, s.grav, s.moss], -1)))
        s.level = np.where(d < half, np.where(v > np.nan_to_num(s.level, nan=-9), np.nan, s.level), s.level); return on
    def fall(s, a, b, top, bottom, amount=1.):
        """A waterfall off the line a-b (x, y each; the water leaves to the right-hand side of a->b), from height top to the water at bottom."""
        s.whole.falls.append(dict(a=list(a), b=list(b), top=top, bottom=bottom, amount=amount))

class World:
    def __init__(s):
        s.X, s.Y = np.meshgrid(X0 + np.arange(W) * CELL, Y0 + np.arange(D) * CELL); s.n1, s.n2 = fbm(s.X * 1.4, s.Y * 1.4, 3), fbm(s.X * 6, s.Y * 6, 9); z = np.zeros((D, W))
        s.h = .012 * s.n1 + .006 * s.n2 + .02; s.sand, s.mud, s.grav, s.moss, s.damp = (z.copy() for _ in range(5)); s.tint = np.full((D, W, 3), .4); s.level = np.full((D, W), np.nan); s.road = np.full((D, W), 9.); s.flow = np.zeros((D, W, 2)); s.covers, s.falls, s.mods = [], [], []
    def window(s, b, pad=.5): i = lambda v, o, n: int(np.clip(round((v - o) / CELL), 0, n)); return Window(s, i(b[0] - pad, X0, W), i(b[1] + pad, X0, W) + (b[1] + pad >= X1), i(b[2] - pad, Y0, D), i(b[3] + pad, Y0, D) + (b[3] + pad >= Y1))

def lay(only=None):
    """Lays out all regions that exist (or only the named ones), then the trunk trails."""
    s = World(); sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); mods = []
    for n in REGIONS:
        if (only and n not in only) or not os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'regions', n + '.py')): continue
        mods.append(importlib.import_module('regions.' + n))
    total = np.zeros((D, W)); base = {f: getattr(s, f).copy() for f in ('h', 'sand', 'mud', 'grav', 'moss', 'damp', 'tint', 'flow')}; acc = {f: np.zeros_like(a) for f, a in base.items()}; best = np.full((D, W), .02); road, level = s.road.copy(), s.level.copy(); wob = .1 * noise(s.X * 1.1, s.Y * 1.1, 91) + .05 * s.n2
    for m in mods:
        w = s.window(m.BOUNDS); m.land(w); x0, x1, y0, y1 = m.BOUNDS; sl = np.s_[w.j0:w.j0 + w.h.shape[0], w.i0:w.i0 + w.h.shape[1]]; q = wob[sl]
        inside = np.min([np.full(w.h.shape, 9.) if x0 <= X0 else w.X - x0 + q, np.full(w.h.shape, 9.) if x1 >= X1 else x1 - w.X - q, np.full(w.h.shape, 9.) if y0 <= Y0 else w.Y - y0 + q, np.full(w.h.shape, 9.) if y1 >= Y1 else y1 - w.Y - q], 0); k = smooth(-.15, .15, inside)
        for f in acc: a = getattr(w, f); acc[f][sl] += a * (k if a.ndim == 2 else k[..., None])
        total[sl] += k; top = k > best[sl]; best[sl] = np.maximum(best[sl], k); road[sl] = np.where(top, w.road, road[sl]); level[sl] = np.where(top, w.level, level[sl])
    rest = np.clip(1 - total, 0, 1); n = np.maximum(total + rest, 1e-6)
    for f, a in acc.items(): e = (lambda q: q if a.ndim == 2 else q[..., None]); setattr(s, f, (a + base[f] * e(rest)) / e(n))
    s.road, s.level, s.mods = road, level, mods
    for name, p in TRUNK.items():
        d, v = close(p, s); t = smooth(TRUNK_W, TRUNK_W + .12, d); t = np.where(s.road < .02, 1, t); t = np.maximum(t, 0); s.h = mix(v + .005 * s.n2, s.h, t); s.moss *= smooth(TRUNK_W - .04, TRUNK_W + .1, d)
    s.trunk = np.min([close(p, s)[0] for p in TRUNK.values()], 0)
    # Where water ends without a bank, as between two regions, its surface bends down to the ground there, but not at a
    # waterfall. Then it goes on a little way into the ground.
    lip = np.min([np.full((D, W), 9.)] + [close([(*f['a'], 0), (*f['b'], 0)], s)[0] for f in s.falls], 0) > .2
    for i in range(24):
        for ax in (0, 1):
            for k in (-1, 1): q = np.roll(s.level, k, ax); s.level = np.where(np.isnan(s.level) & (s.h > q), q, np.where(np.isnan(s.level) & (s.h > q - .09) & (np.roll(s.h, k, ax) < q) & lip, q - .006, s.level)) if i < 16 else np.where(np.isnan(s.level) & (s.h > q), q, s.level)
    s.level = np.where(s.h > s.level + .15, np.nan, s.level)  # goes on a little under the bank, so its edge is where they meet
    if OUTDOOR:  # a bank all round keeps the truck in; trails stay half a metre away from the edge
        e = np.min([s.X - X0, X1 - s.X, s.Y - Y0, Y1 - s.Y], 0); k = smooth(.34 + .05 * s.n1, .02, e); s.h += k * (.32 + .1 * s.n1) + .03 * k * s.n2; s.level = np.where((e < .3) & (s.h > s.level), np.nan, s.level)
    gy, gx = np.gradient(s.h, CELL); s.steep = np.sqrt(gx ** 2 + gy ** 2)
    # Edges of rock are paler, its folds darker.
    ridge = np.clip((s.h - blur(s.h, 4)) / .02, -1, 1) * .55 + np.clip((s.h - blur(s.h, 14)) / .06, -1, 1) * .45; s.tint = np.clip(s.tint * (1 + .7 * ridge)[..., None], .02, 1); s.tint *= (1 - .38 * np.clip(s.damp, 0, 1))[..., None]
    for f in ('sand', 'mud', 'grav', 'moss', 'damp'): setattr(s, f, np.clip(getattr(s, f), 0, 1))
    s.mud *= 1 - s.moss; s.sand *= 1 - s.grav * .8; s.grav *= 1 - s.moss
    return s

def draw(s, path, box=(X0, X1, Y0, Y1)):
    """Hill-shaded map with trails, for a quick look."""
    from PIL import Image, ImageDraw
    a, b = (int((v - X0) / CELL) for v in box[:2]); c, d = (int((v - Y0) / CELL) for v in box[2:]); gy, gx = np.gradient(s.h, CELL); lit = np.clip(.75 + .45 * (gx * .6 + -gy * .5) / np.sqrt(1 + gx ** 2 + gy ** 2), .15, 1.3)[..., None]
    col = s.tint * 1.3; col = mix(col, np.array([.8, .65, .4]), s.sand[..., None]); col = mix(col, np.array([.3, .22, .15]), s.mud[..., None]); col = mix(col, np.array([.55, .52, .48]), s.grav[..., None] * .8); col = mix(col, np.array([.3, .45, .15]), s.moss[..., None]); col = np.where((s.road < 0)[..., None], .25, col) * lit
    wet = np.nan_to_num(s.level, nan=-9) > s.h; col = np.where(wet[..., None], mix(np.array([.2, .45, .5]), np.array([.05, .15, .3]), np.clip((np.nan_to_num(s.level) - s.h) / .15, 0, 1)[..., None]), col)
    for lev in np.arange(.1, 3, .1): e = np.abs(s.h - lev) < .004 * np.maximum(s.steep, .3); col[e] *= .75
    im = Image.fromarray((np.clip(col[c:d, a:b][::-1], 0, 1) * 255).astype('u1')); k = max(1, round(1400 / im.width)); im = im.resize((im.width * k, im.height * k), Image.LANCZOS); g = ImageDraw.Draw(im); P = lambda x, y: ((x - box[0]) / CELL * k, (box[3] - y) / CELL * k)
    for p in TRUNK.values(): g.line([P(*q[:2]) for q in p], (255, 255, 255), 2)
    for m in s.mods:
        x0, x1, y0, y1 = m.BOUNDS; g.rectangle((*P(x0, y1), *P(x1, y0)), outline=(255, 80, 80))
        for t in getattr(m, 'TRAILS', {}).values(): g.line([P(*q[:2]) for q in t['p']], (255, 230, 60), 2)
    for n, (x, y, z) in LINKS.items(): q = P(x, y); g.ellipse((q[0] - 5, q[1] - 5, q[0] + 5, q[1] + 5), outline=(0, 255, 255), width=2)
    for c_ in s.covers: ys, xs = np.nonzero(c_['on'][::8, ::8]); [g.point(P(X0 + (c_['i0'] + i * 8) * CELL, Y0 + (c_['j0'] + j * 8) * CELL), (255, 0, 255)) for i, j in zip(xs, ys)]
    im.save(path)
if __name__ == '__main__': draw(lay(), sys.argv[1], tuple(map(float, sys.argv[2:6])) if len(sys.argv) > 5 else (X0, X1, Y0, Y1))
