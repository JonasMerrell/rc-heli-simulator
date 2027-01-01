// Drives every truck and the tank of web/vehicles.js, with every mix of parts that changes how it moves, in the real simulation.
//   blood build heli.export_step --target wasm32-unknown-unknown --emit cdylib -o dist/heli.wasm
//   node tools/vehicles.test.mjs [pickup scout tank ...] [all]          WASM=<file> tries another build
// `all` takes every tyre size and width with every other mix (several minutes for each truck); without it each mix gets one of them.
import { readFileSync } from 'node:fs';
import { layout } from './layout.mjs';
import { loadCore } from '../web/core.js';
import { DEFAULT_BUILD, PARTS, VEHICLES, partText, specOf } from '../web/vehicles.js';

const root = `${import.meta.dirname}/..`, every = process.argv.includes('all'), wanted = process.argv.slice(2).filter((a) => a !== 'all'), RAD = Math.PI / 180;
const sim = await loadCore(readFileSync(process.env.WASM ?? `${root}/dist/heli.wasm`), layout(`${root}/sim/state.blood`));
const cars = Object.keys(VEHICLES).filter((k) => k !== 'tank' && (!wanted.length || wanted.includes(k))), tank = !wanted.length || wanted.includes('tank');
let checks = 0, bad = 0;
const check = (ok, what) => { checks++; if (!ok) { bad++; console.log(`FAIL ${what}`); } };

const flat = () => 0;
const rise = (deg) => (x, z) => Math.max(-z * Math.tan(deg * RAD), 0);
const side = (deg) => (x) => x * Math.tan(deg * RAD);
// Bumps up to about 3 cm high, the same every time.
const rough = (x, z) => 0.012 * (Math.sin(x * 23 + 1) * Math.sin(z * 19) + 0.6 * Math.sin(x * 41 + z * 37)) + 0.006;

function ready(vehicle, build = {}, { gear = 1, grip = 1.05, x = 0, z = 0, roll = 0 } = {}) {
  const spec = specOf(vehicle, build);
  Object.assign(sim, spec.sim, { cfg_plane: 2, cfg_steer: 0.6, cfg_grip: grip, cfg_expo: 0.4, cfg_limit: 500, cfg_ceiling: 40, cfg_gear: gear, in_roll: 0, in_pitch: 0, in_hold: 0, ground_grip: 1, ground_drag: 0, foe_n: 0, bump: 0 });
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

// The tank.
if (tank) {
  const v = VEHICLES.tank, stock = specOf('tank'), { top, motor, ...rest } = DEFAULT_BUILD('tank'), grip = 1.05 * stock.grips.rock, near = (a, b, by) => Math.abs(a - b) <= by;
  check(top === 'turret' && motor === 'stock' && !Object.keys(rest).length && DEFAULT_BUILD('pickup').top === undefined, 'only the parts that fit the tank');
  check(near(stock.mass, v.mass, 1e-9) && near(stock.cg, v.size.cg, 1e-9) && specOf('tank', { top: 'lid' }).cg < stock.cg - 1 && stock.tracked && !specOf('pickup').tracked, `tank weighs ${stock.mass} g, balance ${stock.cg} mm`);
  check(Object.keys(specOf('pickup')).every((k) => stock[k] !== undefined) && Object.keys(specOf('pickup').sim).every((k) => stock.sim[k] !== undefined), 'the tank has every number a truck has');
  check(partText('motor', 'stock', 'tank').label !== partText('motor', 'stock', 'pickup').label && partText('top', 'lid', 'tank').label === 'Flat lid', 'names of its parts');
  // Which way its nose points, and how fast it comes round.
  const spin = (seconds, land = flat) => { let turned = 0; drive(seconds, land, () => { turned += sim.omega[1] * 0.02; return 0; }); return turned / seconds; };
  for (const top of ['turret', 'lid']) for (const motor of ['stock', 'torque', 'speed']) {
    const build = { top, motor }, name = `tank ${top} ${motor}`, spec = ready('tank', build, { grip }); drive(1.5, flat);
    const calm = drive(0.5, flat, () => Math.max(speed(), Math.hypot(...sim.omega) * 0.05));
    check(calm < 1e-4 && sim.contacts === 4 && near(sim.pos[1] * 1000, spec.cg, 1.2), `${name} stands: ${(calm * 1000).toFixed(3)} mm/s, ${(sim.pos[1] * 1000 - spec.cg).toFixed(2)} mm off`);
    const speeds = [0.6, 1, 1.5].map((gear) => { ready('tank', build, { gear, grip }); sim.in_pitch = 1; drive(1.5, flat); const z = sim.pos[2]; drive(2, flat); return (z - sim.pos[2]) / 2; });
    speeds.forEach((s, i) => check(near(s / (spec.topSpeed * [0.6, 1, 1.5][i]), 1, 0.06), `${name} does ${s.toFixed(3)} m/s in gear ${i}, topSpeed says ${(spec.topSpeed * [0.6, 1, 1.5][i]).toFixed(3)}`));
    ready('tank', build, { grip }); sim.in_pitch = -1; drive(1, flat); check(sim.vel[2] > 0.4 * spec.topSpeed && sim.wheel < 0 && sim.wheel_l < 0, `${name} backs up`);
    // On the spot: right stick, nose to the right, and it stays where it is. Tracks scrub, so slower than the wheels alone would say.
    ready('tank', build, { grip }); drive(0.5, flat); sim.in_roll = 1; drive(1, flat); const [x, , z] = sim.pos, rate = spin(4), ideal = 0.7 * spec.topSpeed / spec.track;
    check(rate < -(motor === 'speed' ? 0.2 : 0.35) * ideal && rate > -ideal && Math.hypot(sim.pos[0] - x, sim.pos[2] - z) < 0.004 && sim.wheel_l > 0 && sim.wheel_r < 0, `${name} turns on the spot at ${rate.toFixed(2)} rad/s of ${ideal.toFixed(2)}, ${(1000 * Math.hypot(sim.pos[0] - x, sim.pos[2] - z)).toFixed(1)} mm away`);
    const mean = rate; let worst = 0; drive(2, flat, () => { worst = Math.max(worst, Math.abs(sim.omega[1] - mean)); return 0; }); check(worst < 0.3 * -mean, `${name} turns evenly: ${worst.toFixed(2)} off ${mean.toFixed(2)} rad/s`);
    sim.in_roll = 0; drive(0.5, flat); check(speed() < 1e-3 && Math.abs(sim.omega[1]) < 1e-2, `${name} stops turning`);
    // Over a 20 mm step, as the real one does; wherever it lies in the grid.
    for (const off of [0, 0.004, 0.0075]) for (const stick of [0.6, 1]) { const step = (x, z) => (z < off - 0.001 ? 0.02 : 0); ready('tank', build, { grip, z: 0.13 }); sim.in_pitch = stick; drive(motor === 'torque' ? 7 : 4, step); check(sim.pos[2] < -0.1 && upright() > 0.95, `${name} climbs a 20 mm step at stick ${stick}, got to ${sim.pos[2].toFixed(2)} m`); }
    // Up 30 degrees, and it stays there with the sticks let go.
    ready('tank', build, { grip, z: 0.15 }); sim.in_pitch = 1; drive(motor === 'torque' ? 6 : 4, rise(30)); check(sim.pos[1] > 0.12 && upright() > 0.8, `${name} climbs 30 degrees, got ${sim.pos[1].toFixed(2)} m up`);
    sim.in_pitch = 0; drive(0.5, rise(30)); const at = [...sim.pos]; drive(3, rise(30)); check(Math.hypot(...at.map((p, i) => p - sim.pos[i])) < 1e-4, `${name} holds on 30 degrees`);
    // Bridges what is shorter than half of it.
    ready('tank', build, { grip, z: 0.15 }); sim.in_pitch = 1; drive(motor === 'torque' ? 6 : 4, (x, z) => (z < 0 && z > -0.04 ? -0.1 : 0)); check(sim.pos[2] < -0.12 && upright() > 0.99, `${name} bridges a gap of 4 cm`);
    // Dropped.
    ready('tank', build, { grip }); drive(0.5, flat); sim.pos[1] += 0.15; drive(0.24, flat); const up = drive(1.5, flat, () => sim.pos[1]);
    check(up < spec.cg / 1000 + 0.03 && speed() < 1e-3 && sim.contacts === 4 && upright() > 0.999, `${name} dropped: up to ${(up * 1000 - spec.cg).toFixed(1)} mm again, then ${(speed() * 1000).toFixed(2)} mm/s`);
    // Flat out over rough ground: no higher than the bumps carry it, no faster than its motors (the tips of the bars go round the wheels 16% faster than the band).
    ready('tank', build, { gear: 1.5, grip }); sim.in_pitch = 1; const high = drive(3, rough, () => sim.pos[1]); let fast = 0, n = 0; drive(3, rough, () => { fast += Math.hypot(sim.vel[0], sim.vel[2]); n++; return 0; });
    check(high < 0.08 && fast / n < 1.16 * 1.5 * spec.topSpeed && upright() > 0.7, `${name} flat out over rough ground: ${high.toFixed(3)} m high, ${(fast / n).toFixed(2)} m/s`);
    sim.in_pitch = 0; sim.in_roll = 1; drive(2, rough); sim.in_roll = 0; drive(1.5, rough); check(speed() < 5e-3, `${name} comes to rest on rough ground: ${(speed() * 1000).toFixed(2)} mm/s`);
    console.log(`${name}: ${spec.mass} g, ${speeds.map((s) => s.toFixed(2)).join(' / ')} m/s, turns on the spot at ${(-rate / RAD).toFixed(0)} degrees/s`);
  }
  const lid = tipping('tank', { top: 'lid' }), turret = tipping('tank'); check(turret > 42 && lid > turret && lid < 58, `tank tips at ${turret} degrees, with the flat lid at ${lid}`);
  console.log(`tank tips at ${turret} degrees, with the flat lid at ${lid}`);
  // Nothing drives: down a slope too steep for the rubber it only loses energy, and upside down it lies still.
  const steep = (x, z) => -z * Math.tan(35 * RAD); ready('tank', {}, { grip: 0.3 }); sim.quat.set([Math.sin(35 * RAD / 2), 0, 0, Math.cos(35 * RAD / 2)]);
  const energy = () => 9.81 * sim.pos[1] + speed() ** 2 / 2 + sim.v_i_pitch / sim.v_mass / 2 * sim.omega[0] ** 2; drive(0.3, steep); let last = energy(), gain = 0; drive(1, steep, () => { const e = energy(); gain = Math.max(gain, e - last); last = e; return 0; }); check(gain < 2e-3, `tank gains ${(gain * 1000).toFixed(2)} mJ/kg from sliding`);
  ready('tank'); drive(0.3, flat); sim.quat.set([0, 0, Math.sin(1.2), Math.cos(1.2)]); sim.pos[1] = 0.12; drive(3, flat); check(upright() < 0 && speed() < 1e-3 && sim.rolled > 1, 'tank lies on its back');
  // Back to a truck, nothing of the tank stays behind.
  ready('pickup'); sim.in_pitch = 1; drive(3, flat); const after = [...sim.pos, ...sim.vel, sim.wheel]; sim.v_mass = 0; ready('pickup'); sim.in_pitch = 1; drive(3, flat); check(after.every((a, i) => a === [...sim.pos, ...sim.vel, sim.wheel][i]), 'a pickup after a tank is a pickup');
}

// Vehicles against each other. A second simulation drives the other one, and each gets the other's place 60 times a second.
if (!wanted.length || wanted.includes('contact')) {
  const other = await loadCore(readFileSync(process.env.WASM ?? `${root}/dist/heli.wasm`), layout(`${root}/sim/state.blood`));
  const foe = (v, [x, y, z], { yaw = 0, vel = [0, 0, 0] } = {}) => [x, y, z, 0, Math.sin(yaw / 2), 0, Math.cos(yaw / 2), ...vel, 0, 0, 0, ...specOf(v).box];
  const put = (...foes) => { sim.foe_n = foes.length; foes.forEach((f, i) => f.forEach((n, j) => { sim.foe[i * 17 + j] = n; })); };
  const against = (seconds, foes, look = () => 0) => { let most = -Infinity; for (let i = 0; i < seconds * 50; i++) { put(...foes(i / 50)); most = Math.max(most, drive(0.02, flat, look)); } return most; };
  const track = (set) => { ready('pickup'); set(); sim.in_pitch = 1; sim.in_roll = 0.3; drive(2, rough); return [...sim.pos, ...sim.quat, ...sim.vel, ...sim.omega, sim.wheel, sim.front_tilt]; };
  // Nobody there, or nobody near, changes nothing at all.
  const alone = track(() => {}), same = (b) => b.every((n, i) => n === alone[i]);
  check(same(track(() => { sim.foe.fill(3); })), 'foe_n 0 changes nothing'); check(same(track(() => put(foe('van', [30, 0, 30])))), 'a far one changes nothing'); check(same(track(() => put([0, 0.05, 0, 0, 0, 0, 0, 1, 1, 1, 9, 9, 9, 0.1, 0.1, 0.1, 0]))), 'one without an attitude is not there');
  // One that does not give way: it stops there, wheels and all, without rearing up.
  for (const [a, b] of [['pickup', 'pickup'], ['racer', 'crew'], ['tank', 'pickup'], ['tank', 'tank']]) {
    const spec = ready(a, {}, { z: 0.45 }), size = VEHICLES[b].size.cg / 1000, reach = spec.box[2] + specOf(b).box[2]; sim.in_pitch = 1; let tilt = 1; against(3.5, () => [foe(b, [0, size, 0])], () => { tilt = Math.min(tilt, upright()); return 0; });
    check(Math.abs(sim.pos[2] - reach) < 0.012 && speed() < 0.1 && tilt > 0.95, `${a} stops at a ${b}: ${(1000 * (sim.pos[2] - reach)).toFixed(1)} mm apart, ${(Math.acos(tilt) / RAD).toFixed(0)} degrees up`);
    check(sim.bump > 0.6 * spec.topSpeed && sim.bump < 1.4 * spec.topSpeed, `${a} hits a ${b} at ${sim.bump.toFixed(2)} m/s`);
  }
  // One that is driven too: it is hit at speed, or pushed along.
  const copy = (from, to, box) => { to.foe_n = 1; [...from.pos, ...from.quat, ...from.vel, ...from.omega, ...box].forEach((n, i) => { to.foe[i] = n; }); };
  const duel = (a, b, seconds, stick, late = 0) => {
    const B = specOf(b); Object.assign(other, B.sim, { cfg_plane: 2, cfg_steer: 0.6, cfg_grip: 1.05, cfg_expo: 0.4, cfg_limit: 500, cfg_ceiling: 40, cfg_gear: 1, ground_grip: 1 }); other.start(0, false); other.pos.set([0, 0.1, 0]); other.patch.fill(0);
    const A = ready(a, {}, { z: 0.6 }); let hit = 0, best = 0; const old = [];
    for (let i = 0; i < seconds * 50; i++) {
      other.patch_x = Math.floor(other.pos[0] * 100) / 100 - 0.32; other.patch_z = Math.floor(other.pos[2] * 100) / 100 - 0.32;
      const mine = { pos: [...sim.pos], quat: [...sim.quat], vel: [...sim.vel], omega: [...sim.omega] }; old.push({ pos: [...other.pos], quat: [...other.quat], vel: [...other.vel], omega: [...other.omega] }); copy(old[Math.max(0, old.length - 1 - late)], sim, A && B.box); copy(mine, other, A.box);
      sim.in_pitch = stick(i / 50); drive(0.02, flat); other.advance(0.02); if (sim.bump > 0.1) { hit ||= i; best = Math.max(best, Math.hypot(...other.vel)); }
    }
    return { best, mine: -sim.vel[2], theirs: -other.vel[2], gap: sim.pos[2] - other.pos[2] - A.box[2] - B.box[2], up: Math.min(upright(), 1 - 2 * (other.quat[0] ** 2 + other.quat[2] ** 2)) };
  };
  const knock = duel('pickup', 'pickup', 1.6, (t) => (t < 0.62 ? 1 : 0)); check(knock.best > 0.3 && knock.best < 1.65 && knock.up > 0.98 && knock.gap > -0.01, `a pickup knocks another away at ${knock.best.toFixed(2)} m/s`);
  const push = duel('pickup', 'pickup', 3, () => 1); check(push.up > 0.98 && push.theirs > 0.1 && Math.abs(push.mine - push.theirs) < 0.25 && Math.abs(push.gap) < 0.02, `a pickup pushes another along: ${push.mine.toFixed(2)} and ${push.theirs.toFixed(2)} m/s`);
  for (const late of [3, 10]) for (const [a, b] of [['pickup', 'pickup'], ['buggy', 'pickup'], ['crew', 'scout'], ['racer', 'van']]) { const d = duel(a, b, 3, () => 1, late); check(d.up > 0.9, `${a} pushes a ${b} with news ${late * 20} ms late, both stay on their wheels: ${d.up.toFixed(2)}`); }
  const tanks = duel('tank', 'tank', 4, () => 1); check(tanks.up > 0.98 && tanks.gap > -0.01 && tanks.gap < 0.02, `a tank against a tank: ${(tanks.gap * 1000).toFixed(1)} mm apart`);
  console.log(`a pickup knocks another away at ${knock.best.toFixed(2)} m/s, pushes it at ${push.theirs.toFixed(2)} m/s`);
  // Slowly up and over a tank that stands in the way.
  const low = VEHICLES.tank.size.cg / 1000; for (const a of ['pickup', 'buggy']) { ready(a, {}, { z: 0.4, gear: 0.6 }); sim.in_pitch = 1; const top = against(3, () => [foe('tank', [0, low, 0])], () => sim.pos[1]); check(sim.pos[2] < -0.3 && upright() > 0.95 && top > 0.09, `${a} drives over a tank: got to ${sim.pos[2].toFixed(2)} m, ${top.toFixed(2)} m high`); }
  // On the roof of another it stands, and drives off.
  ready('pickup'); drive(0.3, flat); sim.pos[1] += 0.12; against(1.5, () => [foe('pickup', [0, 0.041, 0])]); check(speed() < 1e-3 && Math.abs(sim.pos[1] - 0.146) < 0.004 && upright() > 0.999, `it stands on a roof at ${sim.pos[1].toFixed(3)} m`);
  // Put down inside each other: out it slides, slowly, and stays on its wheels.
  for (const a of ['pickup', 'van', 'tank']) for (const [x, z, yaw] of [[0, 0, 0], [0.001, 0.02, 0.5], [0.05, 0.05, 1], [-0.02, -0.06, 1.6]]) {
    ready(a); drive(0.5, flat); const most = against(3, () => [foe('pickup', [x, 0.041, z], { yaw })], () => Math.max(speed(), Math.hypot(...sim.omega) * 0.05));
    check(most < 0.6 && upright() > 0.97 && speed() < 5e-3 && Math.hypot(sim.pos[0] - x, sim.pos[2] - z) > 0.08, `${a} inside a pickup at ${x} ${z} ${yaw} eases out at ${most.toFixed(2)} m/s, ends ${upright().toFixed(2)} upright`);
  }
  // Late news: it jumps half a metre into us, and about at random.
  ready('pickup'); drive(0.5, flat); const jump = against(1.5, (t) => [foe('pickup', [0.03, 0.041, t < 0.3 ? 0.55 : 0.05])], speed); check(jump < 0.6 && upright() > 0.98, `one that jumps into it moves it at ${jump.toFixed(2)} m/s`);
  ready('pickup'); const wild = against(6, (t) => [foe('crew', [Math.sin(t * 85) * 0.25, 0.043, Math.cos(t * 145) * 0.25], { yaw: t * 50, vel: [1.5 * Math.sin(t * 50), 0, 1.5] })], speed); check(wild < 3, `one that jumps about moves it at ${wild.toFixed(2)} m/s`);
  // Seven of them, far too fast, spinning, huge or without a size.
  for (const f of [[0, 0.05, 0, 0, 0, 0, 1, 1e6, 0, 0, 1e5, 1e5, 0, 0.06, 0.05, 0.1, 0], [0, 0.05, 0, 0, 0, 0, 1, 14, -14, 0, 900, 0, 0, 0.06, 0.05, 0.1, 0], [1e9, 1e9, 1e9, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0.06, 0.05, 0.1, 0], [0, 0.04, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0], [0, 0.04, 0, 0, 0, 0, 1, 0, 0, 0, 0, 0, 0, 1, 1, 1, 0]]) { ready('pickup'); const most = against(1, () => Array(7).fill(f), speed); check(most < 3, `seven strange ones: ${most.toFixed(2)} m/s`); }
}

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

// Every mix of a truck: standing still, dropped from 15 cm, full stick from standing, and flat out over rough ground in high gear.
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
