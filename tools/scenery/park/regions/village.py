"""The middle of the park: a lake with a rocky island and its lighthouse, a stilt village on three levels, a
watermill, a sunken wreck, a beaver dam. The helpers at the top are also used by gorge.py and forest.py."""
import math
import numpy as np
import frame as C
from frame import *

NAME, BOUNDS = 'village', (-3.5, 3.5, 4., 9.3)
OLD, GREYW, WARMW, DARKW = (.78, .7, .6), (.72, .74, .74), (1., .82, .6), (.45, .38, .32)  # tones of wood
DARKROCK, MOSSY = (.23, .245, .26), (.31, .30, .245)

# ==== Helpers ==================================================================================================
def rot(yaw=0., pitch=0., roll=0.):
    """Turn about z after x after y, like k.box."""
    c, s = math.cos(yaw), math.sin(yaw); Z = np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]); c, s = math.cos(pitch), math.sin(pitch); X = np.array([[1, 0, 0], [0, c, -s], [0, s, c]]); c, s = math.cos(roll), math.sin(roll); return Z @ X @ np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def dome(w, x, y, a, b, h, seed=0, edge=.4, rough=.28):
    """A hill: flat on top, `edge` of its radius is slope."""
    r = np.hypot((w.X - x) / a, (w.Y - y) / b) + rough * fbm(w.X * 2.6 + seed, w.Y * 2.6, seed) * .8; return h * smooth(1., 1. - edge, r)
def pieces(p, z, reach=.12):
    """The parts of a trail that lie on the ground, given the ground's height as a function."""
    out, now = [], []
    for q in p:
        if abs(z(q[0], q[1]) - q[2]) < reach: now.append(q)
        else:
            if len(now) > 1: out.append(now)
            now = []
    return out + ([now] if len(now) > 1 else [])
def keep_free(k, trails, reach=.11):
    """Makes k.scatter and k.strew keep off these trails, where they run on the ground, like off the trunk."""
    w = k.w
    for t in trails.values():
        p = curve(t['p'], 4) if len(t['p']) > 2 and t.get('round', True) else [tuple(mix(np.array(a, float), np.array(b, float), f)) for a, b in zip(t['p'], t['p'][1:]) for f in np.arange(4) / 4] + [t['p'][-1]]
        for q in pieces(p, k.ground, reach): w.trunk = np.minimum(w.trunk, C.close(q, w)[0] + C.TRUNK_W - t.get('w', .13) - .035)
def cavern(w, ways, high=.21, soft=.05):
    """Like w.tunnel, but for several passages (points, half width) that meet, in one go."""
    old = w.h.copy(); e = np.full(old.shape, 9.); v = np.zeros(old.shape); H = np.full(old.shape, .15)
    for p, half in ways: d, z = w.near(p); m = d - half < e; e = np.where(m, d - half, e); v = np.where(m, z, v); H = np.where(m, half, H)
    e = e + .012 * w.n2; w.h = np.where(e < soft + .1, np.minimum(old, mix(v + .006 * w.n2, old, smooth(0, soft, e))), old); q = np.clip(1 + e / H, 0, 1.3); roof = v + high * (1 + .5 * (H - .13)) * (1 - .4 * q ** 2.6) + .02 * w.n2; on = (e < soft + .045) & (old - roof > .03)
    w.whole.covers.append(dict(i0=w.i0, j0=w.j0, on=on, top=old + np.where(w.h > old - .012, .0015, 0), bot=np.minimum(roof, old - .03), tint=w.tint.copy(), m=np.stack([w.sand, w.mud, w.grav, w.moss], -1))); w.level = np.where(on, np.nan, w.level); return on
def rim(w, n=5):
    """Lets the water reach a few cells in under the banks, so that its edge is where the ground cuts it and not a flight of steps."""
    for _ in range(n):
        l = np.nan_to_num(w.level, nan=-9); m = np.full(l.shape, -9.)
        for a, b in ((1, 0), (-1, 0), (1, 1), (-1, 1)): m = np.maximum(m, np.roll(l, a, b))
        w.level = np.where(np.isnan(w.level) & (m > -8) & (w.h > m) & (w.h < m + .06), m, w.level)
def join(w, e, before, level):
    """Takes away the banks that a river made inside a pool. e: what w.pool gave back, before: the ground just after it."""
    inn = e < 0; w.h = np.where(inn, np.minimum(w.h, before), w.h); w.level = np.where(inn, level, w.level)
def cling(k, n, box, size=(.12, .34), tone=(.6, .62, .62), kinds=None, steep=(.9, 9.), out=(.05, .12)):
    """Boulders half sunk into slopes and walls, so that no hill is a smooth heap."""
    kinds = kinds or BIG + ['m1', 'm2', 'm5', 'wedge']; done = []; r = k.rnd
    for _ in range(n * 40):
        if len(done) >= n: break
        x, y, s = r.uniform(*box[:2]), r.uniform(*box[2:]), r.uniform(*size)
        if not steep[0] < k.at('steep', x, y) < steep[1] or k.at('trunk', x, y) < C.TRUNK_W + s * .42 or k.at('level', x, y) > k.at('h', x, y) + .02 or any(math.hypot(x - a, y - b) < .62 * (s + c) / 2 for a, b, c in done): continue
        done.append((x, y, s)); k.rock(kinds[r.integers(len(kinds))], x, y, s, s * r.uniform(*out) / .3, None, (r.uniform(-.5, .5), r.uniform(-.5, .5)), tone, k.ground(x, y))
def both(k, mat, V, T, U, c=(1, 1, 1), hit=None, thick=.0014):
    """Cloth: a sheet that is seen from both sides."""
    V = np.array(V, float); T = np.array(T, int); n = np.zeros_like(V); f = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); [np.add.at(n, T[:, i], f) for i in range(3)]; n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); k.put(mat, V + n * thick / 2, T, U, c, hit); k.put(mat, V - n * thick / 2, T[:, ::-1], U, np.array(c) * .85, hit)
def tube(k, pts, r0, r1, mat, n=8, tint=(1, 1, 1), hit=None, m=.2, power=1., bumps=.12):
    """A root or limb through points, in one piece."""
    P = np.array(pts, float); K = len(P); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; V, U = [], []; d0 = P[1] - P[0]; a = np.cross(d0, [.3, .2, 1.]); a /= np.linalg.norm(a); o = k.rnd.uniform(0, 6)
    for j in range(K):
        d = P[min(j + 1, K - 1)] - P[max(j - 1, 0)]; d /= np.linalg.norm(d); a = a - d * (a @ d); a /= np.linalg.norm(a); b = np.cross(d, a); r = mix(r0, r1, (j / (K - 1)) ** power)
        for i in range(n + 1): t = i / n * 2 * PI; V.append(P[j] + (a * math.cos(t) + b * math.sin(t)) * r * (1 + bumps * math.sin(i % n * 2.3 + j * .9 + o))); U.append((i / n * max(1, round(2 * PI * r0 / m)), L[j] / m + o))
    T = [t for j in range(K - 1) for i in range(n) for p in (j * (n + 1) + i,) for t in ([p, p + 1, p + n + 2], [p, p + n + 2, p + n + 1])]
    for j, s in ((0, 1), (K - 1, -1)): q = len(V); V += [V[j * (n + 1) + i] for i in range(n)]; U += [(.5 + .4 * math.cos(i / n * 2 * PI), .5 + .4 * math.sin(i / n * 2 * PI)) for i in range(n)]; T += [[q, q + i + 1, q + i][::s] for i in range(1, n - 1)]
    k.put(mat, V, T, U, tint, hit)
def tufts(k, n, box, L=(.02, .055), on=None, tones=((1.3, 1., .8), (.9, .8, .7), (2.2, 1.25, .8), None), blades=6):
    """Tufts of grass."""
    r = k.rnd; done = 0
    for _ in range(n * 12):
        if done >= n: break
        x, y = r.uniform(*box[:2]), r.uniform(*box[2:])
        if k.at('steep', x, y) > 1.6 or k.at('road', x, y) < .03 or k.at('trunk', x, y) < C.TRUNK_W * (1.1 if r.random() < .8 else .75) or k.at('level', x, y) > k.at('h', x, y) + .01 or (on and r.random() > k.at(on, x, y)): continue
        done += 1; g = k.ground(x, y); c = tones[r.integers(len(tones))]; mat, c = ('rope', np.array([1.5, 1.35, .9])) if c is None else ('green', np.array(c)); l = r.uniform(*L)
        for i in range(blades): t = r.uniform(0, 2 * PI); d = np.array([math.cos(t) * .45, math.sin(t) * .45, 1]) * l * r.uniform(.6, 1.1); p = np.array([x + .006 * math.cos(t), y + .006 * math.sin(t), g - .003]); k.rod(p, p + d, .0016, mat, .0003, 3, c * r.uniform(.6, 1.25))
def disc(k, x, y, z, r, mat, tint=(1, 1, 1), n=7, cut=.12, tilt=.06):
    """A leaf on the water: a disc with a notch."""
    o = k.rnd.uniform(0, 6.3); a, b = k.rnd.uniform(-tilt, tilt, 2); V = [(x, y, z)] + [(x + r * math.cos(o + t), y + r * math.sin(o + t), z + r * (a * math.cos(t) + b * math.sin(t))) for t in np.linspace(cut, 2 * PI - cut, n + 1)]; k.put(mat, V, [[0, i, i + 1] for i in range(1, n + 1)], [(v[0] * 4, v[1] * 4) for v in V], tint)
def lilies(k, x, y, n, spread, z=.003):
    for _ in range(n):
        a, b = x + k.rnd.normal(0, spread), y + k.rnd.normal(0, spread)
        if not k.at('level', a, b) > k.at('h', a, b) + .01: continue
        disc(k, a, b, k.at('level', a, b) + z, k.rnd.uniform(.012, .03), 'green', np.array([1, 1.1, .7]) * k.rnd.uniform(.7, 1.5))
        if k.rnd.random() < .16: [k.rod((a, b, z), (a + .009 * math.cos(t), b + .009 * math.sin(t), z + .011), .0035, 'white', .0008, 4, (1, .72, .8)) for t in np.arange(6) * 1.05]
def reeds(k, x, y, n, spread, L=(.07, .16), heads=.3):
    """Reed and cattails in and beside the water."""
    r = k.rnd
    for _ in range(n):
        a, b = x + r.normal(0, spread), y + r.normal(0, spread)
        if k.at('trunk', a, b) < C.TRUNK_W * .9: continue
        g = k.ground(a, b); l = r.uniform(*L); d = np.array([r.normal(0, .12), r.normal(0, .12), 1]) * l; mat, t = ('green', np.array([1.5, .95, .8]) * r.uniform(.5, 1.3)) if r.random() < .75 else ('rope', np.array([1.4, 1.25, .8])); p = np.array([a, b, g - .01]); k.rod(p, p + d, .0022, mat, .0006, 3, t)
        if r.random() < heads: k.rod(p + d * .8, p + d * .98, .0042, 'bark', .0038, 5, (.9, .55, .35))
def post(k, x, y, z, r=.008, tint=(.6, .5, .4), hit='solid', foot=.04): k.rod((x, y, k.ground(x, y) - foot), (x, y, z), r * k.rnd.uniform(.9, 1.15), 'stick', None, 6, np.array(tint) * k.rnd.uniform(.8, 1.15), .15, hit)
def walk(k, line, half=.1, rails='lr', legs=.33, tone=GREYW, mat='plank', brace=True, bare=()):
    """A boardwalk: planks on beams and posts. rails: which sides, l and r as you go. bare: stretches (from, to) in metres without rails."""
    P, L, at = k._run(line); rnd = k.rnd; end = L[-1]
    def side(s, f, z=0.): p = at(np.clip(s, 0, end)); e = at(min(s + .03, end)) - at(max(s - .03, 0)); return p + np.array([-e[1], e[0], 0]) / max(math.hypot(e[0], e[1]), 1e-6) * f + [0, 0, z]
    for s in np.arange(.014, end, .0305):
        d = at(min(s + .03, end)) - at(max(s - .03, 0)); d /= np.linalg.norm(d); wd = half + rnd.uniform(-.003, .018); t = np.array(tone) * rnd.uniform(.55, 1.15) * (1, rnd.uniform(.94, 1.03), rnd.uniform(.88, 1.05)); k.box(side(s, rnd.uniform(-.005, .005), -.004), (.0136, wd, .0042), mat, math.atan2(d[1], d[0]) + rnd.uniform(-.04, .04), 0, -math.asin(np.clip(d[2], -1, 1)), t, .3)
    n = max(1, round(end / legs))
    for f in (half * .82, -half * .82): k.pipe([tuple(side(end * i / (2 * n), f, -.016)) for i in range(2 * n + 1)], .0065, 'stick', 5, (.6, .5, .4))
    for i in range(n + 1):
        s = min(max(end * i / n, .02), end - .02); a, b = side(s, half + .006), side(s, -half - .006); hi = [(f in rails) and not any(u <= s <= v for u, v in bare) for f in 'lr']
        for q, r in zip((a, b), hi):
            if legs < 9 and q[2] - k.ground(q[0], q[1]) > -.02: post(k, q[0], q[1], q[2] + (rnd.uniform(.055, .075) if r else .006), .0065, hit=None)
        k.rod(side(s, half + .02, -.024), side(s, -half - .02, -.024), .005, 'stick', None, 5, (.55, .45, .36)); g = k.ground(*a[:2])
        if brace and legs < 9 and a[2] - g > .2: k.rod((*a[:2], g + .03), (*b[:2], b[2] - .04), .004, 'stick', None, 5, (.55, .46, .38)); k.rod((*b[:2], g + .03), (*a[:2], a[2] - .04), .004, 'stick', None, 5, (.5, .42, .35))
    for f, sg in (('l', 1), ('r', -1)):
        if f not in rails: continue
        m = max(2, int(end / .06))
        for z, r_ in ((.052, .0026), (.03, .0018)):
            for i in range(m):
                s0, s1 = end * i / m, end * (i + 1) / m
                if any(u <= (s0 + s1) / 2 <= v for u, v in bare): continue
                k.rod(side(s0, sg * (half + .006), z - .004 * abs(math.sin(PI * s0 / end * n))), side(s1, sg * (half + .006), z - .004 * abs(math.sin(PI * s1 / end * n))), r_, 'rope', None, 4)
    k.deckway(line, half)
def deck(k, x, y, a, b, z, yaw=0., rails='', tone=GREYW, legs=(2, 2), hit='deck', cross=True, mat='plank', clear=()):
    """A platform of planks with half sizes a, b. rails: any of xXyY for its four edges (y is the edge at -b)."""
    R = rot(yaw); T = lambda u, v, e=0.: np.array([x, y, z + e]) + R @ [u, v, 0]; rnd = k.rnd; n = max(1, round(2 * a / .031))
    for i in range(n): u = -a + (i + .5) * 2 * a / n; k.box(T(u, rnd.uniform(-.004, .004), -.004), (a / n * .94, b + rnd.uniform(0, .012), .0045), mat, yaw + rnd.uniform(-.012, .012), 0, 0, np.array(tone) * rnd.uniform(.55, 1.15), .3)
    for v in np.linspace(-b * .88, b * .88, max(2, round(b / .1))): k.rod(T(-a - .012, v, -.016), T(a + .012, v, -.016), .0075, 'stick', None, 6, (.6, .5, .4))
    k.box((x, y, z - .008), (a, b, .011), 'none', yaw, hit=hit); us, vs = np.linspace(-a * .94, a * .94, legs[0]), np.linspace(-b * .94, b * .94, legs[1])
    for u in us:
        for v in vs:
            p = T(u, v)
            if p[2] - k.ground(*p[:2]) > .02 and all(k.off(p[0], p[1], q) > h for q, h in clear): post(k, p[0], p[1], z - .012, .009)
    if cross:
        for u in us: p, q = T(u, -b * .94), T(u, b * .94); g = max(k.ground(*p[:2]), k.ground(*q[:2])); g < z - .18 and (k.rod((*p[:2], g + .03), (*q[:2], z - .03), .0045, 'stick', None, 5, (.55, .46, .38)), k.rod((*q[:2], g + .03), (*p[:2], z - .03), .0045, 'stick', None, 5, (.5, .42, .35)))
    for s, (p, q) in dict(x=((-a, -b), (-a, b)), X=((a, -b), (a, b)), y=((-a, -b), (a, -b)), Y=((-a, b), (a, b))).items():
        if s not in rails: continue
        p, q = T(*p), T(*q); m = max(1, round(np.linalg.norm(q - p) / .11)); J = [mix(p, q, i / m) for i in range(m + 1)]; [k.rod(j - [0, 0, .01], j + [0, 0, .066], .004, 'stick', None, 5, (.7, .6, .5)) for j in J]; [k.rod(p + [0, 0, e], q + [0, 0, e], .003, 'stick', None, 5, (.75, .62, .5)) for e in (.035, .062)]
def lantern(k, x, y, z, watts=2., arm=None, tall=.13):
    """A lamp on a post, or hanging at (x, y, z) if tall is 0."""
    if tall: k.rod((x, y, z - .02), (x, y, z + tall), .0035, 'stick', .003, 5, (.55, .45, .36)); d = np.array(arm or (.03, 0)); k.rod((x, y, z + tall - .006), (x + d[0], y + d[1], z + tall), .0022, 'stick', None, 4); x, y, z = x + d[0], y + d[1], z + tall - .022
    k.rod((x, y, z + .01), (x, y, z + .022), .001, 'black', None, 4); k.rod((x, y, z + .008), (x, y, z + .013), .0095, 'rust', .003, 6); k.rod((x, y, z - .012), (x, y, z - .009), .008, 'rust', None, 6); k.bulb((x, y, z - .001), .0065); [k.rod((x + .0075 * math.cos(t), y + .0075 * math.sin(t), z - .01), (x + .0075 * math.cos(t), y + .0075 * math.sin(t), z + .009), .0008, 'black', None, 3) for t in np.arange(4) * PI / 2]
    if watts: k.light((x, y, z - .016), (x, y + .001, z - .4), watts, angle=2.6)
def house(k, x, y, z, yaw, w=.15, d=.12, h=.17, roof='iron', tone=OLD, hit='deck', lit='yY', door='y', pitch=.62, chimney=True, core=None, over=.028, lamp=True):
    """A small house of planks. w, d half sizes, h height of the walls; the ridge runs along w. door, lit: edges with a
    door and with lit windows (y is the front at -d). core: 'none' leaves the inside empty."""
    R = rot(yaw); T = lambda u, v, e=0.: np.array([x, y, z + e]) + R @ [u, v, 0]; rnd = k.rnd; tn = lambda q=1.: np.array(tone) * rnd.uniform(.6, 1.12) * q * (1, rnd.uniform(.95, 1.03), rnd.uniform(.9, 1.05)); up = d * pitch
    if core != 'none': k.box(T(0, 0, h / 2), (w * .97, d * .97, h / 2), 'black', yaw)
    k.box(T(0, 0, h / 2), (w, d, h / 2 + .02), 'none', yaw, hit=hit)
    for sg in (-1, 1):
        n = max(3, round(h / .02))
        for i in range(n): e = (i + .5) * h / n; k.box(T(0, sg * d, e), (w * rnd.uniform(.985, 1.01), .0045, h / n * .55), 'plank', yaw, -sg * .12, 0, tn(), .35)
        m = max(4, round(2 * d / .021))
        for i in range(m): v = -d + (i + .5) * 2 * d / m; g = up * (1 - abs(v) / d); k.box(T(sg * w, v, (h + g) / 2), (.0045, d / m * .93, (h + g) / 2), 'plank', yaw, tint=tn(.95), m=.35)
        [k.rod(T(s2 * w, sg * d, -.004), T(s2 * w, sg * d, h), .0065, 'stick', None, 6, (.55, .44, .34)) for s2 in (-1, 1)]
    a = math.atan2(up, d); L = (d + over) / math.cos(a)
    for sg in (-1, 1):
        mid = lambda t, e=0.: T(0, sg * (d + over) * t, h + up - (d + over) * t * math.tan(a) + .006 + e)
        if roof == 'thatch':
            k.box(mid(.5), (w + over * .8, L / 2, .005), 'bark', yaw, -sg * a, 0, (1.5, 1.2, .7), .2)
            for i in range(5):
                t0, t1 = i / 5 - .04, (i + 1) / 5 + .06; c = max(8, round((w + over) / .0085))
                for j in range(c): u = -(w + over) + (j + .5) * 2 * (w + over) / c + rnd.uniform(-.004, .004); q = np.array([2.7, 2.15, 1.25]) * rnd.uniform(.5, 1.15); k.rod(mid(max(t0, 0), .008) + R @ [u, 0, 0], mid(t1 + rnd.uniform(-.03, .03), .010 + rnd.uniform(0, .004)) + R @ [u + rnd.uniform(-.006, .006), 0, 0], .0066, 'stick', .004, 4, q, .1)
        elif roof == 'shingle':
            n = 8
            for i in range(n):
                t = (i + .55) / n; c = max(5, round((w + over) / .021))
                for j in range(c): u = -(w + over) + (j + .5) * 2 * (w + over) / c; k.box(mid(t, .003) + R @ [u, 0, rnd.uniform(-.001, .002)], ((w + over) / c * .95, L / n * .72, .0024), 'plank', yaw + rnd.uniform(-.03, .03), -sg * (a - .1), 0, np.array(tone) * rnd.uniform(.4, .95), .3)
        else: k.box(mid(.5), (w + over, L / 2, .004), roof, yaw, -sg * a, 0, (.8, .56, .44) if roof == 'iron' else (.85, .8, .75), .22)
        for s2 in (-1, 1): k.box(mid(.5, -.006) + R @ [s2 * (w + over * .9), 0, 0], (.0035, L / 2, .007), 'plank', yaw, -sg * a, 0, tn(.8))
    k.rod(T(-w - over, 0, h + up + .012), T(w + over, 0, h + up + .012), .007, 'bark' if roof == 'thatch' else 'stick', None, 6, (1.6, 1.3, .8) if roof == 'thatch' else (.5, .42, .36))
    def wall(s, u, e): q = {'y': (u, -d - .006), 'Y': (u, d + .006), 'x': (-w - .006, u), 'X': (w + .006, u)}[s]; return T(*q, e), yaw + (0 if s in 'yY' else PI / 2)
    for s in dict.fromkeys(lit + door):
        span = w if s in 'yY' else d; du = -span * .38 if s in door else 0
        if s in door:
            c, r = wall(s, span * .4, .055); k.box(c, (.031, .003, .056), 'black', r); [k.box(wall(s, span * .4 + q, .055)[0], (.0085, .0045, .053), 'plank', r, tint=np.array([.5, .75, .72]) * rnd.uniform(.7, 1.1)) for q in (-.0185, 0, .0185)]; [k.box(wall(s, span * .4 + q, .056)[0], (.0035, .007, .06), 'plank', r, tint=OLD) for q in (-.032, .032)]; k.box(wall(s, span * .4, .117)[0], (.037, .008, .004), 'plank', r, tint=OLD)
            if lamp: c = wall(s, span * .4 - .052, .118)[0]; c = c + (c - T(0, 0, .118)) * .06; lantern(k, *c, 1.2, tall=0)
        if s in lit:
            c, r = wall(s, du, h * .56); k.box(c, (.023, .002, .021), 'bulb', r); [k.box(wall(s, du + q, h * .56)[0], (.0024, .006, .025), 'plank', r, tint=OLD) for q in (-.024, 0, .024)]; [k.box(wall(s, du, h * .56 + q)[0], (.027, .006, .0024), 'plank', r, tint=OLD) for q in (-.023, 0, .023)]
            [k.box(wall(s, du + q * .041, h * .56)[0], (.014, .004, .024), 'plank', r + q * .2, tint=np.array([.4, .62, .66]) * rnd.uniform(.7, 1.2)) for q in (-1, 1)]
    if chimney: c = T(w * .5, d * .35, h + up * .75); [k.box(c + [0, 0, .012 * i], (.014, .014, .0056), 'stone', yaw + rnd.uniform(-.1, .1), tint=np.array([.7, .6, .5]) * rnd.uniform(.7, 1.1)) for i in range(6)]; k.rod(c + [0, 0, .07], c + [0, 0, .095], .006, 'rust', None, 7)
def boat(k, x, y, z, yaw, L=.2, B=.065, H=.055, roll=0., pitch=0., tone=(.85, .68, .5), rows=5, gone=(), stern=False, hit=None, seats=True, trim=None):
    """An open boat of planks, half length L, half width B; bow towards +x. Returns the function that places points in it."""
    R = rot(yaw, roll, pitch); O = np.array([x, y, z]); T = lambda u, v, e: O + R @ [u, v, e]; rnd = k.rnd
    def skin(f, g, s): wd = B * ((1 - abs(f) ** 2.4) ** .7 if f > 0 or not stern else 1 - .25 * abs(f) ** 2) * (.25 + .75 * g ** .6); return T(f * L * (1 + .07 * g), s * wd, H * g ** 1.4 + H * .32 * f * f)
    fs = np.linspace(-1 if stern else -.98, .98, 15); up = R @ [0, 0, 1]
    for s in (-1, 1):
        for i in range(rows):
            c = np.array(tone if i < rows - 1 or trim is None else trim) * rnd.uniform(.6, 1.1); f0 = [j for j in range(14) if not any(s == q[0] and i == q[1] and q[2] <= fs[j] <= q[3] for q in gone)]
            V = [p for f in fs for p in (skin(f, i / rows, s), skin(f, (i + .9) / rows, s))]; I = [np.array(v) - R @ [0, s * B * .06, -.001] for v in V]; u = [(j // 2 * .08, (j % 2) * .04 + i * .05) for j in range(30)]; t = [t for j in f0 for t in ([2 * j, 2 * j + 2, 2 * j + 3], [2 * j, 2 * j + 3, 2 * j + 1])]; b = [q[::-1] for q in t]
            if t: k.put('plank', V, t if s < 0 else b, u, c); k.put('plank', I, b if s < 0 else t, u, c * .6)
        k.pipe([tuple(skin(f, 1, s)) for f in fs[::2]], max(.0025, B * .045), 'stick', 5, trim or (.7, .56, .42))
    for f in np.linspace(-.8, .8, 7): k.pipe([tuple(skin(f, g, s) - R @ [0, s * B * .08, 0]) for s, g in ((-1, .95), (-1, .5), (-1, .1), (1, .1), (1, .5), (1, .95))], max(.0018, B * .03), 'stick', 4, (.6, .48, .36))
    k.box(T(0, 0, H * .12), (L * .78, B * .5, .002), 'plank', yaw, roll, pitch, np.array(tone) * .6)
    if stern: V = [skin(-1, g, s) for g in (.02, .5, 1) for s in (-1, 1)]; t = [[0, 2, 3], [0, 3, 1], [2, 4, 5], [2, 5, 3]]; both(k, 'plank', V, t, [(v[1] * 3, v[2] * 3) for v in V], np.array(tone) * .8, None, .005)
    if seats:
        for f in (-.55, -.05, .5): k.box(T(f * L, 0, H * .72), (L * .07, B * (.93 - .35 * abs(f)), .003), 'plank', yaw, roll, pitch, np.array(tone) * .95)
        for s in (-1, 1): p, q = T(-L * .7, s * B * .3, H * .85), T(L * .55, s * B * .45, H * .9); k.rod(p, q, .0025, 'stick', None, 5, WARMW); k.box(p, (.018, .007, .0015), 'plank', yaw, roll, pitch, WARMW)
    if hit: k.box(T(0, 0, H * .4), (L * .8, B * .75, H * .5), 'none', yaw, roll, pitch, hit=hit)
    return T
def rope_net(k, a, b, h, n=9, m=5, dip=.03):
    """A fishing net hung out to dry between two points."""
    a, b = np.array(a, float), np.array(b, float); G = [[mix(a, b, i / n) - [0, 0, h * j / m + dip * math.sin(PI * i / n) * (1 - .3 * j / m)] + [.006 * math.sin(i + j), .006 * math.cos(i * 1.7 + j), 0] for i in range(n + 1)] for j in range(m + 1)]
    for j in range(m + 1): k.pipe([tuple(p) for p in G[j]], .0011 if j else .002, 'rope', 3, (.8, 1., .9))
    for i in range(n + 1): k.pipe([tuple(G[j][i]) for j in range(m + 1)], .0009, 'rope', 3, (.8, 1., .9))
    [k.rod(G[0][i] - [0, 0, .004], G[0][i] + [0, 0, .004], .0045, 'red', None, 5) for i in range(1, n, 2)]
def coil(k, x, y, z, r=.018): [k.pipe([(x + r * math.cos(t), y + r * math.sin(t), z + .003 + .0045 * i) for t in np.linspace(0, 2 * PI, 10)], .0026, 'rope', 4) for i in range(3)]
def keg(k, x, y, z, r=.017, h=.045, yaw=None, tone=WARMW):
    """A small barrel, standing or (with yaw) lying."""
    d = np.array([0, 0, 1.]) if yaw is None else np.array([math.cos(yaw), math.sin(yaw), 0]); p = np.array([x, y, z + (0 if yaw is None else r * 1.1)]) - (0 if yaw is None else d * h / 2); q = [p + d * h * f for f in (0, .5, 1)]; k.rod(q[0], q[1], r * .85, 'plank', r * 1.08, 9, np.array(tone) * .8, .1); k.rod(q[1], q[2], r * 1.08, 'plank', r * .85, 9, np.array(tone) * .8, .1); [k.rod(p + d * h * (f - .03), p + d * h * (f + .03), r * (.9 + .8 * f * (1 - f) * .9) * 1.03, 'rust', None, 9) for f in (.12, .36, .64, .88)]
def crate(k, x, y, z, s=.022, yaw=0., tone=OLD):
    t = lambda: np.array(tone) * k.rnd.uniform(.7, 1.15); k.box((x, y, z + s * .8), (s * .92, s * .92, s * .74), 'plank', yaw, tint=np.array(tone) * .4, m=.2); R = rot(yaw)
    for ax in (0, 1):
        for sg in (-1, 1):
            for e in (.25, .8, 1.35): o = np.zeros(3); o[ax] = sg * s; k.box(np.array([x, y, z + s * e]) + R @ o, (s if ax else .002, .002 if ax else s, s * .22), 'plank', yaw, tint=t(), m=.2)
    [k.box(np.array([x, y, z + s * 1.6]) + R @ [u, 0, 0], (s * .3, s, .002), 'plank', yaw, tint=t(), m=.2) for u in (-s * .66, 0, s * .66)]
def heap(k, x, y, z, n, spread, zs=None):
    """What piles up in front of a hut: kegs, crates, rope, a bucket."""
    for i in range(n):
        a, b = x + k.rnd.uniform(-spread, spread), y + k.rnd.uniform(-spread, spread) * .7; r = k.rnd.random(); c = z if zs is None else k.ground(a, b)
        if r < .4: keg(k, a, b, c, k.rnd.uniform(.012, .018), k.rnd.uniform(.034, .05))
        elif r < .75: crate(k, a, b, c, k.rnd.uniform(.014, .023), k.rnd.uniform(0, 1.5))
        elif r < .9: coil(k, a, b, c)
        else: k.rod((a, b, c), (a, b, c + .024), .009, 'steel', .013, 8, (.6, .6, .6)); k.rod((a, b, c + .021), (a, b, c + .022), .0115, 'black', None, 8)
def flag(k, p, d, L=.09, H=.05, mat='red', tint=(1, 1, 1)):
    d = np.array(d, float); s = np.array([-d[1], d[0], 0]); n = 8; V = [np.array(p) + d * L * i / n + s * .009 * math.sin(i * 1.1) * i / n + [0, 0, j * H * (1 - .5 * i / n) - .02 * (i / n) ** 2] for i in range(n + 1) for j in (0, 1)]; t = [q for i in range(n) for a in (2 * i,) for q in ([a, a + 2, a + 3], [a, a + 3, a + 1])]; both(k, mat, V, t, [(i / n, j) for i in range(n + 1) for j in (0, 1)], tint)
def bunting(k, a, b, n=12, dip=.05, mats=('red', 'yellow', 'white', 'blue', 'green')):
    P = k.sag(a, b, dip, n + 1); k.pipe(P, .0012, 'rope', 3)
    for i, (p, q) in enumerate(zip(P, P[1:])): p, q = np.array(p), np.array(q); m = (p + q) / 2 - [0, 0, .026]; V = [mix(p, q, .15), mix(p, q, .85), m]; both(k, mats[i % len(mats)], V, [[0, 1, 2]], [(0, 0), (1, 0), (.5, 1)], np.array([1, 1, 1]) * k.rnd.uniform(.7, 1.1))
def sign(k, x, y, yaw, z=None, arrow=1, tint=WARMW):
    """A finger post."""
    z = k.ground(x, y) if z is None else z; k.rod((x, y, z - .02), (x, y, z + .1), .004, 'stick', None, 5, (.6, .5, .4), .1); R = rot(yaw); s = arrow; o = np.array([x, y, z + .075]) + R @ [0, -.006, 0]; k.box(o + R @ [.012 * s, 0, 0], (.034, .003, .011), 'plank', yaw, 0, .05, tint, .2); V = [o + R @ q for q in ((.046 * s, -.003, -.014), (.063 * s, -.003, 0), (.046 * s, -.003, .014))]; both(k, 'plank', V, [[0, 1, 2]], [(0, 0), (.1, .05), (0, .1)], tint, None, .005); [k.box(o + R @ [.012 * s, -.0036, e], (.022, .0004, .0012), 'black', yaw, 0, .05) for e in (-.003, .004)]
def stone_arch(k, line, half=.1, thick=.05, tone=(.62, .6, .55), foot=None):
    """A bridge of hewn stones along a curve; the stones of the arch stand across it."""
    P, L, at = k._run(line); n = max(6, round(L[-1] / .058)); rnd = k.rnd
    for i in range(n):
        s = L[-1] * (i + .5) / n; p = at(s); d = at(min(s + .02, L[-1])) - at(max(s - .02, 0)); yaw = math.atan2(d[1], d[0]); sl = -math.atan2(d[2], math.hypot(d[0], d[1])); o = np.array([-d[1], d[0], 0]) / math.hypot(d[0], d[1])
        for f in (-1, -.33, .33, 1): k.box(p + o * f * half * .78 - [0, 0, .006], (L[-1] / n * .47, half * .25, .008), 'stone', yaw + rnd.uniform(-.04, .04), 0, sl, np.array(tone) * rnd.uniform(.65, 1.15), .3)
        for sg in (-1, 1): k.box(p + o * sg * (half + .008) - [0, 0, thick * .5], (L[-1] / n * .49, .014, thick * .55), 'stone', yaw, 0, sl, np.array(tone) * rnd.uniform(.6, 1.05), .3); k.box(p + o * sg * (half + .01) + [0, 0, .016 + rnd.uniform(-.003, .003)], (L[-1] / n * .45, .011, .015), 'stone', yaw + rnd.uniform(-.05, .05), 0, sl, np.array(tone) * rnd.uniform(.6, 1.1), .3)
        k.box(p - [0, 0, thick * .8], (L[-1] / n * .52, half, .012), 'stone', yaw, 0, sl, np.array(tone) * .6, .3)
    k.deckway(line, half)
def pine(k, x, y, h, z=None, tone=(.42, .62, .36), bare=.14, hit='solid', thick=1.):
    """A small fir: whorls of fern fronds on a stem."""
    r = k.rnd; g = k.ground(x, y) if z is None else z; l = r.normal(0, .02, 2); k.rod((x, y, g - .02), (x + l[0] * h, y + l[1] * h, g + h * .97), h * .022 * thick, 'bark', h * .004, 7, (.75, .6, .5), .12, hit); n = max(6, int(h * (1 - bare) / .058)); tone = np.array(tone) * r.uniform(.8, 1.2)
    for i in range(n):
        f = bare + (1 - bare) * (i + r.uniform(0, .5)) / n; s = min(h, .8) * .345 * (1 - f) ** .8 * (1 + bare * .5) + .02; e = g + f * h - s * .28
        for _ in range(1): k.plant('fern_a' if r.random() < .6 else 'fern_b', x + l[0] * h * f, y + l[1] * h * f, s, e + r.uniform(-.01, .01), .13, tone * (.75 + .4 * f))
def shroom(k, x, y, s, red=True, z=None):
    """A toadstool, s tall."""
    r = k.rnd; g = k.ground(x, y) if z is None else z; d = np.array([r.normal(0, .12), r.normal(0, .12), 1]); p = np.array([x, y, g - .004]); q = p + d * s; k.rod(p, q, s * .13, 'white', s * .09, 7, (1, .95, .8)); mat, c = ('red', (1, 1, 1)) if red else ('stick', (1.5, 1.1, .7)); R = [(s * .48, -.10), (s * .5, -.02), (s * .40, .13), (s * .22, .22), (0.001, .25)]; N = 9
    V = [q + [a * math.cos(t), a * math.sin(t), b * s] for a, b in R for t in np.arange(N) / N * 2 * PI]; T = [t for j in range(4) for i in range(N) for a, b in ((j * N + i, j * N + (i + 1) % N),) for t in ([a, b, b + N], [a, b + N, a + N])]; under = [t for i in range(N) for t in ([len(V), (i + 1) % N, i],)]; k.put(mat, V, T, [(v[0] * 5, v[1] * 5) for v in V], c); k.put('white', V[:N] + [q], [[N, (i + 1) % N, i] for i in range(N)], [(0, 0)] * (N + 1), (.9, .8, .65))
    if red:
        for _ in range(7): j, t = r.uniform(.2, 2.8), r.uniform(0, 6.3); a, b = R[int(j) + 1], R[int(j)]; f = j - int(j); a, b = mix(b[0], a[0], f), mix(b[1], a[1], f); o = q + [a * math.cos(t), a * math.sin(t), b * s]; k.rod(o - [0, 0, .001], o + [.02 * s * math.cos(t), .02 * s * math.sin(t), s * .03], s * .05, 'white', s * .03, 5)

# ==== The lines ================================================================================================
LAKE = (0., 6.7, 2.1, 1.68)
ISLE = (.05, 6.86); LIGHT = (.1, 6.98); TOP = .36
RIVER = curve([(-.36, 9.85, .046), (-.36, 9.5, .04), (-.62, 9.12, .028), (-.45, 8.75, .014), (-.5, 8.45, .004), (-.35, 8.15, 0)], 6)
OUT = curve([(-1.05, 5.75, 0), (-1.32, 5.25, -.004), (-1.62, 4.72, -.012), (-1.72, 4.35, -.016), (-1.9, 3.95, -.02), (-1.85, 3.6, -.021)], 6)
LOOP = curve([(-.72, 6.86, .1), (-.62, 7.2, .11), (-.3, 7.44, .1), (.12, 7.52, .1), (.52, 7.4, .1), (.78, 7.08, .1), (.8, 6.72, .1), (.55, 6.38, .1), (.1, 6.25, .1), (-.35, 6.34, .1), (-.66, 6.58, .1), (-.72, 6.86, .1)], 5)
TERRACE = [(-.12, 6.8, TOP), (.12, 6.74, TOP), (.33, 6.82, TOP)]
RAMP = [(-.12, 6.8, TOP), (-.2, 6.78, .35), (-.64, 6.64, .115), (-.8, 6.6, .1)]
WESTW = curve([(-2.2, 6.8, .035), (-1.95, 6.82, .08), (-1.5, 6.72, .1), (-1.1, 6.82, .1), (-.72, 6.86, .1)], 5)
BAR_W = curve([(-2.2, 6.8, .03), (-2.12, 7.1, .0), (-1.95, 7.38, -.03), (-1.68, 7.56, -.035)], 5)
WR0, WR1 = np.array((-1.5, 7.55, -.02)), np.array((-.93, 7.28, .2))  # the wreck's deck
SOUTHB = [(0., 5.0, .035), (.0, 5.2, .06), (.01, 5.4, .115), (.03, 5.65, .15), (.05, 5.9, .13), (.07, 6.1, .105), (.1, 6.25, .1)]
BAR_S = curve([(0., 4.96, .03), (.3, 5.1, .0), (.56, 5.36, -.035), (.62, 5.7, -.04), (.52, 5.98, -.01), (.4, 6.28, .1)], 5)
DAM = curve([(-.75, 4.86, .06), (-.98, 4.98, .11), (-1.3, 5.2, .12), (-1.6, 5.45, .11), (-1.9, 5.66, .06)], 5)
BEAVER = [(-.1, 4.62, .03), (-.42, 4.7, .04)] + DAM + curve([(-1.9, 5.66, .06), (-2.3, 6.0, .06), (-2.5, 6.4, .05), (-2.62, 6.9, .035)], 5)[1:]
EASTW = curve([(2.2, 6.6, .035), (1.95, 6.62, .08), (1.6, 6.72, .1), (1.2, 6.76, .1), (.8, 6.74, .1)], 5)
PONT = [(2.12, 6.42, .03), (1.95, 6.2, .045), (1.72, 6.0, .055), (1.42, 5.92, .055), (1.12, 6.0, .055), (.88, 6.18, .06), (.66, 6.42, .1)]
LOWW = curve([(1.95, 6.62, .08), (1.74, 6.76, .1), (1.6, 7.05, .1), (1.45, 7.45, .11), (1.18, 7.82, .1), (.9, 8.1, .09), (.62, 8.38, .055), (.36, 8.62, .04)], 5)
HIGH1 = curve([(2.62, 6.52, .04), (2.85, 6.78, .08), (2.92, 7.15, .22), (2.8, 7.55, .38), (2.5, 7.82, .46)], 5)
HIGH2 = [(2.5, 7.82, .46), (2.16, 7.84, .46), (1.95, 7.78, .46), (1.6, 7.62, .47), (1.3, 7.42, .485), (1.05, 7.24, .48), (.7, 7.02, .43), (.33, 6.82, TOP)]
HIGH3 = curve([(2.5, 7.82, .46), (2.52, 8.12, .5), (2.3, 8.42, .54), (1.9, 8.56, .55), (1.5, 8.62, .55), (1.12, 8.6, .55)], 5)
ROPE = ((1.12, 8.6, .55), (-1.42, 8.12, .5))
DOWNW = curve([(-1.42, 8.12, .5), (-1.75, 8.08, .5), (-2.1, 8.2, .46), (-2.5, 8.22, .36), (-2.78, 7.95, .24), (-2.86, 7.55, .1), (-2.72, 7.1, .04)], 5)
DELTA = curve([(.22, 9.02, .04), (.06, 8.72, .015), (-.25, 8.5, -.035), (-.68, 8.3, -.03), (-1.02, 7.98, -.01), (-1.4, 7.75, .035), (-1.85, 7.66, .05), (-2.25, 7.45, .05), (-2.62, 7.05, .035)], 5)
ARCH = [(.24, 8.6, .042), (.2, 8.46, .08), (.16, 8.28, .16), (.12, 8.09, .22), (.09, 7.9, .22), (.06, 7.72, .165), (.04, 7.58, .1)]
RIDGE = curve([(.02, 4.62, .035), (.45, 4.42, .06), (.95, 4.32, .14), (1.5, 4.4, .3), (2.05, 4.62, .42), (2.55, 4.85, .44), (3.0, 5.2, .38), (3.12, 5.65, .2), (3.05, 6.1, .07), (2.95, 6.48, .04)], 5)
SHORE = curve([(.1, 4.9, .03), (.55, 4.74, .035), (1.05, 4.78, .04), (1.55, 5.0, .04), (2.0, 5.12, .035), (2.36, 5.42, .035), (2.5, 5.9, .035), (2.6, 6.5, .035)], 5)
UNDER = curve([(1.95, 5.1, .035), (2.28, 4.9, .035), (2.42, 4.6, .035), (2.6, 4.32, .03), (2.95, 4.2, .03)], 5)
MILL = (-1.1, 8.56); WHEEL = np.array((-.8, 8.6, .225)); WR = .2
FLUME = [(-1.72, 8.98, .52), (-1.2, 9.0, .5), (-.8, 8.98, .485), (-.8, 8.72, .47)]

TRAILS = {
    'west_walk': dict(p=WESTW + [(-.66, 7.0, .1), (-.58, 7.22, .11), (-.3, 7.42, .1)], w=.1),
    'wreck': dict(p=BAR_W + [(-1.5, 7.555, -.02), (-1.2, 7.41, .09), tuple(WR1), (-.68, 7.2, .135), (-.5, 7.24, .11), (-.28, 7.42, .1)], w=.1, round=False),
    'island': dict(p=LOOP, w=.11),
    'south_bridge': dict(p=SOUTHB, w=.1),
    'south_ford': dict(p=BAR_S, w=.12),
    'beaver_dam': dict(p=BEAVER, w=.11),
    'east_walk': dict(p=EASTW, w=.1),
    'pontoon': dict(p=PONT, w=.09),
    'low_village': dict(p=[(2.3, 6.58, .035)] + LOWW, w=.1),
    'high_village': dict(p=HIGH1 + HIGH2[1:] + RAMP[0:], w=.1),
    'high_bridge': dict(p=[(2.8, 7.55, .38)] + HIGH3 + [(-.2, 8.36, .47)] + DOWNW, w=.1),
    'delta': dict(p=DELTA, w=.12),
    'arch': dict(p=ARCH, w=.09),
    'ridge': dict(p=RIDGE, w=.12),
    'shore': dict(p=SHORE, w=.12),
    'under_arch': dict(p=UNDER, w=.12),
}
SHOTS = {
    'west': ((-3.4, 5.2, 1.0), (.2, 7.0, .25), 62),
    'south': ((-.6, 3.6, .75), (.1, 6.9, .4), 60),
    'houses': ((.35, 5.75, .5), (1.7, 7.7, .28), 58),
    'truck_west': ((-2.5, 6.75, .16), (0., 6.95, .5), 68),
    'mill': ((.45, 7.75, .42), (-1.1, 8.65, .22), 55),
    'wreck': ((-2.15, 6.35, .35), (-1.1, 7.45, .06), 52),
    'beaver': ((-.55, 4.25, .42), (-1.5, 5.35, .03), 60),
    'terrace': ((-.1, 6.72, .5), (1.9, 7.75, .42), 70),
    'low': ((1.93, 6.62, .19), (1.2, 7.7, .2), 72),
    'yard': ((1.1, 5.6, .5), (2.4, 4.8, .12), 62),
    'back': ((2.4, 9.1, 1.0), (-.6, 7.2, .1), 62),
}

# ==== Ground ===================================================================================================
def land(w):
    X, Y, n1, n2 = w.X, w.Y, w.n1, w.n2; lx, ly, la, lb = LAKE
    h = .05 + .03 * n1 + .012 * n2 + .05 * smooth(.2, .8, fbm(X * 1.7, Y * 1.7, 88))
    hills = np.max([dome(w, -2.0, 8.62, 1.05, .72, .53, 1), dome(w, 2.15, 8.6, 1.35, .6, .58, 2), dome(w, 2.62, 8.0, .5, .5, .44, 3), dome(w, -3.0, 5.0, .55, .75, .3, 4), dome(w, -2.6, 4.25, .5, .3, .2, 5), dome(w, 3.25, 7.3, .3, .5, .5, 6)], 0)
    d, v = w.near([(.9, 4.22, .12), (1.5, 4.36, .34), (2.05, 4.6, .46), (2.6, 4.86, .48), (3.05, 5.2, .42), (3.2, 5.7, .2)]); hills = np.maximum(hills, v * smooth(.42, .16, d + .12 * n1 + .05 * n2))
    h = np.maximum(h, np.where(hills > .02, w.layers(hills * (1 + .12 * n1), .075, .8, 5) + .012 * n2, 0)); w.h = h
    # Down to the lake; the shores are mud, sand and gravel by turns.
    w.pool(lx, ly, la, lb, 0., .17, .3)
    e = (np.hypot((X - lx) / la, (Y - ly) / lb) - 1) * lb; shore = smooth(.42, .0, e); kind = noise(X * .9, Y * .9, 60)
    w.mud = shore * smooth(-.15, .2, kind) * .9; w.sand = shore * smooth(.1, -.25, kind) * .9; w.grav = np.maximum(w.grav, shore * smooth(.0, .5, fbm(X * 2.4, Y * 2.4, 61)) * .8)
    lake = w.h.copy(); w.river(RIVER, .2, .05, .4, .14); w.river(OUT, .19, .05, .3, .16); inn = e < .0; w.h = np.where(inn, np.minimum(w.h, lake), w.h); w.level = np.where(inn, 0., w.level)
    # The island: two ledges and a terrace for the lighthouse.
    ix, iy = ISLE; r = np.hypot((X - ix) / 1.0, (Y - iy) / .84) + .09 * n1 + .05 * n2; isle = .105 * smooth(1.06, .9, r) - .17 * smooth(1.0, 1.2, r); inner = np.hypot((X - ix - .03) / .56, (Y - iy - .06) / .43) + .10 * n1 + .05 * n2
    isle = isle + (w.layers(.38 * smooth(1.0, .62, inner), .1, .7, 9)) + .008 * n2; near = r < 1.2; w.h = np.where(near, np.maximum(w.h, isle), w.h); w.level = np.where(near & (w.h > w.level), np.nan, w.level); w.moss = np.maximum(w.moss, near * smooth(-.15, .35, fbm(X * 4, Y * 4, 63)) * .85)
    w.carve(LOOP, .12, .09, .01); w.carve(TERRACE, .15, .06, .006); w.carve(RAMP, .125, .05, .008); w.plate(-.7, 6.92, .08, .1, .1); w.plate(-.8, 6.6, .1, .1, .1, .05); w.plate(.1, 6.22, .2, .08, .1); w.plate(.05, 7.5, .2, .1, .1); w.plate(.76, 6.75, .1, .2, .1)
    # Trails on the ground, and the bars you can ford on.
    for p, a in ((BAR_W, .18), (BAR_S, .19), (DELTA, .17)): w.carve(p, a, .16, .012)
    for p, a in ((RIDGE, .13), (SHORE, .13), (HIGH1[:12], .14), (HIGH3, .15), (DOWNW, .14), (UNDER, .2)): w.carve(p, a, .08, .009)
    w.plate(2.5, 7.86, .16, .16, .455, .06); w.plate(-1.6, 8.1, .2, .13, .5, .06)
    # The dam: a bank of mud under all the sticks.
    d, v = w.near(DAM); s = smooth(.3, .1, d + .03 * n2); keep = w.level.copy(); w.h = np.where(s > 0, np.maximum(w.h, mix(-.08, v + .012 * n2, s)), w.h); w.level = np.where(w.h > keep, np.nan, keep); w.mud = np.maximum(w.mud, s); w.carve(BEAVER[:3], .13, .1); w.carve(BEAVER[-14:], .13, .1)
    # The millpond on the knoll and its spring.
    w.pool(-1.9, 8.96, .24, .13, .53, .05, .08, .4)
    w.fall((-.845, 8.715), (-.755, 8.715), .462, .02, .5)
    # What lies on it.
    flat = 1 - smooth(.25, .7, np.hypot(*np.gradient(w.h, C.CELL))); w.sand = w.sand * mix(.12, 1, flat); w.mud = w.mud * mix(.25, 1, flat); g = fbm(X * 3.1, Y * 3.1, 70); far = smooth(.1, .5, e)
    w.moss = np.maximum(w.moss, flat * smooth(-.25, .25, g) * far * .98); w.grav = np.maximum(w.grav, smooth(.25, .7, fbm(X * 2.2, Y * 2.2, 72)) * .8 * flat); w.sand = np.maximum(w.sand, smooth(.1, .6, fbm(X * 1.3, Y * 1.3, 73)) * .6 * far * flat)
    for p in (SHORE, DELTA, BEAVER, UNDER): d, _ = w.near(p); t = smooth(.19, .08, d + .03 * n2); w.mud = np.maximum(w.mud, t * .8); w.moss *= 1 - t
    for p in (RIDGE, HIGH1, HIGH3, DOWNW, LOOP): d, _ = w.near(p); t = smooth(.17, .06, d + .03 * n2); w.grav = np.maximum(w.grav, t * .7); w.moss *= 1 - .9 * t
    warm = smooth(-.2, .4, noise(X * .7, Y * .7, 75)); base = mix(np.array(DARKROCK), np.array(MOSSY), warm[..., None]); w.tint = base * (1 + .28 * n1 + .2 * n2)[..., None]; iron = smooth(.35, .7, fbm(X * 2.7, Y * 5, 77)); w.tint = mix(w.tint, np.array([.5, .32, .2]), .45 * iron[..., None])
    # The walls: darker, with wet streaks and moss that hangs down from the edge.
    wall = 1 - flat; run = smooth(.0, .5, fbm(X * 9, Y * 9, 78)); w.tint = w.tint * (1 - wall * (.18 + .34 * run))[..., None]; w.moss = np.maximum(w.moss, wall * smooth(.12, .5, fbm(X * 4.5, Y * 4.5, 79)) * .9)
    rim(w)

# ==== What stands on it ========================================================================================
def lighthouse(k, x, y, z, H=1.05, r0=.105, r1=.066):
    rnd = k.rnd; n = 18
    for i in range(3): [k.box((x + (r0 + .012 - .006 * i) * math.cos(t), y + (r0 + .012 - .006 * i) * math.sin(t), z + .018 + .034 * i), (.016, .022, .0165), 'stone', t, tint=np.array([.62, .6, .56]) * rnd.uniform(.65, 1.1)) for t in np.arange(15) / 15 * 2 * PI + i * .2]
    N = 26
    for i in range(N): a, b = i / N, (i + 1) / N; red = (i // 4) % 2; k.rod((x, y, z + .02 + H * a), (x, y, z + .02 + H * b), mix(r0, r1, a) + rnd.uniform(-.0006, .0006), 'red' if red else 'white', mix(r0, r1, b), n, np.array([1, 1, 1] if red else [1, .97, .9]) * rnd.uniform(.72, 1.05), hit='solid')
    face = lambda t, f, o=0.: (x + (mix(r0, r1, f) + o) * math.cos(t), y + (mix(r0, r1, f) + o) * math.sin(t), z + .02 + H * f)
    for t, f in ((-1.3, .24), (-2.6, .4), (-.4, .55), (-1.7, .7), (-2.9, .82), (.8, .35), (2.2, .6)): p = np.array(face(t, f)); k.box(p, (.003, .011, .019), 'bulb', t); [k.box(p + [0, 0, e], (.008, .016, .003), 'stone', t, tint=(.6, .58, .52)) for e in (-.022, .022)]; k.box(p, (.005, .0012, .019), 'black', t)
    p = np.array(face(-1.9, .045)); k.box(p + [0, 0, .0], (.006, .026, .05), 'plank', -1.9, tint=(.4, .62, .66), m=.2); k.box(p + [0, 0, .056], (.014, .034, .005), 'stone', -1.9)
    # Rust and grime that run down from the gallery.
    for t in rnd.uniform(0, 6.3, 16): f = rnd.uniform(.8, .98); k.pipe([face(t, f, .0006), face(t + .02, f - .06, .0008), face(t, f - rnd.uniform(.09, .2), .0004)], .0022, 'rust', 3, (.9, .8, .7), taper=.2)
    g = z + .02 + H; [k.rod((x, y, g - .03 + .01 * i), (x, y, g - .02 + .01 * i), r1 + .012 * i, 'white', r1 + .012 * (i + 1), n, (.8, .78, .74)) for i in range(3)]; k.rod((x, y, g), (x, y, g + .008), r1 + .042, 'rust', None, n, (.7, .6, .6)); R = r1 + .037
    ring = lambda r, e, q, mat='black': k.pipe([(x + r * math.cos(t), y + r * math.sin(t), g + e) for t in np.linspace(0, 2 * PI, 19)], q, mat, 4)
    [k.rod((x + R * math.cos(t), y + R * math.sin(t), g), (x + R * math.cos(t), y + R * math.sin(t), g + .05), .0015, 'black', None, 4) for t in np.arange(18) / 18 * 2 * PI]; ring(R, .05, .002); ring(R, .028, .0012)
    [k.rod((x + .044 * math.cos(t), y + .044 * math.sin(t), g), (x + .044 * math.cos(t), y + .044 * math.sin(t), g + .1), .0025, 'black', None, 4) for t in np.arange(8) / 8 * 2 * PI]; ring(.044, .05, .0015); k.rod((x, y, g + .006), (x, y, g + .02), .042, 'red', None, 12); k.rod((x, y, g + .025), (x, y, g + .085), .021, 'lamp', None, 10); k.rod((x, y, g + .1), (x, y, g + .11), .056, 'black', None, 14); k.rod((x, y, g + .11), (x, y, g + .165), .054, 'red', .012, 14); k.bulb((x, y, g + .172), .009, 'red'); k.rod((x, y, g + .17), (x, y, g + .25), .0015, 'black', None, 4)
    for t in (-2.2, -.2, 1.9): k.light((x + .09 * math.cos(t), y + .09 * math.sin(t), g + .055), (x + 2 * math.cos(t), y + 2 * math.sin(t), g - .9), 14, (1, .86, .6), 1.1)
def waterwheel(k, c, R, half=.045):
    """Turns about an axle along x."""
    n = 16; P = lambda t, r, u: (c[0] + u, c[1] + r * math.cos(t), c[2] + r * math.sin(t))
    for u in (-half, half):
        for r in (R, R * .8): k.pipe([P(t, r, u) for t in np.linspace(0, 2 * PI, n + 1)], .005, 'stick', 5, (.62, .52, .4))
        [k.rod(P(t, .02, u), P(t, R * .97, u), .0045, 'stick', None, 5, (.7, .58, .45)) for t in np.arange(8) * PI / 4]
    for t in np.arange(n) / n * 2 * PI: V = [P(t, R * .78, -half), P(t, R * .78, half), P(t + .16, R * 1.03, half), P(t + .16, R * 1.03, -half)]; both(k, 'plank', V, [[0, 1, 2], [0, 2, 3]], [(0, 0), (.3, 0), (.3, .12), (0, .12)], np.array(OLD) * k.rnd.uniform(.6, 1), None, .005)
    k.rod((c[0] - .12, c[1], c[2]), (c[0] + .09, c[1], c[2]), .012, 'stick', None, 8, (.6, .5, .4)); [k.rod((c[0] + .075, c[1] + s * .06, k.ground(c[0] + .075, c[1] + s * .06) - .03), (c[0] + .075, c[1], c[2] + .01), .008, 'stick', None, 6, (.55, .45, .36)) for s in (-1, 1)]
def flume(k):
    P, L, at = k._run(FLUME)
    for a, b in zip(FLUME, FLUME[1:]):
        a, b = np.array(a), np.array(b); d = b - a; yaw = math.atan2(d[1], d[0]); l = np.linalg.norm(d) / 2; m = (a + b) / 2; o = np.array([-d[1], d[0], 0]) / math.hypot(*d[:2]); sl = -math.asin(d[2] / (2 * l)); k.box(m - [0, 0, .02], (l + .02, .036, .004), 'plank', yaw, 0, sl, OLD, .3); [k.box(m + o * s * .038, (l + .02, .004, .022), 'plank', yaw, 0, sl, np.array(OLD) * .9, .3) for s in (-1, 1)]; k.sheet([a - o * .034 - [0, 0, .004], b - o * .034 - [0, 0, .004], b + o * .034 - [0, 0, .004], a + o * .034 - [0, 0, .004]], 6, 1, 'paint:stream', m=.3)
    for s in np.arange(.12, L[-1], .24):
        p = at(s); g = k.ground(*p[:2])
        if p[2] - g > .06:
            d = at(min(s + .02, L[-1])) - at(s - .02); o = np.array([-d[1], d[0], 0]) / math.hypot(*d[:2]); [k.rod((*(p + o * q * .07)[:2], k.ground(*(p + o * q * .07)[:2]) - .03), p + o * q * .042 + [0, 0, .02], .006, 'stick', None, 6, (.6, .5, .4)) for q in (-1, 1)]; k.rod(p - o * .055 - [0, 0, .03], p + o * .055 - [0, 0, .03], .005, 'stick', None, 5); k.rod(p - o * .06 + [0, 0, -.6 * (p[2] - g)], p + o * .05 - [0, 0, .05], .004, 'stick', None, 5, (.5, .42, .36))
def wreck(k):
    a, b = WR0, WR1; d = b - a; yaw = math.atan2(d[1], d[0]); L = .47; m = a + d * .55; sl = -math.atan2(d[2], math.hypot(*d[:2])); H = .2; base = m - rot(yaw, .1, sl) @ [0, 0, H * .78]
    T = boat(k, *base, yaw, L, .165, H, .1, sl, (.5, .46, .38), 8, [(-1, 4, -.5, .1), (-1, 5, -.4, -.05), (1, 6, .1, .5), (-1, 7, .3, 1), (-1, 6, .45, 1), (1, 3, -.2, .3), (-1, 2, .2, .5), (1, 7, -.9, -.6)], True, None, False, (.42, .5, .45))
    for i, f in enumerate(np.linspace(-.97, .78, 27)):
        wd = .16 * ((1 - abs(f) ** 2.4) ** .7 if f > 0 else 1 - .25 * f * f) * .93
        if i in (6, 17): continue
        k.box(T(f * L, 0, H * .78 + .002), (L * .031, wd, .003), 'plank', yaw + k.rnd.uniform(-.03, .03), .1, sl, np.array([.62, .62, .56]) * k.rnd.uniform(.5, 1.1), .3)
    k.deckway([tuple(a - d * .06), tuple(b)], .115, .004); [k.box(tuple(mix(a, b, f) - [0, 0, .06]), (L * .24, .12, .045), 'none', yaw, 0, sl, hit='solid') for f in (.3, .6)]
    k.rod(T(-.02, .125, H * .5), T(.03, .13, H * 3.6), .011, 'stick', .006, 8, (.6, .5, .42), rough=.004); k.rod(T(-.17, .11, H * 2.5), T(.26, .16, H * 2.95), .006, 'stick', .004, 6, (.6, .5, .42)); top = T(.028, .13, H * 3.4); [k.rod(top, T(f * L, .15, H), .0014, 'rope', None, 3) for f in (-.9, .85)]
    both(k, 'white', [T(-.15, .115, H * 2.5), T(.2, .15, H * 2.85), T(.16, .19, H * 1.5), T(.02, .13, H * 1.9), T(-.1, .16, H * 1.35)], [[0, 1, 2], [0, 2, 3], [0, 3, 4]], [(0, 0), (.4, 0), (.4, .3), (.2, .25), (0, .3)], (.85, .74, .55))
    q = tuple(WR1); walk(k, [q, (-.68, 7.2, .138), (-.55, 7.215, .112)], .085, '', 9, OLD); k.box(T(-L * .72, .1, H * 1.08), (.05, .045, .035), 'plank', yaw, .1, sl, (.5, .5, .44)); k.bulb(T(-L * .72, .052, H * 1.1), .006); k.hang(*top[:2], top[2] - .1, 2, .03, (.06, .12)); lantern(k, *T(-L * .5, .13, H * 1.9), 2., tall=0)
def beavers(k):
    r = k.rnd; P, L, at = k._run(DAM)
    for i in range(330):
        s = r.uniform(.1, L[-1] - .05); p = at(s); d = at(min(s + .03, L[-1])) - at(s - .03); o = np.array([-d[1], d[0], 0]) / math.hypot(*d[:2]); f = r.uniform(-1, 1); q = p + o * f * .24; z = k.ground(*q[:2]) + r.uniform(-.006, .01); a = r.uniform(0, PI) if abs(f) < .5 else math.atan2(o[1], o[0]) + r.normal(0, .5); l = r.uniform(.04, .11); e = np.array([math.cos(a), math.sin(a), -abs(f) * .5 * (1 if f * (o[0] * math.cos(a) + o[1] * math.sin(a)) > 0 else -1) + r.normal(0, .1)])
        c = np.array([1.5, 1.2, .8]) * r.uniform(.5, 1.1) if r.random() < .45 else np.array([.7, .55, .45]) * r.uniform(.6, 1.2); rad = r.uniform(.0025, .007); k.rod((*q[:2], z) - e * l, (*q[:2], z) + e * l, rad, 'stick', rad * .7, 5, c, .1, rough=.004)
    for s in np.linspace(.2, L[-1] - .15, 5): p = at(s); k.rod(p + [-.05, .06, -.01], p + [.04, -.08, -.006], .012, 'bark', .009, 7, hit='solid', rough=.004)
    # The lodge, a pile of sticks in the water, and trees they have been at.
    x, y = -1.62, 5.95
    for i in range(260): t, e = r.uniform(0, 2 * PI), r.uniform(0, 1) ** .6; h = .17 * (1 - e ** 1.8); q = np.array([x + .26 * e * math.cos(t), y + .22 * e * math.sin(t), h - .03]); u = np.array([-math.cos(t) * .4, -math.sin(t) * .4, .5 * e]) + r.normal(0, .45, 3); u /= np.linalg.norm(u); l = r.uniform(.03, .09); k.rod(q - u * l, q + u * l, r.uniform(.003, .007), 'stick', .003, 5, np.array([1.1, .9, .65]) * r.uniform(.45, 1.2), .1)
    k.box((x, y, .02), (.14, .12, .1), 'none', hit='solid')
    for x, y, h in ((-2.55, 5.5, .1), (-2.2, 5.2, .07), (-.55, 4.4, .08), (-2.35, 4.75, .12), (-1.05, 4.45, .06)): g = k.ground(x, y); k.rod((x, y, g - .02), (x, y, g + h * .6), .026, 'bark', .024, 9, (.8, .65, .5), hit='solid'); k.rod((x, y, g + h * .6), (x, y, g + h), .024, 'stick', .004, 9, (2, 1.6, 1.05))
    for (x, y), t, l in (((-2.45, 5.35), -.5, .5), ((-.6, 4.32), 2.75, .3)): g = k.ground(x, y) + .03; q = np.array([x + l * math.cos(t), y + l * math.sin(t), g + .03]); k.rod((x, y, g), q, .021, 'bark', .013, 9, (.8, .65, .5), hit='solid', rough=.01); [k.branch(mix(np.array([x, y, g]), q, f), (math.cos(t + s), math.sin(t + s), .5), .007, .08, 2) for f, s in ((.55, .7), (.75, -.8), (.98, .1))]
def stilts(k):
    # Boardwalks at .1, then the storeys above.
    walk(k, WESTW, .115, 'lr', .3, bare=((0, .12), (1.3, 9))); walk(k, EASTW, .115, 'l', .3, bare=((0, .1), (1.25, 9))); walk(k, LOWW, .115, 'r', .3, bare=((0, .3), (.42, .78), (1.2, 1.55), (2.1, 9))); walk(k, SOUTHB[1:], .115, 'lr', .3, WARMW)
    walk(k, HIGH1[7:], .1, 'lr', .25, WARMW); walk(k, HIGH2[1:], .1, 'lr', .36, WARMW, bare=((0, .5), (.93, 1.22)))
    deck(k, 2.12, 7.86, .24, .2, .46, 0, 'y', WARMW, (3, 2)); deck(k, 1.2, 7.5, .17, .12, .482, -.6, 'Y', WARMW, clear=[(LOWW, .16)], cross=False)
    house(k, 2.12, 7.52, .46, 0, .16, .115, .19, 'thatch', WARMW, door='Y', lit='yYx'); deck(k, 2.12, 7.5, .2, .16, .46, 0, 'xy', WARMW, (2, 2))
    house(k, 2.1, 8.16, .46, PI, .15, .1, .17, 'shingle', (.55, .8, .78), door='Y', lit='Yx'); deck(k, 2.1, 8.16, .18, .13, .46, 0, 'x', WARMW)
    deck(k, 1.93, 7.16, .19, .2, .105, .2, 'X', GREYW, (3, 3)); house(k, 1.98, 7.17, .105, .2 - PI / 2, .15, .12, .16, 'shingle', OLD, door='y', lit='yx')
    deck(k, 1.5, 8.02, .22, .16, .115, -.62, 'Y', GREYW, (3, 2)); house(k, 1.55, 8.06, .115, -.62, .17, .11, .17, 'iron', (.8, .5, .4), door='y', lit='yX')
    # Upper room over the low walk, reached from the high one.
    deck(k, 1.02, 7.62, .17, .15, .482, -.6, 'xY', WARMW, (3, 2), clear=[(LOWW, .16), (ARCH, .16)], cross=False); house(k, 1.0, 7.66, .482, -.6, .125, .095, .16, 'thatch', (.9, .85, .72), door='y', lit='yx', chimney=False)
    for x, y, z in ((1.35, 6.86, .1), (1.28, 7.36, .1), (1.62, 7.52, .11), (.95, 8.12, .1), (.42, 6.98, .4), (2.36, 7.68, .46), (2.72, 7.42, .42), (-1.3, 6.68, .1), (-.92, 6.96, .1), (.14, 5.65, .15)): lantern(k, x, y, z, 1.6)
    heap(k, 1.78, 7.34, .105, 3, .05); heap(k, 1.28, 8.2, .115, 5, .07); heap(k, 2.26, 7.95, .46, 3, .05); heap(k, 1.95, 6.98, .105, 4, .06)
    bunting(k, (2.3, 7.45, .74), (1.05, 7.75, .74), 18, .07); bunting(k, (.12, 6.95, .95), (1.02, 7.7, .72), 16, .08); rope_net(k, (2.24, 7.0, .26), (2.2, 7.32, .26), .13); [post(k, x, y, .28, .006) for x, y in ((2.24, 7.0), (2.2, 7.32))]
    # A washing line and a hoist.
    k.pipe([(2.0, 8.05, .6), (2.05, 7.65, .6)], .001, 'rope', 3); [both(k, m_, [(2.0 + .012 * i, 8.0 - .06 * i, .6), (2.006 + .012 * i, 7.96 - .06 * i, .6), (2.006 + .012 * i, 7.96 - .06 * i, .555), (2.0 + .012 * i, 8.0 - .06 * i, .555)], [[0, 1, 2], [0, 2, 3]], [(0, 0), (1, 0), (1, 1), (0, 1)]) for i, m_ in enumerate(('white', 'blue', 'white', 'red', 'yellow'))]
    k.rod((1.88, 7.62, .46), (1.88, 7.62, .72), .006, 'stick', None, 6); k.rod((1.9, 7.62, .7), (1.72, 7.52, .73), .005, 'stick', None, 6); k.rod((1.73, 7.525, .73), (1.73, 7.525, .3), .001, 'rope', None, 3); crate(k, 1.73, 7.525, .26, .02, .4)
def pontoons(k):
    P, L, at = k._run(PONT); s, i = .07, 0
    while s < L[-1] - .1:
        e = min(s + .235, L[-1] - .04); a, b = at(s), at(e); d = b - a; yaw = math.atan2(d[1], d[0]); m = (a + b) / 2; z = m[2] + (.009 if i % 2 else -.007); o = np.array([-math.sin(yaw), math.cos(yaw), 0]); l = np.linalg.norm(b - a) / 2
        for j in range(7): k.box((*(m[:2] + (d / np.linalg.norm(d))[:2] * (j - 3) * l * .28), z), (l * .125, .105, .004), 'plank', yaw + k.rnd.uniform(-.05, .05), k.rnd.uniform(-.02, .02), 0, np.array(OLD if i % 2 else (.6, .75, .78)) * k.rnd.uniform(.55, 1.1), .3)
        [k.rod((*(m + o * q * .075)[:2], z - .034) - d * .42, (*(m + o * q * .075)[:2], z - .034) + d * .42, .028, ('blue', 'rust', 'rust', 'yellow')[(i + (q > 0)) % 4], None, 10, np.array([1, 1, 1]) * k.rnd.uniform(.6, 1.1)) for q in (-1, 1)]; k.deckway([(*(m - d * .54)[:2], z), (*(m + d * .54)[:2], z)], .1); s = e; i += 1
        for q in (-1, 1): p = (m - d * .5 + o * q * .1); k.rod((*p[:2], k.ground(*p[:2]) - .02), (*p[:2], z + .06), .0045, 'stick', None, 5, (.6, .5, .4)); k.rod((*p[:2], z + .045), (*(m + d * .5 + o * q * .1)[:2], z + .04), .0018, 'rope', None, 4)
    walk(k, [PONT[0], tuple(at(.1))], .1, '', 9, OLD); walk(k, [tuple(at(L[-1] - .14)), PONT[-1]], .1, '', 9, OLD)
def yard(k):
    """The boatyard on the south-east shore, with jetties."""
    walk(k, [(1.35, 5.12, .045), (1.2, 5.42, .07), (1.12, 5.7, .07)], .075, '', .2, OLD); walk(k, [(1.2, 5.46, .07), (1.5, 5.54, .07)], .06, '', .16, OLD); boat(k, .93, 5.58, -.012, 1.75, .19, .06, .055, .04, 0, (.8, .45, .35), trim=(.9, .85, .7)); boat(k, 1.62, 5.68, -.014, .5, .2, .065, .055, -.05, 0, (.45, .66, .7), trim=(.95, .9, .75))
    lantern(k, 1.05, 5.72, .07, 1.6)
    # A hull on the slip, half planked, and its shed.
    x, y = 2.02, 5.44; g = k.ground(x, y); boat(k, x, y, g + .045, 2.3, .25, .085, .085, tone=(1.15, .92, .66), rows=6, gone=[(-1, 5, -1, .5), (-1, 4, -.2, 1), (1, 5, .1, .7), (1, 3, .3, .6)], seats=False); [k.box((x + f * math.cos(2.3), y + f * math.sin(2.3), k.ground(x + f * math.cos(2.3), y + f * math.sin(2.3)) + .022), (.012, .06, .024), 'plank', 2.3, tint=OLD, hit='solid') for f in (-.15, 0, .15)]; [k.rod((x + q * .1 * math.sin(2.3) + f * math.cos(2.3), y - q * .1 * math.cos(2.3) + f * math.sin(2.3), g - .01), (x + q * .06 * math.sin(2.3) + f * math.cos(2.3), y - q * .06 * math.cos(2.3) + f * math.sin(2.3), g + .1), .004, 'stick', None, 5) for q in (-1, 1) for f in (-.12, .1)]
    X, Y = 2.86, 5.72; g = k.ground(X, Y); house(k, 2.82, 6.02, k.ground(2.82, 6.02), PI / 2, .16, .1, .15, 'iron', (.8, .5, .4), 'solid', door='Y', lit='Yx')
    heap(k, 2.3, 5.72, 0, 5, .08, 1); heap(k, 1.75, 5.24, 0, 4, .07, 1); heap(k, 2.62, 6.2, 0, 3, .05, 1)
    for i in range(7): k.rod((1.52 + .02 * (i % 4), 4.84 - .012 * i, k.ground(1.6, 4.84) + .012 + .02 * (i // 4)), (1.82 + .02 * (i % 4), 4.93 - .012 * i, k.ground(1.8, 4.9) + .012 + .02 * (i // 4)), .009, 'bark', None, 7, WARMW)
    rope_net(k, (1.05, 4.98, k.ground(1.05, 4.98) + .13), (1.3, 5.02, k.ground(1.3, 5.02) + .13), .11, 10); [post(k, a, b, k.ground(a, b) + .15, .005) for a, b in ((1.05, 4.98), (1.3, 5.02))]
    # Crane: a tripod that lifts the boats.
    c = np.array([1.72, 5.34, .42]); [k.rod((c[0] + .13 * math.cos(t), c[1] + .13 * math.sin(t), k.ground(c[0] + .13 * math.cos(t), c[1] + .13 * math.sin(t)) - .02), c, .006, 'stick', None, 6, (.7, .58, .45)) for t in (.3, 2.4, 4.5)]; k.rod(c, c - [0, 0, .2], .0012, 'rope', None, 3); k.box(c - [0, 0, .2], (.006, .004, .012), 'rust')
def mill(k):
    x, y = MILL; g = .1; [k.stone((x + a, y + b, g - .035), (.034, .03, .05), 0, (.62, .6, .55)) for a in np.linspace(-.15, .15, 5) for b in (-.115, .115)]; [k.stone((x + a, y + b, g - .035), (.03, .034, .05), 0, (.62, .6, .55)) for a in (-.17, .17) for b in (-.05, .05)]; k.box((x, y, g - .04), (.16, .11, .05), 'stone', tint=(.5, .48, .44), hit='solid')
    house(k, x, y, g + .015, 0, .165, .115, .22, 'shingle', (.85, .72, .56), 'solid', lit='yYx', door='x', pitch=.75); waterwheel(k, WHEEL, WR); flume(k); keg(k, x - .22, y - .1, k.ground(x - .22, y - .1)); heap(k, x - .26, y + .02, 0, 5, .06, 1); lantern(k, x + .1, y - .14, g + .12, 1.5, tall=0)
    k.box((-1.86, 8.98, .55), (.1, .006, .03), 'plank', .1, tint=OLD); [post(k, -1.86 + a, 8.98, .62, .006) for a in (-.1, .1)]
    for i in range(5): t = i * 2 * PI / 9; k.rod((x - .25 + .0, y - .2, .1), (x - .25, y - .2, .11), .03, 'stone', None, 14, (.6, .58, .55)) if i == 0 else None
def build(k):
    keep_free(k, TRAILS); r = k.rnd; lighthouse(k, *LIGHT, TOP - .02); stilts(k); pontoons(k); wreck(k); beavers(k); mill(k); yard(k)
    k.bridge(k.sag(*ROPE, .07, 20), .095, 'plank'); [k.rod((x, y + s * .115, k.ground(x, y + s * .115) - .04), (x, y + s * .115, z + .16), .011, 'stick', .009, 7, (.6, .48, .38), hit=None) for x, y, z in ((1.1, 8.6, .55), (-1.4, 8.12, .5)) for s in (-1, 1)]; [k.rod((x, y - .125, z + .13), (x, y + .125, z + .13), .006, 'stick', None, 6) for x, y, z in ((1.1, 8.6, .56), (-1.4, 8.12, .51))]
    stone_arch(k, ARCH[0:], .1); [k.rock('b', .23 + s * .15, y, .16, .05, tone=(.6, .62, .62)) for s in (-1, 1) for y in (7.74,)]
    # A natural arch carries the ridge trail over the short cut.
    k.logs((2.1, 4.65, .43), (2.78, 5.02, .43), .02, .1, 6, WARMW)
    # Rocks: rims of the island and the hills, then rubble, then gravel.
    low = (.47, .5, .52); ix, iy = ISLE
    for t in np.arange(0, 6.28, .36): rad = r.uniform(.98, 1.1); x, y = ix + rad * math.cos(t), iy + .84 * rad * math.sin(t); (k.at('trunk', x, y) > .3 and k.rock(BIG[r.integers(6)], x, y, r.uniform(.2, .36), r.uniform(.12, .2), tone=low))
    for x, y, s, t in ((-.14, 7.14, .28, .1), (.12, 7.24, .26, .1)): k.rock('m4', x, y, s, t, tone=low)
    box = (-3.5, 3.5, 4.0, 9.3); k.scatter(46, box, BIG + ['loaf'], (.24, .42), (.06, .17), .8, low, steep=1.6); k.scatter(150, box, BIG + MID, (.1, .22), (.03, .1), .75, low, steep=1.8); k.scatter(420, box, SMALL + MID, (.03, .09), (.01, .035), .9, (.68, .67, .64), steep=1.1); k.scatter(260, box, SMALL, (.02, .045), (.004, .012), .9, (.75, .7, .62), trunk=False)
    cling(k, 60, box, tone=low); cling(k, 16, (-.75, .85, 6.35, 7.5), (.1, .2), low)
    # A keeper's cottage beside the lighthouse, a hut for its boat below.
    house(k, .36, 7.08, TOP - .02, -.35, .1, .075, .12, 'shingle', (1.1, 1.1, 1.05), 'solid', lit='yX', door='y')
    for p in (BAR_S, DELTA, BAR_W):
        for q in p[3:-3:2]: k.rock(MID[r.integers(7)], q[0] + r.uniform(-.13, .13), q[1] + r.uniform(-.13, .13), r.uniform(.07, .12), r.uniform(.006, .017), tone=(.5, .5, .5))
    # Green: reeds and lilies in the bays, bushes and trees on the shore.
    for x, y, n in ((-1.75, 6.2, 60), (-1.9, 7.0, 30), (-1.1, 5.4, 50), (1.9, 6.95, 30), (1.75, 5.75, 40), (.75, 8.25, 40), (-1.25, 7.85, 50), (1.0, 5.15, 30), (-.45, 5.12, 45), (-.65, 9.0, 24), (-1.5, 4.55, 40), (-1.95, 4.4, 40), (-.75, 6.1, 25), (.45, 7.72, 20)): reeds(k, x, y, n, .09)
    for x, y, n in ((-1.45, 6.3, 60), (-.6, 5.5, 60), (1.25, 7.1, 26), (.9, 7.85, 24), (1.55, 6.35, 30), (-1.1, 7.75, 30), (.4, 5.45, 26), (-.35, 7.85, 20)): lilies(k, x, y, n, .13)
    for x, y, h in ((-2.45, 8.85, .75), (-2.9, 8.7, .6), (-1.5, 8.9, .42), (2.75, 8.9, .8), (3.2, 8.5, .6), (3.25, 7.6, .5), (1.65, 8.95, .5), (2.4, 9.0, .55), (-3.1, 5.35, .7), (-2.9, 4.8, .55), (-3.2, 4.5, .62), (-2.55, 4.2, .42), (3.2, 4.4, .7), (3.3, 5.0, .5), (1.75, 4.2, .45), (-3.2, 6.3, .5), (-.22, 7.14, .3), (.02, 7.27, .24), (3.2, 6.9, .42), (.75, 4.15, .5), (-.55, 4.15, .4)):
        if k.at('trunk', x, y) > .24: pine(k, x, y, h)
    for x, y, z, L, s in ((-2.3, 6.35, 0, .22, (.5, .1)), (1.05, 9.1, 0, .2, (-.2, -.5)), (3.1, 8.0, 0, .22, (-.4, -.2))):
        if k.at('trunk', x, y) < .2: continue
        for q in k.branch((x, y, k.ground(x, y) - .03), (*s, 1), .024, L, 3): k.crown(*q, .07, 3, (.9, 1, .6)); k.hang(*q, 2, .04, (.08, .2))
    for kind, n, s, on, hue in (('fern_a', 120, (.05, .11), 'moss', (1, 1, .9)), ('fern_b', 60, (.05, .1), None, (1, 1, .9)), ('weed', 90, (.03, .06), None, (1, 1, 1)), ('nettle', 60, (.05, .09), 'moss', (1, 1, 1)), ('peri', 70, (.03, .06), None, (1, 1, 1)), ('moss', 60, (.012, .03), 'moss', (1, 1, 1)), ('dry_a', 20, (.05, .1), '-moss', (1.3, 1.1, .8)), ('shrub', 26, (.08, .15), None, (1, 1, 1)), ('anth_a', 16, (.05, .09), 'mud', (1, 1, 1))): k.strew(kind, n, box, s, on=on, hue=hue, gap=.05)
    tufts(k, 420, box, on='moss'); tufts(k, 160, box)
    sign(k, -2.35, 7.02, .2); sign(k, 2.4, 6.75, 3.0); sign(k, .24, 4.86, 1.4); sign(k, .55, 8.75, -1.2); sign(k, -.68, 6.5, .4, .1)
