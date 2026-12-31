"""Signs of the winter pass: eight painted boards, one below the other, 512 x 1024."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random
def signs():
    im = Image.new('RGB', (512, 1024)); g = ImageDraw.Draw(im); wood, white, ink, red, blue = (150, 112, 74), (214, 210, 198), (38, 28, 20), (160, 34, 24), (34, 62, 104)
    for i, (t, b, c, a) in enumerate((('PASS 1650 m', (178, 140, 40), ink, 0), ('ICE CAVE', wood, ink, -1), ('GLACIER', wood, ink, 1), ('THIN ICE!', white, red, 0), ('AVALANCHES', (196, 158, 40), ink, 0), ('SUMMIT', wood, ink, 1), ('BRIDGE  max. 3 kg', white, red, 0), ('CABLE CAR', white, blue, 0))):
        y0 = i * 128; r = random.Random(t); h = 128 / 3
        for n in range(3): g.rectangle((0, y0 + n * h, 511, y0 + (n + 1) * h), fill=tuple(int(v * r.uniform(.82, 1.06)) for v in b))
        for _ in range(110): x, y, L = r.uniform(0, 511), r.uniform(y0, y0 + 126), r.uniform(8, 80); g.line((x, y, min(x + L, 511), y), fill=tuple(int(v * r.uniform(.74, .98)) for v in b))
        for n in (1, 2): g.line((0, y0 + n * h, 511, y0 + n * h), fill=tuple(v // 3 for v in b), width=2)
        g.rectangle((5, y0 + 5, 506, y0 + 122), outline=c, width=4); size = 84; wide = 512 - (130 if a else 60)
        while (f := ImageFont.load_default(size)).getlength(t) > wide: size -= 2
        m = y0 + 64; g.text((256 - 38 * a, m), t, c, f, 'mm')
        if a: q = 256 + 196 * a; g.line((q - 24 * a, m, q + 8 * a, m), fill=c, width=12); g.polygon([(q + 34 * a, m), (q + 4 * a, m - 24), (q + 4 * a, m + 24)], fill=c)
        for _ in range(150): x, y, s = r.uniform(0, 511), r.uniform(y0, y0 + 126), r.uniform(1, 4); g.ellipse((x, y, x + s * 2, y + s), fill=tuple(int(v * r.uniform(.66, 1)) for v in b))
        for _ in range(26): x, s = r.uniform(0, 511), r.uniform(4, 20); g.ellipse((x - s, y0 + 126 - s * .5, x + s, y0 + 130 + s * .4), fill=(226, 232, 240))  # frost
    return im.filter(ImageFilter.GaussianBlur(.6))
PAINT = {'winter_signs': signs}
