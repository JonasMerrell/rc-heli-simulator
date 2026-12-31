"""Pictures for coast.py, drawn with Pillow: the open sea, kelp, dune grass, painted boards, a chequered net."""
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
def waves(n, seed, count, kmax, stretch=1.):
    """Noise that repeats at its edges, about -2..2."""
    r = np.random.default_rng(seed); x, y = np.meshgrid(np.arange(n) / n * 2 * np.pi, np.arange(n) / n * 2 * np.pi); f = np.zeros((n, n))
    for _ in range(count): kx, ky = r.integers(-int(kmax / stretch) - 1, int(kmax / stretch) + 2), r.integers(1, kmax + 1); f += np.sin(kx * x + ky * y + r.uniform(0, 7) + .7 * np.sin(x * r.integers(1, 4) + y * r.integers(0, 3) + r.uniform(0, 7))) / (1 + .12 * np.hypot(kx, ky))
    return f / f.std()
def sea(n=1024):
    """Open water from above: swell along y, small chop, lace of old foam."""
    big, chop, a, b, c = waves(n, 1, 24, 5, 2.), waves(n, 2, 90, 42, 1.6), waves(n, 3, 60, 13), waves(n, 4, 60, 24), waves(n, 5, 20, 3)
    t = np.clip(.45 + .17 * big + .13 * chop, 0, 1)[..., None]; col = np.array([.035, .15, .185]) * (1 - t) + np.array([.13, .33, .37]) * t
    web = np.clip(1 - np.minimum(np.abs(a + .4 * b), np.abs(b - .5 * a) * 1.2) * 5.5, 0, 1) * np.clip(.35 * c + .28 * big - .12, 0, 1); web = np.clip(web * .8, 0, 1)[..., None]
    crest = np.clip((chop + .7 * big - 2.7) * .8, 0, 1)[..., None] * .3; col = col * (1 - np.maximum(web, crest)) + np.array([.86, .92, .92]) * np.maximum(web, crest); return Image.fromarray((np.clip(col, 0, 1) * 255).astype('u1'))
def foam(n=512):
    a, b, c = waves(n, 13, 60, 13), waves(n, 14, 60, 22), waves(n, 15, 20, 4); web = np.clip(1.05 - np.minimum(np.abs(a + .3 * b), np.abs(b - .5 * a) * 1.1) * 2.2 + .25 * c, 0, 1)[..., None]; return Image.fromarray(((np.array([.13, .2, .19]) * (1 - web) + np.array([.74, .79, .77]) * web) * 255).astype('u1'))
def grass(n=256):
    """Blades: pale and dry at the tip (top), fresh lower down, brown at the foot."""
    v = np.linspace(1, 0, n)[:, None, None]; r = np.random.default_rng(3); s = r.normal(1, .13, (1, 64, 1)).repeat(n // 64, 1); c = np.where(v > .5, 1, 0) * ((v - .5) * 2 * np.array([.78, .68, .4]) + (1 - (v - .5) * 2) * np.array([.5, .53, .24])) + np.where(v > .5, 0, 1) * (v * 2 * np.array([.5, .53, .24]) + (1 - v * 2) * np.array([.42, .33, .18])); return Image.fromarray((np.clip(c * s, 0, 1) * 255).astype('u1'))
def weed(n=256):
    a = waves(n, 8, 60, 18, .3); b = waves(n, 9, 30, 6); c = np.array([.17, .12, .035]) + np.clip(.5 + .25 * a + .2 * b, 0, 1)[..., None] * np.array([.27, .21, .05]); return Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1'))
def board(g, box, text, base, ink, r):
    x0, y0, x1, y1 = box; h = (y1 - y0) / 3
    for i in range(3): g.rectangle((x0, y0 + i * h, x1, y0 + (i + 1) * h), fill=tuple(int(v * r.uniform(.85, 1.08)) for v in base))
    for _ in range(120): x, y, l = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(8, 80); g.line((x, y, min(x + l, x1), y), fill=tuple(int(v * r.uniform(.7, .97)) for v in base))
    for i in (1, 2): g.line((x0, y0 + i * h, x1, y0 + i * h), fill=tuple(v // 3 for v in base), width=2)
    s = 92
    while (f := ImageFont.load_default(s)).getlength(text) > x1 - x0 - 50: s -= 2
    g.text(((x0 + x1) / 2, (y0 + y1) / 2), text, ink, f, 'mm')
    for _ in range(260): x, y, s = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(1, 5); g.ellipse((x, y, x + s * 2.5, y + s), fill=tuple(int(v * r.uniform(.7, 1)) for v in base))
def signs():
    im = Image.new('RGB', (512, 1024)); g = ImageDraw.Draw(im); r = np.random.default_rng(6); white, blue, wood = (206, 202, 188), (58, 88, 108), (142, 122, 98)
    for i, (t, b, k) in enumerate((('CLIFF PATH', white, (36, 52, 66)), ('SEA CAVE', wood, (34, 28, 22)), ('JETTY', blue, (226, 226, 214)), ('DEEP WATER', white, (160, 36, 26)), ('LAGOON', blue, (226, 226, 214)), ('LIGHTHOUSE', white, (36, 52, 66)), ('PETREL', blue, (224, 220, 200)), ('DUNES', wood, (34, 28, 22)))): board(g, (0, i * 128, 511, i * 128 + 127), t, b, k, r)
    return im.filter(ImageFilter.GaussianBlur(.6))
PAINT = {'coast_sea': sea, 'coast_foam': foam, 'coast_grass': grass, 'coast_weed': weed, 'coast_signs': signs}
