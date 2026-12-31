// The trucks of Rock Crawler and the parts that fit them: plain numbers, no drawing. `specOf` turns a truck
// and its parts into the v_ fields of the simulation (sim/state.blood).
//
// Only the pickup's tyres and outside sizes come from photos of a real truck. Every other size, all weights,
// springs, motors and grips here are estimates for a truck of this size, not measurements.

import { TRUGGY } from './trucks-truggy-spec.js';

const mirrored = (rows) => rows.flatMap(([x, y, z]) => [[x, y, z], [-x, y, z]]);

// size: millimetres. base = half the wheelbase, track = middle of the truck to the middle of a tyre, tyre = radius,
// width = of a tyre, cg = height of the balance point above level ground, axle = height of the axles at rest.
// mass and axle (one axle with its wheels) in grams. gyration: millimetres, how far out the weight sits when it
// pitches, yaws and rolls. Per axle: spring N/m, damping N s/m, tilt N m/rad, tiltDamping N m s/rad, travel mm
// each way, tiltMax rad. axleI and driveI kg m², stall N m at the wheels and free rad/s at two cells.
// body: points that can scrape, right half only: x, height, z to the rear, read off the
// drawn models. mounts, the same way: rack roof height, z, half width, half length; lightbar height, z; spare middle height, z,
// top, rear end; snorkel top, x, z; bumper underside, front end.
export const VEHICLES = {
  pickup: {
    name: 'Pickup', about: 'The all-rounder: steady on rocks and easy to drive.',
    size: { base: 70, track: 48.5, tyre: 32, width: 24.5, cg: 41, axle: 31, length: 185 },
    mass: 420, gyration: [Math.sqrt(1300 / 0.42), Math.sqrt(1800 / 0.42), Math.sqrt(500 / 0.42)],
    axle: 100, axleI: 0.0002, spring: 260, damping: 3.2, tilt: 0.16, tiltDamping: 0.0022, travel: 8.5, tiltMax: 0.42,
    driveI: 0.0005, stall: 0.45, free: 52,
    body: [[20, 30, -18], [20, 30, 14], [38, 34, -20], [38, 34, 12], [14, 29, -42], [16, 31, 42], [12, 44, -92], [30, 58, -96], [29, 74, -94], [30, 52, 87], [30, 68, 88], [35, 105, -36], [36, 105, 18], [20, 88, 60]],
    mounts: { rack: [108, -9, 31, 24], lightbar: [111, -33], spare: [98, 67, 118, 99], snorkel: [118, 38, -29], bumper: [44, -106] },
    defaults: { build: {} },
  },
  scout: {
    name: 'Scout', about: 'Short and light: turns tight and fits between rocks.',
    size: { base: 59, track: 46, tyre: 29, width: 22, cg: 40, axle: 28, length: 150 },
    mass: 360, gyration: [48, 55, 33],
    axle: 85, axleI: 0.00016, spring: 230, damping: 2.8, tilt: 0.14, tiltDamping: 0.002, travel: 8, tiltMax: 0.42,
    driveI: 0.0004, stall: 0.42, free: 53,
    body: [[17, 27, -15], [17, 27, 14], [38, 36, -17], [38, 36, 8], [14, 29, -30], [17, 45, -80], [46, 66, -76], [24, 82, -66], [33, 46, 76], [45, 72, 74], [38, 78, 30], [32, 105, -16], [32, 105, 18], [30, 100, 36]],
    mounts: { rack: [107, -2, 30, 18], lightbar: [107, -19], spare: [66, 88, 94, 98], snorkel: [115, 39, -18], bumper: [45, -93] },
    defaults: { build: {} },
  },
  buggy: {
    name: 'Rock buggy', about: 'Big wheels, long travel and steering at both ends.',
    size: { base: 77.5, track: 56, tyre: 36, width: 30, cg: 37, axle: 35, length: 190 },
    mass: 470, gyration: [59, 70, 38],
    axle: 115, axleI: 0.00028, spring: 190, damping: 3, tilt: 0.12, tiltDamping: 0.0024, travel: 14, tiltMax: 0.55,
    driveI: 0.0007, stall: 0.55, free: 45,
    body: [[17, 34, -18], [17, 34, 8], [37, 37, -22], [37, 37, 18], [16, 40, -32], [16, 45, 40], [17, 51, -97], [13, 76, -105], [28, 76, -95], [40, 75, -45], [17, 51, 92], [25, 76, 100], [30, 104, -18], [30, 105, 24]],
    mounts: { rack: [103, 4, 25, 21], lightbar: [99, -30], spare: [100, 70, 128, 104], snorkel: [116, 37, -20], bumper: [58, -118] },
    defaults: { build: { rear: 'tight' } },
  },
  racer: {
    name: 'Desert racer', about: 'Fast and soft: made for sand and open ground.',
    size: { base: 82.5, track: 54, tyre: 31, width: 22, cg: 37, axle: 30, length: 215 },
    mass: 440, gyration: [63, 74, 36],
    axle: 95, axleI: 0.00021, spring: 170, damping: 2.9, tilt: 0.13, tiltDamping: 0.0022, travel: 13, tiltMax: 0.42,
    driveI: 0.00045, stall: 0.33, free: 78,
    body: [[17, 30, -20], [17, 30, 14], [39, 37, -32], [40, 38, 24], [10, 43, -106], [22, 60, -113], [33, 73, -113], [52, 74, -80], [10, 56, 108], [48, 74, 108], [52, 74, 60], [20, 119, -14], [35, 110, -6], [35, 110, 26]],
    mounts: { rack: [111, 4, 30, 19], lightbar: [113, -12], spare: [97, 82, 118, 112], snorkel: [120, 44, -12], bumper: [47, -125] },
    defaults: { build: {} },
  },
  van: {
    name: 'Camper van', about: 'Tall and heavy: take side slopes slowly.',
    size: { base: 72, track: 47, tyre: 30, width: 22, cg: 51, axle: 29, length: 195 },
    mass: 520, gyration: [60, 68, 40],
    axle: 100, axleI: 0.0002, spring: 330, damping: 3.9, tilt: 0.3, tiltDamping: 0.0032, travel: 8, tiltMax: 0.38,
    driveI: 0.00046, stall: 0.5, free: 48,
    body: [[17, 28, -17], [17, 28, 12], [39, 37, -30], [39, 37, 4], [42, 41, 25], [17, 46, -95], [16, 54, -101], [41, 69, -97], [37, 121, -82], [24, 129, 4], [28, 127, 86], [37, 118, 94], [31, 47, 101], [42, 72, 97]],
    mounts: { rack: [123, -44, 33, 31], lightbar: [125, -80], spare: [80, 108, 109, 119], snorkel: [134, 45, -64], bumper: [46, -113] },
    defaults: { build: {} },
  },
  crew: {
    name: 'Crew cab', about: 'Long and calm, but hangs up on its belly.',
    size: { base: 74, track: 48.5, tyre: 31, width: 24, cg: 43, axle: 30, length: 205 },
    mass: 460, gyration: [61, 72, 36],
    axle: 100, axleI: 0.0002, spring: 285, damping: 3.5, tilt: 0.19, tiltDamping: 0.0025, travel: 8, tiltMax: 0.38,
    driveI: 0.0005, stall: 0.46, free: 51,
    body: [[17, 29, -20], [17, 29, 0], [17, 29, 14], [39, 38, -28], [39, 38, 20], [16, 47, -92], [15, 51, -105], [54, 72, -92], [52, 70, 50], [29, 49, 110], [38, 85, 104], [52, 64, 102], [35, 113, -20], [35, 113, 38]],
    mounts: { rack: [113, 9, 30, 24], lightbar: [115, -19], spare: [99, 74, 112, 104], snorkel: [123, 42, -20], bumper: [49, -113] },
    defaults: { build: {} },
  },
  truggy: TRUGGY,
};

const extra = (label, about) => ({ label, options: { no: { label: 'No', about: 'Leave it off.' }, yes: { label: 'Yes', about } } });

/** What the garage offers. The usual option is `stock` or `standard`, or else the first. */
export const PARTS = {
  tyres: { label: 'Tyres', options: {
    mud: { label: 'Mud', about: 'Deep lugs: best in mud, fine everywhere else.' },
    trail: { label: 'All-terrain', about: 'Even on every ground, a bit better on dirt, gravel and road.' },
    sticky: { label: 'Soft rock', about: 'Soft rubber: best on rock and road, poor in mud, sand and snow, so-so on dirt.' },
    paddle: { label: 'Sand', about: 'Paddles that dig into sand and loose snow, but slip on rock.' },
    studs: { label: 'Studs', about: 'Metal studs for ice and snow, a bit slippery on rock and road.' },
    slick: { label: 'Road', about: 'Smooth: best on road and wood, good on dry rock, bad on dirt, grass, sand, mud and snow.' },
  } },
  size: { label: 'Tyre size', options: {
    small: { label: 'Small', about: 'Lower and harder to tip, slower, but pulls harder.' },
    standard: { label: 'Standard', about: 'The size it came with.' },
    large: { label: 'Large', about: 'Climbs steps better and drives faster, but is heavier and tips sooner.' },
    huge: { label: 'Huge', about: 'Rolls over almost anything. Heavy, pulls less and tips a lot sooner.' },
  } },
  width: { label: 'Tyre width', options: {
    narrow: { label: 'Narrow', about: 'Light and digs in, less grip on loose ground.' },
    standard: { label: 'Standard', about: 'The width it came with.' },
    wide: { label: 'Wide', about: 'More grip on sand, mud and snow, harder to tip, a bit less nimble.' },
  } },
  motor: { label: 'Motor', options: {
    stock: { label: 'Standard', about: 'A bit of both.' },
    torque: { label: 'Strong', about: 'Pulls harder, drives slower.' },
    speed: { label: 'Fast', about: 'Drives faster, pulls less.' },
  } },
  battery: { label: 'Battery', options: {
    '2s': { label: '2 cells', about: 'Light, and lasts longer.' },
    '3s': { label: '3 cells', about: 'Half as fast again and stronger, but heavier and empty sooner.' },
  } },
  springs: { label: 'Springs', options: {
    soft: { label: 'Soft', about: 'Follows rough ground, leans more.' },
    stock: { label: 'Standard', about: 'Good for most ground.' },
    firm: { label: 'Firm', about: 'Leans less, bounces more.' },
  } },
  lift: { label: 'Lift', options: {
    none: { label: 'None', about: 'Body at its usual height.' },
    '5mm': { label: '5 mm', about: 'More room under the body, but it tips sooner.' },
  } },
  weights: { label: 'Axle weights', options: {
    none: { label: 'None', about: 'Light axles.' },
    brass: { label: 'Brass', about: 'Heavy axles: harder to tip over.' },
  } },
  rear: { label: 'Rear steering', only: ['buggy'], options: {
    off: { label: 'Off', about: 'Only the front wheels steer.' },
    tight: { label: 'Tight', about: 'Rear wheels turn the other way: very tight turns.' },
    crab: { label: 'Crab', about: 'Rear wheels turn the same way: moves sideways, turns wide.' },
  } },
  rack: extra('Roof rack', 'Looks the part, but puts weight up high.'),
  lightbar: extra('Light bar', 'Bright lights on the roof.'),
  spare: extra('Spare wheel', 'A real wheel on the back, and its weight.'),
  snorkel: extra('Snorkel', 'Drives through deeper water.'),
  bumper: extra('Winch bumper', 'A strong bumper with a winch. Some weight, low at the front.'),
};

const fits = (part, vehicle) => !PARTS[part].only || PARTS[part].only.includes(vehicle);
const known = (vehicle) => (Object.hasOwn(VEHICLES, vehicle) ? vehicle : 'pickup');

/** The parts a truck comes with. Parts that do not fit it are left out. */
export function DEFAULT_BUILD(vehicle) {
  vehicle = known(vehicle);
  const own = VEHICLES[vehicle].defaults.build, build = {};
  for (const [part, { options }] of Object.entries(PARTS)) if (fits(part, vehicle)) build[part] = own[part] ?? ['stock', 'standard'].find((id) => id in options) ?? Object.keys(options)[0];
  return build;
}
for (const [vehicle, v] of Object.entries(VEHICLES)) v.defaults.build = DEFAULT_BUILD(vehicle);

// Grip against the usual tyre. Road counts for wooden decks too.
const GRIPS = {
  mud: { rock: 1, sand: 1, mud: 1, gravel: 1, water: 1, road: 1, snow: 1, ice: 1, dirt: 1, grass: 1 },
  trail: { rock: 1, sand: 0.95, mud: 0.88, gravel: 1.08, water: 1, road: 1.06, snow: 0.96, ice: 1, dirt: 1.06, grass: 1.03 },
  sticky: { rock: 1.15, sand: 0.85, mud: 0.75, gravel: 0.95, water: 1.1, road: 1.12, snow: 0.85, ice: 1.1, dirt: 0.95, grass: 0.92 },
  paddle: { rock: 0.8, sand: 1.35, mud: 1.15, gravel: 1, water: 0.85, road: 0.8, snow: 1.2, ice: 0.8, dirt: 1, grass: 1.02 },
  studs: { rock: 0.88, sand: 0.95, mud: 0.95, gravel: 0.95, water: 0.9, road: 0.8, snow: 1.3, ice: 2.2, dirt: 0.97, grass: 1.05 },
  slick: { rock: 1.07, sand: 0.7, mud: 0.6, gravel: 0.85, water: 0.85, road: 1.2, snow: 0.6, ice: 0.85, dirt: 0.76, grass: 0.66 },
};
// Tyre sizes: millimetres on the radius, and how far the body has to go up to clear them.
const SIZES = { small: { r: -3, lift: 0 }, standard: { r: 0, lift: 0 }, large: { r: 3, lift: 2 }, huge: { r: 6, lift: 5 } };
// Tyre widths, and what they do to the grip.
const WIDTHS = {
  narrow: { by: 0.8, grip: { dirt: 0.97, grass: 0.97, sand: 0.92, mud: 0.95, snow: 0.94, water: 1.03 } },
  standard: { by: 1, grip: {} },
  wide: { by: 1.25, grip: { dirt: 1.04, grass: 1.04, sand: 1.1, mud: 1.07, snow: 1.1, gravel: 1.03 } },
};
const MOTORS = { stock: { stall: 1, free: 1 }, torque: { stall: 1.35, free: 0.8 }, speed: { stall: 0.8, free: 1.3 } };
// Coulombs: 550 mAh and 450 mAh.
const BATTERIES = { '2s': { cells: 2, capacity: 1980 }, '3s': { cells: 3, capacity: 1620 } };
const SPRINGS = { stock: { k: 1, travel: 1 }, soft: { k: 0.6, travel: 1.15 }, firm: { k: 1.7, travel: 0.9 } };
const REAR = { off: 0, tight: -0.7, crab: 0.6 };
// Lift and brass weight per axle; how much of the weight rides on the springs; a wheel with its tyre (g).
const LIFT = 5, BRASS = 25, CARRIED = 0.75, WHEEL = 24, ROOM = 48;

/**
 * The numbers of a truck with these parts: `sim` for the simulation, `grips` against the usual tyre, mass g, cg mm (the height
 * of `sim.pos` above level ground), rise mm (the same without the weight of any parts, where the drawing has its middle),
 * tyre, base, track and width m, topSpeed m/s (low gear 0.6, high 1.5 times), cells, depth m of water that drowns it.
 * Anything missing or unknown in `build` is the truck's usual part.
 */
export function specOf(vehicle, build) {
  vehicle = known(vehicle);
  const v = VEHICLES[vehicle], { base, cg: cg0 } = v.size, b = DEFAULT_BUILD(vehicle);
  for (const part of Object.keys(b)) {
    let id = build?.[part]; if (typeof id === 'boolean') id = id ? 'yes' : 'no';
    if (id !== undefined && Object.hasOwn(PARTS[part].options, id)) b[part] = id;
  }
  const motor = MOTORS[b.motor], battery = BATTERIES[b.battery], springs = SPRINGS[b.springs], m = v.mounts;
  const { r: bigger, lift: clear } = SIZES[b.size], { by, grip } = WIDTHS[b.width], tyre = v.size.tyre + bigger, width = v.size.width * by, track = v.size.track + (width - v.size.width) / 2;
  // The body goes up on its axles by `lift`, and everything but the ground by the tyre as well.
  const lift = (b.lift === '5mm' ? LIFT : 0) + clear, up = lift + bigger;

  // Raise the body: only what the springs carry moves up.
  const above = (cg0 - v.size.tyre) / CARRIED, rise = cg0 + bigger + CARRIED * lift;
  const lifted = v.mass * CARRIED * (1 - CARRIED) * ((above + lift) ** 2 - above ** 2);
  // What the parts weigh, in grams, and where: out to the side (both sides), height, to the rear.
  const added = [], points = v.body.map(([x, y, z]) => [x, y + up, z]), put = (g, x, y, z) => added.push({ g, x, y: y + up, z }), touch = (x, y, z) => points.push([x, y + up, z]);
  // Wheels: weight against the usual ones, goes with the rubber on them.
  const ratio = (tyre / v.size.tyre) ** 2 * by, wheel = WHEEL * (ratio - 1);
  if (wheel) for (const z of [-base, base]) added.push({ g: 2 * wheel, x: track, y: tyre, z });
  if (battery.cells === 3) put(12, 8, cg0, 0);
  if (b.rack === 'yes') { const [y, z, x, l] = m.rack; put(14, x * 0.7, y + 6, z); touch(x, y + 9, z - l); touch(x, y + 9, z + l); }
  if (b.lightbar === 'yes') { const [y, z] = m.lightbar; put(6, 14, y, z); touch(27, y + 5, z); }
  if (b.spare === 'yes') { const [y, z, top, end] = m.spare; put(WHEEL * ratio, 10, y, z); touch(18, top + bigger, z); touch(12, y, end + bigger); }
  if (b.snorkel === 'yes') { const [top, x, z] = m.snorkel; put(4, x, top - 20, z); touch(x, top, z); }
  if (b.bumper === 'yes') { const [low, z] = m.bumper; put(18, 10, low + 10, z + 15); touch(13, low + 2, z + 3); }
  if (b.weights === 'brass') for (const z of [-base, base]) added.push({ g: BRASS, x: track * 0.6, y: tyre, z });

  // The balance point moves up or down with them. Lengthways it is kept in the middle.
  const mass = added.reduce((sum, p) => sum + p.g, v.mass), cg = added.reduce((sum, p) => sum + p.g * p.y, v.mass * rise) / mass;
  // Turning inertia in g mm²: the bare truck about the new balance point, plus the parts.
  const own = v.gyration.map((r) => v.mass * r * r), down = v.mass * (rise - cg) ** 2, turning = (f) => added.reduce((sum, p) => sum + p.g * f(p), 0);
  const pitch = own[0] + lifted + down + turning((p) => (p.y - cg) ** 2 + p.z ** 2);
  const yaw = own[1] + turning((p) => p.x ** 2 + p.z ** 2);
  const roll = own[2] + lifted + down + turning((p) => (p.y - cg) ** 2 + p.x ** 2);

  const heavy = b.weights === 'brass' ? BRASS : 0, sag = 1.2 * mass / 420, damp = Math.sqrt(springs.k);
  const scrapes = mirrored(points).map((p) => [...p, 0]);
  for (const [z, kind] of [[-base, 1], [base, 2]]) scrapes.push([0, tyre - 13, z, kind], [24, tyre - 6, z, kind], [-24, tyre - 6, z, kind]);
  if (scrapes.length > ROOM) throw new Error(`too many points on ${vehicle}`);
  const free = v.free * motor.free, stall = v.stall * motor.stall, volts = battery.cells / 2;
  // Full stick on three cells or the strong motor: no harder than keeps the front wheels down.
  const punch = battery.cells > 2 || b.motor === 'torque' ? 0.5 * 9810 * base / cg / tyre : 1e4;
  const sim = {
    v_mass: mass / 1e3, v_i_pitch: pitch / 1e9, v_i_yaw: yaw / 1e9, v_i_roll: roll / 1e9,
    v_cg: cg / 1e3, v_tyre: tyre / 1e3, v_row: width * 0.4 / 1e3, v_base: base / 1e3, v_track: track / 1e3, v_axle_y: (tyre - sag - cg) / 1e3,
    v_axle_m: (v.axle + heavy + 2 * wheel) / 1e3, v_axle_i: v.axleI + (heavy * (track * 0.6) ** 2 + 2 * WHEEL * (ratio * track ** 2 - v.size.track ** 2)) / 1e9,
    v_spring: v.spring * springs.k, v_spring_c: v.damping * damp, v_tilt_k: v.tilt * springs.k, v_tilt_c: v.tiltDamping * damp,
    v_travel: v.travel * springs.travel / 1e3, v_tilt_max: v.tiltMax,
    v_drive_i: v.driveI + 4 * 0.7 * WHEEL * (ratio * tyre ** 2 - v.size.tyre ** 2) / 1e9, v_stall: stall, v_free: free, v_punch: punch, v_cells: battery.cells, v_capacity: battery.capacity,
    v_rear_steer: REAR[b.rear] ?? 0, v_scrape_n: scrapes.length, v_scrape: scrapes.flat(),
  };
  return {
    sim, grips: Object.fromEntries(Object.entries(GRIPS[b.tyres]).map(([k, g]) => [k, g * (grip[k] ?? 1)])), mass, cg, tyre: tyre / 1e3, base: base / 1e3, track: track / 1e3, width: width / 1e3, rise,
    // Full stick on level rock with a full pack, less what rolling takes.
    topSpeed: free * tyre / 1e3 * (1.0375 * volts - 0.042 / stall), cells: battery.cells, depth: b.snorkel === 'yes' ? 0.095 : 0.075,
  };
}
