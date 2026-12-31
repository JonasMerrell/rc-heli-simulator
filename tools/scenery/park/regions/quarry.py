"""The quarry between town and mountain. Eight benches of ochre stone round a flooded pit (0.2 m below the hall's
floor), a haul road that climbs them to the rim (0.95 m) and on to the mountain, an adit under its bend, a trestle to the
loading tower with a conveyor belt to drive down on, the mine yard with its rails, and a tip with rocks and logs in the west."""
import math
import frame as C
from frame import *
NAME, BOUNDS = 'quarry', (3.5, 9, 3.8, 8)

HAUL = curve([(5.12, 6.6, .055), (5.6, 6.5, .02), (6.05, 6.2, -.08), (6.42, 5.8, -.18), (6.85, 5.4, -.20), (7.35, 5.12, -.18), (7.80, 5.26, -.07), (7.93, 5.66, .04), (7.70, 6.18, .19), (7.46, 6.66, .33), (7.62, 7.12, .42), (8.05, 7.05, .50), (8.34, 6.5, .62), (8.42, 5.8, .74), (8.46, 5.1, .85), (8.66, 4.86, .88), (8.8, 5.2, .91), (8.8, 5.9, .94), (8.74, 6.7, .92), (8.64, 7.3, .83), (8.6, 7.75, .74)])
BENCH = curve([(4.75, 4.95, .035), (5.35, 4.75, .06), (6.1, 4.46, .19), (6.9, 4.26, .35), (7.7, 4.17, .53), (8.3, 4.32, .71), (8.5, 4.72, .85)])
YARD = curve([(5.12, 7.4, .06), (5.75, 7.5, .09), (6.3, 7.62, .10), (6.6, 7.95, .10)])
INCLINE = curve([(6.6, 7.65, .10), (6.86, 7.35, .09), (6.88, 6.95, .05), (6.78, 6.45, -.08), (6.62, 6.02, -.17), (6.7, 5.65, -.195)])
ADIT = curve([(6.75, 7.5, .10), (7.15, 7.5, .10), (7.6, 7.46, .10), (7.98, 7.2, .11), (8.12, 6.75, .12), (8.12, 6.25, .10), (7.98, 5.8, .068)])
TRESTLE = [(7.62, 7.1, .42), (7.36, 7.02, .425), (6.7, 6.98, .435), (6.12, 6.95, .44)]
BELT = [(6.12, 6.95, .44), (5.98, 6.94, .43), (5.30, 6.90, .062), (5.16, 6.90, .058)]
TIP = curve([(4.42, 4.35, .03), (4.02, 4.6, .06), (3.86, 5.05, .15), (3.92, 5.55, .15), (4.05, 6.0, .06), (4.0, 6.35, .05), (3.92, 6.8, .17), (4.02, 7.25, .33), (4.18, 7.65, .22), (4.25, 8.05, .10), (4.4, 8.5, .08)])
HEAPS = [(5.02, 4.26, .17, (.22, .22, .24)), (5.36, 4.16, .20, (.46, .34, .22)), (5.72, 4.08, .19, (.36, .17, .11)), (5.62, 7.18, .15, (.24, .24, .25))]
RIMWAY = [(8.6, 7.75, .74), (8.6, 8.1, .71)]

def land(w):
    X, Y, n1, n2 = w.X, w.Y, w.n1, w.n2; first = len(w.whole.covers); from regions.mountain import shade_covers
    jx, jy = X + .035 * n2 + .05 * n1, Y + .035 * fbm(X * 6, Y * 6, 119) + .05 * fbm(X * 1.4, Y * 1.4, 118)
    lines = [(HAUL, 1.), (BENCH, 1.), (YARD, 1.2), (INCLINE, 1.), (TIP, .8), (TRUNK['ring'], 1.8), (TRUNK['east'], 1.6), ([(5.7, 7.75, .10), (7.0, 7.7, .10)], 1.4), ([(5.9, 7.25, .09), (6.6, 7.3, .10)], 1.), ([(3.4, 4.2, .08), (3.4, 7.8, .10)], .7), ([(5.8, 3.7, .10), (6.6, 3.7, .24), (9, 3.7, .34)], .9), ([(7.7, 7.75, .52), (8.2, 8.3, .66), (9, 8.3, .8)], 1.)]
    spots = [(6.55, 5.15, -.2, 1.), (7.35, 5.75, -.18, .8), (7.0, 5.0, -.19, .6), (8.98, 4.3, 1.02, .4), (8.98, 6.5, 1.10, .5), (8.96, 7.4, 1.0, .3), (7.1, 4.75, .02, .3), (5.75, 5.55, .06, .5), (5.6, 5.15, .10, .5), (8.2, 4.6, .45, .3), (7.3, 6.55, .1, .3), (4.35, 7.25, .30, .3), (3.7, 7.3, .32, .4), (3.65, 5.3, .20, .4), (4.4, 5.4, .06, .8), (7.3, 7.35, .3, .2), (6.35, 6.6, .02, .4)]
    top, sum_, near = np.zeros_like(X), np.zeros_like(X), np.full(X.shape, 9.)
    for i, (pts, k) in enumerate(lines): d, v = along(pts, jx, jy); q = k / (d * d + .004) ** 1.6; top += v * q; sum_ += q; near = np.minimum(near, d) if i < 8 else near
    for x, y, z, k in spots: q = k / ((jx - x) ** 2 + (jy - y) ** 2 + .01) ** 1.6; top += z * q; sum_ += q
    B = top / sum_; east = smooth(5.5, 6.1, X); gy, gx = np.gradient(blur(B, 4), CELL); slope = np.hypot(gx, gy)
    # Benches: the slopes between the roads are cut into steps of about 12 cm with upright faces, marked by drill holes and broken corners.
    q = (B + .025 * n1) / .118 + .1; f = np.floor(q); cut = (f + smooth(.52, .72, (q - f) + .10 * noise(X * 7, Y * 7, 121)) - .1) * .118; wild = smooth(.16, .30, near); h = mix(B, mix(B, cut, .88), wild * east)
    gy, gx = np.gradient(h, CELL); st = np.clip(np.hypot(gx, gy), 0, 4); ang = np.where(np.abs(gx) > np.abs(gy), Y, X); h += wild * east * (.010 * smooth(.6, 1.6, st) * (np.abs((ang / .045) % 1 - .5) * 2 - .5) + .02 * fbm(X * 11, Y * 11, 122) + .035 * n2 * smooth(.2, .6, slope) * noise(X * 2.3, Y * 2.3, 123))
    h += (1 - east) * wild * (.03 * n1 + .045 * n2 + .02 * fbm(X * 14, Y * 14, 124)); h = np.maximum(h, -.24)
    # A corner that never got quarried stands in the pit's south side; scree runs down beside it.
    for x, y, z, r in ((5.72, 5.62, .34, .17), (5.9, 5.32, .26, .13), (7.32, 4.62, .44, .16), (8.93, 7.05, 1.2, .16), (8.95, 5.55, 1.18, .12), (8.9, 4.05, 1.12, .2), (8.95, 6.15, 1.22, .12), (7.25, 7.72, .52, .15), (7.15, 6.62, .30, .13)):
        c_, s_ = math.cos(x * 9), math.sin(x * 9); e, f_ = X - x + .07 * n1 + .05 * n2, Y - y + .07 * fbm(X * 3, Y * 3, 125) + .04 * noise(X * 8, Y * 8, 126); d = np.maximum(np.abs(e * c_ + f_ * s_), np.abs(f_ * c_ - e * s_) * 1.25); q = np.maximum(d - r * .4, 0) / (r * .33) + .35 * noise(X * 5, Y * 5, 127); fl = np.floor(q); lay = z - .10 * (fl + smooth(.55, .95, q - fl)); h = np.where(d < r * 1.7, np.maximum(h, lay + .015 * n2), h)
    d = w.near([(7.05, 4.42, 0), (6.98, 4.95, 0)])[0]; h = mix(mix(B, blur(B, 9), .7) + .03 * fbm(X * 16, Y * 16, 126), h, smooth(.14, .32, d)); w.h = h
    for p, r in ((TIP, .13), (BENCH, .15), (HAUL, .155), (INCLINE, .14), (YARD, .17), (RIMWAY, .15)): w.carve(p, r, .07, .008)
    w.plate(6.45, 7.62, .5, .14, .10, .12); w.plate(6.12, 6.97, .17, .16, .09, .08); w.plate(7.33, 5.78, .2, .14, -.18, .08); w.plate(8.74, 6.75, .14, .16, .93, .06); w.plate(8.48, 4.82, .14, .12, .86); w.plate(7.6, 7.06, .14, .12, .42, .06)
    d, v = w.near(BELT[1:3]); w.h = mix(np.minimum(w.h, np.maximum(v - .05, .04)), w.h, smooth(.12, .2, d))
    for x, y, z, q in HEAPS: d = np.hypot(X - x, Y - y) + .02 * n2; w.h = np.maximum(w.h, z - .78 * d + .012 * fbm(X * 18, Y * 18, 128) + .02 * (1 - smooth(0, .06, d)) * 0)
    pit = w.pool(6.82, 5.36, .50, .34, -.160, .042, .1, .9); deep = w.pool(6.5, 5.08, .22, .15, -.160, .15, .08, .5)
    out = w.h.copy(); gy, gx = np.gradient(blur(out, 2), CELL); st = np.hypot(gx, gy); flat = smooth(.8, .35, st); d_ = lambda p: w.near(p)[0]; way = np.min([d_(HAUL), d_(BENCH), d_(YARD), d_(INCLINE)], 0)
    # Beds of ochre, cream and rust; older faces are grey, fresh ones pale.
    q = out + .05 * X + .06 * n1; bed = noise(q * 9, X * .5, 131) * .6 + noise(q * 27, X * .8, 132) * .4; rust = smooth(.25, .6, noise(q * 13, X * .4 + Y * .3, 133)); t = np.array([.375, .315, .235]) * (1 + .34 * bed + .1 * n2)[..., None]; t = mix(t, np.array([.36, .20, .11]), (.65 * rust)[..., None]); t = mix(t, np.array([.255, .25, .245]), (.8 * smooth(-.05, .5, fbm(X * 1.3, Y * 1.3, 134)))[..., None]); streak = noise(ang * 13, Y * .5, 135); t *= (1 - .22 * smooth(.2, .7, streak) * smooth(.8, 1.8, st))[..., None]
    t = mix(np.array([.27, .265, .25]) * (1 + .15 * n2 + .1 * n1)[..., None], t, (.25 + .75 * east)[..., None]); w.tint = mix(t, np.array([.28, .285, .315]) * (1 + .15 * n2)[..., None], (.8 * smooth(7.55, 8.1, Y + .2 * n1))[..., None])
    w.grav = np.clip(.95 * flat * smooth(-.45, .15, n1 + .7 * n2) * smooth(.06, .2, way) + .8 * (smooth(.045, .02, way) + smooth(.09, .12, way) * smooth(.24, .16, way)) * smooth(-.6, .1, n2 + .5 * n1) + .9 * smooth(.35, .15, w.near([(7.05, 4.42, 0), (6.98, 4.95, 0)])[0]), 0, .95); w.sand = np.clip(.5 * smooth(.2, .1, way) * (.7 + .5 * n1) * east + .4 * flat * smooth(0, .5, -n1), 0, .8)
    rut = np.exp(-((way - .062) / .022) ** 2); w.mud = np.clip((.65 * rut + .4 * smooth(.2, .1, d_(YARD)) + .8 * smooth(.35, .05, np.minimum(pit, deep))) * smooth(.3, .02, out) * smooth(-.35, .1, n1 + .5 * n2), 0, .85); w.h -= .006 * rut * smooth(.3, 0., out)
    w.moss = np.clip(smooth(5.2, 4.2, X) * smooth(-.25, .3, n1 + .4 * n2) * smooth(1.2, .5, st) + .55 * smooth(.3, .6, n2 + .5 * n1) * smooth(1.4, .7, st) * smooth(.18, .3, way) * smooth(.3, .7, noise(X * 1.7, Y * 1.7, 136) + .3), 0, .85); w.damp = np.maximum(w.damp, .7 * smooth(.35, .7, noise(ang * 5, out * 2, 137)) * smooth(1.2, 2.2, st) * smooth(.4, 0, out))
    for x, y, z, c in HEAPS: k_ = smooth(z / .78 + .04, z / .78 - .02, np.hypot(X - x, Y - y) + .02 * n2); w.tint = mix(w.tint, np.array(c) * (1 + .5 * fbm(X * 30, Y * 30, 138))[..., None], k_[..., None]); w.grav = mix(w.grav, .45, k_); w.moss *= 1 - k_; w.sand = mix(w.sand, .7 * (c[0] > .4), k_)
    w.tunnel(ADIT, .15, .205, .05); dark = out - w.h > .05; w.moss = np.where(dark, 0, w.moss); w.grav = np.where(dark, .5, w.grav); w.sand = np.where(dark, .1, w.sand); shade_covers(w, first)

TRAILS = {
    'haul': dict(p=HAUL, w=.14), 'bench': dict(p=BENCH, w=.14), 'yard': dict(p=YARD, w=.15), 'incline': dict(p=INCLINE, w=.13), 'adit': dict(p=[(6.6, 7.55, .10), *ADIT], w=.13), 'belt': dict(p=[(7.7, 7.12, .43), *TRESTLE[1:], *BELT[1:]], w=.09), 'tip': dict(p=TIP, w=.12),
}
SHOTS = {
    'hall': ((4.6, 3.6, 1.55), (7.1, 6.2, .1), 64), 'rim': ((8.7, 4.6, 1.15), (6.4, 6.4, .0), 70), 'pit': ((6.3, 5.95, -.02), (7.6, 5.3, .16), 66), 'pit2': ((7.75, 5.15, .08), (6.2, 6.4, .1), 66), 'tower': ((5.52, 7.42, .20), (6.5, 6.85, .30), 66), 'yard': ((5.75, 7.42, .22), (6.8, 8.0, .24), 62), 'belt': ((5.05, 6.6, .3), (6.6, 7.0, .3), 60), 'adit': ((7.2, 7.5, .22), (8.0, 7.2, .2), 70), 'top': ((8.78, 5.3, 1.08), (8.6, 7.4, .9), 60), 'tip': ((4.5, 4.5, .35), (3.9, 6.6, .15), 60), 'tip2': ((4.75, 7.7, .4), (3.85, 6.8, .2), 60), 'digger': ((6.75, 5.55, -.02), (7.45, 5.85, .0), 54), 'east': ((5.4, 5.4, .8), (8.5, 5.9, .4), 60),
}

# ---- Building -------------------------------------------------------------------------------------------------
def digger(k, x, y, z, yaw, swing=.5, s=1., tint=(1, 1, 1)):
    """An excavator of a kid's size, 20 cm long: tracks, turning house, cab, three-part arm with rams, bucket."""
    from regions.mountain import Part
    p = Part(k, x, y, z, yaw, s=s); D = (.6, .6, .6)
    for v in (-1, 1):
        p.box((0, v * .047, .018), (.062, .014, .012), 'black', tint=D); [p.rod((u * .062, v * .047 - .014, .018), (u * .062, v * .047 + .014, .018), .0175, 'black', None, 10) for u in (-1, 1)]; [p.rod((u * .024, v * .047 - .0155, .014), (u * .024, v * .047 + .0155, .014), .008, 'steel', None, 8, tint=(.5, .5, .5)) for u in (-2, -1, 0, 1, 2)]
        for i in range(17): p.box((-.064 + i * .008, v * .047, .0355), (.0028, .0165, .0022), 'black', tint=(1.6, 1.5, 1.4)); p.box((-.064 + i * .008, v * .047, .001), (.0028, .0165, .0022), 'black', tint=(1.6, 1.5, 1.4))
        [p.box((u * .0795, v * .047, .018), (.002, .0165, .006), 'black', tint=(1.6, 1.5, 1.4)) for u in (-1, 1)]
    p.box((0, 0, .025), (.035, .035, .008), 'steel', tint=(.4, .4, .4)); q = Part(k, *p.at(0, 0, .037), yaw + swing, s=s); Y_ = np.array(tint)
    q.box((-.018, 0, .008), (.066, .046, .008), 'yellow', tint=Y_ * .8); q.box((-.055, 0, .034), (.030, .046, .020), 'yellow', tint=Y_); q.box((-.088, 0, .028), (.008, .044, .018), 'black', tint=(2, 2, 2)); [q.box((-.055 + i * .008, .0465, .036), (.0022, .001, .012), 'black') for i in range(-2, 3)]; q.rod((-.04, -.03, .054), (-.04, -.03, .078), .0035, 'rust', None, 6)
    q.box((.015, .024, .046), (.026, .020, .032), 'yellow', tint=Y_ * .9); q.box((.016, .024, .054), (.0268, .0165, .018), 'blue', tint=(1.8, 2.2, 1.6)); q.box((.014, .024, .054), (.020, .0207, .018), 'blue', tint=(1.8, 2.2, 1.6)); q.box((.014, .024, .080), (.030, .023, .003), 'black'); q.rod((.03, .024, .083), (.03, .024, .092), .004, 'fire', None, 7)
    A = [(.03, -.016, .022), (.095, -.016, .100), (.150, -.016, .094), (.195, -.016, .028)]
    for a, b, r in ((0, 1, .0085), (1, 2, .008), (2, 3, .0065)): u, v = np.array(A[a]), np.array(A[b]); L = np.linalg.norm(v - u); q.box((u + v) / 2, (L / 2 + .004, r * .75, r), 'yellow', 0, 0, -math.atan2(v[2] - u[2], v[0] - u[0]), tint=Y_)
    for a, b in (((.05, -.016, .012), (.075, -.016, .068)), ((.085, -.016, .104), (.145, -.016, .108)), ((.158, -.016, .092), (.192, -.016, .046))): m = np.array(a) * .45 + np.array(b) * .55; q.rod(a, m, .0042, 'black', None, 7); q.rod(m, b, .0022, 'steel', None, 6)
    for v in (-1, 1): q.box((.188, -.016 + v * .017, .014), (.017, .0015, .015), 'rust', tint=(.8, .8, .8))
    q.box((.204, -.016, .014), (.0018, .018, .016), 'rust', 0, 0, -.2); q.box((.188, -.016, .0), (.017, .018, .0018), 'rust'); [q.box((.171, -.016 + i * .0085, -.002), (.006, .002, .0018), 'steel') for i in (-2, -1, 0, 1, 2)]; k.box(p.at(0, 0, .045), (.08 * s, .06 * s, .045 * s), 'none', yaw, hit='solid')
def dumper(k, x, y, z, yaw, tip=0., s=1., tint=(1, 1, 1), load=True):
    """A dump truck, 17 cm long: chassis, cab, skip with ribs, six big wheels."""
    from regions.mountain import Part
    p = Part(k, x, y, z, yaw, s=s); Y_ = np.array(tint); p.box((0, 0, .030), (.082, .020, .007), 'black', tint=(2, 2, 2))
    for u in (-.052, -.012, .056):
        p.rod((u, -.04, .021), (u, .04, .021), .004, 'steel', None, 6)
        for v in (-1, 1): p.wheel((u, v * .041, .021), .021, .017, hub='yellow', n=14); [p.box((u + .0205 * math.cos(a), v * .041, .021 + .0205 * math.sin(a)), (.0025, .009, .002), 'black', 0, 0, -a, tint=(1.7, 1.7, 1.7)) for a in np.arange(10) * .628]
    p.box((.066, 0, .050), (.022, .036, .016), 'yellow', tint=Y_); p.box((.058, 0, .078), (.016, .034, .014), 'yellow', tint=Y_ * .9); p.box((.0745, 0, .078), (.0006, .029, .010), 'blue', tint=(1.8, 2.2, 1.6)); p.box((.058, 0, .078), (.011, .0346, .010), 'blue', tint=(1.8, 2.2, 1.6)); p.box((.089, 0, .046), (.0015, .024, .008), 'black'); [p.rod((.0885, v * .028, .050), (.0915, v * .028, .050), .005, 'white', None, 8) for v in (-1, 1)]; p.box((.088, 0, .034), (.004, .038, .005), 'steel', tint=(.5, .5, .5)); p.box((.058, 0, .0935), (.020, .036, .002), 'yellow', tint=Y_ * .8)
    q = Part(k, *p.at(-.075, 0, .040), yaw, 0, tip, s); a, b, h = .112, .042, .044; q.box((a / 2, 0, .002), (a / 2, b, .003), 'yellow', tint=Y_ * .8); [q.box((a / 2, v * b, h / 2), (a / 2, .002, h / 2), 'yellow', tint=Y_) for v in (-1, 1)]; q.box((a, 0, h / 2 + .006), (.002, b, h / 2 + .006), 'yellow', tint=Y_); q.box((a + .012, 0, h + .012), (.016, b, .002), 'yellow', tint=Y_ * .9); [q.box((i * a / 5 + .01, v * (b + .003), h / 2), (.003, .002, h / 2), 'yellow', tint=Y_ * .75) for i in range(5) for v in (-1, 1)]
    if load: [q.rod((k.rnd.uniform(.015, a - .01), k.rnd.uniform(-.028, .028), .02), (k.rnd.uniform(.015, a - .01), k.rnd.uniform(-.028, .028), h + .004), .014, 'rockrod', .008, 6, tint=(1.1, .95, .75)) for _ in range(12)]
    k.box(p.at(0, 0, .048), (.085 * s, .046 * s, .048 * s), 'none', yaw, hit='solid')
def logpile(k, x, y, yaw, n=5, L=.34, r=.02, rows=3):
    """Stacked trunks with pale cut ends between two stakes."""
    from regions.mountain import Part
    p = Part(k, x, y, None, yaw); W_ = n * r * 2
    for j in range(rows):
        for i in range(n - j): v = -W_ / 2 + r + (i + j * .5) * 2 * r; q = r * k.rnd.uniform(.88, 1.02); z = q + j * r * 1.75; e = k.rnd.uniform(-.015, .015); p.rod((-L / 2 + e, v, z), (L / 2 + e, v, z), q, 'bark', q * .93, 10, tint=np.array((.85, .7, .55)) * k.rnd.uniform(.75, 1.15), hit='solid'); [p.rod((s * (L / 2 + .0005) + e, v, z), (s * (L / 2 + .002) + e, v, z), q * .9, 'plank', None, 10, tint=np.array((1.5, 1.25, .9)) * k.rnd.uniform(.8, 1.1), m=.06) for s in (-1, 1)]
    [p.rod((u * L * .3, v * (W_ / 2 + .008), -.02), (u * L * .3, v * (W_ / 2 + .012), r * 3.4), .006, 'stick', None, 6) for u in (-1, 1) for v in (-1, 1)]
def blocks(k, x, y, z, yaw, nx=3, ny=2, nz=2, s=.042, tint=(1.25, 1.05, .8)):
    """Sawn stone stacked on battens, ready for the lorry."""
    c, d = math.cos(yaw), math.sin(yaw)
    for q in range(nz):
        for i in range(nx - (q > 0)):
            for j in range(ny): a, b = (i - (nx - 1 - (q > 0)) / 2) * s * 2.15, (j - (ny - 1) / 2) * s * 1.5; k.stone((x + a * c - b * d, y + a * d + b * c, z + s * .62 + q * s * 1.24), (s * k.rnd.uniform(.88, 1.), s * k.rnd.uniform(.62, .7), s * .58), yaw, tint, j=.05)
def worklight(k, x, y, at, h=.2, z=None, watts=4):
    z = k.ground(x, y) if z is None else z; top = np.array([x, y, z + h]); [k.rod((x + .045 * math.cos(a), y + .045 * math.sin(a), z), top, .0022, 'steel', None, 5) for a in (.3, 2.4, 4.5)]; d = np.array(at, float) - top; d /= np.linalg.norm(d); yaw = math.atan2(d[1], d[0]); s = np.array([-math.sin(yaw), math.cos(yaw), 0]); [(k.rod(top + s * e - d * .014, top + s * e + d * .010, .010, 'yellow', .014, 8), k.rod(top + s * e + d * .010, top + s * e + d * .0115, .0125, 'lamp', None, 8)) for e in (-.017, .017)]; k.rod(top - s * .03, top + s * .03, .003, 'steel', None, 5); k.light(top + d * .03, at, watts, (1, .88, .68), 1.7)

def build(k):
    from regions.mountain import Part, lantern, post_lamp, rails, cart, fence, portal, pine, sign, signpost, block, inside, offset, crystal, GREYED, WOOD, surface
    g, r = k.ground, k.rnd; SG = dict(paint='paint:quarry_signs')
    # ---- Mine yard ----------------------------------------------------------------------------------------------
    rails(k, curve([(6.6, 7.92, .102), (6.58, 7.7, .10), (6.46, 7.4, .10), (6.26, 7.12, .095), (6.12, 6.92, .092)])); rails(k, curve([(6.6, 7.85, .102), (6.68, 7.62, .10), (6.86, 7.55, .10), (7.02, 7.72, .102), (7.02, 7.86, .102)])); cart(k, 7.02, 7.80, .108, 1.5, 'rock'); cart(k, 6.27, 7.15, .103, 1.0, 'rock'); k.box((7.02, 7.89, .14), (.06, .012, .03), 'plank', tint=WOOD, hit='solid')
    k.shack(5.75, 7.92, .12, .15, .10, .16, None, 'iron'); sign(k, (5.80, 7.795, g(5.75, 7.92) + .185), .17, .036, 0, .12, .02, **SG); lantern(k, 5.93, 7.79, .22, 2.); k.model('Barrel_01', 5.53, 7.80, .07, .3, None, 900); k.model('Barrel_01', 5.50, 7.89, .07, 1.9, None, 900, tint=(.5, .8, 1.3)); k.model('Barrel_01', 5.58, 7.72, .07, 1.2, g(5.58, 7.72) + .024, 900, tilt=(PI / 2, 0), tint=(1.1, .8, .4))
    for x, y, a in ((6.0, 7.86, .3), (6.08, 7.92, 1.), (6.04, 7.88, .5)): k.model('wooden_crate_02', x, y, .075, a, None if a < .4 or a > .9 else g(x, y) + .055, 700)
    dumper(k, 6.02, 7.32, g(6.02, 7.32), .35, 0, 1.)
    signpost(k, 5.38, 7.62, 1, -.6, **SG); signpost(k, 5.42, 6.70, 2, -.9, .14, **SG); signpost(k, 4.98, 5.02, 3, .1, .13, **SG); signpost(k, 8.70, 7.05, 4, -1.2, .12, **SG); signpost(k, 6.05, 5.85, 5, -.4, .12, **SG); signpost(k, 4.28, 4.28, 6, .3, .12, **SG); post_lamp(k, 6.28, 7.86, .19, None, -.9, 3); post_lamp(k, 5.42, 7.28, .18, None, .8, 2.5)
    # ---- Loading tower, trestle and conveyor ------------------------------------------------------------------------
    T = Part(k, 6.12, 6.96, 0.); a, b, z0, z1 = .135, .125, .06, .424
    for u in (-1, 1):
        for v in (-1, 1):
            T.box((u * a, v * b, (z0 + .80) / 2), (.011, .011, (.80 - z0) / 2), 'plank', tint=(.62, .5, .4), m=.3); k.box(T.at(u * a, v * b, .4), (.011, .011, .4), 'none', hit='solid'); k.stone(T.at(u * a, v * b, .085), (.022, .022, .02), 0, (.8, .8, .8))
        for v in (-1, 1): T.rod((u * a, v * b, .25), (u * a * .55, v * b, z1 - .02), .006, 'plank', None, 5, tint=WOOD) ; T.box((0, v * b, z1 - .012), (a + .02, .008, .010), 'plank', tint=(.6, .48, .38)); T.rod((-a, v * b, .50 + .02 * u), (a, v * b, .50 + .02 * u), .0028, 'rust', None, 5) if u > 0 else None
        T.box((u * a, 0, z1 - .012), (.008, b + .02, .010), 'plank', tint=(.6, .48, .38)); T.box((u * a, 0, .665), (.008, b + .02, .010), 'plank', tint=(.6, .48, .38))
    for i in range(15): T.box((-a + (i + .5) * 2 * a / 15, 0, z1 + .006), (a / 15 * .9, b + .012, .005), 'plank', r.uniform(-.02, .02), tint=np.array(WOOD) * r.uniform(.55, 1.))
    # Hopper on top with a pitched iron roof, a chute, a wheel house and its lamp.
    for v in (-1, 1): q = [(-a, v * b, .80), (a, v * b, .80), (a * .5, v * b * .45, .665), (-a * .5, v * b * .45, .665)]; T.sheet(q[::-v], 3, 2, 'iron', tint=(.6, .42, .32), m=.2); T.sheet([(c[0], c[1] * .985, c[2] + .002) for c in q[::v]], 1, 1, 'black'); T.box((0, v * b * .52, .905), (a + .035, b * .60, .003), 'iron', 0, -v * .5, tint=(.62, .38, .28), m=.2); T.box((0, v * b, .845), (a, .003, .008), 'plank', tint=WOOD)
    for u in (-1, 1): q = [(u * a, -b, .80), (u * a, b, .80), (u * a * .5, b * .45, .665), (u * a * .5, -b * .45, .665)]; T.sheet(q[::-u], 3, 2, 'iron', tint=(.6, .42, .32), m=.2); [T.rod((u * a, v * b, .78), (u * a, v * b, .875), .008, 'plank', None, 5, tint=WOOD) for v in (-1, 1)]; T.rod((u * a, -b, .87), (u * a, 0, .94), .006, 'plank', None, 5, tint=WOOD); T.rod((u * a, b, .87), (u * a, 0, .94), .006, 'plank', None, 5, tint=WOOD)
    k.box(T.at(0, 0, .74), (a, b, .07), 'none', hit='deck'); T.rod((0, 0, .665), (0, 0, .642), .035, 'rust', .028, 8); [T.rod((r.uniform(-.09, .09), r.uniform(-.08, .08), .77), (r.uniform(-.09, .09), r.uniform(-.08, .08), .82), .03, 'rockrod', .012, 7, tint=(1.2, 1., .75)) for _ in range(14)]
    sign(k, T.at(0, -b - .014, .725), .24, .05, 7, 0, 0, **SG); lantern(k, *T.at(-a + .03, -b * .5, .60), 3); lantern(k, *T.at(.02, 0, .33), 3); [T.rod((-a - .012, v, .05), (-a - .012, v, .70), .003, 'rust', None, 5) for v in (.05, .09)]
    k.bridge(TRESTLE, .095, 'plank'); P0, P1 = np.array(TRESTLE[1]), np.array(TRESTLE[3])
    for f in (.10, .60, .82):
        c = mix(P0, P1, f); wide = [k.rod((c[0] + .0, c[1] + v * .15, g(c[0], c[1] + v * .15) - .02), (c[0], c[1] + v * .075, c[2] - .016), .0085, 'bark', .007, 7, (.8, .65, .5), .2, 'solid') for v in (-1, 1)]; z = g(c[0], c[1]); [k.rod((c[0], c[1] - s * .12, mix(z, c[2], .18)), (c[0], c[1] + s * .09, mix(z, c[2], .85)), .0045, 'stick', None, 5, WOOD) for s in (-1, 1)] if f != .60 else k.rod((c[0], c[1] - .09, c[2] - .05), (c[0], c[1] + .09, c[2] - .05), .005, 'stick', None, 5, WOOD); k.rod((c[0], c[1] - .10, c[2] - .018), (c[0], c[1] + .10, c[2] - .018), .008, 'bark', None, 7, WOOD)
    # The belt: rubber on rollers in a steel frame, lying at 28 degrees.
    A, B = np.array(BELT[1]), np.array(BELT[2]); d = B - A; L = np.linalg.norm(d); u = d / L; o = np.array([-u[1], u[0], 0]); o /= np.linalg.norm(o); up = np.cross(u, o) * (1 if np.cross(u, o)[2] > 0 else -1); n = 26; V = [mix(A, B, i / n) + o * e * .082 + up * (.001 + .0022 * (i % 2) + .006 * (abs(e) > .9)) for i in range(n + 1) for e in (-1, -.8, 0, .8, 1)]; F = [t for i in range(n) for j in range(4) for a in (i * 5 + j,) for t in ([a, a + 5, a + 6], [a, a + 6, a + 1])]; F = F if np.cross(V[F[0][1]] - V[F[0][0]], V[F[0][2]] - V[F[0][0]])[2] > 0 else [q[::-1] for q in F]; k.put('black', V, F, [(0, 0)] * len(V), np.array([(2.2, 2.1, 2.) if (i // 5) % 2 else (1.5, 1.45, 1.4) for i in range(len(V))]))
    for s in (-1, 1): k.pipe([A + o * s * .092 - up * .008, B + o * s * .092 - up * .008], .006, 'yellow', 6, (.8, .75, .7)); k.pipe([A + o * s * .092 - up * .034, B + o * s * .092 - up * .034], .004, 'yellow', 6, (.7, .65, .6)); [k.rod(mix(A, B, f) + o * s * .092 - up * .008, mix(A, B, f + .05) + o * s * .092 - up * .034, .0025, 'yellow', None, 5, (.7, .65, .6)) for f in np.arange(.02, .95, .1)]
    for f in np.arange(.03, 1, .085): p = mix(A, B, f) - up * .012; k.rod(p - o * .088, p + o * .088, .007, 'steel', None, 8, (.5, .5, .5))
    for p in (A, B): k.rod(p - o * .09 - up * .012, p + o * .09 - up * .012, .014, 'steel', None, 10, (.45, .45, .45))
    for f in (.22, .55): p = mix(A, B, f); [k.rod((p[0] + e * .05, *(p + o * s * .092)[1:2], g(p[0], p[1]) - .02), p + o * s * .092 - up * .03, .005, 'rust', None, 6, hit='solid') for s in (-1, 1) for e in (-1, 1)]
    k.box(A + o * .125 - up * .02, (.028, .022, .02), 'green', tint=(1.6, 1.6, 1.6)); k.deckway(BELT, .085, .003, .002); logs = [(5.32, 6.90), (5.18, 6.90)]; [k.box((5.34 - i * .026, 6.90, g(5.34 - i * .026, 6.9) + .008), (.011, .1, .005), 'plank', r.uniform(-.03, .03), tint=np.array(WOOD) * r.uniform(.7, 1.1)) for i in range(5)]
    for f in np.linspace(.08, .9, 9): p = mix(A, B, f) + o * r.uniform(-.06, .06)
    # ---- Pit: digger, dumper, pump, wreck, blocks, derrick on the rim ---------------------------------------------------
    digger(k, 7.36, 5.78, -.178, .15, .35, 1.15); dumper(k, 6.95, 5.92, g(6.95, 5.92), 2.75, .0, 1., (1., .55, .3)); dumper(k, 6.40, 5.02, -.235, .7, 0, .95, (.7, .5, .5), False)
    k.box((6.22, 5.32, g(6.22, 5.32) + .03), (.03, .022, .025), 'green', .4, tint=(1.5, 1.5, 1.5), hit='solid'); k.rod((6.22, 5.30, g(6.22, 5.32) + .055), (6.22, 5.30, g(6.22, 5.32) + .085), .004, 'rust', None, 6); k.pipe([(6.24, 5.30, -.12), (6.34, 5.22, -.15), (6.42, 5.16, -.2)], .007, 'black', 7, (3, 3, 3)); k.pipe(curve([(6.20, 5.34, -.12), (6.02, 5.42, g(6.02, 5.42) + .01), (5.85, 5.48, g(5.85, 5.48) + .01), (5.62, 5.40, g(5.62, 5.40) + .01), (5.42, 5.45, g(5.42, 5.45) + .012)], 4), .007, 'black', 7, (3, 2.6, 2))
    blocks(k, 7.72, 4.72, g(7.72, 4.72), .3); blocks(k, 7.98, 6.72, surface(k, 7.98, 6.72), .9, 2, 2, 1); blocks(k, 5.62, 4.98, g(5.62, 4.98), .5, 3, 2, 2); blocks(k, 8.92, 6.62, .95, 1.57, 2, 1, 2, .038); blocks(k, 6.55, 4.72, g(6.55, 4.72), .2, 2, 1, 1); blocks(k, 5.6, 6.12, g(5.6, 6.12), 1.0, 2, 2, 2)
    D = np.array([8.91, 5.72, g(8.91, 5.72)]); mast = D + [0, 0, .62]; k.rod(D - [0, 0, .03], mast, .013, 'bark', .010, 9, (.85, .7, .55), .2, 'solid'); tip = D + [-.62, -.05, .55]; foot = D + [-.02, 0, .08]; k.rod(foot, tip, .010, 'bark', .007, 8, (.85, .7, .55), .2)
    for q in ((8.97, 5.30), (8.97, 6.14), (8.98, 5.72)): k.rod(mast, (*q, g(*q)), .0016, 'steel', None, 4)
    k.rod(mast, tip, .0018, 'steel', None, 4); k.rod(mast, mix(foot, tip, .55), .0016, 'steel', None, 4); k.rod(tip, tip - [0, 0, .16], .0014, 'black', None, 4); k.rod(tip - [0, .006, .0], tip + [0, .006, .0], .012, 'rust', None, 10); hook = tip - [0, 0, .16]; [k.rod(hook, hook + [a_, b_, -.05], .0011, 'steel', None, 4) for a_ in (-.035, .035) for b_ in (-.025, .025)]; k.box(hook - [0, 0, .075], (.042, .03, .025), 'stone', .4, 0, .04, (1.3, 1.1, .85), .3); k.rod(D + [-.05, -.045, .05], D + [-.05, .045, .05], .018, 'rope', None, 9); [k.box(D + [-.05, s * .05, .03], (.018, .004, .032), 'plank', tint=WOOD) for s in (-1, 1)]
    k.shack(8.86, 7.32, -PI / 2 + .2, .10, .08, .14, None, 'iron'); lantern(k, 8.76, 7.20, g(8.8, 7.25) + .13, 2)
    worklight(k, 7.02, 6.28, (7.7, 5.6, .0), .22); worklight(k, 8.62, 6.95, (8.2, 6.2, .3), .2); worklight(k, 6.28, 4.70, (6.9, 5.3, -.2), .2)
    # ---- Adit ----------------------------------------------------------------------------------------------------------------
    portal(k, 7.16, 7.5, .10, 0, .15, .185); [portal(k, x, y, g(x, y), a, .148, .168, l) for x, y, a, l in ((7.60, 7.46, -.3, False), (7.97, 7.21, -.85, True), (8.12, 6.74, -1.5, False))]; portal(k, 8.10, 6.28, .11, PI / 2, .15, .185); lantern(k, 7.52, 7.58, .22, 2.); lantern(k, 8.24, 6.5, .23, 2.)
    # ---- Tip in the west: log yard, tree stumps, tyres, a saw horse, an old boiler ----------------------------------------------
    logpile(k, 4.42, 5.35, 1.35, 6, .40, .021, 4); logpile(k, 4.28, 5.72, .2, 5, .3, .018, 3); logpile(k, 3.62, 4.55, 1.5, 4, .36, .024, 3); k.logs((3.86, 5.00, .182), (3.92, 5.60, .182), .017, .075, 5)
    p = Part(k, 4.62, 5.68, None, .3); [p.rod((u * .06, v * .035, 0), (u * .06, -v * .03, .085), .005, 'stick', None, 6, tint=WOOD) for u in (-1, 1) for v in (-1, 1)]; p.rod((-.13, 0, .078), (.13, 0, .078), .015, 'bark', None, 9, tint=(.9, .75, .55)); [p.rod((r.uniform(-.1, .1), r.uniform(-.07, .07), .006), (r.uniform(-.1, .1), r.uniform(-.07, .07), .008), .006, 'plank', None, 6, tint=(1.4, 1.15, .8)) for _ in range(9)]
    B_ = Part(k, 4.55, 7.02, None, .5); B_.rod((-.12, 0, .05), (.12, 0, .055), .052, 'rust', None, 14, tint=(1.2, 1, .9)); [B_.rod((a_, 0, .05), (a_ + .006, 0, .05), .055, 'rust', None, 14, tint=(.7, .7, .7)) for a_ in (-.12, -.04, .04, .115)]; B_.rod((.07, 0, .1), (.07, 0, .17), .014, 'rust', .017, 9); B_.rod((.122, 0, .05), (.13, 0, .05), .03, 'black', None, 10); k.box(B_.at(0, 0, .05), (.12, .045, .05), 'none', .5, hit='solid')
    for x, y, n in ((4.55, 6.62, 3), (4.62, 6.72, 1), (5.48, 5.72, 2)):
        for j in range(n): k.rod((x + .004 * j, y, g(x, y) + .003 + .024 * j), (x + .004 * j, y, g(x, y) + .025 + .024 * j), .043, 'black', None, 14, (1.6, 1.6, 1.6), hit='solid'); k.rod((x + .004 * j, y, g(x, y) + .0245 + .024 * j), (x + .004 * j, y, g(x, y) + .0256 + .024 * j), .022, 'black', None, 12, (.2, .2, .2))
    k.model('dead_tree_trunk_02', 3.66, 6.05, .34, .8, None, 1500); k.model('old_military_crate', 4.66, 5.22, .10, .4, None, 900); k.model('Barrel_01', 4.72, 7.3, .07, 0, None, 900, tint=(.5, .8, 1.3))
    for i, (x, y) in enumerate(((4.97, 4.16), (5.19, 4.10), (5.54, 4.01), (5.90, 3.95))): k.box((x, y, g(x, y) + .05), (.012, .16, .075), 'concrete_wall_008', .27, 0, r.uniform(-.03, .03), (.8, .78, .74), .4, 'solid')
    for i, (x, y) in enumerate(((5.13, 3.98), (5.35, 3.92), (5.70, 3.84))): k.box((x, y, g(x, y) + .05), (.17, .012, .075), 'concrete_wall_008', -.27, 0, 0, (.75, .73, .7), .4, 'solid')
    # ---- Fences and edge blocks on the haul road ------------------------------------------------------------------------------------------
    for line, d in ((HAUL, .16), (HAUL, -.16), (BENCH, .16)):
        E_ = offset(line, d)
        for i in range(1, len(E_) - 1, 2):
            x, y = E_[i][:2]; yaw = math.atan2(E_[i + 1][1] - E_[i - 1][1], E_[i + 1][0] - E_[i - 1][0])
            if g(x, y) > .15 and abs(g(x, y) - E_[i][2]) < .05 and min(k.off(x, y, l) for l in ((BENCH, ADIT, RIMWAY, TRESTLE, INCLINE) if line is HAUL else (HAUL, ADIT))) > .19 and r.random() < .7:
                if r.random() < .55: k.stone((x, y, g(x, y) + .010), (r.uniform(.016, .026), .012, .014), yaw, (1.1, .95, .78) if r.random() < .7 else (1.7, 1.7, 1.6), j=.14)
                else: k.rock(r.choice(MID), x, y, r.uniform(.05, .08), .03, None, (0, 0), (.86, .92, .92))
    fence(k, [(8.62, 6.5), (8.60, 7.0)], .06, .1); fence(k, [(5.42, 7.55), (5.50, 7.68)], .06, .07); fence(k, curve([(5.55, 6.72, 0), (5.85, 6.62, 0), (6.2, 6.62, 0), (6.5, 6.7, 0)]), .055, .09, skip=())
    # Cones, a cable drum, pallets, a barrow: what a working day leaves on the rim and the bench.
    for x, y in ((8.66, 6.32), (8.64, 6.12), (8.63, 5.92), (8.05, 4.36), (7.45, 4.36), (6.62, 4.52), (7.42, 7.24), (7.5, 7.3), (5.52, 6.70), (6.02, 6.42)): z = g(x, y); k.box((x, y, z + .002), (.014, .014, .002), 'black', r.uniform(0, 1), tint=(2, 2, 2)); k.rod((x, y, z + .004), (x, y, z + .018), .011, 'red', .0082, 9, (1.5, 1.2, 1.)); k.rod((x, y, z + .018), (x, y, z + .028), .0082, 'white', .0055, 9); k.rod((x, y, z + .028), (x, y, z + .042), .0055, 'red', .0018, 9, (1.5, 1.2, 1.))
    for x, y, yaw in ((8.94, 6.28, .3), (6.15, 4.72, 1.1)): p = Part(k, x, y, None, yaw); [p.rod((0, s * .024, .042), (0, s * .029, .042), .042, 'plank', None, 14, tint=(1., .8, .6), hit='solid') for s in (-1, 1)]; p.rod((0, -.024, .042), (0, .024, .042), .028, 'black', None, 12, tint=(2.4, 2.2, 2.))
    for x, y, yaw in ((8.93, 5.05, .2), (7.95, 4.02, .1), (5.42, 7.02, .5)): p = Part(k, x, y, None, yaw); [[p.box((0, -.036 + i * .018, .018 + j * .021), (.045, .007, .002), 'plank', r.uniform(-.04, .04), tint=np.array(WOOD) * r.uniform(.8, 1.4), m=.2) for i in range(5)] + [p.box((e, 0, .009 + j * .021), (.005, .043, .007), 'plank', tint=WOOD) for e in (-.038, 0, .038)] for j in range(3)]; k.box(p.at(0, 0, .03), (.045, .043, .03), 'none', yaw, hit='solid')
    # ---- Rocks -------------------------------------------------------------------------------------------------------------------------------
    st = k.w.steep.copy(); LAD = [(5.86, 8.2, 0), (5.9, 8.5, 0)]; ways = [(HAUL, .15), (ADIT, .16), (BENCH, .15), (YARD, .16), (INCLINE, .14), (TIP, .13), (RIMWAY, .15), (BELT, .13), ([(6.6, 7.5, 0), (6.6, 8.3, 0)], .17), (LAD, .12), ([(5.7, 7.6, 0), (7.1, 7.55, 0)], .13), ([(6.0, 7.32, 0), (6.05, 7.33, 0)], .1), ([(7.3, 5.75, 0), (7.45, 5.8, 0)], .15), ([(6.95, 5.92, 0), (6.96, 5.92, 0)], .12), ([(4.42, 5.2, 0), (4.4, 5.55, 0)], .16), ([(3.62, 4.4, 0), (3.62, 4.7, 0)], .12), ([(4.95, 4.2, 0), (5.8, 4.0, 0)], .16)]
    OCH = (.86, .92, .92); tone = lambda: np.array(OCH) * r.uniform(.85, 1.15)
    for n, x, y, s, t, rot in (('slab', 4.98, 5.42, .30, .14, .5), ('wedge', 7.02, 4.62, .30, .14, 1.), ('a', 7.18, 4.86, .26, .11, 2.), ('b', 6.86, 4.76, .25, .12, .4), ('dome', 3.68, 7.0, .36, .17, 1.), ('m0', 4.38, 6.86, .28, .13, 2.), ('m3', 3.62, 5.02, .27, .12, 0.), ('loaf', 3.72, 5.82, .28, .11, 4.), ('m4', 3.72, 7.72, .3, .14, 5.), ('a', 4.6, 7.5, .26, .13, .3), ('b', 7.58, 4.92, .26, .12, 3.), ('loaf', 5.85, 5.98, .26, .10, 1.), ('a', 8.92, 4.62, .28, .14, 1.), ('wedge', 7.42, 7.86, .30, .14, 2.2), ('long', 3.72, 4.05, .4, .14, .3), ('b', 7.35, 6.42, .25, .1, .7), ('m3', 4.75, 4.05, .26, .10, 1.7)): k.rock(n, x, y, s, t, rot, (r.uniform(-.2, .2), r.uniform(-.2, .2)), np.array(GREYED) * 1.05 if x < 5 else tone())
    keep = k.w.steep.copy(); block(k, ways, .15); k.w.steep[inside(k)] = 99; k.scatter(12, (5.5, 8.95, 3.95, 7.9), BIG, (.24, .32), (.09, .16), .9, tone(), (), 1.3); k.scatter(9, (3.55, 4.7, 3.95, 8.2), BIG, (.24, .33), (.10, .17), .9, np.array(GREYED), (), 1.3); k.w.steep[:] = keep
    block(k, ways, .02); k.w.steep[inside(k)] = 99
    # Obstacles left on the tip's own trail on purpose: low stones to crawl over.
    for q in TIP[6:-6:2]: x, y = q[0] + r.uniform(-.07, .07), q[1] + r.uniform(-.05, .05); k.rock(r.choice(['r0', 'r1', 'm2', 'm5']), x, y, r.uniform(.07, .11), r.uniform(.012, .026), None, (0, 0), np.array(GREYED)) if k.at('trunk', x, y) > .22 and not 4.95 < y < 5.65 else None
    for box_, n, kinds, size, top in (((6.7, 7.4, 4.4, 5.0), 40, MID, (.04, .12), (.012, .05)), ((3.5, 4.8, 3.9, 8.2), 90, MID, (.05, .16), (.015, .07)), ((5.4, 9, 3.9, 8.1), 150, MID, (.04, .13), (.012, .05)), ((6.6, 7.5, 4.3, 5.1), 110, SMALL, (.025, .06), (.008, .025)), ((3.5, 9, 3.8, 8.1), 560, SMALL, (.018, .05), (.005, .018))): k.scatter(n, box_, kinds, size, top, .72, (np.array(GREYED) if box_[1] < 5 else tone()), (), 1.3)
    # ---- Plants -------------------------------------------------------------------------------------------------------------------------------------
    for x, y, h in ((3.62, 6.62, .36), (3.55, 7.45, .42), (3.66, 7.95, .3), (4.52, 7.72, .26), (3.6, 5.4, .3), (4.62, 4.62, .24), (3.58, 4.22, .36), (8.93, 7.72, .34), (8.94, 4.9, .26), (6.25, 4.1, .28), (6.08, 3.98, .22), (7.3, 7.92, .24), (3.92, 4.12, .2), (5.42, 5.05, .2)): pine(k, x, y, h, hue=(.65, .9, .5))
    k.strew('dry_a', 34, (5.4, 9, 3.9, 8.1), (.045, .10), .12, (), steep=1.6); k.strew('dry_b', 34, (5.4, 9, 3.9, 8.1), (.045, .11), .12, (), steep=1.6); k.strew('fern_a', 20, (3.5, 4.9, 3.9, 8), (.05, .11), .1, (), on='moss'); k.strew('fern_b', 18, (3.5, 4.9, 3.9, 8), (.05, .10), .1, (), on='moss'); k.strew('moss', 80, (3.5, 6.5, 3.9, 8), (.015, .04), .06, (), on='moss'); k.strew('weed', 34, (3.6, 9, 3.9, 8), (.02, .045), .1, ()); k.strew('nettle', 20, (3.5, 5.6, 3.9, 8), (.06, .11), .1, ()); k.strew('peri', 16, (3.5, 5.6, 3.9, 8), (.04, .08), .1, ()); k.w.steep[:] = st
