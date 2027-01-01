// The owner's Mini Tank v9: a small tracked robot, printed in ABS with TPU belts. Hull, lid, turret and wheels are the
// real prints (trucks-tank-mesh.js, made by tools/tank-mesh.mjs); the belts, screws, switch and board are made here
// with the sizes of its CAD. It has no axles or springs, so nothing of the trucks' running gear is in it.
import * as THREE from 'three';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { soil } from './life.js';
import { usualLooks } from './looks.js';
import { Part, creased, finishMaterials, flip, makeKit, plain } from './trucks-kit.js';
import { MESH } from './trucks-tank-mesh.js';
import { VEHICLES } from './vehicles.js';

// The belt: 34 links that run round both wheels, 14 of them to one turn. `RUN` is the radius of its middle, where it
// doesn't stretch; the band is 1.2 thick, its bars stand 2.4 above that and its teeth reach into the drive wheel.
const LINK = (2 * Math.PI * 15.8) / 12, RUN = (14 * LINK) / (2 * Math.PI), LINKS = 34, LOOP = LINKS * LINK, BASE = (LINKS - 14) * LINK / 4, HALF = 0.6, REACH = RUN + HALF + 2.4, WIDE = 14.6, SIDE = 44.1;
// The CAD has x right, y to the front and z up from its own zero.
const GROUND = REACH - 8.1, BACK = 35.665, SHAFT = BACK - 70.5, at = (x, y, z) => [x, z + GROUND, BACK - y];

const bytes = (s) => Uint8Array.from(atob(s), (c) => c.charCodeAt(0)).buffer, ready = {};
/** A printed part. Its corners carry how much light gets there, so holes and slots are dark inside. */
function print(name) {
  if (ready[name]) return ready[name].clone();
  const [p, t, light] = MESH[name].map(bytes), g = crisp(Float32Array.from(new Int16Array(p), (v) => v / 100), new Uint16Array(t)), c = new Float32Array(light.byteLength * 9);
  new Uint8Array(light).forEach((v, i) => c.fill(0.04 + 0.96 * (v / 255) ** 1.3, i * 9, i * 9 + 9)); g.setAttribute('color', new THREE.BufferAttribute(c, 3)); return (ready[name] = g).clone();
}

/** Shades a machined shape: flat faces stay flat, also where they run into a rounding, and only the roundings are smooth. */
function crisp(pos, idx) {
  const nt = idx.length / 3, n = new Float32Array(nt * 3), size = new Float32Array(nt), face = Array.from({ length: nt }, (_, i) => i), top = (i) => { while (face[i] !== i) i = face[i] = face[face[i]]; return i; }, edges = new Map(), round = new Map();
  for (let t = 0; t < nt; t++) {
    const [a, b, c] = [0, 1, 2].map((k) => idx[t * 3 + k] * 3), u = [0, 1, 2].map((k) => pos[b + k] - pos[a + k]), w = [0, 1, 2].map((k) => pos[c + k] - pos[a + k]), x = u[1] * w[2] - u[2] * w[1], y = u[2] * w[0] - u[0] * w[2], z = u[0] * w[1] - u[1] * w[0], l = Math.hypot(x, y, z) || 1;
    n.set([x / l, y / l, z / l], t * 3); size[t] = l / 2; for (let k = 0; k < 3; k++) { const i = idx[t * 3 + k]; if (!round.has(i)) round.set(i, []); round.get(i).push(t); }
  }
  const dot = (s, t) => n[s * 3] * n[t * 3] + n[s * 3 + 1] * n[t * 3 + 1] + n[s * 3 + 2] * n[t * 3 + 2];
  for (let t = 0; t < nt; t++) for (let k = 0; k < 3; k++) { const a = idx[t * 3 + k], b = idx[t * 3 + ((k + 1) % 3)], e = a < b ? a * 65536 + b : b * 65536 + a, s = edges.get(e); if (s === undefined) edges.set(e, t); else if (dot(s, t) > 0.9995) face[top(t)] = top(s); }
  const whole = new Float32Array(nt); for (let t = 0; t < nt; t++) whole[top(t)] += size[t];
  const P = new Float32Array(nt * 9), N = new Float32Array(nt * 9);
  for (let t = 0; t < nt; t++) for (let k = 0; k < 3; k++) {
    const v = idx[t * 3 + k], o = t * 9 + k * 3; P.set(pos.subarray(v * 3, v * 3 + 3), o); let x = n[t * 3], y = n[t * 3 + 1], z = n[t * 3 + 2];
    if (whole[top(t)] < 25) { x = y = z = 0; const met = new Set(); for (const s of round.get(v)) if (dot(s, t) > 0.8) { const f = top(s), w = met.has(f) ? 0 : whole[f] ** 2 + 1e-6; met.add(f); x += n[s * 3] * w; y += n[s * 3 + 1] * w; z += n[s * 3 + 2] * w; } }
    const l = Math.hypot(x, y, z) || 1; N.set([x / l, y / l, z / l], o);
  }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3)); return g;
}

// ---- The belts ----------------------------------------------------------------------------------------
/** Both belts rolled out flat: x across the tank, y out from the middle of the band, z along it. `link` is the place along
 *  the belt that a point goes round the wheels with: its own for the band, the middle of the bar for stiff bars and teeth. */
function belts() {
  if (ready.belts) return ready.belts.clone();
  const P = [], N = [], L = [], add = (g, link) => { const p = g.attributes.position, n = g.attributes.normal; for (let i = 0; i < p.count; i++) { P.push(p.getX(i), p.getY(i), p.getZ(i)); N.push(n.getX(i), n.getY(i), n.getZ(i)); L.push(link(p.getZ(i))); } };
  /** Pushes an outline [along, out] across the belt; `cut(out)` is how much its ends draw in there. */
  const bar = (line, wide, x, z, cut) => { const m = line.length, pos = [], idx = []; for (const s of [-1, 1]) for (const [u, v] of line) pos.push(x + s * (wide / 2 - cut(v)), v, z + u); for (let i = 0; i < m; i++) { const j = (i + 1) % m; if (j) idx.push(i, j, i + m, j, j + m, i + m); if (i > 1) idx.push(0, i, i - 1, m, m + i - 1, m + i); } return creased(Float32Array.from(pos), idx); };
  const tip = [15, 45, 75, 105, 135, 165].map((a) => (a * Math.PI) / 180).map((a) => [-0.8 * Math.cos(a), HALF + 1.6 + 0.8 * Math.sin(a)]), rib = [[-1.4, HALF - 0.05], ...tip, [1.4, HALF - 0.05]], tooth = [[1.3, 0.05 - HALF], [1.3, -1.1], [0.7, -3.4], [-0.7, -3.4], [-1.3, -1.1], [-1.3, 0.05 - HALF]];
  for (const x of [-SIDE, SIDE]) {
    for (let i = 0; i < LINKS; i++) { const z = (i + 0.5) * LINK; add(bar(rib, WIDE, x, z, (v) => Math.max(0, (v - HALF - 0.25) * 1.395)), () => z); add(bar(tooth, 4, x, z, () => 0), () => z); }
    const n = LINKS * 4, w = WIDE / 2, band = [[-w, HALF], [w, HALF], [w, -HALF], [-w, -HALF]], out = [[0, 1], [1, 0], [0, -1], [-1, 0]];
    for (let i = 0; i < n; i++) for (let k = 0; k < 4; k++) { const [a, b] = band[k], [c, d] = band[(k + 1) % 4], z0 = (i / n) * LOOP, z1 = ((i + 1) / n) * LOOP; for (const [u, v, z] of [[a, b, z0], [a, b, z1], [c, d, z0], [c, d, z0], [a, b, z1], [c, d, z1]]) { P.push(x + u, v, z); N.push(...out[k], 0); L.push(z); } }
  }
  const g = new THREE.BufferGeometry(); for (const [k, v, n] of [['position', P, 3], ['normal', N, 3], ['link', L, 1]]) g.setAttribute(k, new THREE.Float32BufferAttribute(v, n));
  // It is drawn elsewhere than its points say, so where it ends up is told here.
  g.boundingSphere = new THREE.Sphere(new THREE.Vector3(0, REACH, 0), 85); g.boundingBox = new THREE.Box3(new THREE.Vector3(-52, 0, -64), new THREE.Vector3(52, 43, 64));
  return (ready.belts = g).clone();
}
// Along the ground to the front, up round the front wheel, back over the top and down round the drive wheel. n: outwards, t: along.
const ROUND = `attribute float link; uniform vec2 beltRun; void beltAt(out vec3 p, out vec3 n, out vec3 t) {
  const float R = ${RUN.toFixed(4)}, B = ${BASE.toFixed(4)}; float s = mod(link + (position.x < 0. ? beltRun.x : beltRun.y), ${LOOP.toFixed(4)}), arc = ${(Math.PI * RUN).toFixed(4)}, a;
  if (s < 2. * B) { n = vec3(0., -1., 0.); t = vec3(0., 0., -1.); p = vec3(0., -R, B - s); } else if (s < 2. * B + arc) { a = (s - 2. * B) / R; n = vec3(0., -cos(a), -sin(a)); t = vec3(0., sin(a), -cos(a)); p = n * R - vec3(0., 0., B); }
  else if (s < 4. * B + arc) { n = vec3(0., 1., 0.); t = vec3(0., 0., 1.); p = vec3(0., R, s - 3. * B - arc); } else { a = (s - 4. * B - arc) / R; n = vec3(0., cos(a), sin(a)); t = vec3(0., -sin(a), cos(a)); p = n * R + vec3(0., 0., B); }
  p += vec3(position.x, ${REACH.toFixed(4)}, 0.) + n * position.y + t * (position.z - link); }\n`;
function travels(mat, run, key) {
  const before = mat.onBeforeCompile; mat.customProgramCacheKey = () => key;
  mat.onBeforeCompile = (s, r) => { before.call(mat, s, r); s.uniforms.beltRun = run; s.vertexShader = s.vertexShader.replace('void main() {', `${ROUND}void main() { vec3 beltP, beltN, beltT; beltAt(beltP, beltN, beltT);`).replace('#include <beginnormal_vertex>', 'vec3 objectNormal = vec3(normal.x, 0., 0.) + beltN * normal.y + beltT * normal.z;').replace('#include <begin_vertex>', 'vec3 transformed = beltP;'); };
}

/** Very fine lines of a print, stacked up along `axis`, and the strokes of the nozzle on faces that lie flat; they blur away with distance. */
function layered(mat, axis) {
  const before = mat.onBeforeCompile; mat.customProgramCacheKey = () => `tank-print-${axis}`;
  mat.onBeforeCompile = (s, r) => { before.call(mat, s, r); s.fragmentShader = s.fragmentShader.replace('#include <roughnessmap_fragment>', `#include <roughnessmap_fragment>
    { vec3 face = cross(dFdx(vPart), dFdy(vPart)); float up = vPart.${axis}, flat_ = smoothstep(.9, .99, abs(face.${axis}) / max(length(face), 1e-9)), line = mix(up, ${axis === 'y' ? '(vPart.x + vPart.z) * .5' : '(vPart.y + vPart.z) * .5'}, flat_), near = 1. - smoothstep(.05, .16, fwidth(line));
      diffuseColor.rgb *= 1. + .05 * (vn(vec2(up * .45, 2.)) - .5) * (1. - flat_) + near * (.05 * (vn(vec2(line * 4., 4.)) - .5) + .055 * sin(line * 25.1)); roughnessFactor += .12 * near * (vn(vec2(line * 2.1, 7.)) - .5); }`); };
}

/** The tank. Its shape to the outside is that of buildTruck; besides that `turret` turns the turret (radians, to the left)
 *  and `muzzle` sits at the end of the barrel, looking the way it shoots. With a plain lid there is no muzzle. */
export function buildTank(build, dirt) {
  const b = { ...usualLooks('tank'), trim: '#17181a', rims: 'black', finish: 'satin', top: 'turret', ...Object.fromEntries(Object.entries(build ?? {}).filter(([, x]) => x !== undefined && x !== null)) };
  const k = makeKit({ ...b, paint: b.hull, roof: b.cover, finish: 'satin' }), { black, dark, steel, lens, std } = k, armed = b.top !== 'lid', level = VEHICLES.tank?.size.cg ?? 26;
  const root = new THREE.Group(), mm = new THREE.Group(); mm.scale.setScalar(0.001); mm.position.y = -level / 1000; root.add(mm);
  const printed = (color) => std(color, 0.6, { vertexColors: true }), hull = printed(b.hull), cover = printed(b.cover), grey = printed(b.wheels), rubber = std('#1b1b1c', 0.72), bush = plain('#c9c7c0', 0.6);
  const p = new Part(mm, k), box = (q, mat, x0, x1, y0, y1, z0, z1) => { const [x, y, z] = at((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2); q.box(x1 - x0, z1 - z0, y1 - y0, mat, x, y, z); };
  /** A socket head screw: `dir` is where its head looks. */
  const screw = (q, [x, y, z], axis, dir) => { const o = (d) => [x + (axis === 'x' ? d * dir : 0), y + (axis === 'y' ? d * dir : 0), z]; q.disc(2.75, 2.6, black, ...o(1.3), axis, 22).disc(2.45, 0.4, black, ...o(2.8), axis, 22).disc(1.45, 0.1, dark, ...o(3), axis, 6); };
  for (const x of [-30.9, 30.9]) for (const y of [-10, 82.891]) screw(p, at(x, y, 44.9), 'y', 1);
  // The board under the vents: what shows of it through them and through the opening for the plug.
  // Light can't be kept out of a closed box here, so what is inside has dark colours, in a black box that is only seen from within.
  const green = plain('#052412', 0.6), blue = plain('#0b1322', 0.6), clamp = plain('#0d3a1a', 0.6), metal = plain('#26282a', 0.5, 0.4), [bx, by, bz] = at(0, 36.8, 34.7);
  p.add(flip(new THREE.BoxGeometry(67.6, 17.4, 97.8).toNonIndexed()), dark, bx, by, bz); box(p, green, -27, 27, -11.8, 51.7, 30.3, 31.9); box(p, blue, -18.6, 10.4, -10.2, 42.8, 34.4, 36); box(p, metal, -8.6, 0.4, -11.2, -4.4, 36, 39.2); box(p, metal, -13, 5, 20, 38, 36, 39);
  for (const x of [-26.4, 19.5]) for (const y of [-5, 2.8]) box(p, clamp, x, x + 6.9, y, y + 7, 31.9, 41.9); for (const y of [10.6, 18.4]) box(p, clamp, -26.4, -19.5, y, y + 7, 31.9, 41.9); box(p, black, -24.3, 21.4, 44.7, 63.7, 31.9, 34.4); for (const x of [-18, 8.6]) box(p, black, x, x + 1.8, -9, 41, 31.9, 34.4);
  // The rocker switch on the right: a frame, and the rocker pressed in at one end.
  { const [, y, z] = at(0, 35.5, 9); p.block(2.2, 15, 21, 0.5, black, 46.4, y, z).box(0.2, 12.6, 18.6, dark, 47.5, y, z).block(1.8, 12, 17.8, 0.4, plain('#222223', 0.55), 47.3, y, z, 0, 0.055, 0).box(0.2, 5, 0.9, k.white, 48.4, y, z - 5, 0, 0.055, 0); }
  // Lamps for the game: in the real one the two recesses at the front are empty.
  for (const s of [-1, 1]) { const x = s * 21.5; box(p, black, x - 5.9, x + 5.9, 89.7, 91.4, 32.7, 35.4); for (const o of [-2.6, 2.6]) { const c = at(x + o, 91.4, 34.35); p.block(4.8, 3.1, 1.6, 0.5, lens, c[0], c[1], c[2] - 0.6); } }
  // Idlers turn on a bush, held by a screw.
  for (const s of [-1, 1]) { const [, y, z] = at(0, BACK + BASE, 8.1); p.disc(5, 13.2, bush, s * 42.6, y, z, 'x', 28); screw(p, [s * 49.2, y, z], 'x', s); }
  p.build();

  const add = (geo, mat, to = mm) => { const m = new THREE.Mesh(geo, mat); m.castShadow = m.receiveShadow = true; to.add(m); return m; };
  const wheels = [], drive = print('drive'), idler = print('idler'); add(mergeGeometries([print('hull'), print('hatch')]), hull); add(print(armed ? 'plate' : 'lid'), cover);
  for (const z of [-BASE, BASE]) for (const s of [1, -1]) { const g = new THREE.Group(); g.position.set(s * SIDE, REACH, z); mm.add(g); const m = add(z < 0 ? idler : drive, grey, g); m.position.x = s * (36.6 - SIDE); if (s < 0) m.rotation.y = Math.PI; wheels.push(g); }
  const run = { value: new THREE.Vector2() }, belt = add(belts(), rubber); belt.customDepthMaterial = new THREE.MeshDepthMaterial();

  let tower = null, muzzle = null, aim = 0;
  if (armed) {
    tower = new THREE.Group(); tower.position.z = SHAFT; mm.add(tower); const t = new Part(tower, k), put = (x, y, z) => [x, z + GROUND, 70.5 - y];
    add(mergeGeometries([print('turret'), print('barrel')]), cover, tower);
    for (const s of [-1, 1]) screw(t, put(s * 15, 70.5, 65.2), 'y', 1); t.disc(2.6, 0.4, dark, ...put(0, 123, 65), 'z', 16);
    // The eye that sees the shots of the others stands up through the roof and looks to the rear.
    const [x, y, z] = put(0, 37.7, 74.4); t.block(5.4, 4.8, 1.9, 0.3, black, x, y + 2.4, z).ball(2, plain('#0b0b0d', 0.12), x, y + 2.5, z + 0.8, 1, 1, 0.9, 16).disc(2.05, 0.6, black, x, y + 2.5, z + 1, 'z', 18); for (const o of [-1.6, 0, 1.6]) t.box(0.5, 1.6, 0.4, steel, o, y - 0.6, z);
    t.build(); muzzle = new THREE.Object3D(); muzzle.position.set(...put(0, 130.6, 65)); tower.add(muzzle);
  }
  soil(root, dirt ?? {}); finishMaterials(root); layered(hull, 'y'); layered(cover, 'y'); layered(grey, 'x'); travels(rubber, run, 'tank-belt'); travels(belt.customDepthMaterial, run, 'tank-belt-depth');
  const place = ([x, y, z]) => [x / 1000, (y - level) / 1000, z / 1000], along = (angle) => (-angle * RUN) % LOOP;
  return {
    root, wheels, lens, bright: 0.8, lamp: place(at(0, 98.6, 34.6)), mount: place(armed ? [0, 80 + GROUND, SHAFT - 16] : [0, 56 + GROUND, -30]), muzzle, disc: { visible: false }, setColor() {}, setLight() {},
    get turret() { return aim; }, set turret(a) { aim = Number.isFinite(a) ? a : 0; if (tower) tower.rotation.y = aim; },
    /** angle_l, angle_r: how far the drive wheels have turned, forward is positive. */
    update(s) { const l = s?.angle_l || 0, r = s?.angle_r || 0; wheels.forEach((w, i) => { w.rotation.x = -(i % 2 ? l : r); }); run.value.set(along(l), along(r)); },
    dispose() { const things = new Set([belt.customDepthMaterial]); root.traverse((o) => { if (o.isMesh) { things.add(o.geometry); things.add(o.material); } }); for (const t of things) t.dispose(); },
  };
}
