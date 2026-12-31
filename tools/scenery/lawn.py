"""Grows a 1.6 m square of mown lawn and photographs it from above, so the ground repeats seamlessly."""
import sys, os; sys.path.insert(0, os.path.dirname(__file__))
from common import *
reset(); T = 1.6; r = np.random.default_rng(4); n = 95000
p = r.uniform(0, T, (n, 2))
def soft(p, f, s):  # smooth repeating noise
    g = np.random.default_rng(s).random((f, f)); q = p / T * f; i = np.floor(q).astype(int); t = q - i; t = t * t * (3 - 2 * t)
    a = lambda dx, dy: g[(i[:, 0] + dx) % f, (i[:, 1] + dy) % f]
    return (a(0, 0) * (1 - t[:, 0]) + a(1, 0) * t[:, 0]) * (1 - t[:, 1]) + (a(0, 1) * (1 - t[:, 0]) + a(1, 1) * t[:, 0]) * t[:, 1]
patch = .6 * soft(p, 5, 1) + .4 * soft(p, 13, 2); p = p[r.random(n) < .55 + .6 * patch]; n = len(p); patch = .6 * soft(p, 5, 1) + .4 * soft(p, 13, 2)
L = r.uniform(.025, .06, n); w = r.uniform(.0014, .0027, n); a = r.uniform(0, 2 * np.pi, n); lean = r.uniform(.25, 1.25, n)
dry = r.random(n) < .05 + .1 * (1 - patch)
c = np.stack([.075 + .05 * r.random(n), .155 + .075 * r.random(n), .028 + .02 * r.random(n)], 1) * (.75 + .5 * patch)[:, None]; c[dry] = np.stack([.33 + .1 * r.random(dry.sum()), .27 + .08 * r.random(dry.sum()), .13 + .05 * r.random(dry.sum())], 1)
V, F, C = [], [], []; base = 0
for ox in (-T, 0, T):
    for oy in (-T, 0, T):
        q = p + [ox, oy]; k = ((q > -.08) & (q < T + .08)).all(1); m = k.sum()
        d = np.stack([np.cos(a[k]), np.sin(a[k])], 1); s = np.stack([-d[:, 1], d[:, 0]], 1); ring = []
        for f in (0, .5, 1):
            h = L[k] * f * np.cos(lean[k] * f); g = L[k] * f * np.sin(lean[k] * f); mid = q[k] + d * g[:, None]; wd = (w[k] * (1 - .85 * f))[:, None]
            ring += [np.c_[mid - s * wd, h], np.c_[mid + s * wd, h]]
        v = np.stack(ring, 1).reshape(-1, 3); b = base + np.arange(m)[:, None] * 6
        F.append(np.concatenate([b + x for x in ([0, 1, 3], [0, 3, 2], [2, 3, 5], [2, 5, 4])], 0)); V.append(v); C.append(np.repeat(c[k], 6, 0)); base += len(v)
V = np.concatenate(V); F = np.concatenate(F); C = np.concatenate(C)
mat = bpy.data.materials.new('g'); mat.use_nodes = True; nt = mat.node_tree; bs = nt.nodes['Principled BSDF']; at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'c'; nt.links.new(at.outputs[0], bs.inputs['Base Color']); bs.inputs['Roughness'].default_value = 1; bs.inputs['Specular IOR Level'].default_value = 0
o = mesh_from('grass', V, F, mats=[mat]); ca = o.data.color_attributes.new('c', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.c_[C, np.ones(len(C))].astype(np.float32).ravel())
soil = bpy.data.materials.new('s'); soil.use_nodes = True; soil.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (.075, .062, .035, 1)
mesh_from('soil', [[-1, -1, 0], [3, -1, 0], [3, 3, 0], [-1, 3, 0]], [[0, 1, 2], [0, 2, 3]], mats=[soil])
s = gpu(96); cam = bpy.data.objects.new('c', bpy.data.cameras.new('c')); bpy.context.collection.objects.link(cam); s.camera = cam
cam.data.type = 'ORTHO'; cam.data.ortho_scale = T; cam.location = (T / 2, T / 2, 1); s.render.resolution_x = s.render.resolution_y = 2048
wd = bpy.data.worlds.new('w'); s.world = wd; wd.use_nodes = True; wd.node_tree.nodes['Background'].inputs[0].default_value = (1, 1, 1, 1)
s.render.image_settings.file_format = 'OPEN_EXR'; s.render.filepath = f'{OUT}/raw/lawn.exr'; bpy.ops.render.render(write_still=True)
g = nt.nodes.new('ShaderNodeNewGeometry'); e = nt.nodes.new('ShaderNodeEmission'); vm = nt.nodes.new('ShaderNodeVectorMath'); vm.operation = 'MULTIPLY_ADD'; vm.inputs[1].default_value = vm.inputs[2].default_value = (.5, .5, .5)
nt.links.new(g.outputs['Normal'], vm.inputs[0]); nt.links.new(vm.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], next(x for x in nt.nodes if x.type == 'OUTPUT_MATERIAL').inputs[0])
sn = soil.node_tree; e = sn.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (.5, .5, 1, 1); sn.links.new(e.outputs[0], next(x for x in sn.nodes if x.type == 'OUTPUT_MATERIAL').inputs[0])
s.cycles.samples = 32; s.render.filepath = f'{OUT}/raw/lawn_n.exr'; bpy.ops.render.render(write_still=True)
