"""Rewrites every EXR render as a plain array (top row first) for pack.py."""
import bpy, glob, os, numpy as np
for f in glob.glob(os.environ['OUT'] + '/raw/*.exr'):
    n = f[:-4] + '.npy'
    if os.path.exists(n) and os.path.getmtime(n) >= os.path.getmtime(f): continue
    i = bpy.data.images.load(f); i.colorspace_settings.name = 'Non-Color'; a = np.empty(i.size[0] * i.size[1] * 4, np.float32); i.pixels.foreach_get(a)
    np.save(n, a.reshape(i.size[1], i.size[0], 4)[::-1]); bpy.data.images.remove(i)
