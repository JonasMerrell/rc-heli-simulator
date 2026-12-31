"""The grey mountain in the back right corner. A shelf road climbs its front in two storeys to the hanging
bridge (1.35 m), goes on round the back and through the Needle's Eye to the lookout on the summit (2 m). Two steel
ladders cut the bends off. In its heart lies the crystal cavern, reached from the mine in the quarry, from the
hidden glen under the bridge, and from the hairpin."""
import math
import frame as C
from frame import *
NAME, BOUNDS = 'mountain', (3, 9, 8, 14)

# ---- Ways ---------------------------------------------------------------------------------------------
ROAD = curve([(4.45, 8.6, .08), (5.0, 8.86, .13), (5.75, 9.1, .20), (6.6, 9.24, .41), (7.5, 9.3, .55), (8.2, 9.42, .64), (8.56, 9.82, .70), (8.32, 10.26, .77), (7.5, 10.34, .87), (6.7, 10.22, .97), (6.1, 10.36, 1.05), (5.72, 10.95, 1.14), (5.45, 11.7, 1.24), (5.2, 12.3, 1.33), (5.12, 12.62, 1.35)])
HIGH = curve([(5.12, 12.62, 1.35), (5.16, 13.15, 1.40), (5.6, 13.5, 1.47), (6.6, 13.5, 1.61), (7.5, 13.48, 1.74), (8.2, 13.36, 1.85), (8.5, 12.9, 1.93), (8.22, 12.46, 1.99), (7.7, 12.3, 2.0), (7.2, 12.24, 2.0)])
GLEN = curve([(3.55, 9.05, .07), (3.72, 9.7, .08), (3.72, 10.5, .10), (3.9, 11.3, .12), (4.1, 11.95, .13), (4.55, 12.3, .14)])
GLENEND = curve([(4.1, 11.95, .13), (3.95, 12.6, .16), (4.0, 13.2, .20), (4.25, 13.5, .22)])
WEST = curve([(4.45, 12.25, .14), (4.9, 12.25, .13), (5.6, 12.0, .11), (6.2, 11.6, .10)])
MINE = [(6.6, 8.5, .10), (6.6, 9.4, .10), (6.62, 10.4, .10), (6.7, 11.2, .10)]
EAST = curve([(7.0, 11.35, .10), (7.45, 11.2, .16), (7.95, 11.1, .33), (8.35, 10.85, .52), (8.52, 10.45, .67), (8.4, 10.12, .74)])
EYE = [(6.25, 13.5, 1.56), (6.6, 13.5, 1.61), (7.0, 13.49, 1.67)]
RIM = [(8.6, 7.9, .72), (8.62, 8.5, .70), (8.6, 9.0, .68), (8.45, 9.55, .66)]
LADDER = [(5.9, 8.5, .11), (6.12, 10.12, 1.02)]
STAIR = [(7.2, 10.5, .895), (7.2, 12.0, 1.985)]
HEAD, TOP = (5.05, 12.62, 1.35), (7.2, 12.24, 2.0)
SPAN = [(4.86, 12.61, 1.35), (3.0, 12.6, 1.35), (2.82, 12.6, 1.352)]
FACE, FACE_Z, TILT, HEAD = (4.86, 10.14, .72, .694), .47, .87, .50  # middle, and the way from chin to crown; height, how steep it leans, half its length

def crag_tint(w, seed=0):
    """Grey rock in beds: cold and warm bands that dip, streaks that run down, pale dust on flat places."""
    q = w.h + .18 * w.X - .10 * w.Y + .1 * w.n1; band = noise(q * 7, w.X * .6, 201 + seed) * .6 + noise(q * 19, w.X * 1.1, 202 + seed) * .4; streak = noise(w.X * 7 + w.n1, w.Y * 7, 203 + seed)
    t = np.array([.275, .29, .325]) * (1 + .26 * band + .16 * streak + .12 * w.n2)[..., None]; return mix(t, np.array([.37, .31, .25]), (.45 * smooth(.1, .7, fbm(w.X * 1.7, w.Y * 1.7, 204 + seed)))[..., None])
def shade_covers(w, first):
    """The covers of tunnels get the pale edges and dark folds that frame.lay gives the open ground."""
    for c in w.whole.covers[first:]:
        # Three more cells of skin all round, just under the ground beside it, so that no gap shows along the edge.
        on = c['on']; wide = blur(on.astype(float), 3) > .01; low = blur(np.where(on, c['bot'], 0), 4) / np.maximum(blur(on.astype(float), 4), 1e-6); more = wide & ~on & (c['top'] - w.h < .03) & (c['top'] > low + .04);  # not across a mouth
        c['top'] = np.where(more, c['top'] - .003, c['top']); c['bot'] = np.where(more, c['top'] - .05, c['bot']); c['on'] = on | more
        h = c['top']; r = np.clip((h - blur(h, 4)) / .02, -1, 1) * .55 + np.clip((h - blur(h, 14)) / .06, -1, 1) * .45; c['tint'] = np.clip(c['tint'] * (1 + .7 * r)[..., None], .02, 1)
def relief(u, v):
    """The Sleeper's face, u from chin (-1) to crown (1), v to the sides, in half heads. Returns its height, and how dark its folds are."""
    a = np.abs(v); g = lambda a0, b0, s, t: np.exp(-((u - a0) / s) ** 2 - ((a - b0) / t) ** 2); bar = lambda c, s, lo, hi: np.exp(-((u - c) / s) ** 2) * smooth(hi, lo, a)
    wide = .70 - .20 * smooth(-.2, -1., u) - .08 * smooth(.45, 1., u); r = np.sqrt(u ** 2 + (v / wide) ** 2); dome = np.sqrt(np.clip(1.06 - r ** 2.8, 0, 1)) * .36
    bridge = smooth(.34, .22, u) * smooth(-.24, -.17, u) * np.clip(1 - (a / (.075 + .055 * smooth(.2, -.15, u))) ** 2, 0, 1) ** .8 * (.09 + .15 * smooth(.28, -.14, u)); wings = .075 * np.clip(1 - ((u + .16) / .06) ** 2 - ((a - .115) / .06) ** 2, 0, 1) ** .5
    arch = .30 - .5 * (a - .25) ** 2; brow = .085 * np.exp(-((u - arch) / .06) ** 2) * smooth(.03, .10, a) * smooth(.56, .40, a); socket = -.13 * g(.16, .26, .095, .15); lid = .10 * np.clip(1 - ((u - .145) / .085) ** 2 - ((a - .27) / .135) ** 2, 0, 1) ** .6; q = .10 + .35 * (a - .27) ** 2; slit = -.05 * np.exp(-((u - q) / .014) ** 2) * smooth(.155, .12, np.abs(a - .27))
    cheek = .06 * g(-.10, .38, .15, .13); fold = -.03 * np.exp(-((a - .17 - .35 * (-.2 - u)) / .022) ** 2) * smooth(-.16, -.24, u) * smooth(-.56, -.44, u); up = .065 * bar(-.395 - .12 * (a - .06) ** 2 * 8, .034, .13, .25); low = .08 * bar(-.525 + .6 * v * v, .045, .08, .21); mouth = -.06 * np.exp(-((u + .455 - .5 * v * v) / .015) ** 2) * smooth(.26, .20, a); chin = .10 * g(-.78, 0, .11, .17) - .04 * g(-.64, 0, .045, .18)
    ang = np.arctan2(v, u); lock = .5 + .5 * np.sin(ang * 15 + 9 * r + 1.8 * np.sin(ang * 4)); hair = .15 * np.exp(-((r - 1.12) / .17) ** 2) * (.45 + .55 * lock) * smooth(-.85, -.35, u); crack = -.035 * np.exp(-((v - .23 - .3 * (u - .5) + .05 * noise(u * 9, u * 0, 71)) / .014) ** 2) * smooth(.30, .40, u); beard = .05 * np.exp(-((r - 1.02) / .14) ** 2) * (.5 + .5 * np.sin(ang * 34)) * smooth(-.55, -.75, u)
    h = dome + bridge + wings + brow + socket + lid + slit + cheek + fold + up + low + mouth + chin + hair + crack + beard; return h, np.clip(-(2.4 * socket + 11 * slit + 10 * mouth + 9 * fold + 9 * crack) + .35 * np.exp(-((r - 1.12) / .17) ** 2) * (1 - lock) * smooth(-.85, -.35, u), 0, .85), r
def sleeper(k):
    """Its skin, thicker than a field of heights can show: 1 cm corners, moved outwards from the slope."""
    n = 128; u, v = np.meshgrid(np.linspace(-1.32, 1.42, n), np.linspace(-1.12, 1.12, 104), indexing='ij'); h, dark, r = relief(u, v); cx, cy, ux, uy = FACE; up, side, out = np.array([ux * math.cos(TILT), uy * math.cos(TILT), math.sin(TILT)]), np.array([uy, -ux, 0]), np.array([-ux * math.sin(TILT), -uy * math.sin(TILT), math.cos(TILT)]); rough = fbm(u * 5, v * 5, 61)
    h = h - .10 * smooth(1.18, 1.42, r) + .012 * rough + .02 * smooth(1.05, 1.3, r) * ridged(np.arctan2(v, u) * 5, 62, r); V = np.array([cx, cy, FACE_Z]) + (u[..., None] * up + v[..., None] * side + h[..., None] * out) * HEAD; keep = r < 1.42; idx = np.full(u.shape, -1); idx[keep] = np.arange(keep.sum()); A, B, D, E = idx[:-1, :-1], idx[1:, :-1], idx[1:, 1:], idx[:-1, 1:]; q = (A >= 0) & (B >= 0) & (D >= 0) & (E >= 0); T = np.concatenate([np.stack([A[q], E[q], D[q]], -1), np.stack([A[q], D[q], B[q]], -1)]); V = V[keep]
    if np.cross(V[T[0, 1]] - V[T[0, 0]], V[T[0, 2]] - V[T[0, 0]]) @ out < 0: T = T[:, ::-1]
    c = np.array([.40, .39, .38]) * (1 + .3 * rough + .25 * noise(u * 2.2, v * 2.2, 63))[..., None] * (1 - dark)[..., None]; M = np.zeros((len(V), 4)); M[:, 3] = (.7 * smooth(.15, .6, fbm(u * 3, v * 3, 64) + .5 * smooth(.6, 1., u)) * smooth(.35, .8, r))[keep]; k.roofs.append((V, T, np.clip(c[keep], .02, 1), M)); k.solid.add(V, T, V[:, :2], (1, 1, 1))

def land(w):
    X, Y, n1, n2 = w.X, w.Y, w.n1, w.n2; first = len(w.whole.covers)
    # Heights are drawn between the roads, the foot and the peaks: close to each of them the ground is level with it, in between it is cliff.
    jx, jy = X + .05 * n2 + .07 * n1, Y + .05 * fbm(X * 6, Y * 6, 19) + .07 * fbm(X * 1.4, Y * 1.4, 18)
    lines = [(ROAD, 1.), (HIGH, 1.), (GLEN, 1.6), (GLENEND, 1.5), ([p for p in TRUNK['ring'] if p[1] > 7 and p[0] > 1.5], 2.), ([(5.3, 8.4, .10), (7.0, 8.45, .10)], 1.4), ([(5.5, 7.6, .09), (6.9, 7.6, .10)], 1.2), ([(7.9, 8.5, .62), (8.9, 8.5, .72)], 1.2), ([(8.2, 7.6, .66), (8.9, 7.6, .74)], 1.), ([(2.5, 11.6, 1.2), (2.95, 11.9, 1.34), (3.02, 12.6, 1.35), (2.95, 13.4, 1.4), (2.6, 14.4, 1.5)], .7), ([(2.5, 10.3, .25), (3.0, 10.6, .4)], .5)]
    peaks = [(6.35, 12.62, 2.42, .6), (7.55, 12.86, 2.30, .55), (8.86, 12.1, 2.25, .5), (6.15, 11.45, 1.62, .7), (8.0, 11.55, 1.85, .6), (8.95, 13.75, 2.2, .5), (6.6, 13.95, 2.15, .4), (7.8, 13.95, 2.2, .4), (5.95, 12.2, 1.95, .6), (8.9, 10.7, 1.35, .5), (8.97, 9.5, 1.05, .4), (4.7, 11.4, .95, .5), (4.55, 13.95, 1.2, .5), (5.2, 13.95, 1.75, .3), (7.75, 11.25, 1.5, .5), (6.72, 11.2, 1.5, .5), (6.6, 11.95, 1.95, .5), (7.0, 9.75, .85, .3), (3.35, 13.9, 1.2, .4), (7.75, 9.8, 1.0, .35), (5.45, 9.75, .5, .4), (4.3, 9.4, .12, .8), (6.55, 9.72, .82, .3)]
    top, sum_ = np.zeros_like(X), np.zeros_like(X); near = np.full(X.shape, 9.)
    for pts, k in lines: d, v = along(pts, jx, jy); q = k / (d * d + .004) ** 1.6; top += v * q; sum_ += q; near = np.minimum(near, d) if pts not in (lines[9][0], lines[10][0], lines[7][0], lines[8][0]) else near
    for x, y, z, k in peaks: q = k / ((jx - x) ** 2 + (jy - y) ** 2 + .01) ** 1.6; top += z * q; sum_ += q
    B = top / sum_; gy, gx = np.gradient(blur(B, 5), CELL); slope = np.clip(np.hypot(gx, gy), 0, 2.6); wild = smooth(.17, .42, near)
    # Folds that run down the slope, seen as going round the middle of the mountain; they bend, break off and change size.
    ang = np.arctan2(Y - 12.27, X - 7.3) * 2.3; bend = .16 * fbm(X * 2.1, Y * 2.1, 25) + .5 * noise(B * 1.7, ang * .7, 24); q = ang + bend
    fold = .55 * ridged(q * 3.1, 21, B * .9) + .30 * ridged(q * 7.3, 22, B * 2.4) + .13 * ridged(q * 17, 23, B * 5) + .35 * fbm(X * 3, Y * 3, 26); beds = np.abs(((B + .16 * X - .1 * Y + .05 * n1) / .17) % 1 - .5) * 2
    h = B + wild * (.06 + .17 * slope) * (fold - .38) + wild * slope * .035 * (beds - .5); h += wild * .025 * fbm(X * 12, Y * 12, 27) * (1 + slope)
    # Needles stand along the crest and on spurs.
    for x, y, z, r in ((6.12, 12.86, 2.28, .13), (6.62, 12.8, 2.36, .11), (7.25, 12.8, 2.2, .10), (7.9, 12.82, 2.28, .10), (8.75, 12.35, 2.24, .13), (8.88, 11.4, 1.9, .14), (5.98, 11.85, 1.86, .11), (7.86, 11.75, 1.98, .10), (6.55, 11.62, 1.82, .10), (4.72, 11.75, 1.12, .10), (5.55, 13.92, 1.95, .12), (7.05, 9.72, .98, .08), (8.9, 9.1, 1.0, .12), (4.62, 13.0, 1.28, .10), (6.32, 9.76, .92, .06), *[(6.72 + 1.0 * math.cos(a) * (1 + .12 * math.sin(a * 5)), 12.72 + .52 * math.sin(a) - .1, 2.02 + .26 * abs(math.sin(a * 3.7)), .075 + .03 * math.sin(a * 9) ** 2) for a in np.arange(.2, 6.2, .52) if not (math.sin(a) < 0 and math.cos(a) > -.2)], *[(8.92 - .05 * (i % 2), 11.2 + .27 * i, 1.75 + .5 * math.sin(i * 1.3) ** 2, .10) for i in range(8)], *[(5.3 + .33 * i, 13.93 - .05 * (i % 2), 1.85 + .42 * math.sin(i * 2.1) ** 2, .10) for i in range(11)]):
        d = np.hypot(X - x + .05 * n2 + .03 * n1, Y - y + .05 * noise(X * 9, Y * 9, 31)); h = np.maximum(h, z - (d / r) ** 1.25 * .34 - .05 * ridged(np.arctan2(Y - y, X - x) * 2.2, 33, d * 7) * smooth(.02, .1, d))
    h = np.maximum(h, .035 + .02 * n1); w.h = h
    # The Sleeper.
    cx, cy, ux, uy = FACE; s, side = (X - cx) * ux + (Y - cy) * uy, (X - cx) * uy - (Y - cy) * ux; fr = np.hypot(s / (HEAD * .70), side / (HEAD * .78)); w.h = mix(w.h, np.clip(FACE_Z + math.tan(TILT) * s - .02, .06, .98), smooth(1.5, 1.12, fr))
    # Roads, landings, the chute of the upper ladder.
    for p, r in ((GLENEND, .14), (GLEN, .15), (ROAD, .145), (HIGH, .14), (RIM, .15)): w.carve(p, r, .09, .008)
    w.plate(8.5, 9.84, .16, .15, .70); w.plate(5.12, 12.62, .2, .2, 1.35); w.plate(7.22, 12.27, .4, .2, 2.0); w.plate(8.46, 12.85, .1, .12, 1.93); w.plate(8.72, 10.72, .2, .17, .98, .12); w.plate(4.15, 13.45, .22, .2, .22); w.plate(7.0, 10.05, .13, .07, .94)
    d, v = w.near(STAIR); w.h = mix(np.minimum(w.h, v - .022 + .01 * n2), w.h, smooth(.1, .17, d)); d, v = w.near([(5.88, 8.35, .1), *LADDER]); w.h = np.where(Y < 10.0, mix(np.minimum(w.h, v - .03), w.h, smooth(.1, .16, d)), w.h)
    d, v = w.near([(5.75, 8.35, .10), (7.0, 8.35, .10)]); w.h = mix(.10 + .006 * n2, w.h, smooth(.18, .3, d))
    # Under the bridge: a slit that the water has cut, with a small pool.
    w.pool(4.42, 11.62, .17, .15, .115, .06, .1, .5); w.fall((4.60, 11.72), (4.52, 11.56), .78, .115, .35)
    # A ridge over the high road, for the Needle's Eye.
    d = np.abs(X - 6.62 + .12 * noise(Y * 3, X * 0, 41) + .03 * n2); w.h = np.where((d < .5) & (Y > 13.0), np.maximum(w.h, 2.02 - 2.6 * np.maximum(d - .13, 0) + .07 * n2 + .1 * noise(Y * 2.6, X * 0, 42)), w.h)
    out = w.h.copy(); hot = w.near(ROAD)[0], w.near(HIGH)[0], w.near(GLEN)[0]
    # What covers the rock.
    gy, gx = np.gradient(blur(out, 2), CELL); st = np.hypot(gx, gy); flat = smooth(.8, .3, st); way = np.minimum(np.minimum(*hot[:2]), hot[2]); t = crag_tint(w)
    t = mix(t, np.array([.44, .43, .41]), (smooth(1.35, 1.0, fr) * .45)[..., None]); t *= (1 - .2 * smooth(.9, .1, out) * smooth(.8, 1.6, st))[..., None]
    frost = smooth(1.45, 2.05, out + .22 * n1 + .1 * n2) * (.35 + .65 * smooth(1.6, .5, st)); w.tint = mix(t, np.array([.80, .86, .95]), (.8 * frost)[..., None])
    w.grav = np.clip(.75 * smooth(.2, .05, way) * (.65 + .5 * n1) + .7 * flat * smooth(.35, -.2, n1 + .6 * n2) * smooth(1.6, 1.2, out), 0, .9); w.sand = np.clip(.42 * flat * smooth(-.1, .5, n1 - .4 * n2) * smooth(1.7, 1.2, out), 0, .5)
    w.moss = np.clip(smooth(.75, .2, out) * smooth(4.7, 3.9, X) * smooth(9.4, 10.6, Y) * smooth(1.6, .5, st) * smooth(-.35, .35, n1 + .5 * n2) + .7 * smooth(.25, .7, n2 + .5 * n1) * smooth(1.3, .5, st) * smooth(1.45, .8, out) * smooth(.16, .28, way), 0, .9); w.moss *= smooth(1.5, 1.2, fr) * .4 + .6
    w.damp = np.maximum(w.damp, .8 * smooth(.35, .1, np.hypot(X - 4.55, Y - 11.65)) + .5 * smooth(.3, .7, noise(X * 3.1, Y * 3.1, 44)) * smooth(1.2, 2.2, st) * smooth(1.4, .8, out)); w.mud = .5 * smooth(.2, .05, hot[2]) * smooth(-.2, .4, n1)
    lane = np.minimum(hot[0], hot[1]); rut = np.exp(-((lane - .056) / .02) ** 2) * smooth(-.7, .1, n1 + .6 * n2); w.h = w.h - .006 * rut; w.tint *= (1 - .42 * rut)[..., None]; w.sand *= 1 - .7 * rut; w.grav = np.clip(np.where(lane < .2, .9 * (smooth(.036, .02, lane) + smooth(.085, .11, lane)) * smooth(-.5, .2, n2 + .5 * n1) * smooth(1.9, 1.5, out), w.grav), 0, .9)
    # The inside: the cavern, and the three ways into it. Then the Needle's Eye.
    w.tunnel([(6.35, 11.42, .10), (7.0, 11.52, .10)], .47, .86, .24, .55)
    w.tunnel(MINE, .15, .215, .05); w.tunnel(WEST, .15, .22, .06); w.tunnel(EAST, .15, .21, .05); w.tunnel(EYE, .15, .21, .05)
    c = np.hypot((X - 6.68) / .95, (Y - 11.47) / .68); hole = smooth(1.05, .9, c) * (out - w.h > .3); w.h += hole * smooth(.28, .5, np.minimum(np.minimum(w.near(MINE)[0], w.near(WEST)[0]), w.near(EAST)[0])) * (.03 + .05 * n1 + .03 * n2)
    w.pool(6.98, 11.86, .30, .16, .115, .13, .08, .5); w.pool(6.72, 11.5, .24, .2, .102, .038, .1, .5)
    deep = out - w.h > .05; w.moss = np.where(deep, 0, w.moss); w.grav = np.where(deep, .35 + .3 * n1, w.grav); w.sand = np.where(deep, .15, w.sand); w.tint = np.where(deep[..., None], np.array([.22, .235, .275]) * (1 + .25 * n2 + .2 * n1)[..., None], w.tint); shade_covers(w, first)

TRAILS = {
    'road': dict(p=ROAD, w=.14), 'summit': dict(p=HIGH, w=.14), 'bridge': dict(p=[(5.12, 12.62, 1.35), (4.8, 12.61, 1.35), (3.0, 12.6, 1.35)], w=.09),
    'ladder': dict(p=[(5.86, 8.2, .09), (5.9, 8.5, .11), (6.12, 10.12, 1.02), (6.13, 10.3, 1.04)], w=.09), 'stairway': dict(p=[(7.2, 10.33, .90), (7.2, 10.5, .90), (7.2, 12.0, 1.985), (7.2, 12.22, 2.0)], w=.09),
    'mine': dict(p=[(6.6, 8.0, .10), *MINE, (6.72, 11.4, .08), *EAST], w=.13), 'glen': dict(p=[*GLEN[:-3], *WEST, (6.5, 11.42, .08), (6.62, 11.2, .10)], w=.13), 'hidden': dict(p=GLENEND, w=.13),
}

SHOTS = {
    'hall': ((4.2, 5.6, 1.5), (6.4, 11.2, .95), 62), 'west': ((2.2, 8.6, .9), (5.6, 11.4, .85), 62), 'sleeper': ((3.75, 8.95, .42), (4.95, 10.25, .52), 50), 'road': ((5.05, 8.62, .30), (6.9, 9.6, .52), 60), 'hairpin': ((7.7, 9.05, 1.0), (8.6, 10.3, .8), 62), 'shelf': ((7.95, 10.28, 1.02), (6.2, 10.4, 1.02), 62),
    'bridge': ((5.35, 12.2, 1.55), (3.3, 12.62, 1.28), 58), 'glen': ((3.66, 9.9, .24), (4.2, 12.3, .62), 66), 'glenup': ((3.62, 13.3, .42), (4.45, 11.6, .62), 66), 'cavern': ((6.2, 11.12, .30), (7.15, 11.8, .34), 78), 'cavern2': ((7.35, 11.32, .32), (6.1, 11.65, .3), 78), 'mine': ((6.62, 8.15, .24), (6.6, 9.4, .26), 58), 'back': ((5.3, 12.95, 1.56), (5.9, 13.6, 1.5), 66), 'cliff': ((6.2, 10.25, 1.2), (5.5, 11.4, 1.2), 62),
    'eye': ((5.75, 13.42, 1.70), (7.0, 13.5, 1.74), 62), 'lookout': ((8.1, 12.42, 2.26), (6.7, 11.9, 1.96), 64), 'down': ((7.45, 12.4, 2.3), (6.3, 6.5, .1), 72), 'ladders': ((7.0, 8.3, 1.1), (6.9, 11.3, 1.3), 62),
}

# ---- Building -----------------------------------------------------------------------------------------------
class Part:
    """A small frame of its own for things made of many pieces: at x, y, z, turned and tipped, scaled by s."""
    def __init__(p, k, x, y, z=None, yaw=0., pitch=0., roll=0., s=1.):
        from mathutils import Matrix
        p.k, p.s, p.o = k, s, np.array([x, y, k.ground(x, y) if z is None else z], float); p.M = Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(pitch, 3, 'X') @ Matrix.Rotation(roll, 3, 'Y'); p.R = np.array(p.M)
    def at(p, *c): return tuple(p.o + p.R @ (np.array(c, float) * p.s))
    def box(p, c, half, mat, yaw=0., pitch=0., roll=0., **o):
        from mathutils import Matrix
        e = (p.M @ Matrix.Rotation(yaw, 3, 'Z') @ Matrix.Rotation(pitch, 3, 'X') @ Matrix.Rotation(roll, 3, 'Y')).to_euler('YXZ'); p.k.box(p.at(*c), tuple(np.array(half) * p.s), mat, e.z, e.x, e.y, **o)
    def rod(p, a, b, r, mat, r2=None, n=7, **o): p.k.rod(p.at(*a), p.at(*b), r * p.s, mat, None if r2 is None else r2 * p.s, n, **o)
    def pipe(p, pts, r, mat, n=6, **o): p.k.pipe([p.at(*q) for q in pts], r * p.s, mat, n, **o)
    def sheet(p, q, nu, nv, mat, **o): p.k.sheet([p.at(*c) for c in q], nu, nv, mat, **o)
    def wheel(p, c, r, wide, mat='black', hub='steel', axis=1, n=12): d = np.zeros(3); d[axis] = wide / 2; c = np.array(c, float); p.rod(c - d, c + d, r, mat, None, n); p.rod(c - d * 1.12, c + d * 1.12, r * .5, hub, None, 8)
WOOD = (.8, .68, .55)
def surface(k, x, y):
    """Height of the ground, or of the hill over a tunnel there."""
    z = k.ground(x, y); i, j = round((x - C.X0) / CELL), round((y - C.Y0) / CELL)
    for c in k.w.covers:
        a, b = i - c['i0'], j - c['j0']
        if 0 <= a < c['on'].shape[1] and 0 <= b < c['on'].shape[0] and c['on'][b, a]: z = max(z, float(c['top'][b, a]))
    return z
def inside(k): return np.any([np.pad(c['on'], ((c['j0'], C.D - c['j0'] - c['on'].shape[0]), (c['i0'], C.W - c['i0'] - c['on'].shape[1]))) for c in k.w.covers], 0)
GREYED = (.66, .86, 1.08)  # makes the orange boulders grey
def lantern(k, x, y, z, watts=2.5, down=.4, color=(1, .74, .42), at=None, mat='bulb'):
    """A little storm lantern: cap, cage, glass, and the light it throws."""
    k.rod((x, y, z + .017), (x, y, z + .026), .012, 'rust', .003, 7); k.bulb((x, y, z + .006), .007, mat); k.rod((x, y, z - .006), (x, y, z - .002), .010, 'rust', None, 7); [k.rod((x + a, y + b, z - .004), (x + a, y + b, z + .018), .0011, 'rust', None, 4) for a, b in ((.009, 0), (-.009, 0), (0, .009), (0, -.009))]
    if watts: k.light((x, y, z - .012), at or (x, y, z - down), watts, color, 2.6)
def sign(k, c, wide, high, n, yaw=0., roll=0., paint='paint:mountain_signs', rows=8, cols=1, back='plank'):
    """A board with picture n of a sheet of signs; it faces -y, turned by yaw."""
    p = Part(k, *c, yaw, 0, roll); p.box((0, .004, 0), (wide / 2 + .004, .003, high / 2 + .004), back, tint=(.6, .5, .4)); a, b = n // rows / cols, n % rows; q = [p.at(u * wide / 2, -.0004, v * high / 2) for u, v in ((-1, -1), (1, -1), (1, 1), (-1, 1))]; k.put(paint, q, [[0, 1, 2], [0, 2, 3]], [(a, 1 - (b + 1) / rows), (a + 1 / cols, 1 - (b + 1) / rows), (a + 1 / cols, 1 - b / rows), (a, 1 - b / rows)])
def signpost(k, x, y, n, yaw=0., h=.13, wide=.15, high=.032, **o): z = k.ground(x, y); k.rod((x, y, z - .02), (x + .003, y, z + h + .02), .005, 'stick', None, 6, WOOD); s, c = math.sin(yaw), math.cos(yaw); sign(k, (x + s * .008, y - c * .008, z + h), wide, high, n, yaw, k.rnd.uniform(-.04, .04), **o)
def post_lamp(k, x, y, h=.17, z=None, yaw=0., watts=2.5): z = k.ground(x, y) if z is None else z; c, s = math.cos(yaw), math.sin(yaw); k.rod((x, y, z - .03), (x + .004, y, z + h), .0055, 'stick', .004, 6, WOOD); k.rod((x, y, z + h - .012), (x + c * .045, y + s * .045, z + h - .004), .0028, 'stick', None, 5, WOOD); k.rod((x + c * .04, y + s * .04, z + h - .006), (x + c * .04, y + s * .04, z + h - .02), .0008, 'black', None, 4); lantern(k, x + c * .04, y + s * .04, z + h - .046, watts)
def crystal(k, x, y, z, size, tint, lean=.5, n=7, glow=0, mat='white', up=1):
    """A cluster of six-sided crystals round one foot (up=-1 hangs it)."""
    from kit import frame as axes
    for i in range(n):
        r = k.rnd; f = 1 if i == 0 else r.uniform(.35, .8); L, w = size * f, size * f * r.uniform(.13, .19); d = np.array([r.normal(0, lean), r.normal(0, lean), 1. * up]) if i else np.array([r.normal(0, .15), r.normal(0, .15), 1. * up]); a, b, c = axes(d); o = np.array([x, y, z]) + (a * r.normal(0, 1) + b * r.normal(0, 1)) * size * .13 * (i > 0) - c * size * .06; V = []; e = r.uniform(0, 1)
        for h, q in ((0, .85), (.72, 1.)): V += [o + c * L * h + (a * math.cos(t) + b * math.sin(t)) * w * q for t in np.arange(6) * PI / 3 + e]
        V.append(o + c * L + (a * .2 + b * .1) * w); T = [t for j in range(6) for m in ((j + 1) % 6,) for t in ([j, m, 6 + m], [j, 6 + m, 6 + j], [6 + j, 6 + m, 12])]; V2, T2, C2 = [], [], []
        for t in T: T2.append([len(V2), len(V2) + 1, len(V2) + 2]); V2 += [V[q] for q in t]; g = r.uniform(.6, 1.25); C2 += [np.array(tint) * g * (.55 if q < 6 else 1.15) for q in t]
        k.put('fairy_b' if i and i <= glow else mat, V2, T2, [(0, 0)] * len(V2), np.array(C2))
def drip(k, x, y, z, L, r, tint=(.75, .8, .9), up=False):
    """A stalactite (or a stalagmite) of a few leaning pieces."""
    p, s = np.array([x, y, z]), 1 if up else -1; m = 4
    for i in range(m): a, b = i / m, (i + 1) / m; q = np.array([x + k.rnd.normal(0, r * .15), y + k.rnd.normal(0, r * .15), z + s * L * b]); k.rod(p, q, r * (1 - a) ** .8 + .0015, 'rockrod', r * (1 - b) ** .8 * k.rnd.uniform(.9, 1.2) + .001, 8, np.array(tint) * k.rnd.uniform(.8, 1.1), .3, 'solid' if up and L > .05 else None); p = q
def pine(k, x, y, h, z=None, hue=(.55, .8, .55)):
    """A small mountain conifer: a bare trunk with whorls of needles that get smaller upwards."""
    z = surface(k, x, y) if z is None else z; lx, ly = k.rnd.normal(0, .04, 2) * h; k.rod((x, y, z - .02), (x + lx, y + ly, z + h * .93), .035 * h + .002, 'bark', .002, 6, (.6, .5, .45), .15, 'solid', .004)
    for i in range(5):
        f = .22 + .17 * i; r = h * .23 * (1.08 - f)
        for j in range(4 - i // 2): t = j * 6.28 / (4 - i // 2) + i * 1.1 + k.rnd.uniform(-.3, .3); k.plant('crown', x + lx * f + math.cos(t) * r * .75, y + ly * f + math.sin(t) * r * .75, r * 1.25, z + h * f - r * .35, .25, np.array(hue) * k.rnd.uniform(.8, 1.2))
    k.plant('crown', x + lx, y + ly, h * .11, z + h * .87, .1, hue)
def rails(k, line, z=.004, gauge=.036, tie=.034, hit=None):
    """A narrow track: worn sleepers and two rusty rails, shallow enough to drive over."""
    P = np.array([p[:3] for p in line], float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; at = lambda s: np.array([np.interp(s, L, P[:, c]) for c in range(3)]); n = max(2, int(L[-1] / .05)); A = [at(L[-1] * i / n) for i in range(n + 1)]
    side = lambda s: (lambda d: np.array([-d[1], d[0], 0]) / max(math.hypot(d[0], d[1]), 1e-6))(at(min(s + .02, L[-1])) - at(max(s - .02, 0)))
    for s in np.arange(tie / 2, L[-1], tie): p, o = at(s), side(s); k.box(p + [0, 0, z - .001], (.007, gauge + .02 + k.rnd.uniform(-.004, .006), .003), 'plank', math.atan2(o[1], o[0]) - PI / 2 + k.rnd.uniform(-.05, .05), 0, 0, np.array(WOOD) * k.rnd.uniform(.45, .8), .2)
    for g in (-1, 1): k.pipe([p + side(L[-1] * i / n) * g * gauge + [0, 0, z + .0045] for i, p in enumerate(A)], .0024, 'rust', 5, (1.4, 1.3, 1.25))
def cart(k, x, y, z, yaw, load='rock', s=1., tip=0.):
    """A mine cart with riveted ribs, spoked wheels and a load."""
    p = Part(k, x, y, z, yaw, 0, tip, s); a, b, h = .062, .038, .058; V = [(-a * .8, -b * .7, .026), (a * .8, -b * .7, .026), (a * .8, b * .7, .026), (-a * .8, b * .7, .026), (-a, -b, h + .026), (a, -b, h + .026), (a, b, h + .026), (-a, b, h + .026)]
    for q in ((0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)): p.sheet([V[i] for i in q], 2, 2, 'iron', tint=(.55, .33, .22), m=.3); p.sheet([V[i] for i in q[::-1]][1:] + [V[q[3]]], 1, 1, 'black')
    for u in (-1, 1): [p.box((u * .055, 0, h + .03), (.003, b + .005, .004), 'rust'), p.box((0, u * (b + .001), h + .027), (a + .004, .003, .004), 'rust')]; [p.rod((d * a * .85, u * b * .72, .027), (d * a, u * (b + .003), h + .026), .003, 'rust', None, 4) for d in (-.55, 0, .55)]
    p.box((0, 0, .02), (.056, .02, .005), 'plank', tint=(.5, .4, .32)); [p.wheel((u * .034, v * .036, .0135), .0135, .008, 'rust', 'black') for u in (-1, 1) for v in (-1, 1)]; [p.rod((u * .062, 0, .024), (u * .076, 0, .022), .003, 'rust', None, 5) for u in (-1, 1)]
    for i in range(14): c = p.at(k.rnd.uniform(-.045, .045), k.rnd.uniform(-.024, .024), h + .017 + k.rnd.uniform(0, .012)); (crystal(k, *c, .035 * s, (.35, .95, 1.2), .6, 3) if load == 'crystal' and i % 2 else k.rock(k.rnd.choice(SMALL), c[0], c[1], .034 * s, .012 * s, None, (0, 0), COLD, c[2])) if load else None
    k.box(p.at(0, 0, .045), (a * .95 * s, b * .95 * s, .045 * s), 'none', yaw, hit='solid')
def fence(k, line, h=.05, gap=.09, mat='stick', tint=WOOD, z=None, rope=True, skip=()):
    """Posts and two ropes along the outer edge of a road, some of them leaning."""
    P = np.array([p[:2] for p in line], float); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]; T = []
    for i, s in enumerate(np.arange(0, L[-1], gap)):
        x, y = (np.interp(s, L, P[:, c]) for c in (0, 1)); g = k.ground(x, y) if z is None else z; a, b = k.rnd.normal(0, .006, 2); T.append((x + a, y + b, g + h)); k.rod((x, y, g - .02), (x + a * 1.1, y + b * 1.1, g + h + .008), .0036, mat, .003, 5, np.array(tint) * k.rnd.uniform(.7, 1.1), .1)
    if rope: [k.pipe([np.array(p) - [0, 0, d + .004 * (i % 2)] for i, p in enumerate(T)], .0014, 'rope', 4) for d in (.002, .024)]
def block(k, ways, more=0.):
    """Keeps scatter and strew off lines (points, half width): the ground there counts as too steep. Quicker than `clear`."""
    for pts, w in ways: P = np.array([p[:2] for p in pts]); a, b = (np.clip(((P.min(0) - .4 - (C.X0, C.Y0)) / CELL).astype(int), 0, None)), ((P.max(0) + .4 - (C.X0, C.Y0)) / CELL).astype(int); q = np.s_[a[1]:b[1], a[0]:b[0]]; d = along([(*p[:2], 0) for p in pts], k.w.X[q], k.w.Y[q])[0]; k.w.steep[q] = np.where(d < w + more, 99, k.w.steep[q])
def offset(line, d): P = np.array(line, float); G = np.gradient(P[:, :2], axis=0); G /= np.linalg.norm(G, axis=1, keepdims=True); return [(p[0] - g[1] * d, p[1] + g[0] * d, p[2]) for p, g in zip(P, G)]
def portal(k, x, y, z, yaw, half=.15, h=.2, lamp=True, tint=(.62, .5, .4)):
    """Pit props round the mouth of a tunnel: two posts, a cap, wedges, braces and lagging. yaw is the way in."""
    p = Part(k, x, y, z, yaw)
    for s in (-1, 1): p.rod((0, s * (half + .012), -.03), (.004, s * (half + .002), h), .013, 'bark', .012, 8, tint=np.array(tint) * k.rnd.uniform(.9, 1.3), rough=.003); p.rod((0, s * half, h * .62), (0, s * (half - .05), h - .002), .007, 'bark', None, 6, tint=tint); p.box((0, s * half, h + .002), (.016, .014, .005), 'plank', .2 * s, tint=WOOD)
    p.rod((0, -half - .04, h + .014), (.003, half + .04, h + .018), .014, 'bark', .013, 8, tint=np.array(tint) * 1.15, rough=.003); [p.box((.03 + k.rnd.uniform(-.01, .01), -half + (i + .5) * half / 4, h + .034), (.045, half / 8.6, .004), 'plank', k.rnd.uniform(-.04, .04), 0, k.rnd.uniform(-.06, .06), tint=np.array(WOOD) * k.rnd.uniform(.5, .9)) for i in range(8)]
    k.box(p.at(.02, 0, h + .025), (.05, half + .04, .015), 'none', yaw, hit='deck'); [k.box(p.at(0, s * (half + .01), h / 2), (.012, .012, h / 2), 'none', yaw, hit='solid') for s in (-1, 1)]
    if lamp: q = p.at(-.022, half * .55, h - .035); k.rod((q[0], q[1], q[2] + .02), p.at(-.012, half * .55, h + .012), .001, 'black', None, 4); lantern(k, *q, 2.2)
def tent(k, x, y, yaw, tint=(.75, .32, .08), s=1.):
    """A ridge tent with a turned-back door, guy lines and pegs."""
    p = Part(k, x, y, None, yaw, s=s); a, b, h = .11, .085, .115
    for v in (-1, 1): q = [(-a, v * b, 0), (a, v * b, 0), (a, 0, h), (-a, 0, h - .008)]; [p.sheet(e, 4, 3, 'white', tint=np.array(tint) * t) for e, t in ((q[::v], 1.), ([(c[0], c[1] * .97, c[2] * .985) for c in q[::-v]], .55))]; [(p.rod((u * a, 0, h - .004), (u * (a + .06), v * .06, .002), .0008, 'rope', None, 4), p.rod((u * (a + .06), v * .06, -.01), (u * (a + .063), v * .063, .012), .002, 'steel', None, 5)) for u in (-1, 1)]
    q = [(a, b, 0), (a, -b, 0), (a, 0, h - .006)]; k.put('white', [p.at(*c) for c in q], [[0, 1, 2], [2, 1, 0]], [(0, 0)] * 3, np.array(tint) * .75); q = [(-a, -b, 0), (-a, -b * .2, 0), (-a, 0, h - .01)]; k.put('white', [p.at(*c) for c in q], [[0, 2, 1], [1, 2, 0]], [(0, 0)] * 3, np.array(tint) * .85); p.box((-a - .01, .035, .012), (.03, .022, .004), 'cloth', .3, 0, .3, tint=(3, 1.2, .8))
    p.rod((-a, 0, 0), (-a, 0, h), .0025, 'stick', None, 5); p.box((.01, .02, .008), (.07, .03, .008), 'blue', tint=(1.5, 1.8, 1.5)); k.box(p.at(0, 0, h * .3), (a * .9 * s, b * .8 * s, h * .3 * s), 'none', yaw, hit='solid')
def campfire(k, x, y, z=None, watts=2.5):
    z = k.ground(x, y) if z is None else z; [k.rock(SMALL[i % 5], x + .037 * math.cos(i * .9), y + .037 * math.sin(i * .9), .026, .014, None, (0, 0), COLD) for i in range(7)]; [k.rod((x + .024 * math.cos(a), y + .024 * math.sin(a), z), (x - .004 * math.cos(a), y - .004 * math.sin(a), z + .024), .004, 'bark', .003, 5, (.3, .25, .2)) for a in np.arange(6) * 1.05]; [k.rod((x + a, y + b, z + .006), (x + a * .4, y + b * .4, z + h), .006, 'fire', .0008, 5) for a, b, h in ((0, 0, .044), (.008, .004, .03), (-.007, .005, .033))]; k.light((x, y, z + .06), (x, y, z), watts, (1, .5, .2), 3.)

def build(k):
    g, r = k.ground, k.rnd; IRON = (.55, .4, .32)
    # ---- The hanging bridge: planks on two cables between timber gates --------------------------------------
    way = k.sag(SPAN[0], SPAN[1], .055, 22) + [SPAN[2]]; k.bridge(way, .092, 'plank')
    for x in (4.88, 3.06):
        for s in (-1, 1): y = 12.605 + s * .125; k.rod((x, y, 1.12), (x + .004, y - s * .012, 1.70), .012, 'bark', .010, 8, (.75, .6, .5), .2, 'solid', .003); k.box((x, y - s * .012, 1.705), (.016, .016, .005), 'rust'); k.rod((x, y, 1.42), (x + (.2 if x > 4 else -.2), y + s * .05, 1.30), .006, 'stick', None, 6, WOOD)
        for z in (1.6, 1.665): k.rod((x, 12.605 - .15, z), (x, 12.605 + .15, z), .008, 'bark', None, 7, (.75, .6, .5), .2, 'deck')
        lantern(k, x + (.012 if x > 4 else -.012), 12.605, 1.565, 2.5)
    for s in (-1, 1):
        y = 12.605 + s * .118; C_ = [(x, y, 1.69 - .30 * math.sin(PI * f) ** .9) for f in np.linspace(0, 1, 15) for x in (mix(4.88, 3.06, f),)]; k.pipe(C_, .0032, 'steel', 6, (.6, .55, .5)); k.pipe([(4.88, y, 1.69), (5.02, y + s * .10, 1.38)], .003, 'steel', 5, (.6, .55, .5)); k.pipe([(3.06, y, 1.69), (2.84, y + s * .10, 1.33)], .003, 'steel', 5, (.6, .55, .5))
        for i in range(1, 14): x, _, z = C_[i]; k.rod((x, y, z), (x, 12.605 + s * .098, np.interp(-x, [-q[0] for q in way], [q[2] for q in way])), .0013, 'rope', None, 4)
    k.hang(4.3, 12.6, 1.29, 5, .3, (.08, .2)); k.hang(3.5, 12.6, 1.28, 4, .25, (.08, .2))
    sleeper(k)
    # ---- Ladders ------------------------------------------------------------------------------------------------
    for a, b in (LADDER, STAIR):
        k.ladder(a, b, .088); A, B = np.array(a), np.array(b); d = B - A; o = np.array([-d[1], d[0], 0]) / math.hypot(d[0], d[1])
        for s in (-1, 1):
            Q = []
            for f in np.linspace(.04, .98, 9):
                p = mix(A, B, f) + o * s * .094; Q.append(p + [0, 0, .075]); k.rod(p, Q[-1], .0026, 'rust', None, 5); z = surface(k, p[0], p[1])
                if p[2] - z > .02: k.rod((p[0], p[1], z - .02), p, .0055, 'rust', None, 6, hit='solid' if a is STAIR[0] or not .3 < f < .62 else None)
            k.pipe(Q, .003, 'rust', 6, (1.3, 1.2, 1.1))
        for f in np.linspace(.12, .9, 6): p = mix(A, B, f); z = g(p[0], p[1]); (k.rod(p - o * .09 - [0, 0, .008], p + o * .09 - [0, 0, .008], .004, 'rust', None, 5))
    for x, y in ((5.74, 8.5), (7.36, 10.52)): k.rod((x, y, g(x, y) - .02), (x, y, g(x, y) + .12), .004, 'steel', None, 6); k.box((x, y - .005, g(x, y) + .115), (.03, .002, .02), 'yellow'); [k.box((x + a, y - .0075, g(x, y) + .115), (.005, .001, .019), 'black', 0, 0, .5) for a in (-.018, 0, .018)]
    # ---- The mine: props, track, lamps ----------------------------------------------------------------------------
    portal(k, 6.6, 8.83, .10, PI / 2, .155, .205); sign(k, (6.6, 8.79, .358), .27, .055, 0, 0, .03)
    for y in (9.25, 9.68, 10.1, 10.52): portal(k, 6.6 if y < 10.3 else 6.62, y, .10, PI / 2, .150, .176, y in (9.25, 10.1))
    rails(k, [(6.6, 7.9, .103), *MINE[1:3], (6.66, 10.9, .10)]); rails(k, curve([(6.66, 10.9, .10), (6.62, 11.15, .10), (6.4, 11.32, .102), (6.05, 11.3, .105), (5.98, 11.28, .105)])); cart(k, 6.07, 11.3, .113, .05, 'crystal'); k.box((5.94, 11.27, .15), (.012, .06, .03), 'plank', .1, tint=WOOD, hit='solid')
    # ---- The crystal cavern -----------------------------------------------------------------------------------------
    CY, VI, RO = (.25, .95, 1.3), (.75, .42, 1.35), (1.3, .5, .75)
    for x, y, s, c, gl in ((7.32, 11.78, .30, CY, 2), (7.18, 12.02, .22, CY, 1), (6.72, 11.98, .24, VI, 2), (6.55, 11.93, .13, VI, 0), (7.42, 11.6, .16, CY, 1), (6.98, 11.9, .13, CY, 1), (6.24, 11.92, .17, RO, 0), (6.98, 11.03, .2, VI, 1), (7.18, 11.08, .12, CY, 0), (6.28, 11.02, .12, CY, 1), (5.98, 11.52, .12, RO, 0), (5.9, 11.68, .08, CY, 0)): k.box((x, y, g(x, y) + s * .25), (s * .16, s * .16, s * .3), 'none', hit='solid'); crystal(k, x, y, g(x, y) - .01, s, c, .42, 11, gl)
    for x, y, z, s, c in ((6.45, 11.6, .92, .22, CY), (7.0, 11.35, .90, .18, VI), (6.75, 11.75, .90, .26, CY)): crystal(k, x, y, z + .03, s, c, .4, 9, 2, up=-1)
    for x, y, L, q in ((6.2, 11.25, .26, .03), (6.35, 11.8, .33, .036), (6.55, 11.2, .22, .025), (6.9, 11.6, .30, .03), (7.2, 11.5, .24, .028), (6.6, 11.42, .2, .02), (7.05, 11.15, .2, .024), (6.95, 11.95, .28, .03), (6.4, 11.4, .17, .017), (7.25, 11.75, .2, .024), (6.62, 11.88, .24, .022), (6.3, 11.55, .12, .014), (7.1, 11.72, .15, .015)): drip(k, x, y, .94 - .32 * min(1, (math.hypot((x - 6.68) / .85, (y - 11.47) / .55))) ** 2.4, L, q)
    for x, y, L, q in ((6.12, 11.78, .20, .035), (6.42, 12.0, .15, .03), (7.45, 11.45, .13, .026), (6.88, 10.98, .1, .022), (6.18, 11.03, .17, .03), (5.98, 11.4, .09, .02), (7.3, 11.95, .16, .03), (6.86, 12.06, .2, .034)): drip(k, x, y, g(x, y) - .01, L, q, up=True)
    k.rod((6.33, 11.86, .08), (6.36, 11.9, .92), .07, 'rockrod', .10, 10, (.7, .75, .85), .3, 'solid', .02)
    k.light((6.75, 11.7, .88), (7.0, 11.8, .1), 5, (.30, .75, 1.), 2.4); k.light((6.95, 11.35, .84), (6.9, 11.1, .1), 2.5, (.7, .45, 1.), 2.4); k.light((7.25, 11.7, .42), (7.35, 11.85, .1), 1.6, (.25, .8, 1), 3.); k.light((6.6, 11.85, .4), (6.7, 12.0, .15), 1.4, (.8, .5, 1), 3.)
    for x, y, h in ((6.3, 11.12, .2), (5.84, 11.75, .2), (7.42, 11.32, .2), (7.36, 11.05, .19)): post_lamp(k, x, y, h, None, math.atan2(11.45 - y, 6.7 - x), 2.2)
    k.box((6.02, 11.06, g(6.02, 11.06) + .02), (.035, .024, .02), 'plank', .4, tint=WOOD, hit='solid'); k.box((6.10, 11.0, g(6.1, 11.0) + .015), (.022, .02, .015), 'plank', .9, tint=WOOD, hit='solid'); p = Part(k, 6.0, 11.14, None, .5, 0, .5); p.rod((0, 0, 0), (0, 0, .1), .0028, 'stick'); p.box((0, 0, .1), (.028, .003, .003), 'steel')
    for x, y, a in ((4.8, 12.26, .15), (5.25, 12.14, -.35), (5.7, 11.93, -.55)): portal(k, x, y, g(x, y), a, .148, .182, x != 5.25)
    for x, y, a in ((7.72, 11.17, -.35), (8.12, 11.02, -.55), (8.45, 10.66, -1.3)): portal(k, x, y, g(x, y), a, .148, .172, x != 8.12)
    # ---- High road: lamps in the Needle's Eye, icicles, edge stones and ropes -------------------------------------------
    lantern(k, 6.62, 13.42, 1.775, 2.5); [k.rod((x, 13.5 + d, 1.80 - .05 * (abs(d) / .15) ** 2), (x + .003, 13.5 + d, 1.80 - L), .005, 'white', .0008, 6, (.75, .95, 1.15)) for x in (6.43, 6.76) for d, L in ((-.13, .08), (-.09, .045), (-.05, .06), (-.02, .03), (.05, .05), (.10, .075), (.13, .05))]
    for line, a, b, d in ((ROAD, 14, 34, .165), (ROAD, 42, 52, -.165), (ROAD, 60, 78, .165), (ROAD, 84, 104, .165), (HIGH, 6, 14, .16), (HIGH, 38, 52, .165)):
        q = offset(line, -d)[a:b]; q = [p for p in q if k.off(p[0], p[1], [(*LADDER[0][:2], 0), (*LADDER[1][:2], 0)]) > .13 and k.off(p[0], p[1], [(*STAIR[0][:2], 0), (*STAIR[1][:2], 0)]) > .13 and abs(g(*p[:2]) - p[2]) < .1]
        if len(q) > 3: fence(k, q)
    for line, s0 in ((ROAD, .25), (HIGH, .1)):
        for d in (.155, -.155):
            for p in offset(line, d)[::2]:
                x, y = p[0] + r.normal(0, .012), p[1] + r.normal(0, .012)
                if abs(g(x, y) - p[2]) < .06 and r.random() < .75 and min(k.off(x, y, [(*q[0][:2], 0), (*q[1][:2], 0)]) for q in (LADDER, STAIR)) > .15 and min(k.off(x, y, q) for q in (RIM, EAST, ROAD if line is HIGH else HIGH)) > .14: k.rock(r.choice(SMALL + ['r0', 'r2']), x, y, r.uniform(.035, .07), r.uniform(.012, .03), None, (0, 0), np.array(COLD) * r.uniform(.9, 1.15))
    signpost(k, 4.78, 8.92, 1, -.5); signpost(k, 3.88, 9.12, 2, -.3); signpost(k, 5.02, 12.82, 3, -.6, .15); signpost(k, 6.98, 12.13, 4, 0, .12); signpost(k, 6.32, 11.1, 5, .2, .10, .13); signpost(k, 8.72, 9.62, 6, .9, .12); signpost(k, 6.05, 13.36, 7, -1.2, .12)
    for line in (ROAD, HIGH):
        # Snow poles on the outside, and half-buried logs across the road that lead the rain off.
        for i, q in enumerate(offset(line, -.15 if line is ROAD else .15)[5:-4:6]):
            z = surface(k, *q[:2])
            if abs(z - q[2]) < .06 and min(k.off(*q[:2], [(*p[:2], 0) for p in l]) for l in (LADDER, STAIR, RIM, EAST)) > .16: a, b = r.normal(0, .008, 2); [k.rod((q[0] + a * j / 5, q[1] + b * j / 5, z - .01 + j * .028), (q[0] + a * (j + 1) / 5, q[1] + b * (j + 1) / 5, z + .018 + j * .028), .0036, 'red' if j % 2 else 'white', None, 6, (1.4, 1.2, 1.2) if j % 2 else (1.1, 1.1, 1.1)) for j in range(5)]
        A_, B_ = offset(line, .125), offset(line, -.125)
        for i in range(9, len(A_) - 6, 11): z = line[i][2]; k.rod((*A_[i][:2], z + .001), (*B_[i + (1 if i % 2 else -1)][:2], z + .001), .0065, 'bark', None, 7, (.9, .75, .6), .2, None, .003) if k.off(*line[i][:2], [(*p[:2], 0) for p in EYE]) > .2 else None
    # ---- Huts ---------------------------------------------------------------------------------------------------------------
    k.shack(4.83, 13.0, -PI / 2, .13, .10, .15, 1.36, 'plank'); [k.rod((4.83 + a, 13.0 + b, g(4.83 + a, 13.0 + b) - .05), (4.83 + a, 13.0 + b, 1.37), .008, 'stick', None, 6, WOOD) for a in (-.09, .09) for b in (-.11, .11)]; lantern(k, 4.95, 12.88, 1.49, 2)
    k.shack(8.74, 10.72, -1.95, .13, .10, .15, .985, 'plank'); post_lamp(k, 8.56, 10.60, .15, .985); k.model('Barrel_01', 8.60, 10.86, .055, .4, .985, 500); [k.rod((8.86 - .02 * j, 10.50 + .016 * i, .995 + .014 * j), (8.95 - .02 * j, 10.52 + .016 * i, .995 + .014 * j), .008, 'bark', None, 7, (.9, .75, .6)) for j in range(3) for i in range(5 - j)]
    k.shack(7.0, 10.02, 0, .11, .06, .12, .94, 'iron'); lantern(k, 7.12, 10.12, 1.05, 1.6)
    k.shack(7.56, 12.52, PI + .15, .12, .085, .14, 2.0, 'plank'); lantern(k, 7.44, 12.40, 2.13, 2)
    # ---- The lookout: rail, flag, telescope, benches, the top station of the ropeway -------------------------------------------
    for a, b in ((6.86, 7.08), (7.32, 7.72)): q = [(a, 12.09), (b, 12.09)]; fence(k, q, .06, .055, z=2.0)
    fence(k, [(6.86, 12.09), (6.84, 12.40)], .06, .075, z=2.0); k.rod((6.9, 12.42, 1.96), (6.9, 12.42, 2.62), .005, 'steel', .003, 7); V = [(6.9 - x, 12.42 + .016 * math.sin(x * 38), 2.61 - z - .05 * x) for z in (0, .05, .10) for x in np.linspace(0, .2, 9)]; T = [t for j in range(2) for i in range(8) for a in (j * 9 + i,) for t in ([a, a + 1, a + 10], [a, a + 10, a + 9], [27 + a + 10, 27 + a + 1, 27 + a], [27 + a + 9, 27 + a + 10, 27 + a])]; V += [(x, y + .0015, z) for x, y, z in V]; k.put('red', V, T, [(0, 0)] * 54, np.array(([(1.6, 1.6, 1.6)] * 9 + [(1.2, 1.2, 1.2)] * 18) * 2))
    p = Part(k, 7.4, 12.14, 2.0, -1.2, 0, 0); [p.rod((0, 0, .055), (.02 * math.cos(a), .02 * math.sin(a), 0), .0018, 'steel', None, 5) for a in (0, 2.1, 4.2)]; p.rod((-.02, 0, .056), (.03, 0, .066), .006, 'black', .008, 8); p = Part(k, 7.62, 12.15, 2.0, .1); p.box((0, 0, .022), (.04, .012, .002), 'plank', tint=WOOD); [p.box((a, 0, .01), (.003, .01, .011), 'black') for a in (-.03, .03)]
    A, B = np.array([6.0, 6.98, .86]), np.array([7.02, 12.47, 2.26])
    for q, h in ((B, .30), (np.array([6.72, 10.85, 1.86]), None)):
        z = surface(k, q[0], q[1]) - .03; [k.rod((q[0] + a, q[1] + b, z), (q[0] + a * .3, q[1] + b * .3, q[2]), .008, 'stick', .006, 6, WOOD, .2) for a in (-.05, .05) for b in (-.05, .05)]; [k.rod((q[0] - .035, q[1] + b, mix(z, q[2], .5)), (q[0] + .035, q[1] - b, mix(z, q[2], .5)), .004, 'stick', None, 5, WOOD) for b in (-.03, .03)]; k.rod(q - [.07, 0, 0], q + [.07, 0, 0], .008, 'bark', None, 7, WOOD); [k.rod(q + [a - .004, 0, .012], q + [a + .004, 0, .012], .020, 'rust', None, 12) for a in (-.055, .055)]
    M_ = np.array([6.72, 10.85, 1.86])
    for a in (-.055, .055):
        up = np.array([a, 0, .032]); L1, L2 = [tuple(mix(A, M_, t) + up - [0, 0, .16 * math.sin(PI * t)]) for t in np.linspace(0, 1, 16)], [tuple(mix(M_, B, t) + up - [0, 0, .04 * math.sin(PI * t)]) for t in np.linspace(0, 1, 8)]; k.pipe(L1 + L2[1:], .0018, 'black', 4, (3, 3, 3))
        for i in ((3, 8, 13) if a < 0 else (1, 6, 11)):
            x, y, z = L1[i]; k.rod((x, y, z), (x, y, z - .055), .0018, 'rust', None, 4); k.rod((x, y, z + .004), (x, y, z - .006), .007, 'rust', None, 8); k.rod((x, y, z - .11), (x, y, z - .055), .022, 'iron', .030, 9, IRON, .15); [k.rod((x + .01 * (j - 1), y, z - .062), (x + .012 * (j - 1), y + .004, z - .046), .011, 'rockrod', .005, 6, (.6, .62, .7)) for j in range(3)]
    # ---- The glen: camp, hot spring, dead trees ------------------------------------------------------------------------------
    tent(k, 4.42, 13.62, 2.6); campfire(k, 4.18, 13.68); k.model('dead_tree_trunk', 3.86, 13.66, .22, .9, None, 1200, tint=(.8, .8, .8)); post_lamp(k, 3.86, 13.05, .16, None, .5); t = k.branch((3.52, 11.55, g(3.52, 11.55) - .02), (.25, .1, 1), .02, .16, 3); [k.crown(*q, .05, 2, (.8, 1.1, .6)) for q in t[::3]]
    for i in range(7): x, y = 4.42 + .17 * math.cos(i * .8 + 2.4), 11.62 + .16 * math.sin(i * .8 + 2.4); k.rock(['m1', 'm2', 'm5', 'r1'][i % 4], x, y, r.uniform(.07, .13), r.uniform(.02, .06), None, (0, 0), COLD)
    # ---- Boulders and rubble -----------------------------------------------------------------------------------------------------
    for n, x, y, s, t, rot in (('wedge', 3.36, 10.15, .55, .30, 1.2), ('dome', 4.33, 9.1, .34, .15, .3), ('slab', 5.35, 9.42, .42, .16, 2.2), ('loaf', 5.32, 8.38, .30, .13, .6), ('a', 7.28, 8.52, .32, .2, 1.), ('b', 7.5, 8.4, .26, .13, 2.), ('long', 8.93, 9.75, .5, .25, 1.6), ('m0', 3.42, 11.05, .3, .15, .5), ('m3', 4.24, 10.75, .27, .14, 2.), ('m4', 3.5, 12.35, .3, .14, 1.), ('wedge', 5.05, 13.72, .4, .2, 2.7), ('a', 6.05, 12.98, .3, .16, .4), ('loaf', 8.72, 13.3, .34, .16, 1.4), ('b', 8.72, 12.7, .28, .14, .2), ('m0', 3.62, 13.62, .28, .14, 3.), ('a', 4.12, 8.98, .24, .12, 4.), ('dome', 8.93, 8.85, .4, .2, .1), ('b', 5.95, 10.08, .24, .1, 1.1), ('a', 7.98, 10.72, .28, .13, 5.), ('loaf', 7.66, 10.74, .26, .12, 2.)): k.rock(n, x, y, s, t, rot, (r.uniform(-.2, .2), r.uniform(-.2, .2)), np.array(GREYED) * r.uniform(.85, 1.1))
    ways = [(ROAD, .15), (HIGH, .15), (GLEN, .15), (GLENEND, .14), (WEST, .13), (EAST, .13), (MINE, .14), (RIM, .14), ([(*LADDER[0][:2], 0), (*LADDER[1][:2], 0)], .12), ([(*STAIR[0][:2], 0), (*STAIR[1][:2], 0)], .12), ([(6.6, 7.8, 0), (6.6, 9, 0)], .15), ([(5.86, 8.2, 0), (5.9, 8.7, 0)], .12)]
    steep = k.w.steep.copy(); ways0 = ways; block(k, ways, .02); hall = inside(k); k.w.steep[hall] = 99; block(k, [([(*np.array(FACE[:2]) + np.array(FACE[2:]) * s,) for s in (-.5, .5)], .42)]); ways = ()
    keep = k.w.steep.copy(); block(k, ways0, .15); k.scatter(20, (3.1, 8.9, 8.1, 10.9), BIG + ['wedge', 'dome'], (.24, .34), (.10, .19), .9, np.array(GREYED), (), 1.6); k.scatter(12, (5.0, 8.95, 11.0, 13.95), BIG, (.24, .32), (.09, .16), .9, np.array(GREYED) * 1.05, (), 1.5); k.w.steep[:] = keep
    grey = lambda: np.array(GREYED) * r.uniform(.8, 1.15)
    for box_, n, kinds, size, top in (((3.05, 4.6, 8.9, 10.9), 46, MID + BIG[:2], (.07, .19), (.02, .09)), ((3.2, 4.6, 10.6, 13.9), 60, MID, (.05, .16), (.015, .07)), ((4.6, 7.4, 8.2, 9.15), 60, MID, (.05, .16), (.015, .07)), ((4.6, 8.9, 9.3, 10.9), 90, MID, (.045, .13), (.012, .05)), ((5.0, 9.0, 11.0, 14.), 130, MID, (.05, .15), (.015, .06)), ((7.4, 9.0, 8.0, 9.2), 34, MID, (.05, .17), (.015, .07)), ((3, 9, 8, 14), 420, SMALL, (.02, .055), (.006, .02))): k.scatter(n, box_, kinds, size, top, .75, grey(), ways, 1.4)
    k.w.steep[hall] = steep[hall]; block(k, [(WEST, .13), (EAST, .13), (MINE, .14)], .02); k.scatter(46, (6.0, 7.5, 10.95, 12.1), MID, (.035, .10), (.012, .04), .75, grey(), (), 1.4); k.scatter(120, (4.6, 8.7, 8.9, 12.2), SMALL, (.02, .045), (.006, .016), .75, grey(), (), 1.4); k.w.steep[hall] = 99
    # ---- Plants ------------------------------------------------------------------------------------------------------------------------
    for x, y, h in ((3.3, 9.62, .42), (3.22, 9.95, .34), (4.32, 9.42, .27), (5.55, 9.9, .26), (5.35, 9.62, .2), (3.42, 11.92, .3), (4.55, 13.3, .3), (4.35, 11.05, .3), (8.86, 10.35, .30), (8.93, 10.98, .24), (7.98, 9.88, .28), (7.6, 9.76, .2), (8.9, 9.35, .34), (8.75, 8.3, .3), (7.7, 8.75, .24), (5.62, 13.76, .24), (8.72, 13.55, .26), (5.72, 12.95, .24), (7.95, 10.75, .24), (4.98, 11.6, .2), (3.2, 12.0, .3), (3.25, 13.2, .34), (3.1, 11.35, .24)): pine(k, x, y, h, hue=(.7, .85, .8) if g(x, y) > 1.6 else (.6, .85, .5))
    k.strew('fern_a', 26, (3.1, 4.7, 9.6, 13.9), (.06, .13), .1, ways, on='moss'); k.strew('fern_b', 26, (3.1, 4.8, 10.4, 13.9), (.05, .11), .08, ways, on='moss'); k.strew('moss', 60, (3.0, 5.6, 9.2, 13.9), (.02, .045), .06, ways, on='moss'); k.strew('peri', 18, (3.2, 4.6, 10.2, 13.8), (.05, .09), .08, ways); k.strew('dry_a', 34, (3.6, 9, 8.1, 13.9), (.05, .11), .12, ways); k.strew('dry_b', 34, (3.6, 9, 8.1, 13.9), (.05, .12), .12, ways); k.strew('weed', 30, (3.1, 9, 8.1, 11), (.02, .04), .1, ways); k.strew('moss', 60, (4.6, 9, 8.1, 12), (.015, .035), .07, ways, (.9, 1, .7), on='moss')
    for x, y, z in ((3.42, 12.2, .95), (3.4, 12.9, 1.0), (4.72, 12.35, 1.1), (4.68, 11.95, 1.0), (4.62, 12.8, 1.1), (3.45, 11.4, .8), (4.75, 12.2, .42), (6.5, 8.95, .40)): k.hang(x, y, z, 4, .08, (.10, .26))
    k.w.steep[:] = steep
