"""Splits a CC0 sky photo into a sun and a sunless sky, turned so the sun is behind the pilot's left shoulder."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from common import *
reset()
im = bpy.data.images.load(f'{SRC}/kloofendal_48d_partly_cloudy_puresky.hdr'); W, H = im.size
a = np.empty(W * H * 4, np.float32); im.pixels.foreach_get(a); a = a.reshape(H, W, 4)[..., :3]  # bottom row first
el = (np.arange(H) + .5) / H * np.pi - np.pi / 2; lum = a @ [.2126, .7152, .0722]
dw = (2 * np.pi / W) * (np.pi / H) * np.cos(el)[:, None]
j, i = np.unravel_index(np.argmax(lum), lum.shape); print('sun at', i / W, np.degrees(el[j]), lum.max())
yy, xx = np.mgrid[0:H, 0:W]; ang = np.hypot((xx - i) * np.cos(el[j]), yy - j) * 360 / W
ring = np.median(a[(ang > 2.5) & (ang < 4)], axis=0); disc = ang < 2.5
sun = ((np.maximum(a - ring, 0) * dw[..., None])[disc]).sum(0)
sky = np.where(disc[..., None], np.minimum(a, ring * 1.6), a); sky = np.minimum(sky, 40)
up = (sky * (dw * np.maximum(np.sin(el), 0)[:, None])[..., None]).sum((0, 1)); e = el[j]
total = (sun * np.sin(e) + up) @ [.2126, .7152, .0722]; k = 3.9 / total
# Sun azimuth wanted: 140 degrees to the left of straight ahead. Straight ahead sits at u = 0.25.
az = np.radians(140); u = .25 - az / (2 * np.pi); sky = np.roll(sky, int(round((u * W - i))), axis=1) * k
d = [float(-np.sin(az) * np.cos(e)), float(np.cos(az) * np.cos(e)), float(np.sin(e))]
np.savez(f'{OUT}/raw/sky.npz', sky=sky.astype(np.float16)); json.dump({'sun': (sun * k).tolist(), 'dir': d, 'up': (up * k).tolist()}, open(f'{OUT}/raw/sun.json', 'w'))
o = bpy.data.images.new('s', W // 2, H // 2, float_buffer=True, alpha=False); s2 = sky.reshape(H // 2, 2, W // 2, 2, 3).mean((1, 3))
o.pixels.foreach_set(np.concatenate([s2, np.ones((*s2.shape[:2], 1))], 2).astype(np.float32).ravel()); o.filepath_raw = f'{OUT}/raw/sky.exr'; o.file_format = 'OPEN_EXR'; o.save()
print('SUN', sun * k, 'UP', up * k, d)
