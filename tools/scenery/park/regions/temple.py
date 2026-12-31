"""The lost temple in the back left corner: a stepped pyramid with a shrine, an aqueduct that carries the
high road over the lily pond, a crypt under the terraces, a giant mask whose mouth is a tunnel."""
import frame as C
from frame import *
NAME, BOUNDS = 'temple', (-9., -3., 9., 14.)
LEAF, OLIVE, DRY = (.8, 1.45, .5), (1., 1.2, .6), (1.5, 1.2, .8)
MOSSY, PALE, WARM = (.62, .66, .46), (.95, .82, .6), (.9, .7, .45)   # tones of hewn stone

# ---- Lines -----------------------------------------------------------------------------------------------
PY = (-6.3, 13.2)  # middle of the pyramid's top
FLIGHTS = [((-6.3, 10.30, .22), (-6.3, 10.98, .45), 13), ((-6.3, 11.27, .45), (-6.3, 11.8, .70), 13), ((-6.3, 11.9, .70), (-6.3, 12.38, .95), 13), ((-6.3, 12.6, .95), (-6.3, 13.02, 1.15), 10)]
HIGH = [(-3., 12.5, .95), (-4.3, 12.5, .95), (-5.5, 12.49, .95), (-6.3, 12.49, .95), (-7.05, 12.48, .95)]
AQUA = curve([(-7.05, 12.48, .95), (-7.38, 12.3, .94), (-7.5, 11.9, .90), (-7.5, 11.2, .815), (-7.5, 10.5, .725), (-7.5, 9.95, .645), (-7.48, 9.7, .62)], 6)
CRYPT = curve([(-3.78, 10.75, .17), (-3.7, 11.3, .29), (-3.7, 11.9, .30), (-3.7, 12.55, .30), (-3.95, 13.0, .33), (-4.4, 13.15, .40), (-4.9, 13.2, .45), (-5.6, 13.25, .42), (-6.3, 13.3, .40), (-7.0, 13.25, .42), (-7.55, 13.1, .45)], 6)
WESTWAY = [(-7.55, 13.1, .45), (-7.74, 12.75, .45), (-7.76, 12.1, .45), (-7.75, 11.62, .45), (-7.5, 11.27, .45), (-7.1, 11.16, .45), (-6.3, 11.15, .45)]
CAUSE = [(-6.0, 9.94, .22), (-6.5, 10.02, .22), (-6.88, 10.27, .20), (-7.25, 10.46, .175), (-8.1, 10.47, .175)]
MOUTH = curve([(-8.1, 10.47, .175), (-8.42, 10.52, .185), (-8.64, 10.75, .22), (-8.69, 11.2, .29), (-8.66, 11.7, .37), (-8.45, 12.15, .43), (-8.05, 12.4, .45), (-7.7, 12.4, .45)], 6)
SIDE = [(-5.75, 9.5, .21), (-5.94, 9.5, .22), (-6.98, 9.5, .62), (-7.14, 9.48, .62), (-7.3, 9.38, .62), (-7.39, 9.2, .62), (-7.4, 9.0, .62)]
BREACH = curve([(-4.7, 10.5, .21), (-4.78, 10.8, .245), (-4.9, 11.12, .42), (-4.96, 11.32, .45), (-5.1, 11.65, .55), (-5.32, 12.0, .76), (-5.56, 12.32, .94), (-5.8, 12.5, .95)], 6)
EASTWAY = curve([(-5.95, 11.14, .45), (-5.45, 11.16, .45), (-5.0, 11.36, .45), (-4.76, 11.8, .45), (-4.76, 12.3, .45), (-4.86, 12.85, .45), (-5.2, 13.2, .44)], 6)
TRAILS = {
    'stairs': dict(p=[(-6.3, 10.02, .22), (-6.3, 10.3, .22), (-6.3, 10.98, .45), (-6.3, 11.27, .45), (-6.3, 11.8, .70), (-6.3, 11.9, .70), (-6.3, 12.38, .95), (-6.3, 12.6, .95), (-6.3, 13.02, 1.15), (-6.3, 13.2, 1.15)], w=.12),
    'high': dict(p=HIGH + AQUA[1:] + [(-7.42, 9.3, .62), (-7.4, 9.05, .62)], w=.11),
    'crypt': dict(p=CRYPT + WESTWAY[1:], w=.12),
    'mouth': dict(p=CAUSE + MOUTH[1:], w=.12),
    'side': dict(p=SIDE, w=.12),
    'breach': dict(p=BREACH, w=.12),
    'east court': dict(p=EASTWAY, w=.12),
}
TIERS = [(-7.92, -4.47, 10.98, .45), (-7.34, -5.26, 11.8, .70), (-7.1, -5.5, 12.34, .95), (-6.84, -5.76, 12.98, 1.15)]  # x0, x1, front, top

def bore(w, *a, **o):
    """Window.tunnel, but its cover reaches a little further onto the rock beside it, so that no crack is left there."""
    old = w.h.copy(); w.tunnel(*a, **o); c = w.whole.covers[-1]; d, v = w.near(a[0]); g = (d < a[1] + o.get('soft', a[3] if len(a) > 3 else .05) + .075) & (np.abs(w.h - old) < .012) & (old - v > a[2] * .5 + .03); e = c['on']; n = e.copy()
    for _ in range(5): n[1:] |= n[:-1]; n[:-1] |= n[1:]; n[:, 1:] |= n[:, :-1]; n[:, :-1] |= n[:, 1:]
    lift = g & n & ~e; c['bot'] = np.where(lift, old - .05, c['bot']); c['on'] = e | lift | (n & (w.h < old - .012) & (c['top'] - v > a[2] * .6 + .03) & (d < a[1] + .12))
    c['bot'] = np.minimum(c['bot'], c['top'] - .03)

def land(w):
    X, Y, n1, n2 = w.X, w.Y, w.n1, w.n2
    w.h = mix(.20, .09, smooth(-4.6, -3.1, X)) + .02 * n1 + .012 * n2; w.tint[:] = np.array([.52, .47, .36]) * (1 + .25 * n1 + .2 * n2)[..., None]
    w.moss = smooth(-.25, .35, n1 + .5 * n2) * .9; w.mud = smooth(-.1, .3, -n1 + .3 * n2) * .8; w.damp = .25 + .3 * smooth(0, .5, -n1)
    # A jungle mound with the fallen colossus, south of the ring trail.
    d, v = w.near([(-4.15, 9.55, .30), (-3.75, 9.35, .22)]); w.raise_(v * smooth(.62, .12, d + .06 * n1) + .03 * n2)
    # Cliffs of the corner: folded limestone behind and on the left.
    fy = .10 * ridged(Y * 3.1 + .2 * n1, 21, X * .8) + .05 * ridged(Y * 8.5 + .4 * n1, 22, X * 2) + .02 * ridged(Y * 21, 23, X * 5); fx = .11 * ridged(X * 2.9 + .2 * n1, 31, Y * .8) + .05 * ridged(X * 8 + .4 * n1, 32, Y * 2) + .02 * ridged(X * 20, 33, Y * 5)
    west = smooth(-8.26, -8.5, X + fy) * (1.0 + .16 * noise(Y * 1.3, X * 0, 5) + .1 * noise(Y * 3.3, X, 6)) + .3 * smooth(-8.6, -9., X + fy); back = smooth(13.46, 13.86, Y - .12 + fx) * (1.28 + .2 * noise(X * 1.2, Y * 0, 7) + .12 * noise(X * 3.1, Y, 8))
    cliff = np.maximum(west * smooth(9.7, 10.1, Y + .1 * n2), back); cl = w.layers(cliff, .16, .6, 14); w.raise_(mix(cliff, cl, .55))
    w.tint = mix(w.tint, np.array([.46, .45, .40]) * (1 + .3 * n1 + .15 * n2)[..., None], smooth(.3, .5, cliff)[..., None]); w.moss = np.maximum(w.moss * smooth(.9, .3, cliff), smooth(.0, .5, n2 + n1) * .85)
    # Lily pond and the moat round the foot of the pyramid.
    w.pool(-7.62, 10.42, .92, .44, .13, .068, .1, .5)
    # Courts: north west, the east court, the upper terrace with its jungle.
    w.plate(-8.15, 12.75, .42, .65, .45, .12); w.plate(-3.85, 11.55, .62, .55, .30, .06)
    up = np.minimum((X + 4.5) / .05, (Y - 12.08) / .05); w.h = np.where(up > 0, np.maximum(w.h, mix(w.h, .95 + .012 * n2, np.clip(up, 0, 1))), w.h); hill = smooth(13.05, 13.7, Y + .15 * n1) * smooth(-4.75, -4.3, X); w.raise_((.95 + .38 * hill + .05 * n1 * hill) * (hill > 0) * (up > 1))
    w.plate(-7.8, 9.3, .82, .62, .62, .05)
    for x0, x1, y0, z in TIERS: r = np.maximum(np.maximum(x0 - X, X - x1), y0 - Y); w.h = np.where(r < 0, np.where(Y > 13.72, np.maximum(w.h, z), z + .004 * n2), np.where(r < .03, np.maximum(w.h, mix(z, w.h, np.clip(r / .03, 0, 1))), w.h))
    w.carve(BREACH, .12, .1, .02); w.carve(EASTWAY[12:24], .1, .04, .004)
    for a, b, n in FLIGHTS: w.steps(a, b, .18, n)
    w.steps(SIDE[1], SIDE[2], .18, 17)
    w.plate(-5.35, 10.05, 1.35, .33, .213, .12)
    w.carve(CAUSE[1:] + [(-8.42, 10.5, .185)], .115, .035, .004); w.carve(CRYPT[:8], .14, .06, .006); w.carve([(-3., 12.5, .95), (-4.42, 12.5, .95)], .15, .1)
    # Ways inside.
    bore(w, CRYPT[12:34], .15, .25, .04); bore(w, CRYPT[36:-2], .15, .24, .04); bore(w, MOUTH[1:-6], .135, .22, .04)
    paths = np.min([w.near(p)[0] for p in (HIGH, CRYPT, WESTWAY, CAUSE, MOUTH, SIDE, BREACH, EASTWAY)], 0); court = ((w.h > .4) | (Y > 9.7)) & (paths > 0)
    w.moss *= smooth(.05, .24, paths + .06 * n2); w.mud = np.maximum(w.mud * .6, .75 * smooth(.2, .05, paths + .08 * n1)); w.grav = np.maximum(w.grav, .8 * smooth(.1, .4, n2) * smooth(.3, .1, paths))
    w.damp = np.maximum(w.damp, .6 * smooth(.35, .1, np.hypot(X + 8.3, Y - 10.4) - .5))

# ---- Shapes the three western regions share ------------------------------------------------------------------
def grid(nu, nv, flip=False):
    a = (np.arange(nv - 1)[:, None] * nu + np.arange(nu - 1)[None]).ravel(); t = np.concatenate([np.stack([a, a + 1, a + nu + 1], -1), np.stack([a, a + nu + 1, a + nu], -1)]); return t[:, ::-1] if flip else t
def turn(yaw, pitch=0., roll=0.):
    """Turns points: yaw round the upright, pitch nods forward (positive looks up), roll leans sideways. Things look along +x."""
    c, s = math.cos(yaw), math.sin(yaw); p, q = math.cos(pitch), math.sin(pitch); a, b = math.cos(roll), math.sin(roll)
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]]) @ np.array([[p, 0, -q], [0, 1, 0], [q, 0, p]]) @ np.array([[1, 0, 0], [0, a, -b], [0, b, a]])
def rockmesh(k, V, T, col, m=(0, 0, 0, 0), hit=None):
    """Triangles that wear the same rock as the ground."""
    V = np.asarray(V, float); c = np.clip(np.broadcast_to(np.asarray(col, float), (len(V), 3)), .02, 1); k.roofs.append((V, np.asarray(T, int), c.copy(), np.broadcast_to(np.asarray(m, float), (len(V), 4)).copy()))
    if hit: (k.solid if hit == 'solid' else k.deck).add(V, T, V[:, :2], c)
def lathe(k, c, prof, mat, n=12, tint=(1, 1, 1), R=None, hit=None, m=.3, wob=0., seed=1):
    """A turned shape round a point: prof is a list of (radius, height). R turns it (see turn)."""
    P = np.array(prof, float); a = np.linspace(0, 2 * PI, n + 1); r = P[:, :1] * (1 + wob * noise(np.cos(a)[None] * 1.7 + seed, P[:, 1:] * 14 + np.sin(a)[None] * 1.7, seed)); r[:, -1] = r[:, 0]
    V = np.stack([r * np.cos(a), r * np.sin(a), np.broadcast_to(P[:, 1:], r.shape)], -1).reshape(-1, 3); V = V @ (np.eye(3) if R is None else R).T + np.array(c); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; U = np.stack(np.broadcast_arrays(a[None] / (2 * PI) * max(1, round(2 * PI * P[:, 0].max() / m)), L[:, None] / m), -1).reshape(-1, 2)
    k.put(mat, V, grid(n + 1, len(P)), U, tint, hit)
def features(u, v, kind):
    """Relief of a carved face: u -1..1 across, v -1..1 up."""
    w = np.abs(u); g = lambda a, b, s, t: np.exp(-((w - a) / s) ** 2 - ((v - b) / t) ** 2); band = lambda y, bend, s, t, p=4: np.exp(-(w / s) ** 6 - (np.abs(v - y - bend * u * u) / t) ** p)
    def nose(wide, long, y, high): f = np.clip((y + long - v) / long, 0, 1); q = wide * (.42 + .58 * f ** 1.4); return high * (.35 + .65 * f) * np.exp(-(w / q) ** 4) * smooth(y - .055, y + .01, v) * smooth(y + long + .12, y + long - .05, v) + high * .55 * np.exp(-((w - wide * .95) / (wide * .5)) ** 2 - ((v - y - .035) / .05) ** 2)
    def eye(a, b, s, t, shut): e = np.hypot((w - a) / s, (v - b - .10 * (w - a)) / t); ball = np.sqrt(np.clip(1 - e * e, 0, 1)); return -.15 * np.exp(-(e / 1.55) ** 4) + .17 * ball + .05 * np.exp(-((e - 1.08) / .13) ** 2) - (.07 * np.exp(-((v - b + t * .35) / .014) ** 2) * (e < .95) if shut else .06 * np.exp(-(e / .34) ** 4))
    if kind == 'calm':   # broad lips that smile, closed eyes, a crown of beads
        d = nose(.155, .42, -.13, .24) + eye(.37, .16, .185, .085, True) + .10 * np.exp(-((w - .36) / .27) ** 4 - ((v - .335 + .55 * (w - .33) ** 2) / .038) ** 2) + .13 * band(-.345, .34, .40, .042) + .14 * band(-.45, .30, .32, .050) - .06 * band(-.397, .33, .46, .014) - .05 * g(0, -.22, .035, .06) + .07 * g(.47, -.18, .2, .2) + .09 * g(0, -.70, .22, .11) - .04 * g(0, -.57, .25, .035)
        return d + (v > .47) * (.10 + .05 * (v < .54) + .055 * np.sqrt(np.clip(1 - ((u * 9 % 1 - .5) / .42) ** 2 - ((v - .60) / .045) ** 2, 0, 1)) + .05 * (v > .67) * (v < .71) + .05 * np.cos(u * 19) * (v > .73))
    if kind == 'fierce':  # square mouth with fangs, round eyes, brow like a shelf
        d = nose(.21, .30, -.08, .24) + eye(.42, .22, .19, .16, False) + .06 * np.exp(-((np.hypot(w - .42, v - .22) - .24) / .025) ** 2) + .17 * np.exp(-((v - .44 - .10 * w) / .055) ** 4) * (w < .86) + .12 * g(.80, -.05, .10, .10) + .10 * g(.80, -.32, .10, .10) + .09 * np.exp(-((np.hypot(w - .80, v + .05) - .13) / .02) ** 2)
        d += .10 * np.exp(-(np.maximum(w / .62, np.abs(v + .38) / .22) - 1) ** 2 / .008) + .05 * (np.maximum(w / .55, np.abs(v + .38) / .16) < 1) * np.sign(np.sin(u * 28)) * (np.abs(v + .38) > .03)
        return d + (v > .58) * (.08 + .05 * (np.sin(u * 22) > 0) * (v < .74) + .06 * (v > .78) * (np.cos(u * 12) > -.3))
    d = nose(.22, .34, -.15, .22) + eye(.40, .12, .20, .10, False) + .13 * np.exp(-((v - .285 + .3 * (w - .35) ** 2) / .05) ** 2) * (w < .75) + .17 * band(-.37, -.18, .44, .060) + .16 * band(-.51, .12, .40, .055) - .09 * band(-.443, -.02, .46, .018) + .08 * g(.50, -.20, .2, .2) + .07 * g(0, -.76, .28, .1)   # the helmeted one
    return d + (v > .40) * (.12 + .05 * (v < .52) + .035 * (v < .52) * (np.cos(u * 26) > .2) - .03 * (np.abs(w - .3) < .02) * (v > .52) + .07 * np.sqrt(np.clip(1 - (u / .16) ** 2 - ((v - .66) / .12) ** 2, 0, 1)))
def both(k, mat, V, T, U=None, c=(1, 1, 1), hit=None):
    """A thin skin seen from both sides."""
    V = np.asarray(V, float); T = np.asarray(T, int).reshape(-1, 3); n = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]]); N = np.zeros_like(V); [np.add.at(N, T[:, i], n) for i in range(3)]; N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12); U = np.zeros((len(V), 2)) if U is None else U; k.put(mat, V + N * .0006, T, U, c, hit); k.put(mat, V - N * .0006, T[:, ::-1], U, c)
def head(k, c, size, yaw, kind='calm', tilt=(0., 0.), tone=(.7, .74, .6), n=72, hit='solid', mat='stone', fat=(.42, .40)):
    """A giant stone head, `size` tall, its middle at c, looking along yaw."""
    lon, lat = np.meshgrid(np.linspace(-PI, PI, n + 1), np.linspace(-PI / 2, PI / 2, int(n * .8))); sg = lambda a, p: np.sign(a) * np.abs(a) ** p
    x, y, z = np.cos(lat) ** .7 * sg(np.cos(lon), .8), np.cos(lat) ** .7 * sg(np.sin(lon), .8), sg(np.sin(lat), .85); y = y * (1 - .16 * smooth(0, -1, z)); u, v = y * 1.12, z * 1.04; f = features(u, v, kind) * smooth(.0, .4, x); ear = .12 * np.exp(-((lon % PI - PI / 2) / .16) ** 2) * smooth(-.5, -.3, v) * smooth(.45, .3, v) * (np.abs(np.cos(lon)) < .35)
    V = np.stack([x * fat[1] + f * .62, y * (fat[0] + ear), z * .5], -1).reshape(-1, 3) * size; w = np.array([k.rnd.uniform(0, 9), 0, 0]); V *= (1 + .03 * noise(V[:, 0] * 9 / size + w[0], V[:, 1] * 9 / size + V[:, 2] * 5 / size, 3))[:, None]
    V = V @ turn(yaw, *tilt).T + np.array(c); q = fbm(V[:, 0] * 7, V[:, 2] * 7 + V[:, 1] * 5, 5); shade = np.clip(.68 + 1.5 * f.ravel() + .3 * q, .22, 1.25); green = smooth(.05, .5, fbm(V[:, 0] * 11 + 4, V[:, 1] * 11 + V[:, 2] * 4, 8) + .5 * smooth(.2, .5, z.ravel()) * .7)[:, None]
    k.put(mat, V, grid(n + 1, lon.shape[0]), np.stack([lon.ravel() / PI * 1.3 * size / .45, lat.ravel() * size / .7], -1), mix(np.array(tone) * shade[:, None], np.array([.34, .5, .2]) * shade[:, None], green * .8), hit)
def sit(k, x, y, z):
    """'deck' where a tunnel runs below a thing at height z, else 'solid', which would fill the tunnel."""
    for c in k.w.covers:
        i, j = round((x - C.X0) / CELL) - c['i0'], round((y - C.Y0) / CELL) - c['j0']; a = c['on'][max(0, j - 7):j + 8, max(0, i - 7):i + 8]
        if j >= 0 and i >= 0 and a.any() and z > c['bot'][max(0, j - 7):j + 8, max(0, i - 7):i + 8][a].min(): return 'deck'
    return 'solid'
def top(k, x, y):
    """Height of the ground, or of what lies over a tunnel there."""
    for c in k.w.covers:
        i, j = round((x - C.X0) / CELL) - c['i0'], round((y - C.Y0) / CELL) - c['j0']
        if 0 <= j < c['on'].shape[0] and 0 <= i < c['on'].shape[1] and c['on'][j, i]: return float(c['top'][j, i])
    return k.ground(x, y)
def tube(k, pts, r, mat='bark', tint=(1, 1, 1), taper=.4, n=7, knots=.12, hit=None, m=.18):
    """One seamless bent bar through points, a little knotty: roots, lianas, trunks. r may be a list."""
    P = np.array(pts, float); N = len(P); D = np.gradient(P, axis=0); D /= np.maximum(np.linalg.norm(D, axis=1, keepdims=True), 1e-9); R = np.interp(np.linspace(0, 1, N), np.linspace(0, 1, len(r)), r) if np.ndim(r) else r * np.linspace(1, taper, N); x = np.cross(D[0], [0, 0, 1.]); x = x / np.linalg.norm(x) if np.linalg.norm(x) > .05 else np.array([1., 0, 0]); a = np.linspace(0, 2 * PI, n + 1); V, so = [], k.rnd.uniform(0, 50); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    for i in range(N): x = x - D[i] * (x @ D[i]); x /= max(np.linalg.norm(x), 1e-9); y = np.cross(D[i], x); q = R[i] * (1 + knots * noise(np.cos(a) * 1.3 + so, L[i] / max(R.max(), .004) * .35 + np.sin(a) * 1.3, 4)); q[-1] = q[0]; V.append(P[i] + np.outer(np.cos(a) * q, x) + np.outer(np.sin(a) * q, y))
    V = np.concatenate(V); U = np.stack([np.tile(a / (2 * PI) * max(1, round(2 * PI * R.max() / m)), N), np.repeat(L / m, n + 1)], -1); k.put(mat, V, grid(n + 1, N), U, np.array(tint) * np.clip(1 + .5 * noise(V[:, 0] * 30 + so, V[:, 2] * 30 + V[:, 1] * 20, 6), .5, 1.4)[:, None], hit)
def drape(k, line, r, mat='bark', tint=(.72, .5, .36), n=6, taper=.35, lift=.35, step=.035):
    """A root or cable that lies on whatever ground is under it."""
    P = np.array([p[:2] for p in curve([(*p[:2], 0) for p in line], 6)]); L = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]; s = np.linspace(0, L[-1], max(3, int(L[-1] / step))); q = [(np.interp(a, L, P[:, 0]), np.interp(a, L, P[:, 1])) for a in s]; z = [top(k, *p) for p in q]
    tube(k, [(x, y, h + r * lift) for (x, y), h in zip(q, z)], r, mat, tint, taper, n)
def worn(k, tone, spread=(.55, 1.12)):
    """The colour of one old block: washed grey, sooty, or green."""
    r = k.rnd.random(); t = np.array(tone) * k.rnd.uniform(*spread); return mix(t, np.array([.36, .52, .22]), k.rnd.uniform(.4, .85)) if r < .2 else t * [.62, .66, .74] if r < .34 else t * [1.12, 1., .8] if r < .5 else t
def courses(k, a, b, z0, z1, tone, high=.05, long=(.06, .13), gaps=.05, out=.012, frieze=None, clear=()):
    """Faces a wall with hewn blocks. a to b at its foot, its outside on the right-hand side; the last course is a cornice."""
    a, b = np.array(a, float), np.array(b, float); L = np.linalg.norm(b - a); u = (b - a) / L; o = np.array([u[1], -u[0]]); yaw = math.atan2(u[1], u[0]); rnd = k.rnd; n = max(1, round((z1 - z0) / high)); hh = (z1 - z0) / n
    for j in range(n):
        s = -rnd.uniform(0, .05); top = j == n - 1
        while s < L:
            w = min(rnd.uniform(*long), L - s + .01); x, y = a + u * (s + w / 2); s += w
            zc = z0 + hh * (j + .5)
            if rnd.random() < gaps * (1.6 if top else 1) or any(k.off(x, y, p) < q and zc < np.max(np.array(p)[:, 2]) + up for p, q, up in clear): continue
            d = out * (1.9 if top else 1) + rnd.uniform(-.003, .004); t = worn(k, tone); hit = sit(k, x, y, zc); carved = frieze is not None and j == frieze
            k.box((x + o[0] * (d - .02), y + o[1] * (d - .02), z0 + hh * (j + .5)), (w / 2 - .002, .02, hh / 2 - .0015), 'stone', yaw + rnd.uniform(-.02, .02), rnd.uniform(-.02, .02), 0, t, .45, hit, 0, 'xXyZ')
            if carved and w > .05: g = min(w, hh) * .36; k.box((x + o[0] * (d + .002), y + o[1] * (d + .002), z0 + hh * (j + .5)), (g, .004, g), 'stone', yaw, 0, 0, t * .8, .2, None, 0, 'xXyzZ'); k.box((x + o[0] * (d + .006), y + o[1] * (d + .006), z0 + hh * (j + .5)), (g * .45, .004, g * .45), 'stone', yaw, 0, PI / 4 * rnd.integers(0, 2), t * 1.2, .2, None, 0, 'xXyzZ')
def paving(k, box, tone, size=.09, miss=.18, clear=(), lift=.006, z=None):
    """Worn slabs over a box (x0, x1, y0, y1) of level ground."""
    x0, x1, y0, y1 = box; rnd = k.rnd; y = y0
    while y < y1 - .02:
        h = min(size * rnd.uniform(.7, 1.2), y1 - y); x = x0
        while x < x1 - .02:
            w = min(size * rnd.uniform(.7, 1.6), x1 - x); cx, cy = x + w / 2, y + h / 2; x += w
            if rnd.random() < miss or k.at('steep', cx, cy) > .5 or np.nan_to_num(k.at('level', cx, cy), nan=-9) > k.at('h', cx, cy) or any(k.off(cx, cy, p) < q for p, q in clear): continue
            t = worn(k, tone); k.box((cx, cy, (k.ground(cx, cy) if z is None else z) + lift - .012 + rnd.uniform(-.002, .002)), (w / 2 - .003, h / 2 - .003, .012), 'stone', rnd.uniform(-.03, .03), rnd.uniform(-.015, .015), rnd.uniform(-.015, .015), t, .45, 'solid', 0, 'xXyYZ')
        y += h
def column(k, x, y, z, r, n, tone, lean=0., cap=False, hit=None, high=.045):
    """A column of n drums, each a bit out of line."""
    hit = hit or sit(k, x, y, z + .05)
    for i in range(n):
        q = r * (1 - .02 * i); e = lean * i; lathe(k, (x + e + k.rnd.uniform(-1, 1) * .002, y + k.rnd.uniform(-1, 1) * .002, z + i * high), [(0, 0), (q * .9, 0), (q, .005), (q, high - .005), (q * .9, high - .001), (0, high - .001)], 'stone', 9, np.array(tone) * k.rnd.uniform(.65, 1.1), None, hit, .3)
    if cap: k.stone((x + lean * n, y, z + n * high + .012), (r * 1.35, r * 1.35, .013), 0, tone, hit)
def fallen(k, x, y, yaw, r, n, tone, high=.05, z=None):
    """The drums of a column that fell over, lying in a row."""
    for i in range(n):
        q = i * high * k.rnd.uniform(1.02, 1.3); a, b = x + math.cos(yaw) * q + k.rnd.uniform(-.012, .012), y + math.sin(yaw) * q + k.rnd.uniform(-.012, .012); R = turn(yaw + k.rnd.uniform(-.25, .25)) @ np.array([[0, 0, 1], [1, 0, 0], [0, 1, 0]]); lathe(k, (a, b, (k.ground(a, b) if z is None else z) + r * .55), [(0, 0), (r * .92, 0), (r, .005), (r, high - .006), (r * .92, high - .001), (0, high - .001)], 'stone', 11, np.array(tone) * k.rnd.uniform(.6, 1.05), R, 'solid', .3)
def portal(k, x, y, z, yaw, w=.15, h=.24, deep=.08, tone=WARM, roots=9, comb=True):
    """A gate of hewn blocks looking along -y turned by yaw, with a fig grown over it."""
    rnd = k.rnd; c, s = math.cos(yaw), math.sin(yaw); P = lambda a, b: (x + c * a - s * b, y + s * a + c * b)
    for sg in (-1, 1):
        zz = z - .03
        while zz < z + h - .001: t = .024 + rnd.uniform(0, .008); k.stone((*P(sg * (w + .04), rnd.uniform(-.004, .004)), zz + t), (.04 + rnd.uniform(0, .006), deep, t), yaw, tone); zz += 2 * t
        for i in range(4): k.stone((*P(sg * (w + .04), -deep - .006), z + .04 + i * .052), (.022, .006, .018), yaw, np.array(tone) * .82, None)
    k.stone((*P(0, 0), z + h + .035), (w + .11, deep + .012, .032), yaw, tone, 'deck'); k.stone((*P(0, 0), z + h + .085), (w + .07, deep, .02), yaw, tone, 'deck')
    for i in range(9): k.stone((*P((i - 4) * (w * .26), -deep - .016), z + h + .036), (.016, .006, .02 if i % 2 else .012), yaw, np.array(tone) * .75, None)
    if comb: k.stone((*P(0, 0), z + h + .118), (w * .7, deep * .8, .016), yaw, tone, 'deck'); [k.stone((*P(i * w * .28, 0), z + h + .15 + .012 * (2 - abs(i))), (w * .11, deep * .5, .02 + .012 * (2 - abs(i))), yaw, tone, 'deck') for i in range(-2, 3)]
    for i in range(roots):
        a = rnd.uniform(-w - .1, w + .1); side = np.sign(a) or 1; pts = [(*P(a * .6, rnd.uniform(-.03, .03)), z + h + .14), (*P(a, -deep - .03), z + h + .07), (*P(side * (w + rnd.uniform(.02, .07)), -deep - .035), z + h * .55), (*P(side * (w + rnd.uniform(.05, .18)), -deep - rnd.uniform(.04, .12)), z - .02)]; tube(k, curve(pts, 7), rnd.uniform(.005, .012), 'bark', np.array([1., .8, .62]) * rnd.uniform(.7, 1.2), 1.5, 7, .3)
def brazier(k, x, y, z=None, s=1., watts=2.5, tone=WARM, light=True):
    z = k.ground(x, y) if z is None else z; lathe(k, (x, y, z - .01), [(.03 * s, 0), (.032 * s, .015 * s), (.014 * s, .03 * s), (.013 * s, .06 * s), (.036 * s, .085 * s), (.04 * s, .1 * s), (.032 * s, .1 * s), (0, .088 * s)], 'stone', 10, tone, None, sit(k, x, y, z + .05))
    for i in range(5): a = i * 1.3; k.rod((x + math.cos(a) * .014 * s, y + math.sin(a) * .014 * s, z + .08 * s), (x + math.cos(a) * .006 * s, y + math.sin(a) * .006 * s, z + (.115 + .02 * (i % 3)) * s), .009 * s, 'fire', .001, 5)
    if light: k.light((x, y, z + .16 * s), (x, y - .05, z - .3), watts, (1, .5, .2), 2.9)
def lantern(k, x, y, z, watts=1.5, at=None, cable=None):
    """A small lamp with a cap, hanging at z."""
    k.bulb((x, y, z), .009); k.rod((x, y, z + .009), (x, y, z + .018), .013, 'rust', .005, 8); k.light((x, y, z - .012), at or (x, y, z - 1), watts, (1, .68, .36), 2.7)
    if cable: k.rod((x, y, z + .018), (x, y, z + cable), .0015, 'black', None, 4)
def tree(k, x, y, h, r, lean=(0., 0.), crown=.2, n=9, hue=(1, 1.1, .7), roots=6, tint=(.6, .5, .42), z=None, forks=3):
    """A jungle tree with buttress roots over the ground."""
    z = k.ground(x, y) if z is None else z
    s = k.solid; k.solid = k.deck if sit(k, x + lean[0] * h * .4, y + lean[1] * h * .4, z + h * .3) == 'deck' or sit(k, x, y, z + .05) == 'deck' else s; tips = k.branch((x, y, z - .03), (*lean, 1), r, h * .45, forks, tint); k.solid = s
    for p in tips: k.crown(*p, crown * k.rnd.uniform(.6, .9), 1, hue)
    k.crown(x + lean[0] * h, y + lean[1] * h, z + h * .95, crown * 1.08, round(n * .72), hue)
    for i in range(roots): a = i / roots * 2 * PI + k.rnd.uniform(-.3, .3); L = k.rnd.uniform(.1, .28); drape(k, [(x, y), (x + math.cos(a) * L * .5, y + math.sin(a) * L * .5), (x + math.cos(a + .5) * L, y + math.sin(a + .5) * L)], r * .55, 'bark', tint)
def lilies(k, n, where, level):
    x0, x1, y0, y1 = where; rnd = k.rnd
    for _ in range(n * 6):
        if n <= 0: break
        x, y = rnd.uniform(x0, x1), rnd.uniform(y0, y1)
        if not np.nan_to_num(k.at('level', x, y), nan=-9) > k.at('h', x, y) + .012: continue
        n -= 1; r = rnd.uniform(.014, .036); a = rnd.uniform(0, 6.3) + np.linspace(.25, 2 * PI - .25, 10); V = [(x, y, level + .003)] + [(x + r * math.cos(b), y + r * math.sin(b), level + .003 + .002 * (i % 2)) for i, b in enumerate(a)]; k.put('green', V, [[0, i, i + 1] for i in range(1, 10)], np.array(V)[:, :2], np.array([1.4, 1.5, .9]) * rnd.uniform(.6, 1.2))
        if rnd.random() < .22:
            for i in range(7): b = i * .9; q = np.array([math.cos(b), math.sin(b), 0]); o = np.array([-q[1], q[0], 0]); p = np.array([x, y, level + .006]); V = [p, p + q * .009 + o * .004 + [0, 0, .007], p + q * .016 + [0, 0, .014], p + q * .009 - o * .004 + [0, 0, .007]]; k.put('white', V, [[0, 1, 2], [0, 2, 3], [0, 2, 1], [0, 3, 2]], np.zeros((4, 2)), (1.2, .55, .8) if i % 2 else (1.3, .85, 1.))

# ---- The temple --------------------------------------------------------------------------------------------------
STONE = np.array([.76, .86, .98])
def build(k):
    rnd = k.rnd; few = lambda p: p[::3] + p[-1:]; ways = [(HIGH[:3], .13), ([(-5.4, 12.49, .95), (-7.1, 12.49, .95)], .17), (few(AQUA), .13), (few(CRYPT), .15), (WESTWAY, .15), (CAUSE, .14), (few(MOUTH), .14), (SIDE, .15), (few(BREACH), .15), (few(EASTWAY), .15), ([a for f in FLIGHTS for a in f[:2]], .17)]; stair = [([f[0], f[1]], .15) for f in FLIGHTS]
    # The steps of the pyramid, faced with blocks; its east corner has fallen in where the breach goes up.
    holes = [(*s, 9.) for s in stair] + [(BREACH, .17, 9.), (CRYPT, .17, .23), (EASTWAY, .12, .2)]
    for i, ((x0, x1, y0, z), below) in enumerate(zip(TIERS, (.2, .45, .70, .95))):
        t = STONE * (1 - .04 * i); fr = 2 if i in (1, 2) else None
        for a, b in (((x0, y0), (x1, y0)), ((x1, y0), (x1, 13.62)), ((x0, 13.62), (x0, y0))): courses(k, a, b, below - .01, z + .008, t, .05, gaps=.05 + .02 * i, frieze=fr, clear=holes)
    courses(k, (-4.5, 13.7), (-4.5, 12.08), .44, .965, STONE * .9, .055, clear=[(CRYPT, .17, .23), (HIGH, .14, .1)]); courses(k, (-4.5, 12.08), (-3.02, 12.08), .29, .965, STONE * .95, .055, frieze=9, clear=[(CRYPT, .19, .25)])
    courses(k, (-6.97, 8.72), (-6.97, 9.92), .2, .63, STONE, .05, clear=[(SIDE, .15, 9.)]); courses(k, (-6.97, 9.92), (-8.6, 9.92), .1, .63, STONE * .9, .055, frieze=6, clear=[])
    for f in FLIGHTS + [(*SIDE[1:3], 17)]:
        a, b, n = np.array(f[0]), np.array(f[1]), f[2]; u = (b - a)[:2] / np.hypot(*(b - a)[:2]); o = np.array([-u[1], u[0]]); yaw = math.atan2(o[1], o[0]); run = np.hypot(*(b - a)[:2]) / n
        for i in range(n + 1):
            p = a + (b - a) * i / n; cut = np.sort(rnd.uniform(-.13, .13, 2)); e = [-.185, *cut, .185]
            for q0, q1 in zip(e, e[1:]): k.box((*(p[:2] + o * (q0 + q1) / 2), p[2] - .012 + rnd.uniform(-.0015, .002)), ((q1 - q0) / 2 - .001, run / 2 + .004, .0155), 'stone', yaw + rnd.uniform(-.01, .01), 0, 0, STONE * rnd.uniform(.72, 1.12), .4, 'solid')
        for s in (-1, 1):   # balustrades that end in heads of serpents
            m = max(2, int(np.hypot(*(b - a)[:2]) / .075))
            for i in range(m + 1): p = a + (b - a) * i / m; k.off(*(p[:2] + o * s * .212), HIGH) > .16 and k.stone((*(p[:2] + o * s * .212), p[2] + .015), (.024, .04, .035), yaw, STONE * .95)
            q = a[:2] - u * .05 + o * s * .225; k.off(*q, HIGH) > .16 and head(k, (*q, a[2] + .035), .085, math.atan2(-u[1], -u[0]), 'fierce', n=22, tone=STONE * .9)
    clear = [(p, w - .03) for p, w in ways if p is not BREACH]
    for b in ((-6.75, -4.3, 9.72, 10.4),): paving(k, b, STONE * .95, .1, .22, [(TRUNK['ring'], -1)])
    for b in ((-7.9, -4.8, 11.0, 11.78), (-7.9, -7.38, 11.8, 13.6), (-5.24, -4.55, 11.8, 13.0), (-7.3, -5.3, 11.82, 12.3), (-7.08, -5.55, 12.36, 12.95), (-6.8, -5.8, 13.0, 13.6), (-8.6, -7.0, 8.9, 9.9), (-4.44, -3.4, 12.12, 13.0), (-4.4, -3.3, 11.05, 11.95)): paving(k, b, STONE * .9, .095, .2, [(BREACH, .16), *stair])
    paving(k, (-8.12, -6.95, 10.36, 10.58), STONE, .1, .04, [], .005)
    # The shrine on top, with its comb.
    sx, sy, sz = PY[0], 13.44, 1.15
    for x, w in ((-.31, .05), (-.115, .03), (.115, .03), (.31, .05)):
        for i in range(5): k.stone((sx + x, sy - .13, sz + .026 + i * .052), (w, .03, .026), 0, STONE * 1.05, 'deck')
    for i in range(5):
        k.stone((sx, sy + .15, sz + .026 + i * .052), (.35, .03, .026), 0, STONE, 'deck'); [k.stone((sx + s * .335, sy + .01, sz + .026 + i * .052), (.03, .13, .026), 0, STONE, 'deck') for s in (-1, 1)]
    for i, (w, d, h) in enumerate(((.40, .21, .022), (.36, .18, .035), (.41, .205, .018), (.33, .15, .03), (.27, .12, .02))): k.stone((sx, sy, sz + .262 + 2 * sum((.022, .035, .018, .03, .02)[:i]) + h), (w, d, h), 0, STONE * (.9 if i % 2 else 1.08), 'deck', .01)
    for s in range(-6, 7):
        for j in range(4):
            if abs(s) + j < 9 and (s + j) % 2 == 0: k.stone((sx + s * .034, sy, sz + .535 + j * .045), (.03, .03, .0235), 0, STONE * (1.05 - .05 * j), None, .02)
    head(k, (sx, sy - .175, sz + .37), .13, -PI / 2, 'fierce', n=30, tone=STONE, hit='deck'); head(k, (sx, sy + .05, sz + .1), .19, -PI / 2, 'calm', n=36, tone=(1.5, 1., .25), hit='deck'); lantern(k, sx, sy - .05, sz + .235, 1.6); [brazier(k, sx + s * .42, 13.07, 1.15, 1.1, 1.) for s in (-1, 1)]
    # The high road: a plank bridge, then the aqueduct over court, moat and causeway.
    k.bridge(k.sag((-4.46, 12.5, .955), (-5.54, 12.49, .955), .02), .11, 'plank')
    P, L, at = k._run(AQUA); n = int(L[-1] / .052)
    for i in range(n + 1):
        p = at(L[-1] * i / n); e = at(min(L[-1] * i / n + .03, L[-1])) - at(max(L[-1] * i / n - .03, 0)); yaw = math.atan2(e[1], e[0]); o = np.array([-math.sin(yaw), math.cos(yaw)]); k.box((p[0], p[1], p[2] - .021), (.029, .135, .025), 'stone', yaw + rnd.uniform(-.01, .01), 0, 0, STONE * rnd.uniform(.68, 1.08), .45, 'deck')
        for s in (-1, 1):
            if rnd.random() < .8 or i % 9 == 4: h = rnd.uniform(.014, .022); k.box((*(p[:2] + o * s * .132), p[2] + h), (.027, .014, h), 'stone', yaw + rnd.uniform(-.03, .03), 0, 0, STONE * rnd.uniform(.6, 1.05), .45, None)
    k.deckway(AQUA, .115, .005); piers = [(-7.5, 11.76), (-7.5, 11.03), (-7.5, 10.74), (-7.5, 10.2), (-7.5, 9.93)]; zt = lambda y: float(np.interp(-y, [-a[1] for a in AQUA], [a[2] for a in AQUA]))
    for x, y in piers:
        z0, z1 = k.ground(x, y) - .03, zt(y) - .045; m = max(1, round((z1 - z0) / .055))
        for i in range(m): k.stone((x, y, z0 + (z1 - z0) * (i + .5) / m), (.075 + .012 * (i == m - 1) + .012 * (i < 2), .045 + .008 * (i < 2), (z1 - z0) / m / 2), 0, STONE * (.75 if i < 2 else .95))
    for (_, a), (_, b) in zip(piers, piers[1:]):
        r = (a - b) / 2 - .045; c = (a + b) / 2; m = max(5, int(r * PI / .042))
        if r < .05: continue
        ry = min(r, .2); q = np.linspace(-1, 1, 25); ys = c + r * q; up = np.array([zt(y) - .04 for y in ys]); lo = zt(c) - .07 - ry + ry * np.sqrt(np.clip(1 - q * q, 0, 1)) + (up - zt(c) + .04)
        for sx_ in (-1, 1): V = np.concatenate([np.stack([np.full(25, -7.5 + sx_ * .078), ys, z_], -1) for z_ in (lo, up)]); k.put('stone', V, grid(25, 2, sx_ < 0), V[:, 1:] / .45, STONE * .8)
        V = np.concatenate([np.stack([np.full(25, -7.5 + sx_ * .078), ys, lo], -1) for sx_ in (-1, 1)]); k.put('stone', V, grid(25, 2, True), V[:, :2] / .45, STONE * .5)
        for i in range(m):
            w = PI * (i + .5) / m; y = c + (r + .012) * math.cos(w); p = (y, zt(c) - .062 - ry + (ry + .012) * math.sin(w) + zt(c + r * math.cos(w)) - zt(c)); [k.box((-7.5 + s_ * .082, *p), (.008, .017, .5 * PI * r / m), 'stone', 0, w, 0, STONE * rnd.uniform(.75, 1.2), .3) for s_ in (-1, 1)]
    k.hang(-7.38, 11.3, .80, 5, .05, (.08, .22)); k.hang(-7.38, 10.5, .71, 6, .05, (.08, .25)); k.hang(-7.38, 12.0, .9, 4, .05, (.06, .16)); [k.hang(-7.36, y, zt(y) - .01, 2, .03, (.05, .2)) for y in np.arange(10., 12., .17)]
    # The mask in the western cliff: its mouth swallows the causeway.
    u, v = np.meshgrid(np.linspace(-1, 1, 101), np.linspace(-1, 1, 101)); f = features(u * 1.05, v * .92 + .06, 'fierce') * 1.3; mx, W2, H2, z0 = -8.17, .56, .54, .10; gape = (np.abs(u) < .33) & (v < -.42)
    f = f * 1.15 + .16 * np.exp(-((np.abs(u) - .37) / .06) ** 2) * (v < -.36) + .18 * np.exp(-((v + .34 + .1 * u * u) / .055) ** 2 - (u / .5) ** 6) + .02 * n_(u * 9, v * 9); dome = .22 * np.sqrt(np.clip(1 - .75 * np.maximum(np.abs(u), np.abs(v) * .8) ** 3, 0, 1)); V = np.stack([mx - .22 + dome + f * .34, 10.47 + u * W2, z0 + H2 + v * H2], -1).reshape(-1, 3); T = grid(101, 101); g = gape.ravel(); T = T[~g[T].any(1)]; edge = ((np.abs(u) / 1.0) ** 5 + np.abs(v * .97) ** 5 > .98).ravel(); T = T[~edge[T].all(1)]
    sh = np.clip(.5 + 1.5 * f.ravel() + .3 * fbm(V[:, 1] * 8, V[:, 2] * 8, 5), .16, 1.3)[:, None]; gr = smooth(.0, .5, fbm(V[:, 1] * 10, V[:, 2] * 10, 8))[:, None]; k.put('stone', V, T, np.stack([V[:, 1], V[:, 2]], -1) / .5, mix(STONE * sh, np.array([.32, .5, .2]) * sh, gr * .75))
    for s in (-1, 1):
        for i in range(5): k.stone((-8.22, 10.47 + s * .205, .15 + i * .05), (.12, .04, .025), 0, STONE * .7)
        k.bulb((-8.12, 10.47 + s * .224, .735), .017, 'fire'); k.rod((-7.99, 10.47 + s * .12, .425), (-7.97, 10.47 + s * .115, .335), .022, 'white', .003, 8, (.95, .85, .6)); brazier(k, -7.82, 10.47 + s * .24, .12, 1.3, .5)
        for i in (.04,): k.rod((-7.99, 10.47 + s * i, .425), (-7.98, 10.47 + s * i, .385), .014, 'white', .005, 7, (.95, .85, .6))
    k.light((-7.75, 10.47, .95), (-8.2, 10.47, .62), 5, (1, .78, .5), 1.7); k.light((-7.72, 10.3, .3), (-8.2, 10.47, .8), 2.5, (1, .6, .3), 1.8)
    k.box((-6.3, 13.07, 1.143), (.185, .06, .012), 'stone', 0, 0, 0, STONE, .4, 'deck'); k.box((-8.22, 10.47, .455), (.13, .24, .03), 'stone', 0, 0, 0, STONE * .6, .4, 'deck')
    # Lamps, pillars and carvings along the ways inside.
    for p, q in ((MOUTH[14], 0), (MOUTH[20], 0), (MOUTH[27], 0), (CRYPT[14], 0), (CRYPT[20], 0), (CRYPT[27], 0), (CRYPT[41], 0), (CRYPT[47], 0), (CRYPT[53], 0)): lantern(k, p[0], p[1], p[2] + .185, 1.1)
    for i in (14, 18, 38, 42, 46, 50, 54):
        p, e = np.array(CRYPT[i]), np.array(CRYPT[i + 1]) - np.array(CRYPT[i - 1]); yaw = math.atan2(e[1], e[0]); o = np.array([-math.sin(yaw), math.cos(yaw)])
        for s in (-1, 1):
            for j in range(4): k.stone((*(p[:2] + o * s * .175), p[2] + .025 + j * .05), (.024, .02, .025), yaw, WARM, 'solid')
            head(k, (*(p[:2] + o * s * .165), p[2] + .1), .07, math.atan2(-o[1] * s, -o[0] * s), 'calm' if i % 4 else 'fierce', n=18, tone=WARM, hit=None)
        k.box((*p[:2], p[2] + .222), (.026, .2, .02), 'stone', yaw, 0, 0, np.array(WARM) * .9, .4, 'deck')
    for i in (12, 17, 23, 29):   # ribs of stone in the throat of the mask
        p, e = np.array(MOUTH[i]), np.array(MOUTH[i + 1]) - np.array(MOUTH[i - 1]); yaw = math.atan2(e[1], e[0]); o = np.array([-math.sin(yaw), math.cos(yaw)])
        for s in (-1, 1):
            for j in range(4): k.stone((*(p[:2] + o * s * .15), p[2] + .02 + j * .048), (.026, .021, .024), yaw + s * .04 * (j % 2), STONE, 'solid')
            k.box((*(p[:2] + o * s * .132), p[2] + .12), (.012, .005, .022), 'yellow', yaw, 0, PI / 4, (1.1, .9, .7), .2)
        k.box((*p[:2], p[2] + .206), (.028, .17, .018), 'stone', yaw, 0, 0, np.array(STONE) * .85, .4, 'deck')
    # Gates.
    portal(k, -3.7, 11.98, .30, 0., .165, .26, .07, STONE, 16); portal(k, -3.77, 10.98, .22, .12, .15, .22, .05, STONE, 5); portal(k, -4.63, 13.17, .43, PI / 2, .16, .23, .05, STONE, 4, False); portal(k, -5.18, 13.22, .45, PI / 2, .16, .23, .05, STONE, 5, False); portal(k, -7.42, 13.17, .45, -PI / 2, .16, .23, .05, STONE, 7, False); portal(k, -8.1, 12.4, .45, PI / 2, .15, .22, .05, STONE, 6)
    portal(k, -7.4, 8.98, .62, 0., .20, .23, .05, WARM, 6); portal(k, -3.25, 12.5, .95, PI / 2, .15, .24, .06, STONE, 10)
    # Colossi: one on the mound, one asleep in the court, two beside the forecourt's stair, one on the upper terrace.
    head(k, (-4.02, 9.52, .40), .58, 2.0, 'helmet', (.38, .5), n=56, tone=STONE); head(k, (-7.05, 10.92, .44), .36, -PI / 2 - .1, 'calm', n=42, tone=STONE); head(k, (-5.52, 10.86, .40), .36, -PI / 2 + .12, 'calm', n=42, tone=STONE); head(k, (-4.28, 11.82, .42), .30, -PI / 2, 'helmet', (0., .12), n=44, tone=STONE); head(k, (-3.62, 13.45, 1.42), .62, -PI / 2 - .25, 'calm', (.08, 0.), n=56, tone=STONE); head(k, (-8.3, 13.25, .62), .4, -.5, 'calm', (0., -.1), n=50, tone=STONE)
    for i in range(4): a = 2.0 + PI / 2; k.rod((-4.62 + i * .035, 9.62 - .03 * i, .17), (-4.60 + i * .035 - .05, 9.78 - .03 * i, .25 - .02 * abs(i - 1.5)), .017, 'stone', .013, 8, STONE * .85, .3, 'solid')  # its hand
    # Courts: columns that stand, lean and lie.
    for x, y, n, l in ((-7.15, 11.5, 6, 0), (-6.85, 11.58, 4, 0), (-6.62, 11.62, 7, 0), (-5.95, 11.6, 7, 0), (-5.68, 11.55, 3, 0), (-5.42, 11.52, 6, .004)): column(k, x, y, .45, .034, n, STONE, l, n > 5)
    for x, y, n, l in ((-4.42, 11.1, 5, 0), (-4.42, 11.4, 3, 0), (-3.36, 11.15, 6, 0), (-3.36, 11.5, 4, .005), (-3.36, 11.8, 7, 0)): column(k, x, y, .30, .038, n, STONE, l, n > 5)
    fallen(k, -4.15, 11.2, 1.1, .04, 5, STONE); fallen(k, -7.3, 11.6, -.3, .034, 4, STONE); fallen(k, -5.2, 9.5, .5, .045, 7, STONE); fallen(k, -8.35, 9.35, .9, .04, 5, STONE)
    for x, y in ((-6.7, 9.78), (-6.1, 9.76), (-4.7, 9.9)): column(k, x, y, k.ground(x, y) - .01, .04, 3 if x < -6 else 5, STONE, .003)
    for x, y, yaw, h in ((-6.62, 10.72, 0, .26), (-5.98, 10.74, .1, .22), (-4.95, 9.62, .4, .24), (-3.45, 10.75, -.3, .25), (-7.0, 9.15, 1.4, .2), (-8.2, 9.6, .3, .28)):  # stelae with glyphs
        z = k.ground(x, y); ln = rnd.uniform(-.1, .1); k.box((x, y, z + h / 2 - .02), (.045, .014, h / 2), 'stone', yaw, ln, 0, STONE * .85, .3, 'solid')
        for i in range(int(h / .036) - 1):
            for j in (-1, 1): R = turn(yaw); p = np.array((x, y, z + .02 + i * .034)) + R @ np.array([j * .019, -.0145 - (.02 + i * .034 - h / 2) * -ln, 0]); k.box(p, (.015, .004, .013), 'stone', yaw, ln, 0, STONE * rnd.uniform(.8, 1.2), .2, None, 0, 'xXyzZ'); k.box(p + R @ np.array([0, -.004, 0]), (rnd.uniform(.004, .009), .003, rnd.uniform(.004, .009)), 'stone', yaw, ln, rnd.uniform(0, 1.5), STONE * .7, .2, None, 0, 'xXyzZ')
    for x, y, z, s in ((-5.36, 9.5, None, 1.2), (-6.66, 10.66, None, 1.2), (-5.95, 10.45, None, 1.2), (-6.72, 11.85, .70, 1.), (-5.9, 11.88, .70, 1.), (-3.5, 11.9, .3, 1.), (-3.95, 11.9, .3, 1.), (-6.85, 9.78, .62, 1.)): brazier(k, x, y, z, s, .7)
    for _ in range(150):
        t = rnd.uniform(8, len(BREACH) - 2); p = BREACH[int(t)]; a, b = p[0] + rnd.uniform(-.17, .17), p[1] + rnd.uniform(-.1, .1); k.box((a, b, k.ground(a, b) - .006 + rnd.uniform(-.005, .003)), (rnd.uniform(.018, .045), rnd.uniform(.015, .032), .012), 'stone', rnd.uniform(0, 3), *rnd.uniform(-.1, .1, 2), worn(k, STONE), .4, 'solid')
    k.scatter(90, (-5.9, -4.6, 10.8, 12.3), SMALL, (.02, .05), (.004, .012), .8, (.75, .72, .6))
    # Rubble where the corner fell, and blocks lying about everywhere else.
    for _ in range(70):
        i = rnd.integers(len(BREACH)); a, b = BREACH[i][0] + rnd.choice((-1, 1)) * rnd.uniform(.16, .34), BREACH[i][1] + rnd.uniform(-.1, .1)
        if k.at('trunk', a, b) < .2 or k.off(a, b, EASTWAY) < .17 or k.off(a, b, HIGH) < .19: continue
        k.box((a, b, k.ground(a, b) + .012), (rnd.uniform(.02, .05), rnd.uniform(.018, .035), rnd.uniform(.014, .026)), 'stone', *rnd.uniform(-.5, .5, 3) * [6, 1, 1], STONE * rnd.uniform(.6, 1.1), .4, 'solid')
    for _ in range(110):
        a, b = rnd.uniform(-8.3, -3.1), rnd.uniform(9.1, 13.4)
        if min(k.off(a, b, p) - w for p, w in ways) > .06 and k.at('trunk', a, b) > .24 and k.at('steep', a, b) < .5: k.box((a, b, k.ground(a, b) + .008), (rnd.uniform(.02, .045), rnd.uniform(.018, .032), rnd.uniform(.012, .024)), 'stone', *rnd.uniform(-.5, .5, 3) * [6, .5, .5], STONE * rnd.uniform(.55, 1.05), .4, 'solid')
    # Diggers: scaffold, crates, tent, ropes.
    sc = [(-4.98, 11.93), (-4.98, 12.33), (-4.68, 11.93), (-4.68, 12.33)]
    # Trees, first the great fig that sits on the pyramid.
    fx, fy = -5.42, 13.62; tree(k, fx, fy, .85, .05, (.12, .0), .3, 16, (.9, 1.15, .65), 0, (.72, .56, .44), .95)
    for a, L in ((-.2, .9), (-.5, 1.0), (-.9, 1.1), (-1.25, .9), (-1.7, .7), (.15, .8)): drape(k, [(fx, fy), (fx + .3 * math.cos(a), fy + .3 * math.sin(a)), (fx + L * .7 * math.cos(a - .25), fy + L * .7 * math.sin(a - .25)), (fx + L * math.cos(a + .1), fy + L * math.sin(a + .1))], .024, 'bark', (.72, .56, .44))
    for x, y, h, r, l, c in ((-8.2, 12.95, .75, .03, (.1, -.1), .24), (-3.35, 13.25, .55, .03, (-.1, -.1), .26), (-4.2, 13.62, .5, .03, (.0, -.2), .24), (-3.5, 9.25, .62, .028, (-.1, .1), .22), (-8.62, 9.35, .8, .035, (.2, .1), .26), (-7.72, 13.6, .6, .03, (.1, -.2), .24), (-3.2, 11.0, .5, .024, (-.1, 0), .18), (-6.95, 13.68, .5, .03, (0, -.2), .2), (-8.8, 9.98, .5, .03, (.1, 0), .22), (-8.42, 12.7, .4, .03, (.3, -.1), .24)): tree(k, x, y, h, r, l, c, 9)
    for x, y, z, n, w in ((-6.3, 12.33, .95, 0, 1), (-6.9, 11.79, .70, 8, .4), (-5.7, 11.79, .70, 6, .3), (-7.0, 10.96, .45, 10, .7), (-5.4, 10.96, .45, 8, .5), (-3.75, 12.05, .95, 16, .7), (-7.8, 9.94, .62, 14, .75), (-6.85, 12.32, .95, 5, .2), (-6.3, 12.97, 1.15, 4, .45), (-8.33, 10.5, 1.15, 12, .55)): k.hang(x, y - .015, z, round(n * 1.2), w, (.10, .28), (.9, 1.15, .6))
    for y, z, n in ((12.6, .95, 8), (9.4, .62, 6)): [k.hang(-4.53 if z > .9 else -6.8, y + rnd.uniform(-.5, .5), z, 1, .01, (.08, .25), (.9, 1.15, .6)) for _ in range(n)]
    for a, b, n in (((-8.3, 11.3, 1.0), (-7.4, 11.95, .92), 7), ((-5.4, 13.1, 1.5), (-4.4, 12.7, .98), 7), ((-8.5, 12.4, 1.05), (-7.1, 13.0, 1.0), 9)):  # lianas from tree to tower
        q = k.sag(a, b, .12, n * 2); tube(k, q, .006, 'bark', (.6, .6, .4), 1., 5); [k.hang(*p, 1, .01, (.05, .16), (.9, 1.15, .6)) for p in q[1:-1]]
    lilies(k, 60, (-8.35, -6.8, 9.95, 10.9), .13)
    # Boulders and stones, then everything green.
    k.scatter(30, (-9, -3, 13.4, 14), BIG, (.18, .4), (.06, .18), .6, (.62, .66, .56), ways, 1.4); k.scatter(26, (-9, -8.3, 9, 14), BIG, (.18, .38), (.06, .16), .6, (.62, .66, .56), ways, 1.4); k.scatter(12, (-5.1, -3.1, 9.05, 9.95), BIG, (.18, .36), (.05, .14), .8, (.62, .66, .54), ways); k.scatter(40, (-8.5, -6.8, 9.9, 10.95), MID, (.07, .16), (.02, .06), .7, (.5, .56, .46), ways, 2.)
    k.scatter(140, (-9, -3, 9.1, 13.7), MID, (.06, .15), (.015, .05), .8, (.66, .68, .56), ways); k.scatter(420, (-9, -3, 9.05, 13.8), SMALL, (.018, .06), (.004, .018), .9, (.7, .68, .56), [(p, w - .08) for p, w in ways])
    g = lambda kind, n, where, size, **o: k.strew(kind, n, where, size, clear=ways, **o); A = (-9, -3, 9.1, 13.95)
    g('fern_a', 72, A, (.07, .17), hue=LEAF, on='moss', steep=1.6); g('fern_b', 52, A, (.06, .14), hue=(.9, 1.3, .6), on='moss', steep=1.6); g('anth_a', 32, A, (.08, .17), hue=(.8, 1.2, .6)); g('anth_b', 24, A, (.07, .15), hue=(.8, 1.2, .6)); g('cala', 26, A, (.05, .1)); g('peri', 36, A, (.03, .06), on='moss', gap=.03); g('nettle', 32, A, (.05, .1), on='moss'); g('weed', 40, A, (.03, .06), gap=.03); g('moss', 44, A, (.02, .05), on='moss', gap=.03, steep=3.); g('shrub', 30, (-9, -3, 13.3, 13.95), (.12, .24), steep=2.); g('shrub', 16, (-9, -8.35, 9.1, 13.9), (.12, .22), steep=2.); g('shrub', 9, (-5.1, -3.1, 9.05, 10), (.1, .2))
    k.strew('fern_a', 24, (-8.45, -6.7, 9.85, 11.), (.05, .11), clear=[(CAUSE, .16), (FLIGHTS[0][:2], .22)], hue=LEAF, wet=True)
def n_(x, y): return noise(x, y, 77)
SHOTS = {
    'whole': ((-4.6, 7.9, 1.55), (-6.3, 12.0, .55), 62), 'arrive': ((-5.3, 8.6, .32), (-6.4, 11.6, .55), 62), 'mask': ((-6.5, 10.0, .5), (-8.4, 10.6, .55), 60), 'causeway': ((-6.6, 10.38, .33), (-8.4, 10.5, .4), 60),
    'court': ((-3.35, 10.4, .55), (-4.1, 12.2, .5), 66), 'high': ((-3.6, 12.52, 1.12), (-7., 12.4, .95), 66), 'aqueduct': ((-7.05, 12.42, 1.1), (-7.7, 9.6, .5), 66), 'crypt': ((-5.0, 13.21, .56), (-6.6, 13.3, .5), 70), 'under': ((-3.7, 11.75, .42), (-3.75, 13.0, .42), 70), 'heads': ((-6.3, 9.95, .5), (-5.6, 10.9, .42), 50), 'top': ((-5.4, 12.0, 1.6), (-6.5, 13.4, 1.25), 60), 'mouth': ((-8.66, 11.3, .4), (-8.5, 12.2, .5), 75), 'colossus': ((-4.95, 10.15, .42), (-4.0, 9.5, .4), 60), 'west': ((-7.9, 11.3, .75), (-7.9, 13.4, .5), 70)}
