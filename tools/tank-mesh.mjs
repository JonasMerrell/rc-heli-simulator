// Packs the real Mini Tank v9 into web/trucks-tank-mesh.js: the printed parts are put together as in the CAD,
// their round edges get fewer corners (never more than FINE off), and what can't be seen from outside is left out.
//   node tools/tank-mesh.mjs [folder of the tank]
import { readFileSync, writeFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { MeshoptSimplifier } from 'three/examples/jsm/libs/meshopt_simplifier.module.js';

const HOME = process.argv[2] ?? `${homedir()}/build/mini-tank`, FINE = 0.035;
// In the CAD the wheels turn 8.1 above its zero and the bars of the belt reach 21.433 around them; the middle between the axles is at y 35.665.
const GROUND = 21.433 - 8.1, back = 35.665;
await MeshoptSimplifier.ready;

/** Reads an STL and joins its corners. */
function stl(file) {
  const b = readFileSync(`${HOME}/${file}`), n = b.readUInt32LE(80), ids = new Map(), pos = [], idx = [];
  for (let t = 0; t < n; t++) for (let k = 0; k < 3; k++) {
    const p = [0, 4, 8].map((q) => b.readFloatLE(84 + t * 50 + 12 + k * 12 + q)), key = p.map((v) => Math.round(v * 1000)).join();
    let i = ids.get(key); if (i === undefined) { i = pos.length / 3; ids.set(key, i); pos.push(...p); } idx.push(i);
  }
  return { pos, idx };
}
/** Puts a part in place: `low` is its lowest corner afterwards, `turn` how the print was laid down. */
function place(file, turn, low) {
  const m = stl(file), p = m.pos; let min = [1e9, 1e9, 1e9];
  for (let i = 0; i < p.length; i += 3) { const q = turn(p[i], p[i + 1], p[i + 2]); for (let k = 0; k < 3; k++) { p[i + k] = q[k]; min[k] = Math.min(min[k], q[k]); } }
  if (low) for (let i = 0; i < p.length; i++) p[i] += low[i % 3] - min[i % 3];
  return m;
}
const same = (x, y, z) => [x, y, z], over = (x, y, z) => [x, -y, -z];
// Places in the CAD: x right, y to the front, z up. The turret turns about y 70.5, its barrel is 65 high.
const parts = {
  hull: place('print/v9/hull.stl', same, [-47.5, -21.5, 0]), hatch: place('print/v9/battery_hatch.stl', same, [-20.4, 1.691, 0]), lid: place('print/v9/lid.stl', over, [-36, -14.7, 43.5]),
  plate: place('lasertag/stl/top_plate.stl', same, [-36, -14.7, 43.5]), turret: place('lasertag/stl/turret.stl', over, [-24, 27.5, 48.7]), barrel: place('lasertag/stl/barrel.stl', (x, y, z) => [x, 130.5 - z, 65 + y]),
};
// To the axes of the game: x right, y up from the ground, z to the rear, from the middle between the axles. The turret is kept about its shaft.
for (const [name, m] of Object.entries(parts)) { const p = m.pos, z0 = ['turret', 'barrel'].includes(name) ? 70.5 : back; for (let i = 0; i < p.length; i += 3) { const [, y, z] = p.slice(i, i + 3); p[i + 1] = z + GROUND; p[i + 2] = z0 - y; } }
// Wheels: x outwards, the axle in the middle.
const wheel = (file, turn) => place(file, turn, [file.includes('drive') ? 0.4 : 0, -17.832, -17.832]);
parts.drive = wheel('print/v9/drive_wheel.stl', (x, y, z) => [-z, x, -y]); parts.idler = wheel('print/v9/idler.stl', (x, y, z) => [-z, x, -y]);

for (const m of Object.values(parts)) {
  const src = new Float32Array(m.pos), [idx] = MeshoptSimplifier.simplify(new Uint32Array(m.idx), src, 3, 0, FINE, ['ErrorAbsolute']);
  m.pos = src; m.idx = idx; m.seen = new Uint8Array(idx.length / 3); m.dots = new Float64Array(idx.length / 3); m.free = new Float64Array(idx.length / 3);
}

// ---- What can be seen: every part is looked at from all around, and each dot remembers the triangle in front ----
const N = 260, W = 1300, SPAN = 172, depth = new Float32Array(W * W), who = new Int32Array(W * W);
const turned = (m, a) => { const c = Math.cos(a), s = Math.sin(a), p = m.pos.slice(); for (let i = 0; i < p.length; i += 3) { const x = p[i], z = p[i + 2]; p[i] = c * x + s * z; p[i + 2] = -s * x + c * z + back - 70.5; } return { ...m, pos: p, of: m }; };
/** Marks what shows of `judged`. `shade`: also adds up how much of each triangle is in view, which is how much light gets there. */
function look(scene, judged, shade = []) {
  const list = scene.map((m) => ({ pos: m.pos, idx: m.idx, of: m.of ?? m })), counts = new Set(judged), lit = new Set(shade), n = list.reduce((s, m) => s + m.idx.length / 3, 0), dots = new Float64Array(n), free = new Float64Array(n);
  for (let d = 0; d < N; d++) {
    const y = 1 - (2 * (d + 0.5)) / N, r = Math.sqrt(1 - y * y), a = d * 2.399963, D = [Math.cos(a) * r, y, Math.sin(a) * r], U = Math.abs(y) > 0.9 ? [1, 0, 0] : [0, 1, 0];
    let R = [U[1] * D[2] - U[2] * D[1], U[2] * D[0] - U[0] * D[2], U[0] * D[1] - U[1] * D[0]]; const l = Math.hypot(...R); R = R.map((v) => v / l); const T = [D[1] * R[2] - D[2] * R[1], D[2] * R[0] - D[0] * R[2], D[0] * R[1] - D[1] * R[0]];
    depth.fill(-1e9); who.fill(-1); let id = 0;
    list.forEach((m) => {
      const p = m.pos, n = p.length / 3, q = new Float32Array(n * 3);
      for (let i = 0; i < n; i++) { const x = p[i * 3], yy = p[i * 3 + 1] - 40, z = p[i * 3 + 2]; q[i * 3] = ((x * R[0] + yy * R[1] + z * R[2]) / SPAN + 0.5) * W; q[i * 3 + 1] = ((x * T[0] + yy * T[1] + z * T[2]) / SPAN + 0.5) * W; q[i * 3 + 2] = x * D[0] + yy * D[1] + z * D[2]; }
      for (let t = 0; t < m.idx.length; t += 3, id++) {
        const A = m.idx[t] * 3, B = m.idx[t + 1] * 3, C = m.idx[t + 2] * 3, ax = q[A], ay = q[A + 1], bx = q[B], by = q[B + 1], cx = q[C], cy = q[C + 1], area = (bx - ax) * (cy - ay) - (by - ay) * (cx - ax);
        if (area < 1e-6) continue;
        const az = q[A + 2], bz = q[B + 2], cz = q[C + 2], y1 = Math.min(W - 1, Math.floor(Math.max(ay, by, cy)));
        for (let v = Math.max(0, Math.ceil(Math.min(ay, by, cy))); v <= y1; v++) {
          let x0 = 1e9, x1 = -1e9; const cut = (px, py, qx, qy) => { if ((py > v) === (qy > v)) return; const x = px + ((v - py) / (qy - py)) * (qx - px); if (x < x0) x0 = x; if (x > x1) x1 = x; }; cut(ax, ay, bx, by); cut(bx, by, cx, cy); cut(cx, cy, ax, ay);
          for (let u = Math.max(0, Math.ceil(x0)), e = Math.min(W - 1, Math.floor(x1)); u <= e; u++) { const w0 = ((bx - u) * (cy - v) - (by - v) * (cx - u)) / area, w1 = ((cx - u) * (ay - v) - (cy - v) * (ax - u)) / area, h = w0 * az + w1 * bz + (1 - w0 - w1) * cz, k = v * W + u; dots[id]++; if (h > depth[k]) { depth[k] = h; who[k] = id; } }
        }
      }
    });
    for (let k = 0; k < who.length; k++) if (who[k] >= 0) free[who[k]]++;
  }
  let first = 0; for (const m of list) { const n = m.idx.length / 3; for (let t = 0; t < n; t++) { if (free[first + t] && counts.has(m.of)) m.of.seen[t] = 1; if (lit.has(m.of)) { m.of.dots[t] += dots[first + t]; m.of.free[t] += free[first + t]; } } first += n; }
}
const { hull, hatch, lid, plate, turret, barrel, drive, idler } = parts;
look([hull, hatch, lid], [hull, hatch, lid], [hull, hatch, lid]); look([hull, hatch, plate], [], [plate]);
for (const a of [0, 1.3, 3.1]) look([hull, hatch, plate, turned(turret, a), turned(barrel, a)], a ? [plate] : [hull, hatch, plate, turret, barrel], a ? [] : [turret, barrel]);
look([drive], [drive], [drive]); look([idler], [idler], [idler]);

// ---- Written down: points in 0.01 mm (int16), triangles (uint16) and how much light each of them gets (uint8) ----
const b64 = (a) => Buffer.from(a.buffer, a.byteOffset, a.byteLength).toString('base64'); let out = '', total = 0;
for (const [name, m] of Object.entries(parts)) {
  const n = m.idx.length / 3, normal = [], areas = new Float64Array(n);
  for (let t = 0; t < n; t++) { const p = (k) => m.pos.slice(m.idx[t * 3 + k] * 3, m.idx[t * 3 + k] * 3 + 3), [a, b, c] = [p(0), p(1), p(2)], u = b.map((v, i) => v - a[i]), w = c.map((v, i) => v - a[i]), c3 = [u[1] * w[2] - u[2] * w[1], u[2] * w[0] - u[0] * w[2], u[0] * w[1] - u[1] * w[0]], l = Math.hypot(...c3) || 1; normal.push(c3.map((v) => v / l)); areas[t] = l / 2; }
  // Slivers can fall between the dots, so what lies next to something seen stays too.
  const edges = new Map(), near = new Uint8Array(n); for (let t = 0; t < n; t++) for (let k = 0; k < 3; k++) { const a = m.idx[t * 3 + k], b = m.idx[t * 3 + ((k + 1) % 3)], e = a < b ? `${a},${b}` : `${b},${a}`; (edges.get(e) ?? edges.set(e, []).get(e)).push(t); }
  for (const l of edges.values()) if (l.some((t) => m.seen[t])) for (const t of l) if (areas[t] < 1.5) near[t] = 1;
  // A face gets one shade all over, round ones too, or its triangles would show.
  const face = Array.from({ length: n }, (_, i) => i), top = (i) => { while (face[i] !== i) i = face[i]; return i; }; for (const l of edges.values()) for (const t of l) if (normal[t].reduce((s, v, i) => s + v * normal[l[0]][i], 0) > 0.9) face[top(t)] = top(l[0]);
  const dots = new Float64Array(n), free = new Float64Array(n); for (let t = 0; t < n; t++) { dots[top(t)] += m.dots[t]; free[top(t)] += m.free[t]; }
  const tri = [], shade = [], ids = new Map(), pos = [];
  for (let t = 0; t < n; t++) if (m.seen[t] || near[t]) {
    for (let k = 0; k < 3; k++) { const v = m.idx[t * 3 + k]; let i = ids.get(v); if (i === undefined) { i = pos.length / 3; ids.set(v, i); for (let q = 0; q < 3; q++) pos.push(Math.round(m.pos[v * 3 + q] * 100)); } tri.push(i); }
    shade.push(Math.round(255 * Math.min(1, free[top(t)] / Math.max(1, dots[top(t)]) / 0.75)));
  }
  total += shade.length; console.log(name, n, '->', shade.length);
  out += `  ${name}: ['${b64(Int16Array.from(pos))}', '${b64(Uint16Array.from(tri))}', '${b64(Uint8Array.from(shade))}'],\n`;
}
writeFileSync(new URL('../web/trucks-tank-mesh.js', import.meta.url), `// Made by tools/tank-mesh.mjs from the printed parts of the owner's Mini Tank v9: don't edit. Points in 0.01 mm (int16),\n// triangles (uint16) and how much light each gets (uint8), all base64. Axes of trucks.js, the turret about its shaft.\nexport const MESH = {\n${out}};\n`);
console.log(total, 'triangles,', Math.round(out.length / 1000), 'kB');
