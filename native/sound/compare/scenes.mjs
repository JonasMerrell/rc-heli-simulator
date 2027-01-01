// The scenes in which the two versions are held against each other. Each gives, for a time, everything the sound reads.
export const RATE = 44100, STEPS = 6, DT = STEPS * 128 / RATE;
const clamp = (v, a = 0, b = 1) => Math.max(a, Math.min(b, v)), turned = (yaw) => [0, Math.sin(yaw / 2), 0, Math.cos(yaw / 2)];
const HALL = { outdoor: 0, sea: 0, bog: [-2.15, -0.56], falls: [], streams: [], pools: [], fires: [], green: [[-3.5, 3, -4, 0, 1]], open: [[-9, -3.5, -9, 0, 1]] };
const NOTHING = { ...HALL, bog: null, green: [], open: [] };
const TRUCK = { pos: [0, 0.05, 0], quat: [0, 0, 0, 1], vel: [0, 0, 0], omega: [0, 0, 0], wheel: 0, wheel_l: 0, wheel_r: 0, gear: 1, shift_t: 0, amps: 0.1, volts: 8, throttle: 0, steer: 0, rescues: 0, ground_kind: 0, scrape: 0, bump: 0, front_y: 0, front_vy: 0, rear_y: 0, rear_vy: 0, tyre: 0.032, free: 60, travel: 0.012, cells: 2, tracks: 0, lamps: 0, roofs: 0 };
const EAR = { at: [0.25, 0.45, 0.75], quat: turned(0.3), board: 0, paused: 0 };
/** Drives straight on at `v` m/s with `slip` on top, on ground `kind`, the camera going along. */
function drive(t, v, slip, kind, more = {}) {
  const w = (v + slip) / 0.032, z = -t * v, y = (i) => 0.032 + 0.002 * Math.sin(t * 9 + i);
  return { ear: EAR, truck: { ...TRUCK, vel: [0, 0, -v], wheel: w, throttle: clamp(v / 2, 0.05), amps: 0.4 + v * 1.4 + slip * 2, ground_kind: kind === 10 ? 0 : kind, steer: 0.2 * Math.sin(t * 1.3), ...more.truck }, wheels: [0, 1, 2, 3].map((i) => ({ at: [i % 2 ? -0.08 : 0.08, y(i), z + (i < 2 ? -0.1 : 0.1)], on: 1, under: kind === 10 ? 0 : kind, thin: kind === 10 ? 1 : 0 })), others: more.others ?? [], does: more.does ?? 0 };
}
const NAMES = ['rock', 'sand', 'mud', 'gravel', 'water', 'road', 'snow', 'ice', 'dirt', 'grass', 'wood'], scenes = {};
scenes.standing = { s: 8, land: { ...HALL, green: [[-3.5, 3, -4, 4, 1]] }, at: (t) => drive(t, 0, 0, 0, { truck: { wheel: 0, throttle: 0, steer: 0 } }) };
NAMES.forEach((name, k) => { scenes[`drive-${name}`] = { s: 8, land: NOTHING, at: (t) => drive(t, t < 1 ? 0.15 : t < 3 ? 0.6 : t < 5 ? 1.3 : 2.4, t > 6 ? 0.8 : 0.03, k) }; });
scenes.water = { s: 8, land: { ...NOTHING, streams: [{ x: 1, y: 0, z: -1, w: 1 }, { x: 1.2, y: 0, z: -1.4, w: 0.7 }], pools: [{ x: -1, y: 0, z: 0, w: 1 }, { x: -1.3, y: 0, z: 0.3, w: 1 }] }, at: (t) => ({ ...drive(t, 0.7, 0.1, 4), ear: { ...EAR, quat: turned(t * 0.8) } }) };
scenes.fall = { s: 8, land: { ...NOTHING, falls: [{ x: 1.5, y: 0.8, z: -1, w: 1.4 }, { x: 1.5, y: 0.2, z: -1, w: 1 }], fires: [{ x: -2, y: 0.1, z: 1, w: 1 }] }, at: (t) => ({ ...drive(t, 0.3, 0, 0), ear: { ...EAR, at: [-2 + t * 0.55, 0.5, 0.6], quat: turned(0.8 - t * 0.2) } }) };
scenes.cave = { s: 9, land: { ...HALL, outdoor: 1, falls: [{ x: 3, y: 1, z: -2, w: 1 }] }, at: (t) => drive(t, 0.8, 0.05, 0, { truck: { roofs: t < 1.5 ? 0 : t > 7 ? 2 : 9 } }) };
scenes.others = { s: 9, land: HALL, at: (t) => ({ ...drive(t, 0.4, 0, 1, { others: [t < 8 ? { id: 7, pos: [-4 + t, 0.05, -0.5], motor: clamp(0.2 * t), wheel: 12 * t, speed: 0.3 * t, kind: t < 4 ? 0 : 3 } : null, t > 2 ? { id: 11, pos: [2, 0.3, 9.5 - t * 1.4], motor: 0.5, wheel: 30, speed: 1, kind: 6 } : null].filter(Boolean) }), ear: { ...EAR, paused: t > 7 ? 1 : 0 } }) };
scenes.tank = { s: 8, land: HALL, at: (t) => { const v = t < 3 ? 0 : 0.7, spin = t < 3 && t > 0.5 ? 1 : 0, d = drive(t, v, 0.02, t < 5 ? 3 : 2); return { ...d, truck: { ...d.truck, wheel: 0, tracks: 1, tyre: 0.02, free: 50, wheel_l: v / 0.02 + spin * 14, wheel_r: v / 0.02 - spin * 14 * (t > 2 ? -1.1 : 1), omega: [0, -spin * 2.5, 0], amps: 0.3 + 3 * spin + v } }; } };
scenes.outdoors = { s: 14, land: { ...HALL, outdoor: 1, sea: 1, bog: [0.5, 0.5], green: [[-3, 3, -4, 4, 1]], open: [[0, 9, -4, 4, 0.8]] }, at: (t) => drive(t, 0.02, 0, 9) };
// Everything that happens once: it hops, falls, scrapes, runs into another, changes gear, is set back, and its battery runs low.
scenes.events = { s: 14, land: { ...HALL, fires: [{ x: 1, y: 0, z: 0, w: 1 }] }, at: (t, i) => {
  const near = (a) => Math.abs(t - a) < DT * 0.5, d = drive(t, t < 6 ? 0.9 : -0.8, 0.1, t < 3 ? 0 : t < 4.5 ? 6 : 4), air = (t % 1.5) > 0.9 && (t % 1.5) < 1.2 && t < 6, h = air ? 0.15 * Math.sin((t % 1.5 - 0.9) / 0.3 * Math.PI) : 0;
  Object.assign(d.truck, { gear: t > 2 && t < 8 ? 2.2 : 1, shift_t: t > 2 && t < 2.2 ? 0.1 : 0, scrape: (t % 1.1) < 0.25 && t > 1 ? 0.9 * (1 - (t % 1.1) / 0.25) * (t > 7 ? 0.5 : 1) : 0, bump: near(6.5) ? 1.3 : near(7.2) ? 0.4 : 0, front_y: (t % 0.9) < 0.2 ? 0.013 : 0.004, front_vy: 0.5, rear_y: (t % 1.3) < 0.2 ? 0.013 : 0.004, rear_vy: -0.3, lamps: t > 5 && t < 9 ? 1 : 0, rescues: t > 9 ? 1 : 0, volts: t > 9.5 ? 6.2 : 8, throttle: t > 10.5 ? 0 : 0.6 });
  if (t > 8.2 && t < 8.8) d.truck.quat = [0, 0, 1, 0]; d.wheels.forEach((w, k) => { w.at[1] += h * (k < 2 ? 1 : 0.6); if (air) w.on = 0; }); d.ear = { ...EAR, board: t > 11 ? 1 : 0, paused: t > 12.5 && t < 13.2 ? 1 : 0 };
  d.does = (near(0.3) || near(3.3) ? 1 : 0) | (near(4) ? 2 : 0) | (near(5.2) ? 4 : 0) | (i === 0 ? 8 : 0) | (near(10) ? 16 : 0); return d; } };
// All at once, to see what it costs.
scenes.busy = { s: 10, land: { ...HALL, outdoor: 0, sea: 0.5, green: [[-3, 3, -9, 4, 1]], open: [[-3, 3, -9, 4, 1]], falls: scenes.fall.land.falls, fires: scenes.fall.land.fires, streams: scenes.water.land.streams, pools: scenes.water.land.pools }, at: (t) => drive(t, 2, 0.8, [3, 1, 4, 0, 2][Math.floor(t / 2)], { truck: { roofs: 5, scrape: 0.3 }, others: [1, 2, 3, 4].map((id) => ({ id, pos: [Math.sin(t + id * 1.6) * 2, 0.05, Math.cos(t + id * 1.6) * 2], motor: 0.6, wheel: 30, speed: 1.2, kind: id })) }) };
export { scenes };

/** One scene as one row of numbers, for the Blood program (compare/src/scene.blood reads it). */
export function row(c, volumes = c.volumes ?? [0.6, 0.6, 0.4]) {
  const o = [], L = c.land, frames = Math.floor(c.s / DT), list = (l) => o.push(l.length, ...l.flatMap((s) => (Array.isArray(s) ? s : [s.x, s.y, s.z, s.w])));
  o.push(L.outdoor, L.sea, L.bog ? 1 : 0, ...(L.bog ?? [0, 0])); for (const k of ['falls', 'streams', 'pools', 'fires', 'green', 'open']) list(L[k]); o.push(...volumes, DT, STEPS, frames);
  for (let i = 0; i < frames; i++) { const { ear: e, truck, wheels, others, does } = c.at(i * DT, i); o.push(...e.at, ...e.quat, e.board, e.paused, ...Object.keys(TRUCK).flatMap((k) => truck[k]), wheels.length, ...wheels.flatMap((w) => [...w.at, w.on, w.under, w.thin]), others.length, ...others.flatMap((q) => [q.id, ...q.pos, q.motor, q.wheel, q.speed, q.kind]), does); }
  return new Float64Array(o);
}
