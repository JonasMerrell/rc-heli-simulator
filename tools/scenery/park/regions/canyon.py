"""Red sandstone: three mesas round a slot canyon, a natural arch over the trunk trail, bridges that cross
over each other, a cliff dwelling with a tunnel behind it."""
import frame as C
from frame import *
from regions.temple import both, bore, grid, turn, rockmesh, lathe, tube, drape, top, sit, lantern, brazier
NAME, BOUNDS = 'canyon', (-9., -3.5, 4., 9.)
RED, CREAM, OCHRE, RUST = np.array([.80, .40, .20]), np.array([1., .80, .54]), np.array([.95, .62, .32]), np.array([.55, .24, .13])

# ---- Lines -----------------------------------------------------------------------------------------------
RIM = [(-7.4, 9.0, .62), (-7.3, 8.4, .62), (-7.16, 7.64, .635)]; RIM2 = [(-7.16, 6.72, .69), (-7.45, 6.35, .70), (-7.75, 5.92, .675), (-7.75, 5.74, .655)]; RIM3 = [(-7.75, 5.04, .53), (-7.68, 4.6, .50), (-7.6, 4.0, .50)]
SLOT = curve([(-5.45, 6.98, .105), (-6.05, 6.98, .105), (-6.6, 7.12, .10), (-7.2, 7.26, .10), (-7.85, 7.16, .10), (-8.27, 6.8, .11), (-8.38, 6.3, .125), (-8.27, 5.78, .14), (-7.85, 5.48, .14), (-7.3, 5.52, .13), (-6.75, 5.62, .11), (-6.2, 5.52, .09), (-5.6, 5.55, .085)], 6)
PUEBLO = curve([(-5.6, 8.95, .15), (-5.92, 8.8, .20), (-6.17, 8.5, .30), (-6.24, 8.12, .36), (-6.38, 7.88, .355), (-6.7, 7.76, .32), (-7.1, 7.86, .24), (-7.52, 7.86, .16), (-7.8, 7.58, .115), (-7.86, 7.22, .10)], 6)
SKY = [(-7.26, 8.15, .62), (-7.0, 7.75, .62), (-6.75, 7.56, .62), (-6.32, 7.52, .62)]; SKY2 = [(-4.68, 8.22, .52), (-4.3, 8.5, .52), (-3.98, 8.42, .49), (-3.82, 8.1, .36), (-3.85, 7.7, .16), (-3.95, 7.4, .07)]
LOW = [(-6.16, 7.96, .36), (-4.74, 6.98, .42)]; LOW2 = [(-4.74, 6.98, .42), (-4.5, 6.75, .47), (-4.35, 6.4, .55)]
ARCH = [(-6.75, 6.22, .71), (-6.4, 6.2, .75), (-6.0, 6.2, .84), (-5.6, 6.21, .885), (-5.2, 6.24, .82), (-4.85, 6.28, .68), (-4.55, 6.3, .57)]
BUTTE = curve([(-4.75, 4.3, .055), (-4.3, 4.45, .09), (-3.98, 4.85, .19), (-3.95, 5.3, .34), (-4.15, 5.7, .50), (-4.3, 6.05, .555), (-4.4, 6.27, .56)], 6)
DRY = [(-5.45, 4.95, .06), (-6.05, 4.95, .09), (-6.28, 4.93, .12), (-6.98, 4.82, .49), (-7.25, 4.7, .50), (-7.68, 4.6, .50)]
TRAILS = {
    'rim': dict(p=RIM + RIM2 + RIM3, w=.12), 'slot': dict(p=SLOT, w=.13), 'pueblo': dict(p=PUEBLO, w=.12),
    'sky bridge': dict(p=SKY + SKY2, w=.12), 'low bridge': dict(p=PUEBLO[:18] + LOW + LOW2[1:], w=.1), 'arch': dict(p=BUTTE + ARCH[::-1][1:] + [(-7.1, 6.3, .705), (-7.4, 6.35, .70)], w=.12), 'dry fall': dict(p=DRY, w=.12)}

def strata(h, X, Y):
    """Colour of sandstone at a height: bands that dip a little."""
    q = (h + .05 * noise(X * .9, Y * .9, 71) + .02 * X) / .078; i = np.floor(q).astype(int); f = smooth(.82, 1., q - i); T = np.array([RED, OCHRE, RED * .8, CREAM, OCHRE * .92, RUST, RED * 1.08, CREAM * .9, RED * .9, OCHRE, RUST * 1.2, CREAM * .95, RED]); return mix(T[i % len(T)], T[(i + 1) % len(T)], f[..., None])
def mesa(w, line, top, wd=.17, seed=1, thick=.12):
    """A flat topped rock round a line of (x, y, radius), with ledges in its walls. Returns how deep inside a place is."""
    d, r = w.near(line); q = r - d + .06 * noise(w.X * 2.3, w.Y * 2.3, seed) + .022 * (ridged(w.X * 4.6, seed + 1, w.Y * 4.6) - .5) + .012 * w.n2; h = top * smooth(-.02, wd, q) ** .8
    h = mix(h, np.minimum(w.layers(h, thick, .55, seed), top), .8) + .008 * w.n2 * (q > 0); b_ = 2.2 * fbm(w.X * 2.6, w.Y * 2.6, seed + 40); h += .020 * (np.floor(b_) + smooth(.7, 1., b_ - np.floor(b_))) * smooth(wd * .9, wd * 1.5, q); w.h = np.where(q > -.02, np.maximum(w.h, h), w.h); return q
def slot(w, line, half, rise=3.6):
    """Cuts a winding narrow canyon with fluted walls."""
    d, v = w.near(line); e = d - half * (1 + .3 * noise(w.X * 2.6, w.Y * 2.6, 81)) - .012 * w.n2; e_ = np.maximum(e, 0); g = np.minimum(e_ * 9, .10 + e_ * rise) + .035 * np.sin(np.maximum(e, 0) * 60) * (e > .01) + .02 * w.n2 * (e > .02); w.h = np.maximum(np.minimum(w.h, v + .008 * w.n2 + g), v + .008 * w.n2 - np.maximum(d - half - .02, 0) * .3 - 9 * (d > .5)); return d

def land(w):
    X, Y, n1, n2 = w.X, w.Y, w.n1, w.n2; w.h = .05 + .02 * np.clip(Y - 4, 0, 5) + .022 * n1 + .01 * n2; w.sand = .75 + .3 * n1; w.grav = smooth(.1, .5, n2 - .5 * n1)
    mesa(w, [(-6.95, 4.42, .4), (-6.3, 4.4, .3)], .24, .12, 11, .08); mesa(w, [(-4.1, 4.9, .42), (-3.8, 5.3, .4)], .22, .14, 12, .07); mesa(w, [(-4.05, 5.75, .72), (-4.1, 6.5, .72)], .27, .13, 25, .07); mesa(w, [(-4.2, 5.75, .5), (-4.25, 6.5, .5)], .55, .15, 13)
    mesa(w, [(-4.0, 8.5, .8)], .26, .13, 26, .07); mesa(w, [(-4.0, 8.55, .58), (-4.4, 8.4, .36)], .52, .15, 14); w.h = np.maximum(w.h, .26 * smooth(-3.86, -3.5, X + .06 * n2) * smooth(6.9, 6.6, np.abs(Y - 4.) * 0 + Y))
    mesa(w, [(-8.4, 8.4, .8), (-7.2, 8.4, .82), (-6.75, 8.25, .58), (-6.7, 7.95, .5)], .62, .16, 15); mesa(w, [(-8.5, 9.2, .8), (-7.35, 9.25, .6)], .62, .16, 15); mesa(w, [(-6.75, 7.62, .3), (-6.42, 7.56, .28)], .62, .12, 16)
    mesa(w, [(-8.4, 7.3, .5), (-7.6, 7.6, .45)], .62, .15, 27); mesa(w, [(-7.8, 6.33, .75), (-6.8, 6.28, .72)], .70, .16, 17); mesa(w, [(-6.0, 6.5, .16), (-6.02, 6.02, .16)], .33, .1, 28, .08); mesa(w, [(-7.05, 5.45, .5), (-6.62, 5.45, .42)], .50, .14, 18)
    mesa(w, [(-8.3, 4.5, .66), (-7.5, 4.6, .74), (-7.7, 3.8, .55)], .50, .16, 19); q = mesa(w, [(-6.72, 8.32, .33), (-6.6, 8.1, .3)], .76, .1, 20)
    mesa(w, [(-8.75, 8.45, .7), (-8.5, 8.6, .5)], .92, .2, 21); mesa(w, [(-6.85, 6.55, .2), (-6.6, 6.55, .14)], .88, .1, 22); mesa(w, [(-8.75, 4.5, .5)], .80, .2, 23); mesa(w, [(-9.0, 7.6, .36), (-9.0, 5.2, .36)], 1.02, .2, 24, .15)
    mesa(w, [(-6.12, 8.42, .2), (-6.16, 7.98, .25), (-6.45, 7.84, .28)], .36, .1, 29, .08)
    for p in (RIM, RIM2, RIM3, SKY, [(-6.95, 6.27, .705), (-7.45, 6.35, .70)], ARCH[:3][:1] + [(-6.95, 6.27, .705)], LOW2[:1] + LOW2, SKY2, BUTTE): w.carve(p, .13, .07, .008)
    slot(w, SLOT, .165); w.carve(PUEBLO[42:], .14, .06)
    a, b = DRY[2], DRY[3]; w.carve(DRY[:3], .15, .15, .01); w.carve(DRY[3:], .14, .1, .008); w.steps(a, b, .16, 9)
    # Under the rock: the alcove of the dwelling, the way behind it, and the tunnel through the saddle.
    bore(w, [(-6.34, 8.72, .33), (-6.42, 8.3, .355), (-6.44, 8.0, .36)], .30, .27, .03, .25); w.carve(PUEBLO[:16], .13, .05); bore(w, PUEBLO[20:46], .145, .22, .04); bore(w, [p for p in SLOT if -7.35 < p[0] < -6.3 and p[1] < 6], .16, .23, .04)
    # Colours, and what lies on the ledges.
    s = np.clip(np.hypot(*np.gradient(w.h, CELL)[::-1]), 0, 4); hi = smooth(.16, .24, w.h + .03 * n1); w.tint = strata(w.h, X, Y) * (1 + .16 * n1 + .12 * n2)[..., None]; flat = smooth(.8, .3, s)
    w.sand = np.where(hi > .5, flat * smooth(-.15, .4, n1 + .7 * n2) * .8, w.sand * smooth(1.2, .5, s)); w.grav = w.grav * smooth(1.2, .4, s) * (1 - .5 * hi); w.damp = .5 * smooth(.3, 0., w.near(SLOT)[0]) * smooth(-6.6, -7.4, X)

# ---- Shapes ------------------------------------------------------------------------------------------------
sandrock = lambda V, seed=5: strata(V[:, 2], V[:, 0], V[:, 1]) * (1 + .35 * fbm(V[:, 0] * 9 + V[:, 2] * 4, V[:, 1] * 9, seed))[:, None]
def arch(k, line, half, hole, thick=.07):
    """A natural arch along a line (x, y, top): hole = (along-line position of its middle, half width, floor, height), in metres."""
    P = np.array(line); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P[:, :2], axis=0).T))]; ns, nt = int(L[-1] / .025) + 1, 15; s = np.linspace(0, L[-1], ns); c = np.stack([np.interp(s, L, P[:, a]) for a in range(3)], -1); d = np.gradient(c[:, :2], axis=0); d /= np.linalg.norm(d, axis=1, keepdims=True); o = np.stack([-d[:, 1], d[:, 0]], -1); q = np.clip(np.abs(s - hole[0]) / hole[1], 0, 1); under = np.where(q < 1, hole[2] + hole[3] * np.sqrt(np.clip(1 - q ** 2.4, 0, 1)), hole[2] - .05); wide = half * (1 + .55 * q ** 3)
    V, n = [], 26   # a ring of points round each slice
    for i in range(ns):
        a = np.linspace(0, 2 * PI, n + 1); u, v = np.cos(a), np.sin(a); u = np.sign(u) * np.abs(u) ** .55; hi, lo = c[i, 2], min(under[i], c[i, 2] - thick); z = np.where(v > 0, hi - .035 * (1 - np.abs(v) ** .35), 0); mid = (hi + lo) / 2; z = mid + (hi - mid) * np.sign(v) * np.abs(v) ** .45; lump = 1 + .16 * noise(s[i] * 5 + 3, z * 6, 8) + .10 * np.sin(z * 2 * PI / .11 + 2 * noise(s[i] * 3, z * 2, 4)) * (np.abs(u) > .75); w_ = wide[i] * np.where(v > .8, 1., lump); V.append(np.stack([c[i, 0] + o[i, 0] * u * w_, c[i, 1] + o[i, 1] * u * w_, z + .012 * noise(s[i] * 14 + u * 3, z * 14, 6) * (v < .8)], -1)); V[-1][-1] = V[-1][0]
    V = np.concatenate(V); T = grid(n + 1, ns); caps = [[0, j + 1, j] for j in range(1, n - 1)] + [[(ns - 1) * (n + 1), (ns - 1) * (n + 1) + j, (ns - 1) * (n + 1) + j + 1] for j in range(1, n - 1)]; nn = V[T[len(T) // 4]]; mid = c[ns // 4]
    if np.dot(np.cross(nn[1] - nn[0], nn[2] - nn[0]), nn.mean(0) - np.array([*c[min(ns - 1, (len(T) // 4) // n)][:2], nn[:, 2].mean()])) < 0: T = T[:, ::-1]
    else: caps = [t[::-1] for t in caps]
    rockmesh(k, V, np.concatenate([T, caps]), sandrock(V), hit='deck')
def hoodoo(k, x, y, h, r, seed, cap=1.5, lean=(0., 0.), z=None, hit='solid'):
    """A pillar of soft rock under a hard cap."""
    z = top(k, x, y) if z is None else z; nz = max(9, int(h / .014)); n = 16; t = np.linspace(0, 1, nz); a = np.linspace(0, 2 * PI, n + 1); neck = 1.25 - .66 * smooth(0, .75, t) + .07 * np.sin(t * h * 2 * PI / .06 + seed) + .26 * noise(t * h * 13, t * 0 + seed, 3); neck = np.where(t > .8, cap * np.sqrt(np.clip(1 - ((t - .9) / .115) ** 2, .0, 1)) * .95, neck); neck[-1] = 0; R = r * neck[:, None] * (1 + .30 * noise(np.cos(a)[None] * 1.4 + seed, np.sin(a)[None] * 1.4 + t[:, None] * 2.5, 5) + .08 * noise(np.cos(a)[None] * 4 + seed, np.sin(a)[None] * 4 + t[:, None] * 9, 6)); R[:, -1] = R[:, 0]
    b = lambda i: lean[i] * h * t[:, None] ** 1.3; V = np.stack([x + b(0) + R * np.cos(a), y + b(1) + R * np.sin(a), np.broadcast_to(z - .03 + t[:, None] * (h + .03), R.shape)], -1).reshape(-1, 3); col = sandrock(V, 7 + seed % 5) * np.where(np.repeat(t, n + 1) > .8, .62, 1.05)[:, None]; rockmesh(k, V, grid(n + 1, nz), col, hit=hit)
def shelves(k, box, levels, clear, seed=1, out=(.004, .036), thick=1.):
    """Beds of hard rock that stick out of steep walls at the given heights, all the way round, each in its own colour."""
    w = k.w; s = np.s_[int((box[2] - C.Y0) / CELL):int((box[3] - C.Y0) / CELL):2, int((box[0] - C.X0) / CELL):int((box[1] - C.X0) / CELL):2]; X, Y, H = w.X[s], w.Y[s], blur(w.h, 1)[s]; gy, gx = np.gradient(H, CELL * 2); free = np.min([along(p, X, Y)[0] - q for p, q in clear] or [X * 0 + 9], 0) if clear else X * 0 + 9
    for n, z in enumerate(levels):
        L = z + .016 * noise(X * .9, Y * .9, 71); D = H - L; ok = np.hypot(gx, gy) > 1.6; P = []; nx = D.shape[1]
        def cross(a, b):   # where the wall passes this height between two corners: place, outward direction
            t = D[a] / (D[a] - D[b] + 1e-12); f = lambda F: F[a] + (F[b] - F[a]) * t; g = np.stack([f(gx), f(gy)], -1); g /= np.maximum(np.linalg.norm(g, axis=-1, keepdims=True), 1e-9); return np.stack([f(X), f(Y), f(L), -g[..., 0], -g[..., 1], f(free)], -1)
        for tri in (((0, 0), (0, 1), (1, 1)), ((0, 0), (1, 1), (1, 0))):
            I, J = np.mgrid[0:D.shape[0] - 1, 0:nx - 1]; c_ = [(I + a, J + b) for a, b in tri]; sg = [D[q] > 0 for q in c_]; good = ok[I, J]
            for lone in range(3):
                o1, o2 = (lone + 1) % 3, (lone + 2) % 3; m = good & (sg[lone] != sg[o1]) & (sg[lone] != sg[o2])
                if not m.any(): continue
                a = tuple(q[m] for q in c_[lone]); p, q = cross(a, tuple(v[m] for v in c_[o1])), cross(a, tuple(v[m] for v in c_[o2])); up = sg[lone][m]; P.append(np.where(up[:, None, None], np.stack([p, q], 1), np.stack([q, p], 1)))
        if not P: continue
        P = np.concatenate(P); P = P[P[:, :, 5].min(1) > 0]
        if not len(P): continue
        F = P.reshape(-1, 6); x, y = F[:, 0], F[:, 1]; nn = noise(x * 6 + n * 9, y * 6, seed) * .7 + noise(x * 19, y * 19 + n * 5, seed + 1) * .45 + noise(x * 47, y * 47 + n * 5, seed + 4) * .3; o = mix(out[0], out[1], .35 + .75 * nn) * smooth(0, .05, F[:, 5]) * smooth(-.38, -.18, noise(x * 1.7 + n * 13, y * 1.7, seed + 6)); keep = np.repeat(o.reshape(-1, 2).min(1) > .003, 2)
        if keep.sum() < 4: continue
        F, nn, o, x, y = F[keep], nn[keep], o[keep], x[keep], y[keep]; th = thick * (.013 + .012 * ((n * 7 + seed) % 5) / 4) * (1 + .7 * noise(x * 1.6 + n * 3, y * 1.6, seed + 2)) * np.clip(o / .014, .12, 1); jit = .004 * noise(x * 31, y * 31 + n, seed + 3); ring = [(-.03, .9), (1., .8), (.72, -.75), (-.03, -1.)]
        W = [np.stack([x + F[:, 3] * (o * e if e > 0 else e), y + F[:, 4] * (o * e if e > 0 else e), F[:, 2] + th * h + (jit if e > 0 else 0)], -1).reshape(-1, 2, 3) for e, h in ring]; m = len(F) // 2; base = [CREAM, RUST * 1.35, OCHRE, RED * .85, CREAM * .9, RED, OCHRE * .8][(n * 3 + seed) % 7]; col = (base * (1 + .22 * nn + .2 * noise(x * 40, y * 40, 9))[:, None]).reshape(-1, 2, 3)
        for q, shade in ((0, 1.1), (1, .95), (2, .5)):
            V = np.concatenate([W[q][:, 0], W[q][:, 1], W[q + 1][:, 1], W[q + 1][:, 0]]); b = np.arange(m); T = np.concatenate([np.stack([b, b + m, b + 2 * m], -1), np.stack([b, b + 2 * m, b + 3 * m], -1)]); nrm = np.cross(V[T[:m, 1]] - V[T[:m, 0]], V[T[:m, 2]] - V[T[:m, 0]]); f = F.reshape(-1, 2, 6)[:, 0]; want = nrm[:, 2] if q == 0 else -nrm[:, 2] if q == 2 else (nrm[:, :2] * f[:, 3:5]).sum(1); T = T[:, ::-1] if (want < 0).mean() > .5 else T; rockmesh(k, V, T, np.concatenate([col[:, 0], col[:, 1], col[:, 1], col[:, 0]]) * shade)
def steps_up(k, a, b, half=.028, n=None):
    """A thin wooden ladder leaning from a to b."""
    a, b = np.array(a, float), np.array(b, float); d = b - a; o = np.array([-d[1], d[0], 0]); o = o / max(np.linalg.norm(o), 1e-6) * half; [k.rod(a + o * s, b + o * s * .85 + d * .06, .0042, 'stick', .0034, 5, (.9, .75, .55), .1) for s in (-1, 1)]; m = n or max(3, int(np.linalg.norm(d) / .024)); [k.rod(a + d * i / m - o * 1.12, a + d * i / m + o * 1.12, .003, 'stick', None, 5, (.8, .65, .5), .1) for i in range(1, m + 1)]
ADOBE = np.array([1.05, .86, .66])
def house(k, x, y, z, yaw, w, d, h, windows=(0,), door=None, lit=True, tint=1., hit=None):
    """One room of the cliff dwelling: a mud brick box with beams, a parapet and small lit windows. Its front looks along -y turned by yaw."""
    c, s = math.cos(yaw), math.sin(yaw); P = lambda a, b, e: (x + c * a - s * b, y + s * a + c * b, z + e); t = ADOBE * tint * k.rnd.uniform(.82, 1.08); hit = hit or sit(k, x, y, z + .05)
    k.box(P(0, 0, h / 2 - .01), (w, d, h / 2 + .01), 'stone', yaw + k.rnd.uniform(-.02, .02), 0, 0, t, .6, hit, .04, 'xXyY'); k.box(P(0, 0, h - .012), (w - .008, d - .008, .003), 'stone', yaw, 0, 0, t * .8, .4, None, .05, 'Z')
    for q, a, b in (((0, -d + .004, h + .004), w, .006), ((0, d - .004, h + .004), w, .006), ((-w + .004, 0, h + .004), .006, d), ((w - .004, 0, h + .004), .006, d)): k.box(P(*q), (a, b, .012), 'stone', yaw, k.rnd.uniform(-.01, .01), 0, t * 1.06, .4)
    m = max(2, int(w / .02)); [k.rod(P((i + .5) / m * 2 * w - w, -d + .01, h - .026), P((i + .5) / m * 2 * w - w + k.rnd.uniform(-.002, .002), -d - .022 - k.rnd.uniform(0, .008), h - .027), .0045, 'stick', None, 6, (.7, .55, .4), .1) for i in range(m)]
    for a in windows:
        e = h * k.rnd.uniform(.5, .6); k.box(P(a, -d - .0005, e), (.013, .002, .015), 'bulb' if lit else 'black', yaw, faces='xXyzZ'); k.box(P(a, -d - .003, e + .019), (.02, .005, .0035), 'stick', yaw, tint=(.6, .5, .4), m=.1); k.box(P(a, -d - .003, e), (.0018, .003, .015), 'stick', yaw, tint=(.5, .4, .3), m=.1); k.box(P(a, -d - .003, e - .018), (.018, .005, .003), 'stone', yaw, tint=t * 1.1)
    if door is not None: k.box(P(door, -d - .0005, .032), (.017, .002, .034), 'black', yaw, faces='xXyzZ'); k.box(P(door, -d - .003, .07), (.024, .005, .004), 'stick', yaw, tint=(.6, .5, .4), m=.1); k.box(P(door + .008, -d - .003, .034), (.009, .001, .03), 'cloth', yaw, tint=(9., 2.2, 1.3))
def pot(k, x, y, s, z=None, tint=(1.3, .75, .5)): z = top(k, x, y) if z is None else z; lathe(k, (x, y, z - .002), [(0, 0), (.4 * s, 0), (.5 * s, .3 * s), (.42 * s, .62 * s), (.24 * s, .78 * s), (.3 * s, .92 * s), (.2 * s, .9 * s), (0, .7 * s)], 'stone', 11, np.array(tint) * k.rnd.uniform(.7, 1.1))
def saguaro(k, x, y, h, arms=2, z=None):
    """A tall ribbed cactus."""
    z = top(k, x, y) - .01 if z is None else z; g = np.array([1.05, .78, .75]) * k.rnd.uniform(.7, 1.1)
    def limb(P, r):
        P = np.array(P); D = np.gradient(P, axis=0); D /= np.linalg.norm(D, axis=1, keepdims=True); N = len(P); a = np.linspace(0, 2 * PI, 23); rr = r * np.minimum(1, np.sqrt(np.clip(np.linspace(6, 0, N), 0, 1))) * (1 + .1 * np.cos(np.arange(N) * .8)); q = 1 + .13 * np.where(np.arange(23) % 2, -1, 1); q[-1] = q[0]; V = []; x_ = np.array([1., 0, 0])
        for i in range(N): x_ = x_ - D[i] * (x_ @ D[i]); x_ /= np.linalg.norm(x_); V.append(P[i] + rr[i] * q[:, None] * (np.cos(a)[:, None] * x_ + np.sin(a)[:, None] * np.cross(D[i], x_)))
        V = np.concatenate(V); k.put('green', V, grid(23, N), V[:, :2], g * np.tile(np.where(np.arange(23) % 2, .55, 1.5), N)[:, None], 'solid' if r > .014 else None)
    limb([(x, y, z + h * t) for t in np.linspace(0, 1, 14)], h * .085)
    for i in range(arms): a = k.rnd.uniform(0, 6.3); e = z + h * k.rnd.uniform(.3, .55); u = np.array([math.cos(a), math.sin(a), 0]); L = h * k.rnd.uniform(.25, .42); limb([np.array([x, y, e]) + u * h * .24 * math.sin(min(t * 2, 1) * PI / 2) + np.array([0, 0, L * max(0, t - .22) * 1.3 + .01 * t]) for t in np.linspace(0, 1, 11)], h * .055)
    for i in range(3): q = k.rnd.uniform(0, 6.3); k.bulb((x + math.cos(q) * h * .05, y + math.sin(q) * h * .05, z + h), h * .02, 'red' if h > .16 else 'yellow')
def pear(k, x, y, s, n=9):
    """A cactus of flat pads."""
    z = top(k, x, y); pads = [(np.array([x, y, z - s * .1]), np.array([k.rnd.normal(0, .3), k.rnd.normal(0, .3), 1.]), s)]; a = np.linspace(0, 2 * PI, 11)[:-1]
    for i in range(n):
        p, d, r = pads[i if i < 3 else k.rnd.integers(len(pads))] if i else pads[0]
        if i: d = d + k.rnd.normal(0, .75, 3); d[2] = abs(d[2]) + .15; d /= np.linalg.norm(d); p = p + pads[0][1] / np.linalg.norm(pads[0][1]) * 0 + d * r * .75; r = s * k.rnd.uniform(.5, .8)
        d = d / np.linalg.norm(d); o = np.cross(d, k.rnd.normal(0, 1, 3)); o /= np.linalg.norm(o); m = np.cross(d, o); c = p + d * r * .5; g = np.array([1.25, .95, .95]) * k.rnd.uniform(.8, 1.3); V = [c + m * r * .1] + [c + d * r * .55 * math.sin(b) + o * r * .4 * math.cos(b) for b in a] + [c - m * r * .1]; k.put('green', V, [[0, 1 + j, 1 + (j + 1) % 10] for j in range(10)] + [[11, 1 + (j + 1) % 10, 1 + j] for j in range(10)], np.zeros((12, 2)), g); pads.append((p + d * r * .3, d, r))
        if k.rnd.random() < .4: k.bulb(c + d * r * .58, r * .07, 'red')
def agave(k, x, y, s, n=16, tint=(1.7, 1.35, 1.7), z=None):
    z = top(k, x, y) if z is None else z
    for i in range(n): a = i * 2.4; e = .35 + .9 * i / n; u = np.array([math.cos(a) * math.cos(e), math.sin(a) * math.cos(e), math.sin(e)]); o = np.array([-math.sin(a), math.cos(a), 0]) * s * .11; p = np.array([x, y, z]); q = p + u * s * .5 - [0, 0, .02 * s]; t = p + u * s + [0, 0, .06 * s]; k.put('green', [p - o * .7, p + o * .7, q + o, q - o, t, q + [0, 0, -.05 * s]], [[0, 1, 5], [1, 2, 5], [0, 5, 3], [3, 5, 4], [5, 2, 4], [1, 0, 5], [2, 1, 5], [5, 0, 3], [5, 3, 4], [2, 5, 4]], np.zeros((6, 2)), np.array(tint) * k.rnd.uniform(.75, 1.15))
def skeleton(k, x, y, yaw, L, ribs=11):
    """The bones of something very big, half in the sand: spine, ribs, skull."""
    R = turn(yaw); P = lambda a, b, e: np.array([x, y, k.ground(x, y)]) + R @ np.array([a, b, e]) * L; B = (.85, .74, .54); sp = lambda t: P(t - .5, .05 * math.sin(t * 5), .10 + .13 * math.sin(PI * min(1, t * 1.15)) - .14 * max(0, t - .62))
    for i in range(26): t = i / 25; q = sp(t); s = .030 * (1 - .7 * abs(t - .3)); lathe(k, q, [(0, -.5 * s), (.5 * s, -.45 * s), (.36 * s, 0), (.5 * s, .45 * s), (0, .5 * s)], 'white', 8, B, turn(yaw) @ np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]]), None, .1); k.rod(q, q + [0, 0, s * 1.5], s * .16, 'white', s * .08, 5, B)
    for i in range(ribs):
        t = .16 + .042 * i; q = sp(t); w = .17 * math.sin(PI * (i + 1.5) / (ribs + 2)) + .03
        for s in (-1, 1): tube(k, [q + R @ np.array([.02 * f, s * w * math.sin(f * 2.4) * 1.05, -(.02 + .23 * f ** 1.5)]) * L for f in np.linspace(0, 1, 8)], .0065, 'white', np.array(B) * k.rnd.uniform(.8, 1.05), .5, 6, .2)
    c = sp(-.06) + [0, 0, -.045 * L]; S = turn(yaw + PI + .25, -.12); ss = .16 * L
    lathe(k, c, [(0, -.5 * ss), (.17 * ss, -.46 * ss), (.2 * ss, -.2 * ss), (.32 * ss, .12 * ss), (.36 * ss, .34 * ss), (.22 * ss, .5 * ss), (0, .52 * ss)], 'white', 10, B, S @ np.array([[0, 0, -1], [0, 1, 0], [1, 0, 0]]) @ np.diag([.8, 1, 1]), 'solid', .1, .2)
    for s in (-1, 1): k.bulb(c + S @ np.array([-.18, s * .26, .14]) * ss, .05 * ss, 'black'); tube(k, [c + S @ np.array([-.3 + .5 * f, s * (.16 + .16 * f), .28 + .5 * math.sin(f * 1.7)]) * ss for f in np.linspace(0, 1, 6)], .05 * ss, 'white', np.array(B) * .9, .15, 7); tube(k, [c + S @ np.array([-.3 + .8 * f, s * (.22 - .12 * f), -.34 - .05 * f]) * ss for f in np.linspace(0, 1, 5)], .035 * ss, 'white', B, .6, 6)
def wheel(k, c, r, axis, tilt=0., tint=(.85, .65, .5), spokes=10, broken=0):
    """A wagon wheel in the plane across `axis` (yaw)."""
    R = turn(axis, tilt); a = np.linspace(0, 2 * PI, 21); p = lambda f, b: np.array(c) + R @ np.array([0, math.cos(b) * f, math.sin(b) * f]) * r
    for i in range(20 - broken): k.rod(p(1, a[i]), p(1, a[i + 1]), r * .075, 'stick', None, 6, tint, .1); k.rod(p(1.05, a[i]), p(1.05, a[i + 1]), r * .035, 'rust', None, 5)
    for i in range(spokes):
        if i * 20 / spokes < 20 - broken: b = i / spokes * 2 * PI; k.rod(p(.12, b), p(.97, b), r * .04, 'stick', r * .032, 5, tint, .1)
    k.rod(np.array(c) - R @ np.array([.16, 0, 0]) * r, np.array(c) + R @ np.array([.16, 0, 0]) * r, r * .14, 'stick', None, 9, tint, .1, 'solid')
def wagon(k, x, y, yaw, s=1., roll=.22):
    """A covered wagon that broke down: bed, hoops with torn canvas, wheels."""
    z = k.ground(x, y) + .035 * s; R = turn(yaw, .10, roll); P = lambda a, b, e: np.array([x, y, z]) + R @ np.array([a, b, e]) * s; W = (.9, .72, .55)
    for i in range(6): k.rod(P(-.17, (i - 2.5) * .028, .03), P(.17, (i - 2.5) * .028, .03), .012 * s, 'plank', None, 4, np.array(W) * k.rnd.uniform(.7, 1.1), .2)
    for b in (-1, 1):
        for j in range(3):
            if (b, j) != (1, 2): k.box(P(0, b * .082, .052 + j * .022), (.175 * s, .004 * s, .010 * s), 'plank', yaw, roll * b * 0 + roll, -.10, np.array(W) * k.rnd.uniform(.7, 1.1), .2)
    k.box(P(0, 0, .04), (.17 * s, .08 * s, .05 * s), 'none', yaw, hit='solid')
    hoop = lambda a, f: P(a, .083 * math.cos(f), .085 + .11 * math.sin(f)); fs = np.linspace(0, PI, 11)
    for a in (-.16, -.08, 0., .08, .16): tube(k, [hoop(a, f) for f in fs], .0032 * s, 'stick', (.8, .65, .5), 1., 5, 0)
    aa = np.linspace(-.17, .09, 14); V = np.array([hoop(a, f) + R @ np.array([0, 0, -.012 * abs(math.sin((a + .16) / .08 * PI)) * math.sin(f)]) * s + [0, 0, .003] for f in fs for a in aa]); T = grid(14, 11); keep = noise(V[T].mean(1)[:, 0] * 13, V[T].mean(1)[:, 2] * 13 + V[T].mean(1)[:, 1] * 13, 12) > -.42; T = T[keep]; both(k, 'white', V, T, None, np.array([.80, .68, .50]) * (.8 + .3 * noise(V[:, 0] * 25, V[:, 2] * 25, 3))[:, None])
    wheel(k, P(-.12, -.10, .02), .062 * s, yaw + PI / 2 + .1, .1); wheel(k, P(-.12, .105, .03), .062 * s, yaw + PI / 2, -.1); wheel(k, P(.13, -.105, .0), .05 * s, yaw + PI / 2 - .3, .35, broken=6); q = P(.27, .12, 0); wheel(k, (q[0], q[1], k.ground(q[0], q[1]) + .012), .05 * s, yaw, 1.45); k.rod(P(.17, 0, .02), P(.36, .03, -.02), .007 * s, 'stick', None, 6, W, .1)
def deadtree(k, x, y, h, lean=(0., 0.), n=4, r=None): k.branch((x, y, top(k, x, y) - .02), (*lean, 1), r or h * .075, h * .42, n, (.95, .82, .68))

def build(k):
    rnd = k.rnd; few = lambda p: p[::3] + p[-1:]; ways = [(RIM, .14), (RIM2, .14), (RIM3, .14), (few(SLOT), .15), (few(PUEBLO), .14), (SKY, .14), (SKY2, .14), (LOW2, .14), (few(BUTTE), .14), (ARCH, .16), (DRY, .16), ([(-6.5, 8.68, 0), (-6.5, 7.95, 0)], .16)]
    # The great arch, a small one on the southern mesa, and lips of hard rock along the edges.
    arch(k, [(-6.62, 6.2, .705)] + ARCH[1:-1] + [(-4.42, 6.3, .555)], .155, (1.12, .60, .03, .66), .10); arch(k, [(-8.62, 4.62, .74), (-8.4, 4.72, .88), (-8.1, 4.86, .90), (-7.98, 4.98, .52)], .045, (.42, .20, .42, .38), .05)
    near_ = [(p, w - .03) for p, w in ways if p not in (few(SLOT),)] + [(few(SLOT), .165)]; shelves(k, (-9., -3.5, 3.6, 9.3), (.17, .215, .29, .325, .40, .47, .51, .585, .66, .74, .80, .90), near_, 3); shelves(k, (-6.1, -3.5, 3.9, 9.), (.10, .135), [(p, w) for p, w in near_] + [(TRUNK['ring'][60:130], .22)], 4, (.004, .03)); shelves(k, (-9., -3.5, 3.6, 9.3), (.225, .478, .534, .602, .682, .742, .862, .902, 1.0), near_, 7, (.016, .062), thick=1.7)
    # Bridges on three storeys.
    posts = lambda p, q, half: [k.rod((p[0] + s * q[0] * half, p[1] + s * q[1] * half, top(k, p[0], p[1]) - .03), (p[0] + s * q[0] * half, p[1] + s * q[1] * half, p[2] + .11), .008, 'stick', .006, 7, (.7, .58, .45), .1, 'deck') for s in (-1, 1)]
    for a, b, half, kind, dip in ((RIM[-1], RIM2[0], .10, 'plank', .015), (RIM2[-1], RIM3[0], .10, 'twig', .02), (SKY[-1], SKY2[0], .10, 'twig', .05), (LOW[0], LOW[1], .10, 'plank', .035)):
        a, b = np.array(a), np.array(b); u = (b - a) / np.linalg.norm((b - a)[:2]); a2, b2 = a - u * .05 + [0, 0, .004], b + u * .05 + [0, 0, .004]; k.bridge(k.sag(a2, b2, dip), half, kind); o = (-u[1], u[0]); posts(a2, o, half + .02); posts(b2, o, half + .02)
    # The cliff dwelling: rooms in the alcove, more on the mesa's shoulder and high in the western wall.
    z = .355
    for y, w, h, win, door in ((8.52, .085, .15, (-.045, .04), None), (8.34, .075, .11, (.035,), -.03), (8.18, .07, .17, (-.03, .03), None), (8.03, .06, .12, (-.02,), .025)): house(k, -6.655, y, z - .01, PI / 2, w, .07, h, win, door, hit='solid')
    house(k, -6.70, 8.26, z + .10, PI / 2, .06, .05, .09, (0,), hit='solid'); steps_up(k, (-6.53, 8.36, z), (-6.60, 8.36, z + .115)); steps_up(k, (-6.53, 8.10, z), (-6.585, 8.10, z + .17)); [lantern(k, -6.50, y, z + .20, 1.) for y in (8.45, 8.12)]
    for y, s in ((8.6, .05), (8.43, .035), (8.25, .045), (8.22, .03), (7.98, .04)): pot(k, -6.55, y, s, z)
    for q in ((-6.95, 8.62, 0.05, .10, .08, .13, (-.05, .04), None), (-6.78, 8.80, .3, .07, .07, .10, (.02,), -.025), (-8.05, 8.02, -.15, .11, .08, .15, (-.06, 0., .06), None), (-7.86, 7.98, .1, .06, .06, .10, (.0,), .03), (-8.24, 8.12, .1, .08, .07, .20, (-.03, .03), None), (-7.40, 5.93, 2.9, .07, .06, .11, (0.03,), -.025), (-6.62, 5.95, .1, .07, .06, .12, (-.02,), .03), (-4.05, 6.75, -1.4, .08, .07, .13, (-.04, .03), None), (-3.95, 6.55, -1.5, .06, .06, .09, (.0,), .03), (-8.3, 5.05, .5, .08, .06, .12, (.03,), -.03)): house(k, q[0], q[1], top(k, q[0], q[1]) - .008, *q[2:])
    for y, e in ((7.75, .60), (7.45, .72), (5.25, .66), (5.0, .55)):   # nests in the wall behind the slot
        house(k, -8.72, y, e, PI / 2, .07, .09, .09, (-.03, .03) if y > 7.5 else (.02,), hit='solid'); steps_up(k, (-8.56, y + .05, e - .16), (-8.62, y + .05, e + .01))
    steps_up(k, (-7.02, 8.44, .62), (-7.0, 8.53, .745)); steps_up(k, (-8.2, 7.86, .62), (-8.24, 8.04, .815)); steps_up(k, (-6.02, 6.62, .3), (-6.12, 6.62, .69))
    for x, y, s in ((-7.08, 8.55, .05), (-6.72, 8.68, .04), (-7.75, 7.9, .05), (-4.1, 6.62, .05), (-6.75, 5.86, .04)): pot(k, x, y, s)
    k.box((-7.1, 8.95, top(k, -7.1, 8.95) + .10), (.09, .003, .055), 'cloth', .2, .05, 0, (10., 2.4, 1.4)); k.rod((-7.2, 8.93, .6), (-7.2, 8.93, .79), .004, 'stick'); k.rod((-7.0, 8.97, .6), (-7.0, 8.97, .79), .004, 'stick')
    # Lamps in the tunnels.
    for p in (PUEBLO[26], PUEBLO[33], PUEBLO[40], SLOT[57], SLOT[63]): lantern(k, *p[:2], p[2] + .175, 1.)
    # Timbers of the tunnel through the saddle.
    for i in (56, 61, 66):
        p, e = np.array(SLOT[i]), np.array(SLOT[i + 1]) - np.array(SLOT[i - 1]); o = np.array([-e[1], e[0]]) / math.hypot(e[0], e[1]); [k.rod((*(p[:2] + o * s * .15), p[2] - .02), (*(p[:2] + o * s * .14), p[2] + .19), .011, 'bark', None, 7, (1.1, .9, .7), .15, 'solid') for s in (-1, 1)]; k.rod((*(p[:2] - o * .18), p[2] + .2), (*(p[:2] + o * .18), p[2] + .2), .013, 'bark', None, 7, (1.1, .9, .7), .15, 'deck')
    # Pillars of soft rock.
    for i, (x, y, h, r, cap) in enumerate(((-6.42, 4.52, .44, .055, 1.6), (-6.22, 4.36, .33, .045, 1.5), (-6.62, 4.34, .50, .06, 1.45), (-6.02, 4.55, .24, .035, 1.7), (-6.86, 4.28, .30, .04, 1.5), (-5.92, 4.24, .30, .04, 1.8), (-6.05, 6.62, .30, .04, 1.6), (-5.98, 5.86, .26, .036, 1.7), (-4.72, 7.85, .26, .038, 1.6), (-3.75, 5.0, .34, .05, 1.5), (-3.68, 5.28, .46, .055, 1.5), (-4.35, 4.95, .24, .04, 1.7), (-4.78, 5.55, .34, .042, 1.6), (-3.78, 8.78, .30, .045, 1.5), (-4.3, 8.82, .24, .04, 1.5), (-6.72, 6.62, .26, .045, 1.8), (-8.05, 6.35, .30, .05, 1.6), (-8.3, 8.75, .26, .05, 1.5), (-7.0, 5.2, .3, .04, 1.7), (-8.72, 6.7, .3, .05, 1.5), (-3.72, 6.95, .4, .05, 1.5), (-6.0, 7.32, .28, .035, 1.7), (-3.62, 7.8, .3, .045, 1.5), (-4.95, 8.85, .32, .042, 1.7), (-8.45, 4.2, .28, .05, 1.6))): hoodoo(k, x, y, h, r, i * 7 + 3, cap, (rnd.uniform(-.12, .12), rnd.uniform(-.12, .12)))
    # Balanced boulders.
    for x, y, h, s in ((-6.98, 6.58, .10, .30), (-8.15, 4.35, .09, .3), (-3.86, 5.95, .08, .22), (-7.95, 8.6, .08, .26)): z = top(k, x, y); hoodoo(k, x, y, h, .045, int(x * -50), 1.1); k.rock('b', x, y, s, s * .55, None, (.1, .05), (1.25, .75, .45), z=z + h - .02)
    # What people and beasts left.
    skeleton(k, -5.02, 5.22, 2.0, .62); wagon(k, -5.85, 4.72, .5, 1.05); wagon(k, -4.45, 7.98, 2.6, .7, -.1)
    for x, y, h, l in ((-5.15, 6.75, .30, (.2, .1)), (-6.55, 4.75, .26, (.1, .2)), (-7.95, 5.0, .34, (.2, -.1)), (-7.55, 8.75, .28, (-.2, -.1)), (-4.5, 5.3, .22, (-.1, .1)), (-6.9, 6.05, .26, (.1, -.3)), (-3.62, 8.7, .24, (.1, -.1)), (-8.65, 5.9, .24, (.4, .1)), (-4.85, 8.95, .28, (-.1, .2))): deadtree(k, x, y, h, l)
    for x, y, h, a in ((-4.88, 5.02, .20, 2), (-4.75, 4.75, .13, 1), (-6.0, 5.2, .22, 3), (-5.98, 7.18, .16, 2), (-4.95, 7.15, .22, 2), (-4.65, 7.0, .1, 0), (-5.05, 8.2, .24, 3), (-4.8, 8.6, .15, 1), (-6.7, 4.7, .12, 0), (-7.1, 4.35, .2, 2), (-8.0, 5.65, .14, 1), (-7.05, 8.15, .16, 2), (-8.0, 6.28, .18, 2), (-6.4, 6.55, .15, 1), (-4.0, 6.1, .2, 2), (-4.55, 8.62, .14, 2), (-3.7, 4.6, .24, 3), (-6.05, 8.98, .22, 2), (-7.3, 4.25, .12, 1)): saguaro(k, x, y, h, a)
    for _ in range(44):
        x, y = rnd.uniform(-8.6, -3.6), rnd.uniform(4.1, 8.9)
        if min(k.off(x, y, p) - w for p, w in ways) > .04 and k.at('trunk', x, y) > .26 and k.at('steep', x, y) < .5: pear(k, x, y, rnd.uniform(.03, .06), 8) if rnd.random() < .5 else agave(k, x, y, rnd.uniform(.04, .08))
    # Fallen rock at the foot of every wall, chockstones over the slot, stones everywhere.
    T_ = (1.1, .74, .46)
    for i, x in ((20, .0), (33, 0), (44, 0)): p = SLOT[i]; q = SLOT[i + 2]; a = math.atan2(q[1] - p[1], q[0] - p[0]) + PI / 2; k.roof([(p[0] - math.cos(a) * .22, p[1] - math.sin(a) * .22, .46 + .02 * (i % 5)), (p[0] + math.cos(a) * .22, p[1] + math.sin(a) * .22, .50)], .09, .12, tuple(OCHRE), 0., .02)
    k.scatter(60, (-9, -3.5, 4, 9), ['a', 'b', 'loaf', 'r0', 'r1'], (.14, .34), (.04, .15), .6, T_, ways); k.scatter(120, (-9, -3.5, 4, 9), ['r0', 'r1', 'r2', 'r3'], (.06, .14), (.015, .06), .7, T_, ways); k.scatter(420, (-9, -3.5, 4, 9), SMALL, (.018, .06), (.004, .018), .9, (1.2, .75, .48), [(p, w - .1) for p, w in ways])
    for i in range(0, len(SLOT), 2):   # cobbles to crawl over in the slot
        p = SLOT[i]; [k.rock(MID[rnd.integers(4)], p[0] + rnd.uniform(-.11, .11), p[1] + rnd.uniform(-.11, .11), rnd.uniform(.06, .13), rnd.uniform(.01, .026), tone=T_) for _ in range(2)]
    for x, y, s, t in ((-8.02, 5.2, .26, .2), (-6.0, 4.98, .2, .05), (-5.75, 5.12, .16, .07), (-6.28, 5.14, .2, .1), (-6.5, 4.68, .2, .1)): k.rock('a', x, y, s, t, tone=T_)
    g = lambda kind, n, size, **o: k.strew(kind, n, (-9, -3.5, 4, 9), size, clear=ways, **o)
    g('dry_a', 120, (.04, .11), hue=(1.5, 1.2, .8)); g('dry_b', 120, (.03, .09), hue=(1.4, 1.15, .8)); g('weed', 60, (.02, .045), hue=(1.4, 1.2, .7)); k.strew('fern_b', 14, (-8.6, -7.4, 5.2, 7.4), (.04, .08), clear=ways); g('shrub', 14, (.07, .14), hue=(1.3, 1.2, .8))
SHOTS = {
    'whole': ((-4.9, 2.6, 1.5), (-6.2, 6.6, .3), 62), 'arch': ((-5.15, 4.75, .22), (-5.6, 6.6, .5), 64), 'storeys': ((-5.35, 6.75, .22), (-5.6, 8.2, .42), 70), 'slot': ((-6.3, 7.03, .24), (-7.4, 7.25, .25), 66), 'slot2': ((-8.33, 6.65, .25), (-8.2, 5.6, .3), 70),
    'dwelling': ((-5.7, 8.25, .62), (-6.6, 8.3, .42), 60), 'pueblo': ((-6.22, 8.72, .46), (-6.5, 8.0, .42), 66), 'rim': ((-7.36, 8.75, .82), (-7.4, 6.4, .6), 66), 'tunnel': ((-7.35, 5.52, .24), (-6.5, 5.62, .22), 70), 'dry fall': ((-5.6, 4.85, .3), (-7.0, 4.8, .35), 60), 'over the arch': ((-7.1, 6.3, .9), (-4.6, 6.3, .55), 60), 'east': ((-5.6, 7.3, .7), (-4.2, 6.2, .4), 60), 'back': ((-3.8, 9.0, 1.3), (-6.6, 6.2, .3), 62)}
