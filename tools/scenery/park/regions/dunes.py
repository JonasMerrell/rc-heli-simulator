"""The sand oval: a banked race track round a rock you can climb, an old airliner in the dunes that you can
drive through, an oasis with palms and tents, a rally camp."""
import frame as C
from frame import *
from regions.temple import both, grid, turn, rockmesh, lathe, tube, drape, top, sit, lantern, brazier, column, fallen, head, n_
from regions.canyon import mesa, strata, shelves, hoodoo, pot, deadtree, agave, pear, saguaro, wheel, skeleton
NAME, BOUNDS = 'dunes', (-9., -3.5, 0., 4.)
SANDY = np.array([1., .76, .46])
OV = (-5.95, 1.5, 1.3, .80, .26)  # race track: middle, half sizes of its middle line, half width

# ---- Lines -----------------------------------------------------------------------------------------------
oval = lambda t, off=0.: (OV[0] + (OV[2] + off) * math.cos(t), OV[1] + (OV[3] + off) * math.sin(t))
LANE = [(*oval(i / 40 * 2 * PI), .02) for i in range(41)]
DESCENT = curve([(-7.6, 4.0, .50), (-7.66, 3.6, .46), (-8.0, 3.2, .38), (-8.32, 2.75, .27), (-8.3, 2.25, .15), (-7.95, 1.95, .07), (-7.6, 1.75, .03), (-7.25, 1.5, .02)], 6)
CLIMB = [(-4.65, 1.5, .02), (-5.05, 1.42, .03), (-5.72, 1.32, .32), (-5.95, 1.42, .345), (-6.02, 1.7, .345), (-6.02, 1.97, .33)]; HOP = [(-6.02, 1.97, .33), (-6.02, 2.2, .345), (-6.02, 2.42, .335), (-6.02, 2.66, .30)]; OFF = [(-6.02, 2.66, .30), (-6.1, 2.82, .27), (-6.4, 2.9, .18), (-6.9, 2.86, .06), (-7.3, 2.6, .05)]
WESTUP = [(-7.25, 1.5, .02), (-6.88, 1.52, .04), (-6.22, 1.5, .33), (-5.95, 1.42, .345)]
PLANE = [(-4.55, 3.42, .06), (-5.2, 3.40, .06), (-5.62, 3.42, .065), (-6.95, 3.24, .075), (-7.3, 3.1, .10), (-7.62, 2.75, .12), (-7.75, 2.35, .08), (-7.85, 1.95, .06)]
FRONT = curve([(-3.5, .9, .02), (-3.95, .66, .02), (-4.4, .34, .02), (-5.1, .19, .02), (-6.0, .17, .02), (-6.9, .19, .02), (-7.5, .36, .025), (-7.75, .75, .03), (-7.72, 1.2, .035), (-7.8, 1.65, .045), (-7.95, 1.95, .07)], 6)
FORD = curve([(-7.72, .55, .03), (-7.98, .62, .02), (-8.25, .82, -.03), (-8.38, 1.12, -.03), (-8.33, 1.5, .03), (-8.12, 1.82, .07), (-7.85, 1.9, .06)], 6)
TRAILS = {'oval': dict(p=LANE, w=.2), 'descent': dict(p=DESCENT, w=.13), 'jump': dict(p=CLIMB + HOP[1:] + OFF[1:], w=.11), 'west climb': dict(p=WESTUP, w=.12), 'plane': dict(p=PLANE, w=.12), 'front road': dict(p=FRONT, w=.12), 'ford': dict(p=FORD, w=.12)}

def track(X, Y): return (np.hypot((X - OV[0]) / OV[2], (Y - OV[1]) / OV[3]) - 1) * 1 / np.maximum(np.hypot((X - OV[0]) / OV[2] ** 2, (Y - OV[1]) / OV[3] ** 2) / np.maximum(np.hypot((X - OV[0]) / OV[2], (Y - OV[1]) / OV[3]), 1e-3), .3)
def dunes(X, Y):
    """Wind-shaped dunes, 0..1: long gentle backs to the south west, steep slip faces to the north east, crests that wander and fork."""
    out = np.zeros_like(X)
    for a, L, k, seed in ((.50, .95, 1., 3), (.78, .58, .5, 9)):
        q = (X * math.cos(a) + Y * math.sin(a) + .34 * noise(X * .8, Y * .8, seed) + .10 * noise(X * 2.3, Y * 2.3, seed + 1)) / L; f = q - np.floor(q); up = np.where(f < .76, np.sin(f / .76 * PI / 2) ** 1.5, np.clip(1 - (f - .76) / .22, 0, 1) ** .9); out = np.maximum(out, up * k * (.62 + .5 * noise(X * 1.1 + 5, Y * 1.1, seed + 2)))
    return np.clip(out, 0, 1.1)

def land(w):
    X, Y, n1, n2 = w.X, w.Y, w.n1, w.n2; w.h = .035 + .02 * n1 + .004 * n2; w.sand[:] = 1.; w.tint = SANDY * (1 + .2 * n1 + .15 * n2)[..., None]
    ways = np.min([w.near(p)[0] for p in (DESCENT, PLANE, FRONT, FORD, OFF)] + [track(X, Y) - OV[4]] , 0); amp = np.maximum(.50 * smooth(-7.7, -8.9, X) * smooth(1.35, 2.2, Y), .32 * smooth(2.75, 3.5, Y) * smooth(-4.4, -5.0, X)) + .12 * smooth(-8.2, -8.9, X) + .10 + .16 * smooth(-4.0, -3.55, X) * smooth(2.4, 3.2, Y)
    free = smooth(.02, .42, ways) * smooth(-.1, .5, np.hypot(X + 8.38, Y - 1.02) - .35); w.h += amp * dunes(X, Y) * free; ripple = .0115 * np.sin((X * .8 + Y * .5 + .16 * noise(X * 1.6, Y * 1.6, 33) + .04 * noise(X * 5, Y * 5, 35)) * 2 * PI / .118) * smooth(-.35, .1, noise(X * .9, Y * .9, 34) + .25); w.h += ripple * smooth(0, .15, ways + .05); trough = smooth(.2, -1., ripple / .0115) * smooth(0, .15, ways)
    q = mesa(w, [(-7.75, 3.95, .5), (-8.4, 4.1, .5)], .50, .16, 19); rock = smooth(-.05, .02, q)
    # The track: banked at both ends, its rock in the middle.
    e = track(X, Y); lane = smooth(OV[4] + .1, OV[4], np.abs(e)); bend = smooth(.35, .95, np.abs(X - OV[0]) / OV[2]); bank = .012 + .07 * bend * smooth(-.05, OV[4], e) + .004 * n1; w.h = mix(w.h, bank + ripple * .25, lane)
    q = mesa(w, [(-6.45, 1.55, .36), (-5.5, 1.42, .34)], .34, .13, 41, .085); rock = np.maximum(rock, smooth(-.05, .02, q)); q = mesa(w, [(-5.55, 1.68, .13)], .52, .08, 42, .07); q = mesa(w, [(-6.5, 1.25, .12), (-6.38, 1.22, .1)], .43, .07, 43, .07)
    b = mesa(w, [(-6.0, 2.78, .15), (-6.2, 2.84, .14)], .29, .09, 44, .09); rock = np.maximum(rock, smooth(-.05, .02, b))
    w.pool(-8.38, 1.02, .37, .47, .012, .058, .2, .5)
    w.plate(-8.52, 1.98, .22, .16, .07, .12); w.plate(-8.72, .2, .17, .13, .05, .12); w.plate(-3.84, .28, .24, .2, .02, .12)
    for p in (DESCENT, CLIMB, OFF, WESTUP, PLANE, FRONT[:-2]): w.carve(p, .13, .09, .006)
    w.carve(FORD[:8], .12, .12); w.carve(FORD[-14:], .12, .12)
    w.tint = mix(w.tint, strata(w.h * 1.3, X, Y) * (1 + .15 * n2)[..., None], rock[..., None]); w.sand *= 1 - .8 * rock * smooth(-.3, .3, n1 + n2 + .3); wet = smooth(.55, .3, np.hypot((X + 8.38) / 1., (Y - 1.02) / 1.1)); w.moss = .85 * wet * smooth(-.4, .2, n1 + n2); w.grav = np.maximum(w.grav, smooth(.35, .6, n1 + .5 * n2) * .6 * (1 - lane)); w.mud = np.maximum(.5 * wet, .30 * trough * (1 - rock))

# ---- Shapes ------------------------------------------------------------------------------------------------
def tyre(k, x, y, z, r, tint=(1, 1, 1), R=None, hit='solid', w=.42):
    """A tyre lying flat (or turned by R), its middle at z."""
    a = np.linspace(0, 2 * PI, 9); lathe(k, (x, y, z), [(r * (.74 + .26 * math.cos(b)), r * w * .5 * np.sign(math.sin(b)) * abs(math.sin(b)) ** .6) for b in -a], 'white', 15, np.array(tint), R, hit)
RUBBER = (.045, .045, .048)
def palm(k, x, y, h, lean, seed=0, n=11, size=.24):
    """A date palm: ringed trunk, feather leaves of many leaflets, dead leaves hanging under them."""
    z = top(k, x, y) - .02; P = [np.array([x + lean[0] * h * t * t, y + lean[1] * h * t * t, z + h * t]) for t in np.linspace(0, 1, 27)]; r = [.0175 * (1.35 - .5 * t + .5 * max(0, .12 - t) * 6 + .12 * (i % 2)) * (h / .7) ** .5 for i, t in enumerate(np.linspace(0, 1, 27))]; tube(k, P, r, 'bark', (1.5, 1.2, .9), 1., 9, .08, 'solid', .1); c = P[-1]
    for j in range(n + 5):
        dead = j >= n; a = j * 2.4 + k.rnd.uniform(-.2, .2); e = (-1.0 if dead else 1.05 - 1.15 * j / n) + k.rnd.uniform(-.1, .1); L = size * (.75 if dead else 1.2) * k.rnd.uniform(.85, 1.15); u = np.array([math.cos(a), math.sin(a), 0]); o = np.array([-u[1], u[0], 0]); V, T, Cc = [], [], []; g = np.array([1.5, 1.05, .5]) if dead else np.array([1.2, 1.0, .75]) * k.rnd.uniform(.75, 1.25)
        rib = lambda t: c + u * L * (math.cos(e) * t + .1 * t * t) + np.array([0, 0, L * (math.sin(e) * t - (.25 if dead else .62) * t * t)]); m = 17
        for i in range(m):
            t = .1 + .9 * i / (m - 1); p, d = rib(t), rib(t + .02) - rib(t); d /= np.linalg.norm(d); q = L * .36 * math.sin(PI * min(1, .14 + .86 * t)) ** .7 * (1 - .5 * t)
            for s in (-1, 1): tip = p + (o * s * .82 + d * .62) * q + np.array([0, 0, -.22 * q + .1 * q * s * k.rnd.uniform(-1, 1)]); b = len(V); w_ = d * L * .021; V += [p - w_, p + w_, (p + tip) / 2 + w_ * .9 + [0, 0, .05 * q], tip]; T += [[b, b + 1, b + 2], [b, b + 2, b + 3]]; Cc += [g * .8, g * .8, g, g * 1.15]
        both(k, 'green', V, T, None, np.array(Cc)); tube(k, [rib(t) for t in np.linspace(0, 1, 6)], .004, 'green', g * 1.3, .3, 4)
    for i in range(3): a = i * 2.1; [k.bulb(c + [.03 * math.cos(a) + k.rnd.uniform(-.01, .01), .03 * math.sin(a) + k.rnd.uniform(-.01, .01), -.02 - .008 * q], .005, 'rust') for q in range(5)]
def cloth(k, corner, nu, nv, sagging, mat='white', stripes=((.75, .62, .45), (.35, .07, .05)), m=8, hit=None):
    """Cloth between four corners that hangs through, striped along its first side."""
    p = [np.array(q, float) for q in corner]; V, Cc = [], []
    for j in range(nv + 1):
        for i in range(nu + 1): a, b = i / nu, j / nv; V.append(mix(mix(p[0], p[1], a), mix(p[3], p[2], a), b) - [0, 0, sagging * math.sin(PI * a) * math.sin(PI * b) + .003 * math.sin(a * 21 + b * 9)]); Cc.append(np.array(stripes[int(a * m) % len(stripes)]) * (.85 + .25 * noise(a * 9, b * 9, 3)))
    T = grid(nu + 1, nv + 1); both(k, mat, V, T, None, np.array(Cc), hit)
def bedouin(k, x, y, yaw, w=.24, d=.17, h=.15, stripes=((.10, .07, .055), (.62, .48, .32), (.10, .07, .055), (.42, .10, .06)), lit=True):
    """A low black goat-hair tent, open to the front (-y turned by yaw), with rugs, cushions and a lamp."""
    c, s = math.cos(yaw), math.sin(yaw); g = lambda a, b: k.ground(x + c * a - s * b, y + s * a + c * b); P = lambda a, b, e: (x + c * a - s * b, y + s * a + c * b, k.ground(x, y) + e)
    top_ = [(-w, h * .62), (-w * .5, h), (0, h * .8), (w * .5, h), (w, h * .62)]
    for (a, za), (b, zb) in zip(top_, top_[1:]): cloth(k, [P(a, -d, za * .9), P(b, -d, zb * .9), P(b, 0, zb * 1.06), P(a, 0, za * 1.06)], 8, 5, .008, stripes=stripes, m=8); cloth(k, [P(a, 0, za * 1.06), P(b, 0, zb * 1.06), P(b, d, max(.02, zb * .45)), P(a, d, max(.02, za * .45))], 8, 5, .008, stripes=stripes, m=8); cloth(k, [P(a, d, za * .45), P(b, d, zb * .45), P(b, d + .02, -.01), P(a, d + .02, -.01)], 6, 2, 0, stripes=stripes[::-1], m=6)
    for sg in (-1, 1): cloth(k, [P(sg * w, -d, h * .56), P(sg * w, d, h * .28), P(sg * (w + .02), d, -.01), P(sg * (w + .02), -d, -.01)], 8, 3, 0, stripes=stripes, m=9)
    for a, z in ((-w * .5, h), (w * .5, h)):
        for b, f in ((-d, .9), (0, 1.06)): k.rod(P(a, b, -.01), P(a, b, z * f + .008), .004, 'stick', None, 6, (.9, .7, .5), .1)
        k.rod(P(a, -d, z * .9), P(a * 1.2, -d - .12, .0), .0014, 'rope', None, 4); k.rod(P(a * 1.2, -d - .12, -.01), P(a * 1.22, -d - .125, .018), .003, 'stick', None, 5)
    for sg in (-1, 1): k.rod(P(sg * w, -d, h * .55), P(sg * w * 1.3, -d - .1, 0), .0014, 'rope', None, 4)
    for a, col in ((-w * .45, (.6, .1, .06)), (w * .4, (.12, .16, .34))): k.box(P(a, -.01, .004), (w * .38, d * .7, .004), 'white', yaw, tint=col); k.box(P(a, -.01, .0055), (w * .3, d * .55, .004), 'white', yaw, tint=(.62, .45, .25)); k.box(P(a, -.01, .0065), (w * .24, d * .45, .004), 'white', yaw, tint=np.array(col) * .8)
    for i in range(5): k.box(P(-w * .75 + i * w * .37, d * .72, .02), (.026, .014, .014), 'white', yaw + k.rnd.uniform(-.2, .2), .3, 0, [(.7, .12, .08), (.85, .55, .12), (.1, .25, .4), (.7, .3, .1), (.5, .08, .2)][i])
    k.box(P(0, 0, h * .3), (w, d, h * .3), 'none', yaw, hit='solid')
    if lit: lantern(k, *P(0, -d * .3, h * .62), 1.2)
def airliner(k, a, b, zc, r, gone=()):
    """The middle of a fuselage between a and b (x, y), axis at height zc: a tube with windows that a truck drives through."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); u = (b - a) / L; o = np.array([-u[1], u[0]]); ns, na = int(L / .025), 32; A = np.linspace(-.62, PI + .62, na + 1); S = np.linspace(0, L, ns + 1); rnd = k.rnd
    P = lambda s, t, q: np.stack([a[0] + u[0] * s + o[0] * np.cos(t) * q, a[1] + u[1] * s + o[1] * np.cos(t) * q, zc(s) + np.sin(t) * q], -1); s, t = np.meshgrid(S, A, indexing='ij'); torn = .05 * noise(t * 2.3, t * 0, 5) + .03 * noise(t * 7, t * 0, 6); s2 = np.where(s < .001, s - .03 + torn, np.where(s > L - .001, s + torn * 1.3, s)); dent = 1 + .018 * noise(s * 6, t * 2, 8)
    face = grid(na + 1, ns + 1); mid = lambda T, V: V[T].mean(1); cell = lambda F: np.tile(F.ravel()[face].reshape(2, -1, 3)[:, :, :].mean(2).mean(0), 2); ang = cell(t); sm = cell(s); win = (np.abs(np.abs(ang - PI / 2) - 1.12) < .10) & ((sm % .085) < .044); hole = (noise(sm * 7, ang * 3.2, 12) > .72) & (np.sin(ang) > .35)
    for q, flip in ((r, False), (r - .006, True)):
        V = P(s2.ravel(), t.ravel(), q * dent.ravel()); T = face[~(win | hole)]; paint_ = np.full((len(V), 3), .82); tt = np.abs(t.ravel() - PI / 2); paint_[(tt > .86) & (tt < 1.4)] = (.50, .07, .045); paint_[tt >= 1.4] = (.42, .43, .44); rust = smooth(.05, .5, fbm(V[:, 0] * 6, V[:, 2] * 6 + V[:, 1] * 5, 4)); paint_ = mix(paint_, np.array([.33, .17, .09]), .75 * rust[:, None]); paint_ *= (1 - .25 * ((np.arange(len(V)) // (na + 1)) % 6 == 0))[:, None]; paint_ = paint_ * [1.05, 1., .9] if not flip else np.full((len(V), 3), .30) * [1., .9, .7]
        k.put('white', V, T[:, ::-1] if not flip else T, np.stack([s.ravel(), t.ravel() * r], -1) * 3, paint_)
    for i in range(0, ns + 1, 6):   # ribs inside
        for j in range(0, na, 2): p, q = P(S[i], np.array([A[j], A[j + 2]]), r - .010); k.rod(p, q, .0042, 'steel', None, 4, (.6, .55, .45))
    for j in (6, 12, 16, 20, 26): k.pipe([tuple(P(x_, np.array([A[j]]), r - .009)[0]) for x_ in np.linspace(0, L, 5)], .003, 'steel', 4, (.55, .5, .4))
    A2 = np.linspace(-.55, PI + .55, 15); n = 15; V = np.concatenate([np.concatenate([P(np.full(n, x_), A2, r), P(np.full(n, x_), A2, r - .02)]) for x_ in np.linspace(0, L, 6)]); T = []   # what tyres feel: a closed thick shell
    for i in range(5):
        p, q = i * 2 * n, (i + 1) * 2 * n
        for j in range(n - 1): T += [[p + j, q + j + 1, q + j], [p + j, p + j + 1, q + j + 1], [p + n + j, q + n + j, q + n + j + 1], [p + n + j, q + n + j + 1, p + n + j + 1]]
        T += [[p, q, q + n], [p, q + n, p + n], [p + n - 1, q + 2 * n - 1, q + n - 1], [p + n - 1, p + 2 * n - 1, q + 2 * n - 1]]
    for p, f in ((0, 1), (5 * 2 * n, -1)): T += [x[::f] for j in range(n - 1) for x in ([p + j, p + n + j, p + n + j + 1], [p + j, p + n + j + 1, p + j + 1])]
    V = np.array(V); T = np.array(T); vol = np.einsum('ij,ij->i', V[T[:, 0]], np.cross(V[T[:, 1]], V[T[:, 2]])).sum(); k.deck.add(V, T if vol > 0 else T[:, ::-1], np.zeros((len(V), 2)), (1, 1, 1))
def slab(k, pts, thick, tint, mat='white', hit='solid', rows=1):
    """A wing or a fin: a flat outline (points in order) with thickness downwards along z or, for upright ones, sideways."""
    P = np.array(pts, float); n = np.cross(P[1] - P[0], P[2] - P[0]); n /= np.linalg.norm(n); c = P.mean(0); V = np.concatenate([P + n * thick / 2, P - n * thick / 2, [c + n * thick], [c - n * thick]]); N = len(P); T = [[2 * N, i, (i + 1) % N] for i in range(N)] + [[2 * N + 1, N + (i + 1) % N, N + i] for i in range(N)] + [t for i in range(N) for j in ((i + 1) % N,) for t in ([i, N + i, N + j], [i, N + j, j])]; k.put(mat, V, T, V[:, :2] * 3, np.array(tint), hit)
def engine(k, x, y, yaw, s):
    R = turn(yaw) @ np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]]); z = k.ground(x, y) + .035 * s; lathe(k, (x, y, z), [(0, -.09 * s), (.03 * s, -.088 * s), (.052 * s, -.03 * s), (.056 * s, .05 * s), (.05 * s, .065 * s), (.044 * s, .06 * s), (.04 * s, .02 * s), (0, .02 * s)], 'white', 14, (.42, .40, .36), R, 'solid'); lathe(k, (x, y, z), [(.018 * s, .02 * s), (.016 * s, .07 * s), (0, .095 * s)], 'white', 10, (.5, .1, .06), R)
    for i in range(9): a = i / 9 * 2 * PI; p = np.array([x, y, z]) + R @ np.array([math.cos(a) * .018, math.sin(a) * .018, .035]) * s; k.rod(p, p + R @ np.array([math.cos(a) * .022, math.sin(a) * .022, 0]) * s, .006 * s, 'steel', None, 5, (.5, .5, .5))
    for i in range(3): a = i / 3 * 2 * PI + .5; p = np.array([x, y, z]) + R @ np.array([0, 0, .075]) * s; q = R @ np.array([math.cos(a), math.sin(a), 0]); k.box(p + q * .062 * s, (.05 * s, .010 * s, .003 * s), 'steel', yaw + PI / 2, 0, 0, (.5, .5, .5)) if abs(q[2]) < .3 else k.rod(p, p + q * .11 * s + R @ np.array([0, 0, -.03 if i else .02]) * s, .008 * s, 'steel', .005 * s, 5, (.5, .48, .45))
def bus(k, x, y, yaw, roll, pitch, s=1., col=(.12, .34, .36)):
    """An old round-backed bus that the sand is swallowing."""
    R = turn(yaw, pitch, roll); z = k.ground(x, y); W, H, L = .085 * s, .095 * s, .24 * s; n = 24; a = np.linspace(0, 2 * PI, n + 1); X = np.r_[-1, -.985, np.linspace(-.95, .95, 30), .985, 1]; V, Cc, sg = [], [], lambda v, p: np.sign(v) * np.abs(v) ** p
    for q in X: f = (1 - max(0, abs(q) - .86) ** 2 * 14) * (0 if abs(q) == 1 else 1); V += [[q * L, W * sg(math.cos(b), .42) * f, H * (1 + sg(math.sin(b), .5) * f)] for b in a]; Cc += [np.array(col) if math.sin(b) < .12 else np.array([.75, .70, .58]) for b in a]
    V = np.array(V); T = grid(n + 1, len(X)); m = np.tile(V[T].mean(1).reshape(2, -1, 3).mean(0), (2, 1)); win = (m[:, 2] > H * 1.12) & (m[:, 2] < H * 1.72) & (((m[:, 0] / L * 4.6 + .1) % 1) > .2) & (np.abs(m[:, 0]) < L * .93); Cc = np.array(Cc); w_ = V @ R.T + [x, y, z - .03]; rust = smooth(.0, .5, fbm(w_[:, 0] * 9, w_[:, 2] * 9 + w_[:, 1] * 7, 6))[:, None]; Cc = mix(Cc, np.array([.32, .15, .08]), .8 * rust)
    k.put('white', w_, T[~win][:, ::-1], np.zeros((len(V), 2)), Cc); k.put('white', w_ - (V - [0, 0, H]) @ R.T * .02, T[~win], np.zeros((len(V), 2)), (.16, .13, .1)); k.box(np.array([x, y, z - .03]) + R @ np.array([0, 0, H]), (L * .94, W * .95, H * .9), 'none', yaw, roll, -pitch, hit='solid'); P = lambda *q: np.array([x, y, z - .03]) + R @ np.array(q)
    for sx in (-.62, .62):
        for sy in (-1, 1): tyre(k, *P(sx * L, sy * W * .98, .02 * s), .036 * s, RUBBER, R @ np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]]), None)
    for sy in (-.55, .55): k.bulb(P(L * .99, sy * W, H * .75), .010 * s, 'white')
    for i in range(5): k.box(P((i - 2) * L * .3, 0, H * 2.06), (L * .12, W * .6, .010 * s), 'plank', yaw, roll, -pitch, (.8, .6, .45)) if i % 2 == 0 else k.box(P((i - 2) * L * .3, .01, H * 2.1), (L * .09, W * .4, .02 * s), 'cloth', yaw + .3, roll, -pitch, (8, 5, 2.5))
def flag(k, x, y, h, col, w=.09, z=None, wave=0., tall=.055):
    z = top(k, x, y) if z is None else z; k.rod((x, y, z - .02), (x, y, z + h), .003, 'steel', None, 5); a = -.5 + wave; n = 9; V = [(x + math.cos(a) * w * i / n + .008 * math.sin(i * 1.1 + wave * 9) * -math.sin(a), y + math.sin(a) * w * i / n + .008 * math.sin(i * 1.1 + wave * 9) * math.cos(a), z + h - tall * j - .012 * (i / n) ** 2) for i in range(n + 1) for j in (0, .5, 1)]; T = grid(3, n + 1); C_ = [np.array(col[(i * 2 // (n + 1)) % len(col)]) * (.9 + .1 * (j == 1)) for i in range(n + 1) for j in range(3)]; both(k, 'white', V, T, None, np.array(C_))
RED_, WHITE_, GOLD, TEAL = (.62, .06, .04), (1., .97, .9), (.95, .5, .06), (.05, .32, .36)

def build(k):
    rnd = k.rnd; few = lambda p: p[::3] + p[-1:]; ways = [(few(DESCENT), .15), (CLIMB, .14), (OFF, .14), (WESTUP, .14), (PLANE, .15), (few(FRONT), .14), (few(FORD), .14), (LANE[::2] + LANE[:1], OV[4] + .03)]
    # The race track: an outer wall of boards on stakes, an inner one of tyres, gaps where the roads come in.
    gaps = [(-4.65, 1.5, .2), (-7.42, 1.62, .22), (-6.02, 2.55, .16)]; N = 92; pts = []
    for i in range(N + 1): t = i / N * 2 * PI; pts.append((*oval(t, OV[4] + .045), i))
    for i in range(N):
        p, q = np.array(pts[i][:2]), np.array(pts[i + 1][:2]); m = (p + q) / 2
        if any(math.hypot(m[0] - a, m[1] - b) < c for a, b, c in gaps if (a, b) != (-4.65, 1.5)) or (m[0] > -4.6 and 1.28 < m[1] < 1.72): continue
        if k.at('steep', *m) > .6: continue
        z = k.ground(*m); yaw = math.atan2(*(q - p)[::-1]); L = np.linalg.norm(q - p) / 2; bend = abs(m[0] - OV[0]) > .75; h = .05 if bend else .034
        k.box((*m, z + h - .012), (L + .003, .004, h), 'white', yaw + rnd.uniform(-.02, .02), rnd.uniform(-.05, .05), 0, np.array((RED_ if (i // 2) % 2 else WHITE_) if bend else (.09, .09, .10)) * rnd.uniform(.75, 1.05), hit='solid')
        if i % 2 == 0: o = (m - [OV[0], OV[1]]); o /= np.linalg.norm(o); k.rod((*(m + o * .010), z - .02), (*(m + o * .012), z + h * 2 + rnd.uniform(-.004, .006)), .005, 'stick', None, 5, (.8, .65, .5), .1)
    M = 58
    for i in range(M):
        t = i / M * 2 * PI; x, y = oval(t, -OV[4] - .05)
        if (x > -5.4 and 1.2 < y < 1.72) or (x < -6.5 and 1.34 < y < 1.72) or (abs(x + 6.02) < .16 and y > 1.5): continue
        if k.at('steep', x, y) > .4: continue
        for j in range(2 if rnd.random() < .35 else 1): tyre(k, x + rnd.uniform(-.006, .006), y + rnd.uniform(-.006, .006), k.ground(x, y) + .008 + j * .020, .030, (WHITE_ if i % 6 == 0 else RED_ if i % 6 == 3 else RUBBER) if j == 0 else RUBBER)
    # Start and finish: a gantry with lamps over the south straight, flags, a chequered line.
    gx, y0, y1 = -5.35, .30, 1.06
    for y in (y0 + .02, y1 - .02):
        z = k.ground(gx, y); [k.rod((gx + a, y + b, z - .02), (gx + a, y + b, z + .30), .0035, 'steel', None, 5, (1, 1, 1), hit='solid' if a > 0 and b > 0 else None) for a in (-.014, .014) for b in (-.014, .014)]; [k.rod((gx - .014 * (-1) ** i, y - .014, z + .04 * i), (gx + .014 * (-1) ** i, y - .014, z + .04 * (i + 1)), .002, 'steel', None, 4) for i in range(7)]
        for j in range(3): tyre(k, gx - .05, y, z + .008 + j * .02, .028, RUBBER)
    k.box((gx, (y0 + y1) / 2, .345), (.012, (y1 - y0) / 2 + .03, .034), 'white', tint=RED_, hit='deck'); k.box((gx, (y0 + y1) / 2, .305), (.014, (y1 - y0) / 2, .004), 'steel'); k.box((gx, (y0 + y1) / 2, .385), (.014, (y1 - y0) / 2, .004), 'steel'); nq = 26
    for i in range(nq):
        for j in range(2): [k.box((gx + s * .0125, y0 + .02 + (y1 - y0 - .04) * (i + .5) / nq, .325 + .012 * j), (.001, (y1 - y0) / nq / 2, .006), 'white', tint=WHITE_ if (i + j) % 2 else (.03, .03, .03)) for s in (-1, 1)]
    for i in range(5): k.bulb((gx + .02, .5 + i * .09, .36), .010, 'fairy_r' if i < 3 else 'bulb')
    for i in range(8):
        for j in range(3): x, y = gx + (j - 1) * .035, .455 + (i + .5) * .062; k.box((x, y, k.ground(x, y) + .001), (.017, .030, .0022), 'white', tint=WHITE_ if (i + j) % 2 else (.03, .03, .03))
    # The jump: a kicker of boards, a deck across the track, struts, bunting.
    k.bridge([(x, y, z + .004) for x, y, z in HOP], .125, 'plank', False, (1.1, .85, .6))
    for y, z in ((2.02, .325), (2.60, .30)):
        for s in (-1, 1): k.rod((-6.02 + s * .125, y, k.ground(-6.02 + s * .125, y) - .02), (-6.02 + s * .125, y, z + .10), .007, 'stick', None, 6, (.8, .65, .5), .1); k.rod((-6.02 + s * .125, y, .05), (-6.02 + s * .125, y + (.17 if y < 2.3 else -.17), .305), .005, 'stick', None, 6, (.8, .65, .5), .1)
    for s in (-1, 1):
        q = k.sag((-6.02 + s * .125, 2.02, .42), (-6.02 + s * .125, 2.60, .40), .035, 13); k.pipe(q, .0014, 'rope', 4)
        for i in range(1, 12): p = np.array(q[i]); V = [p + [0, -.017, 0], p + [0, .017, 0], p + [0, 0, -.036]]; both(k, 'white', V, [[0, 1, 2]], None, (RED_, WHITE_, GOLD, TEAL)[i % 4])
    # On the infield: a lookout with a flag, a dead tree, an arch of stone.
    for i, (x, y, h, r, cap) in enumerate(((-6.62, 1.32, .16, .032, 1.6), (-6.85, 1.78, .20, .034, 1.8), (-5.15, 1.72, .15, .03, 1.7))): hoodoo(k, x, y, h, r, i * 5 + 4, cap)
    shelves(k, (-7.1, -4.9, .7, 2.1), (.07, .11, .17, .21, .27, .32, .39, .46), [(CLIMB, .15), (WESTUP, .15)], 2); shelves(k, (-7.1, -4.9, .7, 2.1), (.305, .405, .495), [(CLIMB, .15), (WESTUP, .15)], 5, (.014, .05), thick=1.6); shelves(k, (-6.5, -5.6, 2.55, 3.1), (.08, .14, .20, .26), [(OFF, .15), (HOP, .15)], 1); shelves(k, (-9., -7., 3.2, 4.0), (.13, .20, .27, .35, .43), [(DESCENT, .16)], 3); deadtree(k, -5.36, 1.62, .24, (.15, .1)); flag(k, -5.62, 1.74, .30, (RED_, GOLD), .12, None, .4, .07); [saguaro(k, x, y, h, 2) for x, y, h in ((-5.30, 1.86, .15), (-6.72, 1.79, .13), (-6.62, 1.17, .12), (-5.42, 1.13, .10)) if k.at('steep', x, y) < .4]
    # A lookout of the marshals on the rock: a ring of stones, a parasol, crates, a bench.
    lx, ly = -6.36, 1.76; lz = k.ground(lx, ly)
    for i in range(15): a = i / 18 * 2 * PI + .3; x, y = lx + .14 * math.cos(a), ly + .11 * math.sin(a); [k.stone((x, y, k.ground(x, y) + .012 + .022 * j), (.024, .016, .012), a + PI / 2, (1.1, .86, .58)) for j in range(1 + i % 3)] if k.off(x, y, CLIMB) > .15 and k.off(x, y, WESTUP) > .15 else None
    k.rod((lx, ly, lz - .02), (lx + .012, ly, lz + .21), .004, 'stick', None, 6, (.9, .7, .5), .1)
    for i in range(10): a, b = i / 10 * 2 * PI, (i + 1) / 10 * 2 * PI; c = np.array([lx + .012, ly, lz + .215]); both(k, 'white', [c, c + [.12 * math.cos(a), .12 * math.sin(a), -.045], c + [.12 * math.cos(b), .12 * math.sin(b), -.045]], [[0, 1, 2]], None, RED_ if i % 2 else WHITE_)
    for x, y, s in ((lx + .06, ly + .05, .020), (lx + .065, ly + .02, .015), (lx - .07, ly + .03, .018)): k.box((x, y, k.ground(x, y) + s), (s, s, s), 'plank', .3 * s * 50, tint=(1.1, .85, .6), m=.12, hit='solid')
    # The airliner: fuselage to drive through, nose, tail, wings, an engine.
    a, b = (-5.66, 3.415), (-6.92, 3.245); airliner(k, a, b, lambda s: .135 + .006 * np.sin(s * 3), .182)
    for t in (.12, .4, .68, .93): p = mix(np.array(a), np.array(b), t); lantern(k, p[0], p[1], .285, .9)
    for t in np.linspace(.03, .97, 26): p = mix(np.array(a), np.array(b), t); k.box((p[0], p[1], k.ground(*p) + .002), (.020, .13, .0035), 'steel', math.atan2(b[1] - a[1], b[0] - a[0]) + rnd.uniform(-.03, .03), 0, 0, np.array([.8, .7, .55]) * rnd.uniform(.5, 1.), hit='solid') if rnd.random() < .8 else None
    for i, t in enumerate(np.linspace(.12, .85, 7)):   # seats that are left, along one side
        p = mix(np.array(a), np.array(b), t); u = (np.array(b) - a) / np.linalg.norm(np.array(b) - a); o = np.array([-u[1], u[0]]); q = p + o * -.142; z = k.ground(*p); yaw = math.atan2(u[1], u[0]); k.box((*q, z + .035), (.016, .018, .006), 'white', yaw, 0, 0, (.10, .18, .26)); k.box((*(q + u * .016), z + .058), (.005, .018, .024), 'white', yaw, 0, .15, (.12, .22, .3))
    nose = np.array([-7.28, 3.62]); R = turn(2.45, -.18, .3) @ np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]]); gz = k.ground(*nose); lathe(k, (*nose, gz + .06), [(.172, -.17), (.176, -.05), (.165, .05), (.13, .15), (.08, .215), (.03, .245), (0, .25)], 'white', 26, (.72, .70, .62), R, 'solid', .3, .03); lathe(k, (*nose, gz + .06), [(.165, -.165), (.1, -.10), (0, -.08)], 'black', 20, (1, 1, 1), R)
    for i in range(-2, 3): w_ = .36 * i; p = np.array([*nose, gz + .06]) + turn(2.45, -.18, .3) @ np.array([.085, .145 * math.sin(w_) * 1.06, .145 * math.cos(w_) * 1.06]); k.box(p, (.024, .018, .012), 'black', 2.45, w_ + .3, -.45)
    tail = np.array([-5.22, 3.66]); tz = k.ground(*tail); R = turn(.35, .12) @ np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]]); lathe(k, (*tail, tz + .05), [(.15, -.16), (.13, 0), (.09, .16), (.05, .28), (.02, .34), (0, .345)], 'white', 22, (.70, .68, .60), R, 'solid', .3, .05)
    F = lambda a_, b_, e: tuple(np.array([*tail, tz + .05]) + turn(.35, .12) @ np.array([a_, b_, e])); slab(k, [F(.02, 0, .09), F(.33, 0, .05), F(.40, 0, .42), F(.30, 0, .45), F(.20, 0, .40)], .014, (.55, .07, .045)); slab(k, [F(.215, .001, .20), F(.345, .001, .20), F(.36, .001, .27), F(.245, .001, .27)], .020, (.85, .8, .68), hit=None); slab(k, [F(.20, .03, .06), F(.33, .03, .05), F(.36, .32, .07), F(.28, .32, .08)], .012, (.68, .66, .58)); slab(k, [F(.20, -.03, .06), F(.33, -.03, .05), F(.35, -.18, -.03), F(.27, -.18, -.02)], .012, (.62, .6, .52))
    g = lambda x, y, e: (x, y, k.ground(x, y) + e)
    slab(k, [(-6.45, 3.50, .13), (-6.05, 3.55, .14), (-5.98, 3.93, .30), (-6.02, 4.16, .40), (-6.16, 4.17, .40), (-6.32, 3.9, .28)], .022, (.70, .68, .60)); slab(k, [g(-6.42, 3.12, .03), g(-6.72, 3.08, .03), g(-6.60, 2.94, .02), g(-6.42, 2.98, .02)], .014, (.62, .60, .53))
    engine(k, -5.72, 3.78, 1.9, 1.25); engine(k, -4.98, 3.05, .7, 1.); [k.box((x, y, k.ground(x, y) + .008), (s, s * .7, .002), 'white', rnd.uniform(0, 3), rnd.uniform(-.3, .3), rnd.uniform(-.3, .3), np.array([.7, .67, .58]) * rnd.uniform(.5, 1.)) for x, y, s in [(rnd.uniform(-7.3, -4.8), rnd.uniform(2.95, 3.9), rnd.uniform(.012, .04)) for _ in range(34)] if k.off(x, y, PLANE) > .16]
    # Oasis: palms round the pond, tents, a well, camels' trough, reeds.
    for i, (x, y, h, l, s) in enumerate(((-8.86, 1.18, .82, (.18, -.05), .27), (-8.80, .80, .62, (.25, -.1), .23), (-8.02, 1.32, .70, (-.12, .14), .25), (-8.48, .46, .92, (.05, .1), .28), (-8.12, .48, .55, (.2, -.1), .22), (-8.70, 1.52, .66, (.05, -.2), .25), (-7.95, .98, .40, (.15, .05), .20), (-8.90, .45, .5, (.1, .0), .2), (-4.02, 1.62, .66, (.1, .1), .25), (-3.72, 1.42, .50, (-.15, .0), .22), (-7.45, 3.36, .42, (.2, 0), .2))): palm(k, x, y, h, l, i, 12, s)
    bedouin(k, -8.52, 1.98, .25); bedouin(k, -8.72, .20, 2.6, .19, .13, .13, ((.75, .62, .42), (.55, .12, .07)))
    for x, y, s in ((-8.18, 1.84, .05), (-8.25, 1.90, .04), (-8.72, 1.72, .055), (-8.5, .34, .05), (-8.42, .3, .035)): pot(k, x, y, s)
    [k.rod((-8.42 + .03 * math.cos(a), 1.72 + .03 * math.sin(a), k.ground(-8.42, 1.72)), (-8.42 + .006 * math.cos(a), 1.72 + .006 * math.sin(a), k.ground(-8.42, 1.72) + .035), .004, 'bark', None, 5) for a in np.linspace(0, 5.2, 6)]; k.rod((-8.42, 1.72, k.ground(-8.42, 1.72) + .005), (-8.42, 1.72, k.ground(-8.42, 1.72) + .035), .010, 'fire', .001, 6); k.light((-8.42, 1.72, k.ground(-8.42, 1.72) + .08), (-8.42, 1.7, -.5), 1.6, (1, .5, .2), 3.)
    for _ in range(110):   # reeds
        t = rnd.uniform(0, 2 * PI); x, y = -8.38 + .40 * rnd.uniform(.86, 1.12) * math.cos(t), 1.02 + .50 * rnd.uniform(.86, 1.12) * math.sin(t)
        if k.off(x, y, FORD) < .14: continue
        z = k.ground(x, y); h = rnd.uniform(.05, .13); q = (x + rnd.uniform(-.02, .02), y + rnd.uniform(-.02, .02), z + h); k.rod((x, y, z - .01), q, .0018, 'green', .0008, 3, (1.4, 1.5, .8))
        if rnd.random() < .2: k.rod((q[0], q[1], q[2] - .004), (q[0], q[1], q[2] + .016), .0035, 'bark', None, 5, (.9, .6, .4))
    # Ruins the sand has nearly closed over: a row of columns, a fallen king, a gate.
    P0 = [(-8.72, 3.20), (-8.62, 2.98), (-8.80, 2.72), (-8.78, 3.46), (-8.55, 3.52)]
    for i, (x, y) in enumerate(P0): column(k, x, y, top(k, x, y) - .06, .042, (7, 4, 6, 9, 5)[i], (1.1, .86, .58), (.006, -.004, .003, 0, .008)[i], i in (0, 3))
    fallen(k, -8.42, 3.12, -1.1, .042, 4, (1.1, .86, .58)); head(k, (-8.66, 2.42, k.ground(-8.66, 2.42) + .11), .42, .15, 'calm', (.35, .38), (1.15, .88, .58), 60); k.stone((-8.7, 3.05, k.ground(-8.7, 3.05) + .30), (.06, .2, .02), 0, (1.1, .86, .58), 'deck')
    # Rally camp by the door side, and the bus.
    bus(k, -3.98, 3.42, 2.3, .22, .16, 1.15)
    for i, (x, y) in enumerate(((-4.02, .14), (-3.66, .14), (-3.66, .42), (-4.02, .42))): z = k.ground(x, y); k.rod((x, y, z - .02), (x, y, z + .19), .004, 'steel', None, 5, hit='solid')
    cloth(k, [(-4.06, .10, .215), (-3.62, .10, .215), (-3.62, .28, .265), (-4.06, .28, .265)], 14, 5, .008, stripes=(TEAL, WHITE_), m=7); cloth(k, [(-4.06, .28, .265), (-3.62, .28, .265), (-3.62, .46, .215), (-4.06, .46, .215)], 14, 5, .008, stripes=(TEAL, WHITE_), m=7); lantern(k, -3.84, .28, .20, 1.3)
    z = k.ground(-3.84, .22); k.box((-3.84, .2, z + .055), (.09, .035, .004), 'plank', .05, tint=(1.1, .9, .7)); [k.rod((-3.84 + a, .2 + b, z), (-3.84 + a, .2 + b, z + .054), .003, 'steel', None, 4) for a in (-.08, .08) for b in (-.028, .028)]; k.box((-3.88, .2, z + .068), (.022, .015, .009), 'red', .2); k.rod((-3.8, .2, z + .06), (-3.8, .2, z + .085), .007, 'white', None, 7, TEAL); k.box((-3.84, .2, z + .03), (.09, .035, .03), 'none', .05, hit='solid')
    for x, y, c in ((-3.60, .52, 'red'), (-3.555, .53, 'red'), (-4.08, .10, 'green'), (-8.0, 2.12, 'blue')): z = k.ground(x, y); k.box((x, y, z + .028), (.018, .010, .028), c, .2, hit='solid'); k.rod((x + .008, y, z + .056), (x + .011, y, z + .064), .004, c, None, 6)
    for x, y, n in ((-3.62, 1.02, 4), (-3.70, 1.07, 2), (-4.22, .56, 3), (-4.16, 1.08, 4), (-7.62, .92, 3), (-7.5, 2.36, 4), (-7.44, 2.30, 2), (-4.55, 2.62, 4)): [tyre(k, x + rnd.uniform(-.004, .004), y + rnd.uniform(-.004, .004), k.ground(x, y) + .010 + i * .024, .036, RUBBER if i % 2 else (WHITE_ if x > -5 else RED_)) for i in range(n)]
    for x, y in ((-3.56, .66), (-5.05, .06), (-6.5, .05), (-7.2, .10)): z = k.ground(x, y); k.rod((x, y, z), (x, y, z + .075), .023, 'rust' if x > -6 else 'blue', None, 12, hit='solid'); [k.rod((x, y, z + e), (x, y, z + e + .003), .0245, 'steel', None, 12, (.5, .4, .35)) for e in (.02, .05)]
    for i, (x, y, h, c) in enumerate(((-4.12, 1.30, .34, (RED_, WHITE_)), (-4.30, 1.98, .30, (GOLD, RED_)), (-7.55, 2.02, .34, (TEAL, GOLD)), (-7.62, 1.30, .30, (RED_, GOLD)), (-6.45, .06, .28, (TEAL, WHITE_)), (-5.6, .06, .28, (RED_, WHITE_)), (-4.75, .10, .28, (GOLD, TEAL)), (-8.05, 2.78, .26, (RED_,)), (-7.95, 3.45, .26, (RED_,)), (-3.62, .74, .36, (RED_, GOLD)), (-5.0, 2.72, .3, (WHITE_, RED_)))): flag(k, x, y, h, c, .10, None, i * .37 % 1, .06)
    for (x, y), (u, v) in (((-4.12, 1.30), (-4.30, 1.98)), ((-6.45, .06), (-5.6, .06)), ((-5.6, .06), (-4.75, .10))):
        q = k.sag((x, y, k.ground(x, y) + .26), (u, v, k.ground(u, v) + .26), .05, 17); k.pipe(q, .0012, 'rope', 4)
        for i in range(1, 16): p = np.array(q[i]); d = np.array([u - x, v - y, 0]); d /= np.linalg.norm(d); both(k, 'white', [p - d * .017, p + d * .017, p - [0, 0, .036]], [[0, 1, 2]], None, (RED_, WHITE_, GOLD, TEAL)[i % 4])
    # Skulls, a sled of planks, a half-buried chest, tracks boards at the soft places.
    skeleton(k, -7.86, 2.98, 2.2, .30, 9)
    for x, y, yaw in ((-7.66, 2.72, 1.9), (-4.62, 3.42, 0.), (-4.42, .33, .4)):
        for i in range(7): q = (i - 3) * .028; a, b = x + math.cos(yaw) * q, y + math.sin(yaw) * q; k.box((a, b, k.ground(a, b) + .003), (.0105, .085, .004), 'plank', yaw + rnd.uniform(-.05, .05), tint=np.array([1.2, .95, .7]) * rnd.uniform(.6, 1.1), m=.2, hit='solid')
    for x, y, s, yaw in ((-8.28, .28, .03, .4), (-8.20, .24, .022, 1.), (-4.16, .30, .028, .2), (-8.25, 2.12, .026, .7), (-5.55, 2.98, .03, .5)): z = k.ground(x, y); k.box((x, y, z + s * .7), (s * 1.3, s, s * .8), 'plank', yaw, .08, .05, (1.1, .85, .6), .12, 'solid'); [k.box((x + math.cos(yaw) * s * e, y + math.sin(yaw) * s * e, z + s * .72), (s * .1, s * 1.03, s * .84), 'rust', yaw, .08, .05) for e in (-.8, .8)]
    for x, y, yaw in ((-3.72, .60, .9), (-7.95, 1.80, 2.2), (-4.78, 3.12, 3.)):   # signposts
        z = k.ground(x, y); k.rod((x, y, z - .02), (x, y, z + .17), .005, 'stick', None, 6, (.8, .65, .5), .1, 'solid')
        for j in range(3): a = yaw + (j - 1) * .9; k.box((x + math.cos(a) * .035, y + math.sin(a) * .035, z + .155 - j * .027), (.042, .003, .0095), 'plank', a, 0, 0, np.array([1.2, .95, .7]) * (1 if j % 2 else .75), .15)
    # Stones and dry plants, sparse as in a desert, thick round the water.
    T_ = (1.2, .82, .5); k.scatter(26, (-9, -3.5, 2.6, 4), ['a', 'b', 'loaf', 'r0'], (.12, .32), (.03, .13), .8, T_, ways); k.scatter(20, (-6.9, -5.1, 1.0, 2.0), ['r0', 'r1', 'r2', 'r3'], (.05, .13), (.02, .05), .8, T_, ways); k.scatter(24, (-9, -7.6, 0, 2), ['a', 'b', 'r1', 'r2'], (.07, .2), (.02, .08), .8, T_, ways); k.scatter(20, (-9, -3.5, 0, 2.7), ['r0', 'r1', 'r2'], (.05, .12), (.015, .05), .8, T_, ways); k.scatter(420, (-9, -3.5, 0, 4), SMALL, (.014, .05), (.003, .014), .9, (1.1, .8, .55), [(p, w - .1) for p, w in ways])
    for x, y, s, t in ((-6.02, 2.96, .22, .14), (-5.74, 2.86, .18, .1), (-6.3, 2.68, .16, .08), (-3.62, 2.92, .26, .12)): k.rock('b', x, y, s, t, tone=T_)
    g = lambda kind, n, where, size, **o: k.strew(kind, n, where, size, clear=ways, **o); A = (-9, -3.5, 0, 4)
    g('dry_a', 130, A, (.03, .10), hue=(1.6, 1.25, .85)); g('dry_b', 120, A, (.03, .08), hue=(1.5, 1.2, .85)); O = (-8.98, -7.8, .3, 1.75); g('weed', 60, O, (.02, .05), on='moss', gap=.03); g('nettle', 30, O, (.04, .08), on='moss', hue=LEAF_); g('fern_b', 16, O, (.05, .09), on='moss', hue=LEAF_); g('shrub', 8, O, (.07, .13), on='moss'); g('peri', 24, O, (.03, .05), on='moss', gap=.03)
    for x, y, s in ((-7.62, 2.52, .07), (-4.42, 2.62, .06), (-3.7, 2.5, .08), (-5.3, 2.86, .05), (-8.1, 3.42, .06), (-4.3, 1.16, .05), (-7.6, .62, .06), (-6.95, .07, .04), (-5.4, 3.06, .06)): agave(k, x, y, s) if s > .055 else pear(k, x, y, s, 8)
LEAF_ = (.9, 1.35, .55)
SHOTS = {
    'whole': ((-5.4, -1.5, 1.45), (-6.3, 1.9, .1), 64), 'track': ((-5.12, .74, .15), (-6.6, 1.05, .14), 66), 'jump': ((-7.0, 2.30, .16), (-5.9, 2.2, .22), 62), 'plane': ((-5.05, 3.20, .20), (-6.2, 3.38, .15), 64), 'inside': ((-5.72, 3.41, .19), (-6.9, 3.24, .16), 72), 'wreck': ((-6.6, 2.35, .65), (-6.2, 3.6, .12), 66),
    'oasis': ((-7.35, .62, .42), (-8.5, 1.1, .15), 62), 'ford': ((-7.8, .62, .15), (-8.5, 1.2, .15), 64), 'tents': ((-7.95, 1.6, .22), (-8.6, 2.0, .10), 62), 'ruins': ((-8.02, 3.0, .50), (-8.72, 2.7, .3), 66), 'camp': ((-4.6, .75, .35), (-3.8, .35, .10), 60), 'bus': ((-4.55, 2.95, .3), (-3.95, 3.45, .08), 58), 'infield': ((-5.35, 1.35, .42), (-6.4, 2.0, .28), 66), 'link': ((-7.62, 3.9, .75), (-8.0, 1.6, .1), 66)}
