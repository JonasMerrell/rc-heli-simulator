"""The start: a skid pad, a drift loop with curbs, and Kleinkies, a town of crooked little houses round it. Main street
runs west, a back lane behind it, and the upper town looks down on the loop from a terrace. A scaffold bridge crosses the
road; there is a workshop and a filling station to drive through, a boulder garden and a plank course to warm up on."""
import math
import frame as C
from frame import *
NAME, BOUNDS = 'town', (3, 9, 0, 3.8)
PADC = (5.3, 1.6, .95, 1.0)
LOOP = curve([(6.02, 1.12, 0), (6.45, .76, 0), (7.1, .56, 0), (7.8, .50, 0), (8.24, .78, 0), (8.27, 1.26, 0), (7.95, 1.58, 0), (7.62, 1.80, 0), (7.60, 2.12, 0), (7.80, 2.42, 0), (7.62, 2.72, 0), (7.1, 2.76, 0), (6.6, 2.50, 0), (6.24, 2.28, 0), (5.98, 2.12, 0)])
MAIN = [p for p in TRUNK['ring'] if 2.6 < p[0] < 4.45 and p[1] < 1.7]
LANE = curve([(2.7, 3.0, .04), (3.0, 3.0, .04), (3.6, 3.02, .03), (4.2, 2.95, .02), (4.75, 2.9, .012), (5.22, 2.95, 0)])
UPPER = curve([(5.2, 3.35, .0), (5.75, 3.46, .05), (6.4, 3.54, .17), (7.1, 3.55, .28), (7.9, 3.52, .32), (8.5, 3.34, .33), (8.70, 2.85, .33), (8.70, 2.1, .33), (8.70, 1.35, .33), (8.68, .85, .22), (8.52, .42, .07), (8.2, .34, .01), (7.8, .46, 0)])
STONES = curve([(5.25, 2.75, 0), (5.75, 2.86, .02), (6.25, 3.02, .05), (6.75, 3.14, .06), (7.25, 3.17, .05), (7.8, 3.14, .09), (8.2, 3.16, .2), (8.52, 3.22, .33)])
SCAFF = [(7.28, 3.60, .29), (7.28, 3.34, .295), (7.28, 2.36, .295), (7.02, 1.55, .012), (6.98, 1.42, .006)]
PLANKS = [(6.42, .24, .0), (6.10, .22, .10), (5.62, .20, .10), (5.42, .20, .055), (5.05, .20, .125), (4.72, .22, .005)]
GARAGE = curve([(4.16, 1.30, .01), (4.19, .92, .01), (4.09, .62, .012), (3.88, .53, .013), (3.7, .52, .014), (3.35, .54, .014), (3.12, .80, .014), (3.14, 1.2, .015), (3.4, 1.44, .02)])
FUEL = curve([(6.98, 1.42, .004), (6.86, 1.20, .004), (6.66, 1.24, .004), (6.55, 1.5, .004), (6.42, 1.72, .003), (6.12, 1.78, .0)])
HILL = curve([(4.55, 2.95, .015), (4.3, 3.16, .04), (3.92, 3.32, .09), (3.52, 3.29, .12), (3.26, 3.16, .075), (3.08, 3.02, .042)])
GAR = (3.70, .53, .30, .22)  # the workshop: middle and half sizes

def land(w):
    X, Y, n1, n2 = w.X, w.Y, w.n1, w.n2; h = .012 + .012 * n1 + .008 * n2
    # The upper town stands on made ground behind a wall; its edge turns the corner in the north-east.
    edge = np.minimum(np.maximum((X - 8.50) / .06, -9), 9); north = (Y - 3.33 - .05 * n1) / .10; ramp = smooth(5.5, 7.2, X); q = np.maximum(smooth(-.5, .5, edge) * smooth(.75, 1.2, Y), smooth(-.5, .5, north) * ramp); h = np.maximum(h, q * (.33 * np.where(Y > 3.2, .3 + .7 * ramp, 1) + .006 * n2))
    # A little hill with the clock tower, a bank along the front, mounds between the roads.
    h += .16 * np.exp(-(((X - 3.5) / .42) ** 2 + ((Y - 3.52) / .26) ** 2) ** 1.5) * (1 + .3 * n1); h += .05 * smooth(.16, .0, Y) * (1 + n2); h += .07 * np.exp(-((X - 8.02) / .12) ** 2 - ((Y - 2.24) / .22) ** 2) + .09 * np.exp(-(((X - 7.02) / .10) ** 2 + ((Y - 2.18) / .10) ** 2)) * 0
    b = smooth(.26, .1, np.abs(Y - 3.05 - .12 * np.sin(X * 2.2))) * smooth(5.6, 6., X) * smooth(8.4, 8., X); h += b * (.03 * n1 + .035 * n2 + .03 * noise(X * 5, Y * 5, 301)); w.h = np.maximum(h, 0)
    w.carve(UPPER, .13, .07, .004); w.carve(STONES, .12, .1, .012); w.carve(HILL, .13, .10, .006); w.carve(LANE, .15, .08, .004); w.carve(GARAGE, .13, .06, .003); w.carve([(6.5, .24, .0), (4.62, .22, .004)], .13, .07, .004); w.plate(GAR[0], GAR[1], GAR[2] + .02, GAR[3] + .02, .012, .04); w.plate(3.68, 2.12, .56, .36, .012, .05)
    w.pave_oval(6.72, 1.50, .43, .56, .0); w.pave(MAIN, .17); w.pave([(4.3, 1.38, .008), (4.6, 1.4, 0)], .17); w.pave(LOOP, .19); w.pave_oval(*PADC, 0.)
    road = w.road; near = np.min([w.near(p)[0] for p in (UPPER, LANE, STONES, HILL, GARAGE)], 0); lawn = smooth(.0, .035, road) * smooth(.10, .17, near); up = w.h > .2
    t = np.array([.36, .34, .31]) * (1 + .18 * n1 + .15 * n2)[..., None]; t = mix(t, np.array([.42, .36, .29]), smooth(-.1, .5, n1)[..., None] * .6); w.tint = np.where(up[..., None], np.array([.38, .36, .34]) * (1 + .12 * n2)[..., None], t)
    w.moss = np.clip(lawn * smooth(-.55, .05, n1 + .55 * n2 + .25 * noise(X * 2.6, Y * 2.6, 302)) * np.where(up, .75, 1), 0, .95); w.grav = np.clip(.85 * smooth(.16, .10, near) * (.7 + .4 * n1) + .5 * smooth(.05, .0, road) + .5 * smooth(.2, .6, -n1), 0, .9); w.sand = np.clip(.5 * smooth(.0, .5, n2 - .3 * n1) * (1 - w.moss), 0, .6); w.mud = np.clip(.5 * smooth(.16, .08, w.near(STONES)[0]) * smooth(-.2, .3, n1), 0, .6)
    w.sand *= smooth(0, .02, road)

TRAILS = {
    'loop': dict(p=[(5.4, 1.4, 0), *LOOP, (5.5, 1.9, 0)], w=.15), 'upper': dict(p=UPPER, w=.12), 'scaffold': dict(p=SCAFF, w=.09), 'stones': dict(p=STONES, w=.12), 'planks': dict(p=[(6.6, .27, 0), *PLANKS, (4.5, .25, .003)], w=.085), 'workshop': dict(p=GARAGE, w=.12), 'station': dict(p=FUEL, w=.12), 'lane': dict(p=[p for p in LANE if p[0] > 2.99], w=.13), 'chapel hill': dict(p=HILL, w=.11),
}
SHOTS = {
    'hall': ((5.1, -1.2, 1.5), (6.0, 2.0, .1), 66), 'start': ((5.3, 1.15, .24), (4.0, 1.5, .18), 66), 'main': ((4.5, 1.38, .16), (3.4, 1.62, .2), 62), 'loop': ((6.2, .95, .22), (8.2, 1.2, .16), 62), 'east': ((7.0, 1.5, .55), (8.7, 2.2, .35), 66), 'station': ((7.25, 1.0, .22), (6.55, 1.6, .12), 62), 'scaffold': ((6.3, 2.25, .20), (7.5, 2.9, .22), 64), 'stones': ((5.55, 2.72, .16), (7.0, 3.15, .08), 58), 'upper': ((8.62, 3.3, .52), (8.72, 1.5, .42), 62), 'planks': ((6.7, .16, .18), (5.0, .3, .06), 58), 'workshop': ((4.42, .72, .18), (3.6, .5, .13), 60), 'inside': ((3.93, .60, .16), (3.45, .45, .10), 84), 'lane': ((4.7, 2.8, .2), (3.3, 3.0, .22), 64), 'tower': ((4.35, 3.12, .26), (3.45, 3.5, .36), 66), 'west': ((4.9, .6, .9), (3.5, 2.0, .2), 62), 'roofs': ((8.9, .9, 1.1), (5.2, 2.2, 0), 66),
}

# ---- Building -------------------------------------------------------------------------------------------------
WARM, PANE, DARK = (1.9, 1.35, .62), (.9, 1.1, 1.1), (1.6, 1.6, 1.6)
def tyres(k, x, y, n=3, r=.034, tint=(1.5, 1.5, 1.5), z=None):
    z = k.ground(x, y) if z is None else z
    for j in range(n): a, b = k.rnd.normal(0, .003, 2); u = z + j * r * .56; c = tint if j % 2 == 0 or tint[0] == tint[1] else (1.5, 1.5, 1.5); k.rod((x + a, y + b, u), (x + a, y + b, u + r * .52), r, 'black' if c[0] == c[1] else 'red', None, 12, c, hit='solid'); k.rod((x + a, y + b, u + r * .53), (x + a, y + b, u + r * .545), r * .5, 'black', None, 10, (.15, .15, .15))
def car(k, x, y, yaw, tint, z=None, kind=0):
    """A parked toy car, 16 cm long, with bumpers, lamps, windows and hub caps."""
    from regions.mountain import Part
    p = Part(k, x, y, z, yaw); c = np.array(tint); L = .078; b = lambda *a, **o: p.box(*a, **o)
    b((0, 0, .030), (L, .034, .011), 'white', tint=c); b((.045, 0, .043), (.030, .032, .004), 'white', tint=c * 1.05); lo, hi = ((-.062, .022) if kind == 1 else (-.05, .018)); mid, half = (lo + hi) / 2, (hi - lo) / 2; b((mid, 0, .053), (half, .030, .013), 'blue', tint=(1.6, 2., 1.6)); b((mid, 0, .067), (half * .88, .029, .002), 'white', tint=c * .95); [b((q, v * .0302, .053), (.0022, .001, .013), 'white', tint=c * .8) for q in (lo + .003, mid, hi - .003) for v in (-1, 1)]
    for u in (-1, 1): b((u * (L + .002), 0, .024), (.003, .035, .004), 'steel', tint=(.8, .8, .8)); [p.rod((u * (L - .001), v * .024, .034), (u * (L + .002), v * .024, .034), .005, 'white' if u > 0 else 'red', None, 8) for v in (-1, 1)]; [p.wheel((u * .047, v * .033, .016), .016, .012, n=12) for v in (-1, 1)]
    if kind == 1: b((mid, 0, .073), (half * .8, .024, .002), 'plank'); [p.rod((mid - .02 + i * .013, -.02, .079), (mid - .02 + i * .013, .02, .079), .006, 'bark', None, 6) for i in range(3)]
    b((0, 0, .018), (.06, .03, .005), 'black'); k.box(p.at(0, 0, .034), (L, .035, .033), 'none', yaw, hit='solid')
def lamp(k, x, y, h=.30, z=None, watts=2.6, arm=0.):
    """A cast-iron street lamp."""
    from regions.mountain import lantern
    z = k.ground(x, y) if z is None else z; T = (1.6, 2.2, 1.7); k.rod((x, y, z - .01), (x, y, z + .03), .011, 'black', .007, 8, T); k.rod((x, y, z + .03), (x, y, z + h), .0042, 'black', .003, 7, T); k.rod((x, y, z + h * .55), (x, y, z + h * .56), .007, 'black', None, 8, T); c, s = math.cos(arm), math.sin(arm); k.pipe([(x, y, z + h - .01), (x + c * .02, y + s * .02, z + h + .012), (x + c * .045, y + s * .045, z + h + .004)], .0026, 'black', 5, T); lantern(k, x + c * .045, y + s * .045, z + h - .028, watts, .35)
def tree(k, x, y, h, z=None, hue=(.85, 1.05, .6)):
    z = k.ground(x, y) if z is None else z; k.rod((x, y, z - .02), (x + .01, y, z + h * .55), .011, 'bark', .007, 7, (.8, .7, .6), .15, 'solid', .004); [k.rod((x + .008, y, z + h * .45), (x + math.cos(a) * h * .2, y + math.sin(a) * h * .2, z + h * .7), .005, 'bark', .002, 5, (.8, .7, .6)) for a in (.3, 2.3, 4.4)]; k.crown(x, y, z + h * .78, h * .30, 11, hue)
def bench(k, x, y, yaw, z=None):
    from regions.mountain import Part
    p = Part(k, x, y, z, yaw); [p.box((0, v, .024), (.045, .0055, .0018), 'plank', tint=(1.1, .85, .6)) for v in (-.012, 0, .012)]; [p.box((0, .021, z_), (.045, .0018, .005), 'plank', .0, -.2, tint=(1.1, .85, .6)) for z_ in (.036, .049)]; [(p.box((u * .036, 0, .012), (.002, .014, .012), 'black', tint=DARK), p.box((u * .036, .020, .038), (.002, .002, .018), 'black', -.0, -.2, tint=DARK)) for u in (-1, 1)]
def walls(p, a, b, z0, z1, mat, tint, m, faces='xXyY', c=(0, 0)):
    """Upright walls round a box with level courses of brick (box turns a picture to a face's longer side)."""
    for f, q in (('y', ((-a, -b), (a, -b))), ('X', ((a, -b), (a, b))), ('Y', ((a, b), (-a, b))), ('x', ((-a, b), (-a, -b)))):
        if f in faces: (x0, y0), (x1, y1) = q; L = math.hypot(x1 - x0, y1 - y0); p.sheet([(c[0] + x0, c[1] + y0, z0), (c[0] + x1, c[1] + y1, z0), (c[0] + x1, c[1] + y1, z1), (c[0] + x0, c[1] + y0, z1)], max(1, round(L / .09)), max(1, round((z1 - z0) / .09)), mat, tint=tint, m=m)
def stall(k, x, y, yaw, tint, goods):
    """A market stall with a striped cloth and crates of fruit."""
    from regions.mountain import Part, WOOD
    p = Part(k, x, y, None, yaw); [p.rod((u * .062, v * .036, 0), (u * .062, v * .036, .105 + .02 * (v > 0)), .0028, 'plank', None, 5, tint=WOOD) for u in (-1, 1) for v in (-1, 1)]; p.box((0, 0, .042), (.064, .034, .003), 'plank', tint=WOOD, m=.2); p.box((0, -.034, .024), (.064, .002, .016), 'plank', tint=(.6, .5, .4), m=.2)
    for i in range(8): p.box((-.063 + i * .018, -.004, .118), (.009, .052, .0016), 'white', 0, .27, tint=np.array(tint) if i % 2 else (1.15, 1.12, 1.05)); p.box((-.063 + i * .018, -.055, .100), (.009, .0012, .007), 'white', tint=np.array(tint) if i % 2 else (1.15, 1.12, 1.05))
    for i, c in enumerate(goods): u = -.045 + i * .030; p.box((u, -.004, .050), (.013, .024, .005), 'plank', tint=(1.2, .95, .65), m=.1); [p.rod((u + k.rnd.uniform(-.009, .009), -.004 + k.rnd.uniform(-.018, .018), .053), (u, -.004 + k.rnd.uniform(-.018, .018), .060), .0048, 'white', .003, 6, tint=c) for _ in range(9)]
    k.box(p.at(0, 0, .06), (.064, .036, .06), 'none', yaw, hit='solid')
def house(k, x, y, yaw, w, d, h, floors, cols, wall='beige_wall_001', tint=(1, .95, .85), roof='gable', tiles='clay_roof_tiles_02', rtint=(1, 1, 1), sign=None, door=0, shutters=None, awning=None, z=None, lit=.45, back=True, balcony=False, gable=None, sw=.8):
    """A small town house, w wide, d deep, h to the eaves; its front looks along -y before it is turned.
    Rows of windows with sills and shutters on every floor, a door, shop window, sign, awning, gutters, chimney."""
    from regions.mountain import Part, sign as board
    r = k.rnd; z = k.ground(x, y) if z is None else z; p = Part(k, x, y, z, yaw); W, D_ = w / 2, d / 2; T = np.array(tint); TR = np.array((1.25, 1.2, 1.1)) if r.random() < .6 else np.array((.45, .35, .28))
    M_ = .15 if 'brick' in wall else .42; walls(p, W, D_, 0, h, wall, T, M_); k.box(p.at(0, 0, h / 2), (W, D_, h / 2), 'none', yaw, hit='solid'); p.box((0, 0, .012), (W + .004, D_ + .004, .016), 'concrete_wall_008', tint=(.7, .68, .66), m=.4); fh = h / floors
    def window(u, v, a, b, side=1, rot=0):
        P = (lambda q, e, s: (q, -side * (D_ + e), s)) if not rot else (lambda q, e, s: (rot * (W + e), q, s)); S_ = (lambda a_, e, b_: (a_, e, b_)) if not rot else (lambda a_, e, b_: (e, a_, b_)); on = r.random() < lit
        p.box(P(u, .0006, v), S_(a, .0012, b), 'white' if on else 'blue', tint=np.array(WARM) * r.uniform(.6, 1.1) if on else np.array(PANE) * r.uniform(.6, 1.2)); [p.box(P(u + s * a, .002, v), S_(.0028, .0035, b + .003), 'white', tint=TR) for s in (-1, 1)]; [p.box(P(u, .002, v + s * b), S_(a + .003, .0035, .0028), 'white', tint=TR) for s in (-1, 1)]; p.box(P(u, .002, v), S_(.0014, .0022, b), 'white', tint=TR); p.box(P(u, .002, v + b * .25), S_(a, .0022, .0014), 'white', tint=TR); p.box(P(u, .005, v - b - .004), S_(a + .007, .007, .0022), 'concrete_wall_008', tint=(.95, .92, .88), m=.3)
        if shutters is not None and a < .03: [p.box(P(u + s * (a * 1.62 + .003), .0025, v), S_(a * .58, .0025, b + .003), 'plank', tint=np.array(shutters) * r.uniform(.85, 1.1), m=.2) for s in (-1, 1) if r.random() < .95]
        return P
    step = w / cols
    for f in range(floors):
        for c in range(cols):
            u = -W + (c + .5) * step; v = f * fh + fh * .56
            if f == 0:
                if c == door: p.box((u, -D_ - .001, .042), (.020, .003, .042), 'plank', tint=np.array(shutters if shutters is not None else (.7, .45, .3)) * .9, m=.2); p.box((u, -D_ - .002, .088), (.024, .005, .003), 'white', tint=TR); [p.box((u + s * .022, -D_ - .002, .043), (.003, .005, .043), 'white', tint=TR) for s in (-1, 1)]; p.box((u, -D_ - .0045, .065), (.012, .001, .012), 'white', tint=np.array(WARM) * .8); p.rod((u + .013, -D_ - .004, .04), (u + .013, -D_ - .009, .04), .002, 'steel', None, 6); p.box((u, -D_ - .016, .007), (.028, .014, .007), 'concrete_wall_008', tint=(.9, .88, .85), m=.3)
                elif sign is not None: window(u, .052, step * .40, .032)
                else: window(u, v, min(.024, step * .30), min(.030, fh * .3))
            else:
                P = window(u, v, min(.021, step * .28), min(.030, fh * .3))
                if r.random() < .35 and not balcony: p.box((u, -D_ - .012, v - fh * .3 - .008), (min(.022, step * .3), .008, .006), 'plank', tint=(.7, .5, .35), m=.2); [k.plant('moss' if q % 2 else 'peri', *p.at(u + (q - 1) * .014, -D_ - .012, 0)[:2], .022, p.at(0, 0, v - fh * .3 - .004)[2], .3, (1.1, 1., .8)) for q in range(3)]
            if back and r.random() < .75: window(u, v, min(.02, step * .26), min(.026, fh * .28), -1)
        for s in (-1, 1):
            if back: [window(q * D_ * .45, f * fh + fh * .56, .018, min(.026, fh * .28), 1, s) for q in ((-1, 1) if d > .24 else (0,)) if r.random() < .7]
        if f and wall != 'plank': p.box((0, 0, f * fh), (W + .004, D_ + .004, .003), 'concrete_wall_008', tint=T * .85 + .1, m=.4)
    if awning is not None:
        n = max(6, int(w * .8 / .022)); q = w * .82 / n; [p.box((-w * .41 + (i + .5) * q, -D_ - .032, .108), (q / 2, .034, .0016), 'white', 0, .42, tint=np.array(awning) if i % 2 else (1.15, 1.12, 1.05)) for i in range(n)]; [p.box((-w * .41 + (i + .5) * q, -D_ - .063, .090), (q / 2, .0012, .006), 'white', tint=np.array(awning) if i % 2 else (1.15, 1.12, 1.05)) for i in range(n)]; [p.rod((s * w * .39, -D_, .078), (s * w * .39, -D_ - .06, .094), .0014, 'steel', None, 4) for s in (-1, 1)]
    if sign is not None: board(k, p.at(0, -D_ - .008, fh + (.012 if awning is None else .018)), w * sw, min(.046, w * sw * .25), sign, yaw, r.uniform(-.015, .015), 'paint:town_signs', 8, 2)
    if balcony: v = fh * 1.05; p.box((0, -D_ - .03, v), (W * .62, .032, .004), 'plank', tint=(.8, .65, .5), m=.3); [p.rod((q, -D_ - .058, v), (q, -D_ - .058, v + .036), .0014, 'black', None, 4, tint=DARK) for q in np.linspace(-W * .6, W * .6, 14)]; p.rod((-W * .62, -D_ - .058, v + .037), (W * .62, -D_ - .058, v + .037), .0022, 'plank', None, 5); [p.rod((s * W * .5, -D_, v - .035), (s * W * .5, -D_ - .055, v - .004), .003, 'plank', None, 5) for s in (-1, 1)]
    # Roof
    if roof == 'gable' or roof == 'front':
        turn = roof == 'front'; a, b = (D_, W) if turn else (W, D_); up = b * (gable or .85); sl = math.atan2(up, b); L_ = (b + .02) / math.cos(sl)
        for s in (-1, 1):
            c = (0, s * (b + .02) / 2, h + up / 2 - .006); q = Part(k, *p.at(0, 0, 0), yaw + (PI / 2 if turn else 0)); q.box(c, (a + .016, L_ / 2, .005), tiles, 0, -s * sl, tint=np.array(rtint), m=.19, grid=.09)
            tri = [(s * a, -b, h), (s * a, b, h), (s * a, 0, h + up)]; V = [q.at(*e) for e in tri]; k.put(wall, V, [[0, 1, 2]] if s > 0 else [[0, 2, 1]], [(-b / M_, 0), (b / M_, 0), (0, up / M_)], T); q.box((s * (a + .0165), 0, h + up - .003), (.002, .012, .004), 'plank', tint=TR); [q.box((s * (a + .016), e * (b + .02) / 2, h + up / 2 - .004), (.0025, L_ / 2, .006), 'plank', 0, -e * sl, tint=(.6, .5, .42), m=.3) for e in (-1, 1)]
            q.rod((-a - .012, s * (b + .024), h - .006), (a + .012, s * (b + .024), h - .009), .0045, 'steel', None, 6, tint=(.55, .5, .45)); q.box((s * a, 0, h + up * .42), (.002, .010, .014), 'white', tint=WARM if r.random() < .5 else (.2, .22, .25))
        q.rod((-a - .016, 0, h + up + .002), (a + .016, 0, h + up + .002), .006, tiles, None, 7, tint=np.array(rtint) * .85); k.box(q.at(0, 0, h + up * .33), (a, b * .66, up * .33), 'none', yaw + (PI / 2 if turn else 0), hit='solid')
        cx, cy = r.uniform(-.5, .5) * a, r.choice([-1, 1]) * b * .4; q.box((cx, cy, h + up * .85), (.014, .014, .045), 'red_brick_03', tint=(.9, .85, .8), m=.12); q.box((cx, cy, h + up * .85 + .046), (.017, .017, .004), 'concrete_wall_008'); q.rod((cx, cy, h + up * .85 + .05), (cx, cy, h + up * .85 + .066), .006, 'clay_roof_tiles_02', .005, 7)
        if not turn and w > .24: e = -b * .52; [(q.box((s * w * .22, e, h + up * .55), (.022, .026, .022), wall, tint=T, m=.4), q.box((s * w * .22, e - .027, h + up * .55 + .002), (.015, .001, .014), 'white', tint=WARM if r.random() < .5 else (.2, .22, .25)), q.box((s * w * .22 - .013, e, h + up * .55 + .031), (.0185, .034, .003), tiles, 0, 0, -.62, tint=np.array(rtint) * .95, m=.3), q.box((s * w * .22 + .013, e, h + up * .55 + .031), (.0185, .034, .003), tiles, 0, 0, .62, tint=np.array(rtint) * .95, m=.3)) for s in (-1, 1)]
    else:
        p.box((0, 0, h + .001), (W, D_, .002), 'concrete_wall_008', tint=(.55, .54, .52), m=.4); [p.box((0, s * (D_ - .003), h + .016), (W + .005, .008, .018), wall, tint=T * .95, m=.42) for s in (-1, 1)]; [p.box((s * (W - .003), 0, h + .016), (.008, D_, .018), wall, tint=T * .95, m=.42) for s in (-1, 1)]; [p.box((0, s * (D_ - .003), h + .036), (W + .010, .012, .003), 'concrete_wall_008', tint=(.9, .88, .84), m=.4) for s in (-1, 1)]; [p.box((s * (W - .003), 0, h + .036), (.012, D_, .003), 'concrete_wall_008', tint=(.9, .88, .84), m=.4) for s in (-1, 1)]
        p.box((W * .4, D_ * .2, h + .016), (.026, .020, .014), 'steel', tint=(.7, .7, .7)); p.rod((W * .4, D_ * .2, h + .03), (W * .4, D_ * .2, h + .032), .013, 'black', None, 10); p.rod((-W * .55, D_ * .3, h), (-W * .55, D_ * .3, h + .05), .006, 'rust', None, 7); p.rod((-W * .55, D_ * .3, h + .05), (-W * .55, D_ * .3, h + .058), .010, 'rust', .003, 7); p.rod((W * .8, -D_ * .5, h), (W * .8, -D_ * .5, h + .12), .0014, 'steel', None, 4); [p.rod((W * .8 - e, -D_ * .5, h + s), (W * .8 + e, -D_ * .5, h + s), .001, 'steel', None, 4) for s, e in ((.115, .02), (.10, .026), (.085, .018))]
        if roof == 'tank': [p.rod((-W * .1 + a * .032, D_ * .1 + b * .032, h), (-W * .1 + a * .028, D_ * .1 + b * .028, h + .06), .003, 'plank', None, 5) for a in (-1, 1) for b in (-1, 1)]; p.rod((-W * .1, D_ * .1, h + .06), (-W * .1, D_ * .1, h + .13), .042, 'plank', None, 14, tint=(.8, .65, .5)); [p.rod((-W * .1, D_ * .1, h + e), (-W * .1, D_ * .1, h + e + .003), .0435, 'rust', None, 14) for e in (.072, .095, .118)]; p.rod((-W * .1, D_ * .1, h + .13), (-W * .1, D_ * .1, h + .168), .047, 'iron', .004, 12, tint=(.6, .4, .3))
    s = r.choice([-1, 1]); p.rod((s * (W - .006), -D_ - .006, .01), (s * (W - .006), -D_ - .006, h - .004), .003, 'steel', None, 5, tint=(.55, .5, .45))

def build(k):
    from regions.mountain import Part, lantern, sign, signpost, fence, offset, pine, block, WOOD, GREYED
    g, r = k.ground, k.rnd; SG = dict(paint='paint:town_signs', rows=8, cols=2); BRICK, PLAS, TILE, SLATE = 'red_brick_03', 'beige_wall_001', 'clay_roof_tiles_02', 'grey_roof_tiles_02'
    # ---- Roads ------------------------------------------------------------------------------------------------------
    k.pad(*PADC, 0., 'paint:town_pad'); k.pad(6.72, 1.50, .43, .56, -.001, 'plain'); k.road([(p[0], p[1], p[2]) for p in MAIN if p[0] > 3.0], .165, 'road', .0055); n = len(LOOP); bits = ((1, 13, 'road'), (13, 21, 'road'), (21, 29, 'road'), (29, 36, 'road'), (36, 58, 'road'), (58, n - 3, 'road')); k.road(LOOP[2:n - 2], .19, 'road', .0055)
    # Curbs: red and white blocks on the inside of bends, low enough to run over; tyres outside.
    for a, b, s in ((4, 14, -1), (24, 44, 1), (50, 66, -1), (68, 80, 1), (80, 92, 1), (98, 109, 1)):
        for d in (s,):
            q = np.array(offset(LOOP, d * .205)[a:b]); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q[:, :2], axis=0), axis=1))]
            for i, e in enumerate(np.arange(.02, L[-1], .04)): x, y = np.interp(e, L, q[:, 0]), np.interp(e, L, q[:, 1]); x2, y2 = np.interp(e + .01, L, q[:, 0]), np.interp(e + .01, L, q[:, 1]); k.box((x, y, .004), (.0195, .014, .007), 'white' if i % 2 else 'red', math.atan2(y2 - y, x2 - x), 0, 0, (1.05, 1.03, .98) if i % 2 else (1.15, 1., 1.), hit='solid')
    for line, a, b, s in ((LOOP, 20, 42, -.27), (LOOP, 74, 92, -.27)):
        for i, q in enumerate(offset(line, s)[a:b:1]):
            if i % 1 == 0 and g(q[0], q[1]) < .1 and not (q[1] < .40 and q[0] > 7.9) and k.off(q[0], q[1], [p[:3] for p in UPPER]) > .15: tyres(k, q[0], q[1], 1 + (i % 3 > 0), .030, (1.2, .9, .9) if i % 4 < 2 else (1.5, 1.5, 1.5))
    # Start gantry over Main Street.
    for s in (-1, 1): y = 1.40 + s * .215; k.box((4.38, y, .15), (.008, .008, .16), 'steel', tint=(.7, .7, .7), hit='solid'); [k.rod((4.38, y, .02 + i * .05), (4.38 + .0, y - s * .02, .045 + i * .05), .002, 'steel', None, 4) for i in range(5)]; tyres(k, 4.38, y + s * .05, 3, .03, (1.2, .9, .9)) if s > 0 else None
    k.box((4.38, 1.40, .315), (.006, .235, .030), 'black'); sign(k, (4.389, 1.40, .315), .43, .054, 0, PI / 2, 0, **SG); sign(k, (4.371, 1.40, .315), .43, .054, 0, -PI / 2, 0, **SG); k.box((4.38, 1.40, .31), (.01, .23, .03), 'none', hit='deck'); [k.rod((4.39, 1.40 + e, .278), (4.398, 1.40 + e, .278), .008, 'fairy_r' if abs(e) > .05 else 'bulb', None, 8) for e in (-.12, -.06, 0, .06, .12)]
    # ---- Main Street: a crooked row, and the lane behind it ---------------------------------------------------------------
    for x0, x1 in ((3.02, 4.26),): k.box(((x0 + x1) / 2, 1.735, .014), ((x1 - x0) / 2, .055, .008), 'concrete_pavers_03', tint=(.8, .78, .75), m=.35, hit='solid', grid=.12); k.box(((x0 + x1) / 2, 1.676, .014), ((x1 - x0) / 2, .005, .010), 'concrete_wall_008', tint=(1, .98, .95), m=.3)
    house(k, 3.16, 1.94, .03, .24, .28, .30, 3, 3, PLAS, (1.05, .72, .48), 'front', TILE, sign=5, door=0, shutters=(.45, .8, .5), awning=(1.1, .25, .2), z=.012)
    house(k, 3.425, 1.95, -.02, .26, .30, .23, 2, 3, BRICK, (1, .95, .9), 'gable', SLATE, sign=4, door=2, awning=(.3, .75, .5), z=.012, shutters=(1.3, 1.25, 1.1))
    house(k, 3.69, 1.945, .015, .23, .28, .40, 4, 3, PLAS, (.75, .95, .95), 'flat', sign=7, door=0, z=.012, shutters=(.9, .5, .3))
    house(k, 3.955, 1.955, -.03, .27, .30, .27, 2, 3, PLAS, (1.15, 1.05, .8), 'gable', TILE, rtint=(.8, .75, .75), sign=3, door=1, z=.012, lit=.7)
    house(k, 4.20, 1.93, .05, .19, .25, .33, 3, 2, BRICK, (.85, .6, .5), 'front', SLATE, sign=8, door=1, z=.012, shutters=(.4, .5, .8), awning=(1.1, .8, .2))
    house(k, 3.20, 2.36, PI + .02, .28, .26, .22, 2, 3, PLAS, (.95, .85, .62), 'gable', TILE, door=1, z=.012, shutters=(.5, .3, .2), sign=9, awning=(1.1, .3, .25))
    house(k, 3.50, 2.35, PI - .04, .25, .24, .31, 3, 3, PLAS, (1.1, .62, .55), 'gable', SLATE, door=2, z=.012, shutters=(1.2, 1.15, 1.), balcony=True)
    house(k, 3.79, 2.36, PI + .03, .27, .26, .20, 2, 3, BRICK, (1.05, 1., .95), 'tank', door=0, z=.012, sign=11)
    house(k, 4.09, 2.33, PI - .02, .25, .22, .27, 3, 3, PLAS, (.72, .85, .62), 'front', TILE, door=1, z=.012, shutters=(.8, .45, .25))
    for i, (x, y) in enumerate(((3.30, 2.16), (3.62, 2.15), (3.95, 2.15))): k.box((x, y, .045), (.10, .003, .035), 'plank', r.uniform(-.1, .1), tint=np.array(WOOD) * r.uniform(.7, 1.)); k.pipe([(x - .09, y - .03, .16), (x, y - .028, .15), (x + .09, y - .03, .16)], .0008, 'rope', 4); [k.box((x - .06 + j * .032, y - .03, .137), (.011, .001, .015), 'white', 0, 0, r.uniform(-.1, .1), tint=((1.1, .4, .3), (1.2, 1.2, 1.1), (.4, .7, 1.1), (1.1, .9, .3))[(i + j) % 4]) for j in range(4)]
    for x in (3.12, 3.62, 4.10): lamp(k, x, 1.715, .24, .022, 2.6, -PI / 2)
    for x, y in ((3.42, 2.80), (4.02, 2.76)): lamp(k, x, y, .22, None, 2.2, PI / 2)
    for (x, y, z), (x2, y2, z2), n in (((3.30, 1.80, .25), (3.36, 1.02, .20), 9), ((3.82, 1.80, .30), (3.76, .78, .27), 9), ((3.34, 2.49, .24), (3.42, 3.3, .42), 9)):
        q = [(mix(x, x2, t), mix(y, y2, t), mix(z, z2, t) - .035 * math.sin(PI * t)) for t in np.linspace(0, 1, n)]; k.pipe(q, .0009, 'black', 4); [k.bulb(np.array(p) - [0, 0, .006], .0042, 'bulb' if i % 3 else ('fairy_r' if i % 2 else 'fairy_b')) for i, p in enumerate(q[1:-1])]
    for x, y, a in ((3.30, 1.708, 0), (3.90, 1.706, 0)): bench(k, x, y, a + PI, .022)
    for x in (3.48, 3.78, 4.0): k.box((x, 1.705, .032), (.014, .012, .010), 'concrete_wall_008', tint=(.8, .75, .7), m=.2); k.plant('peri', x, 1.705, .035, .038, .1, (1.1, 1, .9)); k.plant('moss', x, 1.705, .024, .036)
    for x, y in ((3.55, 1.695), (3.585, 1.70)): k.rod((x, y, .022), (x, y, .042), .010, 'steel', None, 8, (.9, .9, .9)); k.rod((x, y, .042), (x, y, .043), .016, 'white', None, 12, (1.1, .5, .4))
    # ---- Workshop: brick walls, doors at both ends, saw-tooth roof, all its tools inside --------------------------------------------
    X_, Y_, A, B = GAR; G = Part(k, X_, Y_, .012); H = .235
    for s in (-1, 1):
        for u in (-1, 1): (walls(G, .010, (B - .14) / 2, 0, H, BRICK, (.95, .9, .85), .16, c=(s * A, u * (B + .14) / 2)), k.box(G.at(s * A, u * (B + .14) / 2, H / 2), (.010, (B - .14) / 2, H / 2), 'none', hit='solid'))
        G.box((s * A, 0, H - .018), (.010, .142, .018), 'concrete_wall_008', tint=(.7, .68, .65), m=.3); G.box((s * (A + .006), 0, H - .045), (.004, .137, .012), 'iron', tint=(.6, .75, .9), m=.2)
        walls(G, A, .008, 0, H, BRICK, (.95, .9, .85), .16, c=(0, s * B)); k.box(G.at(0, s * B, H / 2), (A, .008, H / 2), 'none', hit='solid')
        for e in (-.2, -.07, .07, .2):
            for q in (-1, 1): G.box((e, s * B + q * .0085, .135), (.036, .0012, .032), 'white' if e > 0 else 'blue', tint=np.array(WARM) * .5 if e > 0 else PANE); [G.box((e + j * .018, s * B + q * .010, .135), (.0012, .0015, .032), 'black', tint=DARK) for j in (-2, -1, 0, 1, 2)]; [G.box((e, s * B + q * .010, .135 + j * .021), (.036, .0015, .0012), 'black', tint=DARK) for j in (-1.5, 0, 1.5)]
    for i in range(4): u = -A + (i + .5) * A / 2; a = A / 4; sl = math.atan2(.055, a * 2); G.box((u, 0, H + .029), (a / math.cos(sl), B + .012, .003), 'iron', 0, 0, -sl, tint=(.62, .60, .58), m=.25); G.box((u + a, 0, H + .028), (.002, B, .026), 'blue', tint=PANE); [G.box((u + a + .001, e, H + .028), (.0025, .002, .027), 'white') for e in np.linspace(-B, B, 7)]; [k.put(BRICK, [G.at(u - a, s * B, H), G.at(u + a, s * B, H), G.at(u + a, s * B, H + .054)], [[0, 1, 2], [2, 1, 0]], [(0, 0), (.4, 0), (.4, .15)], (.9, .85, .8)) for s in (-1, 1)]
    k.box((X_, Y_, .012 + H + .012), (A, B, .014), 'none', hit='deck'); sign(k, (X_, Y_ + B + .014, .012 + H - .022), .42, .056, 1, PI, 0, **SG); sign(k, (X_ + A + .012, Y_, .012 + H + .03), .30, .042, 1, PI / 2, 0, **SG)
    G.box((0, 0, .001), (A, B, .002), 'concrete_wall_008', tint=(.5, .5, .5), m=.5); [G.box((e, 0, .0035), (.004, .10, .0005), 'yellow') for e in (-.18, .18)]
    for s in (-1, 1): G.box((-.08, s * .125, .09), (.012, .010, .09), 'blue', tint=(1.5, 1.6, 1.7), hit='solid')
    G.box((-.08, 0, .197), (.010, .135, .006), 'blue', tint=(1.5, 1.6, 1.7))
    k.model('metal_tool_chest', X_ + .10, Y_ - .185, .085, PI, .014, 1200); k.model('worn_metal_rack', X_ - .16, Y_ - .19, .13, PI, .014, 1200); tyres(k, X_ + .22, Y_ + .18, 4, .026, z=.014); tyres(k, X_ + .16, Y_ + .185, 2, .026, z=.014); k.model('Barrel_01', X_ + .24, Y_ - .185, .06, 0, .014, 900); G.box((-.02, .188, .036), (.07, .02, .003), 'plank', tint=WOOD); [G.box((-.02 + s * .06, .188, .018), (.003, .016, .018), 'steel', tint=(.6, .6, .6)) for s in (-1, 1)]; G.box((-.02, .206, .085), (.075, .002, .03), 'plank', tint=(.9, .75, .55)); [G.rod((-.08 + i * .018, .203, .075), (-.08 + i * .018 + r.uniform(-.004, .004), .203, .102), .0016, 'steel', None, 4) for i in range(8)]; G.box((-.05, .185, .044), (.012, .010, .006), 'red'); G.box((.0, .19, .046), (.008, .008, .008), 'steel')
    for e in (-.14, .12): k.rod((X_ + e, Y_, .236), (X_ + e, Y_, .218), .001, 'black', None, 4); k.rod((X_ + e, Y_, .218), (X_ + e, Y_, .206), .006, 'green', .020, 9, (1.5, 1.5, 1.5)); k.bulb((X_ + e, Y_, .205), .006); k.light((X_ + e, Y_, .20), (X_ + e, Y_, 0), 2.2, (1, .82, .58), 2.7)
    stall(k, 3.42, 1.14, PI, (1.1, .3, .25), ((1.2, .3, .1), (1.2, .7, .1), (.5, .9, .2), (.9, .2, .4))); stall(k, 3.62, 1.13, PI + .06, (.3, .55, 1.), ((1.1, .9, .3), (.6, .35, .2), (1.2, .5, .2), (.4, .8, .3))); stall(k, 3.82, 1.13, PI - .04, (.4, .85, .45), ((1.1, .6, .7), (1.1, 1.1, 1), (.8, .3, .8), (1.2, 1., .2))); lamp(k, 3.94, 1.12, .24, None, 2.4, PI / 2); lamp(k, 3.30, 1.16, .24, None, 2.4, PI / 2)
    k.box((3.62, 1.12, .010), (.36, .06, .008), 'concrete_pavers_03', tint=(.8, .78, .75), m=.35, hit='solid', grid=.12); k.box((8.822, 1.95, .334), (.028, .95, .006), 'concrete_pavers_03', tint=(.8, .78, .75), m=.35, hit='solid', grid=.12)
    tyres(k, 4.06, .24, 5, .03); tyres(k, 4.13, .27, 3, .03); car(k, 3.55, .95, .05, (.9, .35, .2)); car(k, 3.80, .94, PI - .06, (.45, .75, .9), kind=1); fence(k, [(3.05, .08), (4.4, .08)], .05, .06, z=None); k.model('wooden_crate_02', 3.30, .20, .07, .4, None, 700); k.model('Barrel_01', 3.20, .24, .06, 1., None, 900, tint=(.5, .8, 1.3))
    # ---- Filling station in the infield ---------------------------------------------------------------------------------------------
    F = Part(k, 6.60, 1.50, .003, .12)
    for v in (-1, 1): F.box((0, v * .17, .11), (.008, .008, .11), 'steel', tint=(1.3, 1.2, 1.1), hit='solid')
    F.box((0, 0, .228), (.17, .24, .010), 'white', tint=(1.1, 1.05, .95), grid=.09); [F.box((0, v * .241, .228), (.171, .0015, .012), 'red') for v in (-1, 1)]; [F.box((v * .171, 0, .228), (.0015, .242, .012), 'red') for v in (-1, 1)]; F.box((0, 0, .216), (.16, .23, .002), 'steel', tint=(.6, .6, .6)); k.box(F.at(0, 0, .228), (.17, .24, .012), 'none', .12, hit='deck'); [(F.box((e, q, .2125), (.03, .008, .0015), 'lamp')) for e in (-.09, .09) for q in (-.12, .12)]; [k.light(F.at(e, 0, .20), F.at(e, 0, 0), 2., (1, .92, .8), 2.7) for e in (-.09, .09)]
    sign(k, F.at(.174, 0, .262), .30, .044, 2, PI / 2 + .12, 0, **SG); sign(k, F.at(0, -.244, .262), .26, .044, 2, .12, 0, **SG)
    for v in (-1, 1):
        F.box((0, v * .17, .008), (.03, .045, .008), 'concrete_wall_008', tint=(.9, .88, .85), m=.3, hit='solid'); q = v * .195; F.box((0, q, .046), (.013, .010, .031), 'red', tint=(1.2, 1.2, 1.2)); [F.box((s * .0135, q, .060), (.0005, .007, .008), 'white', tint=WARM) for s in (-1, 1)]; F.box((0, q, .080), (.014, .011, .003), 'white'); F.rod((0, q, .083), (0, q, .096), .010, 'white', .009, 10, tint=WARM); [F.pipe([(s * .014, q + .006, .058), (s * .024, q + .010, .035), (s * .018, q + .010, .024), (s * .014, q + .009, .046)], .0014, 'black', 4) for s in (-1, 1)]
    k.model('Barrel_01', 6.38, 1.18, .055, 0, .003, 900, tint=(.5, .8, 1.3)); tyres(k, 6.42, 2.06, 3, .03, (1.2, .9, .9), .0); tyres(k, 7.12, 1.12, 2, .03, (1.2, .9, .9), 0.); car(k, 6.90, 1.93, .4, (1.1, .95, .3), 0.004); car(k, 6.72, 1.98, .35, (.4, .7, .5), .004, 1)
    # ---- Upper town on its terrace: arcaded wall, a row of tall fronts, railing --------------------------------------------------------
    for y in np.arange(1.0, 3.06, .125): k.stone((8.487, y, .15), (.024, .062, .16), 0, (.75, .72, .68), 'solid', .02)
    for y in np.arange(1.0, 3.06, .125): k.stone((8.480, y, .325), (.034, .063, .012), 0, (1.05, 1., .92), 'solid', .02)
    for y in (1.44, 1.94, 2.44, 2.94): k.box((8.458, y, .13), (.012, .032, .14), 'stone', tint=(.8, .76, .72), m=.4, hit='solid'); k.box((8.45, y, .275), (.018, .042, .012), 'stone', tint=(1, .95, .88), m=.4)
    for y in (1.19, 1.69, 2.19, 2.69):
        k.box((8.461, y, .085), (.0035, .075, .085), 'black'); N = 9; [k.stone((8.458, y + .088 * math.cos(a), .17 + .088 * math.sin(a) * .9), (.010, .014, .016), 0, (1., .95, .88), None, .02) for a in np.linspace(0, PI, N)]; [k.stone((8.458, y + s * .088, z), (.010, .014, .024), 0, (.95, .9, .84), None, .03) for s in (-1, 1) for z in (.03, .08, .13)]; k.box((8.4565, y, .08), (.001, .07, .078), 'plank', tint=(.6, .45, .35), m=.25) if y in (1.69, 2.69) else k.light((8.44, y, .16), (8.47, y, .02), .8, (1, .6, .3), 2.5)
    for x in np.arange(8.44, 7.35, -.125): z = g(x, 3.45); k.stone((x, 3.335, z / 2 - .01), (.062, .022, z / 2 + .01), 0, (.75, .72, .68), 'solid', .02) if x < 8.0 else None
    for y in np.arange(1.0, 3.1, .12): k.rod((8.492, y, .33), (8.492, y, .385), .0028, 'black', None, 5, DARK)
    [k.rod((8.492, 1.0, z), (8.492, 3.08, z), .0018, 'black', None, 5, DARK) for z in (.383, .36)]; k.box((8.492, 2.04, .355), (.004, 1.04, .03), 'none', hit='solid')
    y = .98
    for i, (w_, h_, f, c, wall, t, rf, tl, sg, kw) in enumerate(((.30, .32, 3, 3, PLAS, (1.1, .85, .55), 'gable', TILE, 10, dict(awning=(1.1, .8, .2))), (.24, .44, 4, 3, BRICK, (.95, .75, .65), 'front', SLATE, None, dict(shutters=(1.2, 1.15, 1.), balcony=True)), (.38, .52, 4, 5, PLAS, (.95, .62, .52), 'flat', TILE, 6, dict(shutters=(.35, .55, .45), balcony=True, sw=.9)), (.25, .30, 3, 3, PLAS, (.8, .92, .75), 'gable', TILE, None, dict(shutters=(.7, .35, .25))), (.27, .38, 3, 3, BRICK, (1, .95, .9), 'tank', SLATE, 5, dict(awning=(.3, .6, .9))), (.26, .34, 3, 3, PLAS, (1.15, 1.08, .9), 'front', TILE, None, dict(shutters=(.35, .45, .75))))):
        house(k, 8.915, y + w_ / 2, -PI / 2 + r.uniform(-.02, .02), w_, .13, h_, f, c, wall, t, rf, tl, sign=sg, door=(i * 2) % c, z=.33, back=False, lit=.55, gable=1.1, **kw); y += w_ + .012 + (.05 if i in (1, 3) else 0)
    for y in (1.28, 2.08, 2.84): lamp(k, 8.535, y, .22, .33, 2.4, .2)
    signpost(k, 5.52, 3.27, 14, -.15, .13, **SG); signpost(k, 5.42, 2.72, 15, -.5, .11, **SG); signpost(k, 3.28, 2.80, 12, .1, .12, **SG); signpost(k, 4.92, 3.32, 13, .1, .13, **SG)
    for x, y in ((8.80, 1.34), (8.79, 2.02), (8.80, 2.63)): k.box((x, y, .352), (.012, .018, .012), 'plank', tint=(.8, .6, .45), m=.15, hit='solid'); k.plant('moss', x, y, .03, .36); k.plant('peri', x, y, .035, .362)
    for x, y, z in ((8.80, 1.62, .34), (8.79, 1.66, .34), (8.80, 2.42, .34)): k.rod((x, y, z), (x, y, z + .034), .012, 'bark', None, 9, (1.3, 1., .7), .1, 'solid'); [k.rod((x, y, z + e), (x, y, z + e + .003), .0128, 'rust', None, 9) for e in (.006, .025)]
    q = [(8.86, 1.62, .56), (8.60, 1.70, .52), (8.535, 1.76, .55)]; k.pipe(q, .0009, 'black', 4); [k.bulb(tuple(mix(np.array(q[0]), np.array(q[1]), f) - [0, 0, .006]), .004, 'bulb') for f in (.2, .5, .8)]
    # ---- Scaffold bridge ----------------------------------------------------------------------------------------------------------------------
    T = (1.5, .9, .3); xs, ys = (7.17, 7.39), (3.30, 3.02, 2.50, 2.34)
    for y in ys:
        for x in xs: k.rod((x, y, -.005 if y < 3.2 else .02), (x, y, .40), .0048, 'steel', None, 7, (.75, .75, .78), hit='solid'); k.box((x, y, .004), (.016, .016, .003), 'plank', tint=WOOD); [k.rod((x, y, z - .005), (x, y, z + .005), .0075, 'yellow', None, 6) for z in (.10, .272, .385)]
        k.rod((7.15, y, .272), (7.41, y, .272), .0042, 'steel', None, 6, (.75, .75, .78))
        if y not in (3.02, 2.50): k.rod((7.17, y, .03), (7.39, y, .25), .003, 'steel', None, 5, (.75, .75, .78))
    for x in xs: [k.rod((x, 2.30, z), (x, 3.36, z), .0042, 'steel', None, 6, (.75, .75, .78)) for z in (.272, .335, .385)]; k.rod((x, 3.30, .03), (x, 3.02, .27), .003, 'steel', None, 5, (.75, .75, .78)); k.rod((x, 2.50, .26), (x, 2.34, .03), .003, 'steel', None, 5, (.75, .75, .78))
    for y0, y1 in ((2.31, 2.68), (2.68, 3.05), (3.03, 3.42)): [k.box((7.205 + i * .037, (y0 + y1) / 2 + r.uniform(-.012, .012), .2925 + (.002 if y0 == 3.03 else 0)), (.0172, (y1 - y0) / 2 + .012, .0035), 'plank', r.uniform(-.008, .008), tint=np.array(WOOD) * r.uniform(.75, 1.25), m=.3) for i in range(5)]
    A_, B_ = np.array(SCAFF[2]), np.array(SCAFF[3]); d = B_ - A_; L = np.linalg.norm(d); yw = math.atan2(d[1], d[0]); o = np.array([-math.sin(yw), math.cos(yw), 0]); [k.box((A_ + B_) / 2 + o * e - [0, 0, .003], (L / 2 + .01, .0172, .0035), 'plank', yw, 0, -math.asin(d[2] / L), np.array(WOOD) * r.uniform(.8, 1.25), .3) for e in (-.074, -.037, 0, .037, .074)]; [k.box(mix(A_, B_, f) + [0, 0, .003], (.004, .088, .003), 'plank', yw, 0, -math.asin(d[2] / L), WOOD) for f in np.arange(.05, .98, .085)]
    for f in (.3, .62): c = mix(A_, B_, f); [k.rod((*(c + o * s * .08)[:2], .0), c + o * s * .08 - [0, 0, .008], .0045, 'steel', None, 6, (.75, .75, .78), hit='solid') for s in (-1, 1)]; k.rod(c + o * .09 - [0, 0, .01], c - o * .09 - [0, 0, .01], .004, 'steel', None, 6, (.75, .75, .78))
    k.deckway(SCAFF[:4], .09, .002, .0015); k.rod((7.17, 3.02, .39), (7.17, 3.02, .52), .003, 'steel', None, 6); k.rod((7.17, 3.02, .515), (7.215, 3.02, .515), .002, 'steel', None, 5); lantern(k, 7.21, 3.02, .487, 2); [k.box((7.165, y, .355), (.0015, .05, .018), 'yellow' if i % 2 else 'black') for i, y in enumerate(np.arange(2.55, 3.0, .1))]
    # ---- Plank course along the front ----------------------------------------------------------------------------------------------------------------
    def boards(a, b, n=4, half=.088):
        a, b = np.array(a, float), np.array(b, float); d = b - a; L = np.linalg.norm(d); yw = math.atan2(d[1], d[0]); o = np.array([-math.sin(yw), math.cos(yw), 0]); [k.box((a + b) / 2 + o * ((i + .5) / n * 2 - 1) * half - [0, 0, .005], (L / 2 + r.uniform(-.004, .012), half / n * .93, .005), 'plank', yw + r.uniform(-.006, .006), 0, -math.asin(d[2] / L), np.array((1.1, .9, .7)) * r.uniform(.7, 1.1), .3) for i in range(n)]
    P = [np.array(p) for p in PLANKS]; [boards(P[i], P[i + 1]) for i in range(5)]; k.deckway(PLANKS, .092, .002)
    for f in np.arange(.1, 1, .12): c = mix(P[0], P[1], f); k.box(c + [0, 0, .003], (.004, .085, .003), 'plank', 0, 0, .30, WOOD); c = mix(P[4], P[5], f); k.box(c + [0, 0, .003], (.004, .085, .003), 'plank', 0, 0, -.34, WOOD)
    for x in (6.08, 5.86, 5.64): [k.rod((x, .21 + s * .07, 0), (x, .21 + s * .07, .088), .010, 'bark', None, 8, (.9, .75, .6), hit='solid') for s in (-1, 1)]; k.rod((x, .11, .084), (x, .31, .084), .008, 'bark', None, 7, (.9, .75, .6))
    k.rod((5.42, .10, .038), (5.42, .30, .038), .012, 'bark', None, 9, (.9, .75, .6)); [k.box((5.05, .20 + s * .095, .055), (.03, .005, .055), 'plank', 0, 0, 0, WOOD) for s in (-1, 1)]; k.rod((5.05, .095, .112), (5.05, .305, .112), .010, 'steel', None, 9, (.6, .6, .6)); tyres(k, 5.24, .06, 2, .03); [k.rod((4.62 - i * .05, .12, .006), (4.62 - i * .05, .34, .006), .011, 'bark', None, 8, (.9, .75, .6), hit='solid') for i in range(4)]
    fence(k, [(6.55, .06), (4.55, .06)], .045, .08)
    # ---- Clock tower on its hill ------------------------------------------------------------------------------------------------------------------------
    cx, cy = 3.52, 3.56; z = g(cx, cy) - .01; Q = Part(k, cx, cy, z, .12)
    for i in range(12): a = .066 - .012 * (i / 12); Q.box((0, 0, .02 + i * .034), (a, a, .0168), 'stone', r.uniform(-.02, .02), tint=np.array((.95, .9, .82)) * r.uniform(.8, 1.05), m=.4)
    k.box((cx, cy, z + .22), (.066, .066, .22), 'none', .12, hit='solid'); Q.box((0, 0, .435), (.068, .068, .008), 'stone', tint=(1.05, 1, .92), m=.4); Q.box((0, 0, .49), (.054, .054, .05), PLAS, tint=(1.1, 1., .8), m=.4)
    for yw in (0, PI / 2, PI, -PI / 2):
        E_ = Part(k, *Q.at(0, 0, .49), .12 + yw); E_.rod((0, -.0535, 0), (0, -.0565, 0), .036, 'white', None, 20, tint=(1.25, 1.15, .85)); [E_.box((.030 * math.sin(a), -.057, .030 * math.cos(a)), (.0016, .0006, .004), 'black', 0, 0, a) for a in np.arange(12) * PI / 6]; E_.box((.007, -.0575, .005), (.002, .0006, .011), 'black', 0, 0, .95); E_.box((-.004, -.0578, .012), (.0014, .0006, .016), 'black', 0, 0, -.32); E_.box((0, -.052, -.32), (.012, .016, .03), 'black') if yw == 0 else E_.box((0, -.054, -.2), (.008, .012, .02), 'blue', tint=PANE)
        q = [E_.at(-.066, -.066, .055), E_.at(.066, -.066, .055), E_.at(0, 0, .215)]; k.put(SLATE, q, [[0, 1, 2]], [(0, 0), (.44, 0), (.22, .55)], (.9, .95, 1.05))
    Q.box((0, 0, .543), (.068, .068, .004), 'plank', tint=(.6, .5, .4)); Q.rod((0, 0, .70), (0, 0, .76), .0022, 'steel', None, 5); Q.rod((0, 0, .712), (0, 0, .722), .006, 'yellow', None, 8); Q.box((.012, 0, .75), (.014, .0008, .006), 'yellow'); lantern(k, *Q.at(.0, -.085, .16), 1.6)
    # ---- Green places ---------------------------------------------------------------------------------------------------------------------------------------------
    for x, y, h in ((4.52, 1.90, .36), (4.55, 2.45, .30), (3.98, 3.66, .28), (4.42, 3.55, .38), (4.78, 3.62, .30), (3.12, 3.58, .34), (6.05, .66, .0), (7.62, 1.12, .34), (7.88, 1.14, .24), (8.05, 2.30, .30), (6.98, 2.30, .22), (4.52, .76, .26)): tree(k, x, y, h) if h else None
    for x, y, h in ((4.12, 3.68, .3), (5.05, 3.68, .30), (8.93, .72, .40), (8.93, .34, .32), (8.78, .12, .26), (8.86, 3.55, .34), (8.6, 3.70, .28), (7.75, 3.72, .24), (6.4, 3.74, .22)): pine(k, x, y, h, hue=(.65, .9, .5))
    for x, y, a in ((7.74, .95, 0.), (4.50, 2.14, -PI / 2), (3.82, 3.56, -.4), (6.35, 2.08, .5)): bench(k, x, y, a)
    k.rod((7.76, 1.22, 0), (7.76, 1.22, .022), .05, 'concrete_wall_008', None, 16, (1, .97, .9), .3, 'solid'); k.rod((7.76, 1.22, .0221), (7.76, 1.22, .0225), .044, 'blue', None, 16, (1.4, 2.4, 1.8)); k.rod((7.76, 1.22, .02), (7.76, 1.22, .055), .006, 'concrete_wall_008', .004, 8); k.rod((7.76, 1.22, .055), (7.76, 1.22, .06), .020, 'concrete_wall_008', .018, 12)
    # Grandstand by the chicane.
    S_ = Part(k, 8.18, 2.02, None, PI / 2 + .15)
    for i in range(3): S_.box((0, -.05 + i * .035, .030 + i * .026), (.13, .015, .003), 'plank', tint=np.array((1.1, .9, .65)) * r.uniform(.8, 1.1), m=.3); [S_.box((e, -.05 + i * .035, .014 + i * .013), (.003, .012, .014 + i * .013), 'steel', tint=(.6, .6, .6)) for e in (-.11, 0, .11)]; [S_.box((e + r.uniform(-.01, .01), -.052 + i * .035, .045 + i * .026), (.007, .005, .012), 'white', r.uniform(-.3, .3), tint=c) or S_.rod((e, -.052 + i * .035, .057 + i * .026), (e, -.052 + i * .035, .067 + i * .026), .0055, 'white', None, 7, tint=(1.1, .8, .6)) for e, c in zip(np.linspace(-.1, .1, 6), ((1.1, .3, .2), (.3, .5, 1), (1.1, .9, .3), (.4, .8, .4), (1.1, 1.1, 1), (.8, .4, .8))) if r.random() < .6]
    k.box(S_.at(0, -.01, .04), (.13, .055, .045), 'none', PI / 2 + .15, hit='solid')
    for a, b in ((LOOP[-24], LOOP[-10]),): fence(k, [(5.75, 2.70), (6.05, 2.58), (6.3, 2.66), (6.55, 2.82), (6.8, 2.95)], .045, .06, 'plank', (1.3, 1.25, 1.15))
    fence(k, [(4.62, 2.60), (4.60, 2.2), (4.60, 1.85)], .045, .05, 'plank', (1.3, 1.25, 1.15)); fence(k, [(4.42, 3.76), (4.95, 3.74)], .045, .05, 'plank', (1.3, 1.25, 1.15)); fence(k, [(3.05, 3.24), (3.2, 3.36), (3.34, 3.5)], .045, .05, 'plank', (1.3, 1.25, 1.15)); fence(k, offset(UPPER, -.14)[14:30], .05, .08)
    # ---- Rocks: the boulder garden and a few in the green ------------------------------------------------------------------------------------------------------------
    ways = [(STONES, .12), (UPPER, .19), (LANE, .14), (HILL, .13), (GARAGE, .13), ([(6.6, .25, 0), (4.4, .24, 0)], .13), (SCAFF[:3], .13), ([(3.0, 2.12, 0), (4.4, 2.12, 0)], .42), ([(3.5, .53, 0), (3.9, .53, 0)], .27), ([(3.05, 1.72, 0), (4.3, 1.72, 0)], .06), ([(8.86, .95, 0), (8.86, 2.8, 0)], .12)]
    for n, x, y, s, t, a in (('wedge', 6.12, 3.24, .30, .13, .5), ('dome', 6.92, 2.99, .28, .11, 2.), ('a', 5.92, 2.70, .22, .10, 1.), ('b', 6.55, 3.34, .25, .12, 3.), ('m0', 7.62, 2.97, .22, .10, 1.), ('m3', 7.95, 3.33, .24, .12, 4.), ('loaf', 7.55, 3.32, .26, .11, .2), ('m4', 8.12, 2.92, .24, .11, 2.), ('slab', 4.70, 3.30, .30, .12, 1.), ('a', 8.86, .52, .26, .13, 1.), ('m0', 8.42, .16, .22, .09, 2.), ('loaf', 4.58, .52, .22, .09, 5.), ('m3', 7.42, 1.30, .22, .09, 0.)): k.rock(n, x, y, s, t, a, (r.uniform(-.2, .2), r.uniform(-.2, .2)), np.array(GREYED) * r.uniform(.9, 1.1))
    for i, q in enumerate(STONES[5:-8]):
        for _ in range(2): x, y = q[0] + r.uniform(-.09, .09), q[1] + r.uniform(-.10, .10); k.rock(r.choice(['r0', 'r1', 'r2', 'm1', 'm2', 'm5']), x, y, r.uniform(.07, .13), r.uniform(.015, .036), None, (0, 0), np.array(GREYED) * r.uniform(.85, 1.15)) if k.at('trunk', x, y) > .24 and k.at('road', x, y) > .06 else None
    st = k.w.steep.copy(); block(k, ways, .02)
    for box_, n, kinds, size, top in (((5.5, 8.4, 2.8, 3.35), 60, MID, (.05, .13), (.02, .055)), ((3, 9, 0, 3.8), 90, MID, (.035, .09), (.01, .035)), ((3, 9, 0, 3.8), 320, SMALL, (.015, .04), (.005, .014))): k.scatter(n, box_, kinds, size, top, .75, np.array(GREYED) * r.uniform(.85, 1.1), (), 1.2)
    k.strew('moss', 150, (3, 9, 0, 3.8), (.014, .035), .05, (), (1, 1.1, .8), on='moss'); k.strew('fern_a', 14, (4.4, 8.4, 2.8, 3.8), (.05, .09), .1, ()); k.strew('fern_b', 14, (3, 9, 0, 3.8), (.04, .08), .1, (), on='moss'); k.strew('peri', 46, (3, 9, 0, 3.8), (.03, .055), .07, (), on='moss'); k.strew('weed', 40, (3, 9, 0, 3.8), (.016, .035), .07, (), on='moss'); k.strew('dry_a', 14, (5.5, 9, 0, 3.8), (.04, .08), .1, ()); k.strew('nettle', 18, (3, 9, 0, 3.8), (.05, .09), .1, (), on='moss'); k.w.steep[:] = st
