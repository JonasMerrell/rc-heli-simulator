"""Bog and pine forest: a brook that ends in a swamp, a giant hollow trunk to drive through, a tree that stands on its
roots over the trail, tree houses with hanging bridges, a rut field and a camp."""
import math
import numpy as np
import frame as C
from frame import *
from regions.village import *
from regions.village import dome, rot, keep_free, cling, join

NAME, BOUNDS = 'forest', (-3.5, 3., 0., 4.)
BROOK = curve([(-1.72, 4.35, -.016), (-1.9, 3.95, -.02), (-1.88, 3.6, -.021), (-2.12, 3.25, -.022), (-2.18, 2.88, -.023), (-1.9, 2.52, -.024), (-1.62, 2.22, -.025), (-1.7, 1.9, -.026), (-1.84, 1.62, -.027), (-1.98, 1.25, -.029), (-2.1, .85, -.03)], 6)
SWAMP = (-2.15, .56, 1.12, .46)
LOG = (np.array((-.15, .56, .185)), np.array((1.15, .86, .185))); RO, RI = .212, .165
LOGLINE = [tuple(LOG[0] + (LOG[1] - LOG[0]) * f - [0, 0, .163]) for f in (-.12, 0, .25, .5, .75, 1, 1.12)]
GIANT = curve([(2.86, 1.42, .03), (2.72, 1.22, .025), (2.42, 1.14, .02), (2.05, 1.06, .02), (1.68, .982, .02)], 5)[:-1] + LOGLINE[::-1] + curve([(-.5, .48, .025), (-.77, .53, .03), (-.96, .74, .03), (-1.0, 1.04, .03), (-1.0, 1.32, .025)], 5)
TOPW = [(-.66, 1.18, .05), (.1, .65, .41)]; TOPE = [(1.03, .88, .412), (1.8, 1.34, .045)]; TOPM = [(.1, .65, .41), (.3, .665, .412), (.6, .74, .412), (1.03, .88, .412)]
RUTS = curve([(2.62, .9, .0), (2.42, .6, -.015), (2.0, .4, -.02), (1.5, .36, -.015), (1.0, .4, .0), (.5, .27, .01), (.0, .185, .02), (-.35, .19, .025), (-.65, .3, .03), (-.86, .54, .03)], 6)
RUTS2 = curve([(2.9, .3, .02), (2.5, .42, -.015), (2.1, .62, -.02), (1.7, .55, -.015), (1.3, .2, .01)], 6)
CORD = curve([(-1.2, 1.38, .025), (-1.3, 1.1, .035), (-1.56, .82, .04), (-2.0, .66, .035), (-2.5, .66, .035), (-3.0, .8, .035), (-3.4, .9, .025)], 5)
BOG = curve([(-.8, .66, .03), (-1.0, .4, .01), (-1.4, .26, -.05), (-1.9, .24, -.07), (-2.4, .28, -.07), (-2.85, .36, -.04), (-3.15, .56, .01), (-3.35, .84, .025)], 5)
BANK = curve([(-1.92, 4.02, -.05), (-1.62, 3.72, .02), (-1.52, 3.36, .04), (-1.62, 3.0, .04), (-1.76, 2.72, .0), (-1.98, 2.5, -.058), (-2.18, 2.32, -.01), (-2.38, 2.14, .03), (-2.62, 1.9, .02)], 5)
ROOTS = curve([(-3.12, 2.02, .03), (-3.1, 2.4, .05), (-2.9, 2.78, .06), (-2.74, 3.12, .06), (-2.66, 3.5, .05), (-2.36, 3.8, .03), (-1.95, 4.0, -.045)], 5)
TREE = (-2.76, 3.1)
PA, PB, PC = (.72, 2.78, .33, .26, .5), (-1.04, 2.74, .31, .28, .46), (1.82, 3.5, .23, .21, .55)
RA = [(2.05, 2.72, .045), (1.05, 2.76, .5)]; AB = ((.39, 2.74, .5), (-.73, 2.78, .46)); RB = [(-1.08, 2.48, .46), (-.94, 1.5, .03)]; RC = [(.93, 2.94, .5), (1.62, 3.44, .55)]
RD = [(2.03, 3.44, .55), (2.56, 3.17, .25)]; HILL = curve([(2.56, 3.17, .243), (2.68, 3.11, .185), (2.8, 3.05, .12), (2.94, 2.98, .045)], 5)
TOWN = curve([(-.22, 3.72, .03), (.25, 3.66, .045), (.75, 3.56, .06), (1.2, 3.2, .055), (1.75, 3.05, .05), (2.2, 2.88, .05), (2.5, 2.72, .045), (2.76, 2.74, .045), (2.98, 2.93, .04)], 5)
WOOD = curve([(-.45, 2.3, .03), (-.12, 2.2, .05), (.3, 2.32, .1), (.72, 2.42, .12), (1.1, 2.3, .09), (1.45, 2.05, .05), (1.75, 1.76, .03)], 5)

TRAILS = {
    'giant_trunk': dict(p=GIANT, w=.12),
    'over_the_trunk': dict(p=[(-1.0, 1.42, .025), TOPW[0]] + TOPM + [TOPE[1], (2.05, 1.48, .025)], w=.09, round=False),
    'ruts': dict(p=RUTS, w=.13),
    'corduroy': dict(p=CORD, w=.12),
    'bog': dict(p=BOG, w=.13),
    'brook': dict(p=BANK, w=.12),
    'under_the_roots': dict(p=ROOTS, w=.12),
    'treetops': dict(p=[(2.35, 2.72, .045)] + RA + [(.72, 2.74, .5), AB[0], (-.17, 2.76, .44), AB[1], (-.88, 2.76, .46), (-1.0, 2.68, .46), (-1.07, 2.56, .46), RB[0], RB[1], (-.86, 1.3, .025)], w=.09, round=False),
    'crows_nest': dict(p=[AB[0], (.66, 2.8, .5), RC[0], RC[1], (1.82, 3.49, .55), RD[0]] + HILL, w=.09, round=False),
    'to_town': dict(p=TOWN, w=.12),
    'mushroom_wood': dict(p=WOOD, w=.12),
}
SHOTS = {
    'front': ((.4, -1.0, .9), (.2, 1.7, .25), 66),
    'swamp': ((-1.0, -.35, .5), (-2.4, 1.2, .08), 64),
    'trunk': ((1.95, .95, .14), (.6, .7, .2), 66),
    'inside': ((1.05, .78, .17), (-.3, .46, .15), 74),
    'roots': ((-3.0, 2.25, .16), (-2.7, 3.2, .26), 72),
    'treehouse': ((-.35, 1.65, .4), (.55, 3.1, .55), 66),
    'camp': ((1.7, 1.55, .32), (2.5, 2.45, .12), 66),
    'treetops': ((.0, 2.72, .66), (1.6, 3.3, .6), 74),
    'mud': ((1.75, .1, .4), (2.4, .7, .02), 72),
    'truck': ((-.62, 2.05, .15), (.5, 2.7, .3), 74),
    'brook': ((-1.45, 3.75, .32), (-2.0, 2.4, .03), 64),
    'bridge': ((-1.3, 1.95, .3), (-1.95, 1.4, .0), 62),
}

def land(w):
    X, Y, n1, n2 = w.X, w.Y, w.n1, w.n2; g = fbm(X * 2.1, Y * 2.1, 101)
    h = .045 + .03 * n1 + .014 * n2 + .075 * smooth(.1, .7, g) + .03 * smooth(.3, .8, fbm(X * 5, Y * 5, 102))
    for x, y, a, b, t, s in ((2.6, 3.38, .5, .5, .29, 31), (-3.15, 3.2, .4, .7, .2, 32), (.55, 2.35, .7, .28, .13, 33), (-.6, 3.55, .35, .4, .16, 34), (.35, 1.25, .5, .25, .12, 35), (-3.1, 1.45, .4, .3, .12, 36), (.9, 3.85, .6, .25, .17, 37), (-2.45, 2.95, .2, .3, .1, 38)): h = np.maximum(h, dome(w, x, y, a, b, t, s, .75, .3) + .02 * n2)
    h = h * smooth(-.05, .3, Y - .02 + .05 * n1) ** .3; w.h = h
    e = w.pool(*SWAMP, -.03, .085, .3, 1.4); q = w.h.copy(); w.river(BROOK, .15, .05, .22, .2); join(w, e, q, -.03)
    # Tussocks in the swamp.
    t = smooth(.38, .62, fbm(X * 4.2, Y * 4.2, 103)) * smooth(.0, -.1, e); w.h = np.maximum(w.h, mix(w.h, .012 + .015 * n2, t)); w.level = np.where(w.h > w.level, np.nan, w.level); w.moss = np.maximum(w.moss, t)
    # Ways.
    for p, a in ((GIANT, .16), (TOPW[:1] + [(-.95, 1.4, .03)], .14), ([(1.8, 1.34, .04), (2.05, 1.48, .025)], .14), (ROOTS, .15), (WOOD, .14), (TOWN, .14)): w.carve(p, a, .14, .012)
    w.carve(HILL, .125, .1, .008)
    for p, a in ((BOG, .16), (BANK, .15)): keep = w.level.copy(); w.carve(p, a, .12, .012); w.level = np.where(keep > w.h, keep, np.nan)
    # Deep ruts with water standing in them.
    mud = smooth(.5, .1, np.maximum(np.abs(X - 1.95) - .75, np.abs(Y - .5) - .3) + .12 * n1); w.h = mix(w.h, .015 + .018 * n1 + .012 * n2, mud)
    for p in (RUTS, RUTS2, curve([(2.86, .7, .0), (2.4, .84, -.01), (1.9, .62, -.01), (1.5, .68, .0)], 5)):
        d, v = w.near(p); deep = -.026 * np.exp(-((d - .047) / .02) ** 2) + .02 * np.exp(-((d - .1) / .025) ** 2) + .006 * np.exp(-(d / .02) ** 2); s = smooth(.2, .13, d); lump = .006 * noise(X * 22, Y * 22, 104); w.h = mix(w.h, v + lump + .008 * n2, s) + deep * s * mix(.3, 1., smooth(.7, 1.3, X))
    puddle = (w.h < -.021 + .006 * n1) & (mud > .3) & (Y > .08); w.level = np.where(puddle, -.02 + .004 * n1 * 0, w.level)
    # Forest floor: needles and mud, moss, gravel in the brook.
    k = fbm(X * 2.7, Y * 2.7, 105); wet = smooth(.35, 0, np.minimum(e, w.near(BROOK)[0] - .15)); w.moss = np.maximum(w.moss, smooth(-.42, .08, k) * (1 - mud)); w.mud = np.maximum(w.mud, np.maximum(mud, np.maximum(smooth(.25, -.2, k) * .75, wet * .8))); w.sand = np.maximum(w.sand, smooth(.25, .6, fbm(X * 3.3, Y * 3.3, 106)) * .5 * (1 - mud)); w.damp = np.maximum(w.damp, np.maximum(.8 * mud, .6 * wet))
    for p in (GIANT, ROOTS, TOWN, WOOD, BANK, BOG, HILL, RUTS, RUTS2): d, _ = w.near(p); t = smooth(.18, .07, d + .035 * n2); w.mud = np.maximum(w.mud, t * .85) if p in (RUTS, RUTS2, BOG) else np.where(mud > .3, w.mud, mix(w.mud, .43, t)); w.moss *= 1 - t
    w.tint = np.array([.16, .13, .095]) * (1 + .3 * n1 + .25 * n2)[..., None]
    rim(w)

def limb(k, p, d, r, L, n, tint=(.62, .5, .4), up=.12):
    """Like k.branch, but nothing that hangs over a trail is felt. Returns the tips."""
    p, d = np.array(p, float), np.array(d, float) / np.linalg.norm(d); q = p + d * L; k.rod(p, q, r, 'bark', r * .7, 8 if r > .02 else 5, tint, .2, None, L * .035); return [tuple(q)] if not n else [t for _ in range(3 if n > 1 else 2) for t in limb(k, q, d + k.rnd.normal(0, .5, 3) + [0, 0, up], r * .62, L * k.rnd.uniform(.6, .85), n - 1, tint, up)]
def flare(k, x, y, r, n=7, R=.2, z=None, mat='bark', tint=(.62, .5, .4)):
    """Roots that run out from the foot of a tree."""
    g = k.ground(x, y) if z is None else z
    for i in range(n):
        t = i / n * 2 * PI + k.rnd.uniform(-.25, .25); l = R * k.rnd.uniform(.7, 1.3); P = []
        for f in np.linspace(0, 1, 7): a = t + .35 * math.sin(f * 4 + i); u, v = x + (r * .5 + l * f) * math.cos(a), y + (r * .5 + l * f) * math.sin(a); P.append((u, v, k.ground(u, v) + .13 * (1 - f) ** 3 * (r / .07) + .006 - .018 * f))
        tube(k, P, r * .36, r * .08, mat, 6, tint)
def bigtree(k, x, y, r, h, tops=3, crown=.15, hue=(.75, .95, .5), lean=(0, 0), balls=2, solid=True):
    """A tall tree with a bare stem, for the houses."""
    g = k.ground(x, y); q = (x + lean[0], y + lean[1], g + h); k.rod((x, y, g - .03), q, r, 'bark', r * .62, 12, (.62, .5, .4), .22, None, .02); solid and k.rod((x, y, g - .03), (x, y, g + h * .5), r * .85, 'none', None, 8, hit='solid'); flare(k, x, y, r)
    tips = [t for i in range(tops) for t in limb(k, q, (math.cos(i * 2.1 + x) * .7, math.sin(i * 2.1 + x) * .7, .7), r * .5, h * .2, 2)]
    for t in tips: k.crown(*t, crown, balls, np.array(hue) * k.rnd.uniform(.8, 1.2))
    for f in (.55, .72, .86): a = k.rnd.uniform(0, 6.3); limb(k, mix(np.array([x, y, g]), np.array(q), f), (math.cos(a), math.sin(a), .25), r * .2, .08, 1)
    return tips
def hollow(k):
    """The giant trunk: bark outside, rotten wood inside, open at both ends."""
    A, B = LOG; ax = B - A; L = np.linalg.norm(ax); ax = ax / L; o = np.array([-ax[1], ax[0], 0]); up = np.array([0, 0, 1.]); n, m = 34, 30; r = k.rnd; ph = r.uniform(0, 6, 4); V = {}; 
    for lay, R in (('out', RO), ('in', RI)):
        P = []
        for j in range(m + 1):
            f = j / m
            for i in range(n):
                t = i / n * 2 * PI; end = (.034 * math.sin(3 * t + ph[0]) + .022 * math.sin(7 * t + ph[1]) + .018 * math.sin(15 * t + ph[2])) * (1 if j in (0, m) else 0); ridge = (.013 * abs(math.sin(5.5 * t + .8 * math.sin(f * 5))) + .008 * math.sin(13 * t + f * 9) + .006 * math.sin(23 * f + 5 * t)) if lay == 'out' else -.006 * abs(math.sin(9 * t + f * 4)) + .004; rad = R + ridge + (.02 * (abs(2 * f - 1) ** 6) if lay == 'out' else .008 * abs(2 * f - 1) ** 6); P.append(A + ax * (L * f + (end if j == m else -end)) + (o * math.cos(t) + up * math.sin(t)) * rad)
        V[lay] = np.array(P)
    q = lambda j, i: j * n + i % n; T = [t for j in range(m) for i in range(n) for a, b, c, d in ((q(j, i), q(j, i + 1), q(j + 1, i + 1), q(j + 1, i)),) for t in ([a, b, c], [a, c, d])]; U = [(j / m * L / .5, i / n * 2.4) for j in range(m + 1) for i in range(n)]; shade = np.array([[1, 1, 1]] * len(U)) * (.8 + .3 * np.sin(np.arange(len(U)) * .7))[:, None]
    # Seams of the picture sit below, where the trunk lies in the mud.
    k.put('bark', V['out'], T, U, shade * (.66, .54, .42)); k.put('stick', V['in'], [t[::-1] for t in T], U, shade * (1.0, .72, .46)); N = len(U)
    for j, s in ((0, 1), (m, -1)): W = np.concatenate([V['out'][j * n:(j + 1) * n], V['in'][j * n:(j + 1) * n]]); k.put('stick', W, [t[::s] for i in range(n) for t in ([i, i + n, (i + 1) % n + n], [i, (i + 1) % n + n, (i + 1) % n])], [(.5 + .4 * p @ o * 4, .5 + 4 * .4 * p[2]) for p in W], (2.1, 1.5, .9))
    # What tyres feel: the round floor, and an arch over it.
    J, K_ = 9, 14; pt = lambda f, t, R: A + ax * L * f + (o * math.cos(t) + up * math.sin(t)) * R
    v = [pt(j / J, PI + PI * i / K_, RI) for j in range(J + 1) for i in range(K_ + 1)]; t = [t for j in range(J) for i in range(K_) for a in (j * (K_ + 1) + i,) for t in ([a, a + 1, a + K_ + 2], [a, a + K_ + 2, a + K_ + 1])]; k.solid.add(v, t, np.zeros((len(v), 2)), (1, 1, 1))
    S_ = [(RO, PI * i / K_) for i in range(K_ + 1)] + [(RI, PI * (1 - i / K_)) for i in range(K_ + 1)]; M = len(S_); v = [pt(j / J + .0007, t + .003, R) for j in range(J + 1) for R, t in S_]; t = [t for j in range(J) for i in range(M) for a, b in ((j * M + i, j * M + (i + 1) % M),) for t in ([a, b, b + M], [a, b + M, a + M])]; cap = [t for i in range(K_) for a, b in ((i, M - 1 - i),) for t in ([a, b, b - 1], [a, b - 1, a + 1])]; k.deck.add(v, t + cap + [[c + J * M for c in q[::-1]] for q in cap], np.zeros((len(v), 2)), (1, 1, 1))
    side = lambda f, t, e=0.: A + ax * L * f + (o * math.cos(t) + up * math.sin(t)) * (RO + .008 + e)
    for _ in range(26): p = side(r.uniform(.03, .97), r.choice([r.uniform(.1, 1.0), r.uniform(2.2, 3.0)])); k.plant('moss', *p[:2], r.uniform(.012, .035), p[2] - .006, .5, (.9, 1.1, .7))
    for _ in range(22): p = side(r.uniform(.03, .97), r.choice([r.uniform(.5, 1.05), r.uniform(2.1, 2.7)])); k.plant(['fern_a', 'fern_b'][r.integers(2)], *p[:2], r.uniform(.04, .08), p[2] - .008, .5)
    for f, t, l, rad in ((.2, 3.5, .13, .034), (.44, 3.05, .09, .045), (.68, 3.4, .16, .028), (.8, .2, .1, .035), (.33, .1, .08, .03), (.9, 2.75, .1, .026)): # stubs of branches
        p = side(f, t, -.03); d = o * math.cos(t) + up * (math.sin(t) + .25) + ax * r.uniform(-.4, .4); tube(k, [p, p + d * l * .4, p + d * l * .75 + up * .01, p + d * l + up * .02], rad * 1.25, rad * .7, 'bark', 9, (.6, .5, .4)); k.rod(p + d * l + up * .02, p + d * l * 1.04 + up * .021, rad * .66, 'stick', rad * .3, 8, (2, 1.5, .95))
    for f, t in ((.1, 3.4), (.36, 3.3), (.56, 3.6), (.74, 2.9), (.5, -.2)): k.pipe([tuple(side(f + j * .035, t + .05 * math.sin(j * 2.), -.004)) for j in range(6)], .0055, 'black', 4, taper=.4)
    for i in range(7): t = 2.2 + i * .42; p = side(.03, t, -.03); d = -ax * .5 + o * math.cos(t) + up * math.sin(t); p[2] + d[2] * .16 > .05 and tube(k, [p, p + d * .06, p + d * .11 - ax * .03, p + d * .15 - ax * .02 + up * r.uniform(-.03, .03)], .03, .008, 'bark', 7, (.62, .5, .4))
    for f, t in ((.15, -.15), (.3, 3.3), (.62, 3.35), (.7, -.1), (.86, 3.2)): # shelves of fungus
        for i in range(4): p = side(f + r.uniform(-.03, .03), t + i * .16, -.014); d = (p - A) - ax * ((p - A) @ ax); d /= np.linalg.norm(d); k.rod(p + [0, 0, -.003], p + [0, 0, .003], r.uniform(.018, .028), 'stick', .014, 9, (2.4, 1.7, 1.0))
    for f in (.22, .55, .85): p = A + ax * L * f + up * (RI - .022); k.bulb(p, .007); k.rod(p, p + [0, 0, .03], .001, 'black', None, 3); k.light(p - [0, 0, .012], p - [0, .001, .3], 2.2, angle=2.9)
    k.hang(*(LOG[1] + ax * .02)[:2], .37, 6, .1, (.05, .12)); k.hang(*(LOG[0] - ax * .03)[:2], .36, 6, .1, (.05, .11))
    walk(k, TOPM, .12, '', 9, (.62, .56, .46), brace=False)
    for a, b in (TOPW, TOPE[::-1]): k.logs(a, b, .017, .1, 7, (.8, .68, .52)); [k.rod((*p[:2], k.ground(*p[:2]) - .02), p - [0, 0, .035], .011, 'bark', None, 7) for f in (.35, .68) for s in (-1, 1) for p in (mix(np.array(a), np.array(b), f) + [s * .05, s * .06, 0],)]; [k.rod(mix(np.array(a), np.array(b), f) - [.055, .07, -.004], mix(np.array(a), np.array(b), f) + [.055, .07, .004], .004, 'stick', None, 5, WARMW) for f in np.arange(.06, .97, .07)]
def walker(k):
    """The tree that stands on its roots."""
    x, y = TREE; r = k.rnd; top = .42; head = math.atan2(ROOTS[17][1] - ROOTS[12][1], ROOTS[17][0] - ROOTS[12][0])
    for i in range(16):
        t = head + (PI / 2 if i % 2 else -PI / 2) + r.uniform(-.85, .85); R = r.uniform(.23, .4); P = []
        for f in np.linspace(0, 1, 12): e = .04 + R * f ** .8; a = t + .3 * math.sin(f * 3 + i); u, v = x + e * math.cos(a), y + e * math.sin(a); P.append((u, v, mix(top + .05, k.ground(u, v) - .02, f ** 2.1)))
        q = .024 * r.uniform(.6, 1.2); tube(k, P, q, q * .55, 'bark', 8, np.array([.66, .54, .42]) * r.uniform(.8, 1.2), 'deck')
    for s in (-1, 1): # two arches along the trail
        t = head + (0 if s > 0 else PI); u = np.array([math.cos(t), math.sin(t), 0]); v = np.array([-u[1], u[0], 0]); c = np.array([x, y, 0]) + u * .24; g = .05
        for q in (-1, 1): tube(k, [p_[:3] for p_ in curve([tuple(np.array([x, y, top + .06]) + u * .03), tuple(np.array([x, y, top]) + u * .14 + v * q * .06), tuple(c + v * q * .13 + [0, 0, .27]), tuple(c + u * .03 + v * q * .19 + [0, 0, .13]), tuple(c + u * .07 + v * q * .23 + [0, 0, .0])], 4)], .026, .015, 'bark', 8, (.66, .54, .42), 'deck')
    k.rod((x, y, top - .06), (x + .03, y + .02, top + .5), .1, 'bark', .06, 13, (.66, .54, .42), .22, 'deck', .02); k.rod((x, y, top - .1), (x, y, top - .05), .05, 'bark', .1, 12, (.5, .42, .34), hit='deck')
    for i in range(4):
        for t in limb(k, (x + .03, y + .02, top + .46), (math.cos(i * 1.6 + .4), math.sin(i * 1.6 + .4), .6), .034, .2, 2): k.crown(*t, .11, 2, (.7, .9, .5)); r.random() < .5 and k.hang(*t, 1, .02, (.12, .26))
    k.hang(x, y - .14, top - .03, 5, .12, (.06, .12)); k.hang(x, y + .14, top - .03, 5, .12, (.06, .12)); lantern(k, x + .03, y + .02, top - .13, 2.4, tall=0)
    [k.plant('fern_a', x + r.normal(0, .16), y + r.normal(0, .12), r.uniform(.04, .06), top + r.uniform(-.06, .04), .5) for _ in range(9)]
def tent(k, x, y, yaw, L=.17, W=.12, H=.17, col=(1.0, .85, .55), mat='white', open_=.6):
    g = k.ground(x, y); R = rot(yaw); T = lambda u, v, e: np.array([x, y, g + e]) + R @ [u, v, 0]; n = 6
    for s in (-1, 1):
        V = [T(-L + 2 * L * i / n, s * (W * j / 4 + .012 * math.sin(j / 4 * PI) * -1), H * (1 - j / 4) - .008 * math.sin(i / n * PI) * (j == 0)) for i in range(n + 1) for j in range(5)]; t = [q for i in range(n) for j in range(4) for a in (i * 5 + j,) for q in ([a, a + 5, a + 6], [a, a + 6, a + 1])]; both(k, mat, V, t, [(v[0] * 3, v[2] * 3) for v in V], np.array(col) * k.rnd.uniform(.85, 1.05), 'solid'); [k.rod(T(u, s * W, .002), T(u * 1.1, s * (W + .06), -.004), .0012, 'rope', None, 3) for u in (-L, 0, L)]
    for s in (-1, 1): # seams, and lines to the pegs
        for i in (0, 2, 4, 6): k.pipe([T(-L + 2 * L * i / n, s * (W * j / 4 - .012 * math.sin(j / 4 * PI) + .0012), H * (1 - j / 4) + .001) for j in range(5)], .0011, 'white', 4, np.array(col) * .55)
        for u in (-L, L): q = T(u * 1.12, s * W * 1.55, 0); q[2] = k.ground(*q[:2]) + .004; k.rod(T(u, s * W * .5, H * .5), q, .0009, 'rope', None, 4); k.rod(q - [0, 0, .01], q + [0, 0, .012], .0022, 'stick', None, 4)
    b = [T(L * .98, -W, 0), T(L * .98, W, 0), T(L * .98, 0, H)]; both(k, mat, b, [[0, 1, 2]], [(0, 0), (1, 0), (.5, 1)], np.array(col) * .8)
    for s in (-1, 1): V = [T(-L, s * W, 0), T(-L, s * W * .42, 0), T(-L, 0, H), T(-L - .035, s * W * 1.0, .02)]; both(k, mat, V, [[0, 1, 2], [0, 3, 2]], [(0, 0), (.3, 0), (.5, 1), (.1, .1)], np.array(col) * .9)
    k.rod(T(-L - .02, 0, -.01), T(-L - .01, 0, H + .012), .003, 'stick'); k.box(T(0, 0, .008), (L * .8, W * .6, .008), 'blue', yaw, tint=(1.5, .9, .8)); k.bulb(T(-L * .3, 0, H * .72), .006); k.light(T(-L * .3, 0, H * .7), T(-L * .4, .01, 0), 1.6, angle=2.8)
def campfire(k, x, y):
    g = k.ground(x, y); r = k.rnd; [k.rock(SMALL[r.integers(5)], x + .052 * math.cos(t), y + .052 * math.sin(t), .03, .014, tone=(.5, .5, .5)) for t in np.arange(9) * .7]
    [k.rod((x + .032 * math.cos(t), y + .032 * math.sin(t), g + .004), (x, y, g + .045), .006, 'bark', .004, 6, (.5, .4, .35)) for t in np.arange(6) * 1.05 + .2]
    for _ in range(9): a, b = x + r.normal(0, .011), y + r.normal(0, .011); k.rod((a, b, g + .008), (a + r.normal(0, .005), b + r.normal(0, .005), g + r.uniform(.03, .07)), .0075, 'fire', .0008, 5)
    k.light((x, y, g + .09), (x + .02, y, g - 1), 7, (1, .45, .14), 3.0)
    [k.rod((x + .1 * math.cos(t), y + .1 * math.sin(t), g - .01), (x, y, g + .17), .003, 'stick', None, 5) for t in (.4, 2.5, 4.6)]; k.rod((x, y, g + .165), (x, y, g + .1), .0008, 'black', None, 3); k.rod((x, y, g + .074), (x, y, g + .1), .017, 'black', .019, 10, (2, 2, 2))
def oldtruck(k, x, y, yaw):
    """A pick-up that never got out of the mud."""
    g = k.ground(x, y) - .02; O = np.array([x, y, g]); a, b = .13, -.09; R = rot(yaw, a, b); T = lambda *p: O + R @ np.array(p, float); B = lambda c, h, m='rust', t=(1.5, 1.4, 1.2): k.box(T(*c), h, m, yaw, a, b, np.array(t) * k.rnd.uniform(.75, 1.1))
    teal = (.8, 2.3, 1.7); B((.0, 0, .045), (.17, .055, .008), 'black'); B((.115, 0, .072), (.055, .058, .022), 'green', teal); B((.115, 0, .096), (.05, .045, .004), 'green', teal); B((.02, 0, .072), (.045, .06, .024), 'green', teal); B((.015, 0, .142), (.036, .052, .004), 'rust')
    for s in (-1, 1): [k.rod(T(u, s * .055, .09), T(u * .72 + .004, s * .05, .142), .003, 'rust', None, 5, (1.5, 1.3, 1.1)) for u in (-.02, .055)]; B((-.1, s * .058, .078), (.075, .003, .02), 'rust', (1.7, 1.5, 1.2)); k.rod(T(.171, s * .04, .078), T(.176, s * .04, .078), .011, 'white', None, 9, (.8, .8, .7)); B((.115, s * .066, .066), (.034, .012, .004), 'rust')
    B((-.1, 0, .06), (.075, .055, .003), 'plank', (.6, .5, .4)); B((-.176, 0, .078), (.003, .055, .02), 'rust', (1.7, 1.5, 1.2)); B((.172, 0, .052), (.004, .064, .007), 'steel', (.6, .55, .5)); B((.172, 0, .076), (.002, .026, .013), 'black')
    for u, s in ((.115, -1), (.115, 1), (-.1, -1), (-.1, 1)): k.rod(T(u, s * .05, .03), T(u, s * .073, .03), .031, 'black', None, 14, (1.6, 1.5, 1.4)); k.rod(T(u, s * .0735, .03), T(u, s * .0745, .03), .014, 'rust', None, 9)
    k.box(T(0, 0, .06), (.16, .058, .035), 'none', yaw, a, b, hit='solid'); [k.plant(q, *T(u, v, 0)[:2], .06, T(u, v, .065)[2], .3) for q, u, v in (('fern_a', -.1, .0), ('fern_b', -.13, .03), ('weed', -.07, -.02), ('moss', .1, .02), ('moss', .02, -.02), ('fern_b', .02, .01))]
def hut_on_legs(k, x, y, yaw):
    """The witch's house, on the legs of a hen."""
    z = k.ground(x, y) + .27; house(k, x, y, z, yaw, .13, .11, .15, 'thatch', (.6, .5, .42), None, lit='yx', door='y', pitch=1.0); deck(k, x, y, .15, .13, z, yaw, '', DARKW, (1, 1), None, False)
    for s in (-1, 1):
        o = rot(yaw) @ [s * .06, 0, 0]; p = np.array([x, y, z]) + o; g = k.ground(*(p[:2])); kn = p + rot(yaw) @ [s * .02, .06, 0] - [0, 0, .11]; ft = np.array([*(p + rot(yaw) @ [s * .03, -.01, 0])[:2], g + .02]); k.pipe([p, kn, ft], .016, 'bark', 8, (1.5, 1.1, .6), None, .7); [k.rod(ft, ft + rot(yaw + t) @ [0, -.07, 0] - [0, 0, .02], .009, 'bark', .003, 6, (1.5, 1.1, .6)) for t in (-.6, 0, .6, PI)]
    k.box((x, y, z - .12), (.07, .05, .12), 'none', yaw, hit='solid'); q = np.array([x, y, z]) + rot(yaw) @ [.07, -.16, 0]; [k.rod(q + rot(yaw) @ [a, -.13 * f, -.24 * f], q + rot(yaw) @ [a, -.13 * f, -.24 * f] + rot(yaw) @ [.0, .002, .0] + rot(yaw) @ [.05, 0, 0], .0035, 'stick', None, 5) for f in np.linspace(.05, 1, 8) for a in (-.025,)]; [k.rod(q + rot(yaw) @ [a, 0, 0], q + rot(yaw) @ [a, -.14, -.26], .004, 'stick', None, 5) for a in (-.025, .025)]
def stump(k, x, y, r=.035, h=.05): g = k.ground(x, y); k.rod((x, y, g - .02), (x, y, g + h), r * 1.15, 'bark', r, 11, (.75, .6, .48), hit='solid'); k.rod((x, y, g + h), (x, y, g + h + .002), r * .96, 'stick', None, 11, (2.2, 1.7, 1.05)); flare(k, x, y, r * .8, 6, r * 2)

def build(k):
    keep_free(k, TRAILS); r = k.rnd; G = k.ground; box = (-3.5, 3., 0., 4.); low = (.46, .49, .46)
    # The trunk trail crosses the brook on logs: under them the water runs on, though the frame has filled it in.
    w = k.w; i0, i1, j0, j1 = (int(round(v)) for v in ((-2.25 - C.X0) / C.CELL, (-1.4 - C.X0) / C.CELL, (1.2 - C.Y0) / C.CELL, (2.05 - C.Y0) / C.CELL)); s = np.s_[j0:j1, i0:i1]; d, v = along(BROOK, w.X[s], w.Y[s]); e = d + .03 * w.n2[s] - .135; w.h[s] = np.where(e < .06, np.minimum(w.h[s], mix(v - .05 + .006 * w.n2[s], w.h[s], smooth(-.06, .06, e))), w.h[s]); w.level[s] = np.where((e < .05) & (w.h[s] < v + .05), v, w.level[s]); w.grav[s] = np.maximum(w.grav[s], smooth(.04, -.03, e)); w.damp[s] = np.maximum(w.damp[s], smooth(.12, 0, e))
    ring = np.array([p for p in C.TRUNK['ring'] if -2.45 < p[0] < -1.25 and p[1] < 2.5]); a, b = np.array([*ring[0][:2], .034]), np.array([*ring[-1][:2], .034]); at = lambda x: float(np.interp(x, np.array(C.TRUNK['ring'][:60])[::-1][:, 0], np.array(C.TRUNK['ring'][:60])[::-1][:, 1])); LB = [(x, at(x), z) for x, z in ((-1.42, .028), (-1.52, .044), (-1.7, .047), (-1.9, .047), (-2.1, .044), (-2.2, .026))]
    for p, q in zip(LB[1:-1], LB[2:-1]): pass
    P, L, pt = k._run(LB); u = pt(L[-1]) - pt(0); u /= np.linalg.norm(u); o = np.array([-u[1], u[0], 0])
    for f in np.linspace(-1, 1, 7): k.rod(pt(L[-1] * .04) + o * f * .15 - [0, 0, .012], pt(L[-1] * .96) + o * f * .15 - [0, 0, .012], .021, 'bark', None, 9, np.array([.75, .62, .48]) * r.uniform(.8, 1.15), .3, None, .004)
    for q in np.arange(.03, L[-1], .024): p = pt(q); k.rod(p - o * (.17 + r.uniform(0, .02)) - [0, 0, .006], p + o * (.17 + r.uniform(0, .02)) - [0, 0, .006], .0085 * r.uniform(.85, 1.1), 'stick', None, 6, np.array([1.1, .9, .68]) * r.uniform(.55, 1.15), .12)
    k.deckway(LB, .17, .002, .003)
    for f in (-1, 1): Q = [pt(L[-1] * q) + o * f * .19 for q in (.08, .36, .64, .92)]; [post(k, q[0], q[1], q[2] + .07, .008, hit=None) for q in Q]; [k.rod(m + [0, 0, .055], n + [0, 0, .055], .0045, 'stick', None, 5, WARMW) for m, n in zip(Q, Q[1:])]
    hollow(k); walker(k)
    # Tree houses.
    for (x, y, a, b, z), rails in ((PA, 'y'), (PB, 'x'), (PC, 'Y')): deck(k, x, y, a, b, z, 0, rails, WARMW, (3, 2))
    walk(k, RA, .1, 'lr', .24, WARMW); walk(k, RC, .1, 'lr', .26, WARMW); walk(k, RB, .115, 'lr', .24, WARMW); k.logs(RD[0], RD[1], .017, .085, 6); [k.rod(mix(np.array(RD[0]), np.array(RD[1]), f) - [0, .1, -.003], mix(np.array(RD[0]), np.array(RD[1]), f) + [0, .1, .003], .004, 'stick', None, 5) for f in np.arange(.06, .97, .07)]; k.bridge(k.sag(*AB, .045, 16), .1, 'twig')
    for x, y, rad, h, l in ((.46, 3.0, .07, 1.25, (.03, .02)), (-1.27, 2.93, .066, 1.2, (-.03, .03)), (1.98, 3.72, .06, 1.2, (.0, -.02))): bigtree(k, x, y, rad, h, lean=l)
    deck(k, .22, 3.2, .16, .16, .5, .2, 'x', WARMW, (2, 2)); house(k, .2, 3.22, .5, .2 + PI / 2, .13, .115, .17, 'shingle', (.62, .74, .6), None, lit='yx', door='y'); deck(k, -.95, 3.12, .17, .13, .46, 0, 'xX', WARMW, (2, 2)); house(k, -.93, 3.14, .46, 0, .14, .1, .16, 'thatch', (.9, .72, .52), None, lit='yX', door='y'); house(k, 1.72, 3.66, .55, .0, .1, .07, .13, 'shingle', (.85, .5, .38), None, lit='y', door='x', chimney=False, lamp=False)
    lantern(k, 1.0, 2.56, .5, 1.8); lantern(k, .42, 2.56, .5, 1.8); lantern(k, -.76, 2.54, .46, 1.8); lantern(k, 2.0, 3.32, .55, 1.8); bunting(k, (.5, 2.95, .85), (1.95, 3.68, .95), 20, .1); heap(k, .95, 2.6, .5, 2, .03); heap(k, -1.2, 2.6, .46, 3, .04)
    P = k.sag((-1.15, 2.95, .8), (.44, 2.96, .82), .1, 14); k.pipe(P, .0012, 'black', 3); [k.bulb(np.array(p) - [0, 0, .008], .006, ('bulb', 'fairy_r', 'bulb', 'fairy_b')[i % 4]) for i, p in enumerate(P[1:-1])]
    k.pipe([(.42, 2.6, .5), (.36, 2.56, .3), (.38, 2.52, .07)], .0025, 'rope', 4); k.rod((.62, 2.5, .5), (.62, 2.5, .2), .001, 'rope', None, 3); k.rod((.62, 2.5, .17), (.62, 2.5, .2), .014, 'plank', .017, 9, WARMW)
    # Corduroy road over the swamp: logs laid across.
    P, L, pt = k._run(CORD)
    for q in np.arange(.02, L[-1] - .02, .0275):
        p = pt(q); d = pt(min(q + .02, L[-1])) - pt(max(q - .02, 0)); o = np.array([-d[1], d[0], 0]) / math.hypot(*d[:2]); h = .15 + r.uniform(-.01, .035); rad = .0135 * r.uniform(.82, 1.05); c = np.array([.85, .7, .55]) * r.uniform(.5, 1.15); k.rod(p - o * h - [0, 0, rad], p + o * h - [0, 0, rad + r.uniform(-.002, .002)], rad, 'bark', rad * .9, 7, c, .2); [k.rod(p + o * s * h - [0, 0, rad], p + o * s * (h + .002) - [0, 0, rad], rad * .85, 'stick', None, 7, (1.9, 1.5, 1.0)) for s in (-1, 1)]
    for s in (-1, 1): k.pipe([tuple(pt(q) + np.array([0, s * .1, -.034])) for q in np.linspace(0, L[-1], 12)], .012, 'bark', 6)
    k.deckway(CORD, .14, -.001, .003); [post(k, *(pt(q) + np.array([0, .19, 0]))[:2], .12, .006) for q in np.linspace(.3, L[-1] - .4, 6)]; lantern(k, -2.0, .82, .02, 1.8); lantern(k, -2.95, .98, .04, 1.8, (-.03, 0))
    hut_on_legs(k, -2.72, 1.36, .5); boat(k, -1.42, .5, -.035, .3, .16, .05, .045, .1, .05, (.6, .55, .45), seats=False)
    # The camp.
    campfire(k, 2.34, 2.1); tent(k, 1.98, 2.3, 2.7, col=(.95, .5, .15)); tent(k, 2.68, 2.36, .75 + PI / 2 - .4, .15, .11, .15, (.45, .8, .85)); [k.rod((x, y, G(x, y) + .014), (x + a, y + b, G(x + a, y + b) + .014), .017, 'bark', None, 9, WARMW, hit='solid') for x, y, a, b in ((2.2, 1.92, .16, -.04), (2.47, 1.96, .07, .13))]; heap(k, 2.3, 2.34, 0, 5, .07, 1); heap(k, 2.62, 2.1, 0, 3, .05, 1); lantern(k, 2.5, 2.46, G(2.5, 2.46), 1.5); bunting(k, (2.0, 2.55, .3), (2.75, 2.6, .32), 14, .06)
    for i in range(12): x, y = 1.86 + .018 * (i % 4) + .009 * (i // 4), 2.07; k.rod((x, y - .04, G(x, y) + .01 + .016 * (i // 4)), (x, y + .04, G(x, y) + .01 + .016 * (i // 4)), .009, 'bark', None, 7, WARMW)
    oldtruck(k, 2.2, .2, .35); sign(k, 2.7, 1.28, 2.6); sign(k, -.62, 1.62, 0); sign(k, -.6, 3.75, .5); sign(k, -3.25, 2.02, 1.3); sign(k, 2.6, 2.75, .6)
    # Fallen trees, stumps, stones.
    for n, x, y, sz, yaw, z in (('dead_tree_trunk', -.05, 1.16, .55, .5, None), ('dead_tree_trunk', -2.9, .16, .5, 2.9, None), ('dead_tree_trunk_02', -1.25, 3.72, .5, 1.1, None), ('dead_tree_trunk_02', 2.62, .16, .42, 2.8, None), ('dead_tree_trunk', 1.05, 3.88, .5, .1, None)): k.model(n, x, y, sz, yaw, z, 1800)
    for x, y, rad, h in ((.55, 1.32, .04, .06), (1.1, 1.52, .032, .05), (-.25, 2.55, .03, .045), (1.4, 2.62, .036, .05), (-2.3, 1.72, .034, .06), (.5, 3.88, .04, .07), (-1.2, 2.12, .034, .05), (2.9, 1.95, .035, .05)): k.at('trunk', x, y) > .2 and stump(k, x, y, rad, h)
    camp = [([(1.8, 2.26, 0), (2.34, 2.1, 0), (2.68, 2.36, 0)], .2)]
    k.scatter(26, box, BIG + ['m0', 'm3'], (.22, .36), (.06, .15), .8, low, steep=1.5, clear=camp); k.scatter(110, box, ['m1', 'm2', 'm5', 'm3', 'r1', 'r2'], (.09, .2), (.025, .08), .8, low, steep=2, clear=camp); k.scatter(260, box, SMALL + ['m1', 'm2'], (.03, .08), (.008, .03), .9, low, steep=1.1); k.scatter(150, box, SMALL, (.018, .04), (.004, .011), .9, (.6, .56, .5), trunk=False)
    for q in BROOK[6:-4]: k.rock(MID[r.integers(7)], q[0] + r.uniform(-.12, .12), q[1] + r.uniform(-.1, .1), r.uniform(.06, .12), r.uniform(.01, .035), tone=(.5, .52, .5)) if k.at('trunk', *q[:2]) > .2 else None
    # Sticks, cones and roots across the ground.
    for _ in range(330):
        x, y = r.uniform(-3.4, 2.95), r.uniform(.05, 3.95)
        if k.at('level', x, y) > k.at('h', x, y) or k.at('trunk', x, y) < .1: continue
        t, l = r.uniform(0, PI), r.uniform(.02, .08); a, b = (x + l * math.cos(t), y + l * math.sin(t)), (x - l * math.cos(t), y - l * math.sin(t)); k.rod((*a, G(*a) + .003), (*b, G(*b) + .004), r.uniform(.0015, .004), 'stick', .001, 4, np.array([.9, .75, .58]) * r.uniform(.5, 1.2), .1)
    # Trees: tall bare pines, dark small ones between them, a few dead.
    for x, y, h, bare in ((-3.3, 3.8, 1.35, .4), (-3.05, 3.65, 1.0, .3), (-3.35, 3.3, 1.2, .45), (-3.3, 2.75, 1.45, .5), (-2.3, 3.45, .8, .3), (-1.35, 3.45, .9, .35), (-.8, 3.8, 1.2, .45), (-.15, 3.3, 1.3, .5), (.05, 3.92, .9, .3), (1.35, 3.72, 1.2, .5), (2.4, 3.8, 1.25, .4), (2.85, 3.75, 1.0, .3), (1.55, 2.35, 1.2, .5), (.12, 2.02, 1.35, .5), (.95, 2.1, .8, .25), (-.15, 2.52, .6, .2), (1.35, 2.95, .55, .2), (-1.35, 1.75, .9, .35), (-2.4, 2.55, 1.1, .45), (-2.45, 2.12, .5, .15), (-3.35, 1.55, 1.1, .4), (-3.3, 1.2, .7, .2), (-2.3, 1.2, .6, .2), (.62, 1.12, .7, .2), (1.25, 1.55, 1.2, .5), (.3, 1.6, .5, .15), (-.5, .12, .7, .2), (.35, .08, .5, .15), (1.4, .1, .75, .25), (2.9, .12, .7, .25), (2.9, 2.2, 1.1, .4), (-1.05, .12, .6, .2), (-3.35, .2, .7, .2), (-2.6, .06, .5, .15), (-1.3, 1.25, .5, .15), (-.7, 2.95, .6, .2), (2.2, 2.52, .45, .15), (.7, 3.75, .7, .25)):
        if k.at('trunk', x, y) > C.TRUNK_W + .03: pine(k, x, y, h, bare=bare, tone=(.36, .54, .32)); h > .75 and flare(k, x, y, h * .024, 5, .09)
    for x, y, rad, L in ((-1.62, .42, .018, .16), (-2.5, .4, .02, .18), (-3.05, .62, .014, .13), (-2.05, .98, .014, .12), (1.62, .16, .016, .14)): limb(k, (x, y, G(x, y) - .03), (r.normal(0, .15), r.normal(0, .15), 1), rad, L, 3, (.75, .68, .6), .2)
    # Mushrooms: rings, clusters on wood, a few giants.
    for x, y, n, sp, s in ((.72, 2.16, 12, .1, .03), (.25, 1.32, 9, .08, .035), (-.35, 1.85, 6, .06, .03), (-2.95, 2.72, 9, .09, .035), (1.3, 1.25, 7, .07, .03), (-1.05, 1.75, 6, .05, .03), (.95, 3.4, 8, .08, .03), (-3.2, 1.75, 7, .06, .03), (2.75, 3.12, 6, .05, .03), (-.55, .85, 7, .08, .03), (.35, 2.62, 8, .1, .035)):
        for i in range(n): a, b = x + r.normal(0, sp), y + r.normal(0, sp); k.at('trunk', a, b) > C.TRUNK_W + .005 and shroom(k, a, b, s * r.uniform(.6, 1.6), r.random() < .6)
    for x, y, s in ((.52, 2.12, .14), (.4, 2.08, .1), (.86, 2.6, .12), (-3.3, 2.35, .13), (-3.36, 2.24, .085), (1.52, 3.36, .1), (.12, 1.08, .12), (.2, .98, .08)): k.at('trunk', x, y) > C.TRUNK_W + s * .4 and (shroom(k, x, y, s), k.bulb((x, y, G(x, y) + s * .8), .005), k.light((x, y - .001, G(x, y) + s * .78), (x, y, 0), .7, (1, .6, .4), 2.9))
    # Undergrowth.
    tufts(k, 620, box, (.02, .06), 'moss'); tufts(k, 180, box, (.02, .05))
    for x, y, n in ((-1.35, .75, 40), (-2.0, .95, 50), (-2.75, .55, 50), (-1.6, .12, 46), (-2.9, .24, 40), (-1.2, .35, 24), (-1.55, 2.5, 26), (-2.32, 3.1, 24), (-1.7, 3.4, 22), (2.6, .62, 20), (1.75, .2, 18), (-2.3, .42, 24)): reeds(k, x, y, n, .1)
    for x, y, n in ((-1.7, .45, 40), (-2.3, .8, 40), (-2.7, .5, 30), (-1.5, .85, 18)): lilies(k, x, y, n, .13)
    for kind, n, s, on, hue, st in (('fern_a', 110, (.05, .13), 'moss', (.95, 1, .85), 2), ('fern_b', 45, (.04, .1), None, (1, 1, .85), 2), ('moss', 45, (.012, .035), 'moss', (1, 1, 1), 2), ('nettle', 40, (.05, .1), 'moss', (1, 1, 1), 1.2), ('weed', 45, (.03, .07), None, (1, 1, 1), 1.2), ('peri', 45, (.03, .06), None, (1, 1, 1), 1.5), ('shrub', 36, (.08, .16), None, (.9, 1, .8), 1), ('dry_b', 24, (.05, .1), '-moss', (1.2, 1.05, .8), 1), ('cala', 12, (.05, .08), 'damp', (1, 1, 1), 1), ('anth_a', 20, (.05, .09), 'damp', (1, 1, 1), 1)): k.strew(kind, n, box, s, on=on, hue=hue, gap=.045, steep=st)
