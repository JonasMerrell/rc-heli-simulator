// The numbers of the trail truggy for `VEHICLES` (vehicles.js) and its usual looks for `USUAL` (looks.js).
// Wheelbase, track and tyres are the maker's for this chassis; the body sizes are read off photos of a real one.
// Weight, balance, springs and motor are estimates.
export const TRUGGY = {
  name: 'Trail truggy', about: 'A light printed shell on small wheels: nimble, but big rocks stop it sooner.',
  size: { base: 67, track: 43.5, tyre: 24, width: 17, cg: 39, axle: 23, length: 210 },
  mass: 330, gyration: [49, 57, 32],
  axle: 75, axleI: 0.00013, spring: 215, damping: 2.6, tilt: 0.14, tiltDamping: 0.0019, travel: 8, tiltMax: 0.42,
  driveI: 0.00028, stall: 0.34, free: 64,
  body: [[13, 28, -24], [13, 28, 16], [35, 40, -38], [35, 40, 25], [18, 44, -80], [14, 50, -101], [18, 60, -96], [26, 69, -106], [29, 42, 106], [20, 73, 100], [3, 72, 118], [31, 110, -15], [31, 110, 26]],
  mounts: { rack: [112, 5, 26, 18], lightbar: [114, -14], spare: [100, 76, 109, 100], snorkel: [121, 36, -14], bumper: [46, -119] },
  defaults: { build: {} },
};
export const TRUGGY_LOOKS = { paint: '#5f6b45', roof: '#5f6b45', rims: 'yellow', tyres: 'trail' };
