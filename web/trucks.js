// Builds the trucks of Rock Crawler: buildTruck(vehicle, build, dirt). Bodies are in trucks-bodies.js and
// trucks-buggy.js and trucks-truggy.js, the running gear and tools in trucks-kit.js, the extras in trucks-extras.js. The tank
// goes its own way, in trucks-tank.js.
import * as THREE from 'three';
import { soil } from './life.js';
import { Part, plain, makeKit, finishMaterials, runningGear, chassis } from './trucks-kit.js';
import { pickup, scout, racer, crew, van } from './trucks-bodies.js';
import { buggy } from './trucks-buggy.js';
import { truggy } from './trucks-truggy.js';
import { buildTank } from './trucks-tank.js';
import { extras } from './trucks-extras.js';

// Millimetres, the same as in vehicles.js: half wheelbase, half track, tyre radius and width, height of the balance
// point and of the axles. shocks: height and place of their upper ends, front and rear.
// deck: height of the axles the chassis was drawn for, when it sits higher than usual.
const TRUCKS = {
  pickup: { body: pickup, base: 70, track: 48.5, tyre: 32, width: 24.5, cg: 41, axle: 31, looks: {} },
  scout: { body: scout, base: 59, track: 46, tyre: 29, width: 22, cg: 40, axle: 28, looks: { paint: '#d8b24a', roof: '#1f2123', rims: 'white', spare: true }, shocks: { front: [64, -50], rear: [66, 50] } },
  buggy: { body: buggy, base: 77.5, track: 56, tyre: 36, width: 30, cg: 37, axle: 35, looks: { paint: '#c9782b', roof: '#1f2123', rims: 'black' }, rearSteer: true, shocks: { x: 23, front: [84, -58], rear: [81, 58] } },
  racer: { body: racer, base: 82.5, track: 54, tyre: 31, width: 22, cg: 37, axle: 30, looks: { paint: '#3f6f9e', roof: '#ece6d8', rims: 'silver', tyres: 'trail' }, shocks: { front: [77, -66], rear: [93, 60] } },
  van: { body: van, base: 72, track: 47, tyre: 30, width: 22, cg: 51, axle: 29, looks: { paint: '#a8322a', roof: '#ece6d8', rims: 'silver', tyres: 'trail' } },
  crew: { body: crew, base: 74, track: 48.5, tyre: 31, width: 24, cg: 43, axle: 30, looks: { paint: '#8b8f91', roof: '#1f2123', rims: 'black', tyres: 'trail' } },
  truggy: { body: truggy, base: 67, track: 43.5, tyre: 24, width: 17, cg: 39, axle: 23, deck: 29, printed: true, blackGear: true, looks: { paint: '#5f6b45', roof: '#5f6b45', rims: 'yellow', tyres: 'trail' }, shocks: { x: 21, front: [66, -60], rear: [58, 45] }, wheel: { spokes: true, dusty: true } },
};
const SIZE = { small: [-3, 0], standard: [0, 0], large: [3, 2], huge: [6, 5] }, WIDTH = { narrow: 0.8, standard: 1, wide: 1.25 };

export function buildTruck(vehicle, build = {}, dirt = null) {
  if (vehicle === 'tank') return buildTank(build, dirt);
  const v = TRUCKS[vehicle] ?? TRUCKS.pickup, given = Object.fromEntries(Object.entries(build ?? {}).filter(([, x]) => x !== undefined && x !== null));
  const b = { paint: '#7f9b79', roof: '#ece6d8', trim: '#17181a', rims: 'heat', tyres: 'mud', finish: 'satin', weights: 'none', size: 'standard', width: 'standard', lift: 'none', ...v.looks, ...given };
  const [grow, own] = SIZE[b.size] ?? SIZE.standard, lift = (b.lift === '5' || b.lift === '5mm' ? 5 : 0) + own, R = v.tyre + grow, W = v.width * (WIDTH[b.width] ?? 1), track = v.track + (W - v.width) / 2;
  const k = makeKit(b, v), root = new THREE.Group(), mm = new THREE.Group(), level = v.cg + grow + 0.75 * lift; mm.scale.setScalar(0.001); mm.position.y = -level / 1000; root.add(mm);
  // `sprung` holds all that rides on the springs. In it a truck of any height has the measures of the plain one.
  const sprung = new THREE.Group(), up = grow + lift; sprung.position.y = up; mm.add(sprung);
  const opening = (z) => ({ z, y: v.axle - lift, rz: R + 10.5 + Math.max(0, grow) * 0.3 + Math.max(0, W - v.width) * 0.4, ry: Math.max(R + 11 - Math.max(0, -grow), v.tyre + 9 + lift), p: 2.8 });
  const p = new Part(sprung, k), at = v.body(p, k, { arches: [opening(-v.base), opening(v.base)], trim: Math.max(0, grow) * 0.8 + (b.width === 'wide' ? 1.2 : 0), grow, base: v.base });
  // Room behind the front tyres when they are turned all the way.
  const front = Math.max(-34, -(v.base - 0.71 * (R + track - v.track + 15.5 + W / 2)) + 1);
  const gearKit = v.blackGear ? { ...k, steel: plain('#2a2a2c', 0.32, 0.7), silver: k.black, purple: k.wireBlack, brass: k.plastic, white: k.plastic } : k;
  chassis(p, gearKit, { front, base: v.base, axle0: v.deck ?? v.axle, rails: vehicle !== 'buggy', rear: !!v.rearSteer, sliders: !['buggy', 'truggy'].includes(vehicle) });
  const gear = runningGear(mm, gearKit, { base: v.base, track, axle: v.axle + grow, axle0: v.deck ?? v.axle, pin: v.track - 15.5, sprung: up, rearSteer: v.rearSteer, shocks: v.shocks, wheel: { R, W, rimR: 16.8 * (v.tyre / 32) * (1 + (0.3 * grow) / v.tyre), ...v.wheel }, spring: ['racer', 'buggy'].includes(vehicle) ? k.orange : vehicle === 'crew' ? k.red : k.wireBlack, can: ['pickup', 'truggy'].includes(vehicle) ? k.black : k.silver });
  extras(p, k, at, { wheelAt: gear.wheelAt, holder: sprung, R, W, grow: Math.max(0, grow) });
  p.build(); soil(root, dirt ?? {}); finishMaterials(root);
  const place = ([x, y, z]) => [x / 1000, (y + up - level) / 1000, z / 1000];
  gear.update({ front_y: 0, rear_y: 0, front_tilt: 0, rear_tilt: 0, steer: 0, wheel_angle: 0 });
  return {
    root, wheels: gear.wheels, lens: k.lens, bright: b.lightbar ? 1.5 : 1, lamp: place(at.lamp), mount: place(at.mount), disc: { visible: false }, setColor() {}, setLight() {},
    update(sim) { gear.update(sim); },
    dispose() { const things = new Set(); root.traverse((o) => { if (!o.isMesh) return; things.add(o.geometry); for (const m of [o.material].flat()) { things.add(m); if (m.map) things.add(m.map); } }); for (const t of things) t.dispose(); },
  };
}
