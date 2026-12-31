// Drives the crawler along the TRAILS of the regions, in the real simulation, over the levels that
// `build.py -- shapes` measured.   OUT=<work folder> node drive.mjs canyon [trail] [back] [gear=high]
// The first word is the tag: the regions given to `only`, joined with _, or `all`. Trails may be named by a part of their name.
import { readFileSync } from 'node:fs'; import { layout } from '../../layout.mjs'; import { loadCore } from '../../../web/core.js'; import { putTyre, natureOf } from '../../../web/ground.js';
const [tag, ...more] = process.argv.slice(2), want = more.filter((a) => a !== 'back' && !a.includes('=')), back = more.includes('back'), here = import.meta.dirname, D = `${process.env.OUT}/park/${tag}`, M = JSON.parse(readFileSync(`${D}.json`)), N = M.w * M.h;
const f32 = (n) => { const b = readFileSync(`${D}_${n}`); return new Float32Array(b.buffer, b.byteOffset, b.length / 4); }, surf = f32('surf.f32'), ceil = f32('ceil.f32'), depth = f32('depth.f32'), kind = readFileSync(`${D}_kind.u8`);
// SIM=<folder> takes heli.wasm and state.blood from there, for when sim/ is being worked on.
const S = process.env.SIM, sim = await loadCore(readFileSync(S ? `${S}/heli.wasm` : `${here}/../../../dist/heli.wasm`), layout(S ? `${S}/state.blood` : `${here}/../../../sim/state.blood`));
Object.assign(sim, { cfg_plane: 2, cfg_steer: 0.6, cfg_grip: 1.05, cfg_expo: 0.3, cfg_limit: 60, cfg_ceiling: 60, cfg_gear: more.includes('gear=high') ? 1.5 : 0.6 });
const nature = natureOf(M.kinds), wrap = (a) => Math.atan2(Math.sin(a), Math.cos(a));
const level = (k, y) => { let l = 0; while (l < 3 && ceil[l * N + k] < 9 && y > ceil[l * N + k] - 0.02) l++; return l; };
const cell = (x, y) => { const a = Math.round((x - M.x0) / M.cell), b = Math.round((y - M.y0) / M.cell); return a < 0 || b < 0 || a >= M.w || b >= M.h ? -1 : b * M.w + a; };
function ground() {
  const i0 = Math.floor((sim.pos[0] - M.x0) / M.cell) - 32, j0 = Math.floor((sim.pos[2] + M.y0 + (M.h - 1) * M.cell) / M.cell) - 32, p = sim.patch, y = sim.pos[1]; sim.patch_x = M.x0 + i0 * M.cell; sim.patch_z = -(M.y0 + (M.h - 1) * M.cell) + j0 * M.cell;
  for (let j = 0; j < 64; j++) for (let i = 0; i < 64; i++) { const a = i0 + i, b = M.h - 1 - (j0 + j), k = b * M.w + a; p[j * 64 + i] = a < 0 || b < 0 || a >= M.w || b >= M.h ? -0.8 : surf[level(k, y) * N + k]; }
  const q = sim.quat, turn = (x, z) => [(1 - 2 * (q[1] ** 2 + q[2] ** 2)) * x + 2 * (q[0] * q[2] + q[3] * q[1]) * z, 2 * (q[0] * q[2] - q[3] * q[1]) * x + (1 - 2 * (q[0] ** 2 + q[1] ** 2)) * z]; sim.ground_grip = 1; sim.ground_drag = 0;
  for (let i = 0; i < 4; i++) { const [a, b] = turn(i % 2 ? -0.0485 : 0.0485, i < 2 ? -0.07 : 0.07), x = sim.pos[0] + a, z = sim.pos[2] + b, k = cell(x, -z), l = k < 0 ? 0 : level(k, y); sim.ground_drag += putTyre(sim, i, k < 0 || l ? 'rock' : nature[kind[k]], x, z); if (k >= 0 && !l && kind[k] === 4) sim.ground_drag += 5 * depth[k]; }
  const k = cell(sim.pos[0], -sim.pos[2]); return k < 0 || level(k, y) ? 0 : depth[k];
}
M.trails = { ...Object.fromEntries(Object.entries(M.trunk).map(([n, p]) => [`trunk/${n}`, { p }])), ...M.trails };
let bad = 0;
for (const [name, t] of Object.entries(M.trails)) {
  if (want.length && !want.some((w) => name.includes(w))) continue;
  let P = t.p.map((q) => [...q]); if (back) P.reverse();
  // Points at most 20 cm apart, so it follows bends.
  const Q = [P[0]]; for (let i = 1; i < P.length; i++) { const a = P[i - 1], b = P[i], n = Math.max(1, Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 0.2)); for (let k = 1; k <= n; k++) Q.push(a.map((v, c) => v + ((b[c] - v) * k) / n)); }
  sim.start(0, false); const h = Math.atan2(-(Q[1][0] - Q[0][0]), Q[1][1] - Q[0][1]); let k0 = cell(Q[0][0], Q[0][1]), y = Q[0][2] + 0.09; y = surf[level(k0, y) * N + k0] + 0.048;
  sim.pos.set([Q[0][0], y, -Q[0][1]]); sim.quat.set([0, Math.sin(h / 2), 0, Math.cos(h / 2)]); sim.vel.fill(0); sim.drop = 1; sim.rolled = 0; sim.last_pos.set(sim.pos); sim.safe_pos.set(sim.pos); sim.last_quat?.set(sim.quat); sim.safe_quat?.set(sim.quat);
  let i = 1, T = 0, best = 9, stuck = 0, rev = 0, side = 1, I = 0, tries = 0, why = '', notes = [], roll = 0, deepest = 0;
  while (T < 60 + Q.length * 2.5 && i < Q.length) {
    const wet = ground(); deepest = Math.max(deepest, wet); if (wet > 0.075) { why = `drowned, water ${(wet * 100).toFixed(0)} cm deep`; break; }
    const q = sim.quat, fx = -(2 * (q[0] * q[2] + q[3] * q[1])), fz = -(1 - 2 * (q[0] ** 2 + q[1] ** 2)), hd = Math.atan2(-fx, -fz), dx = Q[i][0] - sim.pos[0], dz = -Q[i][1] - sim.pos[2], d = Math.hypot(dx, dz), e = wrap(Math.atan2(-dx, -dz) - hd);
    roll = Math.max(roll, Math.abs(Math.asin(Math.max(-1, Math.min(1, 2 * (q[0] * q[1] + q[3] * q[2]))))) * 57.3);
    if (d < 0.1) { if (T > 0.5 && Math.abs(sim.pos[1] - 0.041 - Q[i][2]) > 0.12) { why = `on the wrong level: at height ${(sim.pos[1] - 0.041).toFixed(2)}, the trail says ${Q[i][2].toFixed(2)}`; break; } i++; best = 9; stuck = 0; tries = 0; continue; }
    if (d < best - 0.008) { best = d; stuck = 0; } else stuck += 0.02;
    const go = sim.vel[0] * fx + sim.vel[2] * fz; let v = 0.3, st = -e * 1.8; if (Math.abs(e) > 1.7 && rev <= 0) { v = -0.2; st = e * 1.5; }
    if (stuck > 3.5 && rev <= 0) { rev = 1.5; side = -side; stuck = 1; best = d + 0.15; I = 0; if (++tries > 4) { why = 'stuck'; break; } } if (rev > 0) { rev -= 0.02; v = -0.25; st = side * 0.8; }
    I = Math.max(-0.5, Math.min(0.5, I + (v - go) * 0.02)); sim.in_roll = Math.max(-1, Math.min(1, st)); sim.in_pitch = Math.max(-1, Math.min(1, v * 0.8 + (v - go) * 1.2 + I * 2.6));
    if (sim.rolled > 0.8) { why = 'rolled over'; break; } if (sim.pos[1] < -0.4) { why = 'fell off the edge'; break; }
    sim.advance(0.02); T += 0.02; if (!Number.isFinite(sim.pos[0])) { why = 'the simulation broke'; break; }
  }
  const ok = i >= Q.length; if (!ok) bad++;
  console.log(`${ok ? 'ok  ' : 'FAIL'} ${name}${back ? ' backwards' : ''}: ${ok ? `${T.toFixed(0)} s` : `${why || 'too slow'} at x ${sim.pos[0].toFixed(2)}, y ${(-sim.pos[2]).toFixed(2)}, height ${(sim.pos[1] - 0.041).toFixed(2)}, ${Math.round((i / Q.length) * 100)} % along`}, most lean ${roll.toFixed(0)}°, deepest water ${(deepest * 100).toFixed(0)} cm`);
}
process.exit(bad ? 1 : 0);
