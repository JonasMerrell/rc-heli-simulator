"""Signs of the quarry: one sheet of eight boards, 512 x 1024."""
from PIL import Image, ImageDraw, ImageFilter
from regions.mountain_paint import board
def signs():
    im = Image.new('RGB', (512, 1024)); g = ImageDraw.Draw(im); wood, dark, pale, yell, blue = (150, 108, 66), (70, 54, 42), (200, 186, 158), (206, 156, 34), (52, 76, 96)
    for i, (t, b, k, a) in enumerate((('KONTOR', pale, (120, 30, 20), 0), ('Grube Silberloch', wood, (40, 24, 14), 1), ('ACHTUNG  Rollband', yell, (24, 20, 16), 0), ('Bruchweg oben', wood, (40, 24, 14), 1), ('Zum Berg', wood, (40, 24, 14), -1), ('Furt  max. 5 cm', blue, (226, 226, 214), 0), ('Halde  langsam', yell, (24, 20, 16), 0), ('ROSTBRUCH  KIES & STEIN', dark, (230, 200, 130), 0))): board(g, (0, i * 128, 511, i * 128 + 127), t, b, k, a)
    return im.filter(ImageFilter.GaussianBlur(.6))
PAINT = {'quarry_signs': signs}
