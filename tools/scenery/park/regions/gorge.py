"""The gorge: a dark wet cliff with a waterfall in four drops, a cave behind the lowest one, a gallery half way up that
passes in front of the second one, and a road along the top."""
import math
import numpy as np
import frame as C
from frame import *
from regions.village import *
from regions.village import dome, rot, keep_free, cavern, join
from regions import village as V_

NAME, BOUNDS = 'gorge', (-3., 3., 9.3, 14.)
STREAM = curve([(.28, 13.12, 1.0), (.14, 12.75, .996), (0., 12.42, .99), (0., 12.1, .985)], 5)
RIVER = curve([(0., 10.75, .09), (-.12, 10.42, .078), (-.02, 10.15, .064), (-.3, 9.8, .047), (-.36, 9.5, .04), (-.62, 9.12, .028)], 6)
FALLS = [(.12, .46, 13.42, 1.57, 1.0), (-.19, .19, 12.12, .985, .6), (-.17, .17, 11.7, .6, .425), (-.21, .21, 11.36, .42, .09)]  # x from, x to, y, top, bottom
CAVE = curve([(1.38, 11.15, .11), (1.2, 11.42, .11), (.85, 11.56, .11), (.4, 11.56, .115), (0., 11.55, .12), (-.4, 11.56, .12), (-.85, 11.55, .115), (-1.15, 11.4, .11), (-1.35, 11.12, .11)], 4)
CAVEWAY = curve([(1.58, 9.8, .05), (1.56, 10.2, .08), (1.52, 10.7, .1), (1.38, 11.15, .11)], 4)[:-1] + CAVE + curve([(-1.35, 11.12, .11), (-1.46, 10.8, .1), (-1.42, 10.4, .08), (-1.5, 9.92, .05)], 4)[1:]
INNER = curve([(-.5, 11.56, .12), (-.82, 11.68, .16), (-1.06, 11.9, .27), (-1.4, 12.06, .42), (-1.8, 12.08, .56), (-2.2, 11.9, .57), (-2.42, 11.52, .54), (-2.5, 11.2, .447)], 4)
LEDGE = curve([(-2.28, 10.2, .12), (-2.52, 10.62, .22), (-2.54, 11.08, .4), (-2.3, 11.45, .54), (-1.85, 11.62, .61), (-1.2, 11.66, .63), (-.72, 11.8, .65), (-.38, 11.92, .66)], 5)
LEDGE2 = curve([(.4, 11.92, .66), (.72, 11.76, .67), (1.1, 11.6, .68), (1.5, 11.5, .69), (1.85, 11.47, .71), (2.2, 11.46, .7), (2.44, 11.38, .63), (2.62, 11.15, .54)], 5)
CLIMB = curve([(2.3, 9.6, .07), (2.6, 10.05, .11), (2.74, 10.55, .28), (2.7, 11.0, .47), (2.44, 11.38, .63), (2.08, 11.64, .76), (1.66, 11.86, .87), (1.32, 12.05, .96), (1.2, 12.3, 1.09), (1.02, 12.52, 1.195), (.8, 12.58, 1.195)], 5)
ROAD_E = curve([(3.0, 12.6, 1.35), (2.5, 12.66, 1.32), (1.9, 12.6, 1.27), (1.3, 12.6, 1.23), (.72, 12.58, 1.19)], 4)
ROAD_W = curve([(-.66, 12.56, 1.12), (-1.1, 12.5, 1.1), (-1.7, 12.56, 1.05), (-2.3, 12.5, 1.0), (-3.0, 12.5, .95)], 4)
SPAN = ((.72, 12.58, 1.19), (-.66, 12.56, 1.12))
TOPFORD = curve([(1.46, 11.97, .92), (1.2, 12.12, .99), (.95, 12.24, 1.03), (.65, 12.27, 1.01), (.3, 12.28, .96), (0., 12.29, .945), (-.3, 12.28, .96), (-.64, 12.3, 1.02), (-1.0, 12.46, 1.09), (-1.4, 12.53, 1.08)], 5)
SUMMIT = curve([(2.75, 12.62, 1.33), (2.4, 12.75, 1.34), (2.0, 13.0, 1.41), (1.5, 13.18, 1.5), (1.05, 13.4, 1.58), (.82, 13.6, 1.6)], 5)
LADDER = ((-1.06, 11.73, .64), (-1.06, 12.44, 1.085))
BOULD = curve([(-2.05, 10.05, .07), (-2.05, 10.45, .1), (-1.88, 10.85, .13), (-1.55, 11.05, .12), (-1.3, 11.22, .11), (-1.05, 11.46, .11)], 5)
SPRAY = curve([(1.53, 10.55, .095), (1.2, 10.4, .1), (.8, 10.28, .09), (.4, 10.2, .05), (0., 10.2, .03), (-.4, 10.24, .05), (-.85, 10.36, .09), (-1.2, 10.42, .09), (-1.42, 10.6, .09)], 5)

TRAILS = {
    'clifftop': dict(p=[(2.8, 12.62, 1.335)] + ROAD_E[2:] + ROAD_W[:-2] + [(-2.8, 12.5, .966)], w=.13),
    'top_ford': dict(p=TOPFORD, w=.12),
    'behind_the_fall': dict(p=CAVEWAY, w=.12),
    'inner_climb': dict(p=INNER, w=.11),
    'gallery': dict(p=LEDGE + LEDGE2, w=.11),
    'climb': dict(p=CLIMB, w=.12),
    'summit': dict(p=SUMMIT, w=.12),
    'ladder': dict(p=[(-1.06, 11.62, .64), LADDER[0], LADDER[1], (-1.06, 12.56, 1.095)], w=.085),
    'boulders': dict(p=BOULD, w=.13),
    'spray_ford': dict(p=SPRAY, w=.13),
}
SHOTS = {
    'front': ((.3, 8.5, 1.0), (0., 12.0, .72), 62),
    'pool': ((.95, 9.95, .3), (-.1, 11.7, .5), 66),
    'west': ((-2.4, 9.4, .9), (.2, 12.1, .62), 62),
    'truck': ((-1.1, 10.05, .16), (.1, 11.7, .55), 72),
    'cave': ((.62, 11.6, .24), (-.5, 11.5, .2), 78),
    'cave_east': ((1.45, 10.7, .2), (.8, 11.7, .2), 60),
    'inner': ((-2.4, 11.5, .68), (-1.6, 12.12, .58), 74),
    'chamber': ((.05, 11.5, .22), (.8, 11.82, .18), 76),
    'gallery': ((-1.35, 11.62, .76), (.1, 11.98, .72), 66),
    'top': ((1.55, 12.45, 1.42), (-.5, 12.62, 1.12), 70),
    'summit': ((1.0, 13.62, 1.78), (-.4, 11.2, .5), 74),
    'ladder': ((-1.5, 10.8, 1.0), (-1.1, 12.2, .8), 55),
    'topford': ((-.75, 12.2, 1.2), (.4, 12.75, 1.05), 72),
}

def lip(w, x0, x1, y, top, bottom, back=.16, front=.12):
    """Makes the rock drop straight under a waterfall."""
    s = smooth(.07, .0, np.maximum(x0 - w.X, w.X - x1)); up = (w.Y >= y) & (w.Y < y + back); dn = (w.Y < y - .001) & (w.Y > y - front); t = smooth(y + back, y + back * .4, w.Y); w.h = np.where(up & (s > 0), mix(w.h, top - .022 + .006 * w.n2, s * t), w.h); w.h = np.where(dn & (s > 0), np.minimum(w.h, mix(w.h, bottom - .05, s)), w.h)
    w.level = np.where(up & (s > .6), top, w.level); w.level = np.where(dn & (w.h < bottom), bottom, w.level); w.damp = np.maximum(w.damp, smooth(.5, .1, np.hypot(np.maximum(np.maximum(x0 - w.X, w.X - x1), 0), np.maximum(np.abs(w.Y - y) - .1, 0))))

def land(w):
    X, Y, n1, n2 = w.X, w.Y, w.n1, w.n2
    # Folds that lean and break off, like in the old park.
    vx = X + .6 * (Y - 12) * noise(X * .7, Y * 0, 34) + .13 * fbm(X * 2, Y * 3.5, 35); fold = .17 * ridged(vx * 3.1, 31, Y * .8) + .09 * ridged(vx * 7.5, 32, Y * 2.2) + .03 * ridged(vx * 19, 33, Y * 5) + .07 * fbm(X * 3, Y * 3, 36)
    top = .95 + (X + 3) / 15 + .05 * n1; foot = 11.36 - .42 * smooth(1.5, 2.7, np.abs(X)) + .05 * n1
    front = .055 + .035 * n1 + .014 * n2 + .13 * smooth(10.5, 11.5, Y + .3 * n1) * smooth(.4, 1., np.abs(X)) + .05 * smooth(.25, .8, fbm(X * 1.8, Y * 1.8, 81))
    wall = top * smooth(foot, foot + .62, Y - .13 + fold) ** .8 * (1 + .5 * (fold - .13) * smooth(12.6, 12.0, Y)); wall = .3 * wall + .7 * w.layers(wall + .05 * fbm(X * 3.3, Y * 3.3, 15), .1, .66, 12)
    high = (.36 + .22 * noise(X * 1.1, 0 * Y, 7) + .1 * noise(X * 3.1, Y, 8)) * smooth(12.85, 13.6, Y + .8 * (fold - .12)) + .04 * n1 * smooth(12.4, 12.8, Y); peak = .3 * smooth(13.35, 13.95, Y + fold - .1)
    w.h = np.maximum(front, wall) + np.maximum(high, 0) + peak; w.h = np.where(Y > 11.5, np.minimum(w.h, 1.86), w.h)
    # Towers of rock that stand in front of the cliff, and the summit beside the spring.
    for x, y, a, b, h, s in ((-.78, 11.38, .2, .16, .5, 21), (.72, 11.36, .19, .15, .46, 22), (-2.88, 11.9, .3, .4, 1.12, 24), (2.2, 10.75, .26, .34, .34, 25), (1.0, 13.62, .55, .34, 1.63, 26), (-1.72, 11.42, .16, .16, .42, 27), (-2.16, 11.26, .2, .17, .33, 28), (1.62, 11.3, .17, .15, .5, 29), (2.02, 11.22, .22, .17, .4, 30), (2.34, 11.02, .16, .2, .3, 31), (2.5, 10.62, .13, .24, .2, 33)): w.raise_(dome(w, x, y, a, b, h, s, .45, .2) + .02 * n2)
    # Water, from the top down.
    w.river([(.29, 14.1, 1.58), (.29, 13.38, 1.57)], .16, .05, .5, .1); e = w.pool(.28, 13.17, .4, .23, 1.0, .1, .06, .5); q = w.h.copy(); w.river(STREAM, .19, .045, .45, .12); join(w, e, q, 1.0); w.pool(0., 11.93, .43, .2, .6, .1, .06, .4)
    d = np.maximum(np.abs(X) - .3, np.abs(Y - 11.53) - .16); w.h = mix(.405 + .012 * n2, w.h, smooth(0, .07, d)); w.level = np.where(d < .06, np.nan, w.level)
    for x, y, a, b, t in ((-.27, 11.5, .13, .15, .1), (.28, 11.46, .14, .13, .12), (-.3, 11.68, .12, .08, .16), (.3, 11.66, .13, .1, .15), (.02, 11.44, .06, .05, .035)): q = smooth(1., .3, np.hypot((X - x) / a, (Y - y) / b) + .2 * n2); w.h = np.where(Y > 11.36, w.h + t * q, w.h)
    e = w.pool(0., 10.98, .78, .42, .09, .15, .16, .8); q = w.h.copy(); w.river(RIVER, .24, .05, .4, .16); join(w, e, q, .09)
    # Ways.
    for p, a in ((ROAD_E, .15), (ROAD_W, .15), (SUMMIT, .14), (LEDGE, .13), (LEDGE2, .12), (CLIMB, .135), ([(-1.06, 11.62, .635), LADDER[0], LADDER[1], (-1.06, 12.5, 1.095)], .11)): w.carve(p, a, .06, .008)
    w.plate(.86, 13.56, .17, .15, 1.6, .06); w.plate(-1.06, 11.66, .16, .1, .636, .05)
    for p, a in ((CAVEWAY[:9], .15), (CAVEWAY[-9:], .15), (BOULD[:-8], .18)): w.carve(p, a, .1, .012)
    for p, a in ((TOPFORD, .13), (SPRAY, .17)): keep = w.level.copy(); w.carve(p, a, .08, .01); w.level = np.where(keep > w.h, keep, np.nan)
    w.carve(CLIMB[8:], .13, .06, .008); w.carve(list(INNER[-8:]) + list(LEDGE[10:1:-1]), .14, .05, .008)
    for x0, x1, y, t, b in FALLS: lip(w, x0, x1, y, t, b); w.fall((x0, y - .012), (x1, y - .012), t, b, 1.)
    w.level = np.where((Y > 11.37) & (Y < 11.7), np.nan, w.level)
    # What covers it.
    st = np.hypot(*np.gradient(w.h, C.CELL)); flat = 1 - smooth(.3, .8, st); g = fbm(X * 3.3, Y * 3.3, 83); wet = smooth(1.5, .3, np.hypot(X, (Y - 11.6) * .75))
    w.moss = np.maximum(w.moss, smooth(1.5, .5, st) * smooth(-.3, .2, g) * mix(.8, 1, wet)); w.grav = np.maximum(w.grav, flat * smooth(.1, .5, fbm(X * 2.3, Y * 2.3, 84)) * .85); w.mud = np.maximum(w.mud, flat * smooth(.0, .5, fbm(X * 1.6, Y * 1.6, 85)) * smooth(11.4, 10.8, Y) * .8); w.damp = np.maximum(w.damp, wet * (.55 + .5 * g))
    for p in (CAVEWAY, BOULD, SPRAY, CLIMB, LEDGE, LEDGE2, ROAD_E, ROAD_W, SUMMIT): d, _ = w.near(p); t = smooth(.17, .06, d + .035 * n2); w.moss *= 1 - .85 * t; w.grav = np.maximum(w.grav, t * smooth(-.4, .3, g) * .8); w.mud = np.maximum(w.mud, t * smooth(.2, -.3, g) * .7)
    base = mix(np.array([.13, .145, .165]), np.array([.2, .2, .185]), smooth(-.4, .5, noise(X * .8, Y * 1.4, 86))[..., None]) * (1 + .3 * n1 + .22 * n2)[..., None]; rust = smooth(.25, .6, fbm(vx * 3.5, Y * .8, 87)) * smooth(.4, 1.2, st); base = mix(base, np.array([.3, .2, .13]), .5 * rust[..., None]); algae = smooth(.3, .6, fbm(vx * 5, Y * .6, 89)) * wet; w.tint = mix(base, np.array([.1, .16, .07]), .65 * algae[..., None])
    # The cave: a passage behind the lowest fall, open towards it, a chamber, and a shaft that climbs to the gallery.
    cavern(w, [(CAVE, .145), ([(0., 11.52, .12), (0., 11.36, .12)], .2), ([(.62, 11.66, .11), (.74, 11.74, .11)], .2), (INNER, .125)], .22)
    w.level = np.where((Y > 11.37) & (Y < 11.69) & (np.abs(X) < 1.6), np.nan, w.level)
    rim(w)

def shrine(k, x, y, z, yaw, s=1.):
    """A small stone lantern."""
    c = (.5, .54, .48); R = rot(yaw)
    for (a, b, e, h) in ((.034, .034, .008, .008), (.012, .012, .04, .026), (.028, .028, .07, .006), (.04, .04, .118, .006), (.026, .026, .13, .007), (.01, .01, .144, .009)): k.stone((x, y, z + e * s), (a * s, b * s, h * s), yaw, c, None, .02)
    [k.stone(np.array([x, y, z + .094 * s]) + R @ [i * .02 * s, j * .02 * s, 0], (.005 * s, .005 * s, .018 * s), yaw, c, None, .02) for i in (-1, 1) for j in (-1, 1)]; k.bulb((x, y, z + .092 * s), .01 * s); k.light((x, y, z + .09 * s), (x + R[0, 1] * -.3, y - R[1, 1] * .3, z - .05), 1.5, angle=2.8); k.box((x, y, z + .07 * s), (.03 * s, .03 * s, .07 * s), 'none', yaw, hit='solid')
def crystal(k, x, y, z, n, s, col=((.35, .75, .8), (.5, .6, .85))):
    for _ in range(n): d = np.array([k.rnd.normal(0, .5), k.rnd.normal(0, .5), 1.]); d /= np.linalg.norm(d); l = s * k.rnd.uniform(.5, 1.2); p = np.array([x + k.rnd.normal(0, s * .4), y + k.rnd.normal(0, s * .4), z - .01]); c = np.array(col[k.rnd.integers(2)]) * k.rnd.uniform(.9, 1.5); k.rod(p, p + d * l, l * .15, 'white', l * .13, 6, c); k.rod(p + d * l, p + d * l * 1.3, l * .13, 'white', .0008, 6, c * 1.2)

def build(k):
    keep_free(k, TRAILS); r = k.rnd; G = k.ground; low = (.5, .52, .54); wet = (.38, .4, .42); box = (-3., 3., 9.3, 14.)
    # Ways: the hanging bridge above the second fall, the gallery's bridge in its spray, the ladder.
    k.bridge(k.sag(*SPAN, .03, 16), .1, 'plank')
    for x, y, z in ((.74, 12.58, 1.19), (-.68, 12.56, 1.12)):
        for s in (-1, 1): k.rod((x, y + s * .125, G(x, y + s * .125) - .04), (x, y + s * .122, z + .17), .011, 'stick', .009, 7, (.55, .46, .38)); q = .32 if x > 0 else -.32; k.rod((x, y + s * .122, z + .15), (x + q, y + s * .19, G(x + q, y + s * .19)), .002, 'rope', None, 4)
        k.rod((x, y - .14, z + .15), (x, y + .14, z + .15), .007, 'stick', None, 6, (.55, .46, .38))
    walk(k, [(-.5, 11.88, .657), (-.38, 11.92, .66), (.4, 11.92, .66), (.52, 11.87, .664)], .1, 'r', .22, (.5, .52, .46)); k.ladder(*LADDER, .085)
    # What falls down the shelf over the cave, between the third drop and the last.
    N, M = 10, 12; V, U = [], []
    for j in range(M + 1):
        for i in range(N + 1): f, q = i / N * 2 - 1, j / M; x = f * (.2 - .035 * math.sin(q * 5)) + .012 * math.sin(q * 9); y = 11.35 + .35 * q; V.append((x, y, max(G(x, y) + .008, .418) + .012 * (1 - f * f) + .005 * math.sin(i * 2.1 + j * 1.3) - .03 * (j == 0))); U.append((q * 1.2, i / N * .8))
    k.put('paint:stream', V, [t for j in range(M) for i in range(N) for a in (j * (N + 1) + i,) for t in ([a, a + 1, a + N + 2], [a, a + N + 2, a + N + 1])], U, (.85, .95, .95))
    for n, x, y, s, z, t in (('m3', -.33, 11.24, .3, .0, .3), ('m4', .36, 11.23, .3, .0, .34), ('m0', -.24, 11.3, .17, .0, .16), ('b', .25, 11.29, .17, .0, .14), ('m4', -.3, 12.1, .24, .75, .24), ('m3', .3, 12.1, .24, .8, .2), ('m0', -.02, 13.46, .26, 1.4, .24), ('m4', .58, 13.44, .26, 1.4, .24),): k.rock(n, x, y, s, t, None, (r.uniform(-.3, .3), r.uniform(-.3, .3)), wet, z)
    # Boulders: heroes placed by hand, the rest strewn.
    for n, x, y, s, t in (('dome', -.98, 10.95, .62, .34), ('wedge', .98, 10.92, .58, .3), ('slab', -.62, 10.52, .42, .13), ('m0', .62, 10.62, .36, .17), ('loaf', .12, 10.86, .26, .13), ('b', -.24, 10.98, .22, .125), ('m4', .52, 9.96, .3, .12), ('a', -.72, 9.92, .28, .1), ('long', -2.42, 10.95, .5, .22), ('dome', 2.2, 10.72, .5, .26), ('wedge', 1.98, 10.2, .4, .17), ('m3', .3, 12.0, .2, .1), ('m4', -.34, 12.06, .2, .12), ('m0', .58, 13.2, .26, .14), ('m4', -.1, 13.22, .24, .13), ('b', .24, 12.92, .14, .05), ('m3', -.24, 12.1, .2, .16), ('m4', .25, 12.12, .18, .13)): k.rock(n, x, y, s, t, tone=wet if abs(x) < 1.1 else low)
    k.scatter(34, (-2.9, 2.9, 9.4, 11.4), BIG + ['loaf', 'dome'], (.24, .44), (.08, .2), .72, low, steep=2.); k.scatter(24, (-2.9, 2.9, 11.6, 13.9), BIG, (.24, .4), (.08, .2), .8, low, steep=2.5); k.scatter(170, (-2.9, 2.9, 9.4, 11.5), BIG + MID, (.1, .22), (.03, .1), .72, low, steep=2.); k.scatter(130, (-2.9, 2.9, 11.5, 13.9), MID + BIG, (.08, .2), (.03, .09), .75, low, steep=3.); k.scatter(400, box, SMALL + MID, (.03, .09), (.01, .035), .9, low, steep=1.1); k.scatter(240, box, SMALL, (.02, .045), (.004, .012), .9, low, trunk=False)
    cling(k, 74, (-2.95, 2.95, 9.6, 12.4), (.09, .3), low); cling(k, 30, (-2.95, 2.95, 12.7, 13.95), (.12, .36), low)
    # The boulder garden on the way to the cave: rocks to climb over.
    for q in BOULD[2:-6]: [k.rock((MID + ['m3', 'm4', 'a'])[r.integers(10)], q[0] + o + r.uniform(-.04, .04), q[1] + r.uniform(-.06, .06), r.uniform(.09, .15), r.uniform(.006, .02), tone=low) for o in (-.13, .01, .14)]
    for q in SPRAY[8:-8:2] + CAVE[6:-6:5]: k.rock(MID[r.integers(7)], q[0] + r.uniform(-.1, .1), q[1] + r.uniform(-.08, .08), r.uniform(.06, .1), r.uniform(.004, .014), tone=wet)
    # Fallen trees: one jammed in the gorge, one across the river.
    for a, b, rad in (((.95, 12.0, 1.02), (.62, 10.55, .2), .034), ((-.86, 10.66, .2), (.66, 10.47, .16), .03), ((-1.3, 13.2, 1.3), (-.5, 12.95, 1.22), .026)): k.rod(a, b, rad, 'bark', rad * .7, 11, (.5, .48, .34), .3, None, .02); d = np.array(b) - np.array(a); [k.branch(mix(np.array(a), np.array(b), f), (r.normal(0, .6), r.normal(0, .6), .7), rad * .25, .09, 2) for f in (.45, .6, .72, .86, .97)]; [k.plant('fern_b', *(mix(np.array(a), np.array(b), f)[:2]), r.uniform(.04, .07), mix(a[2], b[2], f) + rad * .8) for f in r.uniform(.05, .95, 9)]
    # Lamps, crystals and a miner's things in the cave.
    crystal(k, .66, 11.86, .12, 9, .06); crystal(k, .86, 11.76, .12, 6, .045); k.light((.7, 11.78, .3), (.68, 11.86, .1), 1.6, (.35, .8, 1.), 2.4); crystal(k, -.62, 11.72, .13, 5, .035)
    for x, y, z in ((.95, 11.68, .27), (-.3, 11.69, .28), (-1.12, 11.98, .42), (-1.62, 12.16, .66)): k.rod((x, y, z + .03), (x, y, z), .001, 'black', None, 3); k.bulb((x, y, z), .008); k.light((x, y, z - .012), (x + .05, y - .1, z - .3), 2.4, angle=2.9)
    k.pipe([(1.2, 11.5, .3), (.95, 11.68, .3), (.4, 11.7, .315), (-.3, 11.69, .31), (-.8, 11.78, .33), (-1.12, 11.98, .45), (-1.62, 12.16, .69)], .0015, 'black', 4); heap(k, .52, 11.76, .115, 3, .04)
    for x, y, yaw in ((1.13, 11.46, .95), (-1.1, 11.44, -.95)):
        R = rot(yaw); g = .11; P = lambda u, v, e: np.array([x, y, g + e]) + R @ [u, v, 0]; [k.rod(P(s * .135, v, -.03), P(s * .115, v, .2), .012, 'bark', .01, 8, (.8, .65, .5)) for s in (-1, 1) for v in (0, .1)]; [k.rod(P(-.15, v, .2), P(.15, v, .205), .013, 'bark', None, 8, (.8, .65, .5)) for v in (0, .1)]; k.logs(P(-.13, .05, .225), P(.13, .05, .228), .009, .06, 6); lantern(k, *P(.0, -.02, .165), 2., tall=0)
    # Along the gallery and the road: railings, stone lanterns, a look-out over the falls, a keeper's hut.
    def fence(p, side, off=.13, tone=(.55, .47, .38), h=.07):
        q = []; p = [np.array(a, float) for a in p]
        for i, a in enumerate(p): d = p[min(i + 1, len(p) - 1)] - p[max(i - 1, 0)]; o = np.array([-d[1], d[0], 0]) / math.hypot(d[0], d[1]) * side * off; b = a + o; q.append(b + [0, 0, h * r.uniform(.85, 1.1)]); k.rod((*b[:2], a[2] - .05), q[-1], .0045, 'stick', None, 5, np.array(tone) * r.uniform(.8, 1.2))
        for z, rad in ((0, .003), (-.028, .0024)): [k.rod(a + [0, 0, z], b + [0, 0, z + r.uniform(-.005, .005)], rad, 'stick', None, 5, np.array(tone) * r.uniform(.8, 1.2)) for a, b in zip(q, q[1:]) if r.random() < .9]
    fence(LEDGE[14:33:2], -1); fence(LEDGE2[4:18:2], -1, .12); fence(ROAD_E[2:12:1], -1 if ROAD_E[0][0] < 0 else 1, .15); fence(ROAD_W[4:17:1], 1, .15); fence(CLIMB[14:30:2], 1, .13); fence(SUMMIT[8:-3:2], 1, .13)
    for x, y, yaw in ((-1.25, 12.74, 0.), (1.55, 12.8, 0.), (-1.95, 11.8, 0), (.86, 11.9, .3), (-2.62, 12.7, 0), (.62, 13.78, 0), (2.75, 12.86, .2)): shrine(k, x, y, G(x, y) - .004, yaw, 1.1)
    walk(k, [(-1.62, 12.42, 1.075), (-1.6, 12.1, 1.08), (-1.58, 11.86, 1.08)], .11, 'lr', 9, OLD, brace=False); [k.rod((-1.6 + s * .1, 11.86, 1.07), (-1.6 + s * .08, 12.06, .8), .007, 'stick', None, 6) for s in (-1, 1)]; k.rod((-1.7, 11.85, 1.14), (-1.47, 11.85, 1.14), .003, 'stick', None, 5); lantern(k, -1.69, 11.88, 1.08, 1.5)
    g = 1.12; [k.stone((-1.95 + a, 12.98 + b, g - .03), (.04, .04, .06), 0, (.45, .46, .44)) for a in np.linspace(-.2, .2, 6) for b in (-.15, .15)]; house(k, -1.95, 13.0, g + .02, 0, .2, .14, .19, 'shingle', (.62, .5, .42), 'solid', lit='yX', door='y', pitch=.7); heap(k, -1.64, 12.86, 0, 4, .05, 1); heap(k, -2.24, 12.82, 0, 3, .04, 1)
    # The gauge on the river and a small pump house.
    x, y = .5, 9.86; k.box((-.46, 10.5, .13), (.004, .016, .1), 'white', .3); [k.box((-.46 - .0045, 10.5, .06 + .02 * i), (.0004, .012 if i % 5 == 0 else .007, .0015), 'black', .3) for i in range(9)]
    X, Yy = 2.12, 10.08; house(k, X, Yy, G(X, Yy), -.6, .13, .1, .15, 'iron', (.6, .62, .56), 'solid', lit='yx', door='y'); k.pipe([(X - .1, Yy - .06, .12), (1.72, 10.02, .085), (1.1, 10.12, .1), (.7, 10.4, .08), (.55, 10.7, .04)], .009, 'rust', 7)
    for a, b, s in ((1.98, 9.9, .026), (2.04, 9.86, .02), (1.99, 9.9, .018)): crate(k, a, b, G(a, b) + (.043 if s < .019 else 0), s, r.uniform(0, 1.5))
    keg(k, 2.32, 9.98, G(2.32, 9.98)); keg(k, 2.34, 10.05, G(2.34, 10.05), yaw=.8); coil(k, 2.2, 9.9, G(2.2, 9.9)); k.rod((1.86, 9.95, G(1.86, 9.95) - .02), (1.86, 9.95, .3), .006, 'stick', None, 6); lantern(k, 1.9, 9.93, G(1.9, 9.93), 1.6)
    heap(k, 2.02, 10.32, 0, 6, .06, 1); [k.rod((-1.95 + .03 * i, 9.86, G(-1.95, 9.86) + .012 + .018 * (i % 2)), (-1.75 + .03 * i, 10.02, G(-1.75, 10.02) + .014 + .018 * (i % 2)), .012, 'bark', None, 7, WARMW) for i in range(4)]
    sign(k, 1.76, 10.0, 0); sign(k, -1.7, 10.18, 3.); sign(k, 1.65, 12.42, 0, arrow=-1); sign(k, -2.6, 10.05, .4)
    # Green: ferns and moss in the cracks, vines over the lips, firs on top.
    for x0, x1, yy, t, b in FALLS[1:]:
        for s, q in ((-1, x0 - .06), (1, x1 + .06)): k.hang(q + s * .03, yy + .02, t + .015, 5, .05, (.08, .22)); [k.plant('fern_a', q + s * r.uniform(0, .1), yy + r.uniform(0, .08), r.uniform(.05, .09)) for _ in range(4)]
    for x in r.uniform(-2.6, 2.6, 54):
        if abs(x) < .32: continue
        ys = np.arange(11.2, 12.45, .02); hs = np.array([G(x, y) for y in ys]); j = int(np.argmax(np.diff(hs)[:-2])); hs[min(j + 2, len(hs) - 1)] - hs[j] > .06 and k.hang(x, ys[j + 1], hs[min(j + 2, len(hs) - 1)] + .01, 3, .05, (.06, .2), (.9, 1, .6))
    for p, s in ((LEDGE[10:], -1), (LEDGE2[:-6], -1), (CLIMB[14:26], 1), (ROAD_W[3:], 1)): # creepers over the edges of the ways
        for a, b in zip(p, p[2:]): d = np.array(b[:2]) - np.array(a[:2]); o = np.array([-d[1], d[0]]) / np.hypot(*d) * s * .155; r.random() < .6 and k.hang(a[0] + o[0], a[1] + o[1], a[2] + .012, 1, .05, (.08, .22), (.9, 1, .6)); r.random() < .35 and k.plant('fern_a', a[0] + o[0], a[1] + o[1], r.uniform(.04, .08), a[2] - .02, .4)
    for x, y, h in ((-2.75, 13.4, .7), (-2.45, 13.65, .85), (-1.5, 13.55, .7), (-.95, 13.75, .85), (-.45, 13.6, .6), (-1.1, 13.1, .42), (1.55, 13.65, .75), (2.05, 13.5, .85), (2.6, 13.2, .7), (2.8, 13.7, .8), (1.3, 12.84, .36), (-2.75, 12.85, .45), (.02, 13.78, .5), (-.42, 12.9, .3), (2.45, 13.8, .5), (-2.35, 12.88, .3), (2.88, 10.2, .7), (2.35, 11.05, .5), (-2.85, 9.75, .5), (-2.88, 10.6, .55), (2.0, 11.2, .42), (1.85, 9.45, .45), (1.05, 9.5, .4), (-1.2, 9.5, .5), (-2.0, 9.6, .4)):
        if k.at('trunk', x, y) > .22: pine(k, x, y, h, tone=(.36, .56, .36))
    k.crown(*k.branch((-2.24, 10.86, G(-2.24, 10.86) - .03), (.2, -.2, 1), .022, .17, 2)[0], .08, 3, (.8, 1, .6))
    tufts(k, 420, box, (.015, .045), 'moss'); tufts(k, 90, (.6, 2.8, 12.7, 13.9), (.015, .05))
    for kind, n, s, on, hue, st in (('fern_a', 140, (.05, .12), 'moss', (1, 1, .9), 1.7), ('fern_b', 70, (.04, .1), None, (1, 1, .9), 1.6), ('moss', 90, (.012, .035), 'moss', (1, 1, 1), 1.6), ('cala', 14, (.05, .08), 'moss', (1, 1, 1), 1), ('anth_b', 20, (.04, .08), 'damp', (1, 1, 1), 1.5), ('nettle', 50, (.05, .09), 'moss', (1, 1, 1), 1.2), ('peri', 30, (.03, .06), None, (1, 1, 1), 1.8), ('weed', 25, (.03, .06), None, (1, 1, 1), 1.2), ('shrub', 16, (.08, .14), None, (1, 1, 1), 1)): k.strew(kind, n, box, s, on=on, hue=hue, gap=.045, steep=st)
