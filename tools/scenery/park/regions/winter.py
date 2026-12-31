"""The winter pass. On the right a massif of dark rock with a road in three legs up its south face, a rope bridge over the
icefall gully, a cable car and a summit; in the middle a glacier with an ice cave, whose stream runs half frozen to the
lake on the left; behind the lake a lower ridge that has let an avalanche down across the way.
Snow lies as it does outside: it fills hollows, thins out on crests, builds edges in the lee of the wind (which blows from
the left) and does not stick to steep rock. winter_kit.py holds the trees, the snow on things and the buildings."""
import math
import numpy as np
import frame as C
from frame import *
from regions.village import cavern, rim, keep_free

NAME, BOUNDS = 'winter', (-5., 5., 0., 8.)
LAKE = (-2.72, 2.66, 1.32, 1.2, .06)  # middle, half sizes, height of the ice
STREAM = curve([(.12, 5.62, .19), (-.02, 5.2, .172), (-.3, 4.75, .155), (-.3, 4.3, .148), (-.42, 3.8, .135), (-.12, 3.25, .115), (-.4, 2.78, .09), (-.95, 2.55, .066), (-1.5, 2.45, .045)], 5)
HOLE = (-1.62, 2.42, .3, .2)  # thin ice at the mouth of the stream: open, deep water

ROAD = curve([(1.72, 2.66, .125), (2.2, 2.9, .17), (2.9, 3.02, .27), (3.5, 3.04, .37), (3.96, 3.2, .45), (4.06, 3.52, .51), (3.78, 3.78, .57), (3.2, 3.8, .68), (2.6, 3.76, .78), (2.18, 3.9, .86), (2.16, 4.22, .91), (2.5, 4.5, .96), (2.72, 4.82, 1.01), (2.58, 5.08, 1.03)], 6)
SPAN = ((2.44, 5.12, 1.035), (1.56, 5.2, 1.035))
HIGH = curve([(1.52, 5.2, 1.035), (1.42, 5.52, 1.07), (1.46, 5.9, 1.15), (1.62, 6.25, 1.24), (1.95, 6.52, 1.32), (2.32, 6.6, 1.4), (2.7, 6.46, 1.53), (2.98, 6.16, 1.64)], 6)
SUMMIT = curve([(2.72, 4.82, 1.01), (3.02, 4.92, 1.07), (3.32, 5.12, 1.18), (3.42, 5.45, 1.34), (3.3, 5.78, 1.51), (3.05, 6.05, 1.64)], 6)
GULLY = curve([(1.02, 4.02, .175), (1.3, 4.28, .27), (1.58, 4.6, .38), (1.84, 4.95, .52), (2.02, 5.3, .68), (2.22, 5.62, .86), (2.34, 5.95, 1.06), (2.3, 6.3, 1.29), (2.2, 6.58, 1.38)], 6)
TUNNEL = curve([(1.3, 4.28, .27), (1.66, 4.2, .3), (2.2, 4.22, .33), (2.8, 4.34, .36), (3.4, 4.44, .38), (3.95, 4.42, .39), (4.3, 4.2, .37), (4.4, 3.8, .32), (4.4, 3.3, .24), (4.28, 2.85, .165), (3.95, 2.52, .13)], 6)
CAVE = curve([(-.02, 5.2, .15), (.12, 5.62, .17), (.26, 6.02, .21), (.22, 6.42, .25), (-.1, 6.68, .28), (-.5, 6.62, .3), (-.8, 6.32, .3), (-1.12, 6.05, .3)], 6)
CAVEWAY = curve([(-.5, 4.42, .15), (-.32, 4.75, .132), (-.12, 5.0, .138)], 5)[:-1] + CAVE + curve([(-1.12, 6.05, .3), (-1.34, 5.6, .28), (-1.42, 5.1, .25), (-1.35, 4.52, .215)], 5)[1:]
GLACIER = curve([(-1.34, 5.6, .28), (-1.6, 6.1, .34), (-1.52, 6.65, .43), (-1.12, 7.0, .53), (-.6, 7.14, .64), (0., 7.1, .74), (.5, 6.85, .82), (.84, 6.4, .9), (1.04, 5.92, .98), (1.17, 5.52, 1.03), (1.46, 5.2, 1.035)], 6)
AVAL = curve([(-3.72, 4.62, .21), (-3.6, 5.1, .25), (-3.2, 5.42, .33), (-2.7, 5.52, .37), (-2.2, 5.44, .35), (-1.8, 5.2, .29), (-1.35, 5.05, .245)], 6)
RIB = curve([(-3.72, 4.62, .21), (-3.98, 5.0, .27), (-4.12, 5.4, .39), (-4.02, 5.82, .56), (-3.7, 6.14, .71), (-3.3, 6.42, .82), (-2.95, 6.72, .9)], 6)
BACK = curve([(-2.95, 6.72, .9), (-2.6, 6.92, .85), (-2.22, 6.88, .72), (-2.02, 6.56, .56), (-1.92, 6.2, .42), (-1.72, 5.86, .335), (-1.46, 5.62, .285)], 6)
TRACK = curve([(-1.05, 1.72, .1), (-1.45, 1.9, .066), (-2.1, 2.3, .066), (-2.75, 2.82, .066), (-3.3, 3.3, .066), (-3.6, 3.75, .08), (-3.72, 4.3, .17), (-3.76, 4.55, .2)], 6)
PRESSURE = curve([(-4.33, 2.4, .13), (-3.95, 2.32, .075), (-3.5, 2.1, .062), (-3.0, 1.95, .062), (-2.4, 1.72, .062), (-2.05, 1.5, .075), (-1.9, 1.1, .1), (-1.7, .82, .1)], 6)
WADE = [(q[0], q[1], q[2] - .032) for q in STREAM[2:34]]
KNOLL = curve([(.62, .95, .11), (.38, 1.35, .13), (.3, 1.75, .22), (.28, 2.15, .34), (.32, 2.5, .33), (.36, 2.9, .2), (.6, 3.3, .15), (1.0, 3.62, .16)], 6)
LOGS = curve([(-1.1, 4.36, .2), (-1.14, 4.02, .205), (-.98, 3.76, .245), (-.76, 3.59, .29), (-.58, 3.52, .3), (-.24, 3.46, .3), (.1, 3.4, .3), (.34, 3.4, .24), (.64, 3.5, .17), (.97, 3.68, .168)], 6)
YARD = curve([(2.05, 2.52, .12), (2.08, 2.1, .115), (2.1, 1.7, .11), (2.12, 1.3, .11), (2.2, .86, .11)], 6)

TRAILS = {
    'road': dict(p=ROAD, w=.16),                 # up in three legs
    'rope_bridge': dict(p=[(2.72, 4.9, 1.02), ROAD[-1], (2.44, 5.12, 1.035), (2.22, 5.14, 1.02), (2.0, 5.16, 1.01), (1.78, 5.18, 1.02), (1.56, 5.2, 1.035), (1.46, 5.36, 1.05)], w=.1, round=False),
    'high_route': dict(p=HIGH, w=.13),           # past the cable car to the top
    'summit_ridge': dict(p=SUMMIT, w=.12),
    'gully': dict(p=GULLY[6:], w=.12),           # under the bridge, up the icefall
    'tunnel': dict(p=GULLY[:7] + TUNNEL[1:], w=.13),
    'ice_cave': dict(p=CAVEWAY, w=.13),
    'glacier': dict(p=GLACIER, w=.13),
    'avalanche': dict(p=AVAL, w=.14),
    'rib': dict(p=RIB, w=.13),
    'back_side': dict(p=BACK, w=.13),
    'lake_track': dict(p=TRACK, w=.14),
    'pressure_ridge': dict(p=PRESSURE, w=.13),
    'stream': dict(p=WADE, w=.12),
    'knoll': dict(p=KNOLL, w=.13),
    'log_bridge': dict(p=LOGS, w=.1),
    'woodshed': dict(p=YARD, w=.12),
}
SHOTS = {
    'start': ((-.1, .1, 1.0), (-.6, 3.4, .25), 62),
    'lake': ((-1.3, .9, .75), (-3.0, 3.4, .1), 62),
    'lake_low': ((-1.75, 2.45, .2), (-3.5, 3.7, .17), 66),
    'cabin': ((2.2, .25, .62), (3.1, 1.9, .2), 58),
    'massif': ((1.9, 1.5, 1.25), (2.7, 4.9, .75), 62),
    'road': ((4.2, 2.55, 1.0), (2.5, 4.3, .75), 66),
    'bridge': ((1.0, 4.0, .85), (2.05, 5.3, .92), 62),
    'bridge_low': ((2.62, 5.0, 1.16), (1.4, 5.4, 1.05), 66),
    'gully': ((1.12, 4.1, .36), (2.05, 5.4, .8), 66),
    'cave_mouth': ((-.75, 4.35, .42), (.15, 5.75, .3), 60),
    'cave': ((.1, 5.75, .27), (.1, 6.7, .32), 80),
    'glacier': ((-1.2, 5.6, .95), (.3, 6.9, .6), 62),
    'avalanche': ((-1.4, 4.5, .7), (-3.1, 6.0, .4), 60),
    'aval_low': ((-3.5, 4.95, .42), (-2.2, 5.6, .38), 66),
    'summit': ((3.6, 6.7, 2.05), (.4, 4.0, .4), 66),
    'station': ((1.0, 5.75, 1.6), (2.2, 6.7, 1.42), 60),
    'stream': ((-.75, 2.0, .45), (-.2, 4.3, .15), 62),
    'tunnel': ((.95, 3.75, .42), (1.9, 4.35, .42), 60),
    'valley': ((-.3, 2.3, .8), (1.2, 2.2, .3), 62),
}
# How much of a way is packed snow (1) and how much is bare rock blown clean (0).
WAYS = [(ROAD, .17, 1), (HIGH[:30], .15, .6), (HIGH[30:], .15, 0), (SUMMIT[8:], .165, 0), (SUMMIT[:9], .18, .8), (GULLY[6:], .14, 0), (GULLY[:7], .16, .6), (TUNNEL[:3], .16, .3), (TUNNEL[29:], .16, 1), (CAVEWAY[:9], .16, 0), (CAVEWAY[-15:], .16, 1),
        (GLACIER, .16, 1), (AVAL, .18, 1), (RIB, .15, 0), (BACK[:25], .15, .0), (BACK[24:], .15, 1), (TRACK[30:], .16, 1), (TRACK[:8], .16, 1), (PRESSURE[:6], .16, 1), (PRESSURE[-14:], .16, 1), (KNOLL[:8], .16, 1), (KNOLL[8:32], .15, 0), (KNOLL[32:], .16, 1), (LOGS[:25], .13, 1), (LOGS[36:], .13, 1), (YARD, .16, 1)]

def crest(w, line, width, sharp=.12, warp=0.):
    """A ridge along points (x, y, height)."""
    d, v = w.near(line); return v * (1 - smooth(sharp, 1, (d + warp) / width))
def smax(a, b, r): return .5 * (a + b + np.sqrt((a - b) ** 2 + r * r)) - .25 * r

def land(w):
    X, Y, n1, n2 = w.X, w.Y, w.n1, w.n2; w.near = lambda p: C.close(p, w, 1.25)  # only looks near the line, much faster; the window is the whole map
    # ---- The rock under the snow
    vx = X + .25 * noise(X * .8, Y * .8, 34) + .12 * fbm(X * 2, Y * 3, 35); vy = Y + .12 * fbm(X * 3, Y * 2, 36)
    fold = .5 * ridged(vx * 2.6 + vy * 1.1, 31, vy * 1.5) + .3 * ridged(vx * 6.1 - vy * 2., 32, vy * 4.) + .2 * ridged(vx * 14, 33, vy * 11)  # about .4 on average
    f = (fold - .42) * .34; h = .085 + .035 * n1 + .012 * n2 + .05 * smooth(0, .8, fbm(X * .9 + 3, Y * .9, 80))
    for line, wd, sh in (([(3.45, 3.95, .74), (3.62, 4.6, .98), (3.62, 5.2, 1.22), (3.42, 5.7, 1.5), (3.02, 6.2, 1.66), (2.45, 6.72, 1.44), (1.9, 6.75, 1.3), (1.55, 7.2, 1.05)], .98, .16), ([(1.35, 5.95, 1.1), (1.4, 5.45, 1.1), (1.52, 5.02, 1.04), (1.6, 4.86, .9)], .66, .26), ([(2.2, 4.3, .93), (2.9, 4.3, .98), (3.5, 4.4, .95)], .8, .2), ([(2.6, 3.9, .74), (3.6, 3.7, .6)], .95, .1), ([(3.6, 6.4, 1.36), (4.1, 6.9, .9)], .9, .1)):
        h = np.maximum(h, crest(w, line, wd, sh, f))
    h = np.maximum(h, crest(w, [(-4.7, 5.5, .62), (-4.1, 6.05, .78), (-3.4, 6.65, .98), (-2.75, 6.98, .96), (-2.1, 7.1, .74), (-1.7, 7.4, .6)], .95, .1, f)); h = np.maximum(h, crest(w, [(.24, 1.9, .3), (.3, 2.35, .39), (.36, 2.6, .34)], .42, .2, f * .6)); h = np.maximum(h, crest(w, [(-.62, 1.32, .2), (-.8, 1.5, .22)], .26, .1, f * .5))
    high = smooth(.16, .5, h); h = h + high * (.10 * (fold - .42) + .03 * fbm(X * 7, Y * 7, 15) + .018 * (ridged(vx * 17, 134, vy * 13) - .4)); h = mix(h, .35 * h + .65 * w.layers(h + .25 * (vx - X) + .16 * Y, .085, .62, 12) - .65 * .16 * Y - .65 * .25 * (vx - X), high * .8)
    # The gully is a cleft with walls.
    d, v = w.near(GULLY); wall = v + .55 * smooth(.13, .34, d + .3 * f) ** .8; h = np.where((d < .5) & (Y > 4.2), np.minimum(h, np.maximum(wall, v)), h)
    # Boulder fields under the walls show as bumps.
    h = h + .03 * smooth(.2, .7, fbm(X * 4, Y * 4, 81)) * smooth(.5, .15, h)
    # ---- The glacier: a tongue of ice between the massif and the left ridge, broken off in front
    d, v = w.near([(.75, 7.9, .96), (.55, 7.2, .87), (.3, 6.6, .74), (.12, 6.1, .6), (.08, 5.72, .47)]); side = (d + .10 * n1 + .05 * n2) / .92; edge = smooth(5.42, 5.62, Y + .10 * noise(X * 3.4, Y, 41) + .03 * n2 - .12 * np.abs(X - .1)); ice = v * (1 - .62 * smooth(.15, 1., side)) * edge * smooth(1.06, .92, side)
    dc, _ = w.near(CAVE[3:-2]); ice = np.maximum(ice, (.60 + .03 * n1 + .015 * n2) * smooth(.50, .27, dc + .04 * n2) * smooth(5.40, 5.60, Y + .05 * n2) * smooth(-1.08, -.92, X + .04 * n2))
    # Crevasses across it.
    cr = np.zeros(X.shape)
    for a, b, o in ((6.98, .16, 0), (6.72, .10, .2), (6.35, .13, -.1), (6.05, .09, .15)): q = Y - a - b * np.sin(X * 3. + o * 9) - .05 * n1 - .25 * (X - .3) ** 2; cr = np.maximum(cr, smooth(.055, .0, np.abs(q + .01 * n2)) * smooth(.62, .4, np.abs(X - .35 - o)))
    ice = ice - .11 * cr * smooth(.3, .5, ice); glac = smooth(-.03, .03, ice - h); h = np.maximum(h, ice)
    # ---- Snow: it lies as a smooth sheet over the rough rock; what stands out of the sheet is bare.
    soft = blur(blur(h, 7), 6); gy, gx = np.gradient(soft, C.CELL); st = np.hypot(gx, gy); sas = noise(X * 1.6 + .8 * n1, Y * 7. + 1.5 * n1, 51) * .6 + .4 * noise(X * 3.5, Y * 15 + n1, 52)  # ripples of the wind
    deep = .034 + .022 * n1 - .095 * smooth(.55, 1.15, st) - .03 * smooth(.05, .5, gx) + .02 * smooth(.05, .5, -gx) + .03 * smooth(.45, .1, h) * (n1 > -9) - .05 * glac * smooth(.5, 1, st)
    lee = np.zeros(X.shape)
    for s in (4, 8, 13, 19): lee = np.maximum(lee, (np.roll(h, s, 1) - h) * (1 - s / 26))  # behind whatever stands on its left the wind leaves a tail of snow
    deep = deep + .035 * smooth(.03, .16, lee) * smooth(1.4, .8, st); sheet = soft + deep + .005 * sas * smooth(.5, .2, st); rock = h; h = smax(rock, sheet, .008); snow = smooth(-.002, .010, sheet - rock)
    aval = 0
    # ---- The avalanche: a scoured run down the ridge and a lobe of rubble in front of it
    dl, vl = w.near([(-2.95, 6.55, .7), (-2.8, 6.1, .5), (-2.65, 5.75, .43), (-2.55, 5.5, .40)]); lobe = smooth(.95, .35, np.hypot((X + 2.55) / 1.15, (Y - 5.42) / .62) + .12 * n1 + .07 * n2); aval = lobe * smooth(5.0, 5.35, Y + .1 * n1); clump = .5 * ridged(X * 5.5 + n1, 61, Y * 5.5) + .5 * ridged(X * 11, 62, Y * 11 + n1)
    h = np.maximum(h, (.21 + .20 * lobe + .09 * (clump - .4)) * (lobe > .02)); run = smooth(.34, .2, dl + .05 * n2) * smooth(5.7, 6.1, Y); h = h - .035 * run; snow = np.maximum(snow * (1 - .75 * run * smooth(.1, .5, n2 + .2)), aval)
    w.h, w.sand = h, snow
    # ---- The lake
    x, y, a, b, z = LAKE; e = (np.hypot((X - x) / a, (Y - y) / b) - 1) * min(a, b) + .11 * n1 + .025 * n2; w.h = mix(z, w.h, smooth(0., .26, e)); bare = smooth(.015, -.015, e); drift = smooth(.12, .3, fbm(X * 1.1 + Y * .3, Y * 2.6, 71) + .25 * smooth(-.35, -.02, e) + .1 * n2); w.sand = mix(w.sand, drift, bare); w.h = w.h + bare * (.006 * drift + .0008 * n2); w.mud = np.maximum(w.mud, bare * (1 - drift)); lake = bare
    # The mouth of the stream has no ice.
    # ---- The stream, with shelves of ice along it
    keep = w.h.copy(); d, v = w.near(STREAM); reach = .15 + .05 * noise(X * 2.3, Y * 2.3, 72) + .02 * n2; e = d - reach; e = np.where(Y < 5.62, e, 9.); hx, hy, ha, hb = HOLE; eh = (np.hypot((X - hx) / ha, (Y - hy) / hb) - 1) * hb + .03 * n2 + .04 * n1
    v = np.where((d < .5) & (X < -1.2), .044, v); bed = v - .035 * smooth(0, -.07, e) - .004 + .007 * n2; w.h = np.where(e < 0, bed, mix(v + .016, w.h, smooth(0., .2, e))); w.h = np.where(eh < 0, .044 - .12 * smooth(0, -.12, eh), np.where((eh < .03) & (e > 0), np.maximum(w.h, .05), w.h)); wet = (e < .02) | (eh < .02); w.level = np.where(wet, v, w.level); w.level = np.where(eh < .02, .044, w.level)
    w.grav = np.maximum(w.grav, .95 * smooth(.02, -.03, np.minimum(e, eh))); w.sand = np.where(np.minimum(e, eh) < 0, 0, w.sand); w.mud = w.mud * smooth(-.01, .01, np.minimum(e, eh)); shelf = smooth(.0, .02, e) * smooth(.11, .05, e + .06 * n1) * (Y < 5.5); w.mud = np.maximum(w.mud, .85 * shelf); w.sand = w.sand * (1 - .9 * shelf); w.damp = np.maximum(w.damp, smooth(.05, 0, np.minimum(e, eh)))
    bank = np.minimum(e, eh)
    g = np.zeros((*X.shape, 2)); best = np.full(X.shape, 99.)
    for p, q in zip(STREAM, STREAM[1:]): k = along([(*p[:2], 0), (*q[:2], 0)], X, Y)[0]; m = k < best; best = np.where(m, k, best); u = np.array([q[0] - p[0], q[1] - p[1]]); g[m] = u / max(np.hypot(*u), 1e-6) * (.24 + 2.2 * max(0, p[2] - q[2]) / max(np.hypot(*u), 1e-6))
    w.flow = np.where((e < .05)[..., None], g * smooth(0, -.1, e)[..., None], w.flow)
    # The tool raises a bank at the edge of the map: here a drift leans on it.
    e = np.min([X - C.X0, C.X1 - X, Y - C.Y0, C.Y1 - Y], 0); w.h = w.h + smooth(.60 + .06 * n1, .06, e) * (.33 + .09 * n1 + .05 * sas) - smooth(.34 + .05 * n1, .02, e) * (.30 + .1 * n1)
    # ---- Ways: beaten into the snow, or over bare rock
    clear = np.full(X.shape, 9.)
    crag = .6 * ridged(vx * 5.3 - vy * 1.7, 132, vy * 3.6) + .4 * ridged(vx * 12 + vy * 3, 133, vy * 10)
    for p, half, pack in WAYS:
        lev, was = w.level.copy(), w.h.copy(); d = way(w, p, half, pack, crag, clear); clear = np.minimum(clear, d - half); on = smooth(half + .03, half - .03, d + .02 * n2); berm = pack * smooth(half - .02, half + .03, d) * smooth(half + .11, half + .04, d); w.h = w.h + .012 * berm * (1 + n2); w.sand = mix(w.sand, np.full(X.shape, pack) if pack in (0, 1) else smooth(.5 - pack * .6, .7 - pack * .6, .5 + .5 * n1 + .3 * n2) * 1., on)
        if p[0] == CAVEWAY[0]: w.level = lev
        if p[0] in (LOGS[0], LOGS[36]): t = smooth(.0, .09, bank); w.h = mix(was, w.h, t); w.level = np.where(bank < .03, lev, w.level); w.sand *= smooth(-.02, .02, bank)
        w.mud = w.mud * (1 - on)
    w.plate(3.0, 6.12, .15, .13, 1.65, .08); w.plate(-2.9, 6.72, .16, .12, .9, .08); w.plate(1.5, 5.2, .1, .1, 1.035, .06); w.plate(2.52, 5.1, .1, .1, 1.035, .06); w.plate(1.95, 6.6, .2, .1, 1.33, .06)
    # Walls get their buttresses and ledges now, so that the banks of the ways have them too: the ground is pulled in and out along its slope.
    for p in C.TRUNK.values(): clear = np.minimum(clear, w.near(p)[0] - .18)
    clear = np.minimum(clear, w.near(TRACK)[0] - .16)
    gy, gx = np.gradient(blur(blur(w.h, 5), 5), C.CELL); st = np.hypot(gx, gy); m = smooth(.65, 1.3, st) * smooth(.02, .14, clear) * (Y < 7.7); nice = smooth(-.08, .02, ice - w.h + .02) * (Y > 5.35); big = np.round(fbm(vx * 3.1, vy * 3.1, 141) * 3 + .3 * n2) / 3
    pull = m * (.10 * (blur(crag, 2) - .42) + .085 * big * (1 - nice) + .014 * (ridged(vx * 21, 142, vy * 16 + w.h * 9) - .4)); pull = np.clip(pull, -.08, .08) / C.CELL / np.maximum(st, .3); iy, ix = np.mgrid[0:C.D, 0:C.W]; fx, fy = np.clip(ix + gx * pull, 0, C.W - 1.001), np.clip(iy + gy * pull, 0, C.D - 1.001); a, b = fx.astype(int), fy.astype(int); u, v = fx - a, fy - b
    pulled = lambda A: mix(mix(A[b, a], A[b, a + 1], u), mix(A[b + 1, a], A[b + 1, a + 1], u), v); h0 = w.h; w.h = pulled(w.h); w.sand = np.minimum(w.sand, np.where(m > .3, pulled(w.sand), 1)); dip = .22 * X + .12 * Y + .03 * n1; w.h = mix(w.h, .4 * w.h + .6 * (w.layers(w.h + dip, .062, .6, 14) - dip), m * .75 * (1 - nice)); w.h = mix(w.h, np.clip(w.h, blur(blur(w.h, 3), 2) - .05, blur(blur(w.h, 3), 2) + .022), smooth(.0, .3, m)); rock = np.where(m > .05, np.maximum(rock, w.h * (w.sand < .5)), rock)
    # Over the ice the track is a strip of trodden snow.
    d, _ = w.near(TRACK); q = smooth(.15, .11, d + .02 * n2) * lake; w.sand = np.maximum(w.sand, q); w.mud *= 1 - q; w.h = w.h + .004 * q
    d, _ = w.near(PRESSURE); q = smooth(.2, .1, d + .05 * n1) * lake; w.sand *= 1 - q; w.mud = np.maximum(w.mud, q)
    # Where the buildings stand.
    for x, y, a, b, z in ((3.05, 1.72, .42, .3, .115), (2.1, 1.75, .16, .34, .11), (1.1, 1.72, .26, .32, .115), (-3.42, 1.72, .0, .0, .06)): a and w.plate(x, y, a, b, z, .16)
    # Tyres have cut two ruts in everything trodden.
    global RUTS
    RUTS = [ROAD, HIGH[:26], GLACIER, AVAL, TRACK, KNOLL[:8], KNOLL[34:], LOGS[:24], LOGS[37:], YARD, BACK[26:], CAVEWAY[-15:], TUNNEL[31:]]
    for p in RUTS: d, _ = w.near(p); r = smooth(.026, .008, np.abs(d - .048 + .006 * n2)) * w.sand; w.h -= .0085 * r; w.tint *= 1
    # Steep ground is bare.
    gy, gx = np.gradient(w.h, C.CELL); st = np.hypot(gx, gy); bareness = smooth(.85, 1.35, blur(st, 1) + .12 * n2) * (1 - .85 * aval); bareness = bareness * smooth(.06, 0., w.h - rock); w.sand *= 1 - bareness; w.grav = np.maximum(w.grav, smooth(.2, .55, fbm(X * 2.6, Y * 2.6, 84)) * smooth(.9, .4, st) * (1 - w.sand) * (1 - w.mud) * .8); ice_ = glac * (1 - smooth(0, .03, w.h - np.maximum(ice, 0) - .06)); w.grav *= 1 - ice_ * (Y > 5.4)
    # Colours of the bare ground.
    base = mix(np.array([.15, .16, .18]), np.array([.24, .235, .23]), smooth(-.4, .6, noise(X * 1.1, Y * 1.6, 86))[..., None]) * (1 + .28 * n1 + .25 * n2)[..., None]; rust = smooth(.3, .7, fbm(vx * 3.5, Y * 1.1, 87)); base = mix(base, np.array([.27, .2, .14]), .4 * rust[..., None])
    ice_ = np.maximum(ice_, smooth(.52, .40, dc) * (Y > 5.38) * smooth(-1.2, -1.05, X), smooth(1.08, .95, side) * (Y > 6.)); blue = mix(np.array([.36, .68, .9]), np.array([.66, .88, 1.]), smooth(-.5, .5, fbm(X * 2., Y * 2. + w.h * 14, 88))[..., None]) * (1 + .12 * n2)[..., None]; w.tint = mix(base, blue, ice_[..., None]); w.tint = mix(w.tint, np.array([.78, .8, .84]), (smooth(.5, 1., w.sand) ** 2)[..., None])
    for p in RUTS: d, _ = w.near(p); r = smooth(.17, .1, d + .03 * n2) * w.sand; w.tint *= (1 - .22 * r)[..., None]  # trodden snow is greyer
    icy = fall_ice(w); w.tint = mix(w.tint, np.array([.62, .82, .95]), icy[..., None]); w.sand *= 1 - icy
    w.damp = np.maximum(w.damp, .5 * icy)
    # ---- Holes in the hills
    w.tunnel(TUNNEL[4:32], .15, .22, .05, .3); t = w.tint.copy(); w.tint = mix(w.tint, blue, (smooth(.9, .75, np.hypot((X + .3) / 1.15, (Y - 6.05) / .85)))[..., None]); cavern(w, [(CAVE, .165), ([(.24, 6.3, .23), (.1, 6.45, .26)], .24)], .27); w.whole.covers[-1]['tint'] = np.where(w.whole.covers[-1]['m'][..., :1] > .5, w.whole.covers[-1]['tint'], w.whole.covers[-1]['tint'])
    d, _ = w.near(CAVE); inn = smooth(.3, .2, d) * (w.whole.covers[-1]['on']); w.sand *= 1 - inn; w.grav = np.maximum(w.grav * (1 - inn), inn * smooth(.0, .5, n1 + .3 * n2) * .9); w.mud = np.maximum(w.mud * (1 - inn), 0); w.tint = mix(w.tint, np.array([.3, .42, .5]), .6 * inn[..., None])
    d, _ = w.near(TUNNEL); inn = smooth(.26, .16, d) * w.whole.covers[-2]['on']; w.sand *= 1 - inn; w.grav = np.maximum(w.grav * (1 - inn), inn * smooth(-.1, .4, n1 + .3 * n2) * .8)
    w.mud *= 1 - w.sand; rim(w, 3)
def way(w, pts, half, pack, crag, clear):
    """Like w.carve, but the banks are rough where they are rock and lie flatter where they are heaped snow, and a rocky way keeps its bumps. Ways that were made before stay as they are (clear: distance from them)."""
    d, v = w.near(pts); fill = smooth(-.02, .05, v - w.h); q = d + .16 * (crag - .42) * (1 - fill) * smooth(half, half + .08, d); soft = mix(.13, .30, fill); t = np.maximum(smooth(half, half + soft, q), smooth(.06, -.01, clear)); rough = (1 - pack) * np.clip(crag - .42, -.25, .3) * .05
    w.h = mix(v + (.005 + .004 * (1 - pack)) * w.n2 + rough, w.h, t) + .10 * (crag - .42) * (1 - fill) * 4 * t * (1 - t) * smooth(.02, .12, np.abs(w.h - v)); w.level = np.where((d < half) & (w.h > w.level), np.nan, w.level); return d
def fall_ice(w):
    """Frozen falls: where ice hangs on the walls of the gully."""
    d, _ = w.near(GULLY); c = fbm(w.X * 4.5, w.Y * 4.5, 93); gy, gx = np.gradient(w.h, C.CELL); return smooth(.12, .3, c) * smooth(.8, 1.4, np.hypot(gx, gy)) * smooth(.42, .3, d) * smooth(4.35, 4.6, w.Y)


def build(k):
    import bpy
    from regions import winter_kit as K
    from regions.winter_kit import Spot, SNOW, LOG, BOARD, OLDW, ICE
    from regions.village import cling, keg, crate, coil, lantern, tufts
    r = k.rnd; G = k.ground; w = k.w; K.ruts(k, [q for q in C.TRUNK.values()]); keep_free(k, TRAILS); low = (.27, .345, .45); pale = (.46, .48, .52); z = LAKE[4]
    # ---- The log cabin, with a porch, a stack of wood, skis and a snowman
    S = Spot(k, 3.05, 1.76, .115, .10); cw, cd, ch = .30, .20, .225; [k.stone(S.at(u, v, -.004), (.034, .02, .02), S.yaw, (.62, .64, .68), None) for u in np.linspace(-cw, cw, 9) for v in (-cd, cd)]; K.logwalls(S, cw, cd, ch, gaps=[('y', .05, .135, .135)]); k.box(S.at(0, 0, ch / 2), (cw * .96, cd * .96, ch / 2), 'black', S.yaw); K.pitched(S, cw, cd, ch, .13, .055, front=.08, snow=.042)
    S.box((.0925, -cd - .008, .066), (.040, .004, .066), 'plank', tint=(.85, .55, .38), m=.12); [S.box((.0925 + u, -cd - .013, .066), (.0012, .002, .064), 'black') for u in (-.02, 0, .02)]; [S.box((.0925, -cd - .014, e), (.036, .002, .005), 'plank', tint=(.6, .38, .26)) for e in (.03, .1)]; S.rod((.122, -cd - .013, .066), (.122, -cd - .022, .066), .0025, 'steel'); [S.box((.0925 + q, -cd - .012, .068), (.005, .008, .07), 'plank', tint=(1.2, 1.05, .85)) for q in (-.045, .045)]; S.box((.0925, -cd - .012, .138), (.052, .009, .005), 'plank', tint=(1.2, 1.05, .85))
    for u in (-.19, -.055, .215): K.window(S, u, -cd - .013, .095)
    K.window(S, -cw - .014, .02, .1, face='x'); K.window(S, cw + .014, -.02, .1, face='X'); K.window(S, -.12, cd + .013, .1, face='Y')
    [S.box((-cw + (i + .5) * 2 * cw / 26, -cd - .062, .003), (cw / 26 * .94, .058, .004), 'plank', tint=np.array(OLDW) * r.uniform(.65, 1.1)) for i in range(26)]; k.box(S.at(0, -cd - .06, 0), (cw, .06, .006), 'none', S.yaw, hit='solid')
    eave = .225 + .13 - (cd + .095) * .65
    for u in (-cw + .01, -.02, .16, cw - .01): S.rod((u, -cd - .105, 0), (u, -cd - .105, eave + .012), .008, 'stick', None, 7, np.array(LOG) * .9, m=.12)
    [S.rod((u0, -cd - .105, e), (u1, -cd - .105, e), .0045, 'stick', None, 6, LOG, m=.12) for e in (.036, .062) for u0, u1 in ((-cw + .01, -.02), (.16, cw - .01))]; K.icicles(k, S.at(-cw - .04, -cd - .143, eave - .03), S.at(cw + .04, -cd - .143, eave - .03), 44, (.012, .055)); K.icicles(k, S.at(-cw - .04, cd + .064, .178), S.at(cw + .04, cd + .064, .178), 30, (.012, .05))
    c = S.at(.17, .07, .225); [k.stone(c + [0, 0, .013 * i], (.026, .024, .0066), S.yaw, (.7, .68, .66), None, .06) for i in range(14)]; k.box(c + [0, 0, .188], (.03, .028, .005), 'stone', S.yaw, tint=(.6, .6, .6)); K.cap(k, c[0], c[1], c[2] + .193, .03, .014)
    lantern(k, *S.at(.03, -cd - .035, .15), 2.2, tall=0); K.firewood(k, S, -.29, -.24, -cd - .045, .06, .02); K.bench(k, S, -.12, -cd - .04)
    T = Spot(k, *S.at(cw + .055, .03), S.yaw + PI / 2); K.firewood(k, T, -.15, .15, 0, .10, .03); k.box(T.at(0, 0, .05), (.155, .032, .055), 'none', T.yaw, hit='solid'); [T.rod((u, .0, -.02), (u, .0, .13), .005, 'stick', None, 5, OLDW) for u in (-.158, .158)]; T.box((0, .0, .122), (.18, .05, .003), 'iron', 0, .14, tint=(.6, .55, .5), m=.2)
    for u, a in ((-.265, .06), (-.247, .02)): S.rod((u, -cd - .02, .006), (u + a * .2, -cd - .012, .17), .0035, 'plank', .003, 4, (1.6, .5, .35), m=.1); S.box((u + .008, -cd - .022, .09), (.0015, .0015, .08), 'black')
    p = S.at(-.40, -.30); g = G(*p[:2]); [K.block(k, p[0], p[1], q, .5, None, g + e, 'solid', .2, (1, 1, .92)) for q, e in ((.082, .03), (.058, .088), (.040, .128))]; k.rod((p[0], p[1] - .02, g + .13), (p[0] + .004, p[1] - .042, g + .128), .0035, 'red', .001, 5, (1.8, 2.5, .6)); [k.rod((p[0] + u, p[1] - .018, g + .138), (p[0] + u, p[1] - .021, g + .138), .0022, 'black', None, 5) for u in (-.007, .007)]; k.rod((p[0], p[1], g + .145), (p[0], p[1], g + .149), .02, 'black', None, 10); k.rod((p[0], p[1], g + .149), (p[0], p[1], g + .172), .0135, 'black', .0125, 10); [k.rod((p[0] + s * .024, p[1], g + .095), (p[0] + s * .066, p[1] - .012, g + .12), .0022, 'stick', .001, 5, (.5, .4, .35), rough=.004) for s in (-1, 1)]
    c = S.at(.24, -.36); k.rod((*c[:2], G(*c[:2])), (*c[:2], G(*c[:2]) + .03), .022, 'bark', None, 10, (.8, .7, .6)); k.rod((c[0], c[1], G(*c[:2]) + .028), (c[0] + .035, c[1] + .012, G(*c[:2]) + .075), .0026, 'stick', None, 5, (1.4, 1.1, .8)); k.box((c[0] + .002, c[1], G(*c[:2]) + .034), (.013, .003, .008), 'steel', .3, .0, .6)
    for _ in range(26): u, v = r.normal(0, .055, 2); q = c[:2] + [u, v]; k.box((*q, G(*q) + .004), (.013, .005, .004), 'plank', r.uniform(0, 3), r.uniform(-.4, .4), r.uniform(-.4, .4), (1.6, 1.3, .9), .1)
    # ---- The woodshed that the yard road runs through
    S = Spot(k, 2.105, 1.72, .11, PI / 2 + .02); W, D, H = .27, .205, .215; [S.rod((u, s * D, -.03), (u, s * D, H + .005), .0095, 'stick', None, 7, np.array(LOG) * .85, m=.12, hit='solid') for u in (-W, 0, W) for s in (-1, 1)]; [S.rod((-W - .03, s * D, H), (W + .03, s * D, H), .009, 'stick', None, 7, LOG, m=.12) for s in (-1, 1)]; [S.rod((u, -D - .02, H + .008), (u, D + .02, H + .008), .008, 'stick', None, 7, LOG, m=.12) for u in (-W, 0, W)]
    K.pitched(S, W, D, H + .01, .13, .05, snow=.05); k.box(S.at(0, 0, H + .03), (W + .03, D + .03, .02), 'none', S.yaw, hit='deck')
    for s in (-1, 1): K.firewood(k, S, -W + .012, -.012, s * (D - .004), .15, .034); K.firewood(k, S, .012, W - .012, s * (D - .004), .11 if s > 0 else .165, .034); k.box(S.at(0, s * (D - .002), .06), (W, .035, .07), 'none', S.yaw, hit='solid')
    lantern(k, *S.at(0, 0, H - .015), 2.6, tall=0); K.icicles(k, S.at(-W - .04, D + .055, .175), S.at(W + .04, D + .055, .175), 26, (.012, .045)); K.icicles(k, S.at(-W - .04, -D - .055, .175), S.at(W + .04, -D - .055, .175), 26, (.012, .045))
    # ---- The cable car: valley station, two trestles, the station below the summit
    S = Spot(k, 1.12, 1.62, .115, PI / 2 + .09); W, D, H = .20, .155, .26
    [k.stone(S.at(u, v, .03), (.03, .022, .036), S.yaw, (.66, .68, .72), None) for u in np.linspace(-W, W, 7) for v in (-D, D)]
    for i in range(24): u = -W + (i + .5) * 2 * W / 24; [S.box((u, s * D, .06 + (H - .06) / 2), (W / 24 * .94, .005, (H - .06) / 2), 'plank', tint=np.array(BOARD) * r.uniform(.6, 1.05)) for s in (-1, 1)]
    for i in range(18): v = -D + (i + .5) * 2 * D / 18; S.box((-W, v, .06 + (H - .06) / 2), (.005, D / 18 * .94, (H - .06) / 2), 'plank', tint=np.array(BOARD) * r.uniform(.6, 1.05))
    k.box(S.at(-W, 0, .1), (.012, D, .13), 'none', S.yaw, hit='solid'); [k.box(S.at(0, s * D, .1), (W, .012, .13), 'none', S.yaw, hit='solid') for s in (-1, 1)]; [S.rod((u, v, 0), (u, v, H), .010, 'stick', None, 7, LOG, m=.12, hit='solid') for u in (-W, W) for v in (-D, D)]; K.pitched(S, W, D, H, .12, .055, snow=.045, ends=False)
    for i in range(12): v = -D + (i + .5) * 2 * D / 12; g = .12 * (1 - abs(v) / D); [S.box((s * W, v, H + g / 2 - (.0 if s < 0 else .0)), (.004, D / 12 * .95, g / 2 + .003), 'plank', tint=np.array(BOARD) * r.uniform(.6, 1.)) for s in (-1, 1)]
    k.box(S.at(-.01, 0, .02), (W, D, .028), 'none', S.yaw, hit='solid'); [S.box((-W + (i + .5) * 2 * W / 16, 0, .045), (W / 16 * .94, D * .97, .004), 'plank', tint=np.array(OLDW) * r.uniform(.6, 1.)) for i in range(16)]; K.wheel(k, S.at(-.02, 0, .235), .09, S.yaw); K.window(S, -.08, -D - .006, .17); K.window(S, .08, -D - .006, .17); K.window(S, -.03, D + .006, .17, face='Y'); lantern(k, *S.at(.1, .05, .235), 3., tall=0); q = [S.at(*c) for c in ((W + .012, -.13, H + .012), (W + .012, .13, H + .012), (W + .012, .13, H + .075), (W + .012, -.13, H + .075))]; S.box((W + .008, 0, H + .043), (.003, .134, .035), 'plank', tint=OLDW); k.put('paint:winter_signs', q, [[0, 1, 2], [0, 2, 3]], [(0, 0), (1, 0), (1, .125), (0, .125)]); K.icicles(k, S.at(-W - .04, -D - .052, .21), S.at(W + .04, -D - .052, .21), 22, (.012, .05))
    crate(k, *S.at(.12, -.1, .05), .024, .3); keg(k, *S.at(.14, .1, .05))
    v0 = S.at(-.02, 0, .235); P1, P2 = (1.39, 3.66), (1.66, 5.62); h1, h2 = .70, .44; ax = math.atan2(P2[1] - 1.7, P2[0] - 1.1); K.trestle(k, *P1, h1, ax); K.trestle(k, *P2, h2, ax + .02); top = np.array([1.68, 6.96, 1.30])
    U = Spot(k, *top, PI / 2 + .06); zz = max(G(*U.at(u, v)[:2]) for u in (-.2, 0, .2) for v in (-.13, 0, .13)); U.o[2] = zz = max(zz + .012, 1.31)
    for i in range(16): U.box((-.24 + (i + .5) * .03, 0, -.004), (.0141, .17, .005), 'plank', tint=np.array(OLDW) * r.uniform(.6, 1.1))
    k.box(U.at(0, 0, -.006), (.24, .17, .01), 'none', U.yaw, hit='solid'); [U.rod((u, v, G(*U.at(u, v)[:2]) - zz - .04), (u, v, .22 if u > -.1 else .0), .009, 'stick', None, 7, LOG, m=.12, hit='solid') for u in (-.23, -.04, .22) for v in (-.155, .155)]
    for s in (-1, 1):
        for i in range(12): U.box((-.04 + (i + .5) * .26 / 12, s * .155, .10), (.0102, .004, .10), 'plank', tint=np.array(BOARD) * r.uniform(.6, 1.05))
    for i in range(15): U.box((.22, -.155 + (i + .5) * .31 / 15, .13), (.004, .0098, .13), 'plank', tint=np.array(BOARD) * r.uniform(.6, 1.05))
    V = Spot(k, *U.at(.09, 0, .0), U.yaw); K.pitched(V, .14, .155, .20, .10, .05, snow=.04, ends=False); k.box(V.at(0, 0, .12), (.14, .16, .12), 'none', V.yaw, hit='solid'); K.wheel(k, U.at(.06, 0, .17), .09, U.yaw); K.window(U, .1, -.161, .12); K.window(U, .1, .161, .12, face='Y'); lantern(k, *U.at(.02, .0, .185), 2.5, tall=0); K.icicles(k, V.at(-.18, -.205, .17), V.at(.18, -.205, .17), 24, (.012, .05)); K.icicles(k, V.at(-.18, .205, .17), V.at(.18, .205, .17), 24, (.012, .05))
    v3 = U.at(.06, 0, .17); n = np.array([-math.sin(ax), math.cos(ax), 0]) * .09; a1, a2 = np.array([*P1, G(*P1) + h1 + .014]), np.array([*P2, G(*P2) + h2 + .014])
    for s in (-1, 1): [k.pipe(k.sag(tuple(p + n * s), tuple(q + n * s), dip, 18), .0019, 'black', 4, (2., 2., 2.2)) for p, q, dip in ((v0, a1, .03), (a1, a2, .05), (a2, v3, .012))]
    def on(p, q, dip, f, s): return tuple(mix(p + n * s, q + n * s, f) - [0, 0, dip * math.sin(PI * f)])
    K.gondola(k, on(a1, a2, .05, .42, 1), a2 - a1); K.gondola(k, on(v0, a1, .03, .42, -1), a1 - v0, (.45, .75, 1.)); K.gondola(k, on(a2, v3, .012, .5, -1), v3 - a2, (1.25, 1.05, .45), .085)
    # ---- Bridges
    k.bridge(k.sag(*SPAN, .035, 18), .095, 'plank', tint=(1.05, .95, .84))
    for (x, y, e), sx in ((SPAN[0], 1), (SPAN[1], -1)):
        for s in (-1, 1): k.rod((x, y + s * .125, min(G(x, y + s * .125), e) - .08), (x, y + s * .118, e + .15), .0115, 'stick', .009, 8, (.85, .72, .58), m=.12); k.rod((x, y + s * .118, e + .135), (x + sx * .26, y + s * .19, G(x + sx * .26, y + s * .19) - .01), .0022, 'rope', None, 4); K.cap(k, x, y + s * .118, e + .15, .012, .012); k.pipe(k.sag((x, y + s * .118, e + .125), (mix(SPAN[0][0], SPAN[1][0], .5), mix(SPAN[0][1], SPAN[1][1], .5) + s * .107, e + .035), .02, 7), .0026, 'rope', 5)
        k.rod((x, y - .135, e + .128), (x, y + .135, e + .128), .0075, 'stick', None, 6, (.8, .68, .55), m=.12)
    k.logs(LOGS[23], LOGS[37], .021, .085, 5, (.8, .68, .56)); [k.rod((x, y + s * .115, G(x, y + s * .115) - .04), (x, y + s * .11, .37), .006, 'stick', None, 6, OLDW, m=.1) for x, y in ((-.62, 3.535), (-.24, 3.46), (.12, 3.4)) for s in (-1, 1)]; [k.rod((-.62, 3.535 + s * .11, .36), (.12, 3.4 + s * .11, .36), .004, 'stick', None, 6, OLDW, m=.1, rough=.004) for s in (-1, 1)]
    # Planks over the great crevasse.
    i = min(range(len(GLACIER)), key=lambda i: math.hypot(GLACIER[i][0] - .5, GLACIER[i][1] - 6.85)); k.bridge([GLACIER[i - 2], GLACIER[i], GLACIER[i + 2]], .1, 'plank', False, (1.1, 1., .85))
    # ---- The snow gallery over the way behind the lake
    S = Spot(k, -4.35, 3.32, .14, PI / 2 - .10); L = .40; hi, lo = .30, .235
    for u in np.linspace(-L, L, 6): S.rod((u, -.20, -.04), (u, -.20, lo), .0105, 'stick', None, 7, np.array(LOG) * .85, m=.12, hit='solid'); S.rod((u, .19, -.04), (u, .19, hi), .0105, 'stick', None, 7, np.array(LOG) * .85, m=.12, hit='solid'); S.rod((u, -.24, lo + .002), (u, .22, hi + .004), .009, 'stick', None, 7, LOG, m=.12); S.rod((u, -.20, lo - .055), (u, -.13, lo + .012), .005, 'stick', None, 5, LOG, m=.12)
    for e in np.arange(.005, .27, .026): S.rod((-L - .03, .207, e), (L + .03, .207, e), .0135, 'weathered_brown_planks', None, 7, np.array(LOG) * r.uniform(.6, .95), m=.22)
    S.rod((-L - .03, -.2, lo), (L + .03, -.2, lo), .009, 'stick', None, 7, LOG, m=.12); at = math.atan2(hi - lo, .46); [S.box((0, -.255 + (i + .5) * .029, lo + .016 + (i + .5) * .029 * math.tan(at) - .003), (L + .05, .0142, .004), 'plank', 0, at, tint=np.array(OLDW) * r.uniform(.6, 1.05)) for i in range(17)]; k.box(S.at(0, -.01, .29), (L + .05, .24, .012), 'none', S.yaw, at, hit='deck'); k.box(S.at(0, .21, .1), (L + .03, .016, .2), 'none', S.yaw, hit='solid'); K.slab(k, S, -L - .05, L + .05, -.262, lo + .022, .235, hi + .024, .055, .024, .03); K.icicles(k, S.at(-L - .04, -.285, lo + .008), S.at(L + .04, -.285, lo + .008), 60, (.015, .08)); [lantern(k, *S.at(u, .02, .235), 1.6, tall=0) for u in (-.2, .2)]
    # ---- On the lake: a fisherman's hut on runners, a sledge, cracks, plates pushed up by the frost
    S = Spot(k, -2.16, 3.18, z + .012, .5); W, D, H = .085, .07, .15; [S.box((0, s * D * .8, -.003), (W * 1.35, .006, .006), 'plank', tint=OLDW) for s in (-1, 1)]
    for s in (-1, 1): [S.box((-W + (i + .5) * 2 * W / 8, s * D, H / 2), (W / 8 * .95, .004, H / 2), 'plank', tint=np.array((.5, .75, .95)) * r.uniform(.6, 1.05)) for i in range(8)]; [S.box((s * W, -D + (i + .5) * 2 * D / 7, H / 2), (.004, D / 7 * .95, H / 2), 'plank', tint=np.array((.5, .75, .95)) * r.uniform(.6, 1.05)) for i in range(7)]
    K.pitched(S, W, D, H, .045, .025, snow=.022); k.box(S.at(0, 0, H / 2), (W, D, H / 2 + .02), 'none', S.yaw, hit='solid'); K.window(S, -.035, -D - .004, .09, .02, .02); S.box((.04, -D - .006, .062), (.026, .003, .06), 'plank', tint=(.85, .6, .4), m=.1); S.rod((.05, .03, .16), (.05, .03, .235), .007, 'rust', None, 8); S.rod((.05, .03, .235), (.05, .03, .245), .011, 'rust', .003, 8); lantern(k, *S.at(-.07, -D - .03, .13), 1.4, tall=0)
    T = Spot(k, -2.42, 3.02, z + .006, -.5); [T.rod((-.075, s * .026, .004), (.07, s * .026, .004), .0028, 'plank', None, 5, (1.3, 1., .7), m=.1) for s in (-1, 1)]; [T.rod((.07, s * .026, .004), (.09, s * .024, .026), .0028, 'plank', None, 5, (1.3, 1., .7), m=.1) for s in (-1, 1)]; [T.box((u, 0, .022), (.008, .032, .002), 'plank', tint=(1.3, 1., .7), m=.1) for u in np.linspace(-.065, .06, 6)]; [T.rod((u, s * .026, .004), (u, s * .024, .021), .002, 'plank', None, 4, (1.2, .9, .6)) for u in (-.05, 0, .045) for s in (-1, 1)]; crate(k, *T.at(-.03, 0, .024), .019, T.yaw); keg(k, *T.at(.022, 0, .024), .013, .035); k.pipe([T.at(.09, 0, .026), T.at(.13, .02, .006), T.at(.18, .0, .003)], .0014, 'rope', 4)
    x, y = -2.36, 3.36; k.rod((x, y, z - .004), (x, y, z + .0035), .021, 'black', None, 14, (.4, .9, 1.1)); [K.block(k, x + .034 * math.cos(t), y + .034 * math.sin(t), r.uniform(.012, .02), .7, (.95, 1.3, 1.5), z + .001) for t in np.arange(9) * .7]; k.rod((x + .05, y, z), (x + .01, y, z + .045), .0015, 'stick', None, 4); k.rod((x + .01, y, z + .045), (x, y, z), .0003, 'black', None, 3)
    def crack(p, d, n, wd, depth=0):
        q = [np.array(p, float)]
        for i in range(n):
            d += r.normal(0, .28); a = q[-1] + np.array([math.cos(d), math.sin(d)]) * r.uniform(.05, .13)
            if k.at('mud', *a) < .5: break
            q.append(a)
            if depth < 2 and r.random() < .3: crack(a, d + r.choice([-1, 1]) * r.uniform(.6, 1.2), n // 2, wd * .6, depth + 1)
        if len(q) < 2: return
        V = []; N = len(q)
        for i, a in enumerate(q): e = q[min(i + 1, N - 1)] - q[max(i - 1, 0)]; o = np.array([-e[1], e[0]]) / max(np.hypot(*e), 1e-6) * wd * (1 - i / N) * r.uniform(.5, 1.3); V += [(*(a - o), w.h[int((a[1]) / .01), int((a[0] + 5) / .01)] + .0022), (*(a + o), w.h[int((a[1]) / .01), int((a[0] + 5) / .01)] + .0022)]
        k.put('snow_02', V, [t for i in range(N - 1) for t in ([2 * i, 2 * i + 2, 2 * i + 3], [2 * i, 2 * i + 3, 2 * i + 1])], [(v[0] * 2, v[1] * 2) for v in V], np.array((1.25, 1.62, 1.8)) * r.uniform(.6, 1.))
    for _ in range(26): crack((r.uniform(-3.9, -1.5), r.uniform(1.6, 3.7)), r.uniform(0, 6.3), 12, r.uniform(.0012, .0034))
    ridge = curve([(-3.72, 2.98, 0), (-3.4, 2.52, 0), (-3.12, 2.1, 0), (-2.98, 1.82, 0), (-2.72, 1.56, 0)], 7)
    for i, q in enumerate(ridge):
        near = k.off(q[0], q[1], PRESSURE) < .16
        for _ in range(6 if not near else 5): x, y = q[0] + r.normal(0, .045), q[1] + r.normal(0, .045); K.plate(k, x, y, z + (.002 if near else r.uniform(0, .03)), r.uniform(.03, .06) if near else r.uniform(.045, .10), r.uniform(.006, .011), (r.uniform(-.16, .16), r.uniform(-.16, .16)) if near else (r.uniform(-.9, .9), r.uniform(-.7, .7)))
        for _ in range(4): K.block(k, q[0] + r.normal(0, .07), q[1] + r.normal(0, .07), r.uniform(.012, .035), .6, (.95, 1.35, 1.6), z + .002, tilt=1.)
    # Shelves of ice reach out over the stream.
    for i, q in enumerate(STREAM[3:36]):
        e = np.array(STREAM[i + 4][:2]) - np.array(q[:2]); o = np.array([-e[1], e[0]]) / np.hypot(*e)
        for s in (-1, 1):
            for _ in range(2): x, y = np.array(q[:2]) + o * s * r.uniform(.125, .19) + r.normal(0, .02, 2); lv = q[2] + .004; abs(k.at('h', x, y) - lv) < .03 and K.plate(k, x, y, lv + .002, r.uniform(.03, .07), .005, (r.uniform(-.05, .05), r.uniform(-.05, .05)), hit=None, tone=np.array((.8, 1.12, 1.28)) * r.uniform(.8, 1.1))
    for _ in range(26): t = r.uniform(0, 6.3); x, y = HOLE[0] + HOLE[2] * 1.0 * math.cos(t), HOLE[1] + HOLE[3] * 1.05 * math.sin(t); K.plate(k, x, y, .046, r.uniform(.025, .06), .005, (r.uniform(-.12, .12), r.uniform(-.12, .12)), hit=None)
    # ---- Firs
    done = []; ways = [p for p, _, _ in WAYS] + [TRACK, PRESSURE, TUNNEL]
    for x, y, h, kind in ((-.98, 1.38, .62, 'full'), (3.80, 2.02, .82, 'big'), (3.92, 1.66, .6, 'full'), (1.58, 1.16, .52, 'full'), (1.62, 2.12, .36, 'young'), (-1.62, 4.18, .5, 'slim'), (-.98, 3.3, .7, 'big'), (-1.24, 3.08, .4, 'young'), (.36, 5.22, .5, 'slim'), (.72, 4.92, .74, 'full'), (1.0, 4.72, .45, 'young'), (.62, 4.6, .33, 'young'), (-.86, 5.3, .55, 'full'), (4.45, 5.6, .7, 'big'), (.78, 2.2, .34, 'young')): K.fir(k, x, y, h, kind); done.append((x, y, h))
    for _ in range(4000):
        if len(done) >= 62: break
        x, y = r.uniform(-4.85, 4.85), r.uniform(.12, 7.85); edge = min(x + 5, 5 - x, y, 8 - y); h = r.uniform(.3, .95) * (1 if edge < .6 else .75); rad = h * .27
        if noise(x * .9, y * .9, 200) < (-.25 if edge < .55 else .35) or k.at('steep', x, y) > .9 or G(x, y) > .85 or k.at('mud', x, y) > .2 or k.at('level', x, y) > 0 or C.along(C.TRUNK['ring'], np.array([x]), np.array([y]))[0][0] < .2 + rad or any(k.off(x, y, p) < .15 + rad for p in ways) or any(math.hypot(x - a, y - b) < .30 * (h + c) for a, b, c in done) or k.off(x, y, [STREAM[0], STREAM[12], STREAM[25], STREAM[-1]]) < .4 or (2.3 < x < 3.8 and y < 2.2) or (.8 < x < 2.4 and 1.2 < y < 2.2) or math.hypot((x - .3) / 1.1, (y - 6.4) / 1.2) < 1 or math.hypot((x + 2.6) / 1.3, (y - 5.5) / .8) < 1 or (y < .5 and abs(x + .3) < .5): continue
        done.append((x, y, h)); K.fir(k, x, y, h)
    # ---- Rock: great blocks that the walls grow out of, rubble at their feet
    for n, x, y, s, t in (('dome', .98, 5.02, .5, .2), ('wedge', -4.45, 4.95, .5, .22), ('slab', .86, 3.42, .3, .1), ('long', 4.42, 5.05, .6, .3), ('wedge', -2.36, 6.1, .34, .16), ('loaf', -.86, 2.32, .28, .13), ('m4', -.68, 4.02, .26, .13), ('m0', .12, 3.86, .24, .1), ('dome', 2.9, 3.42, .4, .16), ('b', -3.05, 4.32, .26, .11), ('a', 3.3, 3.42, .3, .12), ('wedge', -.6, 5.6, .3, .1), ('long', .62, 3.98, .0, .0)):
        s and k.rock(n, x, y, s, t, None, (r.uniform(-.25, .25), r.uniform(-.25, .25)), low)
    cling(k, 74, (1.0, 4.7, 2.9, 7.7), (.12, .27), low, steep=(.8, 1.9), out=(.03, .075)); cling(k, 34, (-4.8, -1.5, 5., 7.7), (.14, .4), low, steep=(.8, 1.9), out=(.03, .075)); cling(k, 10, (.0, .7, 1.7, 2.9), (.1, .2), low)
    k.scatter(26, (-4.6, 4.6, .4, 7.6), BIG + ['loaf', 'dome'], (.18, .34), (.06, .16), 1.2, low, steep=.6, clear=[(STREAM, .22)]); k.scatter(150, (1., 4.6, 2.8, 7.4), MID + BIG[:3], (.07, .2), (.02, .09), .8, low, steep=1.6); k.scatter(110, (-4.6, -1.2, 5., 7.6), MID + BIG[:3], (.07, .18), (.02, .08), .8, low, steep=1.6)
    for q in KNOLL[9:31:2]: [k.rock(MID[r.integers(7)], q[0] + o + r.uniform(-.03, .03), q[1] + r.uniform(-.04, .04), r.uniform(.07, .13), r.uniform(.006, .02), tone=low) for o in (-.1, .02, .12)]
    for q in GULLY[9:-6:2]: [k.rock(MID[r.integers(7)], q[0] + o + r.uniform(-.03, .03), q[1] + r.uniform(-.05, .05), r.uniform(.06, .12), r.uniform(.004, .014), tone=low) for o in (-.1, .1)]
    for q in RIB[6:-4:3]: [k.rock(MID[r.integers(7)], q[0] + r.uniform(-.12, .12), q[1] + r.uniform(-.05, .05), r.uniform(.05, .1), r.uniform(.003, .012), tone=low) for _ in range(2)]
    for x0, x1, y0, y1, n in ((1.0, 4.6, 2.8, 7.5, 420), (-4.7, -1.2, 4.9, 7.6, 260), (-.1, .8, 1.6, 3., 90), (-1.2, .9, 4.3, 5.6, 60)): k.scatter(n, (x0, x1, y0, y1), SMALL + MID[:2], (.02, .07), (.006, .03), .9, low, steep=1.8, trunk=False, clear=[(ROAD, .15), (GLACIER, .15), (HIGH[:28], .13), (AVAL, .1), (TUNNEL[30:], .15), (BACK[22:], .13)])
    for q in STREAM[2:-2]: [k.rock((SMALL + MID)[r.integers(12)], q[0] + r.normal(0, .09), q[1] + r.normal(0, .05), r.uniform(.03, .09), r.uniform(.006, .03) if r.random() < .5 else .008, tone=(.3, .33, .37)) for _ in range(4)]
    # ---- The avalanche: blocks of snow, a few rocks, a fir it has broken
    way = curve(AVAL, 1); n = 0
    for _ in range(4000):
        if n >= 330: break
        x, y = r.normal(-2.6, .52), r.normal(5.46, .27); e = math.hypot((x + 2.55) / 1.2, (y - 5.44) / .66); s = float(np.clip(r.lognormal(-2.65, .6), .028, .27)); d = k.off(x, y, AVAL)
        if e > 1.05 or y < 4.95 + .2 * r.random() or k.at('trunk', x, y) < .3 or k.off(x, y, RIB) < .17 + s * .5 or k.off(x, y, BACK) < .17 + s * .5 or k.off(x, y, CAVEWAY) < .17 + s * .5 or (d < .13 + s * .45 and s > .085): continue
        n += 1; K.block(k, x, y, s, .55 if d > .13 + s * .45 else r.uniform(.25, .5))
    for _ in range(60): f = r.random(); x, y = mix(-2.95, -2.6, f) + r.normal(0, .12), mix(6.5, 5.8, f); k.off(x, y, RIB) > .24 and k.at('steep', x, y) < 1. and K.block(k, x, y, r.uniform(.03, .11), .5)
    for n, x, y, s, t in (('m3', -2.95, 5.78, .3, .16), ('b', -2.15, 5.72, .26, .13), ('m0', -2.4, 5.2, .24, .11), ('a', -3.35, 5.7, .26, .11), ('m4', -1.95, 5.5, .2, .1)): k.rock(n, x, y, s, t, None, (.3, -.2), low)
    a, b = np.array([-3.05, 5.22, .36]), np.array([-2.5, 5.12, .40]); k.rod(a, b, .02, 'bark', .012, 9, (.7, .6, .52), .2, 'solid', .006); [k.branch(mix(a, b, f), (r.normal(0, .5), r.normal(0, .8), .8), .005, .06, 2) for f in (.3, .5, .65, .8, .95)]
    # ---- The glacier: towers along its broken front and beside the crevasses; icicles in the mouth of the cave
    for x, y, a, h, u in [(x, 5.56 + .22 * abs(x - .1) ** 1.5 + r.normal(0, .03), r.uniform(.16, .27), r.uniform(.24, .40), r.uniform(-.4, .4)) for x in (-.8, -.66, -.52, -.38, -.3, .4, .5, .62, .76, .9)] + [(x, 5.74 + r.normal(0, .03), r.uniform(.16, .26), r.uniform(.26, .38), r.uniform(-.5, .5)) for x in (-.62, -.42, -.2, .36, .56, .74)] + [(r.uniform(-.6, 1.), y + r.normal(0, .05), r.uniform(.12, .26), r.uniform(.12, .24), r.uniform(-.5, .5)) for y in (7.42, 7.45, 7.5, 7.55, 7.4) for _ in range(2)] + [(x, y, a, h, .3) for x, y, a, h in ((.14, 6.2, .14, .12), (-.3, 6.05, .16, .14), (.5, 6.3, .16, .15), (-.1, 6.5, .12, .1), (.3, 6.5, .1, .1))]: k.off(x, y, CAVE) > .17 + a * .5 and K.serac(k, x, y, a, h, u)
    for _ in range(46): x, y = r.uniform(-.75, .9), 5.36 + r.normal(0, .07); abs(x) > .0 and k.off(x, y, CAVEWAY) > .17 and k.off(x, y, STREAM) > .15 and k.at('steep', x, y) < .7 and K.block(k, x, y, r.uniform(.02, .085), .6, np.array((.95, 1.4, 1.65)) * r.uniform(.8, 1.1), tilt=1.)
    K.dripping(k, CAVE, .15, 120, (.02, .10)); K.dripping(k, CAVE[4:10], .17, 40, (.03, .12)); K.dripping(k, CAVE[-10:], .17, 30, (.02, .09))
    for i, s in ((9, 1), (17, -1), (25, 1), (31, -1)):
        q = CAVE[i]; e = np.array(CAVE[i + 1][:2]) - np.array(q[:2]); o = np.array([-e[1], e[0]]) / np.hypot(*e) * s; c = np.array(q[:2]) + o * .13; k.light((*(np.array(q[:2]) + o * .05), q[2] + .16), (*(np.array(q[:2]) - o * .2), q[2] + .1), 9., (.25, .62, 1.), 3.); [K.serac(k, c[0] + r.normal(0, .02), c[1] + r.normal(0, .02), r.uniform(.03, .055), r.uniform(.06, .16), r.uniform(0, 3), sink=.02) for _ in range(3)]
    # ---- Ice on the walls of the gully and on every lip in the shade
    count = 0
    for _ in range(6000):
        if count >= 60: break
        x, y = (r.uniform(1.3, 2.9), r.uniform(4.4, 6.2)) if r.random() < .6 else (r.uniform(1.4, 4.4), r.uniform(3.1, 5.2)); a = r.uniform(0, 6.3); d = np.array([math.cos(a), math.sin(a)]) * .035; g0, g1 = G(x, y), G(x + d[0], y + d[1])
        if g0 - g1 < .06 or G(x - d[0], y - d[1]) - g0 > .015 or k.at('trunk', x, y) < C.TRUNK_W * .8: continue
        count += 1; K.lip_ice(k, x, y, d / .035, 12, .07, (.02, .10))
    # A fall that froze as it came down beside the bridge.
    for x0, y0, dx, wide in ((2.42, 5.40, -1, .36), (1.46, 4.90, 1, .34), (2.62, 5.76, -1, .34)): K.frozen_fall(k, x0, y0, dx, wide)
    # ---- The old tunnel: timber at both ends, lamps inside
    for i, s in ((6, 1), (27, -1)):
        q = TUNNEL[i]; e = np.array(TUNNEL[i + 1][:2]) - np.array(q[:2]); S = Spot(k, q[0], q[1], q[2], math.atan2(e[1], e[0]) - PI / 2)
        for v in (0, .10 * s): [S.rod((u * .165, v, min(-.03, G(*S.at(u * .165, v)[:2]) - q[2] - .03)), (u * .15, v, .215), .013, 'bark', .011, 8, (.85, .72, .6), m=.15, hit='solid') for u in (-1, 1)]; S.rod((-.19, v, .222), (.19, v, .226), .0135, 'bark', None, 8, (.85, .72, .6), m=.15); [S.rod((u * .152, v, .15), (u * .09, v, .218), .007, 'bark', None, 6, (.8, .7, .6), m=.15) for u in (-1, 1)]
        [S.box((-.17 + (n + .5) * .034, .05 * s, .238), (.0155, .075, .004), 'plank', tint=np.array(OLDW) * r.uniform(.6, 1.)) for n in range(10)]; k.box(S.at(0, .05 * s, .24), (.19, .08, .016), 'none', S.yaw, hit='deck'); K.icicles(k, S.at(-.16, -.02 * s, .215), S.at(.16, -.02 * s, .215), 20, (.012, .05)); lantern(k, *S.at(.0, .05 * s, .222), 2., tall=0)
    for i in (13, 20): q = TUNNEL[i]; k.bulb((q[0], q[1] + .1, q[2] + .17), .007); k.light((q[0], q[1] + .07, q[2] + .165), (q[0], q[1] - .1, q[2]), 3., (1, .68, .36), 2.9)
    # ---- Along the road: marker poles, a wall of stone under the hairpins, signs, the cross on the top, the weather mast
    for p, gap in ((ROAD, .5), (GLACIER[8:], .5), (TRACK[7:30], .5)):
        L = 0
        for a, b in zip(p, p[1:]):
            L += math.dist(a[:2], b[:2])
            if L < gap: continue
            L = 0; d = np.array(b[:2]) - np.array(a[:2]); o = np.array([-d[1], d[0]]) / np.hypot(*d)
            for s in ((-1, 1) if p is ROAD else (1,)): q = np.array(a[:2]) + o * s * .185; abs(G(*q) - a[2]) < .13 and all(k.off(*q, t) > .13 for t in (ROAD, YARD, SUMMIT, GLACIER)) and K.pole(k, *q, r.uniform(.15, .19))
    for i in np.arange(5, len(C.TRUNK['ring']) - 4, 7): a, b = C.TRUNK['ring'][i:i + 2]; d = np.array(b[:2]) - np.array(a[:2]); o = np.array([-d[1], d[0]]) / np.hypot(*d); q = np.array(a[:2]) - o * .235; k.at('level', *q) > 0 or any(k.off(*q, t[0]) < .16 for t in WAYS) or K.pole(k, *q, r.uniform(.15, .19))
    for q in ROAD[20:40]: # a low dry wall under the hairpin
        d = np.array(ROAD[ROAD.index(q) + 1][:2]) - np.array(q[:2]); o = np.array([d[1], -d[0]]) / np.hypot(*d) * .185; x, y = q[0] + o[0], q[1] + o[1]; [k.stone((x + r.normal(0, .004), y + r.normal(0, .004), q[2] - .005 + .021 * j), (np.hypot(*d) * .52, .015, .0115), math.atan2(d[1], d[0]), (.6, .62, .66), 'solid', .07) for j in range(2 if r.random() < .8 else 1)]
    K.sign(k, 1.52, 2.42, .2, 0, two=4); K.sign(k, -1.62, 2.02, -.6, 3); K.sign(k, -.62, 4.62, .1, 1, two=2); K.sign(k, 2.76, 5.22, .9, 6); K.sign(k, 2.94, 4.72, .5, 5); K.sign(k, -3.45, 4.42, -.2, 4); K.sign(k, .88, 1.22, .25, 7); K.sign(k, .52, 3.6, .6, 0)
    x, y = 3.12, 6.22; g = G(x, y); k.rod((x, y, g - .05), (x, y, g + .30), .0095, 'stick', .008, 7, (.9, .8, .68), m=.12, hit='solid'); k.rod((x - .085, y - .03, g + .225), (x + .085, y + .03, g + .225), .008, 'stick', None, 7, (.9, .8, .68), m=.12); [k.rock(MID[r.integers(7)], x + r.normal(0, .045), y + r.normal(0, .045), r.uniform(.05, .09), r.uniform(.02, .05), tone=low) for _ in range(9)]; K.cap(k, x, y, g + .3, .011, .013); [k.rod((x, y, g + .29), (x + a, y + b, G(x + a, y + b)), .0011, 'steel', None, 3) for a, b in ((.17, .1), (-.02, .2))]
    x, y = -2.84, 6.9; g = G(x, y); [k.rod((x + .06 * math.cos(t), y + .06 * math.sin(t), G(x + .06 * math.cos(t), y + .06 * math.sin(t)) - .03), (x, y, g + .2), .004, 'steel', None, 5) for t in (0, 2.1, 4.2)]; k.rod((x, y, g + .1), (x, y, g + .36), .0042, 'steel', None, 6); k.rod((x - .05, y, g + .32), (x + .05, y, g + .32), .0025, 'steel', None, 5); [k.rod((x + .05 + .013 * math.cos(t), y + .013 * math.sin(t), g + .33), (x + .05 + .013 * math.cos(t) + .004, y + .013 * math.sin(t), g + .33), .005, 'black', .003, 6) for t in (0, 2.1, 4.2)]; k.rod((x + .05, y, g + .32), (x + .05, y, g + .335), .0015, 'black', None, 4); k.box((x - .05, y, g + .334), (.018, .001, .008), 'red', .4); k.box((x, y - .012, g + .2), (.018, .012, .024), 'white', 0); k.box((x, y - .03, g + .26), (.03, .002, .02), 'blue', 0, -.7, tint=(.6, .6, .8))
    # ---- A few dead stems and grasses that the snow has not buried
    [tufts(k, n, b, (.02, .06), None, (None,), 7) for n, b in ((90, (-4.6, 4.6, .3, 5.2)), (30, (1.5, 4.6, 5.2, 7.3)), (30, (-4.6, -1.7, 5.2, 7.3)))]
    for kind, n in (('dry_a', 26), ('dry_b', 26)): k.strew(kind, n, (-4.6, 4.6, .3, 5.2), (.05, .13), hue=(1.1, .9, .7), steep=.7, clear=[(p, .2) for p, _, _ in WAYS] + [(TRACK, 1.)])
    # ---- And snow on all of it
    K.snowfall(k, free=[(p, .13) for p in (HIGH[30:], SUMMIT[8:], GULLY[8:], RIB, KNOLL[8:32])] + [([(-.62, 3.53, 0), (.14, 3.39, 0)], .1), ([SPAN[0], SPAN[1]], .11)])
