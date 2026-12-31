# The crawler park and other maps

An indoor world for a 1/24 crawler, 18 x 14 m, in nine regions. `frame.py` shapes the ground, `kit.py` puts
things on it, `build.py` measures, pictures and lights it, `drive.mjs` drives the truck along it in the real
simulation. Read the docstrings of `frame.py` and `kit.py` first: they are the contract.

    export SRC=<scans> OUT=<work folder>
    python3 frame.py map.png [x0 x1 y0 y1]                    # map of the ground, 10 s (needs numpy, Pillow)
    blender -b -P build.py -- look only=canyon shots=arch     # pictures in OUT/park/look, 30 s
    blender -b -P build.py -- shapes only=canyon              # then: node drive.mjs canyon [trail] [back]
    blender -b -P build.py && blender -b -P ../exr.py && python3 pack.py    # all of it, with baked light, into assets/sites

A region file starts with `import frame as C` and `from frame import *`; it must import without Blender.

## Sizes that matter

The truck is 19 x 12 x 11 cm with 6.4 cm tyres and a 14 cm wheelbase. It is seen from about 1 m away and from its
own bonnet, 9 cm above the ground, so detail of 1 to 5 cm is what makes a place look real.

| | |
|---|---|
| Trail | half width .11 to .15; .09 on bridges |
| Slope | up to 30 degrees on dry rock, 35 at most, 20 on mud or sand; side lean up to 20 |
| Step | 3 cm; a boulder field has rocks standing 2 to 5 cm out |
| Room under a deck | .16 or more |
| Bend | radius .35 or more; leave .5 x .5 m to turn on a ledge |
| Water | up to 5 cm deep to drive through, 7.5 cm drowns the truck |

Drops beside high trails are welcome. Ground at 1 cm cells cannot overhang: use tunnel, roof or decks for that.

## What a region needs

- One strong idea you recognise from across the hall, a high point, a low point, and something behind every corner.
- At least three routes of different difficulty in TRAILS besides the trunk, at least one of which crosses over or
  under another. `z` in a trail is the height of what you drive on there. Every trail has to pass `drive.mjs`, both ways
  unless it is meant one way (say so with `oneway=True`).
- Ground that is never one material for more than half a metre: use sand, mud, grav, moss, damp and tint together with
  noise at several scales. Rubble and small stones at the foot of every wall, plants in the cracks, dirt on ledges.
- Things people would have left there, built from many small parts, worn and a little askew.
- Warm small lamps (k.light with k.bulb) in caves, huts and tunnels.
- Six or more SHOTS: from standing height (z 1), from the truck's height (z .1 to .2), and into each cave.

Budget per region: 140 rocks of .24 m and up, 1100 smaller ones, 150 000 triangles of buildings, 900 plants, 4 new scans.
