"""A back garden at its real size: rockery, pond, woodpile, wheelbarrow, vegetable bed, terrace, shed, a big tree, and
a crawler course that somebody built from boards and bricks. The things themselves are in garden24_things.py."""
import math
import numpy as np
import frame as C
from frame import *
from regions.village import rot, keep_free, tube, cling, reeds, lilies
from regions.garden24_things import *

NAME, BOUNDS = 'garden24', (-5., 5., 0., 8.)
SPIRAL = curve([(-2.05, 3.86, .065), (-2.75, 4.1, .16), (-3.38, 4.35, .29), (-3.78, 4.88, .42), (-3.86, 5.5, .54), (-3.62, 6.1, .66), (-3.12, 6.42, .77), (-2.6, 6.28, .87), (-2.36, 5.85, .94), (-2.62, 5.48, .985), (-3.0, 5.4, 1.0)], 5)
FACE = curve([(-1.45, 4.22, .06), (-1.82, 4.52, .24), (-2.09, 4.83, .46), (-2.34, 5.14, .7), (-2.62, 5.48, .97)], 5)
LEDGE = curve([(-1.86, 6.57, .505), (-2.2, 6.56, .55), (-2.55, 6.68, .63), (-2.9, 6.68, .71), (-3.22, 6.42, .76)], 5)
CAVE = curve([(-1.6, 5.98, .07), (-1.95, 5.86, .08), (-2.5, 5.42, .09), (-3.1, 5.12, .09), (-3.62, 4.95, .08), (-4.22, 4.72, .065), (-4.3, 4.2, .06), (-4.14, 3.4, .06)], 5)
PLANK = ((.12, 5.98, .075), (-1.62, 5.98, .1))
FORD = curve([(.45, 5.42, .05), (.1, 5.4, .03), (-.35, 5.42, -.012), (-.9, 5.42, -.012), (-1.3, 5.28, .025), (-1.4, 4.98, .06), (-1.2, 4.6, .06), (-.85, 4.3, .06)], 5)
HIGH = ((-.5, 6.98, .327), (-1.92, 6.555, .518))
HEAP = curve([(-2.08, 1.33, .06), (-2.5, 1.46, .16), (-2.95, 1.64, .3), (-3.35, 1.84, .43), (-3.62, 2.18, .52), (-3.5, 2.52, .57), (-3.15, 2.62, .575), (-2.75, 2.62, .575), (-2.2, 2.62, .575)], 5)
SCREE = curve([(-3.12, .9, .06), (-3.14, 1.2, .17), (-3.22, 1.5, .31), (-3.35, 1.84, .43)], 5)
BARROW = [(-2.35, 2.62, .575), (-2.2, 2.62, .577), (-1.62, 2.66, .545), (-1.45, 2.64, .53), (-1.31, 2.5, .53), (-1.27, 2.2, .545), (-1.22, 1.16, .062), (-1.2, .98, .06)]
UP1, UP2 = ((.12, 6.1, .055), (.12, 6.52, .155)), ((.12, 6.6, .155), (.12, 7.02, .305))
TERRACE = [(.3, 5.95, .05), *UP1, *UP2] + curve([(.2, 7.28, .3), (.6, 7.42, .3), (1.5, 7.42, .3), (2.05, 7.4, .3), (2.33, 7.12, .3), (2.1, 6.84, .3), (1.82, 6.8, .3), (1.25, 6.8, .31), (.9, 6.86, .3)], 5)
HIGHWAY = [(.12, 7.1, .3), (-.2, 7.1, .3), (-.42, 7.01, .31), *HIGH] + LEDGE[1:]
SHED = curve([(3.74, 5.6, .045), (3.72, 6.2, .045), (3.72, 6.75, .05), (3.54, 7.12, .05), (3.2, 7.18, .05), (2.88, 6.95, .05), (2.86, 6.5, .05), (2.86, 6.05, .045)], 5)
BED = [(.42, 4.95, .055), (.5, 4.95, .06), (1.12, 4.95, .247), (1.3, 4.95, .225), (1.7, 5.0, .22), (2.15, 4.98, .22), (2.6, 5.12, .22), (2.95, 5.15, .23), (3.1, 5.15, .247), (3.66, 5.15, .055), (3.85, 5.15, .045)]
OVER = [(2.15, 5.0, .22), (2.15, 5.45, .23), (2.15, 5.58, .252), (2.15, 6.52, .328), (2.15, 6.8, .3)]
RAMP1, RAMP2, SPANB = ((.65, 1.8, .06), (.65, 2.72, .38)), ((1.97, 3.28, .38), (1.97, 3.99, .06)), ((.98, 3.06, .383), (1.66, 2.93, .383))
COURSE = [*RAMP1] + curve([(.66, 2.82, .38), (.77, 2.99, .38), (.98, 3.06, .383), (1.32, 2.995, .383), (1.64, 2.935, .383), (1.86, 3.0, .38), (1.95, 3.17, .38)], 4) + [*RAMP2] + curve([(1.95, 4.02, .056), (1.8, 4.1, .055), (1.5, 4.12, .055), (1.0, 4.1, .055)], 3)
LOW = [(1.28, 1.7, .05), (1.28, 2.02, .058), (1.28, 2.66, .062), (1.28, 2.95, .055), (1.28, 3.2, .06), (1.28, 3.8, .06), (1.28, 4.1, .055)]
CROSS = [(-.05, 3.45, .06), (.3, 3.47, .06), (.42, 3.47, .075), (.85, 3.47, .17), (1.0, 3.47, .17), (1.38, 3.47, .06), (1.97, 3.47, .055), (2.35, 3.4, .06), (2.75, 3.1, .055)]
MUD = curve([(.35, 1.22, .055), (.75, 1.4, .02), (1.45, 1.42, .012), (2.1, 1.44, .035), (2.45, 1.75, .06)], 5)
ROOTS = curve([(2.44, 1.35, .06), (2.95, 1.0, .1), (3.72, .93, .13), (4.17, 1.35, .13), (4.2, 1.95, .125), (3.95, 2.45, .11), (3.5, 2.65, .09), (3.05, 2.6, .08), (2.6, 2.75, .06)], 5)
FLARE = curve([(2.52, 1.95, .06), (2.85, 1.78, .1), (3.08, 1.45, .13), (3.12, 1.08, .12)], 5)

TRAILS = {
    'rockery_spiral': dict(p=SPIRAL, w=.13), 'rockery_face': dict(p=FACE, w=.13), 'plank_to_the_rockery': dict(p=HIGHWAY, w=.1), 'cave': dict(p=CAVE, w=.12), 'pond_plank': dict(p=[(.4, 5.9, .05), *PLANK, (-1.85, 5.9, .08)], w=.1), 'pond_ford': dict(p=FORD, w=.13),
    'woodpile': dict(p=HEAP, w=.13), 'woodpile_face': dict(p=SCREE, w=.13), 'wheelbarrow': dict(p=BARROW, w=.12), 'terrace': dict(p=TERRACE, w=.12), 'under_the_shed': dict(p=SHED, w=.12), 'vegetables': dict(p=BED, w=.12), 'bed_to_terrace': dict(p=OVER, w=.1),
    'course_high': dict(p=COURSE, w=.11), 'course_low': dict(p=LOW, w=.12), 'course_cross': dict(p=CROSS, w=.12), 'mud': dict(p=MUD, w=.14), 'roots': dict(p=ROOTS, w=.13), 'root_flares': dict(p=FLARE, w=.13)}
SHOTS = {
    'overview': ((.2, -1.6, 2.6), (.1, 4.2, .1), 68), 'start': ((-.25, .1, .75), (-.1, 3., .15), 66), 'rockery': ((-1.5, 2.9, 1.0), (-2.9, 5.3, .45), 60), 'summit': ((-3.25, 4.9, 1.28), (-.4, 6.1, .2), 70), 'cave': ((-1.3, 6.05, .3), (-2.3, 5.7, .16), 66), 'in_cave': ((-2.2, 5.66, .19), (-3.3, 5.05, .15), 80), 'mud': ((.3, .75, .3), (1.6, 1.5, .05), 66),
    'pond': ((.3, 4.7, .62), (-1.2, 6.1, .1), 66), 'pond_low': ((-.05, 5.3, .16), (-1.7, 5.75, .2), 70), 'woodpile': ((-2.3, .5, .8), (-3.1, 2.1, .3), 62), 'cordwood': ((-3.55, 2.3, .75), (-1.6, 2.7, .5), 66), 'barrow': ((-.5, 1.6, .7), (-1.5, 2.75, .3), 60),
    'terrace': ((.6, 5.6, .85), (1.4, 7.2, .4), 64), 'under_bench': ((.55, 7.4, .4), (2.2, 7.35, .42), 72), 'bed': ((.7, 4.1, .75), (2.2, 5.2, .25), 62), 'bed_low': ((1.25, 4.93, .32), (2.7, 5.1, .28), 70), 'shed_side': ((1.6, 5.2, 1.3), (3.6, 7.2, .9), 60), 'shed': ((3.0, 4.9, .8), (3.8, 6.8, .4), 66), 'under_shed': ((3.72, 6.35, .13), (3.4, 7.4, .12), 76),
    'course': ((.4, 1.0, .8), (1.4, 3., .2), 62), 'pipe': ((1.28, 1.5, .14), (1.28, 3., .16), 66), 'tree': ((2.0, .5, .75), (3.6, 2.0, .25), 64), 'roots': ((2.5, 1.2, .17), (3.6, 1.6, .2), 70), 'path': ((-.3, 1.5, .14), (-.1, 4., .25), 66)}

def land(w):
    X, Y, n1, n2 = w.X, w.Y, w.n1, w.n2; fine = fbm(X * 14, Y * 14, 61)
    w.h = .058 + .02 * n1 + .004 * n2
    # Rockery: a heap of earth in tiers.
    r = np.hypot((X + 3.02) / 1.28, (Y - 5.45) / 1.6) + .07 * n1 + .05 * n2; hill = 1.0 * smooth(1.02, .16, r); hill = .55 * hill + .45 * w.layers(hill, .17, .55, 5); w.h = np.maximum(w.h, hill + .02 * n2)
    # Woodpile: chips and earth under it.
    d, v = w.near([(-3.1, 1.6, .28), (-3.4, 1.9, .39), (-3.56, 2.3, .47), (-3.4, 2.55, .47)]); w.h = np.maximum(w.h, v * smooth(.62, .1, d + .05 * n1))
    # Tree: the ground swells towards it.
    t = np.hypot(X - 3.62, Y - 1.8); w.h += .1 * smooth(1.35, .3, t + .1 * n1)
    pond = w.pool(-.74, 5.76, .86, .6, .032, .13, .16, .8); w.h = np.where(pond < 0, np.minimum(w.h, .04), w.h)
    for p, a, s in ((LEDGE, .14, .05), (SPIRAL, .145, .07), (FACE, .13, .09), (CAVE[-10:], .13, .08), ([(x, y, max(z - .042 * min(1, i / 3), .06)) for i, (x, y, z) in enumerate(HEAP[:-14])], .15, .08), ([(x, y, max(z - .042, .06)) for x, y, z in SCREE[1:]], .15, .08), (ROOTS, .15, .15)): w.carve(p, a, s, .009)
    w.plate(-2.95, 5.42, .17, .16, 1.0, .08)
    d, v = w.near(FORD); inn = pond < .06; w.h = np.where(inn, mix(np.maximum(v - .002 + .01 * fbm(X * 9, Y * 9, 8), .032 - .046), w.h, smooth(.15, .3, d)), w.h); w.level = np.where(w.h > .032 + .03, np.nan, np.where(inn, .032, w.level)); w.carve(FORD[-16:], .14, .08)
    # Mud, with puddles.
    e = np.hypot((X - 1.42) / .86, (Y - 1.42) / .27) + .22 * n1 + .1 * n2; mud = smooth(1.15, .7, e); w.h = mix(w.h, .012 + .016 * n1 + .012 * n2 - .012 * smooth(.022, .012, np.abs(np.abs(Y - 1.42 - .05 * np.sin(X * 3)) - .05)) + .006 * fine, mud); w.level = np.where((mud > .4) & (w.h < .002), .002, w.level)
    # Terrace, its steps, and the bed.
    w.plate(1.025, 7.46, 1.565, .95, .296, .015); w.plate(.3, 6.735, .4, .235, .146, .012); w.plate(2.1, 5., .97, .62, .205, .012)
    for y in np.arange(4.5, 5.6, .235): w.h += np.where((np.abs(X - 2.1) < .95) & (np.abs(Y - 5.) < .6), .012 * np.exp(-((Y - y) / .05) ** 2), 0)
    w.carve([(x, y, z - .02 if 1.2 < x < 3. else z) for x, y, z in BED[3:8]], .12, .07, .01); w.carve(SHED, .13, .06, .006)
    # What covers it: lawn, thin where people and trucks go; leaves under the tree; soil in the beds.
    g = fbm(X * 2.2, Y * 2.2, 71); g2 = fbm(X * 7, Y * 7, 72); w.moss = smooth(-.75, -.2, g + .35 * g2) * .95; way = np.min([w.near(p)[0] for p in (FORD[-16:], CAVE[-14:], [(1.75, 4.2, 0), (.5, 4.2, 0)], TRUNK['ring'], CROSS[-4:], [(-1.22, 1.1, 0), (-1.22, .9, 0)])], 0); w.moss *= mix(.25, 1, smooth(.02, .2, way + .06 * g2 + .05 * g))
    rock = smooth(1.22, 1.05, r); w.moss *= 1 - rock * smooth(-.35, .2, g2 + .3 * g); w.grav = np.maximum(w.grav, rock * smooth(.2, .6, fbm(X * 3.1, Y * 3.1, 73)) * .7)
    for p in (SPIRAL, FACE, LEDGE): d, _ = w.near(p); k = smooth(.17, .08, d + .03 * g2); w.moss *= 1 - .8 * k; w.grav = np.maximum(w.grav, k * smooth(.05, .5, g2 + .3 * g) * .5)
    tree = smooth(1.75, .8, t + .3 * g + .15 * g2); w.moss *= 1 - .9 * tree; w.sand = np.maximum(w.sand, tree * smooth(-.6, .0, g2 + .4))
    for x, y, a, b in ((-3.2, 2.0, 1.1, 1.), (3.9, 7.2, 1.15, .75), (-1.2, 7.2, .7, .6), (-4.7, 5., .35, 3.), (4.7, 5., .22, 3.)): q = smooth(1.15, .7, np.hypot((X - x) / a, (Y - y) / b) + .3 * g + .2 * g2); w.sand = np.maximum(w.sand, q * smooth(-.7, -.1, g2 + .15)); w.moss *= 1 - .85 * q
    w.moss *= 1 - mud; w.mud = np.maximum(w.mud, mud); q = smooth(1.5, .9, e); w.moss *= 1 - .5 * q; border = smooth(.0, .08, X - 3.5 - .06 * n1) * smooth(3.15, 3.4, Y + .1 * n1) * smooth(6.6, 6.4, Y); w.grav = np.maximum(w.grav, border); w.moss *= 1 - border; w.sand *= 1 - .8 * border
    shore = smooth(.2, .02, pond); w.grav = np.maximum(w.grav, shore * .9); w.moss *= 1 - shore
    for x0, x1, y0, y1 in ((1.12, 3.08, 4.38, 5.62), (-.6, 2.65, 6.45, 8.2)): q = smooth(.03, -.02, np.maximum(np.maximum(x0 - X, X - x1), np.maximum(y0 - Y, Y - y1))); w.moss *= 1 - q; w.sand *= 1 - q; w.grav *= 1 - q; w.damp = np.maximum(w.damp, q * (.5 if x0 > 0 else 0) * smooth(-.3, .4, g2))
    course = smooth(.12, -.1, np.maximum(np.abs(X - 1.3) - .85, np.abs(Y - 2.95) - 1.) + .12 * g + .06 * g2); w.moss *= 1 - .75 * course
    w.tint = V(.5, .63, .88) * (1 + .22 * n1 + .22 * fine)[..., None]; bed = (np.abs(X - 2.1) < .98) & (np.abs(Y - 5.) < .63); w.tint = np.where(bed[..., None], w.tint * .55, w.tint)
    w.damp = np.maximum(w.damp, .9 * mud); w.tint *= mix(1, .62, smooth(1.1, .7, np.hypot((X + 3.2) / 1.05, (Y - 2.) / .95)))[..., None]
    old = w.h.copy(); w.tunnel(CAVE[:-9], .135, .2, .05); c = w.whole.covers[-1]; on = c['on'].copy()  # the skin over the cave reaches a little into the ground beside it, so no crack shows
    for _ in range(4): on |= np.roll(on, 1, 0) | np.roll(on, -1, 0) | np.roll(on, 1, 1) | np.roll(on, -1, 1)
    add = on & ~c['on'] & (w.h > old - .012); c['on'] = c['on'] | add; c['top'] = np.where(add, w.h + .001, c['top']); c['bot'] = np.where(add, w.h - .035, c['bot'])

def strew_moss(k, n, box, size, on=None): k.strew('moss', n, box, size, .03, on=on, steep=3.)
def outward(p, c): return [((b[0] + a[0]) / 2, (b[1] + a[1]) / 2, (a[2] + b[2]) / 2, *(lambda n, m: (n * (1 if (m @ n) > 0 else -1)))(V(-(b[1] - a[1]), b[0] - a[0]) / math.hypot(b[0] - a[0], b[1] - a[1]), V((a[0] + b[0]) / 2 - c[0], (a[1] + b[1]) / 2 - c[1]))) for a, b in zip(p, p[1:])]

def rockery(k):
    r = k.rnd; G = k.ground; tone = lambda: V(*[(.74, .88, 1.04), (.84, .92, 1.), (.7, .84, .98)][r.integers(3)]) * r.uniform(.72, 1.08); top = {'dome', 'wedge', 'slab', 'long', 'loaf', 'a', 'b', 'm0', 'm3', 'm4'}; kinds = sorted(top)
    free = [(SPIRAL, .135), (FACE, .13), (LEDGE, .135), (CAVE, .13), ([PLANK[0], PLANK[1]], .13), (FORD, .14), (list(HIGH), .12)]; done = []
    def put(n, x, y, s, top, gap=.3, tl=.2, force=False):
        """One stone with its highest point at `top`. It may reach into a way only if it stays under it."""
        if any(math.hypot(x - a, y - b) < (s + c) * gap for a, b, c in done) and not force: return False
        if k.at('ring', x, y) < .16 + s * .4: return False
        over = False
        for p, wd in free:
            d, zp = (float(v[0]) for v in along(p, np.array([x]), np.array([y])))
            if d > wd + s * .38: continue
            if p is CAVE:  # over the cave it lies on the roof and leaves the way under it free
                if G(x, y) < .3 or top - s * .5 < .27: return False
                over = True
            elif not (zp - .3 < top <= zp + .014): return False
        done.append((x, y, s)); k.rock(n, x, y, s, 0, None, (r.uniform(-tl, tl), r.uniform(-tl, tl)), tone(), top)
        if over: L = k.rocks if s >= .24 else k.small[n]; o = L.pop(); o['hit'] = 'deck'; k.props.append(o); k.small = {q: g for q, g in k.small.items() if g}
        return True
    # The crown, the mouths of the cave, the foot.
    for n, x, y, s, z in (('wedge', -3.16, 5.78, .56, 1.1), ('dome', -3.42, 5.42, .5, 1.05), ('m3', -1.72, 6.26, .36, .36), ('dome', -1.68, 5.62, .42, .3), ('m0', -2.02, 5.5, .42, .5), ('b', -4.1, 5.14, .34, .36), ('m4', -4.02, 4.42, .36, .27), ('m0', -1.98, 4.16, .26, .17), ('m3', -3.1, 3.9, .3, .16), ('loaf', -4.15, 6.55, .4, .3)): put(n, x, y, s, z, force=True)
    # Big stones hold up every way on its outer side, flush with it; then the banks above get theirs.
    for p, lo, hi, sides in ((SPIRAL[2:], .32, .6, (1,)), (LEDGE, .28, .46, (1, -1)), (FACE[1:], .24, .44, (1, -1))):
        for sd in sides:
            for x, y, z, a, b in outward(p, (-3., 5.45)): s = r.uniform(lo, hi); o = .1 + s * .33; put(kinds[r.integers(len(kinds))], x + a * o * sd, y + b * o * sd, s, z + r.uniform(-.015, .013), .29)
    for lo, hi, gap, most in ((.36, .56, .3, 24), (.24, .38, .32, 70), (.14, .24, .36, 120)):
        i = 0
        for _ in range(6000):
            if i >= most: break
            x, y, s = r.uniform(-4.45, -1.6), r.uniform(3.75, 7.1), r.uniform(lo, hi)
            if k.at('steep', x, y) < .7: continue
            around = [G(x + s * .3 * math.cos(t), y + s * .3 * math.sin(t)) for t in np.arange(8) * PI / 4]; i += put(kinds[r.integers(len(kinds))], x, y, s, mix(G(x, y), max(around), .75) + s * r.uniform(.02, .14), gap, .3)
    print('ROCKERY', len(done))
    # On the hard way up: stones to climb over.
    for q in FACE[4:-2:2]: [k.rock(MID[r.integers(7)], q[0] + o * .7 + r.uniform(-.03, .03), q[1] - o * .7 + r.uniform(-.03, .03), r.uniform(.09, .15), r.uniform(.008, .022), None, (0, 0), tone()) for o in (-.1, .08)]
    for q in SPIRAL[6:-8:4]: k.rock(MID[r.integers(7)], q[0] + r.uniform(-.08, .08), q[1] + r.uniform(-.08, .08), r.uniform(.07, .12), r.uniform(.004, .013), None, (0, 0), tone())
    k.scatter(260, (-4.4, -1.6, 3.7, 7.1), SMALL + MID, (.025, .09), (.008, .03), .9, (1., .93, .82), [(p, .1) for p, _ in free[:3]], 1.6); k.scatter(130, (-4.3, -1.7, 3.8, 6.9), SMALL, (.02, .04), (.004, .01), .9, (1., .93, .82), steep=1.2)
    # Somebody hung a string of solar lights through the cave.
    Q = []
    for i, f in enumerate(np.linspace(6, 22, 9)):
        q = CAVE[int(f)]; e = V(*CAVE[int(f) + 1][:2]) - V(*q[:2]); e /= np.linalg.norm(e); a = V(q[0] - e[1] * .1, q[1] + e[0] * .1, q[2] + .125 + .008 * (i % 2)); Q.append(tuple(a))
        if i % 2 == 0: k.bulb(a - V(0, 0, .008), .0055); k.light(a - V(0, 0, .012), (q[0], q[1], q[2] - .1), 1.1, (1, .8, .55), 2.9)
    k.pipe(Q, .0014, 'black', 4)
    # Alpine plants in the gaps.
    n = 0
    for _ in range(3000):
        if n > 64: break
        x, y = r.uniform(-4.35, -1.65), r.uniform(3.75, 7.05)
        if k.at('trunk', x, y) < .2 or math.hypot((x + 3.02) / 1.3, (y - 5.45) / 1.62) > 1.05 or any(math.hypot(x - a, y - b) < c * .33 for a, b, c in done): continue
        n += 1; q = r.integers(6); s = r.uniform(.04, .1); g = G(x, y)
        for _ in range(int(5 + s * 60)): k.plant('moss', x + r.normal(0, s * .5), y + r.normal(0, s * .5), r.uniform(.02, .035), hue=[(1.1, 1.3, .7), (.8, 1.1, .8), (1.3, 1.2, .8)][q % 3])
        if q < 5: flowers(k, x, y, s, int(10 + s * 260), .032, [(1., .35, .62), (.62, .42, 1.), (1.1, 1.05, 1.), (1.2, .85, .12), (.9, .2, .35)][q], r.uniform(.006, .009))
    for x, y, h in ((-2.72, 5.78, .3), (-3.5, 5.24, .26), (-2.75, 4.62, .26), (-3.35, 5.98, .3), (-4.1, 6.2, .34), (-2.2, 6.98, .4), (-3.4, 6.95, .42), (-4.2, 5.6, .3), (-2.95, 4.75, .2)): k.plant(['fern_a', 'shrub', 'fern_b', 'dry_b'][r.integers(4)], x, y, h) if k.at('trunk', x, y) > .2 else None
    grass(k, 170, (-4.4, -1.6, 3.7, 7.1), (.05, .14), 12, .0028, .012, (1.2, 1.15, 1.1), .9, .1)

def pond(k):
    r = k.rnd; G = k.ground
    board(k, *PLANK, .115, .038, GREY, (1.5, 1.45, 1.35), step=.1); [k.rock('slab', x, 5.98, .34, 0, None, (0, 0), (.95, .9, .8), .045) for x in (.1, -1.58)]
    # Stones all round, lying on the edge of the liner.
    a = 0.
    while a < 2 * PI:
        s = r.uniform(.12, .3); x, y = -.74 + (.86 + .09 + r.uniform(-.02, .05)) * math.cos(a), 5.76 + (.6 + .09 + r.uniform(-.02, .05)) * math.sin(a); a += s * 1.05 / .8
        if k.off(x, y, FORD) < .15 + s * .4 or k.off(x, y, list(PLANK)) < .13 + s * .4 or k.at('ring', x, y) < .15 + s * .42 or k.off(x, y, list(CAVE)) < .13 + s * .4: continue
        k.rock((BIG + ['slab', 'm1', 'm2'])[r.integers(9)], x, y, s, 0, None, (r.uniform(-.15, .15), r.uniform(-.15, .15)), V(.95, .92, .86) * r.uniform(.75, 1.1), max(G(x, y), .04) + s * r.uniform(.14, .26))
    k.scatter(150, (-1.75, .25, 5.0, 6.55), SMALL, (.025, .07), (.008, .025), .85, (.95, .93, .9)); [k.rock(MID[r.integers(7)], x, y, s, t) for x, y, s, t in ((-.2, 5.46, .1, .012), (-.62, 5.38, .11, .014), (-.98, 5.46, .1, .012), (-1.2, 5.38, .09, .01))]
    lilies(k, -.75, 5.76, 34, .16, .003); lilies(k, -1.15, 5.74, 26, .12, .003); reeds(k, -.25, 6.22, 60, .08, (.3, .65), .22); reeds(k, -1.3, 6.3, 50, .07, (.3, .7), .25); k.model('rubber_duck_toy', -.42, 5.72, .15, 2.4, .012, 1200, None, None)
    # A clay spout lets water trickle in from the rockery side.
    k.model('watering_can_metal_01', .34, 6.42, .452, 2.2, None, 2600)
    grass(k, 120, (-1.8, .25, 4.85, 6.7), (.06, .18), 12, .0035, .015, (1.2, 1.1, .8), .7, .1); k.strew('fern_a', 8, (-1.7, .2, 6.35, 6.9), (.2, .38), .15); k.strew('peri', 12, (-1.7, .2, 6.3, 7.), (.1, .2), .1)

def woodpile(k):
    r = k.rnd; G = k.ground; h = Heap(k); W = V(1., .93, .85)
    # The stack: round and split logs in rows, on two poles, between stakes.
    x0, x1, y, T = -3.38, -2.16, 2.62, .575
    for q in (-.1, .1): k.rod((x0 - .1, y + q, .06), (x1 + .06, y + q, .06), .028, 'bark', None, 8, (1.9, 1.9, 1.9))
    n = 0; z = .1
    while z < T - .1:
        x = x0 + (.03 if n % 2 else .0)
        while x < x1: s = r.uniform(.04, .058); kd = ['round', 'half', 'quarter', 'quarter'][r.integers(4)]; log(k, (x + s, y + r.uniform(-.018, .018), z + .042 + r.uniform(-.006, .006)), (r.uniform(-.03, .03), 1, r.uniform(-.02, .02)), .33 * r.uniform(.94, 1.04), s * (1.25 if kd == 'quarter' else 1.12 if kd == 'half' else 1), kd, r.uniform(0, 6.3), W * r.uniform(.75, 1.1), None); x += s * 1.72
        z += .077; n += 1
    x = x0 - .02
    while x < x1 + .02: s = r.uniform(.05, .062); h.drop(x + s, y + r.uniform(-.015, .015), PI / 2 + r.uniform(-.04, .04), .34, s, 'half', PI / 2 + r.uniform(-.06, .06), W, top=T + r.uniform(-.006, .006)); x += s * 1.93
    k.box(((x0 + x1) / 2, y, T / 2 - .03), ((x1 - x0) / 2, .1, T / 2 - .03), 'black', tint=(.4, .3, .25)); k.box(((x0 + x1) / 2, y, T / 2 - .015), ((x1 - x0) / 2 + .03, .165, T / 2 - .015), 'none', hit='solid')
    for x, dy in ((x1 + .1, .2), (x1 + .1, -.2), (x0 + .45, .205)): board(k, (x, y + dy, 0), (x + r.uniform(-.03, .03), y + dy, .78 + r.uniform(-.05, .05)), .022, .04, GREY, (1.4, 1.35, 1.3), 'solid', up=(1, 0, 0))
    # Logs laid close on the way over the heap, then the untidy rest thrown round and over it.
    way = HEAP[2:-13]
    for p in (way, SCREE[2:]):
        P, L, at = k._run(p)
        for s in np.cumsum(r.uniform(.04, .066, int(L[-1] / .053))): q, e = at(s), at(min(s + .05, L[-1])) - at(max(s - .05, 0)); yaw = math.atan2(e[1], e[0]) + PI / 2 + r.normal(0, .15); h.drop(q[0] + r.uniform(-.03, .03), q[1] + r.uniform(-.03, .03), yaw, .33 * r.uniform(.8, 1.12), r.uniform(.04, .066), ['half', 'round', 'quarter'][r.integers(3)] if p is not way else ['half', 'half', 'round'][r.integers(3)], PI / 2 + r.uniform(-.12, .12), W, top=q[2] + (r.uniform(-.006, .01) if p is not way else r.uniform(-.006, .009)))
    n = 0
    for _ in range(9000):
        if n >= 170: break
        x, y_ = r.normal(-3.3, .42), r.normal(1.95, .42); yaw = r.uniform(0, PI); e = V(math.cos(yaw), math.sin(yaw)) * .17
        if math.hypot(x + 2.42, y_ - 1.98) < .33 or k.at('h', x, y_) < .12 and r.random() < .75 or any(k.at('trunk', x + a * e[0], y_ + a * e[1]) < .22 for a in (-1, 0, 1)) or any(k.off(x + a * e[0], y_ + a * e[1], p) < .185 for p in (HEAP, SCREE) for a in (-1, -.5, 0, .5, 1)) or (2.4 < y_ + abs(e[1]) and y_ < 2.85 and x > -3.75) : continue
        n += bool(h.drop(x, y_, yaw, .33 * r.uniform(.85, 1.08), r.uniform(.05, .078), ['round', 'half', 'quarter', 'quarter', 'quarter'][r.integers(5)], r.uniform(0, 6.3), W, most=G(x, y_) + .19))
    for _ in range(150): x, y_ = r.normal(-3.2, .6), r.normal(1.7, .55); (k.at('trunk', x, y_) > .1 and math.hypot(x + 2.42, y_ - 1.98) > .24) and log(k, (x, y_, k.ground(x, y_) + .004), (r.normal(), r.normal(), 0), r.uniform(.03, .09), r.uniform(.006, .014), 'quarter', r.uniform(0, 6), W * 1.1, None)
    # The chopping block, with the axe, and a long branch that waits for the saw.
    x, y_ = -2.42, 1.98; g = k.ground(x, y_); log(k, (x, y_, g + .13), (.03, .02, 1), .3, .16, 'round', 0, W); k.model('wooden_axe_03', x + .38, y_ + .15, .632, -1.2, g + .72, 1800, None, None, (PI - .75, 0)); k.model('dead_tree_trunk', -2.9, .62, 1.7, .06, .035, 2600)
    fallen(k, 130, (-4.2, -1.9, 1.1, 3.2)); grass(k, 130, (-4.4, -1.8, .9, 3.3), (.04, .13), 10, .003, .015, clear=.12); k.strew('nettle', 12, (-3.6, -2.2, 2.85, 3.2), (.16, .3), .1); k.strew('fern_b', 5, (-3.7, -2.4, 2.86, 3.1), (.2, .3), .2)

def barrowway(k):
    barrow(k, -1.38, 2.62, .062, 0., .468); r = k.rnd
    [board(k, (-2.26, 2.62 + o, .588), (-1.6, 2.64 + o, .555), .085, .024, GREY, (1.5, 1.42, 1.3)) for o in (-.088, .088)]; board(k, (-1.27, 2.3, .556), (-1.22, 1.14, .062), .115, .026, RAW, (.95, .9, .82)); k.box((-1.25, 1.72, .15), (.09, .03, .1), 'plank', .04, hit='solid', grid=.1)
    k.model('garden_gnome', -.72, 1.72, .6, 2.6, None, 5000); k.model('wooden_bucket_01', -.86, 2.92, .5, .7, None, 2600, None, 'solid'); k.model('planter_pot_clay', -.82, 3.62, .27, 1., None, 1500); pot(k, -1.45, 3.72, k.ground(-1.45, 3.72) + .12, .125, .22, -2.3, True); pot(k, -1.02, 3.5, k.ground(-1.02, 3.5), .09, .16, .3)
    fallen(k, 60, (-2., -.5, .9, 3.9))

def terrace(k):
    r = k.rnd; T = .3; red = (1, 1, 1); G = k.ground
    # Brick walls, laid course by course; the top course on edge.
    def wall(a, b, z, courses, inward, cap=True):
        a, b = V(*a), V(*b); L = np.linalg.norm(b - a); d = (b - a) / L; yaw = math.atan2(d[1], d[0]); o = V(*inward)
        for j in range(courses):
            s = -.0 if j % 2 else .11
            while s < L - .04: e = min(s, L); l = min(.105, max(.03, (min(L, s + .105) - max(0, s - .105)) / 2)); c = a + d * ((max(0, s - .105) + min(L, s + .105)) / 2) + o * .05; brick(k, (c[0] + r.uniform(-.002, .002), c[1] + r.uniform(-.002, .002), z + .0355 + j * .072), yaw + r.uniform(-.012, .012), (l, .05, .0325), red); s += .22
        m = (a + b) / 2 + o * .06; k.box((*m, z + courses * .036), (L / 2, .045, courses * .036), 'stone', yaw, tint=(.75, .8, .95), m=.4, grid=.2)
        if cap:
            for s in np.arange(.037, L - .02, .0745): c = a + d * s + o * .095; brick(k, (*c, z + courses * .072 + .0), yaw + PI / 2 + r.uniform(-.02, .02), (.105, .0325, .012), red, pitch=0)
    wall((-.6, 6.45), (-.1, 6.45), .0, 4, (0, 1)); wall((.7, 6.45), (2.65, 6.45), .0, 4, (0, 1)); wall((2.65, 6.45), (2.65, 7.75), .0, 4, (-1, 0)); wall((-.6, 7.7), (-.6, 6.45), .0, 4, (1, 0)); wall((-.1, 6.95), (-.1, 6.45), .0, 4, (-1, 0), False); wall((.7, 6.45), (.7, 6.95), .0, 4, (1, 0), False)
    for y, z in ((6.42, 0), (6.93, .15)):  # two steps
        for x in np.arange(-.06, .69, .0755): brick(k, (x, y + .105, z + .113), PI / 2 + r.uniform(-.015, .015), (.105, .034, .035), red)
        for x in np.arange(0., .69, .22): brick(k, (x, y + .055, z + .04), r.uniform(-.01, .01), (.105, .05, .036), red)
    # Slabs, not all level, moss in the joints.
    for i, x in enumerate(np.arange(-.36, 2.6, .455)):
        for y in (6.89, 7.345, 7.8):
            if y < 7 and -.2 < x < .8: continue
            slab(k, x + r.uniform(-.004, .004), y + r.uniform(-.004, .004), T + r.uniform(-.001, .005), (.222, .222), .035, r.uniform(-.012, .012), (r.uniform(-.008, .008), r.uniform(-.008, .008)))
    for x in (.05, .35, .6): slab(k, x, 6.77, .1535, (.15, .15), .03, 0, (0, 0))
    board(k, *UP1, .115, .03, RAW, (.9, .86, .8)); board(k, *UP2, .115, .03, RAW, (.9, .86, .8))
    for (a, b) in (UP1, UP2): [board(k, mix(V(*a), V(*b), f) + V(-.1, 0, .006), mix(V(*a), V(*b), f) + V(.1, 0, .006), .008, .006, RAW, (.8, .72, .62), None) for f in np.linspace(.12, .88, 5)]
    bench(k, 1.45, 7.44, T); board(k, *HIGH, .115, .038, GREY, (1.55, 1.5, 1.4), step=.1); brick(k, (-.5, 6.98, .29), .4, tint=red) if 0 else None
    # The big pot without a bottom, and its neighbours.
    a, b = (1.82, 6.8), (1.25, 6.8); R = rot(PI) @ np.array([[0, 0, 1.], [0, 1, 0], [-1, 0, 0]]); lathe(k, (1.8, 6.8, .3 + .155), [(.152, 0), (.165, .3), (.17, .4), (.192, .405), (.192, .47), (.185, .478), (.168, .47), (.15, .39), (.138, .0)], R, TERRA, 30, (1, 1, 1), 'deck')
    [k.rock(SMALL[r.integers(5)], x, 6.8 + s * .17, .06, .022, None, (0, 0), (1, 1, 1), .304) for x in (1.4, 1.7) for s in (-1, 1)]
    for x, y, q, h, kind, ph in ((2.44, 7.58, .15, .26, 'anth_a', .4), (-.42, 7.5, .17, .3, 'shrub', .42), (.42, 7.66, .12, .2, 'cala', .22), (2.5, 6.62, .09, .15, 'moss', .05), (.92, 6.62, .085, .14, None, 0), (-.46, 6.58, .1, .17, 'peri', .16)):
        pot(k, x, y, T + .004, q, h); [k.plant(kind, x + r.normal(0, q * .3), y + r.normal(0, q * .3), ph, T + h * .85) for _ in range(5 if kind != 'moss' else 14)] if kind else None
        if kind in ('moss', 'peri'): flowers(k, x, y, q * .9, 40, .05 if kind == 'moss' else .12, (1., .3, .4) if kind == 'moss' else (.5, .4, 1.), .011, T + h * .87)
    # One fell and broke.
    x, y = .72, 7.12; lathe(k, (.88, 7.05, T + .105), potshape(.12, .2), rot(2.2) @ rot(0, 0, .22) @ np.array([[0, 0, 1.], [0, 1, 0], [-1, 0, 0]]), TERRA, 22, (1, 1, 1), None, loop=False, keep=lambda a, h: not (abs(a - 1.3) < 1. + .35 * math.sin(h * 60) and h > .05)) if 0 else None
    for y in np.arange(7.62, 7.8, .12): k.strew('peri', 16, (-.5, 2.6, y, y + .1), (.18, .32), .1)
    for x in np.arange(-.45, 2.6, .17): lavender(k, x + r.uniform(-.03, .03), 7.83 + r.uniform(-.03, .03), r.uniform(.3, .42))
    fallen(k, 70, (-.5, 2.6, 6.95, 7.6), (.025, .05)); strew_moss(k, 0, (0, 1, 7, 8), (.01, .02))
def lavender(k, x, y, h):
    r = k.rnd; g = k.ground(x, y)
    for i in range(34):
        w, e = r.uniform(0, 2 * PI), r.uniform(.05, .55); d = V(math.cos(w) * e, math.sin(w) * e, 1); l = h * r.uniform(.7, 1.05) * (1 - .25 * e); p = V(x + r.normal(0, .03), y + r.normal(0, .03), g); q = p + d * l; k.rod(p, q, .0013, 'green', .001, 3, (1.6, 1.15, 1.5)); k.rod(q, q + d * r.uniform(.02, .045), .0036, 'white', .002, 5, V(.3, .22, .5) * r.uniform(.8, 1.3))
        if i % 2: leaf(k, mix(p, q, r.uniform(.1, .45)), (math.cos(w * 3), math.sin(w * 3), .9), (0, 0, 1), .05, .005, 'green', (2., 1.35, 2.))

def bed(k):
    r = k.rnd; G = k.ground; S = (1.05, .95, .85); x0, x1, y0, y1 = 1.1, 3.1, 4.35, 5.65
    for j, z in enumerate((.12, .235)):  # sleepers, two high
        for y in (y0 - .02, y1 + .02): board(k, (x0 - .06, y, z), (x1 + .06, y, z), .06, .113, 'plank' if j else GREY, S if j else (1, .95, .9), 'solid')
        for x in (x0, x1): board(k, (x, y0 + .04, z), (x, y1 - .04, z), .06, .113, 'plank', S, 'solid')
    board(k, BED[1], BED[2], .115, .03, GREY, (1.5, 1.4, 1.3)); board(k, BED[8], BED[9], .115, .03, GREY, (1.5, 1.4, 1.3)); board(k, OVER[2], OVER[3], .11, .035, GREY, (1.6, 1.5, 1.4), step=.1)
    k.box((2.15, 5.67, .235), (.12, .05, .008), 'plank', hit='solid'); keep = lambda x, y, d: k.off(x, y, BED) > d and k.off(x, y, OVER[:3]) > d
    for x in np.arange(1.28, 3., .19): keep(x, 4.53, .17) and lettuce(k, x + r.uniform(-.02, .02), 4.53 + r.uniform(-.02, .02), r.uniform(.085, .115), red=0 if int(x * 7) % 3 else 1.)
    for x in np.arange(1.22, 3., .085): keep(x, 4.72, .125) and leek(k, x, 4.72 + r.uniform(-.01, .01), r.uniform(.24, .32))
    for x in np.arange(1.24, 3., .24): keep(x, 5.5, .17) and lettuce(k, x + r.uniform(-.02, .02), 5.5 + r.uniform(-.02, .02), r.uniform(.12, .15), (1.5, 1.45, 1.5), 26)
    for x in np.arange(1.25, 1.9, .1): keep(x, 5.28, .14) and [leaf(k, (x, 5.28, G(x, 5.28)), (math.cos(a), math.sin(a), 1.4), (0, 0, 1), r.uniform(.08, .13), .035, 'green', V(1.7, 1.5, 1.) * r.uniform(.8, 1.2)) for a in r.uniform(0, 6.3, 7)]
    # Canes tied at the top, with beans.
    cx, cy = 2.82, 4.86; top = V(cx, cy - .02, 1.3)
    if 1:
        cx, cy = 1.62, 5.4; top = V(cx, cy, 1.25)
        for a in np.arange(5) * 2 * PI / 5 + .3: p = V(cx + .16 * math.cos(a), cy + .13 * math.sin(a), .2); q = p + (top - p) * 1.1; k.rod(p, q, .005, 'stick', .004, 6, (2., 1.8, 1.5)); [leaf(k, mix(p, q, f) + V(*r.normal(0, .012, 3)), (r.normal(), r.normal(), r.uniform(-.6, .3)), (0, 0, 1), r.uniform(.05, .09), r.uniform(.05, .08), 'green', V(1.5, 1.3, .8) * r.uniform(.7, 1.3)) for f in r.uniform(.05, .85, 24)]
    for x, y in ((1.21, 4.53), (1.17, 4.72), (1.2, 5.5)): k.box((x, y, .27), (.012, .0015, .05), 'white', PI / 2 + r.uniform(-.2, .2), r.uniform(-.12, .12), tint=(1.2, 1.2, 1.1))
    k.model('trowel_01', 2.5, 5.32, .347, .9, .236, 1500, None, None, (.03, .06)); grass(k, 90, (.95, 3.3, 4.2, 5.85), (.05, .12), 10, .003, .012, clear=.12); k.scatter(110, (1.15, 3.05, 4.42, 5.6), SMALL, (.012, .03), (.004, .01), .9, (.75, .65, .5)); k.strew('weed', 12, (.95, 3.4, 4.15, 5.8), (.05, .1))

def shed(k):
    r = k.rnd; x0, x1, y0, y1, F, H = 3.08, 4.9, 6.52, 7.9, .245, 1.95; G = k.ground; W = (1.25, 1.15, 1.02)
    for x in (x0 + .12, (x0 + x1) / 2 + .08, x1 - .15):  # it stands on bricks
        for y in (y0 + .12, y1 - .3):
            if k.off(x, y, SHED) < .2: x += .22
            for j in range(3): [brick(k, (x + (s * .054 if j % 2 else 0), y + (0 if j % 2 else s * .054), .08 + j * .068 - .02), (PI / 2 if j % 2 else 0) + r.uniform(-.05, .05)) for s in (-1, 1)]
    for y in (y0 + .08, (y0 + y1) / 2 - .1, y1 - .2): board(k, (x0, y, F - .02), (x1, y, F - .02), .025, .024, 'plank', (1, 1, 1), None)
    k.box(((x0 + x1) / 2, (y0 + y1) / 2, F - .01), ((x1 - x0) / 2, (y1 - y0) / 2, .01), 'plank', tint=(.9, .85, .8), grid=.15); k.box(((x0 + x1) / 2, (y0 + y1) / 2, (F + H) / 2 - .01), ((x1 - x0) / 2, (y1 - y0) / 2, (H - F) / 2 + .01), 'none', hit='deck')
    # Weatherboards.
    def side(a, b, out, skip=None):
        a, b = V(*a), V(*b); z = F - .03
        while z < H: t = np.array(W) * r.uniform(.8, 1.12); board(k, (*a, z + .06), (*b, z + .06), .067, .016, GREY, t, None, step=.18, up=(*V(*out), .16)); z += .118
    side((x0, y0), (x1, y0), (0, -1)); side((x0, y1), (x0, y0), (-1, 0))
    for x, y in ((x0, y0), (x1, y0)): k.box((x, y, (F + H) / 2), (.03, .03, (H - F) / 2 + .02), GREY, tint=(1.4, 1.3, 1.2), grid=.15)
    dx0, dx1 = 3.9, 4.6  # door
    for i in range(6): x = dx0 + (i + .5) * (dx1 - dx0) / 6; board(k, (x, y0 - .03, F + .02), (x, y0 - .03, 1.86), .056, .02, 'plank', (1.7, 2.1, 1.9), None, step=.16, up=(0, -1, 0))
    for z in (.45, 1.55): board(k, (dx0 + .02, y0 - .05, z), (dx1 - .02, y0 - .05, z), .045, .02, 'plank', (1.6, 2., 1.8), None, up=(0, -1, 0))
    k.rod((dx0 + .07, y0 - .055, 1.02), (dx0 + .07, y0 - .1, 1.02), .014, 'black', None, 8); k.box((dx0 + .2, y0 - .06, .45), (.16, .003, .015), 'black'); k.box((dx0 + .2, y0 - .06, 1.55), (.16, .003, .015), 'black')
    for s in (-1, 1): k.box(((x0 + x1) / 2, (y0 + y1) / 2 + s * (y1 - y0 + .16) / 4, H + .15), ((x1 - x0) / 2 + .08, (y1 - y0 + .16) / 4 / math.cos(.36) + .01, .008), 'black', 0, -s * .36, tint=(2.2, 2.1, 2.), faces='xXyYzZ', grid=.2)
    for s in (0,): k.put(GREY, [(x0 - .005, y0, H - .02), (x0 - .005, y1, H - .02), (x0 - .005, (y0 + y1) / 2, H + .3)], [[0, 2, 1]], [(0, 0), (3, 0), (1.5, 1)], W)
    slab(k, 4.25, 6.25, .15, (.24, .16), .04, .03); [brick(k, (4.25 + a, 6.25 + b, .08), r.uniform(-.1, .1), (.105, .05, .0325)) for a in (-.12, .12) for b in (-.08, .08)]
    # Things that end up beside and under a shed.
    k.model('rubber_boots', 4.62, 6.3, .373, 3.3, None, 2200, '_dirty_l') ; k.model('rubber_boots', 4.75, 6.36, .373, 2.9, None, 2200, '_dirt_r'); k.model('rusted_spade_01', 3.33, 6.44, 1.1, .1, .06, 1800, None, None, (-.12, .05)); k.model('planter_pot_clay', 4.3, 7.1, .27, 1., None, 1500, tilt=(0, 0))
    for i in range(9): z = .062 + .0 + i * .066; [brick(k, (3.42 + s * .115 + r.uniform(-.006, .006), 6.36 + (0 if i % 2 else 0) - .0, z), r.uniform(-.06, .06)) for s in (-1, 1)] if i < 0 else None
    for q in ((4.4, 7.0, .3), (4.1, 7.42, .8)): board(k, (q[0] - .4, q[1], .1), (q[0] + .3, q[1] + q[2] * .3, .09), .05, .025, 'plank', (.9, .9, .9), 'solid')
    fallen(k, 90, (3.1, 4.5, 6.0, 7.5)); k.strew('fern_a', 6, (4.0, 4.6, 5.9, 6.4), (.15, .25), .12); grass(k, 80, (3.0, 4.6, 5.9, 6.55), (.05, .16), 10, clear=.1)

def fence(k):
    r = k.rnd; x = 4.8; t = lambda: V(1.35, 1.25, 1.12) * r.uniform(.78, 1.15); y = -.6
    while y < 6.45:
        w = .062 + r.uniform(-.004, .004); g = k.ground(min(x, 4.99), max(y, .02)); s = .022 if int(y * 7.4) % 2 else 0; h = 1.42 + r.uniform(-.015, .015); board(k, (x - s, y, g - .03), (x - s + r.uniform(-.006, .006), y + r.uniform(-.006, .006), h), w, .016, GREY, t(), None, step=.17, up=(-1, 0, 0)); y += .118
    for z in (.45, 1.22): board(k, (x + .02, -.7, z), (x + .02, 6.5, z), .035, .03, GREY, (1.1, 1., .9), None, up=(-1, 0, 0), step=.5)
    for y in np.arange(-.5, 6.5, 1.72): board(k, (x + .06, y, 0), (x + .06, y, 1.5), .045, .09, GREY, (1.2, 1.1, 1.), None, up=(-1, 0, 0), step=.2)
    k.box((x, 3., .8), (.03, 3.6, .8), 'none', hit='solid')
    # Ivy climbs over it.
    for y0, n, h in ((3.6, 260, 1.45), (.5, 170, 1.3), (5.6, 120, 1.0)):
        for _ in range(n): f = r.uniform(0, 1); z = .3 + f * h; y = y0 + r.normal(0, .12 + .3 * f); leaf(k, (x - .035 - r.uniform(0, .05), y, z), (-.45, r.normal(0, .8), r.uniform(-1, .3)), (-1, 0, .3), r.uniform(.05, .085), r.uniform(.05, .08), 'green', V(.9, .95, .8) * r.uniform(.55, 1.5))
        [tube(k, [(x - .03, y0 + a * f + .02 * math.sin(f * 9), .25 + h * f) for f in np.linspace(0, 1, 8)], .006, .002, 'stick', 5, (1.3, 1.1, .9)) for a in (-.4, -.1, .2, .5)]
    # A spare board, slabs and the spade lean on it.
    for i in range(3): slab(k, 4.68 - i * .05, 4.62 + .03 * i, .43, (.22, .22), .04, PI / 2, (1.32, 0))
    k.strew('fern_a', 14, (4.35, 4.7, .6, 6.2), (.22, .4), .2, steep=2); k.strew('shrub', 9, (4.4, 4.75, 3.2, 6.), (.25, .4), .25, steep=2); k.strew('nettle', 16, (4.4, 4.75, .5, 6.), (.2, .36), .1, steep=2); k.strew('peri', 20, (4.35, 4.7, .5, 6.), (.1, .2), .1, steep=2)

def tree(k):
    r = k.rnd; x, y = 3.62, 1.8; B = V(1.75, 1.95, 2.); G = k.ground; P = [(x + dx, y + dy, z) for z, dx, dy in ((-.1, 0, 0), (.1, 0, 0), (.3, .01, .01), (.6, .02, .02), (1., .04, .02), (1.6, .05, 0), (2.4, 0, .03), (3.3, -.05, .1), (4.2, .02, .15))]; R = [.46, .37, .31, .285, .27, .26, .25, .24, .22]
    n = 28; ph = r.uniform(0, 6, 5); V_, U = [], []
    for j, (p, q) in enumerate(zip(P, R)):
        for i in range(n + 1): w = i % n / n * 2 * PI; f = max(0, 1 - p[2] / .75) ; e = q * (1 + f * (.17 * math.cos(5 * w + ph[0]) + .1 * math.cos(3 * w + ph[1])) + .025 * math.sin(9 * w + j * .7) + .02 * math.sin(17 * w + j)); V_.append((p[0] + e * math.cos(w), p[1] + e * math.sin(w), p[2])); U.append((i / n * 3, p[2] / .6))
    k.put('bark', V_, [t for j in range(len(P) - 1) for i in range(n) for a in (j * (n + 1) + i,) for t in ([a, a + 1, a + n + 2], [a, a + n + 2, a + n + 1])], U, B, 'solid')
    # Roots that creep out over the ground and dive under.
    def root(a, L, rad, bend, fork=True, at=None, off=.3):
        q = V(x + off * math.cos(a), y + off * math.sin(a)) if at is None else V(*at); pts = []; w = a; m = max(5, int(L / .07))
        for i in range(m + 1):
            f = i / m; rr = rad * (1 - .8 * f); bury = mix(.55, -.35, smooth(.0, .3, f)) if at is None else -.2; bury -= .9 * smooth(.75, 1., f) - .15 * math.sin(i * 1.1 + a * 3); bury = min(bury, mix(-.75, .6, smooth(.2, .42, k.w.ring[int(np.clip(q[1] / CELL, 0, C.D - 1)), int(np.clip((q[0] - C.X0) / CELL, 0, C.W - 1))]))); bury = min(bury, mix(-.7, .6, smooth(.13, .3, min(k.off(*q, ROOTS), k.off(*q, FLARE) + .05)))); hh = G(*q) + rr * bury + (.05 * (1 - f / .22) if f < .22 and at is None else 0); pts.append((*q, hh)); w += bend * .07 + r.normal(0, .16); q = q + V(math.cos(w), math.sin(w)) * L / m
            if fork and i in (m // 3, m // 2 + 1): root(w + r.choice([-1, 1]) * r.uniform(.45, .9), L * r.uniform(.35, .6), rr * .7, r.uniform(-1, 1), False, q)
        tube(k, pts, rad * .9, rad * .16, 'bark', 9, B * r.uniform(.85, 1.15) * V(1.1, 1., .9), 'solid', .25, bumps=.1)
    for a, L, rad, b in ((3.35, 1.35, .075, .5), (2.75, 1.3, .065, -.6), (3.95, 1.25, .07, .4), (4.7, 1.0, .06, -.5), (5.35, .9, .055, .5), (2.1, 1.1, .07, .6), (1.4, 1.0, .06, -.4), (.6, .8, .05, .5), (3.65, 1.1, .045, -.8), (2.45, .95, .04, .7), (-.1, .75, .05, 0), (3.05, .9, .035, .9)): root(a, L, rad, b)
    # Its limbs go up into the leaves you see overhead.
    n0 = k.solid.n, len(k.solid.v)
    for a, d in ((.4, (.7, .3, 1.)), (2., (-.5, .7, 1.)), (3.6, (-.8, -.3, 1.1)), (5., (.3, -.8, 1.))):
        p = V(*P[-2]) + V(0, 0, .3 * r.uniform(0, 2)); pts = [p]; d = V(*d)
        for i in range(8): p = p + d / np.linalg.norm(d) * .34; d = d + r.normal(0, .13, 3) + V(0, 0, -.02); pts.append(p)
        tube(k, pts, .13, .04, 'bark', 9, B, None, .3); [k.crown(*pts[i], .5, 3, (1.15, 1.1, .7)) for i in (3, 5, 6, 7, 8)]
        [k.branch(pts[i], (r.normal(), r.normal(), .3), .035, .5, 1, B) for i in (3, 5, 6)]
    k.crown(x, y + .15, 5.4, .9, 14, (1.15, 1.1, .7))
    for L in (k.solid.v, k.solid.t, k.solid.u, k.solid.c): del L[n0[1]:]  # k.branch makes upright twigs solid: overhead they would stand on the ground as invisible walls
    k.solid.n = n0[0]
    k.scatter(70, (2.4, 4.5, .7, 2.9), SMALL, (.02, .05), (.005, .018), .9, (.8, .75, .65)); fallen(k, 560, (2.1, 4.6, .55, 3.2), (.02, .052)); grass(k, 70, (2.6, 4.5, .55, 3.1), (.05, .15), 10, clear=.12)
    for _ in range(46): a, b = r.uniform(2.6, 4.5), r.uniform(.6, 3.); w = r.uniform(0, 6.3); l = r.uniform(.06, .22); g = G(a, b); k.rod((a, b, g + .004), (a + l * math.cos(w), b + l * math.sin(w), G(a + l * math.cos(w), b + l * math.sin(w)) + .006), .0028, 'stick', .001, 5, (1.2, 1.1, 1.), rough=.006)
    k.strew('fern_a', 12, (2.7, 4.5, .55, 2.9), (.18, .34), .2)

def course(k):
    r = k.rnd; G = k.ground; NEW = (.98, .93, .86); OLDW = (1.5, 1.42, 1.3)
    for a, b in (RAMP1, RAMP2):  # two boards side by side, with battens
        for s in (-.058, .058): board(k, V(*a) + V(s, 0, 0), V(*b) + V(s, 0, 0), .055, .022, RAW, NEW)
        [board(k, mix(V(*a), V(*b), f) + V(-.11, 0, .006), mix(V(*a), V(*b), f) + V(.11, 0, .006), .009, .0065, RAW, V(.85, .75, .62), None) for f in np.arange(.1, .97, .12)]
        m = mix(V(*a), V(*b), .5 if a[1] < 2 else .5); [brick(k, (m[0] + s, m[1], .06 + .0325 + .066 * j), r.uniform(-.1, .1), tint=(1, 1, 1)) for j in range(1) for s in (-.0,)]
    board(k, SPANB[0], SPANB[1], .115, .034, GREY, OLDW, step=.1); [board(k, (x, 2.86, .39), (x, 3.04, .39), .008, .006, RAW, (.85, .75, .62), None) for x in np.arange(.98, 1.65, .11)] if 0 else None
    for x, y in ((.72, 3.), (1.92, 3.)):  # towers of bricks with a slab on top
        for j in range(4):
            for u in (-1, 1):
                for v in (-1, 0, 1): a, b = (u * .125, v * .15) if j % 2 else (v * .15, u * .125); brick(k, (x + a + r.uniform(-.006, .006), y + b + r.uniform(-.006, .006), .052 + .033 + j * .067), (0 if j % 2 else PI / 2) + r.uniform(-.05, .05))
        slab(k, x, y, .378, (.3, .3), .05, r.uniform(-.03, .03), (0, 0))
    # Low road: a drain pipe half sunk in earth, a field of bricks.
    pipe(k, (1.28, 2.04, .06), (1.28, 2.64, .062), .125, .011, TERRA, (.95, .9, .85), 26); [k.rock(MID[r.integers(7)], 1.28 + s * .155, y, .1, .045, None, (0, 0), (.8, .75, .65)) for s in (-1, 1) for y in (2.14, 2.34, 2.54)]
    for j, y in enumerate(np.arange(3.26, 3.8, .125)):
        for i, x in enumerate((1.13, 1.29, 1.45)): x += .05 * (j % 2) - .02; abs(y - 3.47) > .09 and brick(k, (x, y, G(x, y) + r.uniform(-.021, -.002)), r.choice([0, PI / 2]) + r.uniform(-.35, .35), pitch=r.uniform(-.1, .1), roll=r.uniform(-.1, .1))
    # Across: a ramp of a board, logs, down the other side.
    board(k, (.32, 3.47, .062), (.8, 3.47, .172), .12, .024, 'plank', (1.6, 1.6, 1.6)); board(k, (1.02, 3.47, .172), (1.4, 3.47, .062), .12, .024, 'plank', (1.6, 1.6, 1.6))
    for i, x in enumerate((.835, .915, .995)): log(k, (x, 3.47, .132), (r.uniform(-.05, .05), 1, 0), .3, .044, 'round', 0, (1, .95, .9))
    [brick(k, (x, 3.47 + s * .1, .065), PI / 2 + r.uniform(-.1, .1), tint=(1, 1, 1)) for x in (.86, .97) for s in (-1, 1)]
    # Left over: bricks, a crooked pile of slabs, a gate of canes with a rag.
    for j in range(4): [brick(k, (2.44 + s * .115 + r.uniform(-.01, .01), 3.82 + r.uniform(-.01, .01) + t * .054, .085 + j * .067), r.uniform(-.07, .07)) for s in (-1, 1) for t in ((-1, 1) if j < 3 else (-1,))]
    for i in range(6): brick(k, (1.72 + r.uniform(-.12, .15), 2.2 + r.uniform(-.25, .25), .08), r.uniform(0, 3), roll=r.uniform(-.1, .1))
    for j in range(4): slab(k, .5 + r.uniform(-.02, .02), 3.88 + r.uniform(-.02, .02), .1 + j * .044, (.21, .21), .04, r.uniform(-.12, .12), (r.uniform(-.01, .01), r.uniform(-.01, .01)))
    for s in (-1, 1): k.rod((1.28 + s * .2, 1.82, 0), (1.28 + s * .19, 1.83, .42), .005, 'stick', .004, 6, (2., 1.8, 1.5))
    k.pipe([(1.09, 1.83, .4), (1.2, 1.83, .372), (1.36, 1.83, .372), (1.47, 1.83, .4)], .0015, 'rope', 4); [k.put('red' if i % 2 else 'white', [(1.12 + i * .05, 1.83, .392 - .02 * math.sin((i + .5) / 7 * PI)), (1.16 + i * .05, 1.83, .392 - .02 * math.sin((i + .9) / 7 * PI)), (1.14 + i * .05, 1.834, .335)], [[0, 2, 1]], [(0, 0)] * 3, (1.2, 1.2, 1.2)) for i in range(7)]
    grass(k, 130, (.2, 2.4, 1.7, 4.2), (.03, .09), 9, clear=.12); fallen(k, 50, (.2, 2.4, 1.7, 4.2))

def build(k):
    k.w.ring = k.w.trunk.copy(); keep_free(k, {n: t for n, t in TRAILS.items() if n not in ('terrace', 'course_high', 'bed_to_terrace', 'plank_to_the_rockery', 'pond_plank')}); r = k.rnd; G = k.ground
    rockery(k); pond(k); woodpile(k); barrowway(k); terrace(k); bed(k); shed(k); fence(k); tree(k); course(k)
    k.solid.v = [np.minimum(v, (99, 99, 2.4)) for v in k.solid.v]  # the tree goes on, but what tyres feel must fit into 3.2 m
    # The path of slabs up the middle, sunk into the lawn, and grass that grows over their edges.
    P, L, at = k._run(TRUNK['path'])
    for s in np.arange(.3, L[-1] - .12, .47): p, e = at(s), at(s + .05) - at(s - .05); slab(k, p[0] + r.uniform(-.015, .015), p[1], G(*p[:2]) + .006, (.215, .215), .04, math.atan2(e[1], e[0]) + r.uniform(-.05, .05), (r.uniform(-.02, .02), r.uniform(-.02, .02)))
    # The hose: a coil that somebody dropped, then across the lawn.
    c = V(-1.0, 3.98) if 0 else V(2.95, 3.95); pts = [(c[0] + (.2 + .012 * math.sin(i)) * math.cos(i * .7), c[1] + (.19 + .014 * math.cos(i * 1.3)) * math.sin(i * .7), G(*c) + .008 + .0021 * i + .006 * (i % 3)) for i in range(46)]; tube(k, curve(pts, 2), .0095, .0095, 'green', 7, (1.5, 1.25, .8), None, bumps=0.); k.box((*c, .09), (.2, .19, .03), 'none', hit='solid')
    hose(k, [(c[0] - .2, c[1] - .02), (2.6, 3.7), (2.2, 3.55), (1.7, 3.86), (.95, 3.75), (.75, 4.05), (.55, 4.45), (.2, 4.05), (-.35, 3.72), (-.62, 3.95), (-.55, 4.2), (-.2, 4.62), (.1, 4.78)]); k.rod((.1, 4.78, .075), (.17, 4.8, .078), .012, 'yellow', .016, 9)
    # Lawn: short blades everywhere, longer ones where the mower does not reach.
    grass(k, 1500, (-4.6, 3.6, .3, 4.4), (.016, .036), 9, .0028, .03, (1.5, 1.2, .7), .9, .07, 'moss'); grass(k, 260, (-1.8, 1.1, 4.3, 6.4), (.016, .036), 9, .0028, .03, (1.5, 1.2, .7), .9, .07, 'moss'); grass(k, 330, (-4.75, 4.6, .12, .6), (.06, .17), 11, .0033, .02, (1.4, 1.2, .75), .7, .1); grass(k, 260, (-4.85, -4.38, .2, 7.7), (.07, .2), 11, .0033, .02, (1.4, 1.2, .75), .7, .1, steep=2.5); grass(k, 120, (-1.9, -.65, 6.5, 7.7), (.07, .2), 11, .0033, .02, clear=.1)
    for x, y in ((-1.9, 2.0), (-.7, 1.2), (.2, 2.4), (-1.0, 4.62), (-2.6, 3.2), (.75, .5), (-3.9, 3.9), (-.6, 2.5), (1.9, .6), (-1.75, 3.35)):  # daisies and clover
        for _ in range(9): a, b = x + r.normal(0, .14), y + r.normal(0, .14); k.at('trunk', a, b) > .17 and (k.rod((a, b, G(a, b)), (a, b, G(a, b) + .04), .0008, 'green', None, 3, (1.4, 1.2, .8)), flowers(k, a, b, .002, 1, .042, (1.15, 1.12, 1.1), .0095, heart=(1.2, .8, .05)))
    k.strew('weed', 60, (-4.5, 3.5, .3, 6.5), (.03, .07), on='moss'); k.strew('moss', 260, (-4.5, 4.4, .3, 6.5), (.012, .026), on='moss'); k.strew('fern_a', 10, (-4.85, -4.5, 3.4, 7.6), (.25, .42), .3, steep=2.5); k.strew('shrub', 12, (-4.9, -4.55, .3, 7.7), (.25, .45), .3, steep=2.5); k.strew('nettle', 26, (-4.85, -4.45, .4, 7.7), (.15, .32), .1, steep=2.5); k.strew('fern_a', 12, (-1.8, -.65, 6.9, 7.8), (.22, .42), .18, steep=2.5); k.strew('anth_a', 5, (-1.8, -.7, 6.9, 7.7), (.25, .4), .25, steep=2.5); k.strew('shrub', 10, (-4.4, -1.7, 7.35, 7.85), (.25, .45), .25, steep=2.5); k.strew('shrub', 9, (-4.5, 4.4, .08, .35), (.18, .32), .3, steep=2.5)
    k.scatter(150, (-4.4, 4.5, .4, 7.2), SMALL, (.018, .045), (.004, .014), .9, (.9, .87, .8), steep=.7); k.scatter(90, (3.5, 4.5, 3.2, 6.4), SMALL, (.03, .06), (.008, .02), .9, (1, .97, .92)); fallen(k, 160, (-4.5, 2.4, .4, 7.2), (.025, .055))
    for y in np.arange(3.3, 6.0, .2): brick(k, (3.47 + .015 * math.sin(y * 5), y, .055), PI / 2 + r.uniform(-.08, .08), roll=r.uniform(-.1, .1)) if abs(y - 5.15) > .22 and k.at('trunk', 3.47, y) > .22 else None
