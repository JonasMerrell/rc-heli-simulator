#!/usr/bin/env python3
"""Lays the pictures of both menus side by side and says where text and controls stand more than a dot apart.
   native/menu/tools/compare.py [part of a scene's name]       after ref.mjs and look.sh; pictures in native/build/menu/pairs"""
import json, os, sys
from PIL import Image, ImageChops
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'build', 'menu')
only, far = sys.argv[1] if len(sys.argv) > 1 else '', float(os.environ.get('FAR', '1.01'))
os.makedirs(f'{out}/pairs', exist_ok=True)
squash = lambda s: ''.join(s.split())
total = [0, 0, 0.0]
for f in sorted(os.listdir(f'{out}/browser')):
    n = f[:-5]
    if not f.endswith('.json') or only not in n or not os.path.exists(f'{out}/blood/{f}'): continue
    a, b = json.load(open(f'{out}/browser/{f}')), json.load(open(f'{out}/blood/{f}'))
    ia, ib = Image.open(f'{out}/browser/{n}.png').convert('RGB'), Image.open(f'{out}/blood/{n}.png').convert('RGB')
    k = {'tall': 3, 'wide': 3}.get(n.split('_')[0], 1); W, H = ia.width / k, ia.height / k
    bad, seen, worst = [], 0, 0.0
    inside = lambda q: q[0] + q[2] > 0 and q[1] + q[3] > 0 and q[0] < W and q[1] < H and q[2] > 0
    mine = [(squash(o['text']), o['at']) for o in b if 'text' in o]
    # What the page hides behind the big button at its foot is measured in the pictures that are scrolled there.
    foot = next((o['at'][1] - 28 for o in a if o.get('box') == 'go'), H)
    under = lambda q: foot + 28 <= q[1] < foot + 76 and q[3] >= 24 or q[1] > foot + 75 and q[3] < 30  # the button and the hints below it
    hidden = lambda q: q[1] > foot - 24 and not under(q)
    for o in a:
        if 'text' in o:
            t = squash(o['text'])
            for q in o['lines']:
                if not inside(q) or hidden(q): continue
                fits = [m for m in mine if m[0] and m[0] in t or t in m[0]]
                best = min(fits, key=lambda m: abs(m[1][0] - q[0]) + abs(m[1][1] - q[1]), default=None)
                seen += 1
                d = max(abs(best[1][0] - q[0]), abs(best[1][1] - q[1]), abs(best[1][2] - q[2])) if best else 999
                if d > far: bad.append((o['text'][:44], q, best and [round(v, 2) for v in best[1]]))
                if d < 900: worst = max(worst, d)
        elif o['at'][2] and inside(o['at']) and not hidden(o['at']) and o['box'] in ('map', 'truck', 'button', 'go', 'select', 'input'):
            q = o['at']; boxes = [m['at'] for m in b if 'box' in m]
            best = min(boxes, key=lambda m: sum(abs(m[i] - q[i]) for i in range(4)), default=None)
            seen += 1; d = max(abs(best[i] - q[i]) for i in range(4)) if best else 999
            if d > far: bad.append((o['box'], q, best and [round(v, 2) for v in best]))
    diff = ImageChops.difference(ia, ib); h = diff.convert('L').histogram(); share = sum(h[40:]) / (ia.width * ia.height) * 100
    total = [total[0] + seen, total[1] + len(bad), max(total[2], worst)]
    pair = Image.new('RGB', (ia.width * 2 + 10, ia.height), (255, 0, 255)); pair.paste(ia, (0, 0)); pair.paste(ib, (ia.width + 10, 0)); pair.save(f'{out}/pairs/{n}.png')
    print(f'{n}: {seen} compared, {len(bad)} apart, {share:.2f} % of the dots differ clearly')
    for x in bad[:int(os.environ.get('MOST', '12'))]: print('   ', *x)
print(f'{total[0]} compared, {total[1]} apart by more than {far}, the furthest text {total[2]:.2f}')
