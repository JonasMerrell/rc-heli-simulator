"""Things found in a garden, at their real size: boards, split logs, bricks, slabs, pots, a hose, a wheelbarrow, a bench, vegetables, grass."""
import math
import numpy as np
from frame import *
from regions.village import rot, tube
END, TERRA, RAW, GREY, LEAVES = 'paint:garden24_end', 'paint:garden24_terra', 'raw_plank_wall', 'rough_wood', 'dry_decay_leaves'
V = lambda *a: np.array(a, float)
# Where one board, brick or slab lies in the pictures: (from, to) as parts of the picture.
PLANKS = [(.04, .11), (.12, .185), (.195, .262), (.27, .342), (.35, .418), (.426, .495), (.503, .572), (.58, .648), (.656, .724), (.732, .80), (.808, .88), (.888, .955)]
RAWS = [(.026, .073), (.08, .125), (.132, .175), (.183, .23), (.296, .342), (.4, .448), (.555, .602), (.61, .655), (.665, .705), (.763, .807), (.865, .912), (.92, .966)]
BRICKS = [(.02, .215, .102, .165), (.35, .56, .102, .165), (.69, .88, .102, .165), (.35, .56, .273, .335), (.69, .88, .273, .335), (.02, .21, .44, .5), (.345, .55, .44, .5), (.69, .88, .44, .5), (.02, .21, .605, .67), (.69, .88, .605, .67), (.02, .21, .773, .833), (.345, .545, .773, .833), (.69, .88, .773, .833)]

def strip(k, mat, P, Q, u, v, tint, hit=None):
    """A band between two lines of points; u runs along them, v = (at P, at Q)."""
    n = len(P); k.put(mat, np.concatenate([P, Q]), [t for i in range(n - 1) for t in ([i, i + 1, n + i + 1], [i, n + i + 1, n + i])], [(a, v[0]) for a in u] + [(a, v[1]) for a in u], tint, hit)
def grain(k, mat, L, wide):
    """Where a board L long gets its picture: a function of (metres along, 0..1 across) -> spot."""
    r = k.rnd
    if mat == GREY: a, b = r.uniform(0, 1, 2); return lambda s, c: (a + c * wide / .5, b + s / .5)
    if mat == RAW: c0, c1 = RAWS[r.integers(len(RAWS))]; a = r.uniform(0, 1); return lambda s, c: (a + s / 2., 1 - mix(c0, c1, c))
    if mat == 'plank': c0, c1 = PLANKS[r.integers(len(PLANKS))]; a = r.uniform(0, 1); return lambda s, c: (a + s / 1.8, 1 - mix(c0, c1, c))
    a, b = r.uniform(0, 1, 2); return lambda s, c: (a + s / .5, b + c * wide / .5)
def board(k, a, b, half, th=.022, mat='plank', tint=(1, 1, 1), hit='deck', lat=0., step=.13, up=None):
    """A sawn board from a to b (the middle of its upper face at both ends), half its half width. up: which way its broad face looks."""
    a, b = V(*a), V(*b); d = b - a; L = np.linalg.norm(d); d /= L; up = V(0, 0, 1) if up is None else V(*up); o = np.cross(up, d); o /= np.linalg.norm(o); n = np.cross(d, o); n = n * math.cos(lat) + o * math.sin(lat); o = np.cross(n, d); N = max(1, round(L / step)); s = np.linspace(0, L, N + 1); g = grain(k, mat, L, half * 2); t = np.array(tint) * k.rnd.uniform(.8, 1.12); w = (o * half, n * -th); e = half * .06; g2 = grain(k, mat, L, th)
    def face(p, q, c0, c1, m, g, dark=1.): A, B = a + p + np.outer(s, d), a + q + np.outer(s, d); f = [g(x, c0) for x in s] + [g(x, c1) for x in s]; k.put(m, np.concatenate([A, B]), [z for i in range(N) for z in ([i, i + 1, N + i + 2], [i, N + i + 2, N + i + 1])], f, t * dark, hit)
    face(-w[0], w[0], 0, 1, mat, g); face(w[0] + w[1], -w[0] + w[1], 0, 1, mat, g, .8); face(w[0], w[0] + w[1], 0, 1, mat, g2, .9); face(-w[0] + w[1], -w[0], 0, 1, mat, g2, .9)
    for p, sg in ((a, 1), (b, -1)): q = [p - w[0], p + w[0], p + w[0] + w[1], p - w[0] + w[1]]; k.put(END, q, [[0, 1, 2], [0, 2, 3]] if sg > 0 else [[0, 2, 1], [0, 3, 2]], [(.3, .7), (.3 + half * 2 / .3, .7), (.3 + half * 2 / .3, .7 - th / .3), (.3, .7 - th / .3)], t * .8, hit)
def section(r, kind, roll, rnd):
    """Outline of a log: points round its heart and, for each edge, whether it is bark."""
    n = {'round': 11 if r < .1 else 26, 'half': 7, 'quarter': 5, 'slab': 5}[kind]; span = {'round': 2 * PI, 'half': PI, 'quarter': PI * rnd.uniform(.42, .62), 'slab': PI * .8}[kind]; w = np.linspace(0, span, n, endpoint=kind != 'round'); R = r * (1 + rnd.uniform(-.05, .05, n)); p = np.stack([np.cos(w) * R, np.sin(w) * R], 1); bark = [True] * (n if kind == 'round' else n - 1)
    if kind != 'round': p = np.concatenate([p, [[rnd.uniform(-.1, .1) * r, rnd.uniform(.0, .12) * r]]]); bark += [False, False]
    m = np.zeros(2) if kind == 'round' else p.mean(0); a = roll - (0 if kind == 'round' else math.atan2(-m[1], -m[0])) ; c, s = math.cos(a), math.sin(a); return (p - m * .6) @ np.array([[c, s], [-s, c]]), bark, (-m * .6) @ np.array([[c, s], [-s, c]])
def log(k, c, d, L, r, kind='quarter', roll=0., tint=(1, 1, 1), hit='solid', bark=(1.9, 1.95, 2.)):
    """A piece of firewood round c along d. roll turns it: 0 has the split faces looking to its side, PI / 2 up."""
    d = V(*d) / np.linalg.norm(d); x = np.cross([0, 0, 1.], d); x /= np.linalg.norm(x); z = np.cross(d, x); p, bk, h = section(r, kind, roll, k.rnd); m = len(p); c = V(*c); t = np.array(tint) * k.rnd.uniform(.72, 1.12); N = max(2, round(L / .1)); s = np.linspace(-L / 2, L / 2, N + 1); skew = k.rnd.uniform(-.01, .01, 2); P = c + np.einsum('ij,kj->kij', p[:, :1] * 0 + p[:, 0:1], [x]).reshape(m, 3) + p[:, 1:2] * z
    q = k.rnd.uniform(0, 1); arc = 0.
    for i in range(m):
        j = (i + 1) % m; e = np.linalg.norm(p[j] - p[i]); A, B = P[i] + np.outer(s, d), P[j] + np.outer(s, d)
        if bk[i]: f = [(q + arc / .3, x_ / .3) for x_ in s] + [(q + (arc + e) / .3, x_ / .3) for x_ in s]; mat, tt = 'bark', np.array(bark) * t
        else: g = grain(k, RAW, L, e); f = [g(x_, 0) for x_ in s] + [g(x_, 1) for x_ in s]; mat, tt = RAW, t * V(.95, .92, .86)
        k.put(mat, np.concatenate([A, B]), [w for a in range(N) for w in ([a, N + a + 2, a + 1], [a, N + a + 1, N + a + 2])], f, tt, hit); arc += e
    for sg in (-1, 1): E = P + d * L / 2 * sg; k.put(END, np.concatenate([[c + p.mean(0)[0] * x + p.mean(0)[1] * z + d * L / 2 * sg], E]), [[0, 1 + i, 1 + (i + 1) % m][::-sg] for i in range(m)], [(.5 + (v[0] - h[0]) / .24, .5 + (v[1] - h[1]) / .24) for v in np.concatenate([[p.mean(0)], p])], t * 1.05, hit)
    return p[:, 1].min(), p[:, 1].max()
class Heap:
    """Throws logs on the ground: each comes to rest on what lies under it."""
    def __init__(h, k): h.k, h.H = k, k.w.h.copy()
    def at(h, x, y): return h.H[int(np.clip(round((y - Y0_) / CELL), 0, h.H.shape[0] - 1)), int(np.clip(round((x - X0_) / CELL), 0, h.H.shape[1] - 1))]
    def drop(h, x, y, yaw, L, r, kind, roll, tint=(1, 1, 1), sink=.012, top=None, hit='solid', most=.5):
        d = V(math.cos(yaw), math.sin(yaw)); s = np.linspace(-.42, .42, 7) * L; z = np.array([max(h.at(x + a * d[0] - b * d[1], y + a * d[1] + b * d[0]) for b in (-r * .5, 0, r * .5)) for a in s]); slope = np.polyfit(s, z, 1)[0]; slope = float(np.clip(slope, -.6, .6)); base = max(z - slope * s) if top is None else None
        if top is None and ((base + slope * s - z < .035).sum() < 3 or base > most or abs(slope) > .55): return False
        st = h.k.rnd.bit_generator.state; p, _, _ = section(r, kind, roll, h.k.rnd); h.k.rnd.bit_generator.state = st; lo, hi = p[:, 1].min(), p[:, 1].max(); c = (base - lo - sink) if top is None else top - hi
        log(h.k, (x, y, c), (d[0], d[1], slope), L, r, kind, roll, tint, hit)
        for a in np.linspace(-L / 2, L / 2, int(L / .01)):
            for b in np.arange(p[:, 0].min() * .8, p[:, 0].max() * .8, .01):
                i, j = int(round((x + a * d[0] - b * d[1] - X0_) / CELL)), int(round((y + a * d[1] + b * d[0] - Y0_) / CELL))
                if 0 <= j < h.H.shape[0] and 0 <= i < h.H.shape[1]: e = abs(b) / max(abs(p[:, 0]).max(), 1e-6); h.H[j, i] = max(h.H[j, i], c + slope * a + hi * (1 - .5 * e * e))
        return True
import frame as C
X0_, Y0_, CELL = C.X0, C.Y0, C.CELL

def brick(k, c, yaw=0., half=(.105, .05, .0325), tint=(1, 1, 1), hit='solid', pitch=0., roll=0.):
    """One brick, 21 x 10 x 6.5 cm, with the face of a real one on every side."""
    R = rot(yaw, pitch, roll); r = k.rnd; t = np.array(tint) * V(.72, .74, .74) * r.uniform(.62, 1.12); h = V(*half); W, T, U = [], [], []
    for ax in range(3):
        for sg in (-1, 1):
            a, b = [(1, 2), (0, 2), (0, 1)][ax]; q = np.zeros((4, 3)); q[:, ax] = sg; q[:, a] = (-1, 1, 1, -1); q[:, b] = (-1, -1, 1, 1); u0, u1, v0, v1 = BRICKS[r.integers(len(BRICKS))]; f = [0, 1, 2, 3]; e1, e2 = np.eye(3)[a], np.eye(3)[b]; n = len(W) * 4; T += [[n, n + 1, n + 2], [n, n + 2, n + 3]] if np.cross(e1, e2)[ax] * sg > 0 else [[n, n + 2, n + 1], [n, n + 3, n + 2]]; u1 = u0 + (u1 - u0) * (.48 if ax == 0 else 1); W.append(q * h * (1 + r.uniform(-.02, .02, (4, 3)))); U += [(u0, 1 - v1), (u1, 1 - v1), (u1, 1 - v0), (u0, 1 - v0)]
    k.put('large_red_bricks', np.concatenate(W) @ R.T + V(*c), T, U, t, hit)
def slab(k, x, y, z, half=(.22, .22), th=.04, yaw=0., tilt=(0., 0.), tint=(1, 1, 1), hit='solid'):
    """A paving slab; z is its upper face. It has a rim of its own and worn corners."""
    r = k.rnd; R = rot(yaw, *tilt); a, b = half; u0, v0 = .25 * r.integers(4) + .024, .252 * r.integers(4) + .024; N = 4; t = np.array(tint) * V(1.3, 1.36, 1.6) * r.uniform(.8, 1.12); e = .007; P = np.array([(i / N * 2 - 1, j / N * 2 - 1) for j in range(N + 1) for i in range(N + 1)]); w = P * (a - e, b - e); Vt = np.c_[w, np.where(np.abs(P).max(1) > .99, 0, r.uniform(-.0012, .0012, len(P)))]; U = [(u0 + (p[0] + 1) / 2 * .2, 1 - v0 - (1 - p[1]) / 2 * .2) for p in P]
    T = [q for j in range(N) for i in range(N) for o in (j * (N + 1) + i,) for q in ([o, o + 1, o + N + 2], [o, o + N + 2, o + N + 1])]; rim = [i for i in range(N + 1)] + [N + (N + 1) * j for j in range(1, N + 1)] + [(N + 1) * N + i for i in range(N - 1, -1, -1)] + [(N + 1) * j for j in range(N - 1, 0, -1)]; m = len(rim); base = len(Vt); lo = []
    for dz, g in ((-e, 1.), (-th, 1.)): lo.append(np.c_[P[rim] * (a, b), np.full(m, dz)]); U += [(u0 + .02 + .16 * (i / m), 1 - v0 - .02 + dz * .5) for i in range(m)]
    Vt = np.concatenate([Vt, *lo]); rr = [rim, [base + i for i in range(m)], [base + m + i for i in range(m)]]
    for A, B in zip(rr, rr[1:]): T += [q for i in range(m) for j in ((i + 1) % m,) for q in ([A[i], B[i], B[j]], [A[i], B[j], A[j]])]
    k.put('precast_stone_paving', Vt @ R.T + V(x, y, z), T, U, t, hit)
def lathe(k, c, prof, R, mat, n=22, tint=(1, 1, 1), hit=None, m=.4, keep=None, loop=True):
    """Turns an outline of (radius, height) points round an axis; R turns the whole. keep(angle, height): what is not broken off."""
    prof = list(prof) + ([prof[0]] if loop else []); P, U = [], []; L = np.r_[0, np.cumsum([math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(prof, prof[1:])])]; rmax = max(p[0] for p in prof); o = k.rnd.uniform(0, 1, 2)
    for (r, h), l in zip(prof, L):
        for i in range(n + 1): w = i / n * 2 * PI; P.append((r * math.cos(w), r * math.sin(w), h)); U.append((o[0] + i / n * max(1, round(2 * PI * rmax / m)), o[1] + l / m))
    T = [t for j in range(len(prof) - 1) for i in range(n) for q in (j * (n + 1) + i,) for t in ([q, q + 1, q + n + 2], [q, q + n + 2, q + n + 1])]
    if keep: T = [t for t in T if all(keep(math.atan2(P[a][1], P[a][0]), P[a][2]) for a in t)]
    k.put(mat, np.array(P) @ np.array(R).T + V(*c), T, U, tint, hit)
def potshape(r, h, t=.012, foot=.68, hole=False):
    """Outline of a flower pot r wide at its mouth and h high."""
    f = r * foot; out = [(f, 0), (mix(f, r * .93, .78), h * .8), (r * .945, h * .82), (r, h * .83), (r, h * .985), (r - t * .4, h), (r - t, h * .985), (r * .93 - t, h * .8), (f - t, t if not hole else 0)]; return out if hole else [(.0005, 0)] + out + [(.0005, t)]
def pot(k, x, y, z, r, h, yaw=0., lie=False, tint=(1, 1, 1), hit='solid', soil=True, **q):
    """A terracotta pot, standing or lying with its mouth towards yaw."""
    R = rot(yaw) @ np.array([[0, 0, 1.], [0, 1, 0], [-1, 0, 0]]) if lie else rot(yaw); tl = math.atan2(r * .32, h) if lie else 0; R = rot(yaw) @ rot(0, 0, tl * .9) @ rot(-yaw) @ R if lie else R; lathe(k, (x, y, z), potshape(r, h), R, TERRA, 24, tint, hit, loop=False, **q)
    if soil and not lie: k.pad_ = None; n = 12; k.put('brown_mud_dry', [(x, y, z + h * .9)] + [(x + r * .88 * math.cos(i / n * 2 * PI), y + r * .88 * math.sin(i / n * 2 * PI), z + h * .87) for i in range(n)], [[0, 1 + i, 1 + (i + 1) % n] for i in range(n)], [(.5, .5)] + [(.5 + .2 * math.cos(i / n * 2 * PI), .5 + .2 * math.sin(i / n * 2 * PI)) for i in range(n)], (.6, .75, 1.))
def pipe(k, a, b, r, th=.006, mat='rust', tint=(1, 1, 1), n=20):
    """A drain pipe, open at both ends, to drive through. a and b are on the floor inside."""
    a, b = V(*a), V(*b); d = b - a; L = np.linalg.norm(d); z = d / L; x = np.cross([0, 0, 1.], z); x /= np.linalg.norm(x); y = np.cross(z, x); R = np.stack([x, y, z], 1); M = max(2, round(L / .12)); o = [(r + th, L * i / M) for i in range(M + 1)] + [(r, L * (M - i) / M) for i in range(M + 1)]; lathe(k, a + V(0, 0, r), o, R, mat, n, tint, 'deck')
def grass(k, n, box, L=(.02, .045), per=9, wide=.003, spread=.018, tone=(1.35, 1.1, .75), lean=.6, clear=.1, on=None, steep=1.4, dry=.12):
    """Tufts of single blades."""
    r = k.rnd; P, T, U, c = [], [], [], []; done = 0
    for _ in range(n * 10):
        if done >= n: break
        x, y = r.uniform(*box[:2]), r.uniform(*box[2:])
        if k.at('steep', x, y) > steep or k.at('trunk', x, y) < C.TRUNK_W - .15 + clear + r.uniform(0, .1) or k.at('level', x, y) > k.at('h', x, y) or (on and r.random() > k.at(on, x, y)): continue
        done += 1; g = k.ground(x, y) - .003; q = np.array(tone) * r.uniform(.6, 1.35) if r.random() > dry else V(3.6, 1.35, 1.3) * r.uniform(.7, 1.1); l0 = r.uniform(*L)
        for _ in range(per): w, e = r.uniform(0, 2 * PI, 2); l = l0 * r.uniform(.5, 1.15); b = V(x + spread * r.uniform(-1, 1), y + spread * r.uniform(-1, 1), g); s = V(math.cos(w), math.sin(w), 0) * wide / 2; m = len(P); P += [b - s, b + s, b + V(math.cos(e) * lean * l * r.uniform(.2, 1), math.sin(e) * lean * l * r.uniform(.2, 1), l)]; T.append([m, m + 1, m + 2]); U += [(0, 0)] * 3; q_ = q * r.uniform(.75, 1.3); c += [q_ * .6, q_ * .6, q_ * 1.25]
    if P: k.put('white', P, T, U, np.array(c) * GREEN_)
GREEN_ = V(.08, .2, .07) / .7  # what a tint of 'green' is on 'white', which has room for brighter ones
def leaf(k, p, d, up, L, w, mat, tint, cup=.25, far=.74, tip=.4):
    """One leaf from p along d: six corners, folded along its rib."""
    d = V(*d) / np.linalg.norm(d); s = np.cross(up, d); s /= max(np.linalg.norm(s), 1e-6); n = np.cross(d, s); p = V(*p); P = [p, p + d * L * .45 - n * L * .02, p + d * L + n * L * cup * -.4, p + d * L * .32 + s * w / 2 + n * w * cup, p + d * L * far + s * w * tip + n * w * cup * .6, p + d * L * .32 - s * w / 2 + n * w * cup, p + d * L * far - s * w * tip + n * w * cup * .6]; t = np.array(tint, float) * (GREEN_ if mat == 'green' else 1); k.put('white' if mat == 'green' else mat, P, [[0, 3, 1], [3, 4, 1], [4, 2, 1], [0, 1, 5], [5, 1, 6], [6, 1, 2]], [(0, 0)] * 7, np.array([t * .8, t * .9, t, t * 1.1, t * 1.1, t * 1.1, t * 1.1]))
def fallen(k, n, box, size=(.03, .07), clear=0., tones=((.32, .16, .06), (.42, .25, .08), (.22, .1, .05), (.5, .36, .1), (.28, .2, .11)), on=None):
    """Single dead leaves on whatever lies there."""
    r = k.rnd; i = 0
    for _ in range(n * 8):
        if i >= n: break
        x, y = r.uniform(*box[:2]), r.uniform(*box[2:])
        if k.at('trunk', x, y) < clear or (on and r.random() > k.at(on, x, y)) or k.at('steep', x, y) > 1.2 or k.at('level', x, y) > k.at('h', x, y): continue
        i += 1; w = r.uniform(0, 2 * PI); l = r.uniform(*size); leaf(k, (x, y, k.ground(x, y) + r.uniform(.003, .009)), (math.cos(w), math.sin(w), r.uniform(-.08, .15)), (r.uniform(-.3, .3), r.uniform(-.3, .3), 1), l, l * r.uniform(.5, .75), 'white', np.array(tones[r.integers(len(tones))]) * r.uniform(.5, 1.1), r.uniform(-.2, .25))
def lettuce(k, x, y, r=.11, tone=(2.6, 2.3, 1.), n=22, red=0.):
    g = k.ground(x, y); q = k.rnd
    for i in range(n): f = i / n; w = i * 2.4 + q.uniform(-.2, .2); e = mix(1.25, .12, f) + q.uniform(-.1, .1); d = V(math.cos(w) * math.cos(e), math.sin(w) * math.cos(e), math.sin(e)); l = r * mix(.55, 1.1, f) * q.uniform(.85, 1.1); t = mix(np.array(tone) * 1.25, np.array(tone) * .8, f) * q.uniform(.85, 1.15); leaf(k, (x + d[0] * .008, y + d[1] * .008, g + .004), d, (0, 0, 1), l * .9, l * 1.05, 'green', mix(t, V(2.6, .45, .8), red * q.uniform(.4, .9)), .3, .92, .36)
def leek(k, x, y, h=.3):
    g = k.ground(x, y); q = k.rnd; k.rod((x, y, g - .01), (x, y, g + h * .3), .009, 'white', .01, 7, (.75, .85, .5)); a = q.uniform(0, PI)
    for i in range(9): sg = (-1) ** i; d = V(math.cos(a) * sg * (.25 + .05 * i), math.sin(a) * sg * (.25 + .05 * i), 1.1 - .1 * i); p = V(x, y, g + h * (.24 + .02 * i)); l = h * q.uniform(.5, .8); m = p + d / np.linalg.norm(d) * l; leaf(k, p, d, (math.cos(a), math.sin(a), 0), l, .017, 'green', V(1.1, 1.05, 1.5) * q.uniform(.7, 1.1), .12)
def flowers(k, x, y, r, n, h=.03, tint=(1., .5, .75), petal=.007, g=None, heart=(1.2, .9, .2)):
    """A cushion of small flowers."""
    q = k.rnd
    for _ in range(n):
        w, e = q.uniform(0, 2 * PI), r * math.sqrt(q.uniform(0, 1)); a, b = x + e * math.cos(w), y + e * math.sin(w); z = (k.ground(a, b) if g is None else g) + h * q.uniform(.75, 1.15) * (1 - .45 * (e / r) ** 2); s = petal * q.uniform(.7, 1.2); o = q.uniform(0, 6); tx, ty = q.uniform(-.35, .35, 2); P = [(a, b, z)] + [(a + s * m * math.cos(o + i * PI / 5), b + s * m * math.sin(o + i * PI / 5), z + s * m * (tx * math.cos(o + i * PI / 5) + ty * math.sin(o + i * PI / 5)) + s * .15) for i in range(10) for m in (1 if i % 2 == 0 else .5,)]; t = np.array(tint) * q.uniform(.75, 1.2); k.put('white', P, [[0, 1 + i, 1 + (i + 1) % 10] for i in range(10)], [(0, 0)] * 11, np.array([np.array(heart)] + [t * 1.3] * 10))
def hose(k, pts, r=.0095, tint=(1.4, 1.25, .9), lift=0.): P = curve(pts, 5); tube(k, [(p[0], p[1], (k.ground(p[0], p[1]) + r * .7 if len(p) < 3 or p[2] is None else p[2]) + lift) for p in P], r, r, 'green', 7, tint, 'solid', bumps=0.)
def bench(k, x, y, z, L=1.35, tint=(1.5, 1.45, 1.35)):
    """A slatted bench, its seat 43 cm up. The truck fits under it lengthways."""
    H, D = .43, .46
    for i in range(6): a = y - D / 2 + .04 + i * D / 6.1; zz = z + H - .012 * math.sin(i / 5 * PI); board(k, (x - L / 2, a, zz), (x + L / 2, a, zz), .031, .02, GREY, tint, None)
    for i in range(5): zz = z + H + .1 + i * .085; board(k, (x - L / 2, y + D / 2 + .01 + .022 * i, zz), (x + L / 2, y + D / 2 + .01 + .022 * i, zz), .032, .018, GREY, tint, None, up=(0, -1, .25))
    for s in (-1, 1):
        e = x + s * (L / 2 - .09)
        for b, top in ((-D / 2 + .03, .62), (D / 2 - .01, .97)): q = V(e, y + b, z); k.rod(q - V(0, 0, .01), q + V(0, (.11 if top > .8 else 0), top), .001, 'none', None, 4) if 0 else board(k, q, q + V(0, (.11 if top > .8 else 0), top), .026, .045, GREY, tint, None, up=(1, 0, 0)); k.box(q + V(-.02, 0, .2), (.03, .03, .2), 'none', hit='solid')
        board(k, (e - .02, y - D / 2 - .03, z + .64), (e - .02, y + D / 2 + .04, z + .635), .032, .024, GREY, tint, None); board(k, (e, y - D / 2, z + H - .03), (e, y + D / 2, z + H - .03), .02, .05, GREY, tint, None)
    k.box((x, y, z + H - .02), (L / 2, D / 2, .035), 'none', hit='deck'); k.box((x, y + D / 2 + .05, z + H + .27), (L / 2, .05, .27), 'none', hit='deck')
def barrow(k, x, y, z, yaw, fill=.53):
    """A wheelbarrow, wheel towards yaw's +y, level enough to drive through: its load is `fill` above z."""
    R = rot(yaw); P = lambda a, b, c: tuple(R @ V(a, b, c) + V(x, y, z)); GREEN = (.9, .62, .55)
    a0, b0, a1, b1, t, u = .20, .26, .30, .43, .33, .56; N = 24; ring = lambda a, b, c, e=0.: [P((a + e) * np.sign(math.cos(w)) * abs(math.cos(w)) ** .45, (b + e) * np.sign(math.sin(w)) * abs(math.sin(w)) ** .45, c) for w in np.linspace(0, 2 * PI, N + 1)]
    rings = [ring(a0, b0, t), ring(mix(a0, a1, .5), mix(b0, b1, .5), mix(t, u, .5)), ring(a1, b1, u), ring(a1 + .008, b1 + .008, u - .004), ring(mix(a0, a1, .5) + .003, mix(b0, b1, .5) + .003, mix(t, u, .5)), ring(a0 + .003, b0 + .003, t - .003)]
    for A, B in zip(rings, rings[1:]): strip(k, 'green', A, B, np.zeros(N + 1), (0, 1), GREEN)
    k.put('green', [P(0, 0, t - .003)] + rings[-1][:-1], [[0, 1 + (i + 1) % N, 1 + i] for i in range(N)], [(0, 0)] * (N + 1), GREEN); tube(k, ring(a1 + .004, b1 + .004, u), .006, .006, 'steel', 6, (.6, .6, .6), bumps=0.)
    r = k.rnd; V_, U, T = [P(0, 0, fill)], [(.5, .5)], []; M = 6
    for j in range(1, M + 1):
        f = j / M; e = (fill - t) / (u - t); q = ring(mix(a0, a1, e) * .985 * f, mix(b0, b1, e) * .985 * f, fill); V_ += [V(*p) + V(0, 0, r.uniform(-.006, .006) - .004 * f) for p in q[:-1]]; U += [(.5 + (p[0] - x) * 1.1, .5 + (p[1] - y) * 1.1) for p in q[:-1]]
    T += [[0, 1 + i, 1 + (i + 1) % N] for i in range(N)] + [t for j in range(M - 1) for i in range(N) for p, q in ((1 + j * N + i, 1 + j * N + (i + 1) % N),) for t in ([p, p + N, q + N], [p, q + N, q])]; k.put(LEAVES, V_, T, U, (1.2, 1.2, 1.2)); k.box(P(0, 0, (fill + t) / 2), (a1 * .97, b1 * .97, (fill - t) / 2), 'none', yaw, hit='deck')
    for s in (-1, 1):
        tube(k, [P(s * .05, .78, .19), P(s * .11, .5, .27), P(s * .2, .1, .318), P(s * .25, -.3, .32), P(s * .29, -.55, .4), P(s * .3, -.8, .47), P(s * .3, -.95, .475)], .013, .013, 'steel', 8, (.55, .55, .55), None, bumps=0.); tube(k, [P(s * .3, -.82, .4745), P(s * .3, -.96, .475)], .018, .018, 'black', 8, (1, 1, 1), bumps=0.)
        tube(k, [P(s * .24, -.05, .32), P(s * .235, -.18, .17), P(s * .23, -.3, .012), P(s * .23, -.42, .012), P(s * .245, -.38, .32)], .012, .012, 'steel', 7, (.55, .55, .55), 'solid', bumps=0.); k.rod(P(s * .055, .8, .19), P(s * .09, .42, .33), .009, 'steel', None, 6, (.5, .5, .5))
    k.rod(P(-.235, -.36, .012), P(.235, -.36, .012), .01, 'steel', None, 6, (.5, .5, .5)); A = R @ np.array([[0, 0, 1.], [1, 0, 0], [0, 1, 0]]); lathe(k, P(-.045, .78, .195), [(.12, 0), (.165, .004), (.186, .02), (.19, .045), (.186, .07), (.165, .086), (.12, .09)], A, 'black', 24, (1.6, 1.6, 1.6), 'solid'); lathe(k, P(-.03, .78, .195), [(.03, 0), (.12, .01), (.122, .05), (.03, .06)], A, 'red', 20, (1, 1, 1)); k.rod(P(-.075, .78, .195), P(.075, .78, .195), .009, 'steel', None, 8)
