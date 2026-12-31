"""Signs of the town: a sheet of 16 boards (1024 x 1024), and the picture on the skid pad (1024 x 1024)."""
from PIL import Image, ImageDraw, ImageFilter, ImageFont
import random, math
from regions.mountain_paint import board
def signs():
    im = Image.new('RGB', (1024, 1024)); g = ImageDraw.Draw(im); cream, night, red, green, wood, yell, white, teal = (214, 198, 160), (34, 40, 58), (138, 34, 26), (40, 74, 50), (150, 108, 66), (208, 158, 36), (206, 204, 196), (36, 92, 98)
    L = (('START / ZIEL', night, (240, 236, 220), 0), ('WERKSTATT KEGELRAD', yell, (30, 24, 18), 0), ('TROPFEN  Benzin & Saft', red, (240, 232, 210), 0), ('KINO MURMEL', night, (240, 200, 90), 0), ('Cafe Radlager', cream, (90, 40, 24), 0), ('Backstube Krume', wood, (250, 232, 196), 0), ('HOTEL DREHMOMENT', teal, (240, 232, 210), 0), ('Uhren Ticktack', green, (232, 206, 130), 0),
         ('Buchladen Eselsohr', red, (240, 226, 190), 0), ('Nudelbar Zwirn', white, (150, 30, 22), 0), ('Reifen Runde', yell, (30, 24, 18), 0), ('Eis Brrr', (190, 214, 220), (180, 50, 90), 0), ('Waldweg', wood, (40, 24, 14), -1), ('Rostbruch', wood, (40, 24, 14), 1), ('Oberstadt  15 %', wood, (40, 24, 14), 1), ('Findlinge  langsam', yell, (24, 20, 16), 0))
    for i, (t, b, k, a) in enumerate(L): x, y = i // 8 * 512, i % 8 * 128; board(g, (x, y, x + 511, y + 127), t, b, k, a)
    return im.filter(ImageFilter.GaussianBlur(.6))
def pad():
    """Worn tarmac with a white edge, a red ring, tyre marks in circles, patches and drain covers."""
    r = random.Random(4); N = 1024; im = Image.new('RGB', (N, N), (58, 58, 61)); g = ImageDraw.Draw(im, 'RGBA')
    for _ in range(26): x, y, s = r.uniform(0, N), r.uniform(0, N), r.uniform(60, 190); v = r.choice((0, 0, 110)); g.ellipse((x - s, y - s * .7, x + s, y + s * .7), fill=(v, v, v, 16))
    im = im.filter(ImageFilter.GaussianBlur(22)); g = ImageDraw.Draw(im, 'RGBA')
    for _ in range(26000): x, y = r.uniform(0, N), r.uniform(0, N); v = r.choice((20, 95, 120)); g.point((x, y), fill=(v, v, v, 150))
    for _ in range(3): x, y, a, b = r.uniform(200, 760), r.uniform(200, 760), r.uniform(50, 120), r.uniform(40, 90); g.rectangle((x, y, x + a, y + b), fill=(44, 44, 47, 150), outline=(26, 26, 28, 220))
    c = N / 2; g.ellipse((14, 14, N - 14, N - 14), outline=(222, 220, 210, 235), width=13); g.arc((250, 250, N - 250, N - 250), 20, 330, fill=(176, 40, 30, 235), width=11); g.ellipse((c - 26, c - 26, c + 26, c + 26), outline=(222, 220, 210, 230), width=9); g.line((c - 60, c, c + 60, c), fill=(222, 220, 210, 230), width=6); g.line((c, c - 60, c, c + 60), fill=(222, 220, 210, 230), width=6)
    for _ in range(34):
        x, y, s, a, L = c + r.gauss(0, 120), c + r.gauss(0, 120), r.uniform(90, 390), r.uniform(0, 360), r.uniform(50, 260)
        for d in (0, 34): g.arc((x - s - d, y - s - d, x + s + d, y + s + d), a, a + L, fill=(12, 12, 14, r.randint(40, 95)), width=r.randint(9, 14))
    p = [(c + 250 * math.cos(q / 10), c - 250 * math.sin(q / 10)) for q in range(0)]
    for i in range(12): a = i * math.pi / 6; q = [(c + R * math.cos(a), c + R * math.sin(a)) for R in (452, 486)]; g.line((*q[0], *q[1]), fill=(222, 220, 210, 220), width=7)
    for i, t in enumerate('NOSW'): a = -math.pi / 2 + i * math.pi / 2; g.text((c + 418 * math.cos(a), c + 418 * math.sin(a)), t, (222, 220, 210, 230), ImageFont.load_default(52), 'mm')
    for _ in range(7000): x, y = r.uniform(0, N), r.uniform(0, N); g.point((x, y), fill=(58, 58, 61, 200))
    return im.filter(ImageFilter.GaussianBlur(.7))
PAINT = {'town_signs': signs, 'town_pad': pad}
