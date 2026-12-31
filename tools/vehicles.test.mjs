// Drives every truck of web/vehicles.js, with every mix of parts that changes how it moves, in the real simulation.
//   blood build heli.export_step --target wasm32-unknown-unknown --emit cdylib -o dist/heli.wasm
//   node tools/vehicles.test.mjs [pickup scout ...] [all]          WASM=<file> tries another build
// `all` takes every tyre size and width with every other mix (several minutes for each truck); without it each mix gets one of them.
import { readFileSync } from 'node:fs';
import { layout } from './layout.mjs';
import { loadCore } from '../web/core.js';
import { DEFAULT_BUILD, PARTS, VEHICLES, specOf } from '../web/vehicles.js';

const root = `${import.meta.dirname}/..`, every = process.argv.includes('all'), wanted = process.argv.slice(2).filter((a) => a !== 'all'), RAD = Math.PI / 180;
const sim = await loadCore(readFileSync(process.env.WASM ?? `${root}/dist/heli.wasm`), layout(`${root}/sim/state.blood`));
const cars = Object.keys(VEHICLES).filter((k) => !wanted.length || wanted.includes(k));
let checks = 0, bad = 0;
const check = (ok, what) => { checks++; if (!ok) { bad++; console.log(`FAIL ${what}`); } };

const flat = () => 0;
const rise = (deg) => (x, z) => Math.max(-z * Math.tan(deg * RAD), 0);
const side = (deg) => (x) => x * Math.tan(deg * RAD);
// Bumps up to about 3 cm high, the same every time.
const rough = (x, z) => 0.012 * (Math.sin(x * 23 + 1) * Math.sin(z * 19) + 0.6 * Math.sin(x * 41 + z * 37)) + 0.006;

function ready(vehicle, build = {}, { gear = 1, grip = 1.05, x = 0, z = 0, roll = 0 } = {}) {
  const spec = specOf(vehicle, build);
  Object.assign(sim, spec.sim, { cfg_plane: 2, cfg_steer: 0.6, cfg_grip: grip, cfg_expo: 0.4, cfg_limit: 500, cfg_ceiling: 40, cfg_gear: gear, in_roll: 0, in_pitch: 0, in_hold: 0, ground_grip: 1, ground_drag: 0 });
  sim.start(0, false);
  sim.pos.set([x, 0.1, z]); sim.quat.set([0, 0, Math.sin(roll / 2), Math.cos(roll / 2)]);
  return spec;
}
const upright = () => 1 - 2 * (sim.quat[0] ** 2 + sim.quat[2] ** 2);
/** Tilts the ground under a standing truck, slowly, with rubber that never slips: the angle where it goes over. */
function tipping(vehicle, build) {
  ready(vehicle, build, { grip: 4 }); drive(1, flat);
  let a = 0; while (a < 80 && upright() > Math.cos((a + 30) * RAD)) { a += 0.5; drive(0.16, side(a)); }
  return a;
}
const speed = () => Math.hypot(...sim.vel);
const finite = () => [...sim.pos, ...sim.vel, ...sim.quat, ...sim.omega, sim.wheel, sim.front_y, sim.rear_y, sim.front_tilt, sim.rear_tilt, sim.volts].every(Number.isFinite);
/** Drives on over a height function, handing over the ground as the page does. Returns the most of what `look` gives. */
function drive(seconds, land, look = () => 0) {
  let most = -Infinity, i0 = NaN, j0 = NaN;
  for (let n = Math.round(seconds / 0.02); n > 0; n--) {
    const i = Math.floor(sim.pos[0] * 100) - 32, j = Math.floor(sim.pos[2] * 100) - 32;
    if (i !== i0 || j !== j0) {
      sim.patch_x = i / 100; sim.patch_z = j / 100; const p = sim.patch;
      for (let b = 0; b < 64; b++) for (let a = 0; a < 64; a++) p[b * 64 + a] = land((i + a) / 100, (j + b) / 100);
      i0 = i; j0 = j;
    }
    sim.advance(0.02);
    if (!finite()) return NaN;
    most = Math.max(most, look());
  }
  return most;
}

// The pickup is the truck the simulation has by itself.
{
  Object.assign(sim, { v_mass: 0, cfg_plane: 2 }); sim.start(0, false);
  const { sim: made } = specOf('pickup');
  for (const [k, v] of Object.entries(made)) {
    const own = typeof v === 'number' ? [sim[k]] : [...sim[k]].slice(0, v.length), set = [v].flat();
    check(own.length === set.length && own.every((o, i) => Math.abs(o - set[i]) <= 1e-9 * Math.max(1e-3, Math.abs(o))), `pickup ${k}: ${own.slice(0, 4)} in the simulation, ${set.slice(0, 4)} here`);
  }
}
// Unknown and missing parts.
check(JSON.stringify(specOf('van', { tyres: 'toString', rear: 'tight', nothing: 1 })) === JSON.stringify(specOf('van')), 'unknown parts fall back');
check(specOf('nothing').mass === 420 && DEFAULT_BUILD('van').rear === undefined && DEFAULT_BUILD('buggy').rear === 'tight', 'defaults');

const tips = {};
for (const v of cars) {
  const { size, mass } = VEHICLES[v], stock = specOf(v);
  check(Math.abs(stock.mass - mass) < 1e-9 && Math.abs(stock.cg - size.cg) < 1e-9, `${v} weighs ${stock.mass} g, balance ${stock.cg} mm`);
  check(specOf(v, { rack: 'yes' }).cg > stock.cg && specOf(v, { lift: '5mm' }).cg > stock.cg && specOf(v, { weights: 'brass' }).cg < stock.cg, `${v}: parts move the balance point the right way`);
  // Each on its own tyres, at its height.
  ready(v); drive(2, flat);
  const axle = (sim.pos[1] + sim.v_axle_y + sim.front_y) * 1000;
  check(sim.contacts === 4 && Math.abs(sim.pos[1] * 1000 - size.cg) < 1.5 && Math.abs(axle - size.axle) < 1.2, `${v} stands with its axles at ${axle.toFixed(2)} mm, balance point at ${(sim.pos[1] * 1000).toFixed(2)}`);
  // Speed in each gear.
  const speeds = [0.6, 1, 1.5].map((gear) => { ready(v, {}, { gear }); sim.in_pitch = 1; drive(4, flat); return -sim.vel[2]; });
  speeds.forEach((s, i) => check(Math.abs(s / (stock.topSpeed * [0.6, 1, 1.5][i]) - 1) < 0.1, `${v} does ${s.toFixed(2)} m/s in gear ${i}, topSpeed says ${(stock.topSpeed * [0.6, 1, 1.5][i]).toFixed(2)}`));
  // Water depth, and a third cell.
  check(stock.depth === 0.075 && specOf(v, { snorkel: 'yes' }).depth === 0.095, `${v} snorkel`);
  const three = ready(v, { battery: '3s' }); check(Math.abs(sim.volts - 12.45) < 0.01, `${v} starts at ${sim.volts} V on 3 cells`);
  sim.in_pitch = 1; drive(4, flat); check(Math.abs(-sim.vel[2] / three.topSpeed - 1) < 0.1 && -sim.vel[2] > 1.35 * speeds[1], `${v} on 3 cells does ${(-sim.vel[2]).toFixed(2)} m/s`);
  // Up a slope of 30 degrees, on every tyre, in low gear.
  for (const tyres of Object.keys(PARTS.tyres.options)) {
    const { grips } = specOf(v, { tyres }); ready(v, { tyres }, { gear: 0.6, z: 0.3, grip: 1.05 * grips.rock }); sim.in_pitch = 0.8; drive(5, rise(30));
    check(sim.pos[1] > 0.3 && upright() > 0.8, `${v} on ${tyres} climbs 30 degrees, got ${sim.pos[1].toFixed(2)} m up`);
  }
  // Steepest side slope it stands on, with rubber that never slips first.
  const tip = tips[v] = tipping(v), big = tipping(v, { size: 'huge' }), wide = tipping(v, { width: 'wide' });
  check(big < tip && wide > tip, `${v} tips at ${tip} degrees, on huge tyres at ${big}, on wide ones at ${wide}`);
  // And as it is: across a slope, driving along.
  const across = v === 'van' ? 30 : 33;
  ready(v, {}, { gear: 0.6 }); drive(0.5, flat); for (let a = 0; a < across; a++) drive(0.1, side(a)); sim.in_pitch = 0.4; drive(3, side(across)); check(upright() > Math.cos((across + 14) * RAD) && sim.contacts >= 3, `${v} drives along a side slope of ${across} degrees`);
  // With everything on it.
  const all = Object.fromEntries(Object.entries(PARTS).map(([k, p]) => [k, Object.keys(p.options).at(-1)])); ready(v, all); drive(2, flat); check(sim.contacts === 4 && speed() < 1e-3, `${v} with every extra stands still`);
  console.log(`${v}: ${stock.mass} g, ${speeds.map((s) => s.toFixed(2)).join(' / ')} m/s, tips at ${tip} degrees, everything on: ${specOf(v, all).mass} g at ${specOf(v, all).cg.toFixed(1)} mm`);
}
if (!wanted.length) check(Object.entries(tips).every(([k, t]) => (k === 'van' || t > tips.van) && (k === 'buggy' || t < tips.buggy)), `the van tips first and the buggy last: ${JSON.stringify(tips)}`);

// Turning circle from how far the nose comes round along the way.
function turning(vehicle, build) {
  ready(vehicle, build, { gear: 0.6 }); sim.in_roll = 1; sim.in_pitch = 0.5; drive(1, flat);
  let turned = 0, way = 0; drive(2, flat, () => { turned += Math.abs(sim.omega[1]) * 0.02; way += speed() * 0.02; return 0; });
  return way / turned;
}
if (!wanted.length) {
  const [short, usual, long] = ['scout', 'pickup', 'crew'].map((v) => turning(v));
  check(short < usual && usual < long, `turning radius: scout ${short.toFixed(3)}, pickup ${usual.toFixed(3)}, crew ${long.toFixed(3)} m`);
  console.log(`turning radius: scout ${short.toFixed(3)}, pickup ${usual.toFixed(3)}, crew ${long.toFixed(3)} m`);
}
if (cars.includes('buggy')) {
  const radius = (rear) => turning('buggy', { rear });
  const [tight, off, crab] = ['tight', 'off', 'crab'].map(radius);
  check(tight < 0.75 * off && crab > 1.5 * off, `turning radius: tight ${tight.toFixed(2)}, off ${off.toFixed(2)}, crab ${crab.toFixed(2)} m`);
  console.log(`buggy turning radius: tight ${tight.toFixed(2)}, off ${off.toFixed(2)}, crab ${crab.toFixed(2)} m`);
}

// Every mix: standing still, dropped from 15 cm, full stick from standing, and flat out over rough ground in high gear.
const ids = (part) => Object.keys(PARTS[part].options);
const shapes = ids('size').flatMap((size) => ids('width').map((width) => ({ size, width })));
let mixes = 0, still = 0, flung = 0; const t0 = performance.now();
for (const v of cars) for (const motor of ids('motor')) for (const springs of ids('springs')) for (const lift of ids('lift')) for (const battery of ids('battery')) for (const weights of ids('weights')) for (const shape of every ? shapes : [shapes[(mixes * 5 + 4) % shapes.length]]) {
  const build = { motor, springs, lift, battery, weights, ...shape }, name = `${v} ${Object.values(build).join(' ')}`; mixes++;
  const { cg } = ready(v, build); drive(2, flat);
  still = Math.max(still, speed()); const calm = drive(0.5, flat, () => Math.max(speed(), Math.hypot(...sim.omega) * 0.05));
  check(calm < 1e-3 && sim.contacts === 4 && Math.abs(sim.pos[1] * 1000 - cg) < 1.5, `${name} stands: ${(calm * 1000).toFixed(2)} mm/s, ${(sim.pos[1] * 1000 - cg).toFixed(2)} mm off`);
  sim.pos[1] += 0.15; const up = drive(1, flat, () => sim.pos[1]); drive(1.5, flat);
  check(up < cg / 1000 + 0.16 && speed() < 2e-3 && sim.contacts === 4 && upright() > 0.999, `${name} dropped: up to ${up.toFixed(2)} m, then ${(speed() * 1000).toFixed(2)} mm/s`);
  ready(v, build, { gear: 1.5 }); sim.in_pitch = 1; const top = specOf(v, build).topSpeed * 1.5;
  const lean = drive(1.5, flat, () => -upright()); check(-lean > 0.7, `${name} full stick lifts it ${(Math.acos(-lean) / RAD).toFixed(0)} degrees`);
  const high = drive(3, rough, () => sim.pos[1]), fast = drive(1, rough, speed); flung = Math.max(flung, high);
  // What flies higher than a third of its speed could lift it got a push from nowhere.
  check(high < 0.4 + top * top / 60 && fast < 1.3 * top + 0.5, `${name} flat out over rough ground: ${high.toFixed(2)} m high, ${fast.toFixed(2)} m/s of ${top.toFixed(2)}`);
}
console.log(`${mixes} mixes in ${((performance.now() - t0) / 1000).toFixed(0)} s: at most ${(still * 1000).toFixed(3)} mm/s standing, ${flung.toFixed(2)} m high over rough ground`);
console.log(bad ? `${bad} of ${checks} checks failed` : `ok: ${checks} checks`);
process.exit(bad ? 1 : 0);
