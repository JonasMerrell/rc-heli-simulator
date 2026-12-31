"""Pictures for garden24.py: the sawn end of a log, and old terracotta. Run it by itself to see them in `look` pictures too."""
import numpy as np
from PIL import Image
def _noise(n, k, seed):
    g = np.tile(np.random.default_rng(seed).random((k, k)), (3, 3)); return np.asarray(Image.fromarray((g * 255).astype('u1')).resize((3 * n, 3 * n), Image.BICUBIC)).astype(float)[n:2 * n, n:2 * n] / 127.5 - 1
def _fbm(n, k, seed): return sum(_noise(n, k * 2 ** i, seed + i) * .6 ** i for i in range(6)) / 1.5
def end(n=512):
    """Rings and cracks round the middle of the picture, which is .24 m wide."""
    y, x = np.mgrid[:n, :n] / n - .5; r = np.hypot(x * 1.05, y) + .008 * _noise(n, 5, 1); a = np.arctan2(y, x); f = .5 + .5 * np.sin(r * 300 + 26 * np.sin(r * 21) + 5 * np.sin(r * 57)); c = np.array([.7, .55, .37]) * (1 - .17 * f[..., None] ** 3) * (1 + .13 * _fbm(n, 4, 5) + .1 * _fbm(n, 90, 4))[..., None]; c *= (1 - .3 * np.exp(-(r / .09) ** 2))[..., None]
    rng = np.random.default_rng(8)
    for q in rng.uniform(-np.pi, np.pi, 9): d = np.abs(np.angle(np.exp(1j * (a - q - .05 * _fbm(n, 6, int(q * 9 + 40)))))) * r; s = rng.uniform(0, .25); c *= (1 - .7 * np.exp(-(d / (.0016 + .006 * np.clip(r - s, 0, .5) * rng.uniform(.3, 1.5))) ** 2) * np.clip((r - s) * 12, 0, 1))[..., None]
    c *= (1 - .05 * np.sin((y + x * .22) * 300 + 3 * _noise(n, 6, 6)))[..., None]; grey = np.clip(.45 + .5 * _fbm(n, 3, 9), 0, .85)[..., None]; c = c * (1 - grey) + c.mean(-1, keepdims=True) * np.array([.98, .92, .84]) * grey; return Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1'))
def terra(n=512):
    """Repeats at its edges; .4 m wide, up is up on the pot."""
    y, x = np.mgrid[:n, :n] / n; c = np.array([.68, .41, .29]) * (1 + .1 * _fbm(n, 4, 11) + .09 * _fbm(n, 60, 20) + .025 * np.sin(y * 2 * np.pi * 24))[..., None]
    lime = np.clip(1.1 * (_fbm(n, 5, 31) - .02), 0, .5)[..., None]; c = c * (1 - lime) + np.array([.76, .68, .6]) * lime; al = np.clip(1.1 * (_fbm(n, 4, 41) - .12), 0, .5)[..., None]; c = c * (1 - al) + np.array([.3, .27, .18]) * al; return Image.fromarray((np.clip(c, 0, 1) * 255).astype('u1'))
PAINT = {'garden24_end': end, 'garden24_terra': terra}
if __name__ == '__main__':
    import os; [f().save(f"{os.environ['SRC']}/t/paint:{n}_diff.jpg", quality=92) for n, f in PAINT.items()]
