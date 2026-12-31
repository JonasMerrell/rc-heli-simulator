"""A rocky shore at low tide: a headland of layered pale rock with orange lichen, a sea cave right through it and a
lighthouse on top; an arch to a stack and a rope bridge from there; ledges with tide pools, a cove with a stranded
boat, a lagoon, dunes and a jetty. The sea goes on beyond the far and the right edge as a sheet, behind a reef."""
import math, sys
import numpy as np
import frame as C
from frame import *
from regions.village import rot, keep_free, cavern, rim, cling, both, walk, deck, lantern, crate, coil, rope_net, keg, dome
NAME, BOUNDS = 'coast', (X0, X1, Y0, Y1)
SEA = .10
GREYED = (.86, .86, .84)  # driftwood grey

# ==== The lines ==================================================================================================
SHORE = [(-5.4, 6.95), (-3.8, 7.), (-2.6, 6.68), (-1.5, 6.68), (-.95, 6.72), (-.5, 7.05), (1.6, 7.0), (2.9, 6.85), (3.22, 6.3), (3.3, 5.35), (4.1, 4.85), (5.4, 4.75)]
INLET = [(-.05, 8.4, .62), (-.1, 7.2, .52), (-.08, 6.25, .46), (.12, 5.4, .43), (.34, 4.7, .34), (.45, 4.05, .3), (.45, 3.72, .19)]
GUT = [(1.3, 8.4, .4), (1.28, 7.0, .3), (1.22, 6.3, .22), (.85, 5.72, .22), (.3, 5.4, .3)]
CLIFF = curve([(-4.12, 1.95, .27), (-4.26, 2.5, .33), (-4.3, 3.2, .45), (-4.26, 3.9, .62), (-4.18, 4.5, .79), (-3.98, 4.95, .87), (-3.62, 5.32, 1.0), (-3.2, 5.6, 1.16), (-2.75, 5.62, 1.26), (-2.4, 5.4, 1.3)], 5)
NORTHWEST = curve([(-3.55, 6.96, .245), (-4.0, 6.84, .3), (-4.28, 6.45, .4), (-4.34, 5.9, .56), (-4.3, 5.35, .7), (-4.2, 4.85, .82)], 5)
STAIR = curve([(-1.05, 2.95, .17), (-1.2, 3.25, .22), (-1.62, 3.5, .38), (-2.15, 3.62, .6), (-2.62, 3.74, .78), (-2.86, 4.0, .9), (-2.66, 4.32, 1.02), (-2.2, 4.48, 1.13), (-1.98, 4.8, 1.24), (-2.18, 5.16, 1.3)], 5)
RIDGE = curve([(-2.2, 5.3, 1.3), (-1.85, 5.66, 1.14), (-1.45, 5.95, .93), (-1.05, 6.1, .775)], 5)
ARCH = curve([(-1.05, 6.1, .775), (-.75, 6.14, .795), (-.35, 6.21, .815), (.05, 6.29, .775), (.42, 6.38, .695), (.7, 6.43, .65)], 4)
HANG = ((1.03, 6.42, .648), (1.74, 6.28, .45))
CAVE = curve([(-3.12, 3.3, .2), (-3.05, 3.8, .16), (-2.8, 4.4, .082), (-2.52, 5.0, .068), (-2.44, 5.6, .07), (-2.48, 6.2, .13), (-2.5, 6.62, .19)], 5)
CAVE_IN = [(-3.0, 2.05, .24), (-3.1, 2.6, .235), (-3.12, 3.3, .2)]
CAVE_EAST = curve([(-2.55, 4.85, .07), (-2.05, 4.66, .085), (-1.5, 4.7, .115), (-1.1, 4.66, .145)], 5)
SEAWALK = [(-3.55, 6.96, .245), (-2.5, 6.86, .215), (-1.35, 6.86, .2), (-1.12, 6.83, .185)]
UNDER = curve([(-1.12, 6.83, .175), (-.86, 6.62, .11), (-.72, 6.3, .068), (-.68, 5.9, .066), (-.64, 5.45, .074), (-.66, 5.0, .11), (-.7, 4.5, .145), (-.66, 4.0, .15), (-.5, 3.5, .13)], 5)
LOG = ((-.34, 4.5, .175), (1.02, 4.74, .2))
BOULD = curve([(1.02, 3.55, .115), (1.12, 3.95, .135), (1.22, 4.35, .16), (1.3, 4.74, .195), (1.55, 5.12, .26), (1.9, 5.42, .33), (2.12, 5.8, .385), (2.02, 6.2, .44)], 5)
SHELF = curve([(3.05, 4.0, .16), (2.72, 4.35, .21), (2.42, 4.7, .27), (2.36, 5.15, .325), (2.2, 5.65, .37), (2.0, 6.05, .43), (1.86, 6.27, .45)], 5)
JETTY = [(3.88, 4.32, .225), (3.9, 4.7, .27), (3.93, 6.45, .275)]; TURN = curve([(3.93, 6.45, .275), (3.89, 6.74, .276), (3.71, 6.92, .278), (3.42, 6.94, .279)], 4); JETTY2 = [(3.42, 6.94, .279), (2.95, 6.93, .28), (2.6, 6.66, .33), (2.38, 6.44, .4)]
LEDGES = curve([(-1.42, .88, .145), (-1.75, 1.15, .22), (-2.2, 1.34, .32), (-2.75, 1.38, .37), (-3.3, 1.44, .35), (-3.72, 1.64, .28), (-3.95, 1.8, .26)], 5)
POOLS = curve([(-1.2, 2.45, .17), (-1.6, 2.72, .27), (-2.1, 2.84, .37), (-2.6, 2.78, .37), (-3.0, 2.5, .25)], 5)
DUNE = curve([(2.94, 1.92, .56), (3.2, 2.12, .585), (3.38, 2.5, .53), (3.5, 2.95, .37), (3.62, 3.45, .23), (3.7, 3.75, .19)], 5); STEPS = ((2.02, 1.62, .15), (2.94, 1.92, .56))
BOAT, BYAW, BL, BB, BH, BROLL = np.array([.12, 2.13, .118]), .62, .62, .2, .235, .1
bx, by = math.cos(BYAW), math.sin(BYAW); on_boat = lambda s, z: (BOAT[0] + bx * s, BOAT[1] + by * s, z)
HULL = [on_boat(-1.02, .14), on_boat(-.62, .19), on_boat(.1, .2), on_boat(.5, .385), on_boat(.68, .395), on_boat(1.3, .15)]
WADE = curve([(-.5, 3.5, .13), (-.1, 3.0, .15), (.3, 2.95, .14), (.9, 3.1, .13), (1.35, 3.0, .12), (1.75, 2.86, .1), (2.2, 2.95, .075), (2.7, 3.2, .075), (3.0, 3.55, .13), (3.1, 3.98, .16)], 5)
TRAILS = {
    'cliff_path': dict(p=CLIFF, w=.13), 'stairway': dict(p=STAIR, w=.12), 'ridge_and_arch': dict(p=RIDGE + ARCH[1:], w=.12),
    'rope_bridge': dict(p=[(.55, 6.41, .67), *HANG, (1.98, 6.2, .445)], w=.095), 'sea_cave': dict(p=CAVE_IN + CAVE[1:] + [(-2.5, 6.86, .215)], w=.12), 'cave_east': dict(p=CAVE_EAST + [(-.7, 4.5, .145)], w=.12),
    'sea_walk': dict(p=SEAWALK, w=.1), 'northwest_climb': dict(p=NORTHWEST, w=.12), 'under_the_arch': dict(p=UNDER, w=.13), 'log_bridge': dict(p=[(-.66, 4.38, .148), *LOG, (1.3, 4.74, .195)], w=.09),
    'boulders': dict(p=BOULD, w=.13), 'reef_shelf': dict(p=SHELF, w=.13), 'jetty': dict(p=[(3.84, 3.85, .19)] + JETTY + TURN[1:] + JETTY2[1:] + [(2.1, 6.2, .44)], w=.12), 'ledges': dict(p=LEDGES, w=.13), 'tide_pools': dict(p=POOLS, w=.13),
    'dune_steps': dict(p=[(1.72, 1.52, .14), *STEPS] + DUNE[1:], w=.12), 'boat': dict(p=HULL, w=.1), 'lagoon_shore': dict(p=WADE, w=.13),
}
SHOTS = {
    'start': ((0., -.45, .95), (-.1, 3.2, .25), 66), 'overview': ((1.6, -.6, 2.2), (-.6, 4.6, .2), 62), 'headland': ((-.2, 2.6, .9), (-2.4, 5.0, .75), 66), 'cave': ((-3.12, 2.55, .36), (-2.8, 4.6, .16), 70), 'incave': ((-2.72, 4.55, .22), (-2.42, 6.6, .17), 76),
    'arch': ((.75, 4.7, .5), (-.35, 6.4, .5), 66), 'under': ((-.62, 4.9, .2), (-.45, 6.6, .36), 72), 'top': ((-3.75, 4.3, 1.75), (-1.0, 6.4, .7), 72), 'bridge': ((1.95, 5.75, .85), (.2, 6.5, .58), 64), 'jetty': ((4.45, 4.0, .75), (3.4, 6.9, .2), 66),
    'boat': ((1.35, 1.35, .62), (.05, 2.3, .2), 62), 'pools': ((-2.4, .45, .85), (-2.5, 2.2, .25), 66), 'poolclose': ((-1.75, 2.35, .52), (-2.3, 3.0, .36), 62), 'dunes': ((1.55, .95, .55), (3.3, 2.3, .4), 66), 'truck': ((-.25, 1.0, .19), (1.2, 4.4, .25), 74), 'seawalk': ((-1.0, 7.3, .5), (-2.7, 6.7, .25), 68), 'shelf': ((3.35, 4.1, .8), (1.7, 5.9, .3), 64), 'lagoon': ((1.2, 2.45, .45), (2.2, 3.7, .1), 66),
}
LIGHTHOUSE = (-2.93, 5.12, 1.3)
WET_POOLS = [(-2.2, 1.47, .17, .1, .03), (-3.12, 1.36, .19, .09, .033), (-2.66, 1.5, .1, .06, .025), (-2.1, 3.08, .26, .13, .05), (-2.62, 2.98, .13, .1, .03), (-1.8, 2.86, .11, .08, .025), (2.75, 5.3, .22, .17, .05), (1.88, 5.82, .13, .12, .03), (2.62, 5.95, .16, .12, .04), (2.72, 4.78, .12, .1, .025), (-3.75, 2.6, .16, .1, .03)]

def shore(w):
    """Distance to the sea, negative in it."""
    s = [(*p, 0.) for p in SHORE]; d, _ = w.near(s); d = np.where(w.Y > np.interp(w.X, [p[0] for p in SHORE], [p[1] for p in SHORE]), -d, d)
    for q in (INLET, GUT): e, r = w.near(q); d = np.minimum(d, e - r)
    return d + .035 * w.n1 + .02 * w.n2
def blocks(x, y, seed=0):
    """Rock breaks into blocks: the middle of the block each spot lies in, a number 0..1 for it, and the distance to its joints (all in blocks)."""
    i, j = np.floor(x).astype(np.int64), np.floor(y).astype(np.int64); f1 = np.full(x.shape, 9.); f2 = f1.copy(); mx, my, no = np.zeros(x.shape), np.zeros(x.shape), np.zeros(x.shape)
    def rnd(a, b, c): h = (a * 374761393 + b * 668265263 + (seed * 7 + c) * 974634777) & 0xffffffff; h = ((h ^ (h >> 13)) * 1274126177) & 0xffffffff; return ((h ^ (h >> 16)) & 0xffff) / 65535.
    for a in (-1, 0, 1):
        for b in (-1, 0, 1): px, py = i + a + .12 + .76 * rnd(i + a, j + b, 1), j + b + .12 + .76 * rnd(i + a, j + b, 2); d = np.maximum(np.abs(x - px), np.abs(y - py)) * .6 + np.hypot(x - px, y - py) * .4; m = d < f1; f2 = np.where(m, f1, np.minimum(f2, d)); f1 = np.where(m, d, f1); mx, my, no = np.where(m, px, mx), np.where(m, py, my), np.where(m, rnd(i + a, j + b, 3), no)
    return mx, my, no, f2 - f1
def mass(x, y, line, fold, soft=.36):
    """A body of rock round a line of (x, y, height, reach): flat on top, with cliffs `soft` wide."""
    d, z = along([p[:3] for p in line], x, y); _, r = along([(p[0], p[1], p[3]) for p in line], x, y); return z * smooth(r, r - soft, d + fold)

def land(w):
    X, Y, n1, n2 = w.X, w.Y, w.n1, w.n2
    # The rock is cut by joints into blocks of 15 to 30 cm that stand in steps, and those into smaller ones.
    ca, sa = math.cos(.35), math.sin(.35); wx, wy = X + .05 * n1 + .012 * n2, Y + .05 * noise(X * 1.9, Y * 1.9, 61) + .012 * noise(X * 7, Y * 7, 62); a, b = (wx * ca + wy * sa) / .34, (wy * ca - wx * sa) / .23; mx, my, n_big, j_big = blocks(a, b, 3); Bx, By = (mx * .34) * ca - (my * .23) * sa, (mx * .34) * sa + (my * .23) * ca
    mx, my, n_small, j_small = blocks(a * 3, b * 2.5, 8); bx_, by_ = (mx * .1133) * ca - (my * .092) * sa, (mx * .1133) * sa + (my * .092) * ca; fold_at = lambda x, y: .06 * ridged(x * 1.9 + .5 * noise(y * 1.5, x, 41), 31, y * 1.4) + .03 * ridged(x * 4.3 + y * 2.1, 32, y * 3.7 - x) - .11
    D = shore(w); w.h = .135 + .02 * n1 + .004 * n2 + .05 * smooth(1.4, .2, Y); w.h = np.minimum(w.h, SEA + np.where(D > 0, .17 * D, .3 * D)); w.h = np.maximum(w.h, SEA - .24 + .03 * n1)
    # The dunes: smooth backs, a steep lee side to the right.
    q = (X - 3.12) + .25 * noise(Y * .9, X * 0, 51) + .12 * (Y - 2.1); du = (np.exp(-np.maximum(-q, 0) ** 2 / .3) * np.exp(-np.maximum(q, 0) ** 2 / .16)) * smooth(.72, 1.55, Y) * smooth(3.7, 2.4, Y) * (.46 + .05 * n1); du = np.maximum(du, .17 * np.exp(-((X - 2.55) ** 2 / .1 + (Y - 2.62) ** 2 / .16))); w.h = w.h + du; sandy = smooth(.01, .06, du)
    # Rock: ledges on the left, the headland, the stack, the shelf on the right.
    BODIES = (
        ([(-3.35, 1.36, .37, .5), (-2.75, 1.4, .39, .46), (-2.15, 1.42, .34, .4)], .9, .2), ([(-1.65, 2.72, .3, .3), (-2.2, 2.92, .42, .4), (-2.75, 2.95, .42, .4)], .9, .2), ([(-4.7, 2.2, .4, .5), (-4.65, 3.4, .62, .62)], 1., .25),
        ([(-4.3, 3.9, .7, .55), (-3.6, 4.3, 1.0, .8), (-2.95, 5.1, 1.32, 1.22), (-2.2, 5.3, 1.3, 1.15), (-1.6, 5.85, 1.03, .72), (-1.15, 6.1, .78, .46)], 1.3, .42), ([(-2.6, 4.1, 1.0, .62), (-2.1, 4.4, 1.14, .74), (-1.5, 4.74, .84, .5)], 1.2, .36), ([(-1.05, 3.2, .2, .22), (-1.62, 3.5, .38, .3), (-2.15, 3.64, .6, .32), (-2.62, 3.76, .78, .36)], .6, .16), ([(-4.4, 5.0, .85, .5), (-4.35, 6.2, .45, .5)], 1., .3),
        ([(.6, 6.4, .66, .5), (.8, 6.46, .66, .46)], .7, .22), ([(2.4, 4.7, .28, .52), (2.35, 5.4, .35, .74), (2.1, 6.2, .45, .58)], 1., .2), ([(1.35, 4.75, .2, .28), (1.55, 5.3, .28, .34)], .8, .16))
    def body(x, y): return np.max([mass(x, y, L, fold_at(x, y) * a, so * 1.6) for L, a, so in BODIES], 0)
    big, small, fine = body(Bx, By), body(bx_, by_), body(X, Y); rock = .62 * big * (1 + .08 * (n_big - .5)) + .25 * small + .13 * fine; hard = smooth(.12, .4, rock); rock = rock + ((n_big - .5) * .05 + (n_small - .5) * .022) * hard + .05 * (n_big - .5) * ((wx - Bx) + .6 * (wy - By)) * 2 * hard
    r2 = w.layers(rock, .055, .8, 12); rock = np.where(rock > .05, .45 * rock + .55 * r2 + .005 * n2, 0)
    cr = np.maximum(smooth(.15, .03, j_big), .6 * smooth(.16, .02, j_small) * smooth(-.1, .3, n1)) * smooth(.1, .16, rock); rock = rock - (.045 * smooth(.15, .03, j_big) + .008 * smooth(.16, .02, j_small)) * smooth(.1, .2, rock)
    rock = np.where(rock > .03, rock, -9); stony = smooth(-.012, .012, rock - w.h); w.h = np.maximum(w.h, rock); cr = cr * stony
    # Flat reef just under and over the water at the feet of the rocks.
    reef = smooth(.05, .3, fbm(X * 1.5, Y * 1.5, 71)) * smooth(.62, .1, np.abs(D + .1)) * smooth(4.2, 4.8, Y); w.h = np.maximum(w.h, np.where(reef > .02, SEA - .06 + .085 * reef + .012 * n2 - .02 * smooth(.08, 0, np.abs(noise(wx * 3, wy * 2.2, 72))), -9)); stony = np.maximum(stony, smooth(.1, .4, reef))
    w.level = np.where((D < .25) & (w.h < SEA), SEA, w.level)
    e = w.pool(1.95, 3.3, .92, .46, SEA, .05, .16, .55); w.pool(3.0, 3.38, .3, .2, SEA, .035, .1, .3)
    # Ways.
    def way(p, a, soft=.07, bump=.008, much=1.):
        d, v = w.near(p); keep = w.level.copy(); w.h = mix(w.h, mix(v + bump * n2, w.h, smooth(a, a + soft, d)), much); w.level = np.where((keep > w.h) & ~np.isnan(keep), keep, np.where((v < SEA) & (d < a + .06) & (w.h < SEA), SEA, np.nan)); return d
    for p, a, m in ((NORTHWEST, .175, 1), (CLIFF, .175, 1), (STAIR, .15, 1), (RIDGE, .14, 1), (UNDER, .15, .9), (BOULD, .16, .85), (SHELF, .15, .9), (LEDGES, .15, .93), (POOLS, .15, .93), (WADE, .15, 1), ([(3.84, 3.7, .19), (3.88, 4.32, .215)], .15, 1), ([(-1.1, 4.66, .145), (-.7, 4.5, .145)], .15, 1), ([(-.7, 4.4, .148), LOG[0]], .12, 1), ([LOG[1], (1.3, 4.74, .195)], .12, 1), ([(-2.5, 6.6, .19), (-2.5, 6.76, .205)], .13, 1), ([(2.4, 6.45, .4), (2.1, 6.2, .44)], .13, 1)): way(p, a, much=m)
    for p, a in ((list(STEPS), .14), (DUNE, .15), (CAVE_IN, .15)): way(p, a, .24)
    dn, dc = w.near(NORTHWEST)[0], w.near(CLIFF)[0]  # a lip of rock on the open side of the cliff paths
    for d, o, p in ((dn, dc, NORTHWEST), (dc, dn, CLIFF)): w.h += .03 * smooth(.145, .165, d) * smooth(.215, .185, d) * smooth(.17, .24, o) * smooth(.2, .3, np.minimum(np.hypot(X - p[0][0], Y - p[0][1]), np.hypot(X - p[-1][0], Y - p[-1][1])))
    w.plate(-4.2, 4.86, .13, .22, .82, .1); w.plate(LIGHTHOUSE[0], LIGHTHOUSE[1], .22, .2, 1.297, .12); w.plate(-2.32, 5.3, .2, .16, 1.3, .1); w.plate(.68, 6.43, .15, .14, .65, .06); w.plate(1.9, 6.24, .16, .13, .447, .08)
    a = np.array(on_boat(0, 0)); u, v = (X - a[0]) * bx + (Y - a[1]) * by, -(X - a[0]) * by + (Y - a[1]) * bx; r = np.hypot(np.maximum(np.abs(u) - .45, 0), v); w.h = mix(.135 + .004 * n2, w.h, smooth(.2, .5, r)) + .03 * np.exp(-((r - .27) / .07) ** 2) * (np.abs(u) < .5)  # sand banked up along the hull
    plate = smooth(.08, .16, w.h - SEA) * smooth(.02, .06, rock) * smooth(.13, .2, w.near(STAIR)[0]); w.h += plate * ((n_small - .5) * .014 + (n_big - .5) * .012 - .012 * smooth(.16, .04, j_small) - .012 * smooth(.1, .02, j_big)); stony = np.maximum(stony, plate)
    # Tide pools, each just under the rock round it.
    pools = np.zeros_like(w.h); H = w.h.copy()
    for x, y, a, b, dp in WET_POOLS: i, j = round((x - X0) / C.CELL) - w.i0, round((y - Y0) / C.CELL) - w.j0; s = H[max(j - int(b * 80), 0):j + int(b * 80), max(i - int(a * 80), 0):i + int(a * 80)]; e = w.pool(x, y, a, b, float(np.percentile(s, 30)) - .008, dp, .07, .35); pools = np.maximum(pools, smooth(.09, 0, e))
    # What covers it. Heights over the water give the bands of the tide.
    st = np.hypot(*np.gradient(w.h, C.CELL)); flat = 1 - smooth(.35, .9, st); g = fbm(X * 3.1, Y * 3.1, 83); g2 = fbm(X * 9, Y * 9, 84); up = w.h - SEA + .022 * n1 + .012 * g2; soft = 1 - stony
    w.sand = np.clip(soft * smooth(-.09, .012, up) + sandy + stony * flat * smooth(.1, .5, g - .4 * smooth(.15, .6, w.h)) * smooth(.7, .3, w.h) * .9, 0, 1)
    ripple = soft * smooth(.02, .0, np.abs(up - .02)); w.mud = np.maximum(soft * smooth(.0, -.05, up) * .12, soft * smooth(.035, .012, up) * smooth(.1, .5, fbm(X * 2.2, Y * 2.2, 86) + .05) * .8); strand = soft * smooth(.02, .0, np.abs(up - .045 - .012 * g)) * smooth(-.1, .3, g2 + .3 * g); w.grav = np.maximum(.85 * strand, soft * smooth(.3, .65, fbm(X * 1.7, Y * 1.7, 87)) * .75 * (1 - sandy)); w.grav = np.maximum(w.grav, .8 * stony * flat * smooth(.1, .45, -g) * smooth(.8, .4, w.h)); w.sand *= 1 - .6 * w.mud
    w.moss = stony * smooth(.035, .005, up) * smooth(-.35, .15, g2 + .5 * g) * .95; w.moss = np.maximum(w.moss, .5 * soft * smooth(.0, -.04, up) * smooth(.1, .4, g)); w.moss = np.maximum(w.moss, .8 * flat * smooth(.75, 1., w.h) * smooth(.0, .35, fbm(X * 2.6, Y * 2.6, 88))); w.moss = np.maximum(w.moss, pools * stony * smooth(.1, .5, g2) * .6)
    calm = smooth(1.5, .6, st); g2 = g2 * (.25 + .75 * calm); n_big = .5 + (n_big - .5) * (.4 + .6 * calm); n_small = .5 + (n_small - .5) * calm  # walls take one column of colours each, so they must not change quickly
    pale, rust, white = np.array([.55, .56, .565]), np.array([.80, .47, .20]), np.array([.78, .80, .82]); t = mix(pale * .74, pale * 1.12, smooth(-.5, .5, noise(X * 1.1, Y * 1.1, 90) + .5 * n1)[..., None]) * (1 + .2 * g2[..., None]); band = .5 + .5 * np.sin(w.h * 80 + 4 * n1); t = t * (1 - .42 * smooth(.45, .9, band) * smooth(.5, 1.4, st))[..., None]
    lich = smooth(.02, .4, fbm(X * 1.9, Y * 1.9, 92) + .5 * g2) * smooth(.1, .24, up); t = mix(t, rust * (1 + .25 * g2[..., None]), (.68 * lich)[..., None]); t = mix(t, white, (.45 * smooth(.3, .6, fbm(X * 2.7, Y * 2.7, 93)) * smooth(.2, .5, up))[..., None])
    low = smooth(.13, .055, up); t = mix(t, np.array([.25, .25, .25]), .75 * low[..., None]); barn = smooth(.012, .03, up) * smooth(.075, .05, up) * smooth(-.4, .1, g2); t = mix(t, np.array([.66, .64, .54]), .75 * barn[..., None]); t = t * (.7 + .5 * n_big + .3 * (n_small - .5))[..., None] * (1 - .62 * (cr * (.3 + .7 * calm))[..., None]); t = t * (1 + .3 * calm * fbm(X * 22, Y * 22, 95))[..., None]; w.tint[:] = mix(t, np.array([.92, .88, .8]) * (1 + .1 * n1[..., None]), np.clip(soft * smooth(.0, .05, up) + sandy, 0, 1)[..., None])
    w.damp = np.maximum(np.maximum(w.damp * .9, smooth(.06, .0, up)), pools); st_ = w.near(list(STEPS))[0]; w.sand *= smooth(.12, .16, st_); w.grav = np.maximum(w.grav, smooth(.17, .13, st_))
    for p in (CLIFF, NORTHWEST, STAIR, RIDGE): d, _ = w.near(p); q = smooth(.16, .05, d + .04 * n2); w.moss *= 1 - .8 * q; w.grav = np.maximum(w.grav, q * smooth(-.2, .3, g) * .75)
    # The cave. The tide stands in its middle.
    cavern(w, [(CAVE, .185), (CAVE_EAST, .165), ([(-2.42, 5.12, .1), (-2.12, 5.3, .12)], .2), ([(-2.72, 4.9, .085), (-2.86, 5.12, .11)], .14)], .235); w.whole.covers[-1]['on'] &= np.hypot(X + 2.48, Y - 5.97) + .02 * n2 > .1  # a blowhole lets the day in
    d = np.minimum(w.near(CAVE)[0], w.near(CAVE_EAST)[0]); w.level = np.where((d < .42) & (w.h < SEA + .02) & (Y > 3.6) & (Y < 6.75) & (X < -1.1) & (X > -3.4), SEA, w.level); inn = smooth(.3, .1, d) * (Y > 3.5) * (Y < 6.5) * (X < -1.2); w.damp = np.maximum(w.damp, .8 * inn); w.grav = np.maximum(w.grav, inn * smooth(-.2, .2, g2) * .8); w.sand *= 1 - .7 * inn
    fold = np.clip((w.h - C.blur(w.h, 4)) / .02, -1, 1) * .55 + np.clip((w.h - C.blur(w.h, 14)) / .06, -1, 1) * .45; w.tint /= np.maximum(1 + .6 * fold * smooth(.7, 1.6, st), .3)[..., None]  # frame.py darkens folds, which would streak the walls
    # Towards the open sea there is no bank: frame.py raises one, so take it off beforehand.
    e = np.min([X - X0, X1 - X, Y - Y0, Y1 - Y], 0); k = smooth(.34 + .05 * n1, .02, e); wet = smooth(.0, -.25, D) * np.maximum(smooth(.5, .4, Y1 - Y), smooth(.5, .4, X1 - X) * smooth(4.9, 5.2, Y)); w.h -= wet * (k * (.32 + .1 * n1) + .03 * k * n2); w.h = np.where((wet > .5) & (e < .4), np.minimum(w.h, SEA - .09), w.h); w.level = np.where((wet > .5) & (e < .4), SEA, w.level)
    k = smooth(.12, .02, e) * (1 - wet) * soft; w.moss = np.maximum(w.moss, .5 * k); w.sand *= 1 - .4 * k
    rim(w)

# ==== Things =====================================================================================================
def lathe(k, x, y, z, prof, mat, n=22, tint=(1, 1, 1), m=.3, hit=None):
    """A body of revolution: prof is a list of (radius, height)."""
    P = np.array(prof, float); V, U, T = [], [], []; L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; o = k.rnd.uniform(0, 1, 2)
    for j, (r, h) in enumerate(P):
        for i in range(n + 1): t = i / n * 2 * PI; V.append((x + r * math.cos(t), y + r * math.sin(t), z + h)); U.append((i / n * max(1, round(2 * PI * P[:, 0].max() / m)) + o[0], L[j] / m + o[1]))
    for j in range(len(P) - 1):
        for i in range(n): a = j * (n + 1) + i; T += [[a, a + 1, a + n + 2], [a, a + n + 2, a + n + 1]]
    k.put(mat, V, T, U, tint, hit)
def torus(k, c, R, r, mats, axis=(0, 0, 1), n=20, m=7):
    """A ring; mats go round it in turns."""
    x, y, z = frame3(axis); pt = lambda i, j: np.array(c) + (x * math.cos(i / n * 2 * PI) + y * math.sin(i / n * 2 * PI)) * (R + r * math.cos(j / m * 2 * PI)) + z * r * math.sin(j / m * 2 * PI)
    for i in range(n): V = [pt(a, j) for a in (i, i + 1) for j in range(m + 1)]; T = [t for j in range(m) for t in ([j, m + 1 + j, m + 2 + j], [j, m + 2 + j, j + 1])]; k.put(mats[i * len(mats) // n % len(mats)] if len(mats) > 2 else mats[(i * 8 // n) % len(mats)], V, T, [(v[0] * 5, v[1] * 5) for v in V], (1, 1, 1))
def frame3(d):
    z = np.array(d, float); z /= np.linalg.norm(z); x = np.cross([0, 0, 1.], z); x = x / np.linalg.norm(x) if np.linalg.norm(x) > 1e-4 else np.array([1., 0, 0]); return x, np.cross(z, x), z
def board(k, x, y, yaw, i, h=.13, z=None, w=.052):
    """A painted board (number i of the sheet) on two posts."""
    z = k.ground(x, y) if z is None else z; R = rot(yaw); T = lambda u, v, e: np.array([x, y, z + e]) + R @ [u, v, 0]; a = k.rnd.uniform(-.05, .05); [k.rod(T(s * w * .7, .004, -.03), T(s * w * .7, .004, h + .018), .0045, 'stick', None, 6, GREYED) for s in (-1, 1)]; k.box(T(0, 0, h - .002), (w, .003, .0135), 'plank', yaw, 0, a, GREYED, .2)
    p = [T(-w, -.0036, h - .0135 - a * w), T(w, -.0036, h - .0135 + a * w), T(w, -.0036, h + .0115 + a * w), T(-w, -.0036, h + .0115 - a * w)]; k.put('paint:coast_signs', p, [[0, 1, 2], [0, 2, 3]], [(0.01, 1 - (i + 1) / 8 + .004), (.99, 1 - (i + 1) / 8 + .004), (.99, 1 - i / 8 - .004), (.01, 1 - i / 8 - .004)])
def tuft(k, x, y, L, n=13, z=None, tone=(1, 1, 1), wind=(.5, -.2)):
    """Marram grass: thin blades that bow with the wind."""
    r = k.rnd; g = k.ground(x, y) if z is None else z; V, T, U, c = [], [], [], []
    for _ in range(n):
        a = r.uniform(0, 6.3); o = np.array([math.cos(a), math.sin(a)]); p = np.array([x, y]) + o * r.uniform(0, L * .13); l = L * r.uniform(.55, 1.15); lean = o * r.uniform(.05, .5) + np.array(wind) * r.uniform(.3, 1.1); s = np.array([-o[1], o[0]]) * r.uniform(.0011, .002); b = len(V); f_ = r.uniform(0, 1); t = np.array(tone) * r.uniform(.7, 1.2)
        for f, wd in ((0, 1), (.4, .9), (.75, .6), (1, 0)): q = p + lean * l * f ** 1.9 * .75; h = l * (f - .22 * f * f * np.hypot(*lean)); V += [(q[0] - s[0] * wd, q[1] - s[1] * wd, g - .004 + h)] + ([(q[0] + s[0] * wd, q[1] + s[1] * wd, g - .004 + h)] if wd else []); U += [(f_, f * .98 + .01)] * (2 if wd else 1); c += [t] * (2 if wd else 1)
        T += [[b, b + 1, b + 3], [b, b + 3, b + 2], [b + 2, b + 3, b + 5], [b + 2, b + 5, b + 4], [b + 4, b + 5, b + 6]]
    k.put('paint:coast_grass', V, T, U, np.array(c))
def kelp(k, x, y, n=6, L=(.05, .13), w=.007, d=None, z=None, tone=(1, 1, 1)):
    """Fronds of bladder wrack that lie over the rock, or float."""
    r = k.rnd; d0 = r.uniform(0, 6.3) if d is None else d
    for _ in range(n):
        a = d0 + r.normal(0, .55 if d is not None else 1.6); p = np.array([x + r.normal(0, .012), y + r.normal(0, .012)]); l = r.uniform(*L); m = 4; V, U = [], []; ww = w * r.uniform(.6, 1.3)
        last = None
        for j in range(m + 1):
            f = j / m; o = np.array([-math.sin(a), math.cos(a)]) * ww * math.sin(PI * min(1, .16 + f * .88)) ** .7; g = max(k.ground(*p), SEA - .004 if k.at('level', *p) > k.at('h', *p) else -9) if z is None else z; g = g if last is None else float(np.clip(g, last - .012, last + .012)); last = g; e = .0025 + .003 * abs(math.sin(j * 1.9 + a)); V += [(*(p - o), g + e), (*(p + o), g + e + .002 * math.sin(j + a))]; U += [(0, f * l / .06), (.35, f * l / .06)]; p = p + np.array([math.cos(a), math.sin(a)]) * l / m; a += r.normal(0, .3)
        k.put('paint:coast_weed', V, [t for j in range(m) for b in (2 * j,) for t in ([b, b + 2, b + 3], [b, b + 3, b + 1])], U, np.array(tone) * r.uniform(.6, 1.35))
def barnacles(k, x, y, n, spread):
    r = k.rnd
    for _ in range(n):
        a, b = x + r.normal(0, spread), y + r.normal(0, spread); s = r.uniform(.0018, .0042); g = k.ground(a, b); m = 5; V = [(a + s * math.cos(t), b + s * math.sin(t), g - .001) for t in np.arange(m) / m * 2 * PI] + [(a + s * .45 * math.cos(t), b + s * .45 * math.sin(t), g + s * .9) for t in np.arange(m) / m * 2 * PI] + [(a, b, g + s * .5)]; c = np.array([.95, .92, .8]) * r.uniform(.5, 1.05)
        k.put('white', V, [q for i in range(m) for j in ((i + 1) % m,) for q in ([i, j, m + j], [i, m + j, m + i], [m + i, m + j, 2 * m])], [(0, 0)] * (2 * m + 1), np.concatenate([np.tile(c, (2 * m, 1)), [[.2, .19, .17]]]))
def pot(k, x, y, z, yaw=0., s=.05, tilt=0.):
    """A crab pot: a frame of bent sticks with netting."""
    R = rot(yaw, tilt, 0); T = lambda u, v, e: np.array([x, y, z]) + R @ [u * s, v * s, e * s]; c = np.array([.8, .62, .42])
    for u in (-1, -.33, .33, 1): k.pipe([tuple(T(u, .62 * math.cos(t), .06 + .95 * math.sin(t))) for t in np.linspace(0, PI, 7)], .0022, 'stick', 4, c); k.rod(T(u, -.62, .05), T(u, .62, .05), .0022, 'stick', None, 4, c)
    for i, t in enumerate(np.linspace(0, PI, 8)): k.rod(T(-1, .63 * math.cos(t), .06 + .96 * math.sin(t)), T(1, .63 * math.cos(t), .06 + .96 * math.sin(t)), .0013, 'rope' if i % 7 else 'stick', None, 3, (.45, .85, .8) if i % 7 else c)
    for u in np.linspace(-.9, .9, 8): k.pipe([tuple(T(u, .63 * math.cos(t), .06 + .96 * math.sin(t))) for t in np.linspace(0, PI, 6)], .0007, 'rope', 3, (.45, .85, .8))
    for v in (-.35, 0, .35): k.rod(T(-1, v, .03), T(1, v, .03), .002, 'stick', None, 4, c)
def float_(k, x, y, z, r=.014, mat='red', tint=(1, 1, 1)): lathe(k, x, y, z, [(0.0005, 0), (r * .7, r * .3), (r, r), (r * .7, r * 1.7), (.002, r * 2), (.0018, r * 2.5)], mat, 10, tint)
def post(k, x, y, z, r=.013, tone=GREYED, foot=.05):
    """A pile, dark and green where the tide reaches."""
    g = k.ground(x, y) - foot; q = min(SEA + .05, z - .02); k.rod((x, y, g), (x, y, q), r * 1.06, 'bark', r, 8, (.42, .44, .3), .2, 'solid'); k.rod((x, y, q), (x, y, z), r, 'stick', r * .95, 8, np.array(tone) * k.rnd.uniform(.8, 1.1), .2, 'solid')
def stairs(k, a, b, half, n, tone=GREYED):
    """Boards held by stakes, laid on the sand: treads you feel."""
    a, b = np.array(a), np.array(b); d = b - a; yaw = math.atan2(d[1], d[0]); o = np.array([-d[1], d[0], 0]) / math.hypot(*d[:2])
    for i in range(n): p = mix(a, b, (i + .5) / n); k.box(p + [0, 0, -.002], (math.hypot(*d[:2]) / n * .47, half + k.rnd.uniform(0, .015), .0055), 'plank', yaw + k.rnd.uniform(-.05, .05), k.rnd.uniform(-.02, .02), -math.atan2(d[2], math.hypot(*d[:2])) * .45, np.array(tone) * k.rnd.uniform(.6, 1.15), .3); [k.rod(p + o * s * (half * .9) - [0, 0, .04], p + o * s * (half * .9) + [0, 0, .008], .004, 'stick', None, 5, GREYED) for s in (-1, 1) if i % 2]
    k.deckway([tuple(a), tuple(b)], half, .004, .0)
def rail(k, pts, h=.075, r=.0018, every=2, tone=GREYED):
    q = []
    for i, p in enumerate(pts):
        if i % every: continue
        g = k.ground(*p[:2]); t = (p[0] + k.rnd.normal(0, .004), p[1] + k.rnd.normal(0, .004), g + h * k.rnd.uniform(.85, 1.1)); k.rod((*p[:2], g - .03), t, .0052, 'stick', .0045, 6, np.array(tone) * k.rnd.uniform(.7, 1.1)); q.append(np.array(t) - [0, 0, .006])
    for a, b in zip(q, q[1:]): k.pipe(k.sag(a, b, .012, 5), r, 'rope', 4, (1.2, 1.1, .95)); k.pipe(k.sag(a - [0, 0, .032], b - [0, 0, .032], .01, 4), r * .8, 'rope', 4, (1.2, 1.1, .95))
def beside(pts, f): P = np.array(pts, float); d = np.gradient(P[:, :2], axis=0); d /= np.maximum(np.linalg.norm(d, axis=1), 1e-9)[:, None]; return [(p[0] - q[1] * f, p[1] + q[0] * f, p[2]) for p, q in zip(P, d)]

def lighthouse(k):
    """White plaster that peels, a red band, a gallery, the lamp; a keeper's lean-to at its foot."""
    x, y, z = LIGHTHOUSE; r = k.rnd; H, r0, r1 = .62, .098, .066; R_ = lambda f: mix(r0, r1, f) + .008 * (1 - f) ** 6; P = 'white_rough_plaster'
    for f0, f1, m, c in ((0, .42, P, (1.5, 1.5, 1.46)), (.42, .66, 'red', (.95, .9, .85)), (.66, 1, P, (1.5, 1.5, 1.46))): lathe(k, x, y, z, [(R_(f), H * f) for f in np.linspace(f0, f1, 7)], m, 26, c, .3)
    k.rod((x, y, z - .05), (x, y, z + H), r0 * .97, 'none', r1, 14, hit='solid'); lathe(k, x, y, z - .03, [(r0 + .03, 0), (r0 + .03, .036), (r0 + .024, .042), (r0 - .01, .044)], 'stone', 26, (.95, .93, .9), .3, 'solid')
    face = lambda t, f, o=0.: np.array([x + (R_(f) + o) * math.cos(t), y + (R_(f) + o) * math.sin(t), z + H * f])
    for t, f in ((-1.35, .3), (-.75, .53), (-2.1, .74), (.6, .4), (2.2, .62), (-3.0, .35)): p = face(t, f, -.002); k.box(p, (.006, .0115, .018), 'black', t, tint=(1.5, 2, 2.4)); k.box(p + [0, 0, -.021], (.01, .016, .003), 'stone', t, tint=(1, 1, .95)); [k.box(p, (.0085, q, e), 'white', t) for q, e in ((.0012, .018), (.012, .0012))]; [k.rod(face(t + s * .12, f + .034, .0008), face(t + s * .12, f - .03, .0008), .0016, 'white', None, 4) for s in (-1, 1)]
    t = -1.05; p = face(t, .085, .003); k.box(p, (.008, .024, .046), 'blue_painted_planks', t, tint=(1, 1.1, 1.15), m=.12); k.box(p + [0, 0, .05], (.018, .032, .005), 'stone', t); [k.box(p + rot(t) @ [0, s * .028, 0], (.011, .005, .05), 'stone', t, tint=(1.1, 1.1, 1.05)) for s in (-1, 1)]; k.bulb(p + rot(t) @ [.02, 0, .064], .0055)
    for t in r.uniform(0, 6.3, 22): f = r.uniform(.86, .985); q = f - r.uniform(.06, .22); k.pipe([face(t, f, .0004), face(t + .02, (f + q) / 2, .0005), face(t, q, .0002)], .0018, 'rust', 3, (.9, .75, .6), taper=.15)
    g = z + H; lathe(k, x, y, g - .03, [(r1, 0), (r1 + .012, .01), (r1 + .03, .024), (r1 + .034, .03), (r1 + .034, .038), (.02, .039)], P, 26, (1.45, 1.45, 1.4), .3); R = r1 + .03; ring = lambda rr, e, q: k.pipe([(x + rr * math.cos(t), y + rr * math.sin(t), g + e) for t in np.linspace(0, 2 * PI, 25)], q, 'black', 4, (3, 3, 3))
    for t in np.arange(20) / 20 * 2 * PI: k.rod((x + R * math.cos(t), y + R * math.sin(t), g), (x + R * math.cos(t), y + R * math.sin(t), g + .046), .0012, 'black', None, 4, (3, 3, 3))
    ring(R, .046, .0018); ring(R, .026, .001); lathe(k, x, y, g + .008, [(.044, 0), (.044, .028), (.047, .03), (.02, .03)], P, 18, (1.5, 1.5, 1.45), .2)
    for t in np.arange(10) / 10 * 2 * PI: k.rod((x + .042 * math.cos(t), y + .042 * math.sin(t), g + .036), (x + .042 * math.cos(t), y + .042 * math.sin(t), g + .106), .0018, 'red', None, 4)
    ring(.042, .07, .0012); lathe(k, x, y, g + .044, [(.004, 0), (.016, .006), (.019, .022), (.016, .04), (.004, .046)], 'bulb', 12); lathe(k, x, y, g + .104, [(.05, 0), (.052, .006), (.044, .02), (.028, .036), (.009, .046), (.007, .056), (.011, .062), (.007, .07), (.0015, .073), (.001, .13)], 'red', 18, (.8, .8, .8)); k.pipe([(x + .02, y, g + .13), (x + .02, y, g + .2)], .001, 'black', 3)
    # The lean-to, its water butt, a flag pole and a bench.
    a = 2.55; q = np.array([x + math.cos(a) * .2, y + math.sin(a) * .2]); g = z; R3 = rot(a - PI / 2); T = lambda u, v, e: np.array([*q, g + e]) + R3 @ [u, v, 0]; k.box(T(0, 0, .05), (.085, .07, .07), P, a - PI / 2, tint=(1.45, 1.45, 1.4), m=.3, hit='solid'); sl = .42; k.box(T(0, .005, .142), (.098, .088, .004), 'clay_roof_tiles_02', a - PI / 2, -sl, tint=(.85, .8, .75), m=.25); [k.box(T(s * .083, 0, .12), (.002, .066, .02), P, a - PI / 2, tint=(1.4, 1.4, 1.35)) for s in (-1, 1)]; k.box(T(.03, .071, .045), (.02, .002, .036), 'blue_painted_planks', a - PI / 2, m=.12); k.box(T(-.04, .071, .06), (.017, .002, .015), 'black', a - PI / 2, tint=(1.5, 2, 2.4)); [k.box(T(-.04, .072, .06), (.0012 if i else .018, .003, .016 if i else .0012), 'white', a - PI / 2) for i in (0, 1)]
    p = T(.0, -.02, .15); k.box(p + [0, 0, .015], (.013, .013, .035), 'stone', a, tint=(1.1, .8, .7)); keg(k, *T(.108, .05, 0), .02, .055)

def pinnace(k):
    """The stranded boat: a clinker-built fishing boat with her transom gone and planks laid over the bow."""
    r = k.rnd; O = BOAT + [0, 0, -.012]; R = rot(BYAW, BROLL, -.02); L, B, H = BL, BB, BH; T = lambda u, v, e: O + R @ [u, v, e]; rows = 8
    def skin(f, g, s): wd = B * ((1 - abs(f) ** 2.6) ** .62 if f > 0 else 1 - .2 * abs(f) ** 2) * (.42 + .58 * g ** .55); return T(f * L * (1 + .06 * g * (f > 0)), s * wd, H * g ** 1.25 + H * .3 * max(f, 0) ** 2.2 + H * .06 * f * f)
    fs = np.linspace(-1, .985, 23); gone = [(-1, 3, -.35, -.1), (-1, 4, -.42, .02), (1, 5, .05, .32), (-1, 7, -.95, -.55), (1, 7, -1, -.7), (1, 6, -1, -.86), (-1, 6, .3, .42)]
    for s in (-1, 1):
        for i in range(rows):
            mat, c = ('blue_painted_planks', np.array([.95, 1.05, 1.1])) if i > 1 else ('plank', np.array([.42, .3, .24])); mat, c = ('plank', np.array([1.5, 1.45, 1.35])) if i == rows - 1 else (mat, c); c = c * r.uniform(.72, 1.08); f0 = [j for j in range(22) if not any(s == q[0] and i == q[1] and q[2] <= fs[j] <= q[3] for q in gone)]
            V = [p for f in fs for p in (skin(f, i / rows, s) + R @ [0, s * .0035, 0], skin(f, (i + 1.02) / rows, s))]; I = [np.array(v) - R @ [0, s * .006, -.001] for v in V]; off = r.uniform(0, 1); u = [((j // 2) * .11 + off, .25 * (j % 2) * .98 + i * .25) if mat != 'plank' else ((j // 2) * .11 + off, (j % 2) * .07 + i * .1) for j in range(46)]; t = [t for j in f0 for t in ([2 * j, 2 * j + 2, 2 * j + 3], [2 * j, 2 * j + 3, 2 * j + 1])]; b = [q[::-1] for q in t]; k.put(mat, V, t if s < 0 else b, u, c, 'solid' if i > 2 else None); k.put('plank', I, b if s < 0 else t, u, np.array([.75, .66, .54]) * r.uniform(.6, 1.05))
        k.pipe([tuple(skin(f, 1.02, s)) for f in fs[2 if s < 0 else 4::2]], .0085, 'stick', 6, (1., .92, .8)); k.pipe([tuple(skin(f, .62, s) + R @ [0, s * .004, 0]) for f in fs[1::2]], .005, 'stick', 5, (.95, .9, .8))
    for f in np.linspace(-.92, .72, 13): [k.pipe([tuple(skin(f, g, s) - R @ [0, s * .011, -.002]) for g in (.02, .25, .55, .98)], .0052, 'stick', 5, np.array([.8, .7, .58]) * r.uniform(.7, 1.1)) for s in (-1, 1)]
    k.pipe([tuple(T(f * L, 0, H * (.3 * max(f, 0) ** 2.2 + .06 * f * f) - .006)) for f in np.linspace(-1.02, 1, 12)] + [tuple(T(L * 1.09, 0, H * 1.42))], .011, 'stick', 6, (.5, .42, .36))
    # Bottom boards to stern, a ramp to the foredeck, planks over the stem to the sand.
    s_at = lambda s: np.array([np.interp(s, [-1.02, -.62, .1, .5, .68, 1.3], [q[2] for q in HULL])])[0]; tone = lambda: np.array([1., .95, .86]) * r.uniform(.6, 1.12)
    for a, b, n, w0 in ((-1.02, -.6, 5, .105), (-.6, .1, 6, .13), (.08, .5, 5, .105), (.5, .7, 5, .11), (.68, 1.3, 5, .1)):
        for i in range(n):
            f = (i + .5) / n * 2 - 1; ga, gb = a + r.uniform(-.02, .02), b + r.uniform(-.01, .02); p, q = np.array(on_boat(ga, s_at(np.clip(ga, -1.02, 1.3)))), np.array(on_boat(gb, s_at(np.clip(gb, -1.02, 1.3)))); m = (p + q) / 2 + np.array([-by, bx, 0]) * f * w0; k.box(m - [0, 0, .0035], (np.linalg.norm(q - p) / 2, w0 / n * .93, .0045), 'plank', BYAW + r.uniform(-.012, .012), 0, -math.atan2(q[2] - p[2], np.hypot(*(q - p)[:2])), tone(), .35)
        for s in np.arange(a + .06, b, .09): k.box(np.array(on_boat(s, s_at(s) + .0025)), (.004, w0 * .85, .0022), 'plank', BYAW, tint=tone()) if a in (-1.02, .08, .68) else None
    k.deckway(HULL, .108, .003); [k.box((*on_boat(s, 0)[:2], .1 + (s_at(s) - .1) / 2 - .012), (.05, .1, (s_at(s) - .1) / 2), 'none', BYAW, hit='solid') for s in np.arange(-.9, 1.2, .09)]
    for s in (.92, 1.1): [k.rod((*(np.array(on_boat(s, 0)) + np.array([-by, bx, 0]) * v)[:2], .1), np.array(on_boat(s, s_at(s) - .01)) + np.array([-by, bx, 0]) * v, .008, 'stick', None, 6, GREYED) for v in (-.08, .08)]
    # A stump of a mast with a boom, nets over the side, floats, an oar, her name.
    p = T(.02 * L, B * .8, H * .1); top = p + R @ [.03, .02, .52]; k.rod(p, top, .0125, 'stick', .008, 9, (1.05, .92, .75), hit='solid', rough=.004); k.rod(p + [0, 0, .2], T(-.75 * L, B * .98, H * 1.35), .007, 'stick', .005, 7, (1.05, .92, .75)); [k.pipe(k.sag(top - [0, 0, .02], q, .01, 6), .0014, 'rope', 3, (1.2, 1.1, .9)) for q in (T(L * 1.07, 0, H * 1.4), T(-.8 * L, B * .85, H), T(.2 * L, B, H), T(.1 * L, -B * .95, H * 1.0))]
    N, M = 13, 9; G = [[skin(-.5 + .62 * i / N, 1.03, 1) + R @ [0, .006 + .012 * j / M + .008 * math.sin(i * 1.7 + j), 0] - [0, 0, min(.024 * j, .19) + .006 * math.sin(i + j * 1.3)] for i in range(N + 1)] for j in range(M + 1)]; [k.pipe([tuple(p) for p in q], .0009, 'rope', 3, (.4, .8, .78)) for q in G]; [k.pipe([tuple(G[j][i]) for j in range(M + 1)], .0009, 'rope', 3, (.4, .8, .78)) for i in range(N + 1)]; [float_(k, *(G[0][i] - [0, 0, .01]), .008, ('red', 'yellow', 'white')[i % 3]) for i in range(0, N, 2)]
    a, b, c, d = (skin(f, g, -1) + R @ [0, -.013, 0] for f, g in ((.40, .79), (.70, .79), (.70, .94), (.40, .94))); k.put('paint:coast_signs', [a, b, c, d], [[0, 1, 2], [0, 2, 3]], [(.01, 1 - 7 / 8 + .02), (.99, 1 - 7 / 8 + .02), (.99, 1 - 6 / 8 - .02), (.01, 1 - 6 / 8 - .02)])
    k.rod(T(-.45, -B * .7, H * .75), T(.32, -B * .74, H * 1.02), .004, 'stick', None, 6, (1.3, 1.05, .75)); k.box(T(-.5, -B * .7, H * .73), (.06, .014, .002), 'plank', BYAW, BROLL, 0, (1.3, 1.05, .8)); torus(k, T(-.1, -B * 1.0, H * .82), .032, .009, ['red', 'white'], R @ [0, 1, 0])

fl = lambda v: float(np.asarray(v))
def block(k, c, half, yaw, tilt, tint, hit='solid'):
    """One broken block of rock: hard edges, uneven faces."""
    R = rot(yaw, *tilt); r = k.rnd; h = np.array(half); o = r.uniform(0, 50, 3); jit = r.uniform(-.22, .22, (2, 2, 2, 3)); V, T, U, n = [], [], [], 0
    for ax in range(3):
        for sg in (-1, 1):
            if ax == 2 and sg < 0: continue
            a, b = [i for i in range(3) if i != ax]; na, nb = max(2, round(h[a] / .028)), max(1, round(h[b] / .02)); g = np.array([[i / na * 2 - 1, j / nb * 2 - 1] for j in range(nb + 1) for i in range(na + 1)]); p = np.zeros((len(g), 3)); p[:, ax] = sg; p[:, a], p[:, b] = g[:, 0], g[:, 1]
            q = p * .5 + .5; d = sum((mix(1 - q[:, 0], q[:, 0], i) * mix(1 - q[:, 1], q[:, 1], j) * mix(1 - q[:, 2], q[:, 2], l))[:, None] * jit[i, j, l] for i in (0, 1) for j in (0, 1) for l in (0, 1)); e = (p + d * [1, 1, .5]) * h; far = np.sort(np.abs(p), 1)[:, 1]; e *= (1 - .07 * smooth(.8, 1, far))[:, None]
            e += np.stack([fbm(e[:, 0] * 14 + e[:, 2] * 19 + o[i], e[:, 1] * 14 - e[:, 2] * 11 + o[i], 40 + i, 3) for i in range(3)], -1) * .009; t = np.array([[j * (na + 1) + i, j * (na + 1) + i + 1, (j + 1) * (na + 1) + i + 1, (j + 1) * (na + 1) + i] for j in range(nb) for i in range(na)]); e1, e2 = np.zeros(3), np.zeros(3); e1[a] = 1; e2[b] = 1
            if np.cross(e1, e2)[ax] * sg < 0: t = t[:, ::-1]
            V.append(e); T.append(np.concatenate([t[:, [0, 1, 2]], t[:, [0, 2, 3]]]) + n); U.append((e[:, [a, b]] + o[:2]) * 1.5); n += len(e)
    V = np.concatenate(V); shade = 1 + .3 * fbm(V[:, 0] * 16 + o[0], V[:, 1] * 16 + V[:, 2] * 30, 71, 3) - .22 * smooth(.0, -1., V[:, 2] / h[2]); k.put('rockrod', V @ R.T + np.array(c), np.concatenate(T), np.concatenate(U), np.clip(np.array(tint) * shade[:, None], .02, 2), hit)
def clear(k, x, y):
    """How far beds of rock stay from the lanes: close by the stairs, which have walls; more where a wheel can touch them."""
    return C.TRUNK_W + (.0 if k.off(x, y, STAIR) < .3 else .07)
def strata(k, n, box, lo=1.2, size=((.07, .17), (.05, .1), (.022, .05)), out=(.015, .05), beds=4):
    """Beds of rock that stick out of the cliffs, along the joints."""
    r, w, done = k.rnd, k.w, []; LOOKS = 1.5 if 'look' in sys.argv else 1.  # pictures of build.py draw the land half as bright again
    for _ in range(n * 30):
        if len(done) >= n: break
        x, y = r.uniform(*box[:2]), r.uniform(*box[2:]); st = k.at('steep', x, y)
        if st < lo or k.at('trunk', x, y) < clear(k, x, y) + .01 or -3.6 < x < -2.65 and 3. < y < 3.62 or any(abs(x - a) < .09 and abs(y - b) < .07 for a, b in done): continue
        g = np.array([k.ground(x + .03, y) - k.ground(x - .03, y), k.ground(x, y + .03) - k.ground(x, y - .03)]); g /= max(np.hypot(*g), 1e-6); z = k.ground(x, y)
        if z < SEA + .04 or k.at('level', x, y) == k.at('level', x, y): continue
        yaw = min((.35 + i * PI / 2 for i in range(4)), key=lambda a: -(math.cos(a + PI / 2) * g[0] + math.sin(a + PI / 2) * g[1])) + r.normal(0, .05); u = np.array([math.cos(yaw + PI / 2), math.sin(yaw + PI / 2)]); hx, hy, hz = (r.uniform(*q) for q in size); done.append((x, y)); tone = r.uniform(.8, 1.25); z = round(z / .055) * .055 + r.uniform(-.004, .004) + .006; p = np.array([x, y])
        for b in range(r.integers(1, beds + 1)):  # one bed under the other, each where the cliff has that height
            for _ in range(14):
                if k.ground(*p) <= z - .012: break
                p = p - g * .012
            if z < SEA + .02 or k.at('trunk', *p) < clear(k, *p): break
            c = p + u * (hy - r.uniform(*out)) + np.array([math.cos(yaw), math.sin(yaw)]) * r.uniform(-.03, .03); t = k.at('tint', *(p + g * .06)); block(k, (*c, z - hz), (hx, hy, hz + .004), yaw + r.normal(0, .03), (r.normal(0, .03), r.normal(0, .03)), np.clip(t * tone * r.uniform(.85, 1.15), .1, 1.05) * LOOKS); z -= 2 * hz; hz = r.uniform(*size[2]); hx *= r.uniform(.8, 1.15)
def plates(k, n, box):
    """Slabs between joints on the flat tops, a few millimetres proud of the rest."""
    r, done = k.rnd, []; LOOKS = 1.5 if 'look' in sys.argv else 1.
    for _ in range(n * 40):
        if len(done) >= n: break
        x, y = r.uniform(*box[:2]), r.uniform(*box[2:]); a, b = r.uniform(.06, .16), r.uniform(.045, .1)
        if k.off(x, y, STAIR) < .3 or k.off(x, y, list(STEPS)) < .3 or k.at('steep', x, y) > .7 or max(k.at(q, x, y) for q in ('sand', 'grav', 'mud', 'moss')) > .65 or k.ground(x, y) < SEA + .06 or any(k.at('level', x + i * a, y + j * b) == k.at('level', x + i * a, y + j * b) for i in (-1, 0, 1) for j in (-1, 0, 1)) or any(abs(x - p) < a + c and abs(y - q) < b + d for p, q, c, d in done): continue
        gx, gy = (k.ground(x + .05, y) - k.ground(x - .05, y)) / .1, (k.ground(x, y + .05) - k.ground(x, y - .05)) / .1; yaw = .35 + r.normal(0, .06); c, s = math.cos(yaw), math.sin(yaw); near = k.at('trunk', x, y) < C.TRUNK_W + .1
        if near and max(k.ground(x, y) + gx * i * a + gy * j * b - k.ground(x + i * a, y + j * b) for i in (-.9, 0, .9) for j in (-.9, 0, .9)) > .01: continue  # it would stand up as a step in the lane
        done.append((x, y, a, b)); block(k, (x, y, k.ground(x, y) - .022 + (r.uniform(.002, .006) if near else r.uniform(.004, .018))), (a, b, .022), yaw, (math.atan(-gx * s + gy * c), -math.atan(gx * c + gy * s)), np.clip(k.at('tint', x, y) * r.uniform(.85, 1.25), .1, 1.05) * LOOKS)
def arch(k):
    """One span of rock that grows out of both sides, thin in the middle."""
    line = [(-1.24, 6.08, .765)] + ARCH + [(.84, 6.45, .65)]; P, L, at = k._run(line); t_ = [(p[0], p[1], l / L[-1]) for p, l in zip(P, L)]; X, Y = np.meshgrid(np.arange(-1.6, 1.15, .02), np.arange(5.6, 6.95, .02)); d, z = along(line, X, Y); _, t = along(t_, X, Y); q = np.abs(2 * t - 1.02)
    mx, my, no, jo = blocks((X * .95 + Y * .3) / .2, (Y * .95 - X * .3) / .15, 5); half = .165 + .14 * q ** 3 + .05 * (no - .5) + .04 * fbm(X * 5, Y * 5, 8); e = np.clip(d / half, 0, 1.2); inn = e < 1.; top = z + (.012 * (no - .5) + .004 * fbm(X * 9, Y * 9, 2)) * smooth(.3, .6, e) - .03 * smooth(.72, 1., e) - .008 * smooth(.1, .0, jo) * smooth(.5, .8, e)
    bot = z - (.12 + .5 * q ** 3.2) * np.sqrt(np.clip(1.04 - .75 * e ** 2.4, .05, 1)) - .035 * (no - .5) + .02 * fbm(X * 7, Y * 7, 4); c = np.array([.56, .58, .6]) * (1 + .3 * fbm(X * 6, Y * 6, 6))[..., None] * (.8 + .4 * no)[..., None]; c = mix(c, np.array([.85, .5, .22]), (.7 * smooth(.05, .4, fbm(X * 2.4, Y * 2.4, 92)))[..., None]); m = np.zeros((*X.shape, 4)); m[..., 2] = .5 * smooth(.7, .3, e); k.shell(X, Y, inn, top, np.minimum(bot, top - .015), c, m)
def ocean(k):
    """The sea beyond the edge, and surf on the reef. The land outside sinks under it: frame.py's APRON made to change along the edge."""
    side = lambda a, b: [tuple(mix(np.array(a, float), np.array(b, float), t)) for t in np.arange(0, 1, .08 / np.hypot(b[0] - a[0], b[1] - a[1]))]; c = [(C.X0, C.Y0), (C.X1, C.Y0), (C.X1, C.Y1), (C.X0, C.Y1)]; P = np.array(sum((side(c[i], c[(i + 1) % 4]) for i in range(4)), [])); n = len(P); wet = np.array([1. if k.at('level', *p) > k.ground(*p) else 0. for p in P]); q = np.array([wet.take(range(i - 9, i + 10), mode='wrap').mean() for i in range(n)]); q = np.where(wet > 0, np.maximum(q, .5), q)
    C.APRON = (mix(.34, -.45, smooth(.1, .6, q)), mix(.34, .12, smooth(.1, .6, q)))
    inner = np.clip(P, (C.X0 + 2, C.Y0 + 2), (C.X1 - 2, C.Y1 - 2)); O = P - inner; O /= np.linalg.norm(O, axis=1)[:, None]; keep = np.nonzero(q > .01)[0]; go = np.r_[True, np.diff(keep) > 1]; runs = np.split(keep, np.nonzero(go)[0][1:]); R = [None, .02, .14, .26, .4, .56, .74, .95, 1.2, 1.5, 1.85, 2.25, 2.75, 3.4, 4.1, 5, 6, 7.2, 8.6, 10.5, 13]
    for run in runs:
        sea_ = wet[run] > 0; run = run[::2]; m = len(run); V, U, T, col = [], [], [], []; inn = np.array([-.22 - .1 * fl(noise(p[0] * 1.7, p[1] * 1.7, 6)) - .04 * fl(noise(p[0] * 6, p[1] * 6, 7)) if wet[i] else .02 for i, p in zip(run, P[run])]); seam = [(*(P[a] + O[a] * b), 0.) for a, b in zip(run, inn) if wet[a]]
        for j, r in enumerate(R):
            r = inn if r is None else np.full(m, r); p = P[run] + O[run] * r[:, None]; f = smooth(0, 1.2, r); s = np.sin(p[:, 1] * 3.1 + 2.7 * noise(p[:, 0] * .7, p[:, 1] * .7, 5) + p[:, 0] * .5); V.append(np.c_[p, SEA + .003 + f * (.018 * s + .02 * fbm(p[:, 0] * 1.3, p[:, 1] * 1.3, 7))]); U.append(p / 2.6 + .25 * np.c_[noise(p[:, 0] * .5, p[:, 1] * .5, 8), noise(p[:, 0] * .5, p[:, 1] * .5, 9)]); t = (1 + .3 * fbm(p[:, 0] * .5, p[:, 1] * .5, 11) + .12 * s * f)[:, None]; near = smooth(.9, -.2, r)[:, None]; col.append(np.clip(mix(np.array([.8, .85, .88]), np.array([.62, .62, .5]), near) * mix(1., .62, smooth(1.5, 11, r))[:, None] * t, .3, 1.8))
        for j in range(len(R) - 1):
            for i in range(m - 1): a = j * m + i; T += [[a, a + m + 1, a + 1], [a, a + m, a + m + 1]]
        k.put('paint:coast_sea', np.concatenate(V), T, np.concatenate(U), np.concatenate(col)); len(seam) > 4 and froth(k, seam, .055, .006, True)
def froth(k, pts, half, up=.004, torn=False):
    """Foam: a ribbon with a ragged edge that lies on the sea."""
    P, L, at = k._run([(p[0], p[1], 0) for p in pts]); n = max(6, int(L[-1] / .022)); V, U = [], []; o = k.rnd.uniform(0, 40)
    for i in range(n + 1):
        s = L[-1] * i / n; p = at(s); e = at(min(s + .05, L[-1])) - at(max(s - .05, 0)); d = np.array([-e[1], e[0], 0]) / max(math.hypot(*e[:2]), 1e-6); end = min(1, 6 * min(i, n - i) / n)
        a, b = (half * end * max(.12, .55 + .6 * float(noise(s * 4, o + c, 33)) + .5 * float(noise(s * 17, o + c, 34)) + .3 * k.rnd.uniform(-1, 1)) for c in (.5, 9.5))
        for f in (-a, (b - a) / 2, b): q = p + d * f; V.append(q + [0, 0, SEA + up + .003 * (abs(f) < min(a, b) * .9)]); U.append((q[0] / .4 + o, q[1] / .4))
    k.put('paint:coast_foam', V, [t for i in range(n) for j in (0, 1) for a in (i * 3 + j,) for t in ([a, a + 3, a + 4], [a, a + 4, a + 1])], U)
def build(k):
    keep_free(k, TRAILS); k.w.trunk = np.minimum(k.w.trunk, C.close(list(HANG), k.w)[0] + C.TRUNK_W - .19); r = k.rnd; G = k.ground; ocean(k)
    pale, warm, dark, wet = (1.6, 1.62, 1.65), (1.75, 1.45, 1.1), (.72, .7, .6), (.95, .9, .78)
    def tone(x, y):
        u = G(x, y) - SEA + .02 * fl(noise(x * 7, y * 7, 3)); return tuple(np.array(dark if u < .015 else wet if u < .05 else (pale if fl(fbm(x * 1.9, y * 1.9, 92)) < .12 else warm)) * r.uniform(.8, 1.12))
    def toned(f):
        """Runs f and gives the rocks it made the colour of the height they lie at."""
        a = {n: len(v) for n, v in k.small.items()}; b = len(k.rocks); f()
        for o in k.rocks[b:] + [o for n, v in k.small.items() for o in v[a.get(n, 0):]]: o['tone'] = tone(*o.matrix_world.translation[:2])
    # Arch and its feet, the rope bridge, the logs.
    arch(k)
    k.bridge(k.sag(*HANG, .035, 16), .115, 'plank', True, GREYED)
    for (x, y, z), s in zip(HANG, (-1, 1)):
        for v in (-1, 1): k.rod((x, y + v * .139, G(x, y + v * .139) - .04), (x + s * .012, y + v * .141, z + .15), .0105, 'stick', .009, 8, GREYED); k.pipe([(x + s * .01, y + v * .141, z + .135), (x + s * .2, y + v * .19, G(x + s * .2, y + v * .19))], .002, 'rope', 4); k.pipe([(x, y + v * .141, z + .11), (x - s * .15, y + v * .129 - s * .03, z + .05)], .002, 'rope', 4)
    a, b = map(np.array, LOG); d = b - a; o = np.array([-d[1], d[0], 0]) / math.hypot(*d[:2]); u = d / np.linalg.norm(d)
    for f, rad, e in ((-.058, .036, 0), (.03, .04, .004), (.092, .024, -.004)): k.rod(a - u * .14 + o * f - [0, 0, rad + e], b + u * (.12 + abs(f)) + o * f - [0, 0, rad - .002 + e], rad, 'bark', rad * .86, 12, np.array([1.55, 1.5, 1.4]) * r.uniform(.8, 1), .3, None, .006)
    for s in (.12, .5, .88): p = mix(a, b, s); k.pipe([tuple(p + o * .12 * math.cos(t) + np.array([0, 0, -.035 + .045 * math.sin(t)])) for t in np.linspace(0, 2 * PI, 12)], .003, 'rope', 4)
    k.deckway([tuple(a), tuple(b)], .1, .0)
    # The walk along the cliff, the jetty, the steps.
    walk(k, SEAWALK, .108, 'l', .3, GREYED); JW = [(3.88, 4.3, .222)] + JETTY[1:-1] + [(3.93, 6.72, .275)]; walk(k, JW, .13, 'r', .36, GREYED, brace=False, bare=((0, .3),)); walk(k, JETTY2[:-1] + [(2.34, 6.4, .41)], .15, 'r', .34, GREYED, brace=True, bare=((0, .1), (1., 9))); deck(k, 3.85, 6.95, .44, .28, .275, 0., '', GREYED, (3, 2))
    for y in np.arange(4.95, 6.6, .42): [post(k, 3.915 + s * .15, y, .32 + r.uniform(0, .07)) for s in (-1, 1)]
    for x, y in ((3.44, 7.22), (3.86, 7.24), (4.28, 7.22), (4.3, 6.7), (3.1, 7.07), (2.8, 6.95), (-1.5, 7.0), (-2.2, 7.0), (-2.95, 7.05), (-3.5, 7.1)): post(k, x, y, .34 + r.uniform(0, .06))
    stairs(k, *STEPS, .125, 17)
    P = [p for p in STAIR if .24 < p[2] < .92]
    for a, b in zip(P, P[1:]):  # sleepers let into the cliff path
        for f in (0., .5): p = mix(np.array(a), np.array(b), f); yaw = math.atan2(b[1] - a[1], b[0] - a[0]); k.box((*p[:2], G(*p[:2]) + .001), (.0085, .125 + r.uniform(-.01, .015), .008), 'plank', yaw + r.uniform(-.06, .06), 0, 0, np.array(GREYED) * r.uniform(.55, 1.), .3, 'solid')
    rail(k, beside(STAIR[8:46], -.145)); rail(k, beside(CLIFF[12:38], .145)); rail(k, beside(NORTHWEST[6:22], .14)); rail(k, beside(RIDGE[2:], .15)); rail(k, beside(DUNE[1:14], -.17), .06, every=3)
    lighthouse(k); pinnace(k)
    # Boulders: the big ones by hand, then the rest.
    def heroes():
        for n, x, y, s, t in (('slab', -1.35, 1.75, .5, .1), ('dome', -.85, 5.35, .4, .17), ('wedge', -1.12, 5.1, .46, .2), ('loaf', .72, 5.05, .34, .13), ('dome', .95, 5.4, .44, .2), ('long', 1.45, 5.75, .5, .16), ('a', .72, 4.35, .28, .11), ('b', .9, 4.08, .26, .1), ('m0', -.2, 5.75, .3, .16), ('wedge', .3, 6.05, .36, .2), ('loaf', 1.02, 6.75, .36, .2), ('m3', .3, 6.82, .32, .18), ('slab', 3.0, 5.65, .42, .14), ('dome', 3.12, 6.3, .4, .2), ('long', 3.3, 4.75, .46, .14), ('wedge', 3.45, 5.25, .36, .16), ('a', 4.5, 4.62, .34, .15), ('loaf', 4.55, 5.2, .36, .19), ('m4', 4.45, 3.9, .3, .12), ('wedge', -1.55, 3.02, .3, .1), ('b', -.95, 3.72, .3, .13), ('m0', -1.12, 4.05, .34, .16), ('dome', -3.6, 3.12, .4, .15), ('loaf', -2.62, 3.3, .3, .11), ('a', -3.55, 2.95, .26, .1), ('m3', -.75, 2.2, .26, .09), ('m4', 1.55, 2.62, .24, .08), ('b', 2.45, 4.12, .3, .1), ('loaf', 1.75, 4.05, .3, .11), ('wedge', 1.62, 4.42, .36, .15), ('m0', -.88, 6.95, .34, .2), ('dome', -3.1, 6.6, .42, .2), ('a', -1.8, 6.55, .34, .16)): k.rock(n, x, y, s, t)
        done = []
        for _ in range(300):  # the reef along the edge, awash
            if len(done) >= 34: break
            x, y = (r.uniform(-4.5, 4.7), r.uniform(7.42, 7.86)) if r.random() < .74 else (r.uniform(4.5, 4.82), r.uniform(5.3, 7.4)); s = r.uniform(.25, .52)
            if any(math.hypot(a - x, b - y) < .3 for a, b in done): continue
            done.append((x, y)); k.rock((BIG + HUGE)[r.integers(10)], x, y, s, s * .8, None, (r.uniform(-.3, .3), r.uniform(-.3, .3))); o = k.rocks[-1]; m = np.array(o.matrix_world); q = np.array([v.co for v in o.data.vertices]) @ m[2, :3] + m[2, 3]; M = o.matrix_world.copy(); M[2][3] += SEA + r.uniform(.01, .13) - q.max(); o.matrix_world = M
        k.scatter(26, (-4.5, -1.2, 3.2, 6.5), BIG + ['loaf'], (.24, .36), (.07, .15), .8, steep=1.4); k.scatter(20, (-4.6, 0., .3, 3.3), BIG, (.24, .36), (.06, .12), 1.1, steep=1.2); k.scatter(24, (.7, 4.7, 3.9, 6.8), BIG + ['loaf'], (.24, .4), (.08, .18), .8, steep=2.)
    toned(heroes)
    crag = lambda n, box, size, out: [o.__setitem__('tone', tuple((np.array([1.25, 1.28, 1.32]) if fl(fbm(o.matrix_world.translation.x * 1.9, o.matrix_world.translation.y * 1.9, 92)) < .1 else np.array([1.5, 1.15, .8])) * r.uniform(.75, 1.1))) for b in (len(k.rocks),) for _ in (cling(k, n, box, size, kinds=['slab', 'wedge', 'dome', 'long', 'a'], steep=(1.1, 9.), out=out),) for o in k.rocks[b:]]
    strata(k, 30, (-3.0, -1.1, 3.15, 3.75)); strata(k, 125, (-4.65, -.75, 3.2, 6.7)); strata(k, 26, (.1, 1.2, 5.9, 6.95)); strata(k, 34, (1.2, 3.2, 4.2, 6.85), .8, ((.06, .13), (.05, .09), (.018, .03)), (.005, .025), 2); strata(k, 60, (-4.6, -1.1, .85, 3.3), .55, ((.06, .14), (.05, .09), (.018, .03)), (.008, .03), 2)
    plates(k, 95, (-4.6, -1.2, .8, 3.3)); plates(k, 50, (-4.4, -1.1, 3.6, 6.3)); plates(k, 45, (1.2, 3.2, 4.3, 6.8)); plates(k, 6, (.3, 1.1, 6.1, 6.8))
    crag(9, (-4.6, -.8, 3.3, 6.5), (.3, .5), (.02, .05)); crag(8, (1.4, 3.1, 4.3, 6.8), (.26, .4), (.03, .06))
    toned(lambda: cling(k, 14, (-4.6, -.8, 3.2, 6.7), (.08, .18))); toned(lambda: cling(k, 4, (.3, 1.1, 6.0, 6.8), (.07, .14))); toned(lambda: cling(k, 20, (1.4, 3.1, 4.3, 6.8), (.08, .2)))
    toned(lambda: (k.scatter(230, (-4.7, -.7, .3, 6.9), MID + BIG, (.07, .2), (.02, .09), .75, steep=2.2), k.scatter(230, (.6, 4.7, 3.6, 6.9), MID + BIG, (.07, .2), (.02, .1), .7, steep=2.2), k.scatter(110, (-1.2, 1.4, 3.5, 7.2), MID + BIG, (.07, .2), (.02, .1), .75, steep=2.2), k.scatter(60, (-1.2, 3.0, .3, 3.4), MID, (.05, .13), (.012, .05), 1.6), k.scatter(420, (-4.7, 4.7, .3, 6.9), SMALL + MID, (.025, .07), (.008, .03), .9, steep=1.2), k.scatter(500, (-4.7, 4.7, .3, 6.9), SMALL, (.012, .032), (.003, .011), .9, trunk=False)))
    def garden():
        for q in BOULD[3:-9]: [k.rock((MID + ['m3', 'm4', 'a'])[r.integers(10)], q[0] + o * .9 + r.uniform(-.04, .04), q[1] + r.uniform(-.06, .06), r.uniform(.08, .15), r.uniform(.008, .026)) for o in (-.12, 0., .13)]
        for q in UNDER[6:-8:3] + CAVE[4:-4:4]: k.rock(MID[r.integers(7)], q[0] + r.uniform(-.1, .1), q[1] + r.uniform(-.07, .07), r.uniform(.05, .09), r.uniform(.004, .014))
        for q in LEDGES[4:-4:4] + POOLS[3:-3:4]: k.rock(MID[r.integers(7)], q[0] + r.uniform(-.1, .1), q[1] + r.uniform(-.1, .1), r.uniform(.05, .1), r.uniform(.006, .02))
    toned(garden)
    # Life at the waterline: weed, barnacles, mussels; the wrack line on the beach.
    sites = []; w = k.w; up = w.h - SEA; low = np.argwhere((up > -.03) & (up < .035) & (w.sand < .5) & (np.arange(C.D)[:, None] * C.CELL > 2.8)); r.shuffle(low); close_ = lambda x, y: k.at('trunk', x, y) < C.TRUNK_W + .02
    for j, i in low[:900]:
        x, y = C.X0 + i * C.CELL, C.Y0 + j * C.CELL
        if len(sites) >= 230: break
        if close_(x, y) or k.at('steep', x, y) > .9 or any(abs(x - a) < .06 and abs(y - b) < .06 for a, b in sites): continue
        sites.append((x, y)); kelp(k, x, y, r.integers(3, 8), tone=(1, 1, 1) if r.random() < .7 else (.9, 1.35, .7))
    for o in [o for o in k.rocks if SEA - .05 < o.matrix_world.translation.z < SEA + .1][:45]:
        c = o.matrix_world.translation; s = o.matrix_world.to_scale().x * max(k.scans[o['name']][1])
        for _ in range(2): a = r.uniform(0, 6.3); kelp(k, c.x + math.cos(a) * s * .36, c.y + math.sin(a) * s * .36, 4, (.05, .12), d=a)
    band = np.argwhere((up > .012) & (up < .06) & (w.sand < .4) & (w.steep < 2.5) & (np.arange(C.D)[:, None] * C.CELL > 3)); r.shuffle(band); [barnacles(k, C.X0 + i * C.CELL, C.Y0 + j * C.CELL, r.integers(7, 18), .02) for j, i in band[:34]]
    line = np.argwhere((np.abs(up - .05) < .004) & (w.sand > .5) & (np.arange(C.D)[:, None] * C.CELL > 2.6)); r.shuffle(line); n = 0
    for j, i in line:
        x, y = C.X0 + i * C.CELL, C.Y0 + j * C.CELL
        if n >= 90: break
        if close_(x, y): continue
        n += 1; q = r.random()
        if q < .55: kelp(k, x, y, 4, (.03, .08), .004, tone=(.55, .5, .5))
        elif q < .8: k.rod((x, y, G(x, y) + .003), (x + r.normal(0, .05), y + r.normal(0, .05), G(x, y) + .008), .0028, 'stick', .0015, 5, (1.4, 1.35, 1.25), rough=.006)
        else: float_(k, x, y, G(x, y) - .002, r.uniform(.003, .006), 'white', (1.2, r.uniform(.9, 1.1), r.uniform(.7, 1)))
    for x, y, a, b, _ in WET_POOLS: [kelp(k, x + a * .8 * math.cos(t), y + b * .8 * math.sin(t), 3, (.03, .07), .005, t + PI, tone=(1, 1.3, .7)) for t in r.uniform(0, 6.3, 5)]
    for x, y, a, b, _ in WET_POOLS:  # sea stars and urchins
        for _ in range(2):
            t = r.uniform(0, 6.3); p = np.array([x + a * .5 * math.cos(t), y + b * .5 * math.sin(t)]); g = G(*p)
            if r.random() < .55: h0 = r.uniform(0, 6); c = [(1.3, 2.6, .5), (1.1, .6, 1.6)][r.integers(2)]; [k.rod((*p, g + .004), (p[0] + .016 * math.cos(h0 + i * 1.257), p[1] + .016 * math.sin(h0 + i * 1.257), g + .002), .0042, 'red', .0012, 5, c) for i in range(5)]
            else: [k.rod((*p, g + .004), np.array([*p, g + .004]) + v / np.linalg.norm(v) * .011, .0009, 'black', .0003, 3, (2, 1.4, 2.4)) for v in [np.array([r.normal(), r.normal(), abs(r.normal()) + .1]) for _ in range(20)]]
    # Foam round the rocks of the reef and along the beach.
    for o in k.rocks:
        c = o.matrix_world.translation
        if not (c.y > 6.9 or c.x > 3.5 and c.y > 5.2) or not k.at('level', c.x, c.y) > k.at('h', c.x, c.y) + .03: continue
        m = np.array(o.matrix_world); q = np.array([v.co for v in o.data.vertices]) @ m[:3, :3].T + m[:3, 3]; q = q[np.abs(q[:, 2] - SEA) < .02][:, :2]
        if len(q) < 12: continue
        a = np.arctan2(q[:, 1] - q[:, 1].mean(), q[:, 0] - q[:, 0].mean()); mid = q.mean(0); ring = []
        for t in np.linspace(-PI, PI, 15)[:-1]: near = np.abs((a - t + PI) % (2 * PI) - PI) < .35; d = np.hypot(*(q[near] - mid).T).max() if near.any() else np.nan; ring.append((mid[0] + (d + .006) * math.cos(t), mid[1] + (d + .006) * math.sin(t), 0))
        ring = [p for p in ring if p[0] == p[0]]; g = r.integers(len(ring)); ring = (ring[g:] + ring[:g])[:max(5, len(ring) - r.integers(0, 5))]; len(ring) > 5 and r.random() < .7 and froth(k, curve(ring, 3), r.uniform(.014, .03), .004)
    for p in ([(-.18, 4.95), (-.12, 4.4), (.1, 4.0), (.3, 3.86)], [(.74, 4.35), (.78, 4.75), (.68, 5.0)], [(-3.6, 7.03), (-3.1, 6.83), (-2.7, 6.72)], [(3.42, 5.62), (3.75, 5.2), (4.1, 5.02), (4.5, 4.93)], [(-.46, 6.7), (-.5, 6.2), (-.5, 5.7)]): froth(k, curve([(*q, 0) for q in p], 5), .02)
    # Grass on the dunes and in the cracks of the headland.
    def grow(n, box, L, ok, blades=12, tones=((1, 1, 1), (1.15, 1.05, .9), (.85, 1., .8))):
        d = 0
        for _ in range(n * 30):
            if d >= n: break
            x, y = r.uniform(*box[:2]), r.uniform(*box[2:])
            if k.at('trunk', x, y) < C.TRUNK_W + .015 or k.at('steep', x, y) > 1.5 or k.at('level', x, y) > k.at('h', x, y) or r.random() > ok(x, y): continue
            tuft(k, x, y, r.uniform(*L), blades, None, np.array(tones[r.integers(3)]) * r.uniform(.85, 1.1)); d += 1
    clump = lambda x, y: float(smooth(-.1, .35, fbm(x * 2.3, y * 2.3, 55)))
    grow(250, (2.1, 4.75, .25, 3.5), (.07, .16), lambda x, y: float(smooth(.2, .34, G(x, y))) * clump(x, y), 13); grow(70, (3.9, 4.8, .3, 4.3), (.06, .13), clump, 11); grow(120, (-4.4, -1.2, 3.6, 6.2), (.025, .06), lambda x, y: float(smooth(.7, 1., G(x, y))) * clump(x, y), 10); grow(70, (-4.7, 2.2, .2, .55), (.04, .1), clump, 11)
    for kind, n, box, s, hue in (('peri', 50, (-4.4, -1.4, 4., 6.), (.02, .045), (.95, 1.15, .7)), ('dry_a', 9, (-4.4, -1.4, 3.8, 6.1), (.05, .1), (1.2, 1.1, .9)), ('weed', 40, (2.3, 4.7, .3, 3.4), (.025, .05), (1.1, 1.2, .8)), ('dry_b', 8, (2.4, 4.7, .3, 3.4), (.07, .13), (1.3, 1.15, .95)), ('moss', 60, (-4.4, -1.3, 4., 6.), (.01, .028), (1.1, 1.2, .8))): k.strew(kind, n, box, s, hue=hue, steep=.9)
    # What the sea and the fishermen left.
    k.model('dead_tree_trunk', .98, 1.38, .72, 2.75, tint=(1.5, 1.5, 1.5)); k.model('dead_tree_trunk', -1.9, .42, .5, .2, tint=(1.45, 1.45, 1.45)); k.model('dead_tree_trunk', 2.72, 3.95, .34, .9, tint=(1.4, 1.4, 1.4)); k.model('dead_tree_trunk', -3.95, 7.12, .4, .3, z=SEA - .02, tint=(1.1, 1.1, 1.))
    for _ in range(34): x, y = r.uniform(-1.4, 2.9), r.uniform(.3, 3.2); a, l = r.uniform(0, 6.3), r.uniform(.03, .11); k.at('trunk', x, y) > C.TRUNK_W + .03 and k.at('level', x, y) != k.at('level', x, y) and k.rod((x, y, G(x, y) + .003), (x + l * math.cos(a), y + l * math.sin(a), G(x + l * math.cos(a), y + l * math.sin(a)) + .008), r.uniform(.003, .007), 'stick', .002, 6, np.array([1.5, 1.45, 1.35]) * r.uniform(.7, 1), rough=.008)
    k.model('ocean_buoy', 2.05, 1.12, .34, .8, z=G(2.05, 1.12) + .045, tilt=(1.25, .2)); k.model('ocean_buoy', -.55, 7.38, .36, .3, z=SEA - .12, tilt=(.12, .08)); k.model('wicker_basket_01', 3.68, 7.15, .1, .3, .278); k.model('wicker_basket_01', .72, 1.75, .11, 1.2); k.model('wine_barrel_01', 4.14, 7.08, .085, 0, .278); k.model('wine_barrel_01', -1.02, 1.62, .1, .4, z=G(-1.02, 1.62) + .03, tilt=(1.5, .2)); k.model('wine_barrel_01', 4.18, 4.16, .1, .3); k.model('wine_barrel_01', 4.28, 4.24, .1, 1.3)
    k.model('wooden_crate_02', 3.56, 4.2, .1, .2); k.model('wooden_crate_02', 3.5, 4.32, .085, 1.); k.model('wooden_crate_02', 4.24, 6.95, .075, .3, .278)
    for x, y, a in ((4.2, 6.74, .3), (3.98, 7.14, .2), (4.3, 4.02, .4), (4.42, 4.1, 1.), (4.36, 4.05, .7), (1.05, 2.22, .5), (1.17, 2.15, 1.5), (-3.62, 7.0, 0)): z = .278 if y > 6.4 and x > 3 else G(x, y); z = z + .052 if (x, y) == (4.36, 4.05) else z; pot(k, x, y, z, a)
    for x, y in ((3.84, 7.12), (.86, 2.1), (4.12, 4.4), (-1.18, 1.5), (4.1, 6.98), (1.1, 1.62)): coil(k, x, y, .278 if y > 6.4 else G(x, y), .024)
    for i, (x, y, f) in enumerate(((1.12, 1.72, 0), (1.18, 1.68, 0), (1.15, 1.78, 0), (4.4, 4.2, 0), (4.05, 7.16, .278), (4.0, 7.12, .278), (.05, 7.25, SEA - .008), (2.2, 7.2, SEA - .008), (3.5, 6.2, SEA - .008), (4.4, 6.3, SEA - .008), (.0, 5.35, SEA - .008), (2.25, 3.42, SEA - .008))): float_(k, x, y, f or G(x, y), .015, ('red', 'yellow', 'white', 'red')[i % 4])
    # Nets hung to dry on poles by the dunes, one on the jetty.
    for a, b in (((1.5, 1.95), (1.95, 2.35)), ((1.95, 2.35), (2.05, 2.8))): za, zb = G(*a) + .24, G(*b) + .24; rope_net(k, (*a, za - .01), (*b, zb - .01), .17, 10, 7, .035)
    for x, y in ((1.5, 1.95), (1.95, 2.35), (2.05, 2.8)): k.rod((x, y, G(x, y) - .04), (x + .01, y, G(x, y) + .26), .0085, 'stick', .006, 7, GREYED)
    P = [(3.79, y, .33) for y in (5.37, 5.79)]; rope_net(k, *P, .13, 9, 6, .025)
    q = [(-2.48 + .17 * math.cos(t), 5.97 + .17 * math.sin(t), 0) for t in np.linspace(0, 2 * PI, 8)]; rail(k, q, .06, every=1)
    # Ropes and rings, lamps, boards.
    for x, y, i, a in ((-3.86, 2.22, 0, .3), (-2.76, 2.42, 1, -.1), (3.62, 4.14, 2, .1), (.95, 3.86, 3, .1), (1.42, 3.1, 4, -.3), (-1.42, 2.98, 5, .3), (1.86, 1.3, 7, -.3)): board(k, x, y, a, i)
    k.rod((4.2, 7.18, .25), (4.2, 7.18, .52), .0085, 'stick', .007, 7, GREYED); k.rod((4.2, 7.18, .5), (4.08, 7.14, .51), .004, 'stick', None, 5, GREYED); lantern(k, 4.1, 7.145, .485, 0, tall=0); torus(k, (4.186, 7.165, .4), .034, .009, ['red', 'white'], (.3, -1, 0))
    for x, y, z, to in ((-2.96, 4.05, .33, (-2.9, 4.3, .1)), (-2.32, 5.02, .29, (-2.5, 5.2, .05)), (-1.72, 4.62, .29, (-1.75, 4.75, .1)), (-2.58, 6.02, .29, (-2.45, 5.9, .1))): k.rod((x, y, z + .05), (x, y, z), .0012, 'black', None, 3); lantern(k, x, y, z, 0, tall=0); k.light((x, y, z - .016), to, 20., angle=2.9)
    k.pipe([(-3.15, 3.42, .4), (-2.96, 4.05, .36), (-2.7, 4.6, .33), (-2.32, 5.02, .33), (-2.5, 5.6, .33), (-2.58, 6.02, .33)], .0014, 'black', 4)
    crate(k, -2.18, 5.38, G(-2.18, 5.38), .024, .4); crate(k, -2.14, 5.32, G(-2.14, 5.32) + .0, .018, 1.); keg(k, -2.24, 5.42, G(-2.24, 5.42))
    # Gulls, on the piles and the lighthouse rail.
    def gull(x, y, z, a, s=1.):
        R = rot(a); T = lambda u, v, e: np.array([x, y, z]) + R @ [u * s, v * s, 0] + [0, 0, e * s]; W, Gy = 'white', 'steel'; k.rod(T(-.012, 0, .015), T(.004, 0, .018), .0055, W, .0075, 7, (1.2, 1.2, 1.2)); k.rod(T(.004, 0, .018), T(.015, 0, .023), .0075, W, .004, 7, (1.2, 1.2, 1.2)); k.rod(T(.013, 0, .022), T(.016, 0, .031), .0042, W, .0038, 6, (1.2, 1.2, 1.2)); k.rod(T(.014, 0, .031), T(.021, 0, .031), .0042, W, .0025, 6, (1.2, 1.2, 1.2)); k.rod(T(.02, 0, .031), T(.027, 0, .0295), .0015, 'yellow', .0006, 4)
        for q in (-1, 1): k.rod(T(.008, q * .0058, .02), T(-.024, q * .003, .016), .0042, 'steel', .0012, 5, (.9, .95, 1.)); k.rod(T(0, q * .003, .012), T(0, q * .003, 0), .0007, 'yellow', None, 3)
        k.rod(T(-.02, 0, .016), T(-.03, 0, .0155), .002, 'black', .0008, 4)
    for x, y, z, a in ((3.765, 5.79, .385, 2.), (4.075, 6.21, .385, -1.), (3.1, 7.07, .4, 1.), (-2.2, 7.0, .4, -2.), (.62, 6.62, G(.62, 6.62), 1.), (-.6, 1.36, G(-.6, 1.36), .6), (.42, 1.55, G(.42, 1.55), -2.6), (.55, 1.45, G(.55, 1.45), -1.), (2.6, 4.45, G(2.6, 4.45), .4), (-2.0, 1.55, G(-2.0, 1.55), 3.)): gull(x, y, z, a, 1.15)
