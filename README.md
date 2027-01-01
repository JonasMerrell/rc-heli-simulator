<img src="assets/icon.svg" width="64" height="64" alt="">

# RC flight simulator and Rock Crawler

Two separate apps built from one project:

| App | File | What |
|---|---|---|
| RC flight simulator | `dist/heli-sim.html` | The GooSky Legend S1 helicopter and the Flite Test Mighty Mini Tiny Twig airplane |
| Rock Crawler | `dist/rock-crawler.html` | 1/24 crawlers, the owner's own and six more, and the owner's 3D printed tank, on an indoor park and outdoor maps, alone or together |

Rock Crawler is ready to play under [Releases](https://github.com/JonasMerrell/rc-heli-simulator/releases): for Android, for Linux and as one
HTML file. These come from `native/`, where all of the crawler is written in Blood; its [README](native/README.md) tells more. `web/` has the older version with three.js.

Open either in Chrome, Edge or Firefox. Each is one file and needs no server or internet. They keep their own settings
and radio setup.

The physics, flight controller and lessons are written in [Blood](https://github.com/anomalyco/blood) and compiled to
WebAssembly. The page around them (three.js) draws the models, reads the radio and makes the sound. `web/main.js` is
the page of the flight simulator, `web/drive.js` that of the crawler. They share the rest; `CRAWLER` marks what belongs to only one.

## Radio

Use a transmitter with a USB joystick mode, a USB simulator dongle or a gamepad, and set it up under
Radio in the menu. The keyboard works too: W/S collective, A/D rudder, arrows cyclic, Space throttle hold.
For the airplane: W/S throttle, A/D rudder, arrows ailerons and elevator, Space cuts the motor.

In Rock Crawler you pick a map, build a truck in the garage and drive; there are no lessons. Controls in the menu shows the keys and a
picture of the controller for each of its three layouts: stick or triggers, triggers only (the left stick just steers), and like a
radio. For a controller that sends something odd, Your own maps every stick and button by hand; each controller keeps its own. The camera goes around, up and down in every view; Setup can turn both directions around.

Up to eight people can drive together: everyone opens the page from the same `tools/serve.py` and joins under Players in the menu.
The server only passes messages on. Every page works out its own truck, sees the others about a tenth of a second late, and can bump into and push them.
Whoever can open the page can join, so keep it on a network you trust. The page also works from a file; then type the server's address under Players.
C or the View button changes the camera: standing still, behind the model, or FPV on board. Setup has the FPV tilt and field of view.

## Build and test

Needs Blood 0.0.25, Clang with `wasm-ld`, and Node.

```sh
npm install
npm run build    # writes both apps; `npm run build crawler` or `npm run build flight` writes one
blood test       # flies and drives the models through their tests
```

## Where things are

| Path | What |
|---|---|
| `sim/state.blood` | S1 constants and the simulation state |
| `sim/rotor.blood` | Rotor aerodynamics, motor, governor, battery |
| `sim/control.blood` | Flight controller and the instructor's autopilot |
| `sim/plane.blood` | Tiny Twig: wing, tail, propeller, ground contact, instructor |
| `sim/crawler.blood` | Rock crawler: tyres, axles, motor and drag brake |
| `sim/lessons.blood` | Lessons, handover and scoring |
| `sim/sim.blood` | Rigid body, ground contact, wind, exports |
| `sim/solids.blood` | What can be hit: boxes, rods and leaves |
| `web/drive.js` | Rock Crawler's page: driving, camera, garage, menu |
| `web/ground.js` | Grip of dirt, grass, sand, mud, snow and the rest |
| `web/vehicles.js`, `web/looks.js` | The trucks, their parts and what those do to the physics; the colours |
| `web/trucks*.js` | The trucks in 3D |
| `web/trucks-tank.js` | The tank, from its own print files; `tools/tank-mesh.mjs` packs those |
| `web/net.js`, `tools/serve.py` | Driving together: sending and smoothing positions, and the server in between; `node tools/net.test.mjs` tests both |
| `web/others.js`, `web/together.js` | The other players' trucks, names and shapes; the Players page |
| `web/pad.js` | Controller layouts and their picture |
| `web/mapping.js` | Mapping a controller yourself; `node tools/mapping.test.mjs` tests it with made-up odd controllers |
| `web/icons.js` | Pictures of controller buttons and keys |
| `web/menu-pad.js` | Using the menu with a controller |
| `web/page.js` | What both pages use: menu, full screen, radio setup |
| `web/` | Models, scenery, sound, input, menu |
| `web/crawler-audio.js`, `web/sounds.js` | What you hear in Rock Crawler: when each sound plays, and how it is made. No recordings |
| `web/fx.js` | What happens to the picture after drawing: shading in corners, reflections, blur, glow, film |
| `web/splash.js` | Water in the air: the sheets and drops wheels throw up, splashes, drips off the truck, a waterfall drumming on the roof |
| `web/life.js` | What the crawler does to the park: tyre prints, ripples, dust, dirt on the truck |
| `assets/sites/` | The packed sites, made by `tools/scenery` |
| `tools/scenery/` | Builds the sites in Blender from CC0 scans |

## Sites

A flying field, a backyard and a hangar for the flight simulator, and an indoor park for Rock Crawler. The flying sites are 3D models: you can fly around, behind, under and into
everything within the flying area. What lies beyond it is a path-traced picture.

`tools/scenery/sites.py` places each solid object and writes its collision shape in the same step. Walls, roofs,
beams and trunks are exact boxes and rods, props are covered by boxes fitted to their real shape, and leaves are
balls around the crown that catch the aircraft and let it sink through. Setup > Collision shapes outlines them.

`tools/scenery/build.sh` rebuilds the sites. That is only needed after changing them.

## What is measured and what is estimated

From GooSky: 290 mm main rotor, 53 mm tail rotor, 107 g, 278 x 54 x 88 mm, 2S 300 mAh, about 8 minutes
of flight, two direct-drive motors, and the airframe shape from the dimension drawing.

Estimated: rotor speeds, blade pitch range, motor constants, moments of inertia and controller gains.
GooSky does not publish them. Hover power is tuned so a pack lasts about 8 minutes. If the real heli
feels quicker or softer, change the rates and rotor speed under Setup, or the constants in `sim/state.blood`.

### Tiny Twig

From Flite Test: 743 mm span, 584 mm long, 270 g without battery, balance point 1.5 to 2 inches behind the
leading edge, 12° throws with 30% expo, 2S 650-850 mAh, Power Pack A (1806 motor, 6x3 propeller). The motor
is taken as 2280 kV, from the Radial version of that pack.

Measured from the product photo: 160 mm chord, tail and fin size, landing gear, colours.

Estimated: aerofoil, lift and drag, stall, propeller data, moments of inertia, trim, 48 g for the battery, and
that it has ailerons on the outer part of the wing. Its lift, glide and control strength are set to feel as
floaty and nimble as an owner describes it. Roll and pitch rates are set in °/s at full throttle under Setup
(600 and 320 to start with; Flite Test's 12° throws come to about 380 and 260); with no gyro, it turns slower
when it flies slower. If your own Twig is heavier or trimmed differently, change
the constants in `sim/plane.blood`.

### Rock crawler

Measured from the owner's photos, scaled by the 64 x 24.5 mm LGRP Swamp King M/T tyres: 140 mm wheelbase, 122 mm
over the tyres, about 107 mm high, and the look of every part.

Estimated: weight (420 g), balance point (41 mm up), springs, motor, gearing, steering angle and grip. The first
two decide when it tips over and the motor constants decide how fast it is, so those are worth measuring on the
real one. They are the pickup in `web/vehicles.js`; steering angle and grip are also under Setup.

Both axles are solid and all four wheels are locked together. Each tyre has 72 points that press into the ground
and hold until they slip. `tools/scenery/park/build.py` measures a 1 cm height map from the rocks that are drawn, so
the tyres stand on what you see. It has up to four levels, so you can drive over a bridge or cave and under it. Every tyre has
its own grip from the ground right under it (`web/ground.js`), with looser and firmer spots. A tyre that slips grips less, and on loose
ground a spinning one digs itself in. Those values are estimates.

The park is an invented indoor world of 18 x 14 m, in the spirit of Reactive Terrain RC's course
([their video](https://www.youtube.com/watch?v=WUclyWht9b4)). A lake with a village on stilts lies in the middle; around it are a
town with the skid pad, a quarry, a mountain with a mine, a gorge with a waterfall, a jungle temple, a sandstone canyon, dunes with
an oval, and a forest with a swamp. A road leads once around through all of them, and more than eighty side trails go over, under and
between them. `tools/scenery/park/README.md` tells how it is made. Water deeper than 7.5 cm drowns the truck and puts it back.
Three outdoor maps of 10 x 8 m join the park: a back garden at its real size, a winter pass with snow and ice, and a rocky coast. Each is a
file in `tools/scenery/park/worlds` with its shapes in `regions`; `WORLD=<name>` picks it when building.
The other six trucks, all parts and tyres, and what they do are estimates too, not measurements. `node tools/vehicles.test.mjs` drives them all.
The headlights and the two gears are additions: low
turns the wheels at 0.6 times the speed of the single gear it was tuned with, high at 1.5 times.

## Picture

The Detail setting picks how much is done. High has everything: soft shadows that widen with distance, shading in
corners, reflections on wet ground, haze, glow and an exposure that adapts in caves. Medium leaves out the
most expensive of these, low draws directly. If the frame rate drops, the picture is drawn at a lower resolution.
Light bounced between surfaces is calculated beforehand in Blender.

## Credits

Trees, rocks, surfaces, props and sky from [Poly Haven](https://polyhaven.com), CC0. `tools/scenery/fetch.py` lists them.

The cage and panels of the rock buggy: "SCX24 Buggy" by 1_24Buddy, [Printables](https://www.printables.com/model/1156782-scx24-buggy), CC BY 4.0, simplified and scaled to 95 %.

Letters: [Barlow Semi Condensed](https://github.com/jpt/barlow), SIL Open Font License 1.1.

## License

[MIT](LICENSE), except for the rock buggy's cage and panels (`web/trucks-buggy-mesh.js`, and in `native/craft/data/craft.bin`), which stay under
[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). The Poly Haven scans are CC0.
