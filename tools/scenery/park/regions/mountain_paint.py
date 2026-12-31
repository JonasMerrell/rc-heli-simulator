"""Signs of the mountain: one sheet of eight boards, 512 x 1024."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random
def board(g, box, text, base, ink, arrow=0):
    """One painted board: planks, a frame, worn letters."""
    x0, y0, x1, y1 = box; r = random.Random(text); h = (y1 - y0) / 3
    for i in range(3): c = tuple(int(v * r.uniform(.8, 1.1)) for v in base); g.rectangle((x0, y0 + i * h, x1, y0 + (i + 1) * h), fill=c)
    for _ in range(90): x, y, L = r.uniform(x0, x1), r.uniform(y0, y1), r.uniform(8, 70); g.line((x, y, min(x + L, x1), y), fill=tuple(int(v * r.uniform(.7, .95)) for v in base))
    for i in (1, 2): g.line((x0, y0 + i * h, x1, y0 + i * h), fill=tuple(v // 3 for v in base), width=2)
    g.rectangle((x0 + 5, y0 + 5, x1 - 6, y1 - 6), outline=ink, width=4); size = 88; wide = x1 - x0 - (110 if arrow else 50)
    while (f := ImageFont.load_default(size)).getlength(text) > wide: size -= 2
    cx = (x0 + x1) / 2 - 34 * arrow; g.text((cx, (y0 + y1) / 2), text, ink, f, 'mm')
    if arrow: a = x1 - 58 if arrow > 0 else x0 + 58; m = (y0 + y1) / 2; g.line((a - 22 * arrow, m, a + 8 * arrow, m), fill=ink, width=12); g.polygon([(a + 30 * arrow, m), (a + 2 * arrow, m - 22), (a + 2 * arrow, m + 22)], fill=ink)
    for _ in range(140): x, y = r.uniform(x0, x1), r.uniform(y0, y1); s = r.uniform(1, 4); g.ellipse((x, y, x + s * 2, y + s), fill=tuple(int(v * r.uniform(.7, 1)) for v in base))
def signs():
    im = Image.new('RGB', (512, 1024)); g = ImageDraw.Draw(im); wood, dark, pale = (150, 108, 66), (74, 52, 36), (196, 178, 146)
    for i, (t, b, k, a) in enumerate((('SILBERLOCH', dark, (232, 200, 120), 0), ('Gipfel 2 m', wood, (40, 24, 14), 1), ('Klamm', wood, (40, 24, 14), -1), ('Seilsteg  max. 3 kg', pale, (150, 30, 20), 0), ('Kleiner Grat 200 cm', dark, (240, 226, 190), 0), ('Kristallhalle', pale, (40, 60, 90), 0), ('Rostbruch', wood, (40, 24, 14), 1), ('Nadelloch', wood, (40, 24, 14), 1))): board(g, (0, i * 128, 511, i * 128 + 127), t, b, k, a)
    return im.filter(ImageFilter.GaussianBlur(.6))
PAINT = {'mountain_signs': signs}
