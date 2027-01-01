// Compares the vehicles with those of the browser version, number by number.
//   node native/craft/compare/compare.mjs <show program> <folder to work in> [only names with this in them]
// The browser's side is kept in the folder; delete it when web/ has changed.
import { build } from 'esbuild';
import { chromium } from 'playwright-core';
import { execFileSync } from 'node:child_process';
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { cases as all } from './cases.mjs';
const [program, work, only = ''] = process.argv.slice(2), top = fileURLToPath(new URL('../../..', import.meta.url)), cases = all.filter((c) => c.name.includes(only));
for (const d of ['js', 'blood']) mkdirSync(`${work}/${d}`, { recursive: true });

const entry = `import * as THREE from 'three'; import { buildTruck } from './trucks.js';
window.dump = (vehicle, look, p) => { const t = buildTruck(vehicle, look), nodes = [], mats = [], geos = [], pics = [], data = []; let size = 0;
  t.update({ front_y: p[0], rear_y: p[1], front_tilt: p[2], rear_tilt: p[3], steer: p[4], v_rear_steer: p[5], wheel_angle: p[6], angle_l: p[7], angle_r: p[8] }); if (vehicle === 'tank') t.turret = p[9]; t.root.updateMatrixWorld(true);
  const put = (a) => { const b = new Uint8Array(a.buffer, a.byteOffset, a.byteLength), at = size; data.push(b); size += b.length; while (size % 4) { data.push(new Uint8Array(1)); size++; } return [at, a.length, a.constructor.name]; };
  const pic = (t) => { if (!t) return -1; let i = pics.findIndex((q) => q.t === t); if (i >= 0) return i; const c = t.image; pics.push({ t, w: c.width, h: c.height, data: put(new Uint8Array(c.getContext('2d').getImageData(0, 0, c.width, c.height).data)) }); return pics.length - 1; };
  let belts = [0, 0];
  const mat = (m) => { let i = mats.findIndex((x) => x.m === m); if (i >= 0) return i; const key = m.customProgramCacheKey(), belt = key === 'tank-belt'; if (belt) { const s = { uniforms: {}, vertexShader: '', fragmentShader: '' }; m.onBeforeCompile(s, null); belts = s.uniforms.beltRun.value.toArray(); }
    mats.push({ m, color: m.color.toArray(), rough: m.roughness, metal: m.metalness, opacity: m.opacity, clear: m.transparent, shine: m.emissive.toArray(), glow: m.emissiveIntensity, sky: m.envMapIntensity, varnish: m.clearcoat ?? 0, varnish_rough: m.clearcoatRoughness ?? 0, offset: m.polygonOffset ? m.polygonOffsetFactor : 0, painted: m.vertexColors, both: m.side === THREE.DoubleSide, map: pic(m.map), normal_map: pic(m.normalMap), mixed: !!m.userData.mixed, worn: !!m.userData.worn, printed: !!m.userData.printed, axis: ['tank-print-x', 'tank-print-y'].indexOf(key) + 1, belt }); return mats.length - 1; };
  const geo = (g) => { let i = geos.findIndex((x) => x.g === g); if (i >= 0) return i; const at = { g }; for (const [k, a] of Object.entries(g.attributes)) at[k] = put(a.array); if (g.index) at.index = put(Uint32Array.from(g.index.array)); geos.push(at); return geos.length - 1; };
  const found = [], walk = (o, up) => { const me = nodes.length; found.push(o); nodes.push({ up, pos: o.position.toArray(), quat: o.quaternion.toArray(), scale: o.scale.toArray(), geo: o.isMesh ? geo(o.geometry) : -1, mat: o.material ? mat(o.material) : 0, cast: o.castShadow, visible: o.visible, world: o.matrixWorld.toArray() }); for (const c of o.children) walk(c, me); }; walk(t.root, -1);
  const head = { nodes, mats: mats.map(({ m, ...x }) => x), geos: geos.map(({ g, ...x }) => x), pics: pics.map(({ t, ...x }) => x), wheels: t.wheels.map((w) => found.indexOf(w)), lamp: t.lamp, mount: t.mount, bright: t.bright, lens: mats.findIndex((x) => x.m === t.lens), muzzle: t.muzzle ? found.indexOf(t.muzzle) : -1, belts }, bytes = new Uint8Array(size); let at = 0; for (const b of data) { bytes.set(b, at); at += b.length; }
  let s = ''; for (let i = 0; i < bytes.length; i += 32768) s += String.fromCharCode(...bytes.subarray(i, i + 32768)); t.dispose(); return { head, data: btoa(s) }; };`;
const missing = cases.filter((c) => !existsSync(`${work}/js/${c.name}.bin`));
if (missing.length) {
  const js = (await build({ stdin: { contents: entry, resolveDir: `${top}/web`, loader: 'js' }, bundle: true, write: false, format: 'iife', define: { CRAWLER: 'true' } })).outputFiles[0].text;
  const b = await chromium.launch({ executablePath: '/usr/bin/chromium', args: ['--no-sandbox'] }), p = await b.newPage(); p.on('pageerror', (e) => console.log('page', e.message));
  const font = (w) => readFileSync(`${top}/node_modules/@fontsource/barlow-semi-condensed/files/barlow-semi-condensed-latin-${w}-normal.woff2`).toString('base64');
  await p.setContent(`<style>@font-face { font-family: "Barlow Semi Condensed"; font-weight: 400; src: url(data:font/woff2;base64,${font(400)}); } @font-face { font-family: "Barlow Semi Condensed"; font-weight: 600 700; src: url(data:font/woff2;base64,${font(600)}); }</style>`);
  await p.evaluate(() => Promise.all([600, 400].map((w) => document.fonts.load(`${w} 20px "Barlow Semi Condensed"`)))); await p.addScriptTag({ content: js });
  for (const c of missing) {
    // The same turns as shapeOf in web/drive.js.
    const look = Object.fromEntries(Object.entries(c.build).map(([k, v]) => [k, v === 'yes' ? true : v === 'no' ? false : v]));
    const r = await p.evaluate(([v, l, q]) => dump(v, l, q), [c.vehicle, look, c.pose]); let head = JSON.stringify(r.head); while (Buffer.byteLength(head) % 4) head += ' '; const h = Buffer.from(head), n = Buffer.alloc(4); n.writeUInt32LE(h.length); writeFileSync(`${work}/js/${c.name}.bin`, Buffer.concat([n, h, Buffer.from(r.data, 'base64')]));
  }
  await b.close();
}
writeFileSync(`${work}/cases.txt`, cases.map((c) => `${c.name}|${c.vehicle}|${Object.entries(c.build).map((q) => q.join('=')).join(',')}|${c.pose.join(' ')}`).join('\n'));
const times = Object.fromEntries(execFileSync(program, [fileURLToPath(new URL('../data/craft.bin', import.meta.url)), `${work}/cases.txt`, `${work}/blood`]).toString().trim().split('\n').map((l) => l.split(' ')));

const load = (f) => { const b = readFileSync(f), n = b.readUInt32LE(0), head = JSON.parse(b.subarray(4, 4 + n)), base = b.buffer.slice(b.byteOffset + 4 + n, b.byteOffset + b.length); return { ...head, floats: (q) => (q ? new Float32Array(base, q[0], q[1]) : new Float32Array(0)), whole: (q) => (q ? new Uint32Array(base, q[0], q[1]) : new Uint32Array(0)), bytes: (q) => new Uint8Array(base, q[0], q[1]) }; };
// Where a flat face with holes can be cut into triangles in ways that are equally good, the last digit of a sine decides, and those differ between
// libraries. Then the corners are the same and so is the area
// seen from the side (these are the dished plates of wheels), only some triangles are others.
const area = (p) => { let s = 0; for (let i = 0; i < p.length; i += 9) { const [b, c, e, f] = [4, 5, 7, 8].map((k) => p[i + k] - p[i + (k % 3)]); s += Math.abs(b * f - c * e) / 2; } return s; };
const otherCut = (p, q) => { if (p.length !== q.length || p.length % 9) return false; let n = 0; for (let i = 0; i < p.length; i += 3) if (Math.hypot(p[i] - q[i], p[i + 1] - q[i + 1], p[i + 2] - q[i + 2]) > 0.01) n++; if (!n || n > p.length / 3 * 0.03) return false; const near = new Set(), key = (l, i, o) => [0, 1, 2].map((k) => Math.round(l[i + k] * 100 + o[k])).join(); for (let i = 0; i < p.length; i += 3) near.add(key(p, i, [0, 0, 0])); for (let i = 0; i < q.length; i += 3) { let found = false; for (let o = 0; o < 27 && !found; o++) found = near.has(key(q, i, [(o % 3) - 1, (Math.floor(o / 3) % 3) - 1, Math.floor(o / 9) - 1])); if (!found) return false; } return Math.abs(area(p) / area(q) - 1) < 1e-4; };
// Pictures: the browser fits small letters to whole dots, these are drawn where they are, so soft edges differ a little.
const worst = {}, far = (k, d) => { worst[k] = Math.max(worst[k] ?? 0, d); return d; }, limit = { position: 2e-5, normal: 2e-3, uv: 1e-6, color: 1e-6, surf: 1e-7, link: 1e-5 }; let bad = 0;
for (const c of cases) {
  const a = load(`${work}/js/${c.name}.bin`), b = load(`${work}/blood/${c.name}.bin`), say = [], cut = [], tell = (t) => { if (say.length < 14) say.push(t); }, near = (k, x, y, max, where) => { const d = Math.max(...[x].flat().map((v, i) => Math.abs(v - [y].flat()[i]))); if (!(far(k, d) <= max)) tell(`${where} ${k}: ${[x].flat().map((v) => +v.toFixed(6))} here ${[y].flat().map((v) => +v.toFixed(6))}`); };
  for (const k of ['nodes', 'mats', 'geos', 'pics']) if (a[k].length !== b[k].length) tell(`${k}: ${a[k].length} there, ${b[k].length} here`);
  a.nodes.forEach((x, i) => { const y = b.nodes[i]; if (!y) return; for (const k of ['up', 'geo', 'cast', 'visible', ...(x.geo >= 0 ? ['mat'] : [])]) if (x[k] !== y[k]) tell(`node ${i} ${k}: ${x[k]} there, ${y[k]} here`); const s = x.quat.reduce((q, v, j) => q + v * y.quat[j], 0) < 0 ? -1 : 1; near('place', x.pos, y.pos, 1e-9, `node ${i}`); near('turn', x.quat, y.quat.map((v) => v * s), 1e-9, `node ${i}`); near('scale', x.scale, y.scale, 1e-9, `node ${i}`); near('world', x.world, y.world, 1e-9, `node ${i}`); });
  a.mats.forEach((x, i) => { const y = b.mats[i]; if (!y) return; for (const k of Object.keys(x)) if (typeof x[k] === 'object' || typeof x[k] === 'number') near(`coat ${k}`, x[k], y[k], 1e-9, `coat ${i}`); else if (x[k] !== y[k]) tell(`coat ${i} ${k}: ${x[k]} there, ${y[k]} here`); });
  a.geos.forEach((x, i) => { const y = b.geos[i]; if (!y) return; if (otherCut(a.floats(x.position), b.floats(y.position))) { cut.push(i); return; } const u = a.whole(x.index), v = b.whole(y.index); if (u.length !== v.length || u.some((q, j) => q !== v[j])) tell(`shape ${i} index: ${u.length} there, ${v.length} here`);
    for (const k of ['position', 'normal', 'uv', 'color', 'surf', 'link']) { const p = a.floats(x[k]), q = b.floats(y[k]); if (p.length !== q.length) { tell(`shape ${i} ${k}: ${p.length} there, ${q.length} here`); continue; } let most = 0, at = -1, n = 0; for (let j = 0; j < p.length; j++) { const d = Math.abs(p[j] - q[j]); if (d > limit[k] || d !== d) { n++; if (at < 0) at = j; } if (d > most) most = d; } far(k, most); if (n) { const e = Math.floor(at / 3) * 3; tell(`shape ${i} ${k}: ${n} of ${p.length} differ, up to ${most.toFixed(5)}, first at ${at}: ${[...p.subarray(e, e + 3)]} here ${[...q.subarray(e, e + 3)]}`); } } });
  a.pics.forEach((x, i) => { const y = b.pics[i]; if (!y) return; if (x.w !== y.w || x.h !== y.h) return tell(`picture ${i}: ${x.w}x${x.h} there, ${y.w}x${y.h} here`); const p = a.bytes(x.data), q = b.bytes(y.data); let sum = 0, most = 0, off = 0; for (let j = 0; j < p.length; j += 4) for (let e = 0; e < 4; e++) { const u = e < 3 ? (p[j + e] * p[j + 3]) / 255 : p[j + 3], v = e < 3 ? (q[j + e] * q[j + 3]) / 255 : q[j + 3], d = Math.abs(u - v); sum += d; if (d > most) most = d; if (d > 40) off++; } const mean = sum / p.length; far('picture mean', mean); far('picture worst', most); far('picture share over 40', off / p.length); if (mean > 1) tell(`picture ${i} ${x.w}x${x.h}: mean ${mean.toFixed(2)}, worst ${most}`); });
  for (const k of ['wheels', 'lens', 'muzzle']) if (String(a[k]) !== String(b[k])) tell(`${k}: ${a[k]} there, ${b[k]} here`); for (const k of ['lamp', 'mount', 'bright', 'belts']) near(k, a[k], b[k], 1e-9, '');
  if (say.length) bad++; console.log(`${say.length ? 'DIFFERS' : 'same   '} ${c.name.padEnd(10)} ${(times[c.name] / 1000).toFixed(1)} ms${cut.length ? `  (shapes ${cut} cut into other triangles)` : ''}${say.map((t) => `\n    ${t}`).join('')}`);
}
console.log(`${cases.length - bad} of ${cases.length} the same. Largest differences:`, Object.entries(worst).map(([k, v]) => `${k} ${v.toPrecision(2)}`).join(', ')); process.exitCode = bad ? 1 : 0;
