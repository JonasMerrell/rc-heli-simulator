# Rock Crawler in Blood

The game of `web/`, written in Blood with all of its detail: one code base for a program on a computer, an app for Android and
one HTML file in the browser. Since 2027-01-01 this is the version at `/crawler`; the three.js version in `web/` can be put back
with one command and drives in the same rooms.

```bash
native/tools/build.sh desktop   # native/build/rock-crawler/rock-crawler.sh, for a Linux PC with OpenGL ES 3 and SDL2
native/tools/build.sh web       # native/build/crawler.html, everything in one file
native/tools/build-android.sh   # native/build/rock-crawler-android.apk, for 64-bit ARM with Android 9 or newer; its head says what it needs
native/tools/release.sh         # all three for a release, in native/build/release
native/tools/build.sh shot      # draws and plays without a window, for comparing
native/tools/publish.sh         # puts native/build/crawler.html at /crawler
native/tools/publish.sh three   # puts the three.js page back that was there before
python3 native/tools/thin.py    # the shapes with fewer triangles; again after a map in assets/sites has changed
```

It needs Blood 0.0.25, Node with the packages of this project, and clang. `SDL2_LIB=<file>` puts an SDL2 beside the
program. The program takes `--data`, `--size`, `--scale` and `--windowed`; F11 fills the screen.
`SYSROOT=<folder>` makes a program that also runs on older systems, from Ubuntu 22.04 on.

## What is where

| Folder | |
|---|---|
| `../sim` | the physics, the same files as the browser version |
| `game` | maps, light, water, tracks, splashes, animals, cameras, everything that is drawn |
| `craft` | all vehicles and their parts, built from numbers; `data/craft.bin` holds the shapes that were scanned or drawn |
| `sound`, `menu`, `net` | the mixer; menu, garage, controls and button mapping; the protocol of `tools/serve.py` |
| `play` | puts these together: one frame of the game, without knowing where it runs |
| `desktop`, `android` | the window with SDL2, for Linux and Android; what makes an app of it |
| `web` + `host` | the page, whose JavaScript only passes on WebGL calls, input, sound and messages |
| `shot`, `tools` | comparing: the same script played in both versions, pictures and times |

## Graphics

The Graphics page of the menu has High, Medium and Low, and every row of them can be changed by itself: shapes, plants and small stones,
sharpness, less sharpness when slow, smooth edges, shadows, water, splashes and dust, shading in corners, glow, reflections,
dust in the light, film look, and the most pictures a second. F3 shows how fast it runs, and once more the slowest pictures, processor
time, triangles, draw calls and size.

Shapes with fewer triangles follow the Miyoo version. For the maps they are made beforehand (`thin/`, 9 MB): ground and buildings get
lists of triangles from fine to coarse, plants fewer and bigger leaves and, far away, pictures from all sides. The game picks by distance. Vehicles
are thinned when they are built (`craft/src/thin.blood`; up to about 0.15 s in the browser). Triangles for one picture:

| | Full | Reduced | Fewest |
|---|---|---|---|
| Crawler park, driving | 1.98 M | 0.47 M | 0.31 M |
| Crawler park, all of it in view | 3.60 M | 0.96 M | 0.71 M |
| Back garden, driving | 0.60 M | 0.24 M | 0.19 M |
| Winter pass, driving | 0.72 M | 0.60 M | 0.41 M |
| Rocky coast, driving | 0.70 M | 0.54 M | 0.39 M |

These are with a full pickup, drawn twice for its shadow (46,000 triangles; 28,000 reduced, 21,000 fewest).

## Compared with the three.js version

Matches, checked with pictures from the same places or the same keys played in both:

- all four maps with baked light, sun and shadows, plants, animals, water, prints in sand and snow, dirt and splashes
- all eight vehicles with paint finishes, tyres and extras (a choice of the options, not every combination); each stands and drives as there, to a millimetre in short drives; after a hard hit the two part ways a little
- three cameras, headlights, high, medium and low detail, and a picture that gets less sharp when the computer is slow
- menu, garage, settings, keyboard, mouse, controller in the menu and while driving, touch sticks
- driving together: both versions in one room, with names, lights, pushing, joining and leaving
- the kept settings have the same names and form; a page at the same address takes them over

Different:

- Low has the same colours as High; in the three.js version bright sand turns orange there.
- The menu is 450 wide instead of 410, for the Graphics tab. A controller's buttons work in the menu at once, and it has a keyboard on the screen for typing.
- The mean brightness is measured with the driver's own small pictures, so it can be a few per cent off in some views on a computer.
- The program has a full screen button that the page only shows on touch screens. The page draws its own thin scroll bars.
- An open list in the menu has a look of its own, because every browser draws its own.
- The truck does not get louder for a moment with a click when a tyre sound starts, as it does in Chromium. Otherwise the sound is as loud as there to within 0.1 dB in 20 scenes.
- A map's picture in the menu keeps its size under the mouse; in the three.js version it jumps.
- While a map is built (1.5 to 2.7 s on a computer) the picture stands still.
- Falling off an edge: the physics (`sim/`, used by both versions) pushes a part that got into the side of a wall out sideways, not up over the top. What hangs over the truck stays "above" until the truck is really on top of it; that half is only in this version. `shot falls <maps> <trucks> <map> [vehicle] [how many]` drives a vehicle off many edges and counts how often it is thrown.

Not done or not tried:

- Button mapping, the radio set-up and typing are covered by tests of their own and by pictures of the pages, not by playing both versions side by side.
- Screen readers: the page keeps invisible real elements in step with the menu. Checked by their roles, not with a real screen reader. The program has none.
- Not tried on a real phone, in Firefox or Safari, with a real controller or radio, or with ears on real speakers.
- The program was tried in a virtual window with software drawing, and on the graphics chip without a window.
- Android: tried on an emulator with Android 15, with touch, its keyboard, leaving and coming back, and driving in a room. Not on a real phone, not with a controller there, and how fast it runs on a phone is not known. It starts with low detail.
- Windows and Mac: no builds yet.

## Numbers

1920 x 1080, high detail, driving, Tesla P4 shared with other work, one page in Chromium, two runs of 300 frames for each map. The frame time
includes the graphics chip and moves by 1 to 2 ms from run to run; the time on the processor is steadier.

| | three.js page | Blood page | Blood program |
|---|---|---|---|
| Until you can drive: crawler park | 14.8 s | 7.7 s | 2.2 s |
| Until you can drive: the other maps | 10.8 to 11.9 s | 4.6 to 5.2 s | 1.3 to 1.8 s |
| One frame with its picture | 9.3 to 13.0 ms | 7.4 to 10.8 ms | 7.6 to 11.9 ms |
| of it on the processor | 4.8 to 6.1 ms | 2.4 to 3.5 ms | 2.2 to 3.4 ms |
| Memory for the park, without the graphics chip | 270 to 290 MB | 256 MB | not measured |
| Size | 63.6 MB | 80.7 MB, 58 MB on the way | 63 MB folder |

In the park at 1920 x 1080, measured on 2027-01-01: High 11.2 ms, High with reduced shapes 8.8, Medium 7.6, Low 4.2, three.js High 14.4.

The sound is part of the Blood frame times; in the three.js version the browser mixes it on a thread of its own, which
is not counted. Seven changes of map in a row leave the memory where it was.
