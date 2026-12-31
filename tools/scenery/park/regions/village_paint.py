"""Pictures for village.py and gorge.py, drawn with Pillow."""
import numpy as np
from PIL import Image
def stream(seed=4, n=512):
    """White water that rushes along x, repeats at its edges."""
    r = np.random.default_rng(seed); x, y = np.meshgrid(np.arange(n) / n * 2 * np.pi, np.arange(n) / n * 2 * np.pi); f = np.zeros((n, n))
    for i in range(70): kx, ky = r.integers(-3, 4), r.integers(1, 26); f += np.sin(kx * x + ky * y + r.uniform(0, 7) + .8 * np.sin(x * r.integers(1, 3) + r.uniform(0, 7))) / (1 + .1 * ky)
    f = f / f.std(); a = np.clip(.42 + .3 * f, 0, 1)[..., None] ** 1.3; c = (1 - a) * np.array([.09, .2, .2]) + a * np.array([.82, .9, .9]); return Image.fromarray((c * 255).astype('u1'))
PAINT = {'stream': stream}
