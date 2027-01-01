// Makes data/craft.bin: the printed parts of buggy and tank as triangles, and the letters of the pictures.
// node native/craft/tools/pack.mjs      The layout is told in src/goods.blood.
import { writeFileSync } from 'node:fs';
import { MESH as BUGGY } from '../../../web/trucks-buggy-mesh.js';
import { MESH as TANK } from '../../../web/trucks-tank-mesh.js';
import { letters } from './font.mjs';
const u32 = (...v) => Buffer.from(Uint32Array.from(v).buffer), items = [], even = (b) => Buffer.concat([b, Buffer.alloc((4 - (b.length % 4)) % 4)]);
for (const [name, list] of [...Object.entries(BUGGY), ...Object.entries(TANK)]) {
  if (items.some((q) => q[0] === name)) throw new Error(`two parts called ${name}`);
  const [p, t, light] = list.map((s) => Buffer.from(s, 'base64'));
  items.push([name, even(Buffer.concat([u32(p.length / 6, t.length / 6, light ? 1 : 0), p, t, light ?? Buffer.alloc(0)]))]);
}
items.push(['letters', even(letters())]);
let at = 4 + items.length * 24;
const heads = [u32(items.length)];
for (const [name, b] of items) { if (name.length > 16) throw new Error(name); const h = Buffer.alloc(24); h.write(name, 'latin1'); h.writeUInt32LE(at, 16); h.writeUInt32LE(b.length, 20); heads.push(h); at += b.length; }
writeFileSync(new URL('../data/craft.bin', import.meta.url), Buffer.concat([...heads, ...items.map((q) => q[1])]));
console.log('craft.bin', at, 'bytes:', items.map((q) => q[0]).join(' '));
